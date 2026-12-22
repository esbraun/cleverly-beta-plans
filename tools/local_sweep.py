"""The local queue machine's weekly sweep: run scratch, outputs, worktrees, Docker and caches.

    python tools/local_sweep.py [--apply] [--idle-days 14] [--force]

guide/studies.md ("The local machine's weekly sweep") says what it keeps and who reads its log.
It deletes only with ``--apply``; without it, it prints what it would do. Every step keeps
anything holding a ``.keep-scratch`` file, anything listed in ``~/local-queue/keep.txt``,
anything with a change anywhere inside it in the last ``--idle-days`` days, and anything not yet
committed and pushed. When a check cannot be made (git fails, a file cannot be read), the thing
is kept.

1. **Run scratch.** Each run key ``%LOCALAPPDATA%/cleverly/runs/<study>/<key>`` is judged on its
   own: an idle key goes, a live key of the same study stays.
2. **Outputs roots** (``ROOTS``): top-level folders with no git worktree anywhere inside them.
   A ``<name>-out`` (or ``-outN``) folder stays while its sibling worktree ``<name>`` exists.
3. **Worktrees** of each repo: ``git worktree prune``; then a worktree is removed when it is not
   the main checkout, not locked, not under ``.claude/worktrees`` (live sessions own those), not
   the sweep's own, idle, ``git status --ignored`` shows nothing but tool caches, and its HEAD is
   on a remote branch. Only ``git worktree remove`` removes one; a refusal is reported, never
   forced past.
4. **Docker**: ``python -m tests.canonical.docker_hygiene`` from a cleverly-tmle checkout of
   ``origin/main`` (refreshed each run). Never a volume.
5. **Caches**: ``uv cache prune``. Archives over 100 MB are listed only, since the sweep cannot
   tell whether they were pushed.
6. **Listed only**, for the local queue thread to deal with: full (not lean) checkouts, clones of
   either repo beside the one clone each needs, and the history (``.git``) and untracked or
   ignored entries over 100 MB of a main checkout, which no step above looks at.

``~/local-queue/HOLD`` (one line: why, until when) skips the whole sweep: a timing run such as
X138's calibration writes it. ``--force`` ignores it. A failure in one entry or one step is
printed and the sweep goes on.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

MARKER = ".keep-scratch"
HOME = Path.home()
QUEUE = HOME / "local-queue"
HOLD = QUEUE / "HOLD"
KEEP = QUEUE / "keep.txt"
LOCAL = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local"))
RUNS = LOCAL / "cleverly" / "runs"
PROJECTS = HOME / "Documents" / "Projects"
REPOS = (PROJECTS / "cleverly-tmle", PROJECTS / "cleverly-beta-plans")
ROOTS = (HOME / "x151-regen",)
TMLE_MAIN = QUEUE / "tmle-main"
ARCHIVE_SUFFIXES = (".tar", ".tgz", ".zip", ".gz")
BIG = 100 * 2**20
#: Ignored paths a worktree may hold and still be removed: rebuildable tool state only.
CACHE_PARTS = {".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".nox",
               ".tox", ".hypothesis", "build", "dist", "_build", ".ipynb_checkpoints"}
CACHE_SUFFIXES = (".egg-info", ".pyc")
#: Folders whose contents say nothing about whether the owner is still in use.
SKIP_WALK = {".venv", ".git", "node_modules", "__pycache__"}
OUT_SUFFIX = re.compile(r"-out\d*$")


@dataclass
class Tree:
    path: Path
    head: str
    locked: bool
    prunable: bool


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, encoding="utf-8",
                          errors="replace")


def parse_worktrees(porcelain: str) -> list[Tree]:
    """The worktrees in ``git worktree list --porcelain`` output; the first is the main one."""
    trees: list[Tree] = []
    block: dict[str, str] = {}
    for line in [*porcelain.splitlines(), ""]:
        if not line:
            if "worktree" in block:
                trees.append(Tree(Path(block["worktree"]), block.get("HEAD", ""),
                                  "locked" in block, "prunable" in block))
            block = {}
            continue
        key, _, value = line.partition(" ")
        block[key] = value
    return trees


def same(a: Path, b: Path) -> bool:
    try:
        return os.path.normcase(a.resolve()) == os.path.normcase(b.resolve())
    except OSError:
        return False


def keep_entries() -> dict[str, str]:
    """``keep.txt`` as {normalised path: reason}; BOM-tolerant, ``~`` and ``%VAR%`` expanded."""
    if not KEEP.exists():
        return {}
    entries: dict[str, str] = {}
    raw = KEEP.read_bytes()
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")
    for line in text.splitlines():
        entry, _, reason = line.partition("#")
        entry = entry.strip()
        if entry:
            path = Path(os.path.expandvars(os.path.expanduser(entry)))
            entries[os.path.normcase(str(path.resolve()))] = reason.strip() or "no reason"
    return entries


def kept(path: Path) -> str | None:
    """Why ``path`` must stay (a marker in it, or a keep-list line), or None."""
    if (path / MARKER).exists():
        return MARKER
    try:
        reason = keep_entries().get(os.path.normcase(str(path.resolve())))
    except OSError:
        return None
    return f"{KEEP.name}: {reason}" if reason else None


def idle_days(path: Path, now: float) -> float:
    """Days since the newest change anywhere under ``path`` (tool caches and ``.git`` aside)."""
    newest = path.stat().st_mtime
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in SKIP_WALK]
        for name in (*dirs, *files):
            try:
                newest = max(newest, os.lstat(os.path.join(root, name)).st_mtime)
            except OSError:
                continue
    return (now - newest) / 86400


def size_mb(path: Path) -> float:
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total / 2**20


def _writable_retry(func: Callable[..., object], path: str, _exc: object) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def remove_tree(path: Path) -> str | None:
    """Delete ``path``; the error text if any of it could not go."""
    try:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, onerror=_writable_retry)
        else:
            path.unlink()
    except OSError as exc:
        return str(exc)
    return None


def has_git(path: Path) -> bool:
    """Whether a git checkout or worktree sits anywhere under ``path``."""
    for root, dirs, files in os.walk(path):
        if ".git" in dirs or ".git" in files:
            return True
        dirs[:] = [d for d in dirs if d not in SKIP_WALK]
    return False


def is_cache(path: str) -> bool:
    parts = Path(path.rstrip("/")).parts
    return any(p in CACHE_PARTS for p in parts) or path.rstrip("/").endswith(CACHE_SUFFIXES)


def worktree_verdict(repo: Path, tree: Tree, *, main: Path, idle: float, now: float) -> str | None:
    """None when ``tree`` may be removed, else the reason it stays."""
    if same(tree.path, main):
        return "main checkout"
    if tree.locked:
        return "locked"
    parts = tree.path.parts
    if any(a == ".claude" and b == "worktrees" for a, b in zip(parts, parts[1:])):
        return "a session's worktree"
    if same(tree.path, QUEUE) or any(same(p, QUEUE) for p in tree.path.parents):
        return "the sweep's own checkout"
    reason = kept(tree.path)
    if reason:
        return reason
    days = idle_days(tree.path, now)
    if days < idle:
        return f"changed {days:.1f} days ago"
    status = git(tree.path, "status", "--porcelain", "-z", "--ignored", "--untracked-files=all")
    if status.returncode != 0:
        return f"git status failed: {status.stderr.strip()[:120]}"
    unsaved = []
    records = iter(status.stdout.split("\0"))
    for record in records:
        if not record:
            continue
        code, name = record[:2], record[3:]
        if code[0] in "RC":
            next(records, None)  # a rename's second field is its old path
        if code == "!!" and is_cache(name):
            continue
        unsaved.append(name)
    if unsaved:
        return f"uncommitted, untracked or ignored files ({len(unsaved)}, e.g. {unsaved[0]})"
    remote = git(repo, "branch", "-r", "--contains", tree.head)
    if remote.returncode != 0 or not remote.stdout.strip():
        return "HEAD is on no remote branch"
    return None


def sweep_worktrees(repo: Path, *, idle: float, apply: bool, now: float) -> None:
    git(repo, "worktree", "prune", *([] if apply else ["--dry-run"]))
    git(repo, "fetch", "-q", "--prune", "origin")
    listing = git(repo, "worktree", "list", "--porcelain")
    if listing.returncode != 0:
        print(f"git worktree list failed in {repo}: skipped")
        return
    trees = parse_worktrees(listing.stdout)
    if not trees:
        return
    main = trees[0].path
    for tree in trees:
        if tree.prunable or not tree.path.exists():
            continue
        reason = worktree_verdict(repo, tree, main=main, idle=idle, now=now)
        if reason is not None:
            print(f"keep              {tree.path}  ({reason})")
            continue
        print(f"remove  {size_mb(tree.path):9.0f} MB  {tree.path}")
        if apply:
            out = git(repo, "worktree", "remove", str(tree.path))
            if out.returncode != 0:
                print(f"  not removed: {out.stderr.strip()[:200]}")


def sweep_runs(runs: Path, *, idle: float, apply: bool, now: float) -> None:
    if not runs.is_dir():
        return
    for study in sorted(p for p in runs.iterdir() if p.is_dir()):
        reason = kept(study)
        if reason:
            print(f"keep              {study}  (the whole study: {reason})")
            continue
        for key in sorted(study.iterdir()):
            reason = kept(key) if key.is_dir() else None
            if reason:
                print(f"keep              {key}  ({reason})")
                continue
            try:
                days = idle_days(key, now) if key.is_dir() else (now - key.stat().st_mtime) / 86400
            except OSError as exc:
                print(f"keep              {key}  (unreadable: {exc})")
                continue
            if days < idle:
                continue
            print(f"delete  {size_mb(key):9.0f} MB  {key}  (unchanged for {days:.0f} days)")
            if apply:
                err = remove_tree(key)
                if err:
                    print(f"  not fully deleted: {err[:200]}")
        if apply and study.exists() and not any(study.iterdir()):
            study.rmdir()


def sweep_roots(roots: list[Path], *, idle: float, apply: bool, now: float) -> None:
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.iterdir()):
            if not p.is_dir():
                continue
            reason = kept(p)
            if reason:
                print(f"keep              {p}  ({reason})")
                continue
            base = OUT_SUFFIX.sub("", p.name)
            if base != p.name and (root / base).is_dir():
                continue
            if has_git(p):
                continue
            days = idle_days(p, now)
            if days < idle:
                continue
            print(f"delete  {size_mb(p):9.0f} MB  {p}  (not a worktree; unchanged for {days:.0f} days)")
            if apply:
                err = remove_tree(p)
                if err:
                    print(f"  not fully deleted: {err[:200]}")


def list_archives(roots: list[Path]) -> None:
    for root in roots:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_WALK]
            for f in files:
                if f.endswith(ARCHIVE_SUFFIXES):
                    p = Path(dirpath) / f
                    try:
                        if p.stat().st_size >= BIG:
                            print(f"archive {p.stat().st_size / 2**20:9.0f} MB  {p}  (listed only)")
                    except OSError:
                        pass


def is_full(tree: Path) -> bool:
    """Whether git can read ``tree`` and does not call it sparse."""
    if git(tree, "rev-parse", "--git-dir").returncode != 0:
        return False
    return git(tree, "config", "--type=bool", "core.sparseCheckout").stdout.strip() != "true"


def extra_clones(places: list[Path], repos: list[Path]) -> list[Path]:
    """Clones of either repo up to two folders below ``places``, other than ``repos``."""
    found: list[Path] = []
    for place in places:
        for config in [*place.glob("*/.git/config"), *place.glob("*/*/.git/config")]:
            clone = config.parent.parent
            if any(same(clone, known) for known in [*repos, *found]):
                continue
            try:
                text = config.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(f"/{repo.name}" in text for repo in repos):
                found.append(clone)
    return sorted(found)


def list_checkouts(repos: list[Path], places: list[Path]) -> None:
    for repo in repos:
        if not repo.is_dir():
            continue
        listing = git(repo, "worktree", "list", "--porcelain")
        status = git(repo, "status", "--porcelain", "-z", "--ignored")
        if listing.returncode != 0 or status.returncode != 0:
            print(f"git cannot read {repo}: skipped ({(listing.stderr or status.stderr).strip()[:120]})")
            continue
        for tree in parse_worktrees(listing.stdout):
            if tree.path.is_dir() and is_full(tree.path):
                print(f"full    {size_mb(tree.path):9.0f} MB  {tree.path}  (listed only)")
        entries = [("untracked", repo / r[3:]) for r in status.stdout.split("\0")
                   if r[:2] in ("??", "!!")]
        for kind, entry in [("history", repo / ".git"), *entries]:
            if not entry.exists():
                continue
            mb = size_mb(entry) if entry.is_dir() else entry.stat().st_size / 2**20
            if mb * 2**20 >= BIG:
                print(f"{kind:9} {mb:7.0f} MB  {entry}  (listed only)")
    for clone in extra_clones(places, repos):
        print(f"clone   {size_mb(clone):9.0f} MB  {clone}  (listed only)")


def docker_hygiene(tmle_main: Path, *, apply: bool) -> None:
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        print("docker is not running: skipped")
        return
    tmle = REPOS[0]
    if not tmle_main.exists():
        git(tmle, "worktree", "add", "--detach", str(tmle_main), "origin/main")
    if git(tmle_main, "checkout", "-q", "--detach", "origin/main").returncode != 0:
        print(f"could not check out origin/main in {tmle_main}: skipped")
        return
    env = {**os.environ, "PYTHONPATH": str(tmle_main)}
    cmd = [sys.executable, "-m", "tests.canonical.docker_hygiene", *(["--apply"] if apply else [])]
    out = subprocess.run(cmd, cwd=tmle_main, env=env, capture_output=True, text=True)
    print(out.stdout.strip() or out.stderr.strip())


def free_gb() -> float:
    return shutil.disk_usage(HOME).free / 2**30


def step(name: str, func: Callable[[], None]) -> None:
    print(f"\n== {name}")
    try:
        func()
    except Exception as exc:  # noqa: BLE001 - one failed step must not stop the others
        print(f"step failed: {type(exc).__name__}: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apply", action="store_true", help="delete (otherwise list only)")
    parser.add_argument("--idle-days", type=float, default=14.0)
    parser.add_argument("--force", action="store_true", help="sweep even when HOLD exists")
    args = parser.parse_args(argv)
    if HOLD.exists() and not args.force:
        print(f"{HOLD} exists ({HOLD.read_text(encoding='utf-8-sig', errors='replace').strip()}): "
              "sweep skipped")
        return 0
    now, start, idle, apply = time.time(), free_gb(), args.idle_days, args.apply
    print(f"local sweep {time.strftime('%Y-%m-%dT%H:%M:%S')}  apply={apply}  free {start:.1f} GB")
    roots = list(ROOTS)
    step("run scratch", lambda: sweep_runs(RUNS, idle=idle, apply=apply, now=now))
    step("outputs roots", lambda: sweep_roots(roots, idle=idle, apply=apply, now=now))
    for repo in REPOS:
        step(f"worktrees of {repo}", lambda r=repo: sweep_worktrees(r, idle=idle, apply=apply, now=now))
    step("docker", lambda: docker_hygiene(TMLE_MAIN, apply=apply))

    def caches() -> None:
        if apply and shutil.which("uv"):
            out = subprocess.run(["uv", "cache", "prune"], capture_output=True, text=True)
            print((out.stderr or out.stdout).strip())
        elif shutil.which("uv"):
            print("would run: uv cache prune")
        list_archives([*roots, Path(os.environ.get("TEMP", LOCAL / "Temp"))])

    step("caches", caches)
    step("checkouts", lambda: list_checkouts(list(REPOS), [HOME, PROJECTS, QUEUE, *roots]))
    print(f"\nfree {free_gb():.1f} GB (was {start:.1f} GB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
