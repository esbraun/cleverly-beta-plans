"""Routine moves in the plans repo, so the right action is one command.

Usage::

    python tools/plans.py new-row X97 --title "Short title of the row"
    python tools/plans.py close-row X91 --prs "#580, #585, #586" [--date 2026-11-20] [--dry-run]

``new-row`` makes ``rows/<ID>/progress.md`` and adds the row to TRACKER's open rows with the next
order number. ``close-row`` moves the row, its queue items and its log lines from TRACKER to
``archive/tracker-history.md``, adds the row's line at the top of ``archive/INDEX.md`` with the
current HEAD as the commit that still holds its files, and deletes the files (``rows/<ID>/``, the
row's root files, its handoff). Review the diff, run ``python tools/plans_check.py``, and commit.

Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plans_check  # noqa: E402

ROOT = plans_check.ROOT
TRACKER = ROOT / "TRACKER.md"
INDEX = ROOT / "archive" / "INDEX.md"
HISTORY = ROOT / "archive" / "tracker-history.md"
HISTORY_TAIL = "## Rows archived after 2026-11-11"


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def section_bounds(lines: list[str], heading: str) -> tuple[int, int]:
    start = lines.index(heading)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, end


def row_cell_id(line: str, column: int) -> str | None:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) <= column or not cells[column]:
        return None
    return cells[column].split()[0].rstrip(":")


def bump_ids(text: str, key: str) -> tuple[str, int]:
    """Return ``text`` with the IDs line's ``<key> <n>`` bumped, and the old ``n``."""
    m = re.search(rf"{key} \*\*?(\d+)\*?\*?|{key} (\d+)", text)
    if not m:
        raise SystemExit(f"TRACKER.md IDs line has no '{key} <n>'")
    n = int(m.group(1) or m.group(2))
    return text[:m.start()] + m.group(0).replace(str(n), str(n + 1)) + text[m.end():], n


def new_row(row_id: str, title: str) -> None:
    text = TRACKER.read_text(encoding="utf-8")
    if row_id in plans_check.open_row_ids(text):
        raise SystemExit(f"{row_id} is already an open row")
    text, order = bump_ids(text, "row order")
    lines = text.splitlines()
    start, end = section_bounds(lines, "## Open rows")
    last = max(i for i in range(start, end) if lines[i].startswith("|"))
    lines.insert(last + 1, f"| {order} | {row_id} {title} | claimed | (your thread) | plan |")
    TRACKER.write_text("\n".join(lines) + "\n", encoding="utf-8")
    folder = ROOT / "rows" / row_id
    folder.mkdir(parents=True, exist_ok=True)
    progress = folder / "progress.md"
    if not progress.exists():
        progress.write_text(f"# {row_id} progress\n\nOne dated entry per step, newest last.\n\n"
                            f"- {dt.date.today()}: row opened.\n", encoding="utf-8")
    print(f"added row {order} ({row_id}) to TRACKER.md and made rows/{row_id}/")


def row_files(row_id: str) -> list[Path]:
    """Every tracked path that belongs to ``row_id``."""
    prefixes = plans_check.LEGACY_ROWS.get(row_id, ())
    out: list[Path] = []
    for name in plans_check.tracked_or_present(ROOT):
        first = name.split("/")[0]
        if name.startswith(f"rows/{row_id}/") or name == f"handoffs/{row_id}.md":
            out.append(ROOT / name)
        elif "/" not in name and (name.startswith(f"{row_id}-") or name.startswith(prefixes or ("\0",))):
            out.append(ROOT / name)
        elif "/" in name and prefixes and first.startswith(prefixes):
            out.append(ROOT / name)
    return out


def close_row(row_id: str, prs: str, date: str, dry_run: bool) -> None:
    text = TRACKER.read_text(encoding="utf-8")
    lines = text.splitlines()
    open_ids = plans_check.open_row_ids(text) - {row_id}

    moved_rows, moved_queue, moved_log = [], [], []
    start, end = section_bounds(lines, "## Open rows")
    for i in range(start, end):
        if lines[i].startswith("|") and row_cell_id(lines[i], 1) == row_id:
            moved_rows.append(i)
    start, end = section_bounds(lines, "## In flight")
    for i in range(start, end):
        if lines[i].startswith("|") and row_cell_id(lines[i], 0) == row_id:
            moved_rows.append(i)
    start, end = section_bounds(lines, "## Study queue")
    for i in range(start, end):
        if lines[i].startswith("|") and row_cell_id(lines[i], 1) == row_id:
            moved_queue.append(i)
    start, end = section_bounds(lines, "## Log")
    word = re.compile(rf"(?<![\w-]){re.escape(row_id)}(?![\w])")
    for i in range(start, end):
        line = lines[i]
        if line.startswith("- ") and word.search(line):
            others = [o for o in open_ids if re.search(rf"(?<![\w-]){re.escape(o)}(?![\w])", line)]
            if not others:
                moved_log.append(i)
    if not moved_rows:
        raise SystemExit(f"{row_id} is not an open row in TRACKER.md")

    title = re.sub(rf"^{re.escape(row_id)}\s*", "", [c.strip() for c in
                   lines[moved_rows[0]].strip().strip("|").split("|")][1]) or row_id
    head = git("rev-parse", "--short=7", "HEAD")
    files = row_files(row_id)

    print(f"{row_id}: {len(moved_rows)} row line(s), {len(moved_queue)} queue item(s), "
          f"{len(moved_log)} log line(s) to the archive; {len(files)} file(s) to delete; files at {head}")
    for f in files:
        print("  delete", f.relative_to(ROOT))
    if dry_run:
        return

    block = ["", f"### {row_id} (closed {date})", ""]
    block += [lines[i] for i in moved_rows + moved_queue]
    block += [""] + [lines[i] for i in moved_log]
    history = HISTORY.read_text(encoding="utf-8").rstrip("\n").split("\n")
    at = history.index(HISTORY_TAIL)
    history[at + 3:at + 3] = block
    HISTORY.write_text("\n".join(history) + "\n", encoding="utf-8")

    drop = set(moved_rows + moved_queue + moved_log)
    TRACKER.write_text("\n".join(l for i, l in enumerate(lines) if i not in drop) + "\n", encoding="utf-8")

    index = INDEX.read_text(encoding="utf-8").split("\n")
    sep = next(i for i, l in enumerate(index) if l.startswith("| ---"))
    index.insert(sep + 1, f"| {date} | {row_id} | {title} | {prs or 'none'} | {head} |")
    INDEX.write_text("\n".join(index), encoding="utf-8")

    for f in files:
        if f.is_dir():
            shutil.rmtree(f)
        elif f.exists():
            f.unlink()
    folder = ROOT / "rows" / row_id
    if folder.exists():
        shutil.rmtree(folder)
    print("done; review `git diff --stat`, run `python tools/plans_check.py`, then commit")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    n = sub.add_parser("new-row", help="open a row")
    n.add_argument("row_id")
    n.add_argument("--title", required=True)
    c = sub.add_parser("close-row", help="close a finished row")
    c.add_argument("row_id")
    c.add_argument("--prs", default="", help='cleverly-tmle PRs, for example "#580, #585"')
    c.add_argument("--date", default=str(dt.date.today()))
    c.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "new-row":
        new_row(args.row_id, args.title)
    else:
        close_row(args.row_id, args.prs, args.date, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
