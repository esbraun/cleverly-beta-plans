"""X151-F5 development study D3 (plan rev 4.1, section 6): library fits for the floor rule.

Stores, per replicate and estimand: psi, the library's SE and interval, its label and grid row,
the truth, the bounding count kappa (plan section 6 item 5) and, per arm, the Kish count, the
variance-share count and the share of rows at the bound, each on the fitted bounded propensity and
on the true propensity under the same bounds (`d3laws.arm_counts`); on the bootstrap pilot cells
also the bootstrap SE, the percentile interval and the bootstrap label. The label of the floor
rule is not a library output: `d3_select.py` computes "kappa >= F" from these columns after the
run, so D3 needs no library change.

Usage (runner-brief.md; every command sets the thread variables to 1 itself):
  python d3.py run --out DIR --phase A [--shard i/k] [--jobs J]
  python d3.py run --out DIR --phase A --smoke [--cells a,b] [--reps R] [--unit U] [--seed-name S]
  python d3.py status --out DIR --phase P [--shard i/k]
  python d3.py plan --phase P [--shard i/k]          # the units a shard runs, with their cost
  python d3.py truths                                # recompute truths.json (committed)
  python d3.py key                                   # print the checkpoint key of this checkout

Phases: A (the 43 `C=1` cells and the bootstrap pilot; at the plans commit RUN), A-SL (the
SuperLearner count pre-pilot and mix6, only when decisions.json funds E2; at RUN_SL, the commit
that records E2 = fund), B (the SuperLearner detector cell, only once detector.json records its
lo; at RUN_B, the commit that adds detector.json). runner-brief.md records the three pins.

Checkpoints, keyed on commit: each unit (a cell's replicates [a, b)) is written atomically, under
a temporary name without the .gz suffix and then renamed, to
DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz. A restart at the same
commits skips every unit whose file exists; a run at other commits writes to another key and
never mixes with these units. `--shard i/k` takes the i-th (1-based) of k cost-balanced sets.

Seeds: replicate `rep` of cell `c` uses the SeedSequence with entropy crc32("x151-f5-d3") and
spawn key (crc32(c), rep), which is the rep-th child that `.spawn` gives of the cell's sequence
(entropy crc32("x151-f5-d3"), spawn key (crc32(c),)). Its two spawned children seed the data
draw and the learners' `random_state`. Every earlier X151 seed uses an empty spawn key
(`SeedSequence([crc32(prefix + cell), rep])`), so the pools are disjoint by construction.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
import zlib  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import d3cells as C  # noqa: E402
import d3laws as L  # noqa: E402

CLEVERLY_COMMIT = "a8e33bfe54560aaab0459c1cd89ac5bfeda4e109"
SEED_NAME = "x151-f5-d3"          # the run's seed name; a smoke uses another (--seed-name, smoke only)
TRUTHS_PATH = os.path.join(HERE, "truths.json")
DECISIONS = os.path.join(HERE, "decisions.json")
PHASES = ("A", "A-SL", "B")
# every plans file the run reads: this folder, D2's driver, cells and truths, S1's law
PLANS_PATHS = (HERE, os.path.join(L.D2, "d2.py"), os.path.join(L.D2, "cells.py"), os.path.join(L.D2, "family.py"),
               os.path.join(L.D2, "truths.json"), os.path.join(L.S1, "_law.py"))


# ------------------------------------------------------------------------------- seeds
def rep_seq(cell_name, rep, seed_name=SEED_NAME):
    return np.random.SeedSequence(zlib.crc32(seed_name.encode()), spawn_key=(zlib.crc32(cell_name.encode()), rep))


def rep_seeds(cell_name, rep, seed_name=SEED_NAME):
    """(data generator, learners' random_state) of one replicate."""
    data, fit = rep_seq(cell_name, rep, seed_name).spawn(2)
    return np.random.default_rng(data), int(fit.generate_state(1, dtype=np.uint32)[0] % (2 ** 31 - 1))


# ------------------------------------------------------------------------------- fits
def fit(cell, d, cov, rs):
    from cleverly.estimators import TMLE
    kw = {"random_state": rs, "cross_fit": cell["cross_fit"]}
    if cell["law"]["type"] != "arm3":   # a 3-arm fit takes the default estimands, keyed ey[a] and ate[a vs 0]
        kw["estimands"] = tuple(cell["estimands"])
    if cell["learner"] == "c1":
        q, g = L._d2()["d2"].learners()          # D2's learners: LogisticRegression (C = 1)
        kw.update(outcome_learner=q, treatment_learner=g)
    if cell["n_bootstrap"]:
        kw["n_bootstrap"] = cell["n_bootstrap"]
    fk = {"outcome": "Y", "treatment": "A", "covariates": cov}
    if cell["id"]:
        fk["id"] = "cl"
    if cell["law"]["type"] == "weighted":
        fk["weights"] = "w"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return TMLE(**kw).fit(d, **fk).single()


def _lib(e):
    from cleverly.exceptions import CapabilityError
    row = {"psi": float(e.psi), "label": str(e.support.label), "row": str(e.support.row)}
    try:
        se, ci = e.std_error, e.ci
    except CapabilityError:            # psi on the parameter's boundary: no SE or interval
        se, ci = None, None
        row["label"] = "boundary:" + row["label"]
    row["se"] = float(se) if se is not None else np.nan
    row["lo"], row["hi"] = (float(ci[0]), float(ci[1])) if ci is not None else (np.nan, np.nan)
    b = getattr(e, "bootstrap", None)
    if b is not None:
        row["boot_se"] = float(b.std_error) if b.std_error is not None else np.nan
        bci = b.ci
        row["boot_lo"], row["boot_hi"] = (float(bci[0]), float(bci[1])) if bci is not None else (np.nan, np.nan)
        row["boot_nfail"] = int(b.n_failed); row["boot_nrep"] = int(b.n_replicates)
        row["boot_label"] = str(b.support.label); row["boot_interval"] = str(b.interval)
    return row


def counts(r, d, P_true, arms):
    """Arm counts on the fitted bounded propensity and on the true one under the same bounds."""
    A = d["A"].to_numpy().astype(float); w = d["w"].to_numpy().astype(float)
    lb, ub = r.config.g_bounds
    lbc, ubc = r.config.g_bounds_conditional
    prop = r.nuisance.propensity
    cols = [prop.column_for(a) for a in arms]
    P = np.asarray(r.nuisance.bounded_propensity((lb, ub)), float)[:, cols]
    binary = len(arms) == 2
    Pc = np.asarray(r.nuisance.bounded_propensity((lbc, ubc)), float)[:, cols] if binary else None
    out = {"lb": float(lb), "lbc": float(lbc)}
    out.update(L.arm_counts(A, w, P, arms, Pc, lb, lbc))
    T = np.clip(P_true, lb, ub)
    Tc = np.clip(P_true, lbc, ubc) if binary else None
    out.update({f"t_{k}": v for k, v in L.arm_counts(A, w, T, arms, Tc, lb, lbc).items()})
    return out


def one_rep(cell, rep, truths, seed_name):
    rng, rs = rep_seeds(cell["name"], rep, seed_name)
    d, cov, P_true, arms = L.draw(cell, rng)
    r = fit(cell, d, cov, rs)
    cnt = counts(r, d, P_true, arms)
    tcnt = {k[2:]: v for k, v in cnt.items() if k.startswith("t_")}
    rows = []
    for est in cell["estimands"]:
        row = {"rep": rep, "est": est, "truth": truths[est], **_lib(r[est]),
               "kappa": L.kappa(est, cnt, list(arms)), "kappa_true": L.kappa(est, tcnt, list(arms)), **cnt}
        rows.append(row)
    return rows


# ------------------------------------------------------------------------------- units
def unit_path(out, key, name, a, b):
    return os.path.join(out, key, name, f"{a:05d}-{b:05d}.csv.gz")


def run_unit(args):
    """Fit replicates [a, b) of a cell; write the unit file atomically."""
    out, key, name, a, b, meta = args
    cell = C.BY_NAME[name]
    path = unit_path(out, key, name, a, b)
    if os.path.exists(path):
        return name, a, b, 0.0, 0, "skip"
    truths = load_truths()[name]
    rows, nerr = [], 0
    t0 = time.process_time()
    for rep in range(a, b):
        t = time.process_time()
        try:
            rr = one_rep(cell, rep, truths, meta["seed_name"])
            err = ""
        except Exception as ex:  # recorded, never raised: a failed fit is a counted replicate
            err = f"{type(ex).__name__}: {str(ex)[:300]}"
            rr = [{"rep": rep, "est": est, "truth": truths[est]} for est in cell["estimands"]]
            nerr += 1
        cpu = time.process_time() - t
        for x in rr:
            x["err"] = err; x["cpu"] = cpu
        rows += rr
    df = pd.DataFrame(rows)
    for k in ("plans_commit", "cleverly_commit", "seed_name"):
        df[k] = meta[k]
    df["cell"] = name
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path[:-3] + f".tmp{os.getpid()}"     # no .gz suffix: a reader's *.csv.gz glob never sees it
    df.to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, path)
    return name, a, b, time.process_time() - t0, nerr, "done"


