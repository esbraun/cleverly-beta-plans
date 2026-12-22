"""Find and delete stale branches in the cleverly repos, keeping a restorable copy of each.

Usage::

    python tools/branches.py prune --repo esbraun/cleverly-tmle              # dry run: list only
    python tools/branches.py prune --repo esbraun/cleverly-tmle --apply      # archive, then delete
    python tools/branches.py archives --repo esbraun/cleverly-tmle           # list archived branches
    python tools/branches.py restore --repo esbraun/cleverly-tmle --branch fix9/run [--ref <archive ref>]

The ``branch-hygiene`` workflow runs ``prune --apply`` on both repos every Monday; run it by hand
only for a dry run or a restore. It needs ``GH_TOKEN`` with contents write (and pull requests
read) on the repo it prunes; a dry run of a public repo needs no write access.

A branch is **stale**, and ``prune`` deletes it, only when every one of these holds:

* it is not the default branch;
* it is not the head or base of an open pull request;
* its last activity (the later of its tip's commit date and its last push) is older than
  ``--done-grace-days`` (default 3) and either that tip is already in the default branch, a
  closed pull request ended at it, or every file it changed since it left the default branch
  has the same content there (a runner's results copied into a row's PR), or else that activity
  is older than ``--grace-days`` (default 14);
* no live plans file (``TRACKER.md``, ``rows/``, ``handoffs/``, ``queue/``, legacy root files) names it, or a
  template for it such as ``band-wave2/$SHARE`` or ``fix9/<part>``, so a branch an open row, a
  runner brief, a handoff or the local Study queue still needs is kept until that row closes;
* it matches no line of ``tools/branch-keep.txt`` here, nor of ``.github/branch-keep.txt`` on the
  pruned repo's default branch (the keep list for contributors who never see this repo).

Before deleting, ``prune --apply`` writes the tip to ``refs/archive/branches/<branch>/<date>``. That
ref is not a branch: clones do not fetch it and the branch list does not show it, but it keeps the
commits forever, so ``restore`` can bring the branch back at any time. ``prune`` stops without
deleting anything when the candidate count exceeds ``--max-delete`` or the plans files look missing,
so a bug cannot sweep a repo. Every run prints a table of kept and deleted branches with their
SHAs (``--summary`` appends it to the workflow's job summary).

Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import fnmatch
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEP_FILE = ROOT / "tools" / "branch-keep.txt"
API = "https://api.github.com"
ARCHIVE_PREFIX = "refs/archive/branches/"
#: The pruned repo's own keep list, read from its default branch: ``<glob> <reason>`` per line.
REPO_KEEP_PATH = ".github/branch-keep.txt"
#: The compare API lists at most 300 files; a longer list cannot show the content is on main.
COMPARE_FILE_LIMIT = 300
#: Transient GitHub server errors a GET retries, with waits of RETRY_WAIT, 2x and 4x seconds.
RETRY_CODES = {500, 502, 503, 504}
RETRIES = 3
RETRY_WAIT = 2.0
#: Live plans files whose branch names protect a branch. Archived history does not. Files at the
#: root (other than README.md) are the legacy files of rows open before 2026-11-11.
LIVE_PATHS = ("TRACKER.md", "rows", "handoffs", "queue")
NAME_TOKEN = re.compile(r"[A-Za-z0-9._/-]+")
#: A branch-name template such as ``band-wave2/$SHARE`` or ``fix9/<part>`` protects its prefix.
PREFIX_TOKEN = re.compile(r"([A-Za-z0-9._-][A-Za-z0-9._/-]*/)(?=[$<{])")
#: A template whose placeholder ends the last segment (``claude/x94-sd-run-<k>``,
#: ``claude/x54-l-property-R<i>``) protects that prefix when its last segment names something
#: specific (a digit, as in a row id), so ``claude/project-thread-<id>`` protects nothing.
SEGMENT_PREFIX_TOKEN = re.compile(r"([A-Za-z0-9._-][A-Za-z0-9._-]*/[A-Za-z0-9._/-]*[A-Za-z0-9._-])(?=[$<{])")
#: A numbered run of branches written as a range: ``claude/x6-a2-shard-1..4``.
RANGE_TOKEN = re.compile(r"^(.*?)(\d+)\.\.(\d+)$")


class GitHub:
    def __init__(self, repo: str, token: str | None) -> None:
        self.repo = repo
        self.token = token

    def call(self, method: str, path: str, body: dict | None = None) -> object:
        url = path if path.startswith("http") else f"{API}/repos/{self.repo}{path}"
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        for attempt in range(RETRIES + 1):
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    raw = resp.read()
                    self._next = _next_link(resp.headers.get("Link", ""))
                return json.loads(raw) if raw else None
            except urllib.error.HTTPError as err:
                # GitHub answers a large branch list with an occasional 502; a rate limit (403,
                # 429) or a 404 is an answer and must not be retried.
                if err.code not in RETRY_CODES or method != "GET" or attempt == RETRIES:
                    raise
                time.sleep(RETRY_WAIT * 2 ** attempt)
        raise AssertionError("unreachable")

    def pages(self, path: str) -> list:
        sep = "&" if "?" in path else "?"
        out: list = []
        url: str | None = f"{API}/repos/{self.repo}{path}{sep}per_page=100"
        while url:
            out.extend(self.call("GET", url))
            url = self._next
        return out

    def branch_sha(self, name: str) -> str | None:
        try:
            ref = self.call("GET", f"/git/ref/heads/{urllib.parse.quote(name)}")
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return None
            raise
        return ref["object"]["sha"]


    def last_push(self, name: str) -> dt.datetime | None:
        """When the branch was last pushed or created: a branch made at an old commit is new."""
        ref = urllib.parse.quote(f"refs/heads/{name}", safe="")
        try:
            events = self.call("GET", f"/activity?ref={ref}&per_page=1")
        except urllib.error.HTTPError:
            return None
        if not events:
            return None
        return dt.datetime.fromisoformat(events[0]["timestamp"].replace("Z", "+00:00"))


def _next_link(header: str) -> str | None:
    for part in header.split(","):
        if 'rel="next"' in part:
            return part[part.index("<") + 1:part.index(">")]
    return None


@dataclass
class Branch:
    name: str
    sha: str
    date: dt.datetime
    keep: str = ""  # reason it is kept; empty means stale
    why: str = ""  # reason it is stale


def live_files(root: Path) -> list[Path]:
    files = [p for p in sorted(root.iterdir()) if p.is_file() and p.name != "README.md"]
    for rel in LIVE_PATHS:
        path = root / rel
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            files.extend(sorted(p for p in path.rglob("*") if p.is_file()))
    return list(dict.fromkeys(files))


def expand_range(token: str) -> list[str]:
    """``x-1..4`` -> ``x-1``, ``x-2``, ``x-3``, ``x-4``; any other token -> nothing."""
    m = RANGE_TOKEN.match(token)
    if not m or "/" not in m.group(1):
        return []
    lo, hi = int(m.group(2)), int(m.group(3))
    if not 0 <= hi - lo <= 100:
        return []
    width = len(m.group(2)) if m.group(2).startswith("0") else 0
    return [f"{m.group(1)}{i:0{width}d}" for i in range(lo, hi + 1)]


def live_names(root: Path) -> tuple[set[str], set[str]]:
    """Branch-like tokens in the live plans files, and the prefixes of branch-name templates."""
    names: set[str] = set()
    prefixes: set[str] = set()
    for file in live_files(root):
        try:
            text = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for token in NAME_TOKEN.findall(text):
            names.add(token)
            names.add(token.rstrip("./-"))
            names.update(expand_range(token.rstrip("./-")))
        prefixes.update(m for m in PREFIX_TOKEN.findall(text) if m.count("/") == 1 and len(m) > 3)
        prefixes.update(m for m in SEGMENT_PREFIX_TOKEN.findall(text)
                        if re.search(r"\d", m.rsplit("/", 1)[1]) and len(m.rsplit("/", 1)[1]) >= 3)
    return names, prefixes


def keep_rules(repo_name: str) -> list[tuple[str, str]]:
    """``(glob, reason)`` lines of tools/branch-keep.txt that apply to this repo."""
    rules = []
    if KEEP_FILE.exists():
        for line in KEEP_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            repo, glob, *reason = line.split(maxsplit=2)
            if repo in (repo_name, "*"):
                rules.append((glob, reason[0] if reason else "keep list"))
    return rules


def repo_keep_rules(gh: GitHub, default: str) -> list[tuple[str, str]]:
    """``(glob, reason)`` lines of the pruned repo's own ``.github/branch-keep.txt``."""
    try:
        data = gh.call("GET", f"/contents/{REPO_KEEP_PATH}?ref={urllib.parse.quote(default)}")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return []
        raise
    text = base64.b64decode(data["content"]).decode("utf-8")
    rules = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            glob, *reason = line.split(maxsplit=1)
            rules.append((glob, f"{REPO_KEEP_PATH}: {reason[0] if reason else 'keep list'}"))
    return rules


