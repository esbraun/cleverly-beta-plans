"""Read the row files and print the shared views built from them.

One fact has one file, so pull requests on different rows never edit the same lines:

``rows/<ID>/row.md``
    One open row: title, priority, status, owner, next step, its fix-table entries and its log.
``handoffs/batches/<letter>.md``
    One batch of small audit rows: its rows, owner and status.
``queue/<n>.md``
    One item of the local Study queue.
``archive/closed/<date>-<ID>.md``
    One closed row: its index line and what its ``row.md`` held.

Usage::

    python tools/tracker.py              # every open row, the queue, batches, fixes, recent log
    python tools/tracker.py X207 X311    # only these rows
    python tools/tracker.py --free       # rows and batches nobody owns, in priority order
    python tools/tracker.py --closed     # the archive index, newest first
    python tools/tracker.py --out DIR    # write TRACKER.md and ARCHIVE.md for the web copy

Nothing here is committed to ``main``: the ``tracker-view`` workflow publishes the output on the
``tracker-view`` branch after each merge.

Standard library only.
"""

from __future__ import annotations

import argparse
import posixpath
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOB = "https://github.com/esbraun/cleverly-beta-plans/blob/main/"

LINK = re.compile(r"(\]\()([^)\s]+)(\))")
LINK_TEXT = re.compile(r"\[([^\]]*)\]\([^)]*\)")
DATE = re.compile(r"\b(\d{4}-\d\d-\d\d)\b")

#: Keys of each file type: (required, optional). ``*`` keys may repeat.
ROW_KEYS = (("title", "status", "owner", "next"), ("order", "priority", "hold", "fix*", "scaling*", "feature*"))
BATCH_KEYS = (("area", "rows", "shared", "owner", "status"), ())
QUEUE_KEYS = (("study", "branch", "command", "budget", "reading", "status"), ())
CLOSED_KEYS = (("completed", "row", "title", "prs", "commit"), ())

#: The tables a repeated ``row.md`` key feeds: key -> (heading, header cells).
RANKED = {
    "fix": ("Fix table", ("rank", "row", "what it covers", "closes when", "depends on")),
    "scaling": ("Scaling at wide p", ("rank", "row", "chokepoints", "why this rank")),
    "feature": ("Features", ("rank", "tier", "item", "note")),
}
OPEN_HEADER = ("order", "row", "status", "owner", "next step")
QUEUE_HEADER = ("#", "row / study", "branch @ commit", "command", "budget", "reading", "status")
BATCH_HEADER = ("batch", "area", "rows", "shared files and order", "owner", "status")
INDEX_HEADER = ("completed", "row", "title", "cleverly-tmle PRs", "files at")

#: The lowest number each kind of new ID may take: every number below was used or reserved before
#: 2026-12-22, some only in cleverly-tmle's roadmap.
ID_FLOOR = {"X": 313, "F": 44, "Fix-": 22}
QUEUE_FLOOR = 84

#: Log lines the full view shows; every line stays in its row's file.
RECENT_LOG = 40


class FormatError(ValueError):
    """A tracker file that does not parse; the message says what to fix."""


@dataclass
class Record:
    """One parsed file: its name-derived ID, its header fields and the text below the header."""

    id: str
    path: str
    fields: dict[str, list[str]]
    body: str = ""
    problems: list[str] = field(default_factory=list)

    def get(self, key: str) -> str:
        return self.fields.get(key, [""])[0]