def phase_cells(phase):
    return [c for c in C.CELLS if c["phase"] == phase]


def units(cells, reps=None, unit=None):
    U = []
    for c in cells:
        R = c["R"] if reps is None else min(reps, c["R"])
        u = unit or c["unit"]
        for a in range(0, R, u):
            U.append((c["name"], a, min(R, a + u)))
    return U


def unit_cost(u):
    return (u[2] - u[1]) * C.BY_NAME[u[0]]["cost"]


def shard_units(U, i, k):
    """Greedy longest-first assignment of units to k shards; deterministic."""
    load = [0.0] * k; assign = [[] for _ in range(k)]
    for u in sorted(U, key=lambda u: (-unit_cost(u), u)):
        j = min(range(k), key=lambda j: (load[j], j))
        assign[j].append(u); load[j] += unit_cost(u)
    return sorted(assign[i - 1], key=lambda u: (u[0], u[1])), load


# ------------------------------------------------------------------------------- provenance
def _git(path, *args):
    try:
        return subprocess.run(["git", "-C", path, *args], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def provenance():
    import cleverly
    croot = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(cleverly.__file__))))
    return {"plans_commit": _git(HERE, "rev-parse", "HEAD"),
            "plans_dirty": bool(_git(HERE, "status", "--porcelain", "--untracked-files=all", "--", *PLANS_PATHS)),
            "cleverly_commit": _git(croot, "rev-parse", "HEAD"),
            "cleverly_dirty": bool(_git(croot, "status", "--porcelain", "--", "src")),
            "cleverly_path": cleverly.__file__, "python": sys.version.split()[0], "numpy": np.__version__,
            "pandas": pd.__version__, "scipy": __import__("scipy").__version__,
            "sklearn": __import__("sklearn").__version__, "nproc": os.cpu_count()}


