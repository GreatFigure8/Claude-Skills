#!/usr/bin/env python3
"""bmn-issue-watch.py — waits for a GitHub issue worth waking Claude for.

Purpose:
  A loop that wakes Claude on a timer re-reads the whole conversation on every tick, even when
  nothing is new. This script does the waiting instead: the orchestrator runs it in the
  background, it polls GitHub with `gh`, and it exits only when there is an issue to take. The
  exit is what wakes the session.

Contract:
  bmn-issue-watch.py --repo <owner>/<name> [--known 12,14] [--held 15] [--interval 10]
                     [--recheck-held 60] [--once]
  --known         open issues already handled, parked or on hold: never reported.
  --held          open issues another process holds: reported under "recheck" once
                  --recheck-held minutes have passed and they are still open.
  --interval      minutes between polls (default 10).
  --once          poll once and exit, whatever it finds.
  stdout on exit 0: {"repo", "checked_at", "new": [{number, title, url}], "recheck": [...]}.
  Exit 0: an issue is new or due a re-check (or --once finished its poll).
  Exit 1: `gh` failed 3 polls in a row (the last error is on stderr).
  Exit 2: bad arguments.

Safety:
  Read-only: its one command is `gh issue list`. It writes no file and never comments, claims or
  closes an issue.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

EXIT_FAILED = 1
MAX_FAILURES = 3
ISSUE_LIMIT = 1000
GH_TIMEOUT_SECONDS = 60
SECONDS_PER_MINUTE = 60
REPO = re.compile(r"[\w.-]+/[\w.-]+")


class WatchError(Exception):
    """One poll that got no usable answer from GitHub."""


def issue_numbers(text: str) -> frozenset:
    parts = [part.strip().lstrip("#") for part in text.split(",") if part.strip()]
    if not all(part.isdecimal() for part in parts):
        raise argparse.ArgumentTypeError(f"not a comma-separated list of issue numbers: {text!r}")
    return frozenset(int(part) for part in parts)


def positive_minutes(text: str) -> float:
    try:
        value = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"not a number of minutes: {text!r}") from exc
    if not 0 < value < float("inf"):
        raise argparse.ArgumentTypeError("minutes must be above 0")
    return value


def repo_name(text: str) -> str:
    if not REPO.fullmatch(text):
        raise argparse.ArgumentTypeError(f"not <owner>/<name>: {text!r}")
    return text


def open_issues(repo: str) -> list:
    """Every open issue of ``repo``, oldest first."""
    try:
        done = subprocess.run([shutil.which("gh") or "gh", "issue", "list", "--repo", repo,
                               "--state", "open", "--limit", str(ISSUE_LIMIT),
                               "--json", "number,title,url"], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=GH_TIMEOUT_SECONDS, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise WatchError(f"gh did not run: {exc}") from exc
    if done.returncode != 0:
        raise WatchError(done.stderr.strip() or f"gh exited {done.returncode}")
    try:
        return sorted(json.loads(done.stdout), key=lambda issue: issue["number"])
    except (ValueError, TypeError, KeyError) as exc:
        raise WatchError(f"unexpected gh output: {exc!r}") from exc


def pick(issues: list, known: frozenset, held: frozenset, held_due: bool) -> dict:
    """Split the open issues into new ones and held ones due another look."""
    return {
        "new": [i for i in issues if i["number"] not in known | held],
        "recheck": [i for i in issues if held_due and i["number"] in held - known],
    }


def watch(args: argparse.Namespace) -> int:
    started = time.monotonic()
    failures = 0
    while True:
        try:
            issues = open_issues(args.repo)
        except WatchError as exc:
            failures += 1
            if args.once or failures >= MAX_FAILURES:
                print(f"bmn-issue-watch: {exc}", file=sys.stderr)
                return EXIT_FAILED
        else:
            failures = 0
            waited = (time.monotonic() - started) / SECONDS_PER_MINUTE
            found = pick(issues, args.known, args.held, waited >= args.recheck_held)
            if args.once or found["new"] or found["recheck"]:
                checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                print(json.dumps({"repo": args.repo, "checked_at": checked_at, **found}))
                return 0
        time.sleep(args.interval * SECONDS_PER_MINUTE)


def parse(argv: list | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wait for a GitHub issue worth waking Claude for.")
    parser.add_argument("--repo", required=True, type=repo_name)
    parser.add_argument("--known", type=issue_numbers, default=frozenset())
    parser.add_argument("--held", type=issue_numbers, default=frozenset())
    parser.add_argument("--interval", type=positive_minutes, default=10.0)
    parser.add_argument("--recheck-held", type=positive_minutes, default=60.0)
    parser.add_argument("--once", action="store_true")
    return parser.parse_args(argv)


def main(argv: list | None = None) -> int:
    return watch(parse(argv))


if __name__ == "__main__":
    sys.exit(main())