def parse(text: str) -> tuple[dict[str, list[str]], str]:
    """Split ``text`` into its ``---`` header (``key: value`` lines) and its body."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FormatError("must start with a `---` line")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise FormatError("has no closing `---` line") from None
    fields: dict[str, list[str]] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        m = re.match(r"([a-z]+):(?:\s+(.*))?$", line)
        if not m:
            raise FormatError(f"header line is not `key: value` (keep each value on one line): {line[:60]}")
        fields.setdefault(m.group(1), []).append((m.group(2) or "").strip())
    return fields, "\n".join(lines[end + 1:]).strip("\n")


#: One log entry, on one line.
LOG_LINE = re.compile(r"- \d{4}-\d\d-\d\d\b")


def check_body(body: str, has_log: bool) -> list[str]:
    """What in the text below the header no view would show, conflict markers included."""
    lines = [line for line in body.splitlines() if line.strip()]
    if has_log and lines[:1] == ["## Log"]:
        lines = [line for line in lines[1:] if not LOG_LINE.match(line)]
        want = "after `## Log` each line is one entry, `- YYYY-MM-DD: ...`; put detail in progress.md"
    else:
        want = "only `## Log` may follow the header" if has_log else "nothing may follow the header"
    return [f"{want}: {line[:60]}" for line in lines[:3]]


def dump(fields: dict[str, list[str]], body: str = "") -> str:
    head = "\n".join(f"{k}: {v}".rstrip() for k, values in fields.items() for v in values)
    return f"---\n{head}\n---\n" + (f"\n{body.strip(chr(10))}\n" if body.strip() else "")


def check(record: Record, keys: tuple[tuple[str, ...], tuple[str, ...]]) -> list[str]:
    """What is wrong with a record's header."""
    required, optional = keys
    known = {k.rstrip("*") for k in required + optional}
    repeat = {k[:-1] for k in optional if k.endswith("*")}
    out = [f"missing `{k}:`" for k in required if not record.get(k)]
    out += [f"unknown key `{k}:`" for k in record.fields if k not in known]
    out += [f"`{k}:` appears twice" for k, v in record.fields.items() if len(v) > 1 and k not in repeat]
    for k, values in record.fields.items():
        if k in RANKED and k in known:
            want = len(RANKED[k][1])
            out += [f"`{k}:` needs {want} cells separated by ` | `" for v in values if len(cells(v)) != want]
        elif any(re.search(r"(?<!\\)\|", v) for v in values):
            out.append(f"`{k}:` holds a bare `|`; write `\\|`")
    return out


def cells(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def move_links(text: str, src: str, dst: str) -> str:
    """Rewrite relative links written for a file in folder ``src`` so they work from ``dst``."""
    def fix(m: re.Match[str]) -> str:
        target = m.group(2)
        if target.startswith("#") or re.match(r"[a-z]+:", target):
            return m.group(0)
        path, sep, anchor = target.partition("#")
        full = posixpath.normpath(posixpath.join(src, path))
        return m.group(1) + posixpath.relpath(full, dst or ".") + sep + anchor + m.group(3)
    return LINK.sub(fix, text)


def load(root: Path, pattern: str, keys: tuple, name=lambda p: p.stem) -> list[Record]:
    """Every file matching ``pattern``. A broken file is returned with its problems, not raised."""
    out = []
    for path in sorted(root.glob(pattern)):
        rel = path.relative_to(root).as_posix()
        try:
            fields, body = parse(path.read_text(encoding="utf-8-sig"))
        except (FormatError, UnicodeDecodeError) as err:
            out.append(Record(name(path), rel, {}, "", [str(err)]))
            continue
        record = Record(name(path), rel, fields, body)
        record.problems = check(record, keys)
        if keys is not CLOSED_KEYS:
            record.problems += check_body(body, has_log=keys is ROW_KEYS)
        folder = posixpath.dirname(rel)
        record.fields = {k: [move_links(v, folder, "") for v in vs] for k, vs in fields.items()}
        record.body = move_links(body, folder, "")
        out.append(record)
    return out


def natural(text: str) -> list:
    """Sort key that reads digit runs as numbers: ``S2`` before ``S10``, ``9`` before ``9f``."""
    return [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.findall(r"\d+|\D+", text)]


def rows(root: Path = ROOT) -> list[Record]:
    """The open rows: old rows by order number, then newer ones by ID."""
    found = load(root, "rows/*/row.md", ROW_KEYS, name=lambda p: p.parent.name)
    return sorted(found, key=lambda r: (not r.get("order"), natural(r.get("order")), natural(r.id)))


def open_ids(root: Path = ROOT) -> set[str]:
    return {p.parent.name for p in root.glob("rows/*/row.md")}


def batches(root: Path = ROOT) -> list[Record]:
    return load(root, "handoffs/batches/*.md", BATCH_KEYS)


def queue(root: Path = ROOT) -> list[Record]:
    return sorted(load(root, "queue/*.md", QUEUE_KEYS), key=lambda r: natural(r.id))


def closed(root: Path = ROOT) -> list[list[str]]:
    """Index cells of every closed row, newest first: ``archive/closed/`` and the frozen INDEX.md."""
    new = [[r.get(k) for k in ("completed", "row", "title", "prs", "commit")]
           for r in load(root, "archive/closed/*.md", CLOSED_KEYS) if not r.problems]
    old = []
    index = root / "archive" / "INDEX.md"
    if index.is_file():
        for line in index.read_text(encoding="utf-8").splitlines():
            row = cells(line.strip().strip("|"))
            if line.startswith("|") and DATE.fullmatch(row[0]):
                old.append(row)
    return sorted(new, key=lambda r: (r[0], natural(r[1])), reverse=True) + old


def log_lines(record: Record) -> list[str]:
    """The ``- `` lines under the record's ``## Log`` heading."""
    m = re.search(r"^## Log\n(.*?)(?=^## |\Z)", record.body + "\n", re.M | re.S)
    return [line for line in m.group(1).splitlines() if line.startswith("- ")] if m else []


def next_ids(root: Path = ROOT, taken: set[str] = frozenset()) -> dict[str, str]:
    """The next free ID of each kind, given the open rows, the closed rows and ``taken``."""
    used = open_ids(root) | {r[1] for r in closed(root)} | set(taken)
    out = {}
    for kind, floor in ID_FLOOR.items():
        numbers = [int(m.group(1)) for i in used if (m := re.match(rf"{kind}(\d+)(?!\d)", i))]
        out[kind] = f"{kind}{max([floor - 1, *numbers]) + 1}"
    return out


def next_queue(root: Path = ROOT) -> int:
    numbers = [int(p.stem) for p in root.glob("queue/*.md") if p.stem.isdigit()]
    return max([QUEUE_FLOOR - 1, *numbers]) + 1


# --------------------------------------------------------------------------------------------
# Views
# --------------------------------------------------------------------------------------------


def table(header: tuple[str, ...], body: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header),
            *("| " + " | ".join(r) + " |" for r in body)]