def run_key(meta, smoke):
    k = f"{meta['plans_commit'][:10] or 'nogit'}_{meta['cleverly_commit'][:10] or 'nogit'}"
    return k + "-smoke" if smoke else k


def load_truths():
    with open(TRUTHS_PATH) as fh:
        return json.load(fh)


def decisions():
    with open(DECISIONS) as fh:
        return json.load(fh)


def select_cells(phase, arg):
    cells = phase_cells(phase)
    if not arg:
        return cells
    names = arg.split(",")
    bad = [n for n in names if n not in C.BY_NAME or C.BY_NAME[n]["phase"] != phase]
    if bad:
        raise SystemExit(f"unknown cells for phase {phase}: {bad}")
    return [C.BY_NAME[n] for n in names]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("run", "status", "plan", "truths", "key"))
    p.add_argument("--out"); p.add_argument("--phase", choices=PHASES, default="A")
    p.add_argument("--cells"); p.add_argument("--shard", default="1/1")
    p.add_argument("--jobs", type=int, default=1); p.add_argument("--reps", type=int); p.add_argument("--unit", type=int)
    p.add_argument("--smoke", action="store_true", help="allow a dirty tree or another cleverly commit")
    p.add_argument("--seed-name", default=SEED_NAME, help="smoke only: another seed name, disjoint from the run's")
    a = p.parse_args(argv)
    if a.cmd == "truths":
        T = {c["name"]: {e: L.law_truths(c["law"])[e] for e in c["estimands"]}
             for c in C.c1_cells() + C.boot_cells() + C.sl_cells(0.05)}
        T.pop("SLdet_noid")            # its lo is set after phase A; the mix truths do not depend on lo
        T["SLdet_noid"] = {e: L.law_truths(C._mix(30, 0.9, 0.05))[e] for e in ("ate", "ey1")}
        with open(TRUTHS_PATH, "w") as fh:
            json.dump(T, fh, indent=1, sort_keys=True)
        print(f"{len(T)} cells written to {TRUTHS_PATH}"); return
    meta = provenance()
    if a.cmd == "key":
        print(run_key(meta, a.smoke)); return
    i, k = map(int, a.shard.split("/"))
    U = units(select_cells(a.phase, a.cells), a.reps, a.unit)
    mine, load = shard_units(U, i, k)
    key = run_key(meta, a.smoke)
    if a.cmd == "plan":
        print(f"phase {a.phase} shard {i}/{k}: {len(mine)} units, {sum(u[2] - u[1] for u in mine)} replicates, "
              f"{sum(unit_cost(u) for u in mine) / 3600:.1f} CPU-h; shard loads (CPU-h) {[round(x / 3600, 1) for x in load]}")
        for u in mine:
            print(*u)
        return
    if a.cmd == "status":
        done = [u for u in mine if os.path.exists(unit_path(a.out, key, *u))]
        nd = sum(u[2] - u[1] for u in done); nt = sum(u[2] - u[1] for u in mine)
        print(f"phase {a.phase} shard {i}/{k} key {key}: units {len(done)}/{len(mine)}, replicates {nd}/{nt}")
        return
    meta["seed_name"] = a.seed_name
    meta["study"] = "X151-F5 D3"
    if a.seed_name != SEED_NAME and not a.smoke:
        raise SystemExit("run guard: --seed-name is for smoke runs only (add --smoke)")
    if not a.smoke:
        if not meta["plans_commit"]:
            raise SystemExit(f"run guard: the plans files are not a git checkout at a recorded commit: {meta}")
        if meta["plans_dirty"] or meta["cleverly_dirty"] or meta["cleverly_commit"] != CLEVERLY_COMMIT:
            raise SystemExit(f"run guard: plans or cleverly files changed, or cleverly not at {CLEVERLY_COMMIT}: {meta}")
        if a.reps is not None or a.cells or a.unit is not None:
            raise SystemExit("run guard: --reps, --cells and --unit are for smoke runs only (add --smoke)")
        if a.phase in ("A-SL", "B") and decisions().get("E2") != "fund":
            raise SystemExit("run guard: the SuperLearner block runs only when decisions.json records E2 = fund")
    if a.phase == "B" and "SLdet_noid" not in C.BY_NAME:
        raise SystemExit("run guard: phase B needs detector.json (d3_select.py detector), committed")
    os.makedirs(os.path.join(a.out, key), exist_ok=True)
    with open(os.path.join(a.out, key, f"provenance-{a.phase}-{i}of{k}.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    todo = [(a.out, key, *u, meta) for u in mine]
    print(f"{time.strftime('%H:%M:%S')} phase {a.phase} shard {i}/{k}: {len(mine)} units, jobs {a.jobs}, key {key}, "
          f"{meta}", flush=True)
    n_done = 0
    if a.jobs == 1:
        it = map(run_unit, todo)
    else:
        import multiprocessing as mp
        pool = mp.get_context("fork").Pool(a.jobs, maxtasksperchild=20)
        it = pool.imap_unordered(run_unit, sorted(todo, key=lambda t: -unit_cost(t[2:5])))
    for name, ua, ub, cpu, nerr, what in it:
        n_done += 1
        if what == "done":
            print(f"{time.strftime('%H:%M:%S')} {n_done}/{len(todo)} {name} {ua}-{ub} cpu/rep {cpu / (ub - ua):.3f}s "
                  f"errors {nerr}", flush=True)
    print(f"{time.strftime('%H:%M:%S')} phase {a.phase} shard {i}/{k} finished", flush=True)


if __name__ == "__main__":
    main()
