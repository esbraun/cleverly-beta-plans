"""Private X314 output diagnostic. No dispatch, Git writes or clearance.

Use Python -I -B. Fetch plans origin/main before each authorized collect.
Run one collector at a time. Snapshot only the published JSON tree, keeping
logs and reports outside it. A restart uses the identical command and the
latest verified snapshot. Smoke and full have independent directories.
Preserve stderr separately. A failure marker or failure log requires
diagnosis before any retry, even if snapshot storage itself failed.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
from importlib import import_module
from importlib.metadata import version
import json
import multiprocessing
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PLANS = HERE.parents[1]
sys.path.insert(0, str(HERE))

import route_capture
import route_compare

COMMITS = {
    "R": "e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e",
    "D": "eccc61e254dce3543b2926218b3b6694e913a477",
    "C": "26a892ca2a3b0dbeae753083b1e5956a1c09a555",
}
DRAWS = {"smoke": 2, "full": 40}
THREADS = dict.fromkeys((
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "CLEVERLY_THREAD_LIMIT",
), "1")
# All three commits share this uv.lock. These are its Linux Python 3.13
# resolutions for the library dependencies and the pandas input backend.
LOCK = "c0880495278283ff6457f1d18f749c157bb9e9e4"
VERSIONS = {
    "numpy": "2.5.4", "scipy": "1.18.1", "scikit-learn": "1.9.1",
    "narwhals": "2.28.0", "joblib": "1.6.0", "cloudpickle": "3.1.2",
    "threadpoolctl": "3.8.0", "pandas": "3.1.1",
}
STUDIES = {
    "canonical_composite_drtmle": "0238ab52880304c8c33c0df83e5013d887f65274",
    "canonical_drtmle": "ac44080ce1be036121ae87180967f72af470e193",
    "canonical_mar_drtmle": "9d026251f277e5dfae9fc2c6f625a8867e88d069",
    "canonical_multi_arm_mar_drtmle": "0f4f1d6f46419ca9ddaeb3d66477da463c1fda8b",
}


class Invalid(ValueError):
    """Only constant messages or validated schedule labels belong here."""


def require(ok, message):
    if not ok:
        raise Invalid(message)


def git(repo, *args):
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        capture_output=True, check=True, text=True,
    ).stdout.strip()


def checkout(repo, sha):
    require(re.fullmatch("[a-f0-9]{40}", sha) and git(repo, "rev-parse", "HEAD") == sha
            and Path(git(repo, "rev-parse", "--show-toplevel")).resolve() == repo,
            "wrong checkout")
    require(not git(repo, "status", "--porcelain", "--untracked-files=all"), "dirty checkout")


def check_threads():
    require("NOGATE" not in os.environ and THREADS.items() <= os.environ.items(),
            "wrong thread or gate settings")


def check_collect(library, role):
    row = git(PLANS, "show", "refs/remotes/origin/main:rows/X314/row.md")
    require(row.startswith("---\n") and "\n---\n" in row and
            not re.search(r"(?mi)^\s*hold\s*:", row), "held or unreadable row")
    require(sys.platform == "linux" and platform.machine() == "x86_64"
            and Path(sys.prefix).resolve() == (library / ".venv").resolve(),
            "wrong platform or environment")
    check_threads()
    checkout(library, COMMITS[role])
    require({pkg: version(pkg) for pkg in VERSIONS} == VERSIONS, "dependency mismatch")
    files = {"uv.lock": LOCK, **{f"tests/studies/{s}.py": b for s, b in STUDIES.items()}}
    for name, blob in files.items():
        require(git(library, "hash-object", "--no-filters", name) == blob, "input mismatch")
    eol = git(library, "ls-files", "--eol", "src/cleverly", "tests").splitlines()
    require(eol and not any("w/crlf" in line or "w/mixed" in line for line in eol),
            "non-LF checkout")


def encode(value):
    return (json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


def manifest(plans, phase, workers, role):
    return dict(schema=1, plans=plans, phase=phase, draws=DRAWS[phase], workers=workers,
                kinds=list(route_capture.KINDS), role=role, commits=COMMITS, studies=STUDIES,
                python=platform.python_version(), system="linux-x86_64", lock=LOCK,
                versions=VERSIONS, threads=THREADS.copy(), nogate=False)


def schedule(phase):
    return {f"{j:02}-{i:02}.json": (kind, i)
            for i in range(DRAWS[phase]) for j, kind in enumerate(route_capture.KINDS)}


def envelope(meta, record, kind, i):
    route_compare.validate(record, kind, i)
    payload = dict(manifest_sha256=digest(meta), record=record)
    return encode(dict(payload, sha256=digest(payload)))


def read_role(folder, meta):
    if not folder.exists():
        return {}
    files = {p.name: p for p in folder.iterdir()}
    require(not any(name.endswith(".failure.json") for name in files),
            "failed attempt requires diagnosis before retry")
    jobs = schedule(meta["phase"])
    require(all(not p.is_symlink() and p.is_file() for p in files.values())
            and files.keys() <= jobs.keys() | {"manifest.json"}, "unexpected checkpoint")
    if not files:
        return {}
    require("manifest.json" in files and files["manifest.json"].read_bytes() == encode(meta),
            "missing or changed manifest")
    rows = {}
    for name, (kind, i) in jobs.items():
        if name in files:
            try:
                data = files[name].read_bytes()
                record = json.loads(data)["record"]
                require(data == envelope(meta, record, kind, i), "checkpoint mismatch")
            except Exception:
                raise Invalid(f"invalid checkpoint {meta['role']} {kind} {i}") from None
            rows[name] = record
    return rows


def load_records(root, plans, phase, workers=8):
    """Validate every present key, leaving gaps explicit for compare()."""
    for folder, allowed in ((root, DRAWS), (root / phase, COMMITS)):
        require(not folder.is_symlink() and (not folder.exists() or
                all(p.name in allowed and not p.is_symlink() and p.is_dir()
                    for p in folder.iterdir())), "unexpected directory entry")
    return {role: list(read_role(root / phase / role,
                                 manifest(plans, phase, workers, role)).values())
            for role in COMMITS}


def publish(root, path, data):
    # Same filesystem, outside the snapshot. Atomic no-clobber publication
    # also protects against an accidental second writer.
    with tempfile.NamedTemporaryFile(dir=root.parent) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def check_imports(library):
    for package, source in (("cleverly", library / "src"), ("tests", library)):
        require(package in sys.modules, "missing import")
        for name, module in tuple(sys.modules.items()):
            if name == package or name.startswith(package + "."):
                require(Path(module.__file__).resolve().is_relative_to(source / package),
                        "foreign import")


def capture_one(library, kind, i):
    check_threads()
    if "cleverly" not in sys.modules:
        # Import once before recording fit warnings. Import-time warnings
        # must not be attributed to whichever key a worker receives first.
        sys.path[:0] = [str(library / "src"), str(library)]
        import_module("cleverly")
        for name in STUDIES:
            import_module(f"tests.studies.{name}")
    check_imports(library)
    result = route_capture.capture(kind, i)
    check_imports(library)
    return result


def check_smoke(smoke):
    summary = route_compare.compare(smoke, draws=2)
    require(summary["complete"], "incomplete smoke")
    require(not summary["shape_defects"], "smoke shape defect")
    for route in summary["routes"].values():
        for label in ("R_to_C", "D_to_C"):
            require(not route["pairs"][label]["losses"]["union"]["count"],
                    "new loss in smoke")
    # Warnings, baseline differences and all other discrepancies still
    # require independent resolution before authorizing the full phase.


def mark_failure(folder, meta, name, key, stage, exc):
    # Keep two independent channels. Do not use the publication mechanism
    # that may just have failed. Even a truncated marker blocks resume.
    kind, i = key
    marker = dict(phase=meta["phase"], role=meta["role"], sc=kind, i=i,
                  stage=stage, manifest_sha256=digest(meta),
                  exception_sha256=digest([type(exc).__module__, type(exc).__qualname__]))
    raw = encode(marker)
    try:
        print(raw.decode().rstrip(), file=sys.stderr, flush=True)
    except (OSError, ValueError):
        pass
    try:
        with (folder / name).with_suffix(".failure.json").open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        return "marker write failed"
    return "marked"


def drain(root, folder, meta, tasks, failures):
    # The runner counts published files. A broken progress pipe must
    # never interrupt the drain or hide another worker's failure.
    for future in as_completed(tasks):
        if future.cancelled():
            continue
        name, key = tasks[future]
        stage = "worker"
        try:
            row = future.result()
            stage = "validation"
            raw = envelope(meta, row, *key)
            stage = "publication"
            publish(root, folder / name, raw)
        except Exception as exc:
            failures.append(mark_failure(folder, meta, name, key, stage, exc))
            for task in tasks:
                task.cancel()
    require(not failures, "diagnosis required, preserve stderr and snapshot: " +
            ", ".join(sorted(set(failures))))


def collect(args):
    root, phase, role = args.root, args.phase, args.version
    library = args.library.resolve(strict=True)
    check_collect(library, role)
    require(not root.resolve().is_relative_to(library), "output inside source")
    if phase == "full":
        smoke = load_records(root, args.plans, "smoke", args.workers)
        check_smoke(smoke)
    records = load_records(root, args.plans, phase, args.workers)
    folder = root / phase / role
    folder.mkdir(parents=True, exist_ok=True)
    meta = manifest(args.plans, phase, args.workers, role)
    if not (folder / "manifest.json").exists():
        publish(root, folder / "manifest.json", encode(meta))
    done = {(r["sc"], r["i"]) for r in records[role]}
    jobs = schedule(phase)
    with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        tasks, failures = {}, []
        for name, key in jobs.items():
            if key in done:
                continue
            try:
                tasks[pool.submit(capture_one, library, *key)] = (name, key)
            except Exception as exc:
                failures.append(mark_failure(folder, meta, name, key, "submission", exc))
                for task in tasks:
                    task.cancel()
                break
        drain(root, folder, meta, tasks, failures)
    check_collect(library, role)
    require(len(read_role(folder, meta)) == len(jobs), "incomplete role")


def report(args):
    records = load_records(args.root, args.plans, args.phase, args.workers)
    result = route_compare.compare(records, draws=DRAWS[args.phase])
    result["phase"] = args.phase
    result["manifests"] = {r: manifest(args.plans, args.phase, args.workers, r)
                           for r in COMMITS if records[r]}
    if args.phase == "full":
        smoke = load_records(args.root, args.plans, "smoke", args.workers)
        result["smoke_complete"] = route_compare.compare(smoke, draws=2)["complete"]
        differences = []
        for role in COMMITS:
            before = {(r["sc"], r["i"]): r for r in smoke[role]}
            after = {(r["sc"], r["i"]): r for r in records[role]}
            for key in schedule("smoke").values():
                if key not in before or key not in after or encode(before[key]) != encode(after[key]):
                    differences.append(dict(role=role, sc=key[0], i=key[1]))
        result["repeat_differences"] = differences
        if differences or not result["smoke_complete"]:
            result.update(complete=False, requires_review=True)
    sys.stdout.buffer.write(encode(result))
    return 0 if result["complete"] else 1


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--plans", required=True, help="full reviewed reader commit")
    common.add_argument("--root", type=Path, required=True)
    common.add_argument("--phase", choices=DRAWS, required=True)
    common.add_argument("--workers", type=int, choices=range(1, 9), default=8)
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    run = actions.add_parser("collect", parents=[common])
    run.add_argument("--version", choices=COMMITS, required=True)
    run.add_argument("--library", type=Path, required=True)
    actions.add_parser("report", parents=[common])
    args = parser.parse_args()
    require(sys.version_info[:2] == (3, 13) and sys.flags.isolated and sys.dont_write_bytecode,
            "use Python 3.13 -I -B")
    require(len(set(route_capture.KINDS)) == len(route_capture.KINDS) == 9, "wrong schedule")
    require(not args.root.resolve().is_relative_to(PLANS), "output inside plans")
    checkout(PLANS, args.plans)
    if args.action == "report":
        return report(args)
    collect(args)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Invalid as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("route driver failed, preserve checkpoints for review")
