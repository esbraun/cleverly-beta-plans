"""Routine moves in the plans repo, so the right action is one command.

Usage::

    python tools/plans.py new-row X97 --title "Short title of the row"
    python tools/plans.py close-row X91 --prs "#580, #585, #586" [--date 2026-11-20] [--dry-run] [--force]

``new-row`` makes ``rows/<ID>/progress.md`` and adds the row to TRACKER's open rows with the next
order number. ``close-row`` moves the row, its queue items and its log lines from TRACKER to
``archive/tracker-history.md``, prints the ``Scratch:`` lines of the row's files, adds the row's
line at the top of ``archive/INDEX.md`` with the current HEAD as the commit that still holds its files, and deletes the files (``rows/<ID>/``, the
row's root files, its handoff). It stops before deleting a file that another file still names,
unless ``--force``: move what an open row still needs into ``rows/<that row>/`` first. Review the diff, run ``python tools/plans_check.py``, and commit.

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


def untrack(paths: list[Path]) -> None:
    """Stage the deletion of ``paths``, the files a lean checkout never had on disk included.

    Deleting a folder on disk leaves its left-out files tracked, and git reports nothing, so a
    closed row's data would stay on ``main`` unseen.
    """
    if paths:
        # Through stdin: a large row's names pass the command-line limit of Windows.
        subprocess.run(
            ["git", "-C", str(ROOT), "rm", "-r", "-q", "--cached", "--sparse", "--ignore-unmatch",
             "--pathspec-from-file=-", "--pathspec-file-nul"],
            input="\0".join(p.relative_to(ROOT).as_posix() for p in paths), encoding="utf-8",
            check=True, capture_output=True)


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
    # Search only the IDs section's "Next free" line: prose elsewhere in TRACKER can name a
    # "row order <n>" range (the audit section did), which the first match used to bump.
    ids = re.search(r"^## IDs\n(?:.*\n)*?Next free:.*$", text, re.M)
    m = re.compile(rf"{key} \*\*?(\d+)\*?\*?|{key} (\d+)").search(text, ids.start()) if ids else None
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
        # The "Current state" section is the row's standing handoff note (guide/process.md,
        # "Handoffs"): the thread keeps it current at every step.
        progress.write_text(
            f"# {row_id} progress\n\n## Current state\n\n"
            "- State: plan not started.\n- Branches: none.\n- Open PRs: none.\n"
            "- Running jobs: none.\n- Open decisions: none.\n- Next step: write the plan.\n\n"
            "## Log\n\nOne dated entry per step, newest last.\n\n"
            f"- {dt.date.today()}: row opened.\n",
            encoding="utf-8",
        )
    print(f"added row {order} ({row_id}) to TRACKER.md and made rows/{row_id}/")


def table_header(lines: list[str], heading: str) -> list[str]:
    """The header and separator lines of the first table under ``heading``."""
    start, end = section_bounds(lines, heading)
    return [l for l in lines[start:end] if l.startswith("|")][:2]


def still_cited(files: list[Path], tracker_left: str) -> dict[str, list[str]]:
    """For each file about to be deleted, the live files that still name it.

    Live files are what stays of TRACKER after the row's lines leave, the guide, other rows'
    folders, handoffs, and other root files. Closed records (archive/, external-review/) may
    keep naming a deleted file: the INDEX commit still holds it.
    """
    doomed = {f.relative_to(ROOT).as_posix() for f in files}
    readers = [n for n in plans_check.tracked_or_present(ROOT)
               if n not in doomed and n != "TRACKER.md" and n.endswith(".md")
               and (n.startswith(("guide/", "rows/", "handoffs/")) or "/" not in n)
               and not any(n.startswith(d.rstrip("/") + "/") for d in doomed)]
    texts: dict[str, str] = {"TRACKER.md": tracker_left}
    for reader in readers:
        try:
            texts[reader] = (ROOT / reader).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
    out: dict[str, list[str]] = {}
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        pattern = citation_pattern(rel)
        for reader, text in texts.items():
            if pattern.search(text):
                out.setdefault(rel, []).append(reader)
    return out


def citation_pattern(rel: str) -> re.Pattern[str]:
    """What counts as naming the plans file ``rel`` from another file.

    A file is named by its path: ``rows/X70/plan.md``, or ``X70/plan.md`` without the ``rows/``
    prefix. Matching the bare file name would make every ``plan.md`` or ``progress.md`` of another
    row cite this one. A legacy root file (``X91-plan.md``) has no folder, so its name is its path.
    A path after ``<commit>:`` is a ``git show`` pointer to an archived copy, not a live citation.
    """
    short = rel.removeprefix("rows/")
    alternatives = {re.escape(rel), re.escape(short)}
    return re.compile(rf"(?<![\w./:-])(?:rows/)?(?:{'|'.join(sorted(alternatives))})(?![\w-])")


def row_files(row_id: str) -> list[Path]:
    """Every path that belongs to ``row_id``, the tracked files a lean checkout leaves out included."""
    prefixes = plans_check.LEGACY_ROWS.get(row_id, ())
    out: list[Path] = []
    tracked = git("ls-files", "-z").split("\0")
    for name in sorted({*plans_check.tracked_or_present(ROOT), *filter(None, tracked)}):
        first = name.split("/")[0]
        if name.startswith(f"rows/{row_id}/") or name == f"handoffs/{row_id}.md":
            out.append(ROOT / name)
        elif "/" not in name and (name.startswith(f"{row_id}-") or name.startswith(prefixes or ("\0",))):
            out.append(ROOT / name)
        elif "/" in name and prefixes and first.startswith(prefixes):
            out.append(ROOT / name)
    return out


def scratch_lines(files: list[Path]) -> list[str]:
    """The ``Scratch:`` lines in a row's files, which name where its runs left scratch."""
    pattern = re.compile(r"^[\s*_>-]*scratch[*_]*:[*_]*\s*(.+)$", re.IGNORECASE)
    found: list[str] = []
    for f in files:
        paths = sorted(f.rglob("*.md")) if f.is_dir() else [f]
        for path in paths:
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = pattern.match(line.strip())
                if m and m.group(1).strip() not in found:
                    found.append(m.group(1).strip())
    return found


