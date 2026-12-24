"""X314 declared shards. Never deserialize a checkpoint in this transport.

Production and restore require a Linux VM. Windows operators can verify the
original LF bytes. On the clean locked VM run reference in the pinned checkout. Retain the private
reference and its SHA independently. Start at tip root. Serialize captures, save
each printed SHA over the trusted operator channel BEFORE uploading the folder
with that name (receipt last). Use immutable storage. If interrupted, a complete
download and that SHA suffice to retry verify. With no trusted SHA or incomplete
upload, resume from the previous verified tip. Never infer trust from a listing.

Verify takes a separate public chain and a single private download folder. Push
only the newly staged SHA folder, then advance tip. Keep the private downloads
including private.bin, which holds the stamp, optional log and current markers.
If verify reports a private-only snapshot, retain the entire original private
download and trusted SHA for review. Do not push, acknowledge, resume or rerun.
For restore on an equivalent locked VM assemble those complete folders under
their SHA names in a private chain, pass the operator's verified tip and use a
new output directory. Require --final for merge inputs, omit it for resume.
"""
import argparse
from collections import deque
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import pickletools
import re
import runpy
import stat
import sys
import time
from tempfile import TemporaryDirectory

LIMIT = 80_000_000
SLUG = "drtmle-sparse-support"
SUFFIX = ".pkl.gz"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sha(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value), "invalid SHA")
    return value


def read(path, expected=None):
    require(not path.is_symlink() and path.is_file(), "unsafe or missing file")
    raw = path.read_bytes()
    if expected is not None:
        require(digest(raw) == sha(expected), "checksum mismatch")
    return raw


def decode(raw):
    value = json.loads(raw)
    require(type(value) is dict and encode(value) == raw, "noncanonical metadata")
    return value


def reference(head, shard):
    # Use the driver's own RUN instance, including its primary allocation.
    sys.path.insert(0, str(Path.cwd()))
    from tests.canonical.sharded_run import driver, machine, parse_shard

    script = Path.cwd() / "tests/canonical" / SLUG / "regenerate.py"
    run = runpy.run_path(str(script))["RUN"]
    i, k = parse_shard(shard)
    r = run.study.PRIMARY_REPLICATES
    key = run.run_key(r)
    require(re.fullmatch("[0-9a-f]{40}", head) and key["git"] == dict(head=head, clean=True),
            "wrong commit or dirty checkout")
    paths = sorted(p.as_posix() for p in run.checkpoint_files(r, (i, k)))
    identity = dict(slug=run.record.slug, shard=f"{i}/{k}", index=i, total=k,
                    replicates=r, declared=True, head=head, key=driver.digest(key),
                    run_key=driver.canonical(key), keys=len(paths), machine=machine())
    return dict(identity=identity, paths=paths)


def check_paths(ref):
    paths = ref["paths"]
    require(ref["identity"]["slug"] == SLUG and len(paths) == ref["identity"]["keys"]
            and paths and paths == sorted(set(paths)), "wrong schedule")
    for path in paths:
        require(re.fullmatch(r"cleverly/(primary|properties)/[0-9a-f]{24}\.pkl\.gz", path),
                "unexpected checkpoint path")


