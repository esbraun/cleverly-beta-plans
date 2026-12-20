"""Checkpoint driver for the two F6 cells. Only the R supervisor invokes this file."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import gzip
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time

import cleverly
import numpy as np

import primary_main as shared
import f6_sample as law
import f6_stats as stats
from primary_main import canonical, require, revision

WORKERS = 7


def stamp(rev, stage):
    require(os.environ["F6_REV"] == rev and re.fullmatch("[0-9a-f]{40}", rev), "wrong pin")
    require(Path(cleverly.__file__).resolve() ==
            Path(os.environ["F6_LIB"]).resolve() / "src/cleverly/__init__.py", "wrong library")
    pilot = os.environ["F6_PILOT"]
    require((stage == "pilot" and pilot == "") or
            (stage == "main" and pilot not in (rev, "0"*40) and re.fullmatch("[0-9a-f]{40}", pilot)),
            "missing pilot evidence")
    require(not sys.flags.optimize and not os.environ.get("PYTHONOPTIMIZE"), "optimized process")
    meta = shared.provenance(rev)
    require(meta["arch"] == "x86_64" and meta["workers"] == WORKERS, "unexpected platform")
    files = law.archives()
    for module in (shared, law, stats):
        require(Path(module.__file__).resolve() == law.HERE / (module.__name__ + ".py"),
                "unexpected driver dependency")
    files.extend(law.HERE/f for f in ("primary_main.py", "f6.py", "f6_sample.py",
                                       "f6_stats.py", "f6_worker.py"))
    files.extend(law.AUDIT / "briefs" / f for f in ("R-F6-design.md", "R-F6-worker.md",
                                                    "R_worker.py", "short.sh"))
    files.append(law.AUDIT/"reviews/R-F6-design.md")
    hashes = {}
    for p in files:
        require(not p.is_symlink() and revision(p.parent, "rev-parse", "HEAD:./"+p.name) ==
                revision(p.parent, "hash-object", "--no-filters", p.name), "dirty " + p.name)
        hashes[p.relative_to(law.PLANS).as_posix()] = sha256(p.read_bytes()).hexdigest()
    meta.pop("brief")
    meta.pop("script")
    return dict(meta, protocol="F6.1", stage=stage, pilot_evidence=pilot, files=hashes,
                truths=law.truths())


def valid_estimate(r, archive_error):
    require(r.keys() == law.blank().keys(), "estimate schema")
    require(isinstance(r["problems"], list) and
            all(isinstance(p, str) and p for p in r["problems"]), "issue schema")
    state = r["state"]
    require(state in ("issued", "withheld", "error", "invalid"), "record state")
    for key in ("psi", "se", "lo", "hi", "reference_df", "factor_count", "label_count",
                "multiplier", "direct", "base", "v3"):
        x = r[key]
        require(x is None or (type(x) in (float, int) and math.isfinite(x)), "numeric field")
    for key in ("fit_status", "status", "label", "reason", "support_row", "scale"):
        require(r[key] is None or type(r[key]) is str, "text field")
    if state == "error":
        require(archive_error and r == law.blank(), "unrecorded fit failure")
        return
    if state == "invalid":
        require(r["problems"], "invalid return without reason")
    else:
        require(r["psi"] is not None and r["supplies"] is (state == "issued"), "issuance")
        if state == "issued":
            require(None not in (r["lo"], r["hi"], r["se"]) and
                    r["lo"] <= r["hi"] and r["se"] > 0, "malformed SE or CI")
        else:
            require(all(r[k] is None for k in ("se", "lo", "hi")), "withheld payload")
    if archive_error:
        require(r["v3"] is None, "error retained as historical success")
    if not r["problems"]:
        require(r["status"] and r["fit_status"] and r["label"] in ("supported", "experimental")
                and r["scale"] and r["reason"] is not None and
                law.supplies_inference(r["status"]) == r["supplies"], "inference metadata")
        require(r["direct"] is not None and r["direct"] >= 0 and r["base"] is not None and
                r["base"] >= 0, "missing cluster variances")
        if not archive_error:
            require(r["v3"] is not None and r["v3"] >= 0 and law.close(r["direct"], r["v3"]),
                    "historical variance")
        if state == "issued":
            require(all(r[k] is not None and r[k] > 0 for k in
                        ("multiplier", "factor_count", "label_count")), "missing leverage")
            law.check_public(r["se"], r["base"], r["multiplier"])


def check_rows(rows, meta):
    require([a["rep"] for a in rows] == list(range(meta["start"], meta["stop"])),
            "duplicate, missing or reordered attempt")
    for a in rows:
        require(set(a) == {"rep", "seed", "digest", "treated", "archive_error", "estimates",
                           "discarded_count_errors"}
                and set(a["estimates"]) == set(law.KEYS) and
                type(a["archive_error"]) is str and type(a["rep"]) is int, "attempt schema")
        cell, i = meta["cell"], a["rep"]
        repairs = a["discarded_count_errors"]
        require(type(repairs) is list and len(repairs) <= len(law.KEYS) and
                all("floor_count" in s and s.startswith("AttributeError:") for s in repairs),
                "unexpected ancillary error")
        require(a["archive_error"] or len(repairs) in (0, len(law.KEYS)), "partial adaptation")
        require(canonical(a["seed"]) == canonical(law.entropy(cell, i)), "wrong seed")
        _, digest, g = law.expected_input(cell, i)
        require(a["digest"] == digest and type(a["treated"]) is int and
                a["treated"] == int(g.sum()), "input fingerprint")
        for r in a["estimates"].values():
            valid_estimate(r, a["archive_error"])


def encode(doc):
    return gzip.compress(canonical(doc), compresslevel=5, mtime=0)


def read(path, meta):
    require(path.is_file() and not path.is_symlink(), "missing or unsafe chunk")
    data = path.read_bytes()
    doc = json.loads(gzip.decompress(data))
    require(set(doc) == {"meta", "attempts"} and data == encode(doc), "noncanonical bytes")
    require(canonical(doc["meta"]) == canonical(meta), "wrong checkpoint provenance")
    check_rows(doc["attempts"], meta)
    return doc["attempts"]


def publish(path, meta, attempts):
    data = encode(dict(meta=meta, attempts=attempts))
    with NamedTemporaryFile(dir=path.parent, prefix=f".pending-{path.stem}-",
                            delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    read(tmp, meta)
    os.link(tmp, path)
    read(path, meta)
    tmp.unlink()
    return sha256(data).hexdigest()


def unit(task):
    path, meta = task
    started = time.monotonic()
    require(not path.exists() and not path.is_symlink(), "already published")
    law.archives()
    rows = [law.sample(meta["cell"], i) for i in range(meta["start"], meta["stop"])]
    checksum = publish(path, meta, rows)
    return dict(completed=path.name, seconds=round(time.monotonic()-started, 4), sha256=checksum)


def pending(tasks):
    missing = []
    for p, meta in tasks:
        if p.exists() or p.is_symlink():
            read(p, meta)
        else:
            missing.append((p, meta))
    return missing


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise ValueError("negative control failed " + fn.__name__)


def fixtures():
    stats.fixtures()
    repairs = []
    def discarded(e):
        return e.floor_count, e.real
    require(law.read_ancillary(discarded, 1., repairs) == (None, 1.) and len(repairs) == 1,
            "discarded count adaptation")
    sums = np.arange(1., 41.)
    equal = law.variance(sums, np.full(40, .025))
    treated = law.variance(sums, np.repeat([.05, 0.], 20))
    require(law.close(equal, law.direct(sums)) and not law.close(equal, treated), "centring")
    se = math.sqrt(treated*1.25)
    law.check_public(se, treated, 1.25)
    reject(law.check_public, se, equal, 1.25)
    reject(law.check_public, se, treated, 1.)
    r = dict(law.blank(), state="withheld", psi=.1, supplies=False,
             problems=["synthetic metadata omission"])
    valid_estimate(r, "")
    reject(valid_estimate, dict(r, se=1.), "")
    reject(valid_estimate, dict(r, state="issued", supplies=True, se=-1., lo=0., hi=1.), "")
    reject(valid_estimate, dict(r, state="invalid", problems=[]), "")
    # Exercise the real checkpoint codec with an empty synthetic range, no draws or fits.
    meta = dict(cell="fixed", start=0, stop=1, plans="fixture")
    with TemporaryDirectory() as folder:
        p = Path(folder)/"00000.json.gz"
        other = Path(folder)/"00001.json.gz"
        partial = dict(meta, stop=0)
        reject(check_rows, [], meta)
        reject(check_rows, [{"rep": 0}, {"rep": 0}], meta)
        publish(p, partial, [])
        reject(read, p, dict(partial, plans="changed"))
        require(pending([(p, partial), (other, meta)]) == [(other, meta)], "restart selection")
        try:
            publish(p, partial, [])
        except FileExistsError:
            require(any(p.parent.glob(".pending-*")), "missing preserved bytes")
        else:
            raise ValueError("publication replaced existing result")
        read(p, partial)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("transport", choices=["main"])
    parser.add_argument("out", type=Path)
    parser.add_argument("cell", choices=law.CELLS)
    parser.add_argument("--plans", required=True)
    parser.add_argument("--start", type=int)
    parser.add_argument("--stop", type=int)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--summary", action="store_true")
    operation.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    job = re.fullmatch(r"rmain-f6-(pilot|main)-(a|resume[1-9][0-9]?)", os.environ["F6_JOB"])
    require(job and args.out == Path("runs/R-F6")/job[1] and Path.cwd() == law.AUDIT,
            "unexpected assignment")
    stage = job[1]
    first, width, chunks = (100000, 1, 7) if stage == "pilot" else (0, 50, 30)
    if args.summary:
        require(args.start is None and args.stop is None, "partial summary")
        begin, end = 0, chunks
    else:
        begin, end = args.start, args.stop
        require(0 <= begin < end <= chunks and (args.verify or (begin, end) == (0, chunks)),
                "chunk range")
    base = stamp(args.plans, stage)
    fixtures()
    root = args.out / "main" / args.cell
    require(root.is_dir() and not root.is_symlink() and not list(args.out.rglob(".pending-*")),
            "missing stage or unresolved pending file")
    allowed = {f"{i:05d}.json.gz" for i in range(chunks)}
    require(all(p.is_file() and not p.is_symlink() and p.name in allowed for p in root.iterdir()),
            "unexpected cell contents")
    tasks = [(root/f"{j:05d}.json.gz",
              dict(base, cell=args.cell, law=law.CELLS[args.cell], chunk=j,
                   start=first+width*j, stop=first+width*(j+1), keys=list(law.KEYS)))
             for j in range(begin, end)]
    stats.emit(preflight="passed", stamp=base, cell=args.cell, begin=begin, end=end)
    if args.summary:
        stats.summarize(stage, args.cell, [a for p, meta in tasks for a in read(p, meta)])
        return
    missing = pending(tasks)
    require(not args.verify or not missing, "missing verification input")
    if missing:
        options = dict(max_tasks_per_child=1) if stage == "pilot" else {}
        with ProcessPoolExecutor(WORKERS, **options) as pool:
            for f in as_completed([pool.submit(unit, t) for t in missing]):
                stats.emit(**f.result())
    for p, meta in tasks:
        read(p, meta)
        stats.emit(verified=p.name, sha256=sha256(p.read_bytes()).hexdigest())
    stats.emit(complete=True, cell=args.cell, begin=begin, end=end, fitted_chunks=len(missing))


if __name__ == "__main__":
    main()