def close_row(row_id: str, prs: str, date: str, dry_run: bool, force: bool = False) -> None:
    text = TRACKER.read_text(encoding="utf-8")
    lines = text.splitlines()
    open_ids = plans_check.open_row_ids(text) - {row_id}

    moved_rows, moved_flight, moved_queue, moved_log, moved_priority = [], [], [], [], []
    start, end = section_bounds(lines, "## Priority")
    for i in range(start, end):
        if lines[i].startswith("|") and row_id in (row_cell_id(lines[i], 1), row_cell_id(lines[i], 2)):
            # A line that also lists other open rows (a wave line) stays; only this row's entry
            # leaves it.
            listed = [o for o in open_ids if re.search(rf"(?<![\w-]){re.escape(o)}(?![\w])", lines[i])]
            if listed:
                lines[i] = re.sub(rf"(\|\s*){re.escape(row_id)}\b[^,|]*,\s*", r"\1", lines[i], count=1)
            else:
                moved_priority.append(i)
    start, end = section_bounds(lines, "## Open rows")
    for i in range(start, end):
        if lines[i].startswith("|") and row_cell_id(lines[i], 1) == row_id:
            moved_rows.append(i)
    start, end = section_bounds(lines, "## In flight")
    for i in range(start, end):
        if lines[i].startswith("|") and row_cell_id(lines[i], 0) == row_id:
            moved_flight.append(i)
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
    if not moved_rows and not moved_flight:
        raise SystemExit(f"{row_id} is not an open row in TRACKER.md")

    if moved_rows:
        cell = [c.strip() for c in lines[moved_rows[0]].strip().strip("|").split("|")][1]
    else:
        cell = [c.strip() for c in lines[moved_flight[0]].strip().strip("|").split("|")][0]
    title = re.sub(rf"^{re.escape(row_id)}:?\s*", "", cell) or row_id
    head = git("rev-parse", "--short=7", "HEAD")
    files = row_files(row_id)

    drop = set(moved_rows + moved_flight + moved_queue + moved_log + moved_priority)
    cited = still_cited(files, "\n".join(l for i, l in enumerate(lines) if i not in drop))
    if cited and not force:
        for name, readers in cited.items():
            print(f"  {name} is still named by: {', '.join(readers)}")
        raise SystemExit("close-row stopped: move what an open row still needs into its rows/<ID>/ "
                         "folder and update the reference, or pass --force")
    print(f"{row_id}: {len(moved_rows) + len(moved_flight)} row line(s), {len(moved_queue)} queue item(s), "
          f"{len(moved_log)} log line(s) to the archive; {len(files)} file(s) to delete; files at {head}")
    for f in files:
        print("  delete", f.relative_to(ROOT))
    scratch = scratch_lines(files)
    print("scratch the row's files name (delete each that still exists, guide/studies.md "
          "\"Scratch and caches\"):" if scratch else "no Scratch: lines in the row's files")
    for line in scratch:
        print("  " + line)
    if dry_run:
        return

    block = ["", f"### {row_id} (closed {date})"]
    for heading, idx in (("## Open rows", moved_rows), ("## In flight", moved_flight),
                         ("## Study queue", moved_queue), ("## Priority", moved_priority)):
        if idx:
            block += [""] + table_header(lines, heading) + [lines[i] for i in idx]
    if moved_log:
        block += [""] + [lines[i] for i in moved_log]
    history = HISTORY.read_text(encoding="utf-8").rstrip("\n").split("\n")
    at = history.index(HISTORY_TAIL)
    history[at + 3:at + 3] = block
    HISTORY.write_text("\n".join(history) + "\n", encoding="utf-8")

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
    untrack([*files, folder])
    print("done; review `git diff --stat HEAD`, run `python tools/plans_check.py`, then commit")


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
    c.add_argument("--force", action="store_true", help="delete files that other files still name")
    args = parser.parse_args(argv)
    if args.command == "new-row":
        new_row(args.row_id, args.title)
    else:
        close_row(args.row_id, args.prs, args.date, args.dry_run, args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
