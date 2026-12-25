"""Routine moves in the plans repo, so the right action is one command.

Usage::

    python tools/plans.py new-row X --title "Short title" --owner "thread"   # or F, or Fix
    python tools/plans.py new-row RELEASE-0.2.13 --title "PyPI release" --owner "thread"
    python tools/plans.py renumber X313
    python tools/plans.py close-row X91 --prs "#580, #585, #586" [--date 2026-11-20] [--dry-run] [--force]

``new-row`` makes ``rows/<ID>/row.md`` and ``progress.md``. Given a kind, it takes the next free
number, counting plans ``main`` and the open plans pull requests. The number is yours once the
pull request that adds ``row.md`` merges: two that took one number conflict on that file, and
``renumber`` moves the later one to the next free number.

``close-row`` writes ``archive/closed/<date>-<ID>.md`` (the row's index line, with the current HEAD
as the commit that still holds its files, and its row, queue items and log), prints the
``Scratch:`` lines of the row's files, and deletes the files (``rows/<ID>/``, its queue items, its
handoff). It stops before deleting a file that another file still names, unless ``--force``: move
what an open row still needs into ``rows/<that row>/`` first.

After either, run ``python tools/plans_check.py`` and commit. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plans_check  # noqa: E402
import tracker  # noqa: E402

ROOT = plans_check.ROOT
REPO = "esbraun/cleverly-beta-plans"


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, encoding="utf-8",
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


def ids_in_open_prs() -> set[str]:
    """Row IDs that open plans pull requests add. Needs ``gh``; without it, a clash shows as a conflict."""
    def api(path: str) -> list[dict]:
        out = subprocess.run(["gh", "api", f"repos/{REPO}/{path}"], capture_output=True, encoding="utf-8",
                             check=True, timeout=30).stdout
        return json.loads(out)
    found: set[str] = set()
    try:
        for pull in api("pulls?state=open&per_page=100"):
            for page in range(1, 4):  # a batch of study records can fill a page before rows/X..../row.md
                files = api(f"pulls/{pull['number']}/files?per_page=100&page={page}")
                found.update(m.group(1) for f in files if f["status"] in ("added", "renamed")
                             and (m := re.fullmatch(r"rows/([^/]+)/row\.md", f["filename"])))
                if len(files) < 100:
                    break
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
        print(f"note: could not read the open pull requests ({type(err).__name__}); "
              "if another one took this number, run renumber", file=sys.stderr)
    return found


def ids_on_main() -> set[str]:
    """Row IDs on ``origin/main``, open or closed, which this branch may not have yet."""
    try:
        git("fetch", "-q", "origin", "main")
        names = git("ls-tree", "-r", "--name-only", "origin/main", "--", "rows", "archive/closed").splitlines()
    except (OSError, subprocess.SubprocessError):
        print("note: could not fetch origin/main; using this checkout", file=sys.stderr)
        return set()
    found = {n.split("/")[1] for n in names if re.fullmatch(r"rows/[^/]+/row\.md", n)}
    return found | {m.group(1) for n in names
                    if (m := re.fullmatch(r"archive/closed/\d{4}-\d\d-\d\d-(.+?)(?:_\d+)?\.md", n))}


def free_id(kind: str) -> str:
    return tracker.next_ids(ROOT, ids_on_main() | ids_in_open_prs())[kind]


def check_new_id(row_id: str) -> None:
    if not plans_check.ROW_ID.fullmatch(row_id):
        raise SystemExit(f"{row_id!r} is not a row ID: use X, F or Fix for the next free number, or an ID "
                         "like X313, Fix-22 or RELEASE-0.2.13")
    if (ROOT / "rows" / row_id / "row.md").exists() or row_id in ids_on_main() - {r[1] for r in tracker.closed(ROOT)}:
        raise SystemExit(f"{row_id} is already a row")


def new_row(row_id: str, title: str, owner: str) -> None:
    kind = {"X": "X", "F": "F", "Fix": "Fix-"}.get(row_id)
    if kind:
        row_id = free_id(kind)
    else:
        check_new_id(row_id)
    word = "reopened" if row_id in {r[1] for r in tracker.closed(ROOT)} else "opened"
    folder = ROOT / "rows" / row_id
    folder.mkdir(parents=True, exist_ok=True)
    fields = {"title": [title], "status": ["claimed" if owner != "none" else "free"], "owner": [owner], "next": ["plan"]}
    (folder / "row.md").write_text(tracker.dump(fields, f"## Log\n\n- {dt.date.today()}: {row_id} {word}."),
                                   encoding="utf-8")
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
    print(f"made rows/{row_id}/. Land it through a plans PR now: {row_id} is yours once that merges.")


def renumber(old: str, new: str | None) -> None:
    """Move ``rows/<old>/`` to a free ID and rename the ID inside its files."""
    if (ROOT / git("rev-parse", "--git-path", "MERGE_HEAD")).exists() or git("ls-files", "-u", "--", f"rows/{old}"):
        raise SystemExit("a merge or rebase is in progress and rows/" + old + "/ may mix two rows. Run "
                         "`git merge --abort` (or `git rebase --abort`), then renumber, commit, and merge main again")
    source = ROOT / "rows" / old
    if not source.is_dir():
        raise SystemExit(f"rows/{old}/ does not exist")
    if new is None:
        m = re.fullmatch(r"(X|F|Fix-)\d+", old)
        if not m:
            raise SystemExit(f"{old} is not an X, F or Fix number; name the new ID with --to")
        new = free_id(m.group(1))
    else:
        check_new_id(new)
        if new in {r[1] for r in tracker.closed(ROOT)}:
            raise SystemExit(f"{new} belongs to a closed row")
    target = ROOT / "rows" / new
    if target.exists():
        raise SystemExit(f"rows/{new}/ already exists")
    source.rename(target)
    word = re.compile(rf"(?<![A-Za-z0-9-]){re.escape(old)}(?![0-9A-Za-z])")
    for path in sorted(target.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if word.search(text):
            path.write_text(word.sub(new, text), encoding="utf-8")
    print(f"moved rows/{old}/ to rows/{new}/. Commit, then merge main. Rename {old} anywhere else you used it.")


def still_cited(files: list[Path]) -> dict[str, list[str]]:
    """For each file about to be deleted, the live files that still name it.

    Live files are the guide, other rows' folders, handoffs, queue items and root files. Closed records (archive/, external-review/) may
    keep naming a deleted file: the INDEX commit still holds it.
    """
    doomed = {f.relative_to(ROOT).as_posix() for f in files}
    readers = [n for n in plans_check.tracked_or_present(ROOT)
               if n not in doomed and n.endswith(".md")
               and (n.startswith(("guide/", "rows/", "handoffs/", "queue/")) or "/" not in n)
               and not any(n.startswith(d.rstrip("/") + "/") for d in doomed)]
    texts: dict[str, str] = {}
    for reader in readers:
        try:
            texts[reader] = (ROOT / reader).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
    linked = {reader: {posixpath.normpath(posixpath.join(posixpath.dirname(reader), m.group(2).partition("#")[0]))
                       for m in tracker.LINK.finditer(text)} for reader, text in texts.items()}
    out: dict[str, list[str]] = {}
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        pattern, short = citation_pattern(rel), rel.removeprefix("rows/")
        for reader, text in texts.items():
            # The substring test is cheap and any match needs it; the pattern alone took 20 minutes
            # on a row with thousands of files.
            if (short in text and pattern.search(text)) or rel in linked[reader]:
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
    row = next((r for r in tracker.rows(ROOT) if r.id == row_id), None)
    if row is None:
        raise SystemExit(f"{row_id} is not an open row (no rows/{row_id}/row.md)")
    if row.problems:
        raise SystemExit(f"{row.path}: {'; '.join(row.problems)}")
    if row.get("hold"):
        raise SystemExit(f"{row_id} is on hold: {row.get('hold')} (guide/process.md, \"Holds\")")
    items = [q for q in tracker.queue(ROOT) if q.get("study").split()[:1] == [row_id]]
    files = row_files(row_id) + [ROOT / q.path for q in items]
    cited = still_cited(files)
    if cited and not force:
        for name, readers in cited.items():
            print(f"  {name} is still named by: {', '.join(readers)}")
        raise SystemExit("close-row stopped: move what an open row still needs into its rows/<ID>/ "
                         "folder and update the reference, or pass --force")
    head = git("rev-parse", "--short=7", "HEAD")
    log = tracker.log_lines(row)
    print(f"{row_id}: {len(items)} queue item(s), {len(log)} log line(s) to the archive; "
          f"{len(files)} file(s) to delete; files at {head}")
    for f in files:
        print("  delete", f.relative_to(ROOT))
    scratch = scratch_lines(files)
    print("scratch the row's files name (delete each that still exists, guide/studies.md "
          "\"Scratch and caches\"):" if scratch else "no Scratch: lines in the row's files")
    for line in scratch:
        print("  " + line)
    if dry_run:
        return

    body = tracker.table(tracker.OPEN_HEADER, [tracker.row_cells(row)])
    for key, (_, header) in tracker.RANKED.items():
        if row.fields.get(key):
            body += ["", *tracker.table(header, tracker.ranked_rows([row], key))]
    if items:
        body += ["", *tracker.table(tracker.QUEUE_HEADER, [tracker.queue_cells(q) for q in items])]
    body += ["", *log]
    folder = ROOT / "archive" / "closed"
    folder.mkdir(parents=True, exist_ok=True)
    fields = {"completed": [date], "row": [row_id], "title": [tracker.LINK_TEXT.sub(r"\1", row.get("title"))],
              "prs": [prs or "none"], "commit": [head]}
    record = folder / f"{date}-{row_id}.md"
    count = 1
    while record.exists():  # a reopened row that closes again the same day
        count += 1
        record = folder / f"{date}-{row_id}_{count}.md"
    text = tracker.move_links("\n".join(body), "", "archive/closed")
    record.write_text(tracker.dump(fields, text), encoding="utf-8")

    for f in files:
        if f.is_dir():
            shutil.rmtree(f)
        elif f.exists():
            f.unlink()
    if (ROOT / "rows" / row_id).exists():
        shutil.rmtree(ROOT / "rows" / row_id)
    untrack([*files, ROOT / "rows" / row_id])
    print(f"wrote {record.relative_to(ROOT)}; review `git diff --stat HEAD`, run `python tools/plans_check.py`, "
          "then commit")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    n = sub.add_parser("new-row", help="open a row")
    n.add_argument("row_id", help="X, F or Fix for the next free number, or a full ID")
    n.add_argument("--title", required=True)
    n.add_argument("--owner", required=True, help="the thread or agent that claims it, or none")
    r = sub.add_parser("renumber", help="move a row whose number another PR took first")
    r.add_argument("row_id")
    r.add_argument("--to", help="the new ID (default: the next free number)")
    c = sub.add_parser("close-row", help="close a finished row")
    c.add_argument("row_id")
    c.add_argument("--prs", default="", help='cleverly-tmle PRs, for example "#580, #585"')
    c.add_argument("--date", default=dt.date.today(), type=dt.date.fromisoformat)
    c.add_argument("--dry-run", action="store_true")
    c.add_argument("--force", action="store_true", help="delete files that other files still name")
    args = parser.parse_args(argv)
    if args.command == "new-row":
        new_row(args.row_id, args.title, args.owner)
    elif args.command == "renumber":
        renumber(args.row_id, args.to)
    else:
        close_row(args.row_id, args.prs, str(args.date), args.dry_run, args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
