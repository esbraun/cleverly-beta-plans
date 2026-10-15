"""Run the X46 study `longitudinal-repeated-crossfit` in parts that survive a reclaimed container.

Standard library only.  Run it with any Python 3.11+; it starts the study itself with the run
environment's interpreter (``--venv``).  RUNBOOK.md in this directory gives the order.

Subcommands
-----------
env      build the run environment from cleverly-tmle's uv.lock, then print the resume key
key      print the resume key of this commit and environment
check    refuse unless HEAD is the declared commit, equal to its pushed upstream, and clean
chunk    fit one part (or its first K replicates), pushing new checkpoints every few minutes
push     copy the scratch's finished checkpoints to the checkpoint store and push them
restore  pull the checkpoint store back into the scratch, clear stale markers, verify the key
status   count finished replicates per fit set, in the scratch and in the store

Durable storage is a branch of a git remote (default: the plans repo's ``origin``, branch
``x46-checkpoints``).  The store holds ``<slug>/<key12>/_key.json`` and
``<slug>/<key12>/checkpoints/**/*.pkl.gz``: the finished replicates only, never ``_lock`` or a
``.started``, ``.kills`` or ``.tmp`` marker.  A checkpoint is written by an atomic rename, so a
``.pkl.gz`` that exists is complete and can be copied while the part runs.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLANS = HERE.parents[1]
SLUG = "longitudinal-repeated-crossfit"
PART_MODULE = "tests.canonical.longitudinal_repeated_crossfit.part"
THREADS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
PYTHON_VERSION = "3.13.16"
MARKERS = ("_lock",)
MARKER_SUFFIXES = (".started", ".kills", ".tmp")

#: Prints the scratch, the key text exactly as ``_claim_scratch`` stamps it, and its digest.
KEY_SNIPPET = """
import json
from tests.canonical.longitudinal_repeated_crossfit import part
from tests.canonical.regenerate import canonical, digest
directory, key = part.scratch()
text = json.dumps(canonical(key), sort_keys=True, indent=1) + "\\n"
print(json.dumps({"scratch": str(directory), "digest": digest(key)[:12], "text": text}))
"""


def defaults() -> dict[str, str]:
    home = Path(os.environ.get("X46_HOME", "/home/claude"))
    return {
        "repo": os.environ.get("X46_REPO", str(home / "cleverly-tmle")),
        "venv": os.environ.get("X46_VENV", str(home / "x46-venv")),
        "localappdata": os.environ.get("X46_LOCALAPPDATA", str(home / "x46-runs")),
        "store": os.environ.get("X46_STORE", str(home / "x46-checkpoints")),
        "remote": os.environ.get("X46_REMOTE", ""),
        "branch": os.environ.get("X46_BRANCH", "x46-checkpoints"),
        "declared": os.environ.get("X46_DECLARED", ""),
    }


def say(text: str) -> None:
    print(f"[x46run {time.strftime('%H:%M:%S')}] {text}", flush=True)


def git(*arguments: str, cwd: Path, check: bool = True) -> str:
    done = subprocess.run(
        ["git", *arguments], cwd=cwd, capture_output=True, text=True, check=False
    )
    if check and done.returncode != 0:
        raise SystemExit(
            f"git {' '.join(arguments)} failed in {cwd}:\n{done.stderr.strip()}"
        )
    return done.stdout.strip()


def run_env(options: argparse.Namespace) -> dict[str, str]:
    """The environment every study process gets: threads at 1 and the run's LOCALAPPDATA."""
    env = dict(os.environ)
    env.update({name: "1" for name in THREADS})
    env["LOCALAPPDATA"] = options.localappdata
    env.pop("PYTHONPATH", None)
    return env


def python(options: argparse.Namespace) -> str:
    path = Path(options.venv) / "bin" / "python"
    if not path.exists():
        raise SystemExit(
            f"no run environment at {options.venv}; run `x46run.py env` first"
        )
    return str(path)


