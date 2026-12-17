#!/usr/bin/env python3
r"""
Developer 2 PR Automation Script for FactoryOS.

Usage:
  $env:DEV2_GIT_NAME = "<developer2-username>"
  $env:DEV2_GIT_EMAIL = "<developer2-email>"
  $env:DEVELOPER_2_GITHUB_TOKEN = "<your-pat-token>"
  python scripts\developer2_pr_automation.py run-all --push --merge --allow-empty --no-wait
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_automation  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run_automation(developer_id=2))
