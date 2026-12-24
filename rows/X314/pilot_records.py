"""X314 only. VM creates the private reference and validates rows. Operator stages bytes."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

COUNTS = {"smoke": 20, "pilot": 4000}
TERMINAL = {"summary.json", "failure.json"}
DATA = "rows/X314/pilot-data/"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(raw):
    obj = json.loads(raw)
    require(isinstance(obj, dict) and raw == encode(obj), "noncanonical record")
    return obj


def reference():
    # Only on the clean locked VM. Never call the fitting or aggregation entry points.
    sys.path.insert(0, str(Path.cwd()))
    from tests.studies import drtmle_sparse_support as driver

    jobs, boot = driver.schedule()
    env = driver._environment(8)
    ref, validators = {}, {}
    for phase, count in COUNTS.items():
        queue = jobs[phase]
        records = {job.filename: job.metadata() for job in queue}
        require(len(records) == len(queue) == count, "schedule mismatch")
        manifest = dict(phase=phase, environment=env, seed=driver.PRIMARY.seed,
                        bootstrap=boot[phase], schedule_sha256=driver._digest(list(records.values())),
                        draws_per_cell=driver.DEVELOPMENT[phase], cells=list(driver.CELLS))
        ref[phase] = dict(manifest=manifest, records=records)
        validators.update({f"{phase}/{job.filename}": job for job in queue})
    return ref, lambda name, row: driver._validate(validators[name], row)


def capture(root, phase):
    """Freeze terminal presence first. Published records are immutable."""
    phases = {"smoke", phase}
    require(all(p.name in phases and p.is_dir() and not p.is_symlink()
                for p in root.iterdir()), "unexpected phase")
    files = {}
    for part in sorted(phases):
        folder = root / part
        if not folder.exists():
            continue
        frozen = [folder / name for name in TERMINAL if (folder / name).exists()]
        paths = [p for p in folder.iterdir() if p.name not in TERMINAL and p.suffix != ".tmp"]
        for p in paths + frozen:
            require(p.is_file() and not p.is_symlink(), "unsafe source")
            files[f"{part}/{p.name}"] = p.read_bytes()
    return files


def pack(files, path):
    with tarfile.open(path, "x:gz", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))


def unpack(path, ref, phase, expected):
    blob = path.read_bytes()
    require(digest(blob) == expected, "wrong archive digest")
    require(path.with_suffix(".sha256").read_bytes() == f"{expected}  {path.name}\n".encode(),
            "wrong receipt")
    allowed = {f"{part}/{name}" for part in {"smoke", phase}
               for name in set(ref[part]["records"]) | TERMINAL | {"manifest.json"}}
    files = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as archive:
        for item in archive:
            require(item.type == tarfile.REGTYPE and item.name in allowed and item.name not in files
                    and not item.linkname and not item.pax_headers, "unsafe member")
            files[item.name] = archive.extractfile(item).read()
    return files


def verify(files, ref, phase, final, validate=None, preserve_failure=False):
    for part in ("smoke", "pilot") if phase == "pilot" else ("smoke",):
        spec = ref[part]
        manifest = spec["manifest"]
        records = spec["records"]
        prefix = part + "/"
        rows = {k.removeprefix(prefix): v for k, v in files.items() if k.startswith(prefix)}
        require(rows.pop("manifest.json", None) == encode(manifest), "manifest mismatch")
        run = digest(encode(manifest))
        summary = rows.pop("summary.json", None)
        if "failure.json" in rows:
            require(preserve_failure and part == phase and summary is None and not final,
                    "failure evidence: preserve privately and stop")
            failure = decode(rows.pop("failure.json"))
            require(failure["run"] == run and isinstance(failure["error"], str)
                    and (set(failure) == {"run", "stage", "error"} and failure["stage"] == "summary"
                         or set(failure) == {"run", "job", "error"}
                         and failure["job"] in records.values()), "wrong failure")
        hashes = {}
        for name, data in rows.items():
            entry = decode(data)
            row = entry["row"]
            require(set(entry) == {"row", "run", "sha256"} and entry["run"] == run
                    and entry["sha256"] == digest(encode(row)), "invalid row digest or run")
            meta = records[name]
            require(encode({k: row[k] for k in meta}) == encode(meta), "wrong draw metadata")
            if validate:
                validate(prefix + name, row)
            hashes[name] = entry["sha256"]
        require(summary is not None or (part == phase and not final), "summary missing")
        if summary is not None:
            result = decode(summary)
            keys = {"run", "draws_sha256", "summaries"}
            if part == "pilot":
                keys.add("power")
                require(isinstance(result["power"], dict) and result["power"], "missing power")
            require(hashes.keys() == records.keys() and len(hashes) == COUNTS[part]
                    and set(result) == keys and result["run"] == run
                    and result["draws_sha256"] == digest(encode(hashes))
                    and set(result["summaries"]) == set(manifest["cells"]), "bad summary")
            for cell, report in result["summaries"].items():
                require(report["phase"] == part and report["setting"] == cell
                        and report["bootstrap_seed"] == manifest["bootstrap"][cell]
                        and report["draws"] == manifest["draws_per_cell"]
                        and {"EY1", "ATE"} <= report.keys(), "wrong cell")
        print(part, "files", len(rows) + 1 + int(summary is not None))


def write_files(root, files):
    require(not root.is_symlink(), "unsafe destination")
    for name, raw in files.items():
        path = root / name
        require(not path.parent.is_symlink() and not path.is_symlink(), "unsafe path")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            require(path.read_bytes() == raw, "changed record")
        else:
            with path.open("xb") as stream:
                stream.write(raw)


def stage(files):
    def git(*args):
        return subprocess.check_output(["git", *args]).decode().splitlines()

    require(git("branch", "--show-current") == ["codex/x314-pilot-ckpt"]
            and not git("status", "--porcelain"), "use a clean checkpoint worktree root")
    expected = {}
    for name, raw in files.items():
        header = f"blob {len(raw)}\0".encode()
        expected[DATA + name] = hashlib.sha1(header + raw).hexdigest()
    for entry in git("ls-tree", "-r", "HEAD", "--", DATA):
        info, name = entry.split("\t")
        require(info == f"100644 blob {expected[name]}", "changed or missing prior record")
    write_files(Path(DATA), files)
    git("add", "-f", "--sparse", "--", DATA)
    index = set(git("ls-files", "--stage", "--", DATA))
    require(index == {f"100644 {oid} 0\t{name}" for name, oid in expected.items()},
            "unexpected staged paths or bytes")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("reference", "pack", "restore", "stage", "audit"))
    parser.add_argument("ref", type=Path)
    parser.add_argument("--phase", choices=COUNTS)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--sha")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    validate = None
    if args.mode == "stage":
        ref = decode(args.ref.read_bytes())
    else:
        ref, validate = reference()
        if args.mode == "reference":
            with args.ref.open("xb") as stream:
                stream.write(encode(ref))
            return
        require(encode(ref) == args.ref.read_bytes(), "changed environment or schedule")
    if args.mode == "pack":
        files = capture(args.root, args.phase)
        verify(files, ref, args.phase, args.final, validate, preserve_failure=True)
        pack(files, args.archive)
        return
    files = unpack(args.archive, ref, args.phase, args.sha)
    verify(files, ref, args.phase, args.final, validate)
    if args.mode == "stage":
        stage(files)
    if args.mode == "restore":
        require(not any(args.root.iterdir()), "restore into empty output only")
        write_files(args.root, files)


if __name__ == "__main__":
    main()
