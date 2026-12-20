"""Frozen X164/X165 chunk transport. All publication goes through R_worker."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import redirect_stdout
import gzip
from hashlib import sha256
from importlib.metadata import version
from io import StringIO
import json
import math
from multiprocessing import get_context
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import monotonic

AUDIT = Path(__file__).resolve().parents[2]
LIBRARY = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PILOT = "9a2998a7e749f1e996e971a58821367f5ae463e3"
BLOBS = {
    "briefs/R_worker.py": "30cf0c159ebbf14bbe2dd87016a85906d493ea00",
    "probes/R/long_sampling.py": "bfb42743442f0d096e0ca3a26e24571dd2324cf3",
    "runs/R-long-sampling/pilot.jsonl": "c0ec20fc216317597d6fce2f46b13d9150579557",
    "runs/R-long-sampling/check.jsonl": "21f85ad76e2a8e7a5fb510f8dacdac7417afae7c",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args],
                                    text=True, timeout=10).strip()


def stamp(sha, files):
    import cleverly
    import long_sampling as p
    root = Path(os.environ["LONG_ROOT"]).resolve()
    check(__debug__ and Path.cwd().resolve() == AUDIT, "invalid invocation")
    check(Path(p.__file__).resolve() == AUDIT/"probes/R/long_sampling.py", "wrong driver")
    check(Path(cleverly.__file__).resolve() == root/"src/cleverly/__init__.py", "wrong source")
    check(git(root,"rev-parse","HEAD") == LIBRARY and not git(root,"status","--porcelain"), "pin")
    check(git(AUDIT,"rev-parse","HEAD") == sha, "wrong plans revision")
    blobs = {}
    for f in (*BLOBS, "briefs/short.sh", "probes/R/long_sampling_transport.py",
              "R-long-sampling.md", "briefs/R-long-sampling-pilot.md", *files):
        path = AUDIT/f
        check(path.is_file() and not path.is_symlink(), "missing source "+f)
        actual = git(AUDIT,"hash-object","--no-filters",f)
        check(actual == git(AUDIT,"rev-parse","HEAD:./"+f), "dirty "+f)
        check(f not in BLOBS or actual == BLOBS[f], "changed pilot dependency "+f)
        blobs[f] = actual
    record = AUDIT/"runs/R-long-sampling"
    for item in ("pilot","check"):
        check((record/(item+".status")).read_text().strip()=="0", "missing verified pilot")
    verified = [json.loads(line) for line in (record/"check.jsonl").read_text().splitlines()]
    check(verified[0]["pilot"]==PILOT and verified[0]["library"]==LIBRARY and
          verified[-1]["attempts"]==176 and verified[-1]["issues"]==[], "pilot mismatch")
    env = (AUDIT/"runs/wave-long-sampling-pilot.txt").read_text().splitlines()
    check(env[0].split()==[LIBRARY,PILOT] and platform.machine()=="x86_64" and
          platform.python_version()+" library src cleverly __init__.py" in env, "runtime mismatch")
    packages = {name:version(name) for name in ("cleverly","numpy","scipy","pandas","scikit-learn")}
    check(all(name+" "+v in env for name,v in packages.items()), "pilot package mismatch")
    threads = {name:os.environ[name] for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS",
               "OPENBLAS_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS")}
    check(set(threads.values())=={"1"}, "thread limits")
    return dict(library=LIBRARY, plans=sha, pilot=PILOT, blobs=blobs, packages=packages,
                python=platform.python_version(), threads=threads)


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",",":"), allow_nan=False).encode()


def log(event, **fields):
    print(canonical(dict(event=event, **fields)).decode(), flush=True)


def capture(fn, *args):
    buf = StringIO()
    with redirect_stdout(buf):
        value = fn(*args)
    return value, json.loads(buf.getvalue())


def validate_attempt(r, keys):
    check(r["kind"]=="attempt" and r["rss_kib"]>0 and r["seconds"]>0, "attempt fields")
    check(set(r["warnings"])==set(r["messages"]) and
          all(type(n) is int and n>0 for n in r["warnings"].values()), "warnings")
    if "refusal" in r:
        check("estimates" not in r and r["refusal"] and r["message"], "incomplete refusal")
        return
    check(set(r["estimates"])==set(keys), "wrong target set")
    for e in r["estimates"].values():
        se,lo,hi = e["plugin"]
        check(se>0 and lo<hi and math.isfinite(e["psi"]) and e["variance_rel_sd"]>=0,
              "invalid estimate")
        check(type(e["issued"]) is bool and e["status"] and e["scale"] and e["reason"]
              and e["label"] in ("supported","experimental"), "invalid reporting state")


def read(path, meta, validate):
    check(path.is_file() and not path.is_symlink(), "missing or unsafe chunk")
    raw = gzip.decompress(path.read_bytes())
    doc = json.loads(raw)
    check(canonical(doc)==raw and set(doc)=={"meta","rows"} and
          canonical(doc["meta"])==canonical(meta), "checkpoint metadata mismatch")
    rows = doc["rows"]
    check(type(rows) is list, "invalid records")
    validate(meta, rows)
    return rows


def produce(task, attempts, validate):
    path, meta = task
    start = monotonic()
    rows = []
    with NamedTemporaryFile(dir=path.parent, prefix=".pending-journal-", delete=False) as journal:
        # This file is retained in an emergency upload until the verified chunk exists.
        def append(data):
            journal.write(canonical(data)+b"\n")
            journal.flush()
            os.fsync(journal.fileno())
        append(dict(meta=meta))
        for ident, fn, args in attempts(meta):
            append(dict(started=ident))
            _, row = capture(fn, *args)
            append(dict(completed=ident, data=row))
            rows.append(row)
    validate(meta, rows)
    raw = canonical(dict(meta=meta, rows=rows))
    with NamedTemporaryFile(dir=path.parent, prefix=".pending-chunk-", delete=False) as stream:
        stream.write(gzip.compress(raw, compresslevel=5, mtime=0))
        stream.flush()
        os.fsync(stream.fileno())
    tmp = Path(stream.name)
    read(tmp, meta, validate)
    os.link(tmp, path)
    read(path, meta, validate)
    tmp.unlink()
    Path(journal.name).unlink()
    return dict(chunk=meta["chunk"], attempts=len(rows), seconds=monotonic()-start,
                sha256=sha256(path.read_bytes()).hexdigest())


def run(output, cells, step, files, attempts, validate, summarize):
    import long_sampling as p
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["main"])
    parser.add_argument("out",type=Path)
    parser.add_argument("cell",choices=cells)
    parser.add_argument("--plans",required=True)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--stop",type=int)
    switch = parser.add_mutually_exclusive_group()
    switch.add_argument("--verify",action="store_true")
    switch.add_argument("--summary",action="store_true")
    a = parser.parse_args()
    check(os.environ["LONG_STAGE"]==str(output) and output==a.out and
          not list(output.rglob(".pending-*")), "stage or unresolved partial")
    proof = stamp(a.plans,files)
    _,truth = capture(p.truths)
    cell = a.cell
    total,width,base = cells[cell]
    size = total//width
    start,end = a.start, size if a.stop is None else a.stop
    check(total%width==0 and 0<=start<end<=size, "range")
    check(not a.summary or (start,end)==(0,size), "partial summary")
    check(a.summary or a.verify or end-start<=step, "oversized window")
    folder = output/"main"/cell
    valid_files = {f"{i:05d}.json.gz" for i in range(size)}
    check(folder.is_dir() and not folder.is_symlink() and
          all(q.name in valid_files and q.is_file() and not q.is_symlink()
              for q in folder.iterdir()), "checkpoint directory")
    batch = [(folder/f"{i:05d}.json.gz", dict(proof, cell=cell, base=base, R=total,
              chunk=i, start=i*width, stop=(i+1)*width)) for i in range(start,end)]
    log("start", stamp=proof, truth=truth, cell=cell, first=start, end=end)
    if a.summary:
        rows = [r for path,meta in batch for r in read(path,meta,validate)]
        summarize(cell,rows,truth)
    elif a.verify:
        for path,meta in batch:
            rows = read(path,meta,validate)
            log("verify",chunk=meta["chunk"],attempts=len(rows),sha256=sha256(path.read_bytes()).hexdigest())
    else:
        check(not any(path.exists() or path.is_symlink() for path,_ in batch), "no fit retries")
        with ProcessPoolExecutor(max_workers=min(7,len(batch)), mp_context=get_context("spawn")) as pool:
            futures = [pool.submit(produce, task, attempts, validate) for task in batch]
            try:
                for future in as_completed(futures):
                    log("published", **future.result())
            except BaseException:
                for future in futures:
                    future.cancel()
                raise
    log("complete",cell=cell,first=start,end=end)