def resume_key(options: argparse.Namespace) -> dict[str, str]:
    done = subprocess.run(
        [python(options), "-c", KEY_SNIPPET],
        cwd=options.repo,
        env=run_env(options),
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise SystemExit(f"the resume key could not be computed:\n{done.stderr}")
    return json.loads(done.stdout.strip().splitlines()[-1])


def remote_url(options: argparse.Namespace) -> str:
    return options.remote or git("remote", "get-url", "origin", cwd=PLANS)


# ------------------------------------------------------------------------------- commands


def cmd_env(options: argparse.Namespace) -> None:
    """Build the run environment from uv.lock: the same versions, so the same resume key."""
    env = dict(os.environ, UV_PROJECT_ENVIRONMENT=options.venv)
    command = [
        "uv", "sync", "--frozen", "--extra", "dev", "--python", PYTHON_VERSION, "--no-progress",
    ]  # fmt: skip
    say(f"UV_PROJECT_ENVIRONMENT={options.venv} {' '.join(command)}")
    subprocess.run(command, cwd=options.repo, env=env, check=True)
    if git("status", "--porcelain", cwd=Path(options.repo)):
        raise SystemExit(
            "the environment build changed the cleverly-tmle tree; stop and inspect"
        )
    cmd_key(options)


def cmd_key(options: argparse.Namespace) -> None:
    key = resume_key(options)
    say(f"scratch {key['scratch']}")
    say(f"key {key['digest']}: {json.dumps(json.loads(key['text']), sort_keys=True)}")


def cmd_check(options: argparse.Namespace) -> None:
    repo = Path(options.repo)
    head = git("rev-parse", "HEAD", cwd=repo)
    upstream = git("rev-parse", "@{u}", cwd=repo, check=False)
    problems = []
    if not options.declared:
        problems.append("no declared commit: pass --declared or set X46_DECLARED")
    elif head != options.declared:
        problems.append(f"HEAD {head} is not the declared commit {options.declared}")
    if head != upstream:
        problems.append(
            f"HEAD {head} is not its pushed upstream {upstream or '(none)'}"
        )
    status = git("status", "--porcelain", "--untracked-files=all", cwd=repo)
    if status:
        problems.append(f"the tree is not clean: {status.splitlines()[:5]}")
    if problems:
        raise SystemExit("refused:\n  " + "\n  ".join(problems))
    say(f"HEAD {head} is the declared commit, pushed and clean")


def store_dir(options: argparse.Namespace, digest: str) -> Path:
    return Path(options.store) / SLUG / digest


def ensure_store(options: argparse.Namespace) -> Path:
    """Clone or update the checkpoint branch; create it when the remote has none."""
    store = Path(options.store)
    url = remote_url(options)
    if (store / ".git").exists():
        git("pull", "--ff-only", "-q", "origin", options.branch, cwd=store, check=False)
        return store
    store.parent.mkdir(parents=True, exist_ok=True)
    exists = git("ls-remote", "--heads", url, options.branch, cwd=store.parent)
    if exists:
        git(
            "clone", "-q", "--single-branch", "--branch", options.branch, url, str(store),
            cwd=store.parent,
        )  # fmt: skip
    else:
        store.mkdir(parents=True, exist_ok=True)
        git("init", "-q", cwd=store)
        git("checkout", "-q", "--orphan", options.branch, cwd=store)
        git("remote", "add", "origin", url, cwd=store)
        (store / "README.md").write_text(
            "Checkpoints of the X46 study run. Scratch data, not a plan. See "
            "_x46/run/RUNBOOK.md on the plans branch.\n",
            encoding="utf-8",
        )
        commit(store, "x46 checkpoints: start the branch")
        push(store, options.branch, first=True)
    return store


def commit(store: Path, message: str) -> bool:
    git("add", "-A", "-f", ".", cwd=store)
    if not git("status", "--porcelain", cwd=store):
        return False
    name = git("config", "user.name", cwd=PLANS, check=False) or "Claude"
    email = (
        git("config", "user.email", cwd=PLANS, check=False) or "noreply@anthropic.com"
    )
    git(
        "-c", f"user.name={name}", "-c", f"user.email={email}",
        "commit", "-q", "-m", message, "-m",
        "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>\n"
        "Claude-Session: https://claude.ai/code/session_01CCRLoajeXs5duAYniSY7L3",
        cwd=store,
    )  # fmt: skip
    return True


def push(store: Path, branch: str, *, first: bool = False) -> None:
    for attempt in range(5):
        arguments = [
            "push",
            "-q",
            *(["-u"] if first else []),
            "origin",
            f"HEAD:{branch}",
        ]
        done = subprocess.run(
            ["git", *arguments], cwd=store, capture_output=True, text=True, check=False
        )
        if done.returncode == 0:
            return
        say(f"push attempt {attempt + 1} failed: {done.stderr.strip()[:300]}")
        time.sleep(2 ** (attempt + 1))
    raise SystemExit(
        "the checkpoint push failed five times; the local scratch still holds them"
    )


def finished(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*.pkl.gz") if path.is_file())


def cmd_push(options: argparse.Namespace, *, key: dict[str, str] | None = None) -> int:
    """Copy every finished checkpoint not yet in the store, commit and push; return the count."""
    key = key or resume_key(options)
    scratch = Path(key["scratch"])
    if not (scratch / "_key.json").exists():
        say(f"nothing to push: {scratch} has no _key.json")
        return 0
    store = ensure_store(options)
    target = store_dir(options, key["digest"])
    target.mkdir(parents=True, exist_ok=True)
    stamp = (scratch / "_key.json").read_text(encoding="utf-8")
    if stamp != key["text"]:
        raise SystemExit(
            f"{scratch}/_key.json is not this environment's key; not pushing"
        )
    (target / "_key.json").write_text(stamp, encoding="utf-8")
    copied = 0
    for path in finished(scratch / "checkpoints"):
        destination = target / path.relative_to(scratch)
        if destination.exists() and destination.stat().st_size == path.stat().st_size:
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        copied += 1
    total = len(finished(target / "checkpoints"))
    if commit(
        store, f"x46 checkpoints {key['digest']}: {total} replicates (+{copied})"
    ):
        push(store, options.branch)
        say(
            f"pushed {copied} new checkpoints; the store holds {total} for key {key['digest']}"
        )
    else:
        say(f"no new checkpoints; the store holds {total} for key {key['digest']}")
    return copied


def running_parts() -> list[str]:
    done = subprocess.run(
        ["ps", "-eo", "pid,args"], capture_output=True, text=True, check=False
    )
    mine = str(os.getpid())
    return [
        line.strip()
        for line in done.stdout.splitlines()
        if PART_MODULE in line and "x46run" not in line and line.split()[0] != mine
    ]


def cmd_restore(options: argparse.Namespace) -> None:
    """Put the stored checkpoints back, clear stale markers, and verify the resume key."""
    active = running_parts()
    if active:
        raise SystemExit(f"refused: a part is running: {active}")
    key = resume_key(options)
    scratch = Path(key["scratch"])
    store = ensure_store(options)
    source = store_dir(options, key["digest"])
    if not (source / "_key.json").exists():
        stored = (
            sorted(path.name for path in (store / SLUG).glob("*"))
            if (store / SLUG).exists()
            else []
        )
        raise SystemExit(
            f"refused: the store has no checkpoints for key {key['digest']} (it has {stored}). "
            f"The commit or the environment differs from the run's; rebuild with `env` at the "
            f"declared commit"
        )
    stored_text = (source / "_key.json").read_text(encoding="utf-8")
    if stored_text != key["text"]:
        raise SystemExit(
            "refused: the stored _key.json differs from this environment's key"
        )
    scratch.mkdir(parents=True, exist_ok=True)
    local_stamp = scratch / "_key.json"
    if local_stamp.exists() and local_stamp.read_text(encoding="utf-8") != key["text"]:
        raise SystemExit(f"refused: {local_stamp} holds another key")
    local_stamp.write_text(stored_text, encoding="utf-8")
    restored = 0
    for path in finished(source / "checkpoints"):
        destination = scratch / path.relative_to(source)
        if destination.exists():
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        restored += 1
    cleared = []
    for name in MARKERS:
        if (scratch / name).exists():
            (scratch / name).unlink()
            cleared.append(name)
    for suffix in MARKER_SUFFIXES:
        for path in (scratch / "checkpoints").rglob(f"*{suffix}"):
            path.unlink()
            cleared.append(path.name)
    say(
        f"restored {restored} checkpoints into {scratch} "
        f"({len(finished(scratch / 'checkpoints'))} present); cleared {len(cleared)} markers"
        + (f": {cleared[:6]}" if cleared else "")
    )


def cmd_chunk(options: argparse.Namespace) -> None:
    """Fit one part, push new checkpoints every ``--every`` seconds and at the end."""
    cmd_check(options)
    key = resume_key(options)
    logs = Path(options.localappdata) / "x46-logs"
    logs.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    log = logs / f"{options.part}-{options.first or 'all'}-{stamp}.log"
    command = [
        python(options),
        "-m",
        PART_MODULE,
        "--part",
        options.part,
        "--jobs",
        str(options.jobs),
    ]
    if options.first is not None:
        command += ["--first", str(options.first)]
    say(f"key {key['digest']}; log {log}")
    say(" ".join(command))
    with log.open("w", encoding="utf-8") as stream:
        process = subprocess.Popen(
            command,
            cwd=options.repo,
            env=run_env(options),
            stdout=stream,
            stderr=subprocess.STDOUT,
        )

        def forward(signum: int, _frame: object) -> None:
            process.send_signal(signum)

        signal.signal(signal.SIGTERM, forward)
        last = time.monotonic()
        while process.poll() is None:
            time.sleep(5)
            if options.every > 0 and time.monotonic() - last >= options.every:
                cmd_push(options, key=key)
                last = time.monotonic()
    code = process.returncode
    cmd_push(options, key=key)
    tail = log.read_text(encoding="utf-8").splitlines()[-5:]
    say(f"{options.part} exited {code}; last lines:\n  " + "\n  ".join(tail))
    if code != 0:
        raise SystemExit(code)


def cmd_status(options: argparse.Namespace) -> None:
    key = resume_key(options)
    scratch = Path(key["scratch"]) / "checkpoints"
    store = store_dir(options, key["digest"]) / "checkpoints"
    labels: dict[str, list[int]] = {}
    for index, root in enumerate((scratch, store)):
        if not root.exists():
            continue
        for path in finished(root):
            label = str(path.parent.relative_to(root))
            labels.setdefault(label, [0, 0])[index] += 1
    say(f"key {key['digest']}: finished replicates (scratch, store)")
    for label, (local, stored) in sorted(labels.items()):
        print(f"  {label:60s} {local:6d} {stored:6d}")
    if not labels:
        print("  none")
    print(f"  running: {running_parts() or 'no part'}")


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    found = defaults()
    parser.add_argument("--repo", default=found["repo"])
    parser.add_argument("--venv", default=found["venv"])
    parser.add_argument("--localappdata", default=found["localappdata"])
    parser.add_argument("--store", default=found["store"])
    parser.add_argument("--remote", default=found["remote"])
    parser.add_argument("--branch", default=found["branch"])
    parser.add_argument("--declared", default=found["declared"])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("env", "key", "check", "push", "restore", "status"):
        commands.add_parser(name)
    chunk = commands.add_parser("chunk")
    chunk.add_argument("--part", required=True)
    chunk.add_argument("--first", type=int, default=None)
    chunk.add_argument("--jobs", type=int, default=4)
    chunk.add_argument("--every", type=int, default=900, help="seconds between pushes")
    options = parser.parse_args(arguments)
    {
        "env": cmd_env,
        "key": cmd_key,
        "check": cmd_check,
        "push": cmd_push,
        "restore": cmd_restore,
        "chunk": cmd_chunk,
        "status": cmd_status,
    }[options.command](options)


if __name__ == "__main__":
    sys.exit(main())
