#!/usr/bin/env python3
r"""
Developer 1 PR Automation Script for FactoryOS.

Usage:
  $env:DEV1_GIT_NAME = "Vijay-Vardhan-Kosuri"
  $env:DEV1_GIT_EMAIL = "vijayvardhan678@gmail.com"
  $env:DEVELOPER_1_GITHUB_TOKEN = "<your-pat-token>"
  python scripts\developer1_pr_automation.py run-all --push --merge --allow-empty --no-wait
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_automation  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run_automation(developer_id=1))