def default_tree(gh: GitHub, default: str) -> dict[str, str] | None:
    """Path to blob sha on the default branch, or None when GitHub truncates the tree."""
    tree = gh.call("GET", f"/git/trees/{urllib.parse.quote(default)}?recursive=1")
    if tree.get("truncated"):
        return None
    return {item["path"]: item["sha"] for item in tree["tree"] if item["type"] != "tree"}


def content_in_default(comparison: dict, tree: dict[str, str] | None) -> bool:
    """Whether every file the branch changed since its merge base reads the same on main."""
    files = comparison.get("files") or []
    if tree is None or not files or len(files) >= COMPARE_FILE_LIMIT:
        return False
    for f in files:
        if f["status"] == "removed":
            if f["filename"] in tree:
                return False
        elif not f.get("sha") or tree.get(f["filename"]) != f["sha"]:
            return False
        if f["status"] == "renamed" and f.get("previous_filename") in tree:
            return False
    return True


def classify(gh: GitHub, args: argparse.Namespace, now: dt.datetime) -> tuple[str, list[Branch]]:
    info = gh.call("GET", "")
    default = info["default_branch"]
    open_refs: dict[str, int] = {}
    for pr in gh.pages("/pulls?state=open"):
        if pr["head"]["repo"] and pr["head"]["repo"]["full_name"] == gh.repo:
            open_refs[pr["head"]["ref"]] = pr["number"]
        open_refs.setdefault(pr["base"]["ref"], pr["number"])
    closed_tips: dict[tuple[str, str], int] = {}  # (branch, head sha) -> closed PR number
    for pr in gh.pages("/pulls?state=closed"):
        if pr["head"]["repo"] and pr["head"]["repo"]["full_name"] == gh.repo:
            closed_tips.setdefault((pr["head"]["ref"], pr["head"]["sha"]), pr["number"])
    names, prefixes = live_names(ROOT)
    rules = keep_rules(gh.repo.split("/")[1]) + repo_keep_rules(gh, default)
    tree_cache: list[dict[str, str] | None] = []

    def tree() -> dict[str, str] | None:  # the default branch's files, fetched once if needed
        if not tree_cache:
            tree_cache.append(default_tree(gh, default))
        return tree_cache[0]

    idle_cutoff = now - dt.timedelta(days=args.grace_days)
    done_cutoff = now - dt.timedelta(days=args.done_grace_days)
    branches = []
    for item in gh.pages("/branches"):
        name, sha = item["name"], item["commit"]["sha"]
        commit = gh.call("GET", f"/commits/{sha}")
        date = dt.datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
        if date <= done_cutoff:
            date = max(date, gh.last_push(name) or date)
        b = Branch(name, sha, date)
        rule = next((reason for glob, reason in rules if fnmatch.fnmatchcase(name, glob)), None)
        if name == default:
            b.keep = "default branch"
        elif item.get("protected"):
            b.keep = "protected branch"
        elif name in open_refs:
            b.keep = f"open PR #{open_refs[name]}"
        elif name in names:
            b.keep = "named in a live plans file"
        elif any(name.startswith(prefix) for prefix in prefixes):
            prefix = next(prefix for prefix in prefixes if name.startswith(prefix))
            b.keep = f"a live plans file names the template {prefix}..."
        elif rule:
            b.keep = f"branch-keep.txt: {rule}"
        elif date > done_cutoff:
            b.keep = f"activity within {args.done_grace_days} days"
        elif (name, sha) in closed_tips:
            b.why = f"PR #{closed_tips[(name, sha)]} closed at this tip"
        else:
            try:
                comparison = gh.call("GET", f"/compare/{urllib.parse.quote(default)}...{sha}")
            except urllib.error.HTTPError as err:
                if err.code != 404:
                    raise
                comparison = {"status": "unrelated"}  # no shared history with the default branch
            if comparison["status"] in ("behind", "identical"):
                b.why = f"tip already in {default}"
            elif comparison.get("files") and content_in_default(comparison, tree()):
                b.why = f"every file it changed is the same in {default}"
            elif date > idle_cutoff:
                b.keep = f"activity within {args.grace_days} days"
            else:
                b.why = f"no open PR, no activity for {args.grace_days} days"
        branches.append(b)
    branches.sort(key=lambda b: (b.keep == "", b.date))
    return default, branches


