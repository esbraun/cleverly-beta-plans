"""Merge a pull request of this repo once its ``plans-check`` is green, and never before.

    python tools/merge_pr.py <number> [--max-minutes 10]

It reads the head commit, waits until the newest ``plans-check`` run on that commit has finished, and merges
exactly that commit with a merge commit. It refuses, and merges nothing, when the check failed or was
cancelled, when no finished check appears in time, or when the PR has a conflict, is closed or gets a new
commit while it waits. After a refusal fix the cause and run it again; do not merge by hand.

It needs ``gh``, and uses only its REST calls.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Callable
from typing import Any

REPO = "repos/esbraun/cleverly-beta-plans"
CHECK = "plans-check"
POLL_SECONDS = 15

Api = Callable[..., Any]


class Refused(Exception):
    """The pull request is not merged, and why."""


def gh(*arguments: str) -> Any:
    done = subprocess.run(["gh", "api", *arguments], capture_output=True, text=True, check=False)
    if done.returncode:
        raise Refused(f"gh api {arguments[0]} failed: {done.stderr.strip() or done.stdout.strip()}")
    return json.loads(done.stdout)


def verdict(runs: list[dict[str, Any]]) -> str | None:
    """The conclusion of the newest ``plans-check`` run, or ``None`` while there is none."""
    ours = [run for run in runs if run["name"] == CHECK]
    if not ours:
        return None
    newest = max(ours, key=lambda run: run["id"])
    return newest["conclusion"] if newest["status"] == "completed" else None


def merge(number: int, api: Api, sleep: Callable[[float], None], tries: int) -> str:
    """Wait for the check and merge; return the merge commit, or raise :class:`Refused`."""
    head = None
    for attempt in range(tries):
        if attempt:
            sleep(POLL_SECONDS)
        pull = api(f"{REPO}/pulls/{number}")
        if pull["state"] != "open":
            raise Refused(f"#{number} is {'merged already' if pull.get('merged') else 'closed'}")
        sha = pull["head"]["sha"]
        if head is not None and sha != head:
            raise Refused(f"#{number} got the new commit {sha[:8]} while this waited on {head[:8]}")
        head = sha
        if pull.get("mergeable") is False:
            raise Refused(f"#{number} has a conflict with {pull['base']['ref']}; merge it in first")
        found = verdict(api(f"{REPO}/commits/{sha}/check-runs?per_page=100")["check_runs"])
        if found is None:
            continue
        if found != "success":
            raise Refused(f"{CHECK} on {sha[:8]} ended as {found}")
        done = api(
            "-X", "PUT", f"{REPO}/pulls/{number}/merge", "-f", "merge_method=merge", "-f", f"sha={sha}"
        )
        if not done.get("merged"):
            raise Refused(f"GitHub did not merge #{number}: {done.get('message')}")
        return str(done["sha"])
    raise Refused(f"no finished {CHECK} on {str(head)[:8]} yet; run this again later")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Merge a plans PR once plans-check is green.")
    parser.add_argument("number", type=int)
    parser.add_argument("--max-minutes", type=float, default=10.0)
    known = parser.parse_args(argv)
    tries = 1 + int(known.max_minutes * 60 / POLL_SECONDS)
    try:
        commit = merge(known.number, gh, time.sleep, tries)
    except Refused as reason:
        print(f"NOT MERGED: {reason}", file=sys.stderr)
        return 1
    print(f"merged #{known.number} as {commit}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
