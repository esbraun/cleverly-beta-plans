"""Find where TRACKER.md and the row files have fallen behind git and GitHub.

Usage::

    python tools/tracker_drift.py                      # print the report; exit 0
    python tools/tracker_drift.py --summary FILE       # also append it to FILE (job summary)
    python tools/tracker_drift.py --issue              # also open, update or close the
                                                       # "TRACKER drift" issue in this repo

The ``tracker-drift`` workflow runs it every three hours with ``--issue``. ``GH_TOKEN`` must read
both repos and write issues in this one. ``guide/process.md`` ("Keeping TRACKER current") states
the rules this script checks; this file is the single definition of what counts as drift.

Each finding names the check, what is behind, and what to do:

``unlanded-plans-work``
    A plans branch has commits that are not in ``main``, no open plans PR, and no push for
    ``--grace-hours``. Plans work only counts once it is merged, so this is TRACKER or row state
    that nobody else can see. With ``--local-git`` (the workflow), only files whose content main
    never held and has not changed since count, so copied or superseded work is not flagged.
``unrecorded-branch``
    A cleverly-tmle branch has commits not in ``main``, no open PR, no closed PR ending at its tip,
    and no live plans file names it. Results or code there are invisible to every other thread.
    A branch whose name carries only closed rows' ids (``fix9/...``, ``x70/...``) is left to
    ``branch-hygiene``.
``unrecorded-merge``
    A cleverly-tmle PR merged in the last ``--window-days`` names an open TRACKER row (in its
    title, body or branch), but neither TRACKER.md nor that row's files name the PR number.
``untracked-pr``
    An open cleverly-tmle PR that no live plans file names.
``closed-pr-listed-open``
    TRACKER.md calls a PR open or draft, but it is merged or closed.
``moved-pin``
    TRACKER.md pins a branch at a commit (```branch` @ abc1234`` or ```branch` (abc1234``), but the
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
import urllib.error
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from branches import GitHub, keep_rules, live_files, live_names  # noqa: E402
from plans_check import open_row_ids, table_rows  # noqa: E402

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
    """The text of every live plans file, joined: TRACKER.md, rows/, handoffs/, legacy roots."""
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
    """The row's TRACKER line(s), log lines, and its files under rows/<ID>/ (or legacy roots)."""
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
    return "\n".join(lines)


def section(text: str, heading: str) -> str:
    """The body of a ``## `` section of TRACKER.md."""
    m = re.search(rf"^{re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def pins(tracker: str) -> list[tuple[str, str, str]]:
    """``(branch, sha, repo_hint)`` for each branch pinned at a commit in the open sections."""
    out = []
    for heading in ("## In flight", "## Open rows", "## Study queue"):
        for line in section(tracker, heading).splitlines():
            for m in PIN.finditer(line):
                before = line[max(0, m.start() - 20):m.start()]
                hint = "plans" if re.search(r"plans\s+branch\s*$", before) else ""
                out.append((m.group(1), m.group(2), hint))
    return list(dict.fromkeys(out))


def listed_open(tracker: str) -> list[tuple[str, int]]:
    """``(repo, number)`` for each PR the open sections call open or draft."""
    out = []
    for heading in ("## In flight", "## Open rows", "## Study queue"):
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
        base = urllib.parse.quote(self.default)
        try:
            cmp = self.gh.call("GET", f"/compare/{base}...{self.branches[name]}?per_page=1")
        except urllib.error.HTTPError as err:
            if err.code == 404:  # no common history with main: everything on it is unlanded
                return True
            raise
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


def archived_ids(root: Path) -> set[str]:
    """Normalized ids of closed rows, from archive/INDEX.md."""
    path = root / "archive" / "INDEX.md"
    ids = set()
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("|") and len(cells) > 1 and DATE.fullmatch(cells[0]):
                ids.add(norm_id(cells[1].split()[0]))
    return ids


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
        self._main_blobs: set[str] | None = None

    def main_blobs(self) -> set[str]:
        """Every blob main ever held, so a file moved, then deleted by close-row, counts as landed."""
        if self._main_blobs is None:
            tree = self.git("ls-tree", "-r", "origin/main") or ""
            blobs = {line.split()[2] for line in tree.splitlines() if len(line.split()) >= 3}
            raw = self.git("log", "origin/main", "--raw", "--no-abbrev", "--format=") or ""
            for line in raw.splitlines():
                fields = line.split()
                if line.startswith(":") and len(fields) >= 4:
                    blobs.add(fields[3])
            self._main_blobs = blobs
        return self._main_blobs

    def blobs(self, ref: str, paths: list[str]) -> dict[str, str]:
        """``path -> blob`` at ``ref`` for the paths that exist there, in one call."""
        if not paths:
            return {}
        try:
            out = subprocess.run(["git", "-C", str(self.root), "cat-file", "--batch-check"],
                                 input="".join(f"{ref}:{p}\n" for p in paths), capture_output=True,
                                 text=True, timeout=60).stdout.splitlines()
        except (OSError, subprocess.SubprocessError):
            return {}
        return {p: line.split()[0] for p, line in zip(paths, out) if not line.endswith("missing")}

    def git(self, *args: str) -> str | None:
        try:
            out = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                                 text=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    def unlanded(self, name: str, since: dt.datetime) -> list[str] | None:
        """Paths holding work main lacks; None when the clone cannot judge (fall back to API)."""
        ref = f"origin/{name}"
        if self.git("rev-parse", "--verify", "-q", ref) is None or self.git(
                "rev-parse", "--verify", "-q", "origin/main") is None:
            return None
        touched = self.git("log", f"--since={since.isoformat()}", "--name-only", "--format=", ref)
        out = []
        paths = sorted(set(filter(None, (touched or "").splitlines())))
        mine_all, theirs_all = self.blobs(ref, paths), self.blobs("origin/main", paths)
        for path in paths:
            mine, theirs = mine_all.get(path), theirs_all.get(path)
            if mine is None:
                continue  # the branch itself deleted it
            if mine == theirs or mine in self.main_blobs():
                continue  # the same content is in main, here or at another path
            if theirs is None:
                m = re.match(r"rows/([^/]+)/", path)
                if m and norm_id(m.group(1)) not in self.open_ids:
                    continue  # its row closed; close-row deleted its files
                if self.git("log", "-1", "--format=%H", "--diff-filter=D", "origin/main", "--", path):
                    continue  # main deleted it on purpose
            else:
                b_time = int(self.git("log", "-1", "--format=%ct", ref, "--", path) or 0)
                m_time = int(self.git("log", "-1", "--format=%ct", "origin/main", "--", path) or 0)
                if m_time >= b_time:
                    continue  # main changed it later: superseded
            out.append(path)
        return out


def branch_findings(repo: Repo, label: str, now: dt.datetime, grace: dt.timedelta,
                    window: dt.timedelta, names: set[str], prefixes: set[str],
                    plans_git: PlansGit | None = None,
                    closed_ids: frozenset[str] = frozenset(),
                    open_norm: frozenset[str] = frozenset()) -> list[Finding]:
    findings = []
    rules = keep_rules(repo.gh.repo.split("/")[1])

    for name, sha in sorted(repo.branches.items()):
        if name == repo.default or name in repo.open_heads or (name, sha) in repo.closed_tips:
            continue
        if any(fnmatch.fnmatchcase(name, glob) for glob, _ in rules):
            continue
        if label == "tmle" and (name in names or any(name.startswith(p) for p in prefixes)):
            continue
        date = repo.tip_date(name)
        if not (now - window < date < now - grace):
            continue
        if label == "tmle":
            carried = branch_row_ids(name)
            if carried & closed_ids and not carried & open_norm:
                continue  # a closed row's leftover: branch-hygiene removes it
        if not repo.ahead(name):
            continue
        if label == "plans":
            paths = plans_git.unlanded(name, now - window) if plans_git else None
            if paths == []:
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
                                    "(TRACKER row, progress.md or brief), or open its PR"))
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
                                        f"but neither TRACKER.md nor rows/{row}/ names it. Add it to the "
                                        "row's status, or close the row if this finished it"))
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
                                "row's TRACKER status, or close it if it is not meant to merge"))
    return findings