def row_cells(r: Record) -> list[str]:
    status = f"ON HOLD ({r.get('hold')}). {r.get('status')}" if r.get("hold") else r.get("status")
    return [r.get("order") or "-", f"{r.id} {r.get('title')}", status, r.get("owner"), r.get("next")]


def queue_cells(r: Record) -> list[str]:
    return [r.id, *(r.get(k) for k in QUEUE_KEYS[0])]


def batch_cells(r: Record) -> list[str]:
    return [r.id, *(r.get(k) for k in BATCH_KEYS[0])]


def ranked_rows(found: list[Record], key: str) -> list[list[str]]:
    return sorted((cells(v) for r in found for v in r.fields.get(key, [])), key=lambda c: (not c[0].startswith("S"), natural(c[0])))


def is_free(r: Record) -> bool:
    """Nobody owns it, and its status does not open with a word that says it cannot start."""
    return (r.get("owner").startswith("none")
            and re.match(r"(parked|blocked)\b", r.get("status"), re.I) is None)


def free_line(r: Record) -> str:
    """``X188 Title``, with the status when that is more than "queued": it may name a condition."""
    text = r.id + " " + LINK_TEXT.sub(r"\1", r.get("title"))
    status = r.get("status")
    return text if re.fullmatch(r"S[1-4] \S+ (fix|docs) queued", status) else f"{text} ({status})"


def table_rank(r: Record) -> tuple:
    """Where the row stands in the fix table, then the scaling table, then the features."""
    for place, key in enumerate(RANKED):
        if r.get(key):
            return (place, natural(cells(r.get(key))[0]))
    return (len(RANKED), natural(r.id))


