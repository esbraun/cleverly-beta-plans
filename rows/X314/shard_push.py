"""Publish one X314 receipt from the trusted operator checkout, one writer per shard.

Use a clean dedicated sparse plans worktree on codex/x314-sI-of-K-ckpt
including rows/X314/shard-data/I-of-K. Keep private inputs outside Git.
Start --parent at the full PLANS commit and --tip at root. Save returned
commit and tip together privately before ack and use them for the next pair.

Repeat identical arguments after a lost response or failed push. If the
worktree was lost, fetch and check out the checkpoint branch at the remote
head (PLANS if never pushed) and repeat with the last acknowledged pair.
If staging was interrupted, inspect status privately and move only the
uncommitted pending SHA directory aside after unstaging its exact path.
Stop on any unexplained changes. Never ack on error or force push.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import shard_backup as backup
from shard_backup import require


ORIGINS = {"https://github.com/esbraun/cleverly-beta-plans.git",
           "git@github.com:esbraun/cleverly-beta-plans.git"}


def publish(args):
    work = args.worktree.resolve(strict=True)
    parent = args.parent
    require(re.fullmatch("[0-9a-f]{40}", parent), "invalid git pin")
    pending = backup.sha(args.next)
    for path in (args.download, args.ref):
        private = path.resolve(strict=True)
        require(not private.is_relative_to(work) and not work.is_relative_to(private)
                and not any((p / ".git").exists() for p in private.parents)
                and not (private / ".git").exists(), "private input in checkout")
    ref = backup.decode(backup.read(args.ref, args.ref_sha))
    backup.check_paths(ref)
    identity = ref["identity"]
    i, k = identity["index"], identity["total"]
    require(type(i) is type(k) is int and 1 <= i <= k and identity["shard"] == f"{i}/{k}",
            "wrong shard")
    label = f"{i}-of-{k}"
    branch = f"refs/heads/codex/x314-s{label}-ckpt"
    prefix = f"rows/X314/shard-data/{label}"
    chain = work / prefix
    for folder in (chain, *chain.parents):
        if folder == work:
            break
        require(not folder.is_symlink() and not folder.is_junction(), "unsafe public chain")

    def git(*argv):
        result = subprocess.run(["git", "--no-replace-objects", *argv], cwd=work,
                                capture_output=True, check=True)
        return result.stdout.decode().rstrip("\n")

    def remote():
        line = git("ls-remote", "--refs", "origin", branch)
        if not line:
            return None
        oid, name = line.split("\t")
        require(name == branch and re.fullmatch("[0-9a-f]{40}", oid), "wrong remote ref")
        return oid

    def clean():
        require(git("symbolic-ref", "HEAD") == branch and
                not git("status", "--porcelain", "--untracked-files=all"), "wrong or dirty branch")
        return git("rev-parse", "HEAD")

    require(Path(git("rev-parse", "--show-toplevel")).resolve() == work
            and git("config", "--bool", "core.sparseCheckout") == "true",
            "need sparse worktree root")
    origin = git("remote", "get-url", "--all", "origin")
    require(origin in ORIGINS and origin == git("remote", "get-url", "--push", "--all", "origin"),
            "wrong plans origin")
    head = clean()
    prior = remote()
    baseline = None if args.tip == "root" else parent
    require(prior == baseline or (head != parent and prior == head), "unexpected remote")
    message = f"X314 checkpoint {i}/{k} {pending}"

    def check_commit(oid):
        require(git("show", "-s", "--format=%P%n%B", oid) == parent + "\n" + message,
                "unexpected checkpoint commit")

    if head != parent:
        check_commit(head)
        require((chain / pending).is_dir(), "missing checkpoint directory")
    snapshots, _ = backup.history(chain, args.tip, ref)
    directories = git("ls-tree", "--name-only", parent, "--", prefix + "/").splitlines()
    require(set(directories) == {f"{prefix}/{p.name}" for p, _ in snapshots},
            "wrong receipt chain")
    if snapshots:
        require(git("log", "-1", "--format=%s", parent)
                == f"X314 checkpoint {i}/{k} {args.tip}", "wrong previous checkpoint")
    require(not (chain / pending).is_junction(), "unsafe pending folder")

    result = backup.verify(chain, args.tip, ref, args.download, pending)
    folder = chain / pending
    receipt = backup.decode(backup.read(folder / "receipt.json", pending))
    expected = {"receipt.json": pending}
    expected.update({f"{j:06}.bin": sha for j, (sha, _) in enumerate(receipt["parts"])})
    blobs = {}
    for name, sha in expected.items():
        path = folder / name
        raw = backup.read(path, sha)
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode(), usedforsecurity=False)
        blob.update(raw)
        blobs[path.relative_to(work).as_posix()] = blob.hexdigest()
        del raw

    def check_tree(tree):
        changes = git("diff-tree", "--no-renames", "--no-commit-id", "-r", "--name-status",
                      parent, tree)
        require(changes.splitlines() == sorted("A\t" + p for p in blobs), "unexpected delta")
        entries = git("ls-tree", "-r", tree, "--", f"{prefix}/{pending}")
        require(sorted(entries.splitlines()) == sorted(f"100644 blob {oid}\t{p}" for p, oid in blobs.items()),
                "Git changed public bytes")

    if head == parent:
        git("add", "-f", "--", *blobs)
        check_tree(git("write-tree"))
        git("commit", "-m", message)
        head = clean()
        check_commit(head)
    check_tree(head)
    if prior != head:
        require(remote() == baseline, "remote moved")
        git("push", "--no-follow-tags", "--recurse-submodules=no", "origin", f"{head}:{branch}")
    require(remote() == head and clean() == head, "checkpoint push unconfirmed")
    return dict(result, commit=head)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("worktree", "ref", "download"):
        parser.add_argument("--" + key, type=Path, required=True)
    for key in ("parent", "ref-sha", "tip", "next"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(publish(args)))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Git {exc.cmd[2]} failed. Inspect privately and withhold ack.\n")
    except Exception:
        parser.exit(1, "Checkpoint rejected. Retain privately, inspect verify and withhold ack.\n")


if __name__ == "__main__":
    main()
