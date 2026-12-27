"""Check that the plans repo is in order.

This script is the single definition of "in order" for this repo. The ``plans-check`` CI job,
the Claude Code hooks under ``.claude/hooks/`` and the weekly hygiene check all run it, so a rule
added here is enforced everywhere at once. ``README.md`` ("Keeping this repo in order") states
the rules in prose.

Usage::

    python tools/plans_check.py            # check the working tree; exit 1 on any error
    python tools/plans_check.py --warn-only
    python tools/plans_check.py --json     # machine-readable findings (used by the hooks)

Standard library only, so it runs on any machine with Python 3.9 or later.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

#: Files allowed at the root.
ROOT_FILES = {
    "README.md",
    "TRACKER.md",
    "cloud-setup.sh",
    ".gitignore",
    ".gitattributes",
    ".lean-checkout",
}

#: Folders allowed at the root.
ROOT_DIRS = {
    "guide",
    "rows",
    "archive",
    "external-review",
    "handoffs",
    "queue",
    "tools",
    ".claude",
    ".github",
}

#: Pointers left at the old entry files for one week after the 2026-11-11 reorganization.
POINTERS = {"HANDOFF.md", "AGENT-BRIEF.md", "STEP-PROMPTS.md", "PRIORITIES.md"}
POINTERS_EXPIRE = dt.date(2026, 11, 19)

#: Rows open before 2026-11-11 keep their files at the root until they close. Each entry maps a
#: TRACKER row id to the root names (prefixes) its files use. Once the row leaves TRACKER's open
#: rows, its root files become errors, so this list shrinks by itself. Never add an entry: new
#: rows use ``rows/<ID>/``.
LEGACY_ROWS = {
    "X91": ("X91-", "x91-", "separable-fallback"),
}

#: Files the guide needs.
GUIDE_FILES = (
    "rules.md",
    "process.md",
    "studies.md",
    "science.md",
    "environment.md",
    "step-prompts.md",
    "decisions.md",
)

#: Handoff names that are thread roles or shared lists rather than row ids.
HANDOFF_ROLES = {"TEMPLATE", "batches", "queue", "research", "coordinator", "release"}

#: A table row about a row, queue item or batch. TRACKER.md and handoffs/batches.md hold none, or
#: PRs on different rows would collide there again.
STATE_LINE = re.compile(r"^\|\s*(?:-|S?\d+(?:\.\d+)?[a-z]?|[A-Z]|(?:X|F|Fix-)\d+.*?)\s*\||^[-*] \d{4}-\d\d-\d\d|^Next free:|^[<=>]{7}")
ROW_ID = re.compile(r"(?:X|F|Fix-|[A-Z]+-?)\d[\w.]*")
#: archive/INDEX.md is frozen: a later close writes its own file in archive/closed/.
FROZEN_INDEX_ROWS = 220

#: Size budgets in bytes or lines.
TRACKER_MAX_BYTES = 16_000
ROW_MAX_BYTES = 8_000
README_MAX_LINES = 200
#: Every session pays for what it reads here on each later turn, so a guide file that outgrows its
#: budget is tightened or split, not raised.
RULES_MAX_BYTES = 6_000
GUIDE_MAX_BYTES = 32_000

#: A status that means the row or queue item is finished and belongs in the archive.
FINISHED = re.compile(r"^\s*\**\s*(DONE|MERGED|FOLDED|WITHDRAWN|REGISTERED|done|merged|registered)\b")

#: Superseded rules that must not come back into the forward-looking files. Each pattern names
#: why it is wrong.
BANNED = (
    (re.compile(r"gh pr (merge|create|view)"), "GraphQL porcelain is refused; use `gh api` REST (guide/environment.md)"),
    (re.compile(r"GitHub MCP tools for|`(push_files|get_job_logs)` tool"), "the GitHub MCP tools are retired (2026-11-30); use `gh api` REST (guide/environment.md)"),
    (re.compile(r"agent/beta-"), "branches are the harness branches, not agent/beta-<id>"),
    (re.compile(r"\b(Opus|Sonnet|Haiku|Fable|Astra|GPT-\d)\b"), "name a tier, not a model: plans serves any coding agent (Eric, 2026-12-24; guide/rules.md \"Models and effort\")"),
    (re.compile(r"\b(AGENT-BRIEF|HANDOFF|STEP-PROMPTS|PRIORITIES)\.md\b"), "replaced on 2026-11-11; link README.md or guide/ instead"),
    (re.compile(r"fast suite[^.]*in the background", re.I), "never the full or fast suite in a cloud session; CI runs it (guide/rules.md)"),
    (re.compile(r"push before going idle", re.I), "push after each meaningful step, not only before idling (Eric, 2026-11-30; guide/process.md \"Handoffs\")"),
    (re.compile(r"\bbeta milestone|\bB0 to B5\b|first beta", re.I), "no beta framing (Eric, 2026-11-04)"),
)

#: Files the banned-phrase check reads. History (archive/), external reports, row files and the
#: linear-remainder audit (a dated report) are exempt.
BANNED_SCOPE = ("README.md", "TRACKER.md", "guide/rules.md", "guide/process.md", "guide/studies.md", "guide/science.md",
                "guide/environment.md", "guide/step-prompts.md", "guide/decisions.md")

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
DATE = re.compile(r"\b(\d{4}-\d\d-\d\d)\b")


@dataclass(frozen=True)
class Finding:
    """One problem the check found.

    Parameters
    ----------
    path : str
        The file or folder, relative to the repo root.
    message : str
        What is wrong and what to do.
    level : str
        ``"error"`` fails the check; ``"warning"`` only reports.
    """

    path: str
    message: str
    level: str = "error"


def tracked_or_present(root: Path) -> list[str]:
    """Return the repo's files relative to ``root``: git's tracked and untracked, else a walk."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True, text=True, check=True, timeout=30,
        ).stdout
        names = [n for n in out.splitlines() if n and (root / n).exists()]
        if names:
            return names
    except (OSError, subprocess.SubprocessError):
        pass
    return [str(p.relative_to(root)).replace("\\", "/") for p in root.rglob("*")
            if p.is_file() and ".git" not in p.parts]