def version(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    require(stat.S_ISREG(info.st_mode), "unsafe checkpoint or marker")
    return (info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns, info.st_mtime_ns)


def key_state(path, final):
    """Intersect two ordered observations of one key around the marker reads.

    A kill increments .kills before removing .started. A genuine active retry
    writes its own .started after that increment. Never accept a transition
    window or an ambiguous timestamp tie. Only this key needs a retry.
    """
    stem = path.name[:-len(SUFFIX)]
    kills, started, tmp = (path.with_name(stem + ext) for ext in (".kills", ".started", ".tmp"))
    files = (kills, started, path, tmp)
    for attempt in range(5):
        if attempt:
            time.sleep(0.01)
        before = [version(p) for p in files]
        k, s, complete, writing = before
        if final:
            require(not (s or writing), "unfinished key at final")
        values = {}
        try:
            if k:
                values["kills"] = kills.read_bytes()
            if s and not complete:
                values["started"] = started.read_bytes()
        except FileNotFoundError:
            continue
        if before[::-1] != [version(p) for p in reversed(files)]:
            continue
        if k and s and not complete and s[-1] <= k[-1]:
            continue
        if all(re.fullmatch(rb"[1-9][0-9]*\n", raw) for raw in values.values()):
            return bool(complete), {name: raw.decode() for name, raw in values.items()}
    raise ValueError("unstable or ambiguous marker state, retry capture")


def inventory(root, paths, final):
    require(root.is_dir() and not root.is_symlink(), "unsafe output")
    allowed = {"shard.json", "run.log"}
    folders = {"checkpoints", "checkpoints/cleverly"}
    for path in paths:
        folders.add("checkpoints/" + path.rsplit("/", 1)[0])
        stem = "checkpoints/" + path[:-len(SUFFIX)]
        allowed.update(stem + ext for ext in (SUFFIX, ".kills", ".started", ".tmp"))
    if not final:
        allowed.add(".shard.json.tmp")
    pending = [root]
    while pending:
        for p in pending.pop().iterdir():
            name = p.relative_to(root).as_posix()
            require(not p.is_symlink(), "symlink in shard")
            if name in folders and p.is_dir():
                pending.append(p)
            else:
                require(name in allowed and (p.is_file() or (not final and not p.exists())),
                        "unexpected entry")
    # Directory listings validate names only. Look up even unlisted markers.
    completed, markers = {}, {}
    for i, name in enumerate(paths):
        path = root / "checkpoints" / name
        complete, values = key_state(path, final)
        if complete:
            completed[i] = path
        if values:
            markers[str(i)] = values
    return completed, markers


def check_private(raw, ref, done, final):
    obj = decode(raw)
    require(set(obj) == {"stamp", "log", "markers"}, "private fields")
    record = json.loads(obj["stamp"])
    expected = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    require(obj["stamp"] == expected, "invalid shard stamp")
    complete = record.pop("complete")
    runs = record.pop("runs")
    seconds = record.pop("seconds")
    require(encode(record) == encode(ref["identity"]), "shard identity mismatch")
    require(complete is final and type(runs) is list and len(runs) == int(final),
            "terminal state mismatch")
    require(seconds == sum(run["seconds"] for run in runs) and math.isfinite(seconds)
            and seconds >= 0, "invalid elapsed time")
    log = obj["log"]
    if log is not None:
        title = f"=== {SLUG} shard {record['shard']}\n"
        require(log.startswith(title) and log.endswith("\n\n"), "incomplete log")
    if final:
        require(len(done) == len(ref["paths"]) and log, "incomplete final")
        # run_log hashes the starting stamp before ShardedRun publishes success.
        initial = dict(record, runs=[], seconds=0, complete=False)
        start = (json.dumps(initial, indent=1, sort_keys=True) + "\n").encode()
        suffix = f"\nexit code: 0\nsha256 shard.json: {digest(start)}\n\n"
        require(log.split("=== ")[-1].startswith(title[4:]) and log.endswith(suffix),
                "wrong final log or starting stamp")
    for index, values in obj["markers"].items():
        i = int(index)
        require(str(i) == index and 0 <= i < len(ref["paths"]), "marker index")
        require(values and set(values) <= ({"kills"} if i in done else {"kills", "started"}),
                "marker kind")
        for value in values.values():
            require(re.fullmatch("[1-9][0-9]*\n", value), "marker value")
    return obj


def history(chain, tip, ref, download=None):
    """Follow authenticated parents. Only receipts are needed for incremental capture."""
    reverse = []
    while tip != "root":
        sha(tip)
        folder = download if download is not None else chain / tip
        download = None
        require(not folder.is_symlink(), "unsafe snapshot")
        packed = read(folder / "receipt.json", tip)
        require(len(packed) <= LIMIT, "oversized receipt")
        receipt = decode(packed)
        require(set(receipt) == {"ref", "parent", "private", "final", "parts", "cleared"}
                and type(receipt["cleared"]) is bool
                and receipt["ref"] == digest(encode(ref)), "wrong reference or fields")
        sha(receipt["private"])
        reverse.append((folder, receipt))
        tip = receipt["parent"]
    done = {}
    snapshots = reverse[::-1]
    for pos, (_, receipt) in enumerate(snapshots):
        require(type(receipt["final"]) is bool and type(receipt["parts"]) is list
                and (not receipt["final"] or pos == len(snapshots)-1), "invalid chain")
        for checksum, rows in receipt["parts"]:
            sha(checksum)
            require(type(rows) is list and rows, "empty part")
            size = 0
            for i, length, checksum in rows:
                require(type(i) is int and 0 <= i < len(ref["paths"]) and i not in done
                        and type(length) is int and length > 0, "invalid or repeated key")
                done[i] = sha(checksum)
                size += length
            require(size <= LIMIT, "oversized part")
        if receipt["final"]:
            require(len(done) == len(ref["paths"]), "missing keys")
    return snapshots, done


def publish(temp, dest):
    if dest.exists():
        require(not dest.is_symlink() and sorted(p.name for p in dest.iterdir())
                == sorted(p.name for p in temp.iterdir()), "conflicting snapshot")
        for p in temp.iterdir():
            require(read(dest / p.name) == read(p), "conflicting bytes")
    else:
        temp.rename(dest)


def publishable(raw):
    """Producer only. Inspect the locked driver's protocol 5 _Outcome tuple.

    The driver serializes (value, None) or (substitute, failure_dict). A fresh
    tuple with second item None ends in these structural opcodes. Inspect actual
    opcodes so byte strings containing the same suffix cannot grant clearance.
    This is a check of trusted driver output, never a general pickle sanitizer.
    """
    tail = deque(maxlen=4)
    with gzip.GzipFile(fileobj=io.BytesIO(raw), mode="rb") as stream:
        try:
            ops = pickletools.genops(stream)
            opcode, protocol, _ = next(ops)
            valid = opcode.name == "PROTO" and protocol == 5
            for opcode, _, _ in ops:
                if opcode.name != "FRAME":
                    tail.append(opcode.name)
        except (ValueError, StopIteration, IndexError, OverflowError):
            valid = False
        # Force gzip CRC verification and reject trailing payloads.
        while stream.read(1024 * 1024):
            valid = False
    return valid and list(tail) == ["NONE", "TUPLE2", "MEMOIZE", "STOP"]


def capture(root, chain, tip, ref, final):
    snapshots, done = history(chain, tip, ref)
    require(not snapshots or not snapshots[-1][1]["final"], "already complete")
    require(all(r["cleared"] for _, r in snapshots), "private-only ancestor")
    require(not root.is_symlink(), "unsafe output")
    stamp = read(root / "shard.json")
    found, markers = inventory(root, ref["paths"], final)
    require(done.keys() <= found.keys(), "lost checkpoint")
    log = read(root / "run.log").decode() if (root / "run.log").exists() else None
    private = encode(dict(stamp=stamp.decode(), log=log, markers=markers))
    check_private(private, ref, found, final)
    cleared = True
    parts = []
    chain.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=chain) as scratch:
        temp = Path(scratch) / "snapshot"
        temp.mkdir()
        (temp / "private.bin").write_bytes(private)

        def flush():
            (temp / f"{len(parts):06}.bin").write_bytes(data)
            parts.append([digest(data), rows])

        data, rows = bytearray(), []
        for i, path in sorted(found.items()):
            raw = read(path)
            checksum = digest(raw)
            if i in done:
                require(done[i] == checksum, "published checkpoint changed")
                continue
            require(raw.startswith(b"\x1f\x8b\x08") and len(raw) <= LIMIT, "invalid checkpoint")
            if not publishable(raw):
                cleared = False
            if len(data) + len(raw) > LIMIT:
                flush()
                data, rows = bytearray(), []
            data.extend(raw)
            rows.append([i, len(raw), checksum])
        if rows:
            flush()
        require(read(root / "shard.json") == stamp, "stamp changed during capture")
        receipt = encode(dict(ref=digest(encode(ref)), parent=tip, private=digest(private),
                              parts=parts, final=final, cleared=cleared))
        require(len(receipt) <= LIMIT, "oversized receipt")
        (temp / "receipt.json").write_bytes(receipt)
        publish(temp, chain / digest(receipt))
        return digest(receipt)