def table(rows: list[Branch], action: str) -> str:
    lines = ["| branch | sha | last activity | " + action + " |", "| --- | --- | --- | --- |"]
    for b in rows:
        lines.append(f"| `{b.name}` | `{b.sha[:12]}` | {b.date:%Y-%m-%d} | {b.keep or b.why or action} |")
    return "\n".join(lines)


def prune(args: argparse.Namespace) -> int:
    if not (ROOT / "TRACKER.md").is_file() or not (ROOT / "rows").is_dir():
        print("TRACKER.md or rows/ is missing: refusing to judge branches without the plans files.")
        return 2
    gh = GitHub(args.repo, os.environ.get("GH_TOKEN"))
    now = dt.datetime.now(dt.timezone.utc)
    _, branches = classify(gh, args, now)
    stale = [b for b in branches if not b.keep]
    kept = [b for b in branches if b.keep]
    mode = "apply" if args.apply else "dry run"
    head = (f"## Branch hygiene: {args.repo} ({mode}, {now:%Y-%m-%d})\n\n"
            f"{len(branches)} branches, {len(stale)} stale, {len(kept)} kept.\n")
    report = [head]
    status = 0
    if len(stale) > args.max_delete:
        report.append(f"**Stopped:** {len(stale)} stale branches exceed --max-delete "
                      f"{args.max_delete}. Nothing was deleted. Check the list, then rerun with a "
                      "higher limit if it is right.\n")
        status = 3
    done: list[Branch] = []
    if args.apply and status == 0:
        stamp = now.strftime("%Y%m%d")
        for b in stale:
            current = gh.branch_sha(b.name)
            if current != b.sha:
                b.keep = "moved during the run" if current else "already gone"
                continue
            ref = f"{ARCHIVE_PREFIX}{b.name}/{stamp}"
            try:
                gh.call("POST", "/git/refs", {"ref": ref, "sha": b.sha})
            except urllib.error.HTTPError as err:
                if err.code != 422:  # 422: this archive ref already exists from an earlier run
                    raise
            got = gh.call("GET", f"/git/ref/{ref[len('refs/'):]}")
            if got["object"]["sha"] != b.sha:
                b.keep = f"archive ref {ref} holds another commit"
                continue
            gh.call("DELETE", f"/git/refs/heads/{urllib.parse.quote(b.name)}")
            done.append(b)
        report.append(f"### Deleted ({len(done)}), each archived as `{ARCHIVE_PREFIX}<branch>/{stamp}`\n")
        report.append(table(done, "deleted") + "\n")
        report.append("Restore one with `python tools/branches.py restore --repo "
                      f"{args.repo} --branch <name>` or the workflow's restore input.\n")
        skipped = [b for b in stale if b not in done]
        if skipped:
            report.append("### Skipped at delete time\n\n" + table(skipped, "skipped") + "\n")
    else:
        report.append(f"### Would delete ({len(stale)})\n\n" + table(stale, "stale") + "\n")
    report.append(f"### Kept ({len(kept)})\n\n" + table(kept, "kept") + "\n")
    text = "\n".join(report)
    print(text)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    if args.log and done:
        with open(args.log, "a", encoding="utf-8") as fh:
            for b in done:
                fh.write(f"{now:%Y-%m-%dT%H:%MZ}\t{args.repo}\t{b.name}\t{b.sha}\t"
                         f"{ARCHIVE_PREFIX}{b.name}/{now:%Y%m%d}\n")
    return status