def table_rows(text: str, heading: str) -> list[list[str]]:
    """Return the cells of each data row of the first table under ``heading``."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == heading)
    except StopIteration:
        return []
    rows: list[list[str]] = []
    seen_table = False
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("|"):
            seen_table = True
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        elif seen_table and line.strip() and not line.startswith("|"):
            if rows:
                break
    return rows[1:] if rows else []


def legacy_owner(name: str) -> str | None:
    """The legacy row whose root prefix ``name`` uses, if any."""
    for row, prefixes in LEGACY_ROWS.items():
        if any(name.startswith(p) for p in prefixes):
            return row
    return None


def root_name_allowed(name: str, open_ids: set[str], today: dt.date) -> Finding | None:
    """Judge one root entry (a file name, or a folder name with a trailing slash)."""
    bare = name.rstrip("/")
    if name.endswith("/"):
        if bare in ROOT_DIRS:
            return None
    elif bare in ROOT_FILES:
        return None
    if bare in POINTERS:
        if today > POINTERS_EXPIRE:
            return Finding(bare, f"pointer expired on {POINTERS_EXPIRE}; delete it")
        return None
    owner = legacy_owner(bare)
    if owner is not None:
        if any(i == owner or i.startswith(owner) for i in open_ids):
            return None
        return Finding(bare, f"row {owner} is no longer open; close it with "
                             f"`python tools/plans.py close-row {owner}`, which deletes its root files")
    return Finding(bare, "not allowed at the root; a row's files go in rows/<ID>/ "
                         "(open the row with `python tools/plans.py new-row`)")


def check_root(files: list[str], open_ids: set[str], today: dt.date) -> list[Finding]:
    findings: list[Finding] = []
    entries: set[str] = set()
    for f in files:
        first, _, rest = f.partition("/")
        entries.add(first + "/" if rest else first)
    for name in sorted(entries):
        finding = root_name_allowed(name, open_ids, today)
        if finding is not None:
            findings.append(finding)
    return findings


def check_folders(root: Path, files: list[str], open_ids: set[str]) -> list[Finding]:
    findings: list[Finding] = []
    row_dirs = {f.split("/")[1] for f in files if f.startswith("rows/") and f.count("/") >= 2}
    for row in sorted(row_dirs):
        if row not in open_ids:
            findings.append(Finding(f"rows/{row}/", "has no row.md, so the row is not open; open it with "
                                                    f"`python tools/plans.py new-row {row} --title ... --owner ...`, or "
                                                    "delete the folder if the row closed"))
    for f in files:
        if f.startswith("rows/") and f.count("/") == 1:
            findings.append(Finding(f, "rows/ holds one folder per open row, rows/<ID>/, and no loose files"))
        if f.startswith("handoffs/") and f.count("/") == 1 and f.endswith(".md"):
            stem = Path(f).stem
            if stem not in HANDOFF_ROLES and stem not in open_ids:
                findings.append(Finding(f, "handoff of a row that is not open; delete it"))
        if (f.startswith("archive/") and f not in ("archive/INDEX.md", "archive/tracker-history.md")
                and not re.fullmatch(r"archive/closed/\d{4}-\d\d-\d\d-[^/]+\.md", f)):
            findings.append(Finding(f, "archive/ holds INDEX.md, tracker-history.md and "
                                       "closed/<date>-<ID>.md, which close-row writes"))
    for name in GUIDE_FILES:
        if f"guide/{name}" not in files:
            findings.append(Finding(f"guide/{name}", "missing guide file"))
    for page in sorted((root / "guide").glob("*.md")):
        size = page.stat().st_size
        budget = RULES_MAX_BYTES if page.name == "rules.md" else GUIDE_MAX_BYTES
        if size > budget:
            findings.append(Finding(f"guide/{page.name}", f"{size:,} bytes, over the {budget:,} budget; "
                                                     "tighten it or split off a narrower page"))
    return findings


def read_markdown(root: Path, path: Path, findings: list[Finding]) -> str:
    """Report the offending file and keep checking other files after a bad encoding."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        findings.append(Finding(path.relative_to(root).as_posix(), f"invalid UTF-8 at byte {exc.start}"))
        return ""