def consume(folder, receipt, ref, done, stage=None, output=None):
    names = {f"{j:06}.bin" for j in range(len(receipt["parts"]))}
    require({p.name for p in folder.iterdir()} == names | {"receipt.json", "private.bin"},
            "unexpected snapshot contents")
    private = read(folder / "private.bin", receipt["private"])
    obj = check_private(private, ref, done, receipt["final"])
    for j, (checksum, rows) in enumerate(receipt["parts"]):
        name = f"{j:06}.bin"
        raw = read(folder / name, checksum)
        require(len(raw) == sum(row[1] for row in rows), "trailing or missing bytes")
        start = 0
        for i, size, expected in rows:
            blob = raw[start:start + size]
            require(blob.startswith(b"\x1f\x8b\x08") and digest(blob) == expected,
                    "checkpoint hash or format")
            if output is not None:
                path = output / "checkpoints" / ref["paths"][i]
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as handle:
                    handle.write(blob)
            start += size
        if stage is not None:
            (stage / name).write_bytes(raw)
    return obj


def verify(chain, tip, ref, download, expected):
    sha(expected)
    require(not download.resolve().is_relative_to(chain.resolve()), "private download under public chain")
    snapshots, done = history(chain, expected, ref, download)
    folder, receipt = snapshots[-1]
    require(receipt["parent"] == tip, "wrong previous receipt")
    if not all(r["cleared"] for _, r in snapshots):
        consume(folder, receipt, ref, done)
        raise ValueError("verified private-only snapshot, retain for review and withhold ack")
    chain.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=chain) as scratch:
        stage = Path(scratch) / "public"
        stage.mkdir()
        consume(folder, receipt, ref, done, stage=stage)
        (stage / "receipt.json").write_bytes(read(folder / "receipt.json", expected))
        publish(stage, chain / expected)
    return dict(tip=expected, completed=len(done), total=len(ref["paths"]), final=receipt["final"])


