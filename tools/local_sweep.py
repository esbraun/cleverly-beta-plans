"""The local queue machine's weekly sweep: run scratch, outputs, worktrees, Docker and caches.

    python tools/local_sweep.py [--apply] [--idle-days 14] [--force]

guide/studies.md ("Scratch and caches", "The local machine's weekly sweep") says what it keeps and
who reads its log. It deletes only with ``--apply``; without it, it prints what it would do. Each
step keeps anything holding a ``.keep-scratch`` file, anything changed in the last
``--idle-days`` days, and anything not yet committed and pushed:

1. **Run scratch.** ``tools/scratch.py --delete-idle`` on every ``<rslug>`` folder of
   ``%LOCALAPPDATA%/cleverly/runs``, so each run key is judged on its own (an old key of a study
   that is running again goes; the live key stays).
2. **Outputs roots** (``--outputs``, default ``~/x151-regen``-style roots listed in ``ROOTS``):
   top-level folders that are not git worktrees, idle for ``--idle-days``. Files and worktrees
   there are left to the next step or listed.
3. **Worktrees** of each ``--repo``: ``git worktree prune``; then a worktree is removed when it is
   not the main checkout, not locked, not under ``.claude/worktrees`` (live sessions own those),
   has no ``.keep-scratch``, is idle for ``--idle-days``, has a clean ``git status``, and its HEAD
   is on a remote branch. Anything else is listed with the reason it stayed.
4. **Docker**: ``python -m tests.canonical.docker_hygiene`` from a cleverly-tmle checkout of
   ``origin/main`` (``--tmle-main``, refreshed each run). Never a volume.
5. **Caches**: ``uv cache prune``. Big archives (``*.tar*``, ``*.tgz``, ``*.zip`` over 100 MB) in
   the outputs roots and ``%TEMP%`` are listed only, since the sweep cannot tell if they were
   pushed.

A file named ``HOLD`` next to this machine's sweep log folder (``~/local-queue/HOLD``) skips the
whole sweep: a timing run such as X138's calibration writes it so that no sweep competes for the
CPU. ``--force`` ignores it.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import scratch  # noqa: E402

HOME = Path.home()
QUEUE = HOME / "local-queue"
HOLD = QUEUE / "HOLD"
KEEP = QUEUE / "keep.txt"
MARKER = scratch.MARKER
LOCAL = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local"))
RUNS = LOCAL / "cleverly" / "runs"
PROJECTS = HOME / "Documents" / "Projects"
REPOS = (PROJECTS / "cleverly-tmle", PROJECTS / "cleverly-beta-plans")
ROOTS = (HOME / "x151-regen",)
TMLE_MAIN = QUEUE / "tmle-main"
ARCHIVE_SUFFIXES = (".tar", ".tgz", ".zip", ".gz")
BIG = 100 * 2**20


@dataclass
class Tree:
    path: Path
    head: str
    locked: bool
    prunable: bool


def git(repo: Path, *args: str, check: bool = True) -> str:
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                         check=check)
    return out.stdout.strip()


def worktrees(repo: Path) -> list[Tree]:
    """The repo's worktrees, from ``git worktree list --porcelain``."""
    trees: list[Tree] = []
    block: dict[str, str] = {}
    for line in [*git(repo, "worktree", "list", "--porcelain").splitlines(), ""]:
        if not line:
            if block:
                trees.append(Tree(Path(block["worktree"]), block.get("HEAD", ""),
                                  "locked" in block, "prunable" in block))
            block = {}
            continue
        key, _, value = line.partition(" ")
        block[key] = value
    return trees


def idle_days(path: Path, now: float, depth: int = 2) -> float:
    """Days since the newest change in the top ``depth`` levels of ``path`` (cheap on big trees)."""
    newest = path.stat().st_mtime
    level = [path]
    for _ in range(depth):
        nxt = []
        for d in level:
            try:
                for p in d.iterdir():
                    try:
                        newest = max(newest, p.stat().st_mtime)
                    except OSError:
                        continue
                    if p.is_dir() and not p.is_symlink() and p.name not in {".venv", ".git"}:
                        nxt.append(p)
            except OSError:
                continue
        level = nxt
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


def kept(path: Path) -> str | None:
    """The reason ``KEEP`` gives for ``path``, if it lists it."""
    if not KEEP.exists():
        return None
    for line in KEEP.read_text(encoding="utf-8").splitlines():
        entry, _, reason = line.partition("#")
        if entry.strip() and Path(entry.strip()).resolve() == path.resolve():
            return reason.strip() or "no reason"
    return None


def worktree_verdict(repo: Path, tree: Tree, *, main: Path, idle: float, now: float) -> str | None:
    """None when ``tree`` may be removed, else the reason it stays."""
    if tree.path.resolve() == main.resolve():
        return "main checkout"
    if tree.locked:
        return "locked"
    if QUEUE in tree.path.resolve().parents:
        return "the sweep's own checkout"
    if ".claude" in tree.path.parts and "worktrees" in tree.path.parts:
        return "a session's worktree"
    if (tree.path / MARKER).exists():
        return f"{MARKER}"
    if kept(tree.path):
        return f"listed in {KEEP.name}: {kept(tree.path)}"
    days = idle_days(tree.path, now)
    if days < idle:
        return f"changed {days:.1f} days ago"
    status = git(tree.path, "status", "--porcelain", check=False)
    if status:
        return f"uncommitted changes ({len(status.splitlines())} paths)"
    if not git(repo, "branch", "-r", "--contains", tree.head, check=False):
        return "HEAD is on no remote branch"
    return None


