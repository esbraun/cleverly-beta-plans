"""Find where the row files have fallen behind git and GitHub.

Usage::

    python tools/tracker_drift.py                      # print the report; exit 0
    python tools/tracker_drift.py --summary FILE       # also append it to FILE (job summary)
    python tools/tracker_drift.py --issue              # also open, update or close the
                                                       # "TRACKER drift" issue in this repo

The ``tracker-drift`` workflow runs it every three hours with ``--issue``. ``GH_TOKEN`` must read
both repos and write issues in this one. ``guide/process.md`` ("Keeping row files current") states
the rules this script checks; this file is the single definition of what counts as drift.

Each finding names the check, what is behind, and what to do:

``unlanded-plans-work``
    A plans branch has commits that are not in ``main``, no open plans PR, and no push for
    ``--grace-hours``. Plans work only counts once it is merged, so this is TRACKER or row state
    that nobody else can see. With ``--local-git`` (the workflow), only files whose content main
    never held and has not changed since count, so copied or superseded work is not flagged.
    A results branch a live plans file names (a brief's template counts) holds row data on
    purpose; it is flagged only for files main lacks outside that data: Markdown notes, code, and
    anything outside rows/.
``unrecorded-branch``
    A cleverly-tmle branch has commits not in ``main``, no open PR, no closed PR ending at its tip,
    and no live plans file names it. Results or code there are invisible to every other thread.
    A branch whose name carries only closed rows' ids (``fix9/...``, ``x70/...``), or, when the name
    carries none (``claude/project-thread-...``), whose own commits' subjects name only closed rows,
    is left to ``branch-hygiene``; so is one that only archive/ names, unless it carries an open
    row's id (a reopened row). A checkpoint branch
    (``<run branch>-ckpt``) counts as named when its run branch is.
``unrecorded-merge``
    A cleverly-tmle PR merged in the last ``--window-days`` names an open row (in its
    title, body or branch), but that row's files do not name the PR number.
``untracked-pr``
    An open cleverly-tmle PR that no live plans file names.
``closed-pr-listed-open``
    A row or queue item calls a PR open or draft, but it is merged or closed.
``moved-pin``
    A row or queue item pins a branch at a commit (```branch` @ abc1234`` or ```branch` (abc1234``), but the
    branch tip is now another commit, or the branch is gone.
``stale-queue-status``
    A Study queue item's status carries no date in the last ``--queue-days`` days (half that for a
    running item).

Findings younger than ``--grace-hours`` are left out, so work in progress is not flagged. Branches
idle for more than ``--window-days`` are left to ``branch-hygiene``.

Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from branches import GitHub, keep_rules, live_files, live_names  # noqa: E402
import tracker as view  # noqa: E402
from plans_check import table_rows  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLANS = "esbraun/cleverly-beta-plans"
TMLE = "esbraun/cleverly-tmle"
ISSUE_TITLE = "TRACKER drift"
ISSUE_LABEL = "tracker-drift"

DATE = re.compile(r"\b(\d{4}-\d\d-\d\d)\b")
SHORT_DATE = re.compile(r"\b(\d\d)-(\d\d)\b")
#: A backticked branch name followed closely by a commit: ``x` @ abc1234`` or ``x` (abc1234``.
PIN = re.compile(r"`([A-Za-z0-9._-]+/[A-Za-z0-9._/-]+)`\s*(?:@|\(|at)?\s*([0-9a-f]{7,40})\b")
#: A PR number, with the repo word before it when there is one.
PR_REF = re.compile(r"(?:(plans|cleverly-tmle)\s+(?:PRs?\s+)?)?#(\d{1,5})\b")
OPEN_BEFORE = re.compile(r"\b(open|draft)\b[^.;]*$", re.I)
OPEN_AFTER = re.compile(r"\s*\((?:open|draft)\b", re.I)


@dataclass(frozen=True)
class Finding:
    """One place where the plans files are behind.

    Parameters
    ----------
    check : str
        The check's name (see the module docstring).
    subject : str
        The branch, PR or row it concerns.
    message : str
        What is behind and what to do.
    """

    check: str
    subject: str
    message: str


# --------------------------------------------------------------------------------------------
# Reading the plans files (pure functions, tested offline)
# --------------------------------------------------------------------------------------------


def live_text(root: Path) -> str:
    """The text of every live plans file, joined: TRACKER.md, rows/, handoffs/, queue/, legacy roots."""
    parts = []
    for path in live_files(root):
        try:
            parts.append(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
    return "\n".join(parts)


#: What may sit between two PR numbers of one run ("plans #645, review procedure #646").
RUN_GAP = re.compile(r"[^.;:()#\n]{0,30}")


def pr_refs(text: str) -> list[tuple[str, int, int, int]]:
    """``(repo, number, start, end)`` per PR number; ``repo`` is ``plans`` or ``tmle``.

    A number without a repo word takes the repo of the number just before it when only a short
    gap without sentence punctuation separates them, so "plans #645, review procedure #646" reads
    both as plans PRs. Any other bare number is a cleverly-tmle PR.
    """
    out = []
    prev_repo, prev_end = "tmle", -10**9
    for m in PR_REF.finditer(text):
        word = m.group(1)
        if word:
            repo = "plans" if word == "plans" else "tmle"
        elif prev_end >= 0 and RUN_GAP.fullmatch(text, prev_end, m.start()):
            repo = prev_repo
        else:
            repo = "tmle"
        out.append((repo, int(m.group(2)), m.start(), m.end()))
        prev_repo, prev_end = repo, m.end()
    return out


def tmle_pr_numbers(text: str) -> set[int]:
    """PR numbers ``text`` names, other than those it marks as plans PRs."""
    return {n for repo, n, _, _ in pr_refs(text) if repo == "tmle"}


def id_pattern(row_id: str) -> re.Pattern[str]:
    """Match a row id as a word in prose, or as a branch-name segment (``x6-part-f``)."""
    esc = re.escape(row_id)
    return re.compile(rf"(?<![A-Za-z0-9-]){esc}(?![0-9A-Za-z])", re.I)


def rows_named(text: str, row_ids: set[str]) -> set[str]:
    """Open row ids that ``text`` names."""
    return {r for r in row_ids if id_pattern(r).search(text)}


def pr_rows(pr: dict, row_ids: set[str]) -> set[str]:
    """Open rows a PR belongs to: named in its title or branch, or as "row X6" in its body.

    A body that only mentions another row for context ("see X6") does not count.
    """
    found = rows_named(" ".join([pr.get("title") or "", pr["head"]["ref"]]), row_ids)
    body = pr.get("body") or ""
    for r in row_ids - found:
        if re.search(rf"\b(?:row|roadmap item|item|part of)\s+{re.escape(r)}(?![0-9A-Za-z])", body, re.I):
            found.add(r)
    return found


def row_text(root: Path, tracker: str, row_id: str) -> str:
    """The generated lines that name the row, and its files under rows/<ID>/ (or legacy roots)."""
    pat = id_pattern(row_id)
    lines = [line for line in tracker.splitlines() if pat.search(line)]
    folder = root / "rows" / row_id
    if folder.is_dir():
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                try:
                    lines.append(path.read_text(encoding="utf-8"))
                except (UnicodeDecodeError, OSError):
                    pass
    for path in sorted(root.glob(f"{row_id}-*")):
        if path.is_file():
            lines.append(path.read_text(encoding="utf-8"))
    handoff = root / "handoffs" / f"{row_id}.md"
    if handoff.is_file():
        lines.append(handoff.read_text(encoding="utf-8"))
    # A reopened row (X54, X94) recorded its earlier PRs when it last closed.
    archived = [view.render_closed(root)]
    archived += [p.read_text(encoding="utf-8") for p in sorted((root / "archive").rglob("*.md"))]
    lines.extend(line for text in archived for line in text.splitlines() if pat.search(line))
    return "\n".join(lines)


def section(text: str, heading: str) -> str:
    """The body of a ``## `` section of the generated tracker."""
    m = re.search(rf"^{re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def pins(tracker: str) -> list[tuple[str, str, str]]:
    """``(branch, sha, repo_hint)`` for each branch pinned at a commit in the open sections."""
    out = []
    for heading in ("## Open rows", "## Study queue"):
        for line in section(tracker, heading).splitlines():
            for m in PIN.finditer(line):
                before = line[max(0, m.start() - 20):m.start()]
                hint = "plans" if re.search(r"plans\s+branch\s*$", before) else ""
                out.append((m.group(1), m.group(2), hint))
    return list(dict.fromkeys(out))


def listed_open(tracker: str) -> list[tuple[str, int]]:
    """``(repo, number)`` for each PR the open sections call open or draft."""
    out = []
    for heading in ("## Open rows", "## Study queue"):
        for line in section(tracker, heading).splitlines():
            for repo, number, start, end in pr_refs(line):
                before = line[max(0, start - 30):start]
                if OPEN_BEFORE.search(before) or OPEN_AFTER.match(line, end):
                    out.append((repo, number))
    return list(dict.fromkeys(out))


CHECK_WORD = re.compile(r"\bcheck(?:ed)?\b", re.I)


def _dates(text: str, today: dt.date) -> list[dt.date]:
    dates = [dt.date.fromisoformat(d) for d in DATE.findall(text)]
    for month, day in SHORT_DATE.findall(DATE.sub("", text)):
        try:
            dates.append(dt.date(today.year, int(month), int(day)))
        except ValueError:
            continue
    return [d for d in dates if d <= today]  # "done about 11-30" is a forecast, not a check


def newest_date(cell: str, today: dt.date) -> dt.date | None:
    """When ``cell`` says it was last checked.

    The latest date within 25 characters after "check" or "checked" wins; without one, the latest
    date anywhere in the cell. Dates after today are forecasts and never count.
    """
    checked = [d for m in CHECK_WORD.finditer(cell) for d in _dates(cell[m.end():m.end() + 25], today)]
    dates = checked or _dates(cell, today)
    return max(dates) if dates else None


def queue_findings(tracker: str, today: dt.date, max_days: int) -> list[Finding]:
    findings = []
    for cells in table_rows(tracker, "## Study queue"):
        if not cells or not cells[0].strip().isdigit():
            continue
        item, status = cells[0], cells[-1]
        running = re.search(r"\brunning\b", status, re.I) is not None
        limit = max(1, max_days // 2) if running else max_days
        last = newest_date(status, today)
        if last is None:
            findings.append(Finding("stale-queue-status", f"queue item {item}",
                                    "its status has no date; write the date it was last checked"))
        elif (today - last).days > limit:
            findings.append(Finding("stale-queue-status", f"queue item {item}",
                                    f"status last dated {last} ({(today - last).days} days ago, limit "
                                    f"{limit}{' for a running item' if running else ''}); check the run "
                                    "and update the status with today's date"))
    return findings


# --------------------------------------------------------------------------------------------
# Checks against GitHub
# --------------------------------------------------------------------------------------------


def parse_time(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def pages_until(gh: GitHub, path: str, limit: int) -> list:
    """The first ``limit`` items of a paged list (closed PRs go back years)."""
    out: list = []
    url: str | None = f"https://api.github.com/repos/{gh.repo}{path}&per_page=100"
    while url and len(out) < limit:
        out.extend(gh.call("GET", url))
        url = gh._next
    return out[:limit]


def subject_ids(subjects: list[str]) -> set[str]:
    return {norm_id(m.group(0)) for s in subjects for m in SUBJECT_ID.finditer(s)}


class CommitHistory:
    """Judge the public library's branches from one commit-only fetch.

    GitHub compare builds a file diff even when we only ask about ancestry. Large
    checkpoint diffs time out with HTTP 422. Fetch no trees, blobs or tags, and use
    the exact branch tips already read from GitHub. A failed read fails the check.
    """

    def __init__(self, directory: str, url: str, tips: dict[str, str], default: str):
        self.directory = directory
        self.main = tips[default]
        self.git("init", "--quiet", "--bare")
        self.git("fetch", "--quiet", "--no-tags", "--filter=tree:0", "--stdin", url,
                 lines=sorted(set(tips.values())))

    def git(self, *args: str, lines: list[str] | None = None) -> str:
        return subprocess.run(["git", "-C", self.directory, *args], check=True, stdout=subprocess.PIPE,
                              input=None if lines is None else "".join(s + "\n" for s in lines).encode(),
                              timeout=90).stdout.decode("utf-8", errors="replace")

    def tip_date(self, sha: str) -> dt.datetime:
        return dt.datetime.fromtimestamp(int(self.git("log", "-1", "--format=%ct", sha)), dt.timezone.utc)

    def subjects(self, sha: str) -> list[str]:
        """The first 100 branch-only commit subjects, as in the paginated compare."""
        messages = self.git("log", "--reverse", "-z", "--format=%B", f"{self.main}..{sha}")
        if not messages:
            return []
        return [m.split("\n", 1)[0] for m in messages.rstrip("\0").split("\0")[:100]]


class Repo:
    """What the checks need from one repository, fetched once."""

    def __init__(self, gh: GitHub) -> None:
        self.gh = gh
        self.default = gh.call("GET", "")["default_branch"]
        self.open_prs = gh.pages("/pulls?state=open")
        self.closed_prs = pages_until(gh, "/pulls?state=closed&sort=updated&direction=desc", 300)
        self.open_heads = {p["head"]["ref"] for p in self.open_prs
                           if p["head"]["repo"] and p["head"]["repo"]["full_name"] == gh.repo}
        self.closed_tips = {(p["head"]["ref"], p["head"]["sha"]) for p in self.closed_prs}
        self.branches = {b["name"]: b["commit"]["sha"] for b in gh.pages("/branches")}
        # One paged call gives the last push of every branch pushed this month, instead of one
        # call per branch: the GITHUB_TOKEN budget is 1,000 calls an hour.
        self.pushed: dict[str, dt.datetime] = {}
        for event in pages_until(gh, "/activity?time_period=month", 1000):
            ref = event.get("ref") or ""
            if ref.startswith("refs/heads/"):
                name, when = ref[len("refs/heads/"):], parse_time(event["timestamp"])
                self.pushed[name] = max(when, self.pushed.get(name, when))
        self._dates: dict[str, dt.datetime] = {}
        self._compare: dict[str, dict | None] = {}

    def compare(self, name: str) -> dict | None:
        """The compare of main with the branch (its first 100 commits); None without common history."""
        if name not in self._compare:
            base = urllib.parse.quote(self.default)
            try:
                self._compare[name] = self.gh.call(
                    "GET", f"/compare/{base}...{self.branches[name]}?per_page=100")
            except urllib.error.HTTPError as err:
                if err.code != 404:
                    raise
                self._compare[name] = None
        return self._compare[name]

    def subject_ids(self, name: str) -> set[str]:
        """Normalized row ids the subject lines of the branch's own commits name."""
        cmp = self.compare(name) or {}
        subjects = [(c.get("commit", {}).get("message") or "").split("\n", 1)[0]
                    for c in cmp.get("commits", [])]
        return subject_ids(subjects)

    def tip_date(self, name: str) -> dt.datetime:
        """The branch's last activity: its last push this month, else its tip's commit date."""
        if name in self.pushed:
            return self.pushed[name]
        sha = self.branches[name]
        if sha not in self._dates:
            commit = self.gh.call("GET", f"/commits/{sha}")
            self._dates[sha] = parse_time(commit["commit"]["committer"]["date"])
        return self._dates[sha]

    def ahead(self, name: str) -> bool:
        cmp = self.compare(name)
        if cmp is None:  # no common history with main: everything on it is unlanded
            return True
        return cmp["status"] in ("ahead", "diverged")

    def state(self, number: int) -> str | None:
        """``open``, ``merged``, ``closed`` or None when the number is not a PR here."""
        try:
            pr = self.gh.call("GET", f"/pulls/{number}")
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return None
            raise  # a rate limit or outage must fail the run, not read as "no drift"
        if pr["state"] == "open":
            return "open"
        return "merged" if pr.get("merged_at") else "closed"


#: A row id inside a branch name: ``x70/``, ``fix9/``, ``claude/x6-part-f``, ``p1-pr4b``.
BRANCH_ID = re.compile(r"(?:^|[/_-])(x|fix-?|p|r)(\d+)(?=$|[/_.a-z-])", re.I)


#: A row id in a commit subject: ``X130``, ``Fix-18``, ``P1``.
SUBJECT_ID = re.compile(r"(?<![A-Za-z0-9-])(?:X|Fix-?|P|R)\d+(?![0-9A-Za-z])")


def norm_id(row_id: str) -> str:
    return row_id.replace("-", "").lower()


def branch_row_ids(name: str) -> set[str]:
    """Normalized row ids a branch name carries (``fix9`` and ``Fix-9`` are both ``fix9``).

    When the first segment is itself a row id (``fix9/declared-p1``), only it counts: the rest
    names a part of that row, not another row.
    """
    head, sep, _ = name.partition("/")
    first = {(m.group(1).replace("-", "") + m.group(2)).lower() for m in BRANCH_ID.finditer(head)}
    if sep and first and re.fullmatch(r"(?i)(x|fix-?|p|r)\d+", head):
        return first
    return {(m.group(1).replace("-", "") + m.group(2)).lower() for m in BRANCH_ID.finditer(name)}


def archive_names(root: Path) -> frozenset[str]:
    """Branch-like tokens in archive/, the records of closed rows."""
    names: set[str] = set()
    for path in sorted((root / "archive").rglob("*.md")):
        for token in re.findall(r"`([A-Za-z0-9._/-]+/[A-Za-z0-9._/-]+)`", path.read_text(encoding="utf-8")):
            names.add(token)
    return frozenset(names)


def archived_ids(root: Path) -> set[str]:
    """Normalized ids of closed rows, from the archive."""
    return {norm_id(cells[1].split()[0]) for cells in view.closed(root)}


@dataclass
class History:
    """One ``git log --raw`` pass: each path's last change, the paths deleted, the blobs written."""

    touched: dict[str, int]  # path -> committer time of the newest commit that changed it
    deleted: set[str]
    blobs: set[str]

    @classmethod
    def parse(cls, raw: str) -> "History":
        touched: dict[str, int] = {}
        deleted: set[str] = set()
        blobs: set[str] = set()
        when = 0
        for line in raw.splitlines():
            if line.startswith("\0"):
                when = int(line[1:] or 0)
                continue
            if not line.startswith(":") or "\t" not in line:
                continue
            meta, path = line.split("\t", 1)
            fields = meta.split()
            if len(fields) < 5:
                continue
            touched.setdefault(path, when)  # newest first
            if fields[4].startswith("D"):
                deleted.add(path)
            else:
                blobs.add(fields[3])
        return cls(touched, deleted, blobs)


#: Row data a named results branch may hold unmerged: any file under rows/ but notes, code and
#: declarations.
DATA_PATH = re.compile(r"^rows/[^/]+/.+(?<!\.md)(?<!\.py)(?<!\.R)(?<!\.sh)(?<!\.ps1)(?<!\.ipynb)"
                       r"(?<!\.toml)(?<!\.yaml)(?<!\.yml)$")


class PlansGit:
    """Judges a plans branch from a local clone with every branch fetched (``origin/<name>``).

    A branch's commits can be "not in main" by ancestry and still hold nothing new: main's history
    was rewritten once, and threads copy files into other PRs. So the branch counts as unlanded
    only for a path its commits in the window touched where the branch's copy differs from main's
    and main has not touched the path since, and the path does not belong to a closed row.
    """

    def __init__(self, root: Path, open_ids: set[str]) -> None:
        self.root = root
        self.open_ids = {norm_id(i) for i in open_ids}
        self._main: History | None = None
        self._main_tree: dict[str, str] = {}

    def history(self, *refs: str, since: dt.datetime | None = None) -> History:
        """What the commits ``refs`` select did to each path, read in one ``git log`` pass.

        One pass per ref, never one per path: main has thousands of commits and a study branch
        touches hundreds of files, and a ``git log -- <path>`` per file is what made the workflow
        overrun its timeout. ``--no-renames`` keeps a rename as a delete plus an add, which is how
        a log limited to one path sees it.
        """
        # A merge shows its change against the first parent, so a conflict resolution counts.
        args = ["log", *refs, "--raw", "--no-abbrev", "--no-renames", "--diff-merges=first-parent",
                "--format=%x00%ct"]
        if since is not None:
            args.append(f"--since={since.isoformat()}")
        return History.parse(self.must(*args))

    def main_history(self) -> History:
        if self._main is None:
            self._main = self.history("origin/main")
            self._main_tree = self.tree("origin/main")
            self._main.blobs.update(self._main_tree.values())
        return self._main

    def main_blobs(self) -> set[str]:
        """Every blob main ever held, so a file moved, then deleted by close-row, counts as landed."""
        return self.main_history().blobs

    def tree(self, ref: str) -> dict[str, str]:
        """``path -> blob`` of every file at ``ref``, read from trees so a blobless clone suffices."""
        out = {}
        for line in self.must("ls-tree", "-r", ref).splitlines():
            meta, path = line.split("\t", 1)
            out[path] = meta.split()[2]
        return out

    def must(self, *args: str) -> str:
        """``git`` output, or an error: a failed read must fail the run, not read as "no drift"."""
        out = self.git(*args)
        if out is None:
            raise RuntimeError(f"git {' '.join(args)} failed or timed out")
        return out

    def git(self, *args: str) -> str | None:
        try:
            out = subprocess.run(["git", "-C", str(self.root), "-c", "core.quotepath=off", *args],
                                 capture_output=True, text=True, errors="surrogateescape", timeout=60)
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    def ahead(self, name: str) -> bool | None:
        """Whether the branch has commits main lacks; None when the clone lacks the branch."""
        count = self.git("rev-list", "--count", f"origin/main..origin/{name}")
        return None if count is None else int(count) > 0

    def tip_time(self, name: str) -> dt.datetime | None:
        stamp = self.git("log", "-1", "--format=%ct", f"origin/{name}")
        return dt.datetime.fromtimestamp(int(stamp), dt.timezone.utc) if stamp else None

    def unlanded(self, name: str, since: dt.datetime) -> list[str] | None:
        """Paths holding work main lacks; None when the clone cannot judge (fall back to API)."""
        ref = f"origin/{name}"
        if self.git("rev-parse", "--verify", "-q", ref) is None or self.git(
                "rev-parse", "--verify", "-q", "origin/main") is None:
            return None
        # Only the branch's own commits: main's last two weeks touch tens of thousands of files, and
        # reading them again for every branch, then looking up each blob, overran the timeout.
        branch = self.history(ref, "^origin/main", since=since)
        main = self.main_history()
        out = []
        paths = sorted(branch.touched)
        mine_all, theirs_all = self.tree(ref) if paths else {}, self._main_tree
        for path in paths:
            mine, theirs = mine_all.get(path), theirs_all.get(path)
            if mine is None:
                continue  # the branch itself deleted it
            if mine == theirs or mine in main.blobs:
                continue  # the same content is in main, here or at another path
            if theirs is None:
                # ``rows/X141/...``, or a run branch's own top folder ``x141-c1/...``
                m = re.match(r"rows/([^/]+)/|(?i:(x\d+)(?:-[^/]*)?/)", path)
                if m and norm_id(m.group(1) or m.group(2)) not in self.open_ids:
                    continue  # its row closed: a leftover for branch-hygiene
                if path in main.deleted:
                    continue  # main deleted it on purpose
            elif main.touched.get(path, 0) >= branch.touched[path]:
                continue  # main changed it later: superseded
            out.append(path)
        return out


def branch_findings(repo: Repo, label: str, now: dt.datetime, grace: dt.timedelta,
                    window: dt.timedelta, names: set[str], prefixes: set[str],
                    plans_git: PlansGit | None = None,
                    closed_ids: frozenset[str] = frozenset(),
                    open_norm: frozenset[str] = frozenset(),
                    archived_names: frozenset[str] = frozenset(),
                    history: CommitHistory | None = None) -> list[Finding]:
    findings = []
    rules = keep_rules(repo.gh.repo.split("/")[1])

    for name, sha in sorted(repo.branches.items()):
        if name == repo.default or name in repo.open_heads or (name, sha) in repo.closed_tips:
            continue
        if any(fnmatch.fnmatchcase(name, glob) for glob, _ in rules):
            continue
        # A checkpoint branch (``<run branch>-ckpt``, guide/studies.md) goes with its run branch.
        base = name.removesuffix("-ckpt")
        if label == "tmle" and ({name, base} & names or any(name.startswith(p) for p in prefixes)):
            continue
        local = label == "plans" and plans_git is not None
        date = repo.pushed.get(name)
        if date is None and local:
            date = plans_git.tip_time(name)
        if date is None:
            date = history.tip_date(sha) if history else repo.tip_date(name)
        if not (now - window < date < now - grace):
            continue
        if history:
            subjects = history.subjects(sha)
            if not subjects:
                continue
        else:
            ahead = plans_git.ahead(name) if local else None
            if not (repo.ahead(name) if ahead is None else ahead):
                continue
        if label == "tmle":
            # The name's row ids, else those of its own commits' subjects (a project-thread branch).
            carried = branch_row_ids(name)
            if not carried:
                carried = (subject_ids(subjects) if history else repo.subject_ids(name))
            if carried & open_norm:
                pass  # an open row's branch (a reopened row's old branch too) must be named
            elif carried & closed_ids or {name, base} & archived_names:
                continue  # a closed row's leftover: branch-hygiene removes it
        if label == "plans":
            paths = plans_git.unlanded(name, now - window) if plans_git else None
            if paths == []:
                continue
            if paths and (name in names or any(name.startswith(p) for p in prefixes)):
                # A results branch a brief or progress note names holds the row's data on purpose
                # (guide/process.md); notes (Markdown) and tools on it must still merge.
                paths = [p for p in paths if not DATA_PATH.match(p)]
                if not paths:
                    continue
            what = (f"{len(paths)} file(s) newer than main ({', '.join(paths[:4])}"
                    f"{', ...' if len(paths) > 4 else ''})" if paths else "commits not in plans main")
            findings.append(Finding("unlanded-plans-work", f"`{name}`",
                                    f"{what}, no open PR; last push {date:%Y-%m-%d %H:%MZ}. "
                                    "Open its plans PR and merge it, or fold what it holds into another "
                                    "PR and delete the branch"))
        else:
            findings.append(Finding("unrecorded-branch", f"`{name}`",
                                    f"cleverly-tmle commits not in main, no open PR, and no live plans file "
                                    f"names it; last push {date:%Y-%m-%d %H:%MZ}. Name it in its row's files "
                                    "(row.md, progress.md or brief), or open its PR"))
    return findings


def merge_findings(tmle: Repo, root: Path, tracker: str, row_ids: set[str], now: dt.datetime,
                   grace: dt.timedelta, window: dt.timedelta) -> list[Finding]:
    findings = []
    cache: dict[str, set[int]] = {}
    for pr in tmle.closed_prs:
        if not pr.get("merged_at"):
            continue
        merged = parse_time(pr["merged_at"])
        if not (now - window < merged < now - grace):
            continue
        for row in sorted(pr_rows(pr, row_ids)):
            if row not in cache:
                cache[row] = tmle_pr_numbers(row_text(root, tracker, row))
            if pr["number"] not in cache[row]:
                findings.append(Finding("unrecorded-merge", f"cleverly-tmle #{pr['number']}",
                                        f"merged {merged:%Y-%m-%d %H:%MZ} for row {row} ({pr['title'][:70]}), "
                                        f"but nothing in rows/{row}/ names it. Add it to the "
                                        "status in row.md, or close the row if this finished it"))
    return findings


def untracked_pr_findings(tmle: Repo, live: str, now: dt.datetime,
                          grace: dt.timedelta) -> list[Finding]:
    named = tmle_pr_numbers(live)
    findings = []
    for pr in tmle.open_prs:
        if pr["number"] in named or parse_time(pr["created_at"]) > now - grace:
            continue
        findings.append(Finding("untracked-pr", f"cleverly-tmle #{pr['number']}",
                                f"open ({pr['title'][:70]}) but no live plans file names it. Name it in its "
                                "row's row.md status, or close it if it is not meant to merge"))
    return findings


def listed_open_findings(tracker: str, repos: dict[str, Repo]) -> list[Finding]:
    findings = []
    for label, number in listed_open(tracker):
        state = repos[label].state(number)
        if state in ("merged", "closed"):
            where = "plans" if label == "plans" else "cleverly-tmle"
            findings.append(Finding("closed-pr-listed-open", f"{where} #{number}",
                                    f"a row or queue item calls it open or draft, but it is {state}. Update it"))
    return findings


def pin_findings(tracker: str, repos: dict[str, Repo]) -> list[Finding]:
    findings = []
    for branch, sha, hint in pins(tracker):
        order = ["plans", "tmle"] if hint == "plans" else ["tmle", "plans"]
        where = next((label for label in order if branch in repos[label].branches), None)
        if where is None:
            findings.append(Finding("moved-pin", f"`{branch}` @ {sha}",
                                    "a row or queue item pins this branch, but it exists in neither repo (merged and "
                                    "deleted, or pruned). Update the row to the PR or commit that holds it"))
            continue
        tip = repos[where].branches[branch]
        if not tip.startswith(sha):
            findings.append(Finding("moved-pin", f"`{branch}` @ {sha}",
                                    f"the branch tip is now {tip[:8]}. Read what the new commits did and "
                                    "update the row (status, next step and the pinned commit)"))
    return findings


# --------------------------------------------------------------------------------------------
# Report and issue
# --------------------------------------------------------------------------------------------


def report(findings: list[Finding], now: dt.datetime) -> str:
    head = f"## TRACKER drift ({now:%Y-%m-%d %H:%MZ})\n\n"
    if not findings:
        return head + "No drift: the row files match git and GitHub.\n"
    lines = [head, f"{len(findings)} finding(s). The rules are in `guide/process.md`, "
                   "\"Keeping row files current\". Fix each one in a plans PR; this issue closes by itself "
                   "on the first clean run.\n", "| check | subject | what to do |", "| --- | --- | --- |"]
    for f in sorted(findings, key=lambda f: (f.check, f.subject)):
        lines.append(f"| {f.check} | {f.subject} | {f.message.replace('|', '/')} |")
    return "\n".join(lines) + "\n"


def sync_issue(gh: GitHub, body: str, clean: bool) -> str:
    issues = [i for i in gh.pages("/issues?state=open")
              if "pull_request" not in i and (i["title"] == ISSUE_TITLE
                                              or ISSUE_LABEL in {lb["name"] for lb in i.get("labels", [])})]
    if clean:
        for issue in issues:
            gh.call("POST", f"/issues/{issue['number']}/comments", {"body": body})
            gh.call("PATCH", f"/issues/{issue['number']}", {"state": "closed", "state_reason": "completed"})
        return f"closed {len(issues)} issue(s)" if issues else "no issue open"
    if issues:
        number = issues[0]["number"]
        # Even when no finding changed: the date in the body shows that the check still runs.
        gh.call("PATCH", f"/issues/{number}", {"body": body})
        return f"updated #{number}"
    try:
        gh.call("POST", "/labels", {"name": ISSUE_LABEL, "color": "d93f0b",
                                    "description": "opened by tools/tracker_drift.py"})
    except urllib.error.HTTPError as err:
        if err.code != 422:  # 422: the label exists
            raise
    made = gh.call("POST", "/issues", {"title": ISSUE_TITLE, "body": body, "labels": [ISSUE_LABEL]})
    return f"opened #{made['number']}"


def run(args: argparse.Namespace, now: dt.datetime,
        repos: dict[str, Repo] | None = None) -> tuple[list[Finding], dict[str, Repo]]:
    """Every finding; ``repos`` replaces the live GitHub repos in tests."""
    root = args.root
    tracker = view.render(root)
    open_ids = view.open_ids(root)
    live_repos = repos is None
    if repos is None:
        token = os.environ.get("GH_TOKEN")
        repos = {"plans": Repo(GitHub(PLANS, token)), "tmle": Repo(GitHub(TMLE, token))}
    grace = dt.timedelta(hours=args.grace_hours)
    window = dt.timedelta(days=args.window_days)
    names, prefixes = live_names(root)
    live = live_text(root)
    row_ids = {r for r in open_ids if re.fullmatch(r"[A-Za-z]+-?\d+[a-z]?", r)}
    findings: list[Finding] = []
    plans_git = PlansGit(root, open_ids) if args.local_git else None
    closed = frozenset(archived_ids(root) - {norm_id(i) for i in open_ids})
    findings += branch_findings(repos["plans"], "plans", now, grace, window, names, prefixes,
                                plans_git=plans_git)
    tmle = repos["tmle"]
    with tempfile.TemporaryDirectory() as directory:
        history = (CommitHistory(directory, f"https://github.com/{TMLE}.git", tmle.branches, tmle.default)
                   if live_repos else None)
        findings += branch_findings(tmle, "tmle", now, grace, window, names, prefixes, history=history,
                                    closed_ids=closed, archived_names=archive_names(root),
                                    open_norm=frozenset(norm_id(i) for i in open_ids))
    findings += merge_findings(repos["tmle"], root, tracker, row_ids, now, grace, window)
    findings += untracked_pr_findings(repos["tmle"], live, now, grace)
    findings += listed_open_findings(tracker, repos)
    findings += pin_findings(tracker, repos)
    findings += queue_findings(tracker, now.date(), args.queue_days)
    return findings, repos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="plans checkout to read")
    parser.add_argument("--grace-hours", type=float, default=6.0,
                        help="leave out anything younger than this (work in progress)")
    parser.add_argument("--window-days", type=int, default=14,
                        help="look back this far; older idle branches are branch-hygiene's")
    parser.add_argument("--queue-days", type=int, default=4,
                        help="a queue status must be dated within this many days (half when running)")
    parser.add_argument("--local-git", action="store_true",
                        help="judge plans branches by content from origin/<branch> refs in --root")
    parser.add_argument("--summary", type=Path, help="append the report to this file")
    parser.add_argument("--issue", action="store_true",
                        help="open, update or close the TRACKER drift issue in the plans repo")
    args = parser.parse_args(argv)
    if not view.open_ids(args.root):
        print("no rows/<ID>/row.md found: nothing to check against.")
        return 2
    now = dt.datetime.now(dt.timezone.utc)
    findings, repos = run(args, now)
    text = report(findings, now)
    print(text)
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write(text)
    if args.issue:
        print("issue:", sync_issue(repos["plans"].gh, text, clean=not findings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