def restore(root, chain, tip, ref, head, final):
    require(not root.exists() and not root.is_symlink(), "output must be new")
    require(encode(reference(head, ref["identity"]["shard"])) == encode(ref),
            "incompatible checkout, schedule or machine")
    snapshots, _ = history(chain, tip, ref)
    require(snapshots and snapshots[-1][1]["final"] is final, "wrong restore mode")
    require(all(r["cleared"] for _, r in snapshots), "private-only snapshot")
    with TemporaryDirectory(dir=root.parent) as scratch:
        output = Path(scratch) / "output"
        output.mkdir()
        done = set()
        for folder, receipt in snapshots:
            done.update(i for _, rows in receipt["parts"] for i, _, _ in rows)
            obj = consume(folder, receipt, ref, done, output=output)
        (output / "shard.json").write_bytes(obj["stamp"].encode())
        if obj["log"] is not None:
            (output / "run.log").write_bytes(obj["log"].encode())
        for index, values in obj["markers"].items():
            stem = ref["paths"][int(index)][:-len(SUFFIX)]
            for kind, value in values.items():
                path = output / "checkpoints" / f"{stem}.{kind}"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(value.encode())
        output.rename(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("reference", "capture", "verify", "restore"):
        cmd = sub.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--ref", type=Path, required=True)
        if name in {"reference", "restore"}:
            cmd.add_argument("--head", required=True)
        if name == "reference":
            cmd.add_argument("--shard", required=True)
            continue
        cmd.add_argument("--ref-sha", required=True)
        cmd.add_argument("--chain", type=Path, required=True)
        cmd.add_argument("--tip", required=True)
        if name == "verify":
            cmd.add_argument("--download", type=Path, required=True)
            cmd.add_argument("--next", required=True)
        else:
            cmd.add_argument("--root", type=Path, required=True)
            cmd.add_argument("--final", action="store_true")
    args = parser.parse_args()
    if args.command != "verify":
        require(sys.platform == "linux", "production and restore require Linux")
    if args.command == "reference":
        ref = reference(args.head, args.shard)
        check_paths(ref)
        with args.ref.open("xb") as handle:
            handle.write(encode(ref))
        print(digest(encode(ref)))
        return
    ref = decode(read(args.ref, args.ref_sha))
    check_paths(ref)
    if args.command == "capture":
        print(capture(args.root, args.chain, args.tip, ref, args.final))
    elif args.command == "verify":
        print(json.dumps(verify(args.chain, args.tip, ref, args.download, args.next)))
    else:
        restore(args.root, args.chain, args.tip, ref, args.head, args.final)


if __name__ == "__main__":
    main()
