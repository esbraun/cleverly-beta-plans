"""Claude Code hooks that keep the plans repo in order during a session.

Three events, one script (``run.sh <event>`` calls it):

``session-start``
    Fetches plans ``main`` and adds a short factual note to the session: where the entry point
    is, whether this checkout is behind ``main``, the checker's verdict, and the next free IDs.
``pre-write``
    Before a Write, Edit, MultiEdit or NotebookEdit call, refuses a new file where the layout
    does not allow one (the root, ``archive/``, a ``rows/<ID>/`` folder of a row that is not
    open), with the reason. Exit 2 blocks the call and shows Claude the reason.
``stop``
    When the session changed the plans repo, runs the checker and, if a finding touches a changed
    path, asks Claude to fix it before ending the turn. Otherwise, if plans changes are uncommitted
    or unpushed, asks Claude to land them through a plans PR (``guide/process.md``, "Keeping
    TRACKER current"); the ``tracker-drift`` workflow catches what a session leaves anyway.

A hook is a guard, not a boundary: a shell command can still write a file. The ``plans-check``
CI job is the backstop. Every unexpected error exits 0, so a broken hook never blocks work.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))


def git(*args: str, timeout: int = 20) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          timeout=timeout).stdout.strip()


def read_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (ValueError, OSError):
        return {}


def session_start() -> int:
    import plans_check

    try:
        git("fetch", "-q", "origin", "main", timeout=20)
        behind = git("rev-list", "--count", "HEAD..origin/main") or "0"
    except (OSError, subprocess.SubprocessError):
        behind = "unknown"
    findings = plans_check.run(ROOT)
    errors = [f for f in findings if f.level == "error"]
    tracker = (ROOT / "TRACKER.md").read_text(encoding="utf-8") if (ROOT / "TRACKER.md").exists() else ""
    ids = next((line for line in tracker.splitlines() if line.startswith("Next free:")), "")
    note = [
        f"The cleverly plans repo is checked out at {ROOT}.",
        "Its entry point is README.md, then TRACKER.md; the working rules are in guide/.",
    ]
    if behind not in ("0", "unknown"):
        note.append(f"This checkout is {behind} commit(s) behind plans main; pull before reading it.")
    note.append(f"plans-check on this checkout: {len(errors)} error(s).")
    note.append("Before working on a row, read the open \"TRACKER drift\" issue in esbraun/cleverly-beta-plans "
                "and fix what it lists for that row; land every TRACKER or row-file change through a plans "
                "PR before going idle (guide/process.md, \"Keeping TRACKER current\").")
    if ids:
        note.append(ids.split(". ")[0] + ".")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": " ".join(note)}}))
    return 0


def pre_write() -> int:
    import datetime as dt

    import plans_check

    data = read_input()
    tool_input = data.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw:
        return 0
    path = Path(raw)
    if not path.is_absolute():
        path = Path(data.get("cwd") or ".") / path
    try:
        rel = path.resolve().relative_to(ROOT)
    except ValueError:
        return 0
    if path.exists():
        return 0  # edits of existing files are judged by the checker at the end of the turn
    parts = rel.parts
    tracker = (ROOT / "TRACKER.md").read_text(encoding="utf-8") if (ROOT / "TRACKER.md").exists() else ""
    open_ids = plans_check.open_row_ids(tracker)
    reason = None
    if len(parts) == 1:
        finding = plans_check.root_name_allowed(parts[0], open_ids, dt.date.today())
        reason = finding.message if finding else None
    elif parts[0] == "archive":
        reason = ("archive/ holds only INDEX.md and tracker-history.md; close a row with "
                  "`python tools/plans.py close-row <ID>`")
    elif parts[0] == "rows" and len(parts) == 2:
        reason = "rows/ holds one folder per open row, rows/<ID>/, and no loose files"
    elif parts[0] == "rows" and parts[1] not in open_ids:
        reason = (f"rows/{parts[1]}/ has no open TRACKER row; open it with "
                  f"`python tools/plans.py new-row {parts[1]} --title ...` first")
    elif parts[0] not in plans_check.ROOT_DIRS and not (ROOT / parts[0]).exists():
        finding = plans_check.root_name_allowed(parts[0] + "/", open_ids, dt.date.today())
        reason = finding.message if finding else None
    if reason:
        print(f"plans repo layout: {rel}: {reason}. See README.md, 'Keeping this repo in order'.",
              file=sys.stderr)
        return 2
    return 0


def changed_paths() -> set[str]:
    names = set()
    for line in git("status", "--porcelain").splitlines():
        name = line[3:].split(" -> ")[-1].strip('"')
        names.add(name)
    names.update(n for n in git("diff", "--name-only", "origin/main...HEAD").splitlines() if n)
    return names


def unlanded_work() -> str:
    """Describe uncommitted or unpushed plans changes, or return an empty string."""
    dirty = [line for line in git("status", "--porcelain").splitlines() if not line.startswith("??")]
    if dirty:
        return f"{len(dirty)} uncommitted change(s)"
    upstream = git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if not upstream:
        if git("branch", "-r", "--contains", "HEAD"):
            return ""  # pushed under another name or without tracking
        ahead = git("rev-list", "--count", "origin/main..HEAD") or "0"
        return f"{ahead} commit(s) on {branch} that were never pushed" if ahead != "0" else ""
    ahead = git("rev-list", "--count", f"{upstream}..HEAD") or "0"
    return f"{ahead} unpushed commit(s) on {branch}" if ahead != "0" else ""


def stop() -> int:
    import plans_check

    data = read_input()
    if data.get("stop_hook_active"):
        return 0
    changed = changed_paths()
    if not changed:
        return 0

    def touches(finding_path: str) -> bool:
        p = finding_path.split(":")[0].rstrip("/")
        return any(c == p or c.startswith(p + "/") for c in changed)

    findings = [f for f in plans_check.run(ROOT) if f.level == "error" and touches(f.path)]
    if not findings:
        unlanded = unlanded_work()
        if unlanded:
            print(json.dumps({"decision": "block", "reason": (
                f"The plans checkout at {ROOT} has {unlanded}. Another session sees only what is merged: "
                "commit, push, open the plans PR and merge it once plans-check is green "
                "(guide/process.md, 'Keeping TRACKER current'), or say why it must wait.")}))
        return 0
    lines = "; ".join(f"{f.path}: {f.message}" for f in findings[:8])
    print(json.dumps({"decision": "block", "reason": (
        f"plans-check found {len(findings)} error(s) in your changes to {ROOT}: {lines}. "
        "Fix them before you finish (README.md, 'Keeping this repo in order'), or say why not.")}))
    return 0


def main() -> int:
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    handler = {"session-start": session_start, "pre-write": pre_write, "stop": stop}.get(event)
    if handler is None:
        return 0
    try:
        return handler()
    except Exception as exc:  # a broken hook must never block work
        print(f"plans hook {event} skipped: {exc}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