def render_free(root: Path = ROOT) -> str:
    """What can be claimed now, in the order TRACKER.md's priority section sets."""
    found, groups = rows(root), batches(root)
    batched = {i for b in groups for i in re.findall(r"[A-Z][A-Za-z]*-?\d+", b.get("rows"))}
    out = ["## Free to claim", ""]
    free = [r for r in found if is_free(r) and r.id not in batched]
    for level in ("S1", "S2", "S3", "S4"):
        # ``S3.1`` before ``S3.2`` before a plain ``S3``.
        here = sorted((r for r in free if r.get("priority").split(".")[0] == level),
                      key=lambda r: ("." not in r.get("priority"), natural(r.get("priority")), natural(r.id)))
        out += [f"- {level}: {free_line(r)}" for r in here]
    out += [f"- Batch {b.id} ({b.get('area')}): {b.get('rows')}" for b in groups
            if b.get("owner") == "none" and b.get("status") == "free"]
    out += [f"- By the ranked tables: {free_line(r)} Next: {r.get('next')}"
            for r in sorted(free, key=table_rank) if not r.get("priority")]
    return "\n".join(out) + "\n"


def render(root: Path = ROOT, only: set[str] | None = None) -> str:
    """The tracker as Markdown, links relative to the repo root. ``only`` limits it to some rows."""
    found = rows(root)
    items = queue(root)
    if only is not None:
        found = [r for r in found if r.id in only]
        items = [q for q in items if set(q.get("study").split()[:1]) & only]
    out = ["# Open work", "", "Generated by `python tools/tracker.py` from the row files. Never edit or commit this "
           "text: edit `rows/<ID>/row.md`.", ""]
    if only is None:
        out += [render_free(root)]
    out += ["## Open rows", "", *table(OPEN_HEADER, [row_cells(r) for r in found]), ""]
    for key, (heading, header) in RANKED.items():
        ranked = ranked_rows(found, key)
        if ranked:
            out += [f"## {heading}", "", *table(header, ranked), ""]
    if only is None:
        out += ["## Batches", "", *table(BATCH_HEADER, [batch_cells(b) for b in batches(root)]), ""]
    if items or only is None:
        out += ["## Study queue", "", *table(QUEUE_HEADER, [queue_cells(q) for q in items]), ""]
    log = [(DATE.search(line).group(1) if DATE.search(line) else "", line) for r in found for line in log_lines(r)]
    log.sort(key=lambda x: x[0])  # stable: a row's own lines keep their order within a day
    lines = [line for _, line in log]
    if only is None:
        ids = next_ids(root)
        out += ["## IDs", "", "Next free: " + ", ".join(f"**{i}**" for i in ids.values())
                + f", queue **{next_queue(root)}**. `python tools/plans.py new-row X --title \"...\" --owner \"...\"` takes one.", ""]
        if len(lines) > RECENT_LOG:
            lines = [f"The newest {RECENT_LOG} of {len(lines)} lines; the rest are in the row files.", ""] + lines[-RECENT_LOG:]
    out += ["## Log", "", *lines]
    return "\n".join(out).rstrip("\n") + "\n"


def render_closed(root: Path = ROOT) -> str:
    return "\n".join(["# Closed rows", "", "Generated by `python tools/tracker.py --closed`. Read a closed row's files with "
                      "`git show <files at>:<path>`.", "", *table(INDEX_HEADER, closed(root))]) + "\n"


def absolute(text: str) -> str:
    """Turn root-relative links into links to ``main`` on GitHub."""
    return LINK.sub(lambda m: m.group(0) if re.match(r"[a-z]+:|#", m.group(2))
                    else m.group(1) + BLOB + m.group(2) + m.group(3), text)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # a Windows console may not default to UTF-8
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("ids", nargs="*", help="print only these rows")
    parser.add_argument("--free", action="store_true", help="what nobody owns, in priority order")
    parser.add_argument("--closed", action="store_true", help="the index of closed rows")
    parser.add_argument("--out", type=Path, help="write TRACKER.md and ARCHIVE.md into this folder")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "TRACKER.md").write_text(absolute(render(args.root)), encoding="utf-8")
        (args.out / "ARCHIVE.md").write_text(absolute(render_closed(args.root)), encoding="utf-8")
        return 0
    if args.closed:
        print(render_closed(args.root), end="")
    elif args.free:
        print(render_free(args.root), end="")
    else:
        missing = set(args.ids) - open_ids(args.root)
        if missing:
            print(f"not an open row: {', '.join(sorted(missing))} (closed rows: --closed)", file=sys.stderr)
            return 1
        print(render(args.root, set(args.ids) or None), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
