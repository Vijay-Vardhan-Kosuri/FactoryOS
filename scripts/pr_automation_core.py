"""
Shared PR automation engine for FactoryOS Developer 1 & Developer 2.
Uses only Python standard library modules for zero-dependency execution.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from pr_manifest import get_prs_for_developer

REPO_ROOT = Path(__file__).resolve().parent.parent


def redact(text: str, token: str | None) -> str:
    if token and token in text:
        return text.replace(token, "***REDACTED***")
    return text


def run_git(
    args: list[str],
    *,
    token: str | None = None,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess:
    cmd = ["git", *args]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        text=True,
        capture_output=capture,
    )
    if check and proc.returncode != 0:
        err = redact(proc.stderr or proc.stdout or "", token)
        raise RuntimeError(f"git {' '.join(redact(a, token) for a in args)} failed ({proc.returncode}): {err.strip()}")
    return proc


def detect_github_repo(explicit_repo: str | None = None) -> str:
    if explicit_repo:
        return explicit_repo.strip()
    env_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if env_repo:
        return env_repo

    proc = run_git(["remote", "get-url", "origin"], check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            "No 'origin' git remote found. Add one with `git remote add origin https://github.com/<owner>/<repo>.git` "
            "or pass `--repo <owner>/<repo>`."
        )
    url = proc.stdout.strip()
    # Match https://github.com/owner/repo(.git) or git@github.com:owner/repo(.git)
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not m:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {url}")
    return m.group(1)


def github_api(
    method: str,
    path: str,
    token: str,
    payload: dict | None = None,
) -> tuple[int, dict | list]:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "FactoryOS-PR-Automation",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"message": body}
        return exc.code, parsed


def ensure_pr_and_merge(
    *,
    repo: str,
    token: str,
    pr_info: dict,
    base_branch: str,
    merge: bool,
    merge_method: str,
    no_wait: bool,
) -> None:
    head_branch = pr_info["branch"]
    title = pr_info["title"]
    body = (
        f"Automated PR for **{title}**.\n\n"
        f"- Developer: Developer {pr_info['developer']}\n"
        f"- Commit: `{pr_info['commit_message']}`\n"
        f"- Target branch: `{base_branch}`\n"
    )

    status_code, resp = github_api(
        "POST",
        f"/repos/{repo}/pulls",
        token,
        {
            "title": title,
            "head": head_branch,
            "base": base_branch,
            "body": body,
        },
    )

    pr_number = None
    pr_url = ""
    if status_code in (200, 201):
        pr_number = resp["number"]
        pr_url = resp.get("html_url", "")
        print(f"  [PR CREATED] #{pr_number} {title} -> {pr_url}")
    elif status_code == 422:
        # Check if PR already exists for this head branch
        owner = repo.split("/")[0]
        q = urllib.parse.urlencode({"state": "open", "head": f"{owner}:{head_branch}", "base": base_branch})
        q_code, q_resp = github_api("GET", f"/repos/{repo}/pulls?{q}", token)
        if q_code == 200 and isinstance(q_resp, list) and len(q_resp) > 0:
            pr_number = q_resp[0]["number"]
            pr_url = q_resp[0].get("html_url", "")
            print(f"  [PR EXISTS]  #{pr_number} {title} -> {pr_url}")
        else:
            msg = resp.get("message", "") if isinstance(resp, dict) else str(resp)
            errors = resp.get("errors", "") if isinstance(resp, dict) else ""
            if "No commits between" in str(errors) or "No commits between" in msg:
                print(f"  [PR SKIPPED] {title} (no diff between {base_branch} and {head_branch})")
                return
            raise RuntimeError(f"Failed to create PR '{title}' (HTTP {status_code}): {msg} {errors}")
    else:
        raise RuntimeError(f"GitHub API error creating PR '{title}' (HTTP {status_code}): {resp}")

    if merge and pr_number is not None:
        if not no_wait:
            time.sleep(1.5)
        m_code, m_resp = github_api(
            "PUT",
            f"/repos/{repo}/pulls/{pr_number}/merge",
            token,
            {
                "commit_title": f"{title} (#{pr_number})",
                "merge_method": merge_method,
            },
        )
        if m_code in (200, 201):
            print(f"  [MERGED]     #{pr_number} via {merge_method}")
        elif m_code == 405:
            # Retry once after brief pause if GitHub is still computing mergeability
            time.sleep(2)
            m_code2, m_resp2 = github_api(
                "PUT",
                f"/repos/{repo}/pulls/{pr_number}/merge",
                token,
                {"commit_title": f"{title} (#{pr_number})", "merge_method": merge_method},
            )
            if m_code2 in (200, 201):
                print(f"  [MERGED]     #{pr_number} via {merge_method}")
            else:
                raise RuntimeError(f"Failed to merge PR #{pr_number} (HTTP {m_code2}): {m_resp2}")
        else:
            raise RuntimeError(f"Failed to merge PR #{pr_number} (HTTP {m_code}): {m_resp}")


def run_automation(developer_id: int, argv: list[str] | None = None) -> int:
    name_env = f"DEV{developer_id}_GIT_NAME"
    email_env = f"DEV{developer_id}_GIT_EMAIL"
    token_env = f"DEVELOPER_{developer_id}_GITHUB_TOKEN"

    parser = argparse.ArgumentParser(
        description=f"FactoryOS Developer {developer_id} PR Automation CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    list_cmd = sub.add_parser("list", help="List PRs assigned to this developer")
    list_cmd.add_argument("--start", type=int, default=1)
    list_cmd.add_argument("--end", type=int, default=120)

    run_cmd = sub.add_parser("run-all", help="Create commits, push branches, open and merge PRs")
    run_cmd.add_argument("--push", action="store_true", help="Push branches to GitHub origin")
    run_cmd.add_argument("--merge", action="store_true", help="Open and merge PRs via GitHub API")
    run_cmd.add_argument("--allow-empty", action="store_true", help="Allow empty commits when tree is clean")
    run_cmd.add_argument("--no-wait", action="store_true", help="Skip waiting between PR creation and merge")
    run_cmd.add_argument("--dry-run", action="store_true", help="Print planned actions without mutating git/GitHub")
    run_cmd.add_argument("--base", default="main", help="Base branch name (default: main)")
    run_cmd.add_argument("--repo", default=None, help="GitHub repo owner/name (auto-detected from origin if omitted)")
    run_cmd.add_argument("--merge-method", choices=["merge", "squash", "rebase"], default="merge")
    run_cmd.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    run_cmd.add_argument("--end", type=int, default=120, help="End PR number (inclusive)")

    args = parser.parse_args(argv)
    prs = [
        p for p in get_prs_for_developer(developer_id)
        if args.start <= p["number"] <= args.end
    ]

    if args.command == "list":
        for p in prs:
            print(f"PR {p['number']:03d} | {p['branch']} | {p['title']} | {p['commit_message']}")
        print(f"\nTotal assigned to Developer {developer_id}: {len(prs)} PRs")
        return 0

    git_name = os.environ.get(name_env, "").strip()
    git_email = os.environ.get(email_env, "").strip()
    token = os.environ.get(token_env, "").strip()

    if not args.dry_run:
        if not git_name or not git_email:
            print(f"ERROR: Set {name_env} and {email_env} environment variables.", file=sys.stderr)
            return 1
        if (args.push or args.merge) and not token:
            print(f"ERROR: Set {token_env} environment variable.", file=sys.stderr)
            return 1

    repo = detect_github_repo(args.repo) if (args.push or args.merge) and not args.dry_run else (args.repo or "owner/repo")
    auth_remote = f"https://x-access-token:{token}@github.com/{repo}.git" if token else "origin"

    if not args.dry_run:
        run_git(["config", "user.name", git_name], token=token)
        run_git(["config", "user.email", git_email], token=token)

        # Ensure base branch exists locally and sync with origin if pushing
        run_git(["checkout", args.base], check=False, token=token)
        if args.push:
            # Push base branch first if remote main doesn't exist yet
            ls_remote = run_git(["ls-remote", "--heads", auth_remote, args.base], check=False, token=token)
            if ls_remote.returncode == 0 and args.base not in ls_remote.stdout:
                print(f"[INIT] Pushing initial '{args.base}' branch to {repo}...")
                run_git(["push", "-u", auth_remote, args.base], token=token)
            else:
                run_git(["pull", "--rebase", auth_remote, args.base], check=False, token=token)

    print(f"=== Developer {developer_id} PR Automation ({len(prs)} PRs, base={args.base}, repo={repo}) ===")

    for pr in prs:
        branch = pr["branch"]
        commit_msg = pr["commit_message"]
        print(f"\n[PR {pr['number']:03d}] {pr['title']}")

        if args.dry_run:
            print(f"  [DRY-RUN] branch={branch}, commit='{commit_msg}', push={args.push}, merge={args.merge}")
            continue

        # Sync latest base before branching
        if args.push:
            run_git(["fetch", auth_remote, args.base], check=False, token=token)
            run_git(["checkout", args.base], token=token)
            run_git(["reset", "--hard", f"FETCH_HEAD"], check=False, token=token)
        else:
            run_git(["checkout", args.base], token=token)

        # Create/reset feature branch from base
        run_git(["checkout", "-B", branch], token=token)

        commit_args = ["commit", "-m", commit_msg]
        if args.allow_empty:
            commit_args.append("--allow-empty")
        run_git(commit_args, token=token)

        if args.push:
            run_git(["push", "-f", auth_remote, branch], token=token)
            print(f"  [PUSHED]     {branch}")

        if args.merge or args.push:
            if args.merge or os.environ.get("CREATE_PR_WITHOUT_MERGE", "").lower() == "1":
                ensure_pr_and_merge(
                    repo=repo,
                    token=token,
                    pr_info=pr,
                    base_branch=args.base,
                    merge=args.merge,
                    merge_method=args.merge_method,
                    no_wait=args.no_wait,
                )

    if not args.dry_run:
        run_git(["checkout", args.base], token=token)
        if args.push:
            run_git(["pull", "--rebase", auth_remote, args.base], check=False, token=token)

    print(f"\nCompleted Developer {developer_id} PR automation ({len(prs)} PRs).")
    return 0
