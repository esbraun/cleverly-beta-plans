"""One independently restartable packet. Only the supervisor starts this driver."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
import gzip
from hashlib import sha256
import multiprocessing as mp
import os
from pathlib import Path
import resource
from tempfile import NamedTemporaryFile
from time import monotonic

import numpy as np

import band_pilot as base
from band_pilot_checks import tripwires
from band_read import self_tests
from band_records import encode, identity, inventory, load_record, metadata
from band_windows import check, folder, packet


def emit(**data):
    line = encode(data) + b"\n"
    check(os.write(1, line) == len(line), "short log write")


def attempt(meta, revision, job, start, stop, lane, i):
    before = monotonic()
    cell = meta["cell"]
    target = base.TARGETS[cell]
    row = dict(meta=meta, revision=revision, job=job, window=[start, stop], lane=lane,
               **identity(meta, i), fit={}, calls={}, failure_at=None)
    frame, truth = base.sample(cell, row["seed"])
    stage = "fit"
    try:
        with base.stage(row["fit"]):
            oracle = base.Oracle(frame, cell == "LJ1")
            row["position_error"] = float(np.max(abs(truth - oracle.u)))
            check(row["position_error"] <= 1e-10, "sample inversion")
            fit = base.build(frame.copy(deep=True), cell, row["fit_seed"], False)
            cfg = base.fit_configuration(fit, target)
            row["fit"].update(axes=asdict(cfg), support_reason=fit[target].support.reason,
                              support_row=fit[target].support.row,
                              **base.inspect(fit, target, oracle.panel))
            base.validate_axes(cfg, cell, target, frame)
            check(np.array_equal(fit.data.treatment, oracle.own), "original dose order")
        stage = "clean"
        args = oracle, row["seed"], cell, row["calls"]
        clean = base.public_check(fit, target, "clean", *args)
        if row["mask_seeds"]:
            stage = "stale"
            base.public_check(fit, target, "stale", *args, baseline=clean)
    except (MemoryError, OSError):
        raise
    except Exception as exc:
        # One preserved failure. A stale-only error leaves its clean result intact.
        if stage != "fit":
            row["calls"].setdefault(stage, {"complete": False})
        row.update(failure_at=stage, error={"type": type(exc).__name__, "message": str(exc)[:1500]})
    row["seconds"] = monotonic() - before
    return base.safe(row)


def publish(directory, i, row):
    path = directory / f"{i:05d}.json.gz"
    raw = gzip.compress(encode(row), compresslevel=3, mtime=0)
    with NamedTemporaryFile(dir=directory, prefix=".pending-", delete=False) as pending:
        pending.write(raw)
        pending.flush()
        os.fsync(pending.fileno())
    os.link(pending.name, path)  # atomic visibility and no replacement
    os.unlink(pending.name)


def serial(meta, revision, job, start, stop, lane, indices, directory):
    before = monotonic()
    check(tripwires() == meta["checks"], "child self-test")
    errors = 0
    for i in indices:
        check(start <= i < stop and (i-start) % 7 == lane, "wrong task")
        row = attempt(meta, revision, job, start, stop, lane, i)
        publish(directory, i, row)
        errors += int(row["failure_at"] is not None)
    return dict(lane=lane, count=len(indices), failures=errors, elapsed_s=monotonic()-before,
                peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["main"])
    parser.add_argument("out", type=Path)
    parser.add_argument("law", choices=["lj1", "pj1"])
    parser.add_argument("--plans", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--stop", type=int, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    phase, job, endpoints, lock, origin = [os.environ["G_BAND_" + key]
                                         for key in ("PHASE", "JOB", "ENDPOINTS", "LOCK", "ORIGIN")]
    start, stop, cell = args.start, args.stop, args.law.upper()
    check(args.out == folder(phase, cell) / job, "wrong result directory")
    primary, lock_sha = packet(phase, cell, start, stop, endpoints, lock)
    self_tests()
    meta = metadata(args.plans, origin, phase, cell, endpoints, primary, lock_sha)
    emit(meta=meta, job=job, revision=args.plans, window=[start, stop], verify=args.verify)
    entries = inventory(meta)
    assigned = set(range(start, stop))
    previous = assigned.intersection(entries)
    if args.verify:
        check(previous == assigned, "unfinished packet")
    elif args.plans != origin:
        check(previous and previous != assigned, "recovery must have missing and restored work")
    else:
        check(not previous, "use a fresh freeze or reviewed recovery")
    digest = sha256()
    errors = 0
    for i in sorted(previous):
        row, done, checksum = load_record(meta, i, entries[i])
        check(args.verify or row["job"] != job, "prior record in fresh attempt")
        if row["job"] == job:
            check(row["revision"] == args.plans, "wrong active revision")
        digest.update(encode([i, checksum]))
        errors += int(row["failure_at"] is not None)
    if args.verify:
        emit(verified=len(previous), failures=errors, receipt=digest.hexdigest(), window=[start, stop],
             revision=args.plans, origin=origin, job=job)
        return
    directory = args.out / "main" / args.law
    emit(restored=len(previous), restored_failures=errors)
    remaining = sorted(assigned - previous)
    with ProcessPoolExecutor(max_workers=7, mp_context=mp.get_context("spawn")) as pool:
        futures = []
        for lane in range(7):
            indices = [i for i in remaining if (i-start) % 7 == lane]
            if indices:
                futures.append(pool.submit(serial, meta, args.plans, job, start, stop,
                                           lane, indices, directory))
        for future in as_completed(futures):
            emit(**future.result())
    emit(published=len(remaining), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    main()