def check_tracker(root: Path) -> list[Finding]:
    """TRACKER.md and batches.md hold no row state, and every row, queue and batch file parses."""
    findings: list[Finding] = []
    path = root / "TRACKER.md"
    if not path.exists():
        findings.append(Finding("TRACKER.md", "missing"))
    elif (size := path.stat().st_size) > TRACKER_MAX_BYTES:
        findings.append(Finding("TRACKER.md", f"{size:,} bytes, over the {TRACKER_MAX_BYTES:,} budget"))
    for name in ("TRACKER.md", "handoffs/batches.md"):
        if not (root / name).exists():
            continue
        for number, line in enumerate(read_markdown(root, root / name, findings).splitlines(), 1):
            if STATE_LINE.match(line):
                findings.append(Finding(f"{name}:{number}", "no row state or log here since 2026-12-22: keep main's "
                                        "version of this file and put your change in rows/<ID>/row.md, "
                                        "queue/<n>.md or handoffs/batches/<letter>.md (guide/process.md, "
                                        "\"Row files\")"))
    rows = tracker.rows(root)
    for record in [*rows, *tracker.queue(root), *tracker.batches(root),
                   *tracker.load(root, "archive/closed/*.md", tracker.CLOSED_KEYS)]:
        findings += [Finding(record.path, p) for p in record.problems]
    recent = {c.get("row") for c in tracker.load(root, "archive/closed/*.md", tracker.CLOSED_KEYS)}
    for r in rows:
        if not ROW_ID.fullmatch(r.id):
            findings.append(Finding(r.path, f"{r.id!r} is not a row ID; name the folder X313, F44, Fix-22 or RELEASE-0.2.13"))
        if FINISHED.match(r.get("status")):
            findings.append(Finding(r.path, f"reads finished; close it with `python tools/plans.py close-row {r.id}`"))
        if not re.fullmatch(r"(S[1-4](\.\d+)?)?", r.get("priority")):
            findings.append(Finding(r.path, "`priority:` is S1 to S4, or S3.1 to go before a plain S3, or absent"))
        if r.id in recent and "reopened" not in "\n".join(tracker.log_lines(r)):
            findings.append(Finding(r.path, f"{r.id} belongs to a closed row (archive/closed/); take a free number with "
                                            f"`python tools/plans.py renumber {r.id}`, or log that the row reopened"))
        size = (root / r.path).stat().st_size
        if size > ROW_MAX_BYTES:
            findings.append(Finding(r.path, f"{size:,} bytes, over the {ROW_MAX_BYTES:,} budget; it holds the current "
                                            "state and one log line per claim, decision, merge or close. Move "
                                            "detail to progress.md"))
    for q in tracker.queue(root):
        if not q.id.isdigit():
            findings.append(Finding(q.path, "name a queue item queue/<number>.md"))
        if FINISHED.match(q.get("status")):
            findings.append(Finding(q.path, "reads finished; delete the file in the PR that registers its result"))
    return findings


