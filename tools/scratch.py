"""List, and with ``--apply`` delete, leftover study scratch under the given folders.

    python tools/scratch.py <folder>... [--idle-days 14] [--delete-idle] [--keep NAME]... [--apply]

Each top-level entry of each folder is judged on its own:

- **row**: its name starts with a row ID (``x41``, ``X54-l``, ``fix-18``, ``r1``). An entry of an
  open row (TRACKER "Open rows" or "In flight") is kept; an entry of a closed row (a line in
  ``archive/INDEX.md``) is deleted. A row ID that is neither is only listed.
- **untied**: no row ID in its name. It is listed when nothing in it changed for ``--idle-days``,
  and deleted only with ``--delete-idle``. Pass that for folders that hold nothing but run scratch
  (cleverly-tmle's ``%LOCALAPPDATA%/cleverly/runs`` or ``~/.cache/cleverly/runs``, a local
  outputs root), never for ``/mnt/project-files``, which also holds deliverables.
- An entry holding a file named ``.keep-scratch`` is always kept; the file says why and until when.
  ``--keep NAME`` keeps an entry by name (``coordinator``, ``uploads`` are always kept).

Without ``--apply`` nothing is deleted. guide/studies.md ("Scratch and caches") says who runs it
and when.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plans_check  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ALWAYS_KEEP = {"coordinator", "uploads", ".git"}
MARKER = ".keep-scratch"
ROW_PREFIX = re.compile(r"^(x|fix-?|r|p)(\d+)(?![0-9])", re.IGNORECASE)


def row_of(name: str) -> str | None:
    """The row ID a folder name starts with, in TRACKER's spelling, if any."""
    m = ROW_PREFIX.match(name)
    if not m:
        return None
    kind = m.group(1).lower().rstrip("-")
    return {"x": "X", "fix": "Fix-", "r": "R", "p": "P"}[kind] + m.group(2)


def base_id(row_id: str) -> str:
    """``X54(l)`` -> ``X54``; ``Fix-18`` stays."""
    m = re.match(r"(Fix-\d+|[A-Z]+\d+)", row_id)
    return m.group(1) if m else row_id


def row_sets(root: Path = ROOT) -> tuple[set[str], set[str]]:
    """(open row base IDs, closed row base IDs) from TRACKER.md and archive/INDEX.md."""
    tracker = (root / "TRACKER.md").read_text(encoding="utf-8")
    open_ids = {base_id(i) for i in plans_check.open_row_ids(tracker)}
    closed: set[str] = set()
    for line in (root / "archive" / "INDEX.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) > 1 and not cells[1].startswith("---"):
            closed.add(base_id(cells[1]))
    return open_ids, closed - open_ids


@dataclass
class Entry:
    path: Path
    files: int
    idle_days: float
    verdict: str  # "keep", "delete" or "list"
    reason: str


def survey(path: Path, now: float) -> tuple[int, float]:
    """(file count, days since the newest change) under ``path``."""
    newest = path.stat().st_mtime
    count = 0
    if path.is_dir():
        for p in path.rglob("*"):
            try:
                st = p.stat()
            except OSError:
                continue
            newest = max(newest, st.st_mtime)
            count += p.is_file()
    else:
        count = 1
    return count, (now - newest) / 86400


def judge(path: Path, open_ids: set[str], closed: set[str], *, idle_days: float,
          delete_idle: bool, keep: set[str], now: float) -> Entry:
    name = path.name
    if name in ALWAYS_KEEP | keep:
        return Entry(path, 0, 0.0, "keep", "kept by name")
    files, idle = survey(path, now)
    if path.is_dir() and (path / MARKER).exists():
        note = (path / MARKER).read_text(encoding="utf-8", errors="replace").strip()
        return Entry(path, files, idle, "keep", f"{MARKER}: {note.splitlines()[0] if note else 'no reason'}")
    row = row_of(name)
    if row:
        if row in open_ids:
            return Entry(path, files, idle, "keep", f"{row} is open")
        if row in closed:
            return Entry(path, files, idle, "delete", f"{row} is closed")
        return Entry(path, files, idle, "list", f"{row} is not in TRACKER or the archive")
    if idle >= idle_days:
        verdict = "delete" if delete_idle else "list"
        return Entry(path, files, idle, verdict, f"no row; unchanged for {idle:.0f} days")
    return Entry(path, files, idle, "keep", f"no row; changed {idle:.1f} days ago")


def remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("folders", nargs="+", type=Path)
    parser.add_argument("--idle-days", type=float, default=14.0)
    parser.add_argument("--delete-idle", action="store_true",
                        help="also delete untied entries idle for --idle-days (run-scratch folders only)")
    parser.add_argument("--keep", action="append", default=[], help="an entry name never to delete")
    parser.add_argument("--apply", action="store_true", help="delete (otherwise list only)")
    args = parser.parse_args(argv)

    open_ids, closed = row_sets()
    now = time.time()
    to_delete: list[Entry] = []
    flagged = 0
    for folder in args.folders:
        if not folder.is_dir():
            print(f"{folder}: not a folder, skipped")
            continue
        for path in sorted(folder.iterdir()):
            e = judge(path, open_ids, closed, idle_days=args.idle_days,
                      delete_idle=args.delete_idle, keep=set(args.keep), now=now)
            print(f"{e.verdict:6} {e.files:>7} files  {e.path}  ({e.reason})")
            if e.verdict == "delete":
                to_delete.append(e)
            elif e.verdict == "list":
                flagged += 1
    total = sum(e.files for e in to_delete)
    print(f"{len(to_delete)} entr{'y' if len(to_delete) == 1 else 'ies'} to delete ({total} files); "
          f"{flagged} listed for a look")
    if not args.apply:
        if to_delete:
            print("dry run: rerun with --apply to delete them")
        return 0
    for e in to_delete:
        remove(e.path)
        print(f"deleted {e.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