def sweep_worktrees(repo: Path, *, idle: float, apply: bool, now: float) -> None:
    git(repo, "worktree", "prune", *([] if apply else ["--dry-run", "--verbose"]), check=False)
    git(repo, "fetch", "-q", "--prune", "origin", check=False)
    for tree in worktrees(repo):
        if tree.prunable or not tree.path.exists():
            continue
        reason = worktree_verdict(repo, tree, main=repo, idle=idle, now=now)
        if reason is None:
            mb = size_mb(tree.path)
            print(f"remove  {mb:9.0f} MB  {tree.path}")
            if apply:
                git(repo, "worktree", "remove", "--force", str(tree.path), check=False)
                if tree.path.exists():
                    shutil.rmtree(tree.path, ignore_errors=True)
        else:
            print(f"keep              {tree.path}  ({reason})")


def sweep_roots(roots: list[Path], *, idle: float, apply: bool, now: float) -> None:
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.iterdir()):
            if not p.is_dir() or (p / ".git").exists():
                continue
            if (p / MARKER).exists() or kept(p):
                print(f"keep              {p}  ({MARKER} or {KEEP.name})")
                continue
            days = idle_days(p, now)
            if days < idle:
                continue
            mb = size_mb(p)
            print(f"delete  {mb:9.0f} MB  {p}  (not a worktree; unchanged for {days:.0f} days)")
            if apply:
                shutil.rmtree(p, ignore_errors=True)


def list_archives(roots: list[Path]) -> None:
    for root in roots:
        if not root.is_dir():
            continue
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                if f.endswith(ARCHIVE_SUFFIXES):
                    p = Path(dirpath) / f
                    try:
                        if p.stat().st_size >= BIG:
                            print(f"archive {p.stat().st_size / 2**20:9.0f} MB  {p}  (listed only)")
                    except OSError:
                        pass


def docker_hygiene(tmle_main: Path, *, apply: bool) -> None:
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        print("docker is not running: skipped")
        return
    tmle = REPOS[0]
    if not tmle_main.exists():
        git(tmle, "worktree", "add", "--detach", str(tmle_main), "origin/main")
    git(tmle_main, "checkout", "-q", "--detach", "origin/main")
    env = {**os.environ, "PYTHONPATH": str(tmle_main)}
    cmd = [sys.executable, "-m", "tests.canonical.docker_hygiene", *(["--apply"] if apply else [])]
    out = subprocess.run(cmd, cwd=tmle_main, env=env, capture_output=True, text=True)
    print(out.stdout.strip() or out.stderr.strip())


def free_gb() -> float:
    return shutil.disk_usage(HOME).free / 2**30


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apply", action="store_true", help="delete (otherwise list only)")
    parser.add_argument("--idle-days", type=float, default=14.0)
    parser.add_argument("--repo", action="append", type=Path, help="default: cleverly-tmle, plans")
    parser.add_argument("--outputs", action="append", type=Path, help="default: ROOTS")
    parser.add_argument("--tmle-main", type=Path, default=TMLE_MAIN)
    parser.add_argument("--force", action="store_true", help="sweep even when HOLD exists")
    args = parser.parse_args(argv)
    if HOLD.exists() and not args.force:
        print(f"{HOLD} exists ({HOLD.read_text(encoding='utf-8').strip()}): sweep skipped")
        return 0
    now = time.time()
    start = free_gb()
    print(f"local sweep {time.strftime('%Y-%m-%dT%H:%M:%S')}  apply={args.apply}  "
          f"free {start:.1f} GB")
    roots = args.outputs or list(ROOTS)
    print("\n== run scratch")
    if RUNS.is_dir():
        studies = []
        for p in sorted(RUNS.iterdir()):
            if not p.is_dir():
                continue
            if (p / MARKER).exists() or kept(p):
                print(f"keep   {p}  (the whole study: {MARKER} or {KEEP.name})")
                continue
            studies.append(p)
        scratch.main([*map(str, studies), "--delete-idle", "--idle-days", str(args.idle_days),
                      *(["--apply"] if args.apply else [])])
        if args.apply:
            for p in studies:
                if p.exists() and not any(p.iterdir()):
                    p.rmdir()
    print("\n== outputs roots")
    sweep_roots(roots, idle=args.idle_days, apply=args.apply, now=now)
    print("\n== worktrees")
    for repo in args.repo or list(REPOS):
        print(f"-- {repo}")
        sweep_worktrees(repo, idle=args.idle_days, apply=args.apply, now=now)
    print("\n== docker")
    docker_hygiene(args.tmle_main, apply=args.apply)
    print("\n== caches")
    if shutil.which("uv"):
        if args.apply:
            out = subprocess.run(["uv", "cache", "prune"], capture_output=True, text=True)
            print((out.stderr or out.stdout).strip())
        else:
            print("would run: uv cache prune")
    list_archives([*roots, Path(os.environ.get("TEMP", LOCAL / "Temp"))])
    print(f"\nfree {free_gb():.1f} GB (was {start:.1f} GB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