def archives(gh: GitHub) -> list[tuple[str, str, str]]:
    """``(branch, stamp, sha)`` for every archived branch, oldest stamp first."""
    try:
        refs = gh.pages("/git/matching-refs/archive/branches")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return []
        raise
    out = []
    for r in refs:
        branch, _, stamp = r["ref"][len(ARCHIVE_PREFIX):].rpartition("/")
        out.append((branch, stamp, r["object"]["sha"]))
    return sorted(out, key=lambda t: (t[0], t[1]))


def list_archives(args: argparse.Namespace) -> int:
    gh = GitHub(args.repo, os.environ.get("GH_TOKEN"))
    for branch, stamp, sha in archives(gh):
        print(f"{stamp}\t{sha}\t{branch}")
    return 0


def restore(args: argparse.Namespace) -> int:
    gh = GitHub(args.repo, os.environ.get("GH_TOKEN"))
    if gh.branch_sha(args.branch):
        print(f"Branch {args.branch} exists already; nothing restored.")
        return 1
    if args.ref:
        got = gh.call("GET", f"/git/ref/{args.ref.removeprefix('refs/')}")
        sha = got["object"]["sha"]
    else:
        found = [t for t in archives(gh) if t[0] == args.branch]
        if not found:
            print(f"No archive of {args.branch} in {args.repo}.")
            return 1
        sha = found[-1][2]
    gh.call("POST", "/git/refs", {"ref": f"refs/heads/{args.branch}", "sha": sha})
    print(f"Restored {args.branch} at {sha} in {args.repo}. Name it in your row's files or push to it, "
          "or the next weekly run deletes it again.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prune", help="list stale branches; with --apply, archive and delete them")
    p.add_argument("--repo", required=True)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--grace-days", type=int, default=14,
                   help="idle days before a branch with no closed PR at its tip goes")
    p.add_argument("--done-grace-days", type=int, default=3,
                   help="days before a branch whose tip is in main or ended a closed PR goes")
    p.add_argument("--max-delete", type=int, default=40)
    p.add_argument("--summary", help="append the report to this file (the job summary)")
    p.add_argument("--log", help="append one TSV line per deleted branch to this file")
    a = sub.add_parser("archives", help="list archived branches")
    a.add_argument("--repo", required=True)
    r = sub.add_parser("restore", help="recreate a deleted branch from its archive ref")
    r.add_argument("--repo", required=True)
    r.add_argument("--branch", required=True)
    r.add_argument("--ref", help="a specific archive ref; default: the newest for the branch")
    args = parser.parse_args(argv)
    return {"prune": prune, "archives": list_archives, "restore": restore}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
