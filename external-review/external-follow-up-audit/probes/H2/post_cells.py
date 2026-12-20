"""Pilot inventory, controls and verification. Later assignments need their own release."""
import json
import os
from pathlib import Path
import signal
import sys

import post as p

SMOKE = [("sensitivity", "raw", "L0", 1000, 100),
         ("sensitivity", "cat", "L0", 1000, 100),
         ("refute", "num", "L0", 1000, 100),
         ("refute", "num", "L1", 1000, 100),
         ("refute", "cat", "L1", 1000, 100)]
PILOT = [(op, kind, level, 10000, 100)
         for level in ("L0", "L1") for kind in ("num", "cat")
         for op in (p.ALL if kind == "num" else p.CORE)
         if not (op == "refute" and level == "L1")]
JOBS = {"smoke": SMOKE, "pilot": PILOT}


def label(key):
    return "-".join(map(str, key))


def path(key):
    return p.RECORDS / (label(key) + ".jsonl")


def synthetic():
    p.h.controls()
    plan = dict(min=4, max=4, exact=True)
    fit = dict(actual=4, learner=1.)
    preview = dict(min=80, max=240, exact=False, expected_refits=60, seed=402,
                   tests=[[test, 20, 20, 80, 80, "exact"] for test in p.TESTS])
    result = dict(stage="refute", refits=60, failed=0, actual=240, fits_by_refit=[4]*60,
                  tests=[[t, 20, 0, True] for t in p.TESTS], seed=402, learner=60.,
                  returned="RefutationResult")
    null = dict(stage="sensitivity", refits=0, failed=0, actual=0, learner=0.,
                fits_by_refit=[], returned="DiagnosticReport", reports=[[["check", "done", True]]])
    if any(p.paired(fit, r, plan, preview) for r in (result, null)):
        raise RuntimeError("valid control did not pass")
    for mutant in (dict(result, refits=19), dict(result, actual=0), dict(result, tests=[]),
                   dict(result, failed=1), dict(result, learner=0.), dict(null, refits=1),
                   dict(null, reports=[[]]), dict(null, returned="NoneType"),
                   dict(null, drawn=0), dict(null, rows=0),
                   dict(result, fits_by_refit=[3]*20 + [5]*20 + [4]*20)):
        if not p.paired(fit, mutant, plan, preview):
            raise RuntimeError("mutation went undetected")
    for mutant in (dict(fit, actual=0), dict(fit, learner=0)):
        if not p.paired(mutant, result, plan, preview):
            raise RuntimeError("fit mutation went undetected")
    for x, expected in ((0, True), (1, True), (2, False), (8, False), (9, True)):
        if p.counts(plan, x)["beyond_two"] != expected:
            raise RuntimeError("wrong twofold boundary")
    if len(SMOKE) != 5 or len(PILOT) != 66 or len(set(SMOKE + PILOT)) != 71:
        raise RuntimeError("cell inventory changed")


def verify(key, repeats):
    file = path(key)
    if Path(str(file) + ".status").read_text().strip() != "0":
        raise ValueError(file)
    env, *rows, final = [json.loads(line) for line in file.read_text().splitlines()]
    if (not p.check_env(env) or env["stage"] != "environment" or env["repeats"] != repeats
            or env["cap"] != p.h.CAP or env["poll"] != p.h.POLL
            or any(env[k] != v for k, v in p.configure(*key).items())):
        raise ValueError(file)
    if key[1] == "raw":
        if (final["status"] != "expected_refusal" or len(rows) != 1
                or rows[0]["stage"] != "fit" or rows[0]["status"] != "refused"
                or rows[0]["calls"] or not all(s in rows[0]["message"] for s in ("500", "50 ", "x99"))):
            raise ValueError(file)
    else:
        if (final["status"] != "completed" or final["elapsed"] <= 0 or
                final != p.summary(env, rows, final["peak"], final["elapsed"])):
            raise ValueError(file)
    return final


def try_cell(key, repeats):
    p.RECORDS.mkdir(exist_ok=True, parents=True)
    file = path(key)
    if Path(str(file) + ".status").exists():
        raise FileExistsError(file)
    with file.open("x", encoding="utf-8") as out:
        def emit(row):
            line = json.dumps(row, allow_nan=False)
            print(line, file=out, flush=True)
            os.fsync(out.fileno())
            print(line, flush=True)
        final = p.run(p.configure(*key), repeats, emit)
        emit(final)
        return 0 if final["status"] in ("expected_refusal", "completed") else 1


if __name__ == "__main__":
    if sys.platform != "linux" or not __debug__:
        sys.exit("requires Linux, no -O")
    os.environ.update(p.h.THREADS, PYTHONHASHSEED="0", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    signal.signal(signal.SIGTERM, p.h.interrupted)
    synthetic()
    action, group, *args = sys.argv[1:]
    jobs = JOBS[group]
    repeats = 1 if group == "smoke" else 4
    if group == "pilot":
        for key in SMOKE:
            verify(key, 1)
    if action == "list" and not args:
        for key in jobs:
            print(label(key))
    elif len(args) == 1:
        key, = (x for x in jobs if label(x) == args[0])
        if action == "run":
            sys.exit(try_cell(key, repeats))
        if action == "verify":
            print(label(key), verify(key, repeats)["status"])
        else:
            sys.exit("unknown action")
    else:
        sys.exit("list GROUP or run|verify GROUP LABEL")