def check_index(root: Path) -> list[Finding]:
    path = root / "archive" / "INDEX.md"
    if not path.exists():
        return [Finding("archive/INDEX.md", "missing")]
    findings: list[Finding] = []
    dates: list[str] = []
    commits: set[str] = set()
    for line in read_markdown(root, path, findings).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells and DATE.fullmatch(cells[0] or ""):
            dates.append(cells[0])
            if len(cells) >= 5 and re.fullmatch(r"[0-9a-f]{7,40}", cells[-1]):
                commits.add(cells[-1])
    if len(dates) != FROZEN_INDEX_ROWS:
        findings.append(Finding("archive/INDEX.md", f"has {len(dates)} rows, not the {FROZEN_INDEX_ROWS} it was frozen "
                                                    "with; keep main's version, and close a row with "
                                                    "`python tools/plans.py close-row <ID>`, which writes its "
                                                    "own file in archive/closed/"))
    commits |= {r.get("commit") for r in tracker.load(root, "archive/closed/*.md", tracker.CLOSED_KEYS)
                if re.fullmatch(r"[0-9a-f]{7,40}", r.get("commit"))}
    # Keep the pre-PR check cheap even with hundreds of archive entries. Peel each
    # name as before so that a blob or tree cannot satisfy the commit check.
    names = sorted(commits)
    if names:
        try:
            result = subprocess.run(
                ["git", "-C", str(root), "cat-file", "--batch-check=%(objecttype)"],
                input="".join(f"{name}^{{commit}}\n" for name in names),
                text=True, capture_output=True, timeout=30, check=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            findings.append(Finding("archive/INDEX.md", f"cannot check archive commits: {exc}", "warning"))
        else:
            types = result.stdout.splitlines()
            for i, name in enumerate(names):
                if i >= len(types) or types[i] != "commit":
                    findings.append(Finding("archive/INDEX.md", f"commit {name} not found (shallow clone?)", "warning"))
    return findings


def heading_slugs(text: str) -> set[str]:
    """GitHub-style anchors of a Markdown file's headings."""
    slugs = set()
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            s = re.sub(r"[^\w\- ]", "", m.group(1).strip().lower()).replace(" ", "-")
            slugs.add(s)
    return slugs


def check_links(root: Path, files: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    scope = [f for f in files if f.endswith(".md") and (
        f in ("README.md", "TRACKER.md") or f.startswith(("guide/", "archive/INDEX", "handoffs/batches", "queue/"))
        or re.fullmatch(r"rows/[^/]+/row\.md", f))]
    for f in scope:
        text = read_markdown(root, root / f, findings)
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:", target) or target.startswith("#") and not target[1:]:
                continue
            path_part, _, anchor = target.partition("#")
            dest = (root / f).parent / path_part if path_part else root / f
            if path_part and not dest.exists():
                findings.append(Finding(f, f"broken link: {target}"))
                continue
            if anchor and dest.is_file() and dest.suffix == ".md":
                if anchor not in heading_slugs(read_markdown(root, dest, findings)):
                    findings.append(Finding(f, f"link to a missing heading: {target}"))
    return findings


def check_banned(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for f in BANNED_SCOPE:
        path = root / f
        if not path.exists():
            continue
        for number, line in enumerate(read_markdown(root, path, findings).splitlines(), 1):
            for pattern, why in BANNED:
                if pattern.search(line):
                    findings.append(Finding(f"{f}:{number}", f"superseded wording `{pattern.pattern}`: {why}"))
    return findings


def check_readme(root: Path) -> list[Finding]:
    path = root / "README.md"
    if not path.exists():
        return [Finding("README.md", "missing")]
    findings: list[Finding] = []
    lines = read_markdown(root, path, findings).count("\n")
    if lines > README_MAX_LINES:
        return [Finding("README.md", f"{lines} lines, over the {README_MAX_LINES}-line budget; "
                                     "move detail into guide/")]
    return findings


def run(root: Path = ROOT, today: dt.date | None = None) -> list[Finding]:
    """Every finding for the tree at ``root``."""
    today = today or dt.date.today()
    files = tracked_or_present(root)
    open_ids = tracker.open_ids(root)
    findings: list[Finding] = []
    findings += check_root(files, open_ids, today)
    findings += check_folders(root, files, open_ids)
    findings += check_tracker(root)
    findings += check_index(root)
    findings += check_readme(root)
    findings += check_links(root, files)
    findings += check_banned(root)
    return list(dict.fromkeys(findings))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--warn-only", action="store_true", help="report, but always exit 0")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--root", type=Path, default=ROOT, help="repo root to check")
    args = parser.parse_args(argv)
    findings = run(args.root)
    errors = [f for f in findings if f.level == "error"]
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=1))
    else:
        for f in findings:
            print(f"{f.level}: {f.path}: {f.message}")
        print(f"plans-check: {len(errors)} error(s), {len(findings) - len(errors)} warning(s)")
    return 0 if args.warn_only or not errors else 1


if __name__ == "__main__":
    sys.exit(main())