def listed_open_findings(tracker: str, repos: dict[str, Repo]) -> list[Finding]:
    findings = []
    for label, number in listed_open(tracker):
        state = repos[label].state(number)
        if state in ("merged", "closed"):
            where = "plans" if label == "plans" else "cleverly-tmle"
            findings.append(Finding("closed-pr-listed-open", f"{where} #{number}",
                                    f"TRACKER.md calls it open or draft, but it is {state}. Update the row"))
    return findings


def pin_findings(tracker: str, repos: dict[str, Repo]) -> list[Finding]:
    findings = []
    for branch, sha, hint in pins(tracker):
        order = ["plans", "tmle"] if hint == "plans" else ["tmle", "plans"]
        where = next((label for label in order if branch in repos[label].branches), None)
        if where is None:
            findings.append(Finding("moved-pin", f"`{branch}` @ {sha}",
                                    "TRACKER.md pins this branch, but it exists in neither repo (merged and "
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
        return head + "No drift: TRACKER.md and the row files match git and GitHub.\n"
    lines = [head, f"{len(findings)} finding(s). The rules are in `guide/process.md`, "
                   "\"Keeping TRACKER current\". Fix each one in a plans PR; this issue closes by itself "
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
        if (issues[0].get("body") or "").split("\n", 1)[-1] != body.split("\n", 1)[-1]:
            gh.call("PATCH", f"/issues/{number}", {"body": body})
            return f"updated #{number}"
        return f"#{number} unchanged"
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
    tracker = (root / "TRACKER.md").read_text(encoding="utf-8")
    if repos is None:
        token = os.environ.get("GH_TOKEN")
        repos = {"plans": Repo(GitHub(PLANS, token)), "tmle": Repo(GitHub(TMLE, token))}
    grace = dt.timedelta(hours=args.grace_hours)
    window = dt.timedelta(days=args.window_days)
    names, prefixes = live_names(root)
    live = live_text(root)
    row_ids = {r for r in open_row_ids(tracker) if re.fullmatch(r"[A-Za-z]+-?\d+[a-z]?", r)}
    findings: list[Finding] = []
    plans_git = PlansGit(root, open_row_ids(tracker)) if args.local_git else None
    closed = frozenset(archived_ids(root) - {norm_id(i) for i in open_row_ids(tracker)})
    findings += branch_findings(repos["plans"], "plans", now, grace, window, names, prefixes,
                                plans_git=plans_git)
    findings += branch_findings(repos["tmle"], "tmle", now, grace, window, names, prefixes,
                                closed_ids=closed,
                                open_norm=frozenset(norm_id(i) for i in open_row_ids(tracker)))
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
    if not (args.root / "TRACKER.md").is_file():
        print("TRACKER.md is missing: nothing to check against.")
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
