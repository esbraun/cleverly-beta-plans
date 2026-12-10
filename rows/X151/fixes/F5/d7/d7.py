"""X151-F5 D7, the ATT/ATC floor run (X151-F15): library fits and each candidate's label.

Each replicate is fitted once, by the library at the cleverly commit this run pins, at its default
constants (b = 0, F = 20, F_is = 160, the A2 clustered term, ATT_ARM_FLOOR provisional at 40). The
library's call to `with_arm_leverage` is recorded (estimates before the correction, the per-draw
`ArmCount`s and the keyword arguments), and each candidate of `d7cells.CANDIDATES` is formed by
calling the library's own `with_arm_leverage` again on that record with `ATT_ARM_FLOOR` set to
the candidate, so every candidate's label is the label the shipped code gives at that floor.
There is no emulation.

Checks per estimate guard that reading (`violations`; the selection refuses any row with one):

- the shipped interval `r[est].ci` equals every candidate's interval exactly (the floor moves the
  label only), and the shipped label equals the candidate 40's (the provisional floor);
- for the ATT/ATC, the label at candidate F_att is set exactly where c_lab < max(floor, F_att),
  floor the fit's own (F or F_is), unless a withheld status outranks it (`outranked`, counted);
  for every other estimand the label is the same at every candidate.

Per replicate and estimand the unit file stores: the shipped psi, se, lo, hi, label, scale and
reference df; the uncorrected interval `lo_raw`, `hi_raw` (the recorded estimate before the
correction: the raw-interval control); the library's counts (`c_lab`, `c_fac`, `r_fac`,
`varies`); and per candidate F_att `lab_<F_att>` (1 when the estimate carries the sparse-arm
status at that floor).

Usage (runner-brief.md; every command sets the thread variables to 1 itself):
  python d7.py run --out DIR [--shard i/k] [--jobs J]
  python d7.py run ... --smoke [--cells a,b] [--reps R] [--unit U] [--seed-name S]
  python d7.py status --out DIR [--shard i/k]
  python d7.py plan [--shard i/k]
  python d7.py key                     # the checkpoint key of this checkout

Checkpoints, keyed on commit: each unit (replicates [a, b) of a cell) is written atomically to
DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz (suffix -smoke on the key for
a smoke). A restart at the same commits skips every unit whose file exists.

Seeds: replicate `rep` of cell `c` uses the SeedSequence with entropy crc32("x151-f5-d7") and spawn
key (crc32(c), rep), as D3, D5 and D6 with this prefix (`d3.rep_seeds`). No earlier replicate is
reused: the entropy differs. Truths are D5's (`../d5/truths.json`, keyed by the same cell names).
"""

from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import contextlib
import json
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D5DIR = os.path.join(HERE, "..", "d5")
D3DIR = os.path.join(HERE, "..", "d3")
sys.path.insert(0, HERE)
sys.path.insert(1, D5DIR)
sys.path.insert(2, D3DIR)

import d3
import d5
import d5laws as L

import d7cells as C

CLEVERLY_COMMIT = "17bbd63c2be637550b2496021972c181e866dbc5"
SEED_NAME = "x151-f5-d7"
SMOKE_SEED = "x151-f5-d7-smoke"
TRUTHS_PATH = os.path.join(D5DIR, "truths.json")
PLANS_PATHS = (
    HERE,
    D5DIR,
    D3DIR,
    os.path.join(L.L3.D2, "d2.py"),
    os.path.join(L.L3.D2, "cells.py"),
    os.path.join(L.L3.D2, "family.py"),
    os.path.join(L.L3.D2, "truths.json"),
    os.path.join(L.L3.S1, "_law.py"),
)
KAPPA = 2.4207294103470627  # CLUSTER_ARM_ALLOWANCE, the D6 selection (A2)


# ------------------------------------------------------------------------------- the library hook
def _modules():
    import cleverly.estimators  # noqa: F401  (loads the tmle module; the package attribute is a function)

    return sys.modules["cleverly.estimators.tmle"], sys.modules[
        "cleverly.estimators._arm_leverage"
    ]


class Recorder:
    """Records the library's `with_arm_leverage` calls of one fit and passes each through."""

    def __init__(self):
        self.tmle, self.al = _modules()
        self.original = self.al.with_arm_leverage
        self.calls = []

    def __call__(self, estimates, counts, **kw):
        self.calls.append((dict(estimates), list(counts), dict(kw)))
        return self.original(estimates, counts, **kw)

    @contextlib.contextmanager
    def installed(self):
        self.calls = []
        prev = self.tmle.with_arm_leverage
        self.tmle.with_arm_leverage = self
        try:
            yield self
        finally:
            self.tmle.with_arm_leverage = prev


@contextlib.contextmanager
def att_floor(al, value):
    """`_arm_leverage.ATT_ARM_FLOOR` set for the block (the module reads its own binding)."""
    prev = al.ATT_ARM_FLOOR
    al.ATT_ARM_FLOOR = float(value)
    try:
        yield
    finally:
        al.ATT_ARM_FLOOR = prev


def candidates(rec, original):
    """{F_att: corrected estimates} from one recorded call, through the library's own rule."""
    estimates, counts, kw = rec
    _, al = _modules()
    out = {}
    for F_att in C.CANDIDATES:
        with att_floor(al, F_att):
            out[F_att] = original(estimates, counts, **kw)
    return out


def aggregate(counts, name):
    """The ArmCount the library reads for `name`: min of each count over draws, any of `varies`."""
    per = [c[name] for c in counts if c is not None and name in c]
    if not per:
        return None
    return (
        min(c.factor_count for c in per),
        min(c.label_count for c in per),
        min(c.row_factor_count for c in per),
        any(c.varies_within_clusters for c in per),
    )


def _ci(e):
    from cleverly.exceptions import CapabilityError

    try:
        ci = e.ci
    except CapabilityError:  # psi on the parameter's boundary: no interval
        return (np.nan, np.nan)
    return (float(ci[0]), float(ci[1])) if ci is not None else (np.nan, np.nan)


def _diff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    same_nan = np.isnan(a) & np.isnan(b)
    d = np.where(same_nan, 0.0, np.abs(a - b))
    return float(np.nanmax(np.where(np.isnan(d), np.inf, d)))


def cand_row(est, shipped, raw, by_cand, count, cross_fit):
    """Per-candidate columns of one estimate, and the parity checks (`violations`)."""
    from cleverly._inference_status import SPARSE_ARM_STATUS, supplies_inference

    row, viol = {}, []
    ship_ci = _ci(shipped)
    row["lo_raw"], row["hi_raw"] = _ci(raw)
    treated = est.split("[", 1)[0] in C.TREATED
    floor = C.F if cross_fit else C.F_IS
    outranked = int(not supplies_inference(raw.inference))
    for F_att in C.CANDIDATES:
        e = by_cand[F_att][est]
        k = int(F_att)
        row[f"lab_{k}"] = int(e.inference == SPARSE_ARM_STATUS)
        d = _diff(ship_ci, _ci(e))
        if d != 0.0:
            viol.append(
                f"{est}: candidate {k} interval differs from the shipped one by {d:.3g}"
            )
        if treated and count is not None and not outranked:
            want = int(count[1] < max(floor, F_att))
            if row[f"lab_{k}"] != want:
                viol.append(
                    f"{est}: label {row[f'lab_{k}']} at candidate {k}, c_lab {count[1]:.3f}"
                )
    labs = [row[f"lab_{int(F)}"] for F in C.CANDIDATES]
    if not treated and len(set(labs)) != 1:
        viol.append(f"{est}: a non-ATT label moves with the ATT floor")
    if row[f"lab_{int(C.ATT_PROVISIONAL)}"] != int(
        shipped.inference == SPARSE_ARM_STATUS
    ):
        viol.append(
            f"{est}: the shipped label differs from candidate {int(C.ATT_PROVISIONAL)}"
        )
    row["outranked"] = outranked
    return row, viol


# ------------------------------------------------------------------------------- one fit
def one_rep(cell, rep, truths, seed_name, recorder=None):
    rec = recorder or Recorder()
    rng, rs = d3.rep_seeds(cell["name"], rep, seed_name)
    d, cov, P_true, arm_codes = L.draw(cell, rng)
    with rec.installed():
        r = d3.fit(cell, d, cov, rs)
    if len(rec.calls) != 1:
        raise RuntimeError(
            f"expected one with_arm_leverage call per fit, got {len(rec.calls)}"
        )
    call = rec.calls[0]
    by_cand = candidates(call, rec.original)
    clustered = bool(cell["id"])
    rows = []
    for est in cell["estimands"]:
        lib, _ = d5._lib(r[est])
        count = aggregate(call[1], est)
        if count is None:
            raise RuntimeError(f"no ArmCount for {est}")
        factor, label, row_factor, varies = count
        cr, viol = cand_row(
            est, r[est], call[0][est], by_cand, count, bool(cell["cross_fit"])
        )
        rows.append(
            {
                "rep": rep,
                "est": est,
                "truth": truths[est],
                **lib,
                "clustered": int(clustered),
                "c_lab": float(label),
                "c_fac": float(factor),
                "r_fac": float(row_factor),
                "varies": int(varies),
                **cr,
                "viol": "; ".join(viol),
            }
        )
    return rows


# ------------------------------------------------------------------------------- units
def unit_path(out, key, name, a, b):
    return os.path.join(out, key, name, f"{a:05d}-{b:05d}.csv.gz")


def load_truths():
    with open(TRUTHS_PATH) as fh:
        return json.load(fh)


def run_unit(args):
    out, key, name, a, b, meta = args
    cell = C.BY_NAME[name]
    path = unit_path(out, key, name, a, b)
    if os.path.exists(path):
        return name, a, b, 0.0, 0, 0, "skip"
    truths = load_truths()[name]
    rec = Recorder()
    rows, nerr, nviol = [], 0, 0
    t0 = time.process_time()
    for rep in range(a, b):
        t = time.process_time()
        try:
            rr = one_rep(cell, rep, truths, meta["seed_name"], rec)
            err = ""
        except (
            Exception
        ) as ex:  # recorded, never raised: a failed fit is a counted replicate
            err = f"{type(ex).__name__}: {str(ex)[:300]}"
            rr = [
                {"rep": rep, "est": est, "truth": truths[est], "viol": ""}
                for est in cell["estimands"]
            ]
            nerr += 1
        cpu = time.process_time() - t
        for x in rr:
            x["err"] = err
            x["cpu"] = cpu
            nviol += bool(x["viol"])
        rows += rr
    df = pd.DataFrame(rows)
    for k in ("plans_commit", "cleverly_commit", "seed_name"):
        df[k] = meta[k]
    df["cell"] = name
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path[:-3] + f".tmp{os.getpid()}"
    df.to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, path)
    return name, a, b, time.process_time() - t0, nerr, nviol, "done"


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
    load = [0.0] * k
    assign = [[] for _ in range(k)]
    for u in sorted(U, key=lambda u: (-unit_cost(u), u)):
        j = min(range(k), key=lambda j: (load[j], j))
        assign[j].append(u)
        load[j] += unit_cost(u)
    return sorted(assign[i - 1], key=lambda u: (u[0], u[1])), load


# ------------------------------------------------------------------------------- provenance
def provenance():
    import cleverly

    croot = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(cleverly.__file__)))
    )
    g = d3._git
    return {
        "plans_commit": g(HERE, "rev-parse", "HEAD"),
        "plans_dirty": bool(
            g(
                HERE,
                "status",
                "--porcelain",
                "--untracked-files=all",
                "--",
                *PLANS_PATHS,
            )
        ),
        "cleverly_commit": g(croot, "rev-parse", "HEAD"),
        "cleverly_dirty": bool(g(croot, "status", "--porcelain", "--", "src")),
        "cleverly_path": cleverly.__file__,
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": __import__("scipy").__version__,
        "sklearn": __import__("sklearn").__version__,
        "nproc": os.cpu_count(),
    }


def run_key(meta, smoke):
    k = f"{meta['plans_commit'][:10] or 'nogit'}_{meta['cleverly_commit'][:10] or 'nogit'}"
    return k + "-smoke" if smoke else k


def select_cells(arg):
    if not arg:
        return list(C.CELLS)
    names = arg.split(",")
    bad = [n for n in names if n not in C.BY_NAME]
    if bad:
        raise SystemExit(f"unknown cells: {bad}")
    return [C.BY_NAME[n] for n in names]


def guard(meta, a):
    if a.seed_name == SEED_NAME and a.smoke:
        raise SystemExit(
            f"run guard: a smoke never draws the run's seed stream; use --seed-name {SMOKE_SEED}"
        )
    if a.seed_name != SEED_NAME and not a.smoke:
        raise SystemExit("run guard: --seed-name is for smoke runs only (add --smoke)")
    if not a.smoke:
        if not meta["plans_commit"]:
            raise SystemExit(
                f"run guard: the plans files are not a git checkout at a recorded commit: {meta}"
            )
        if (
            meta["plans_dirty"]
            or meta["cleverly_dirty"]
            or meta["cleverly_commit"] != CLEVERLY_COMMIT
        ):
            raise SystemExit(
                f"run guard: plans or cleverly files changed, or cleverly not at {CLEVERLY_COMMIT}: {meta}"
            )
        if a.reps is not None or a.cells or a.unit is not None:
            raise SystemExit(
                "run guard: --reps, --cells and --unit are for smoke runs only (add --smoke)"
            )


def _defaults_check():
    """The library at this commit ships the D5 and D6 rules and the provisional ATT floor."""
    from cleverly import _inference_status as S

    want = {
        "ARM_LEVERAGE_ALLOWANCE": C.B,
        "ARM_SUPPORT_FLOOR": C.F,
        "ARM_SUPPORT_FLOOR_IN_SAMPLE": C.F_IS,
        "ATT_ARM_FLOOR": C.ATT_PROVISIONAL,
        "CLUSTER_ARM_ALLOWANCE": KAPPA,
        "CLUSTER_ARM_TRANSFER": False,
        "CLUSTER_ARM_LABEL": False,
    }
    got = {k: getattr(S, k) for k in want}
    if got != want:
        raise SystemExit(
            f"run guard: the library's constants {got} are not the pinned rule {want}"
        )
    _, al = _modules()
    if al.ATT_ARM_FLOOR != C.ATT_PROVISIONAL:
        raise SystemExit(
            "run guard: _arm_leverage.ATT_ARM_FLOOR is not the provisional floor"
        )


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("run", "status", "plan", "key"))
    p.add_argument("--out")
    p.add_argument("--cells")
    p.add_argument("--shard", default="1/1")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--reps", type=int)
    p.add_argument("--unit", type=int)
    p.add_argument(
        "--smoke",
        action="store_true",
        help="allow a dirty tree; requires another seed name",
    )
    p.add_argument(
        "--seed-name",
        default=None,
        help=f"smoke only: default {SMOKE_SEED} with --smoke",
    )
    a = p.parse_args(argv)
    if a.seed_name is None:
        a.seed_name = SMOKE_SEED if a.smoke else SEED_NAME
    meta = provenance()
    if a.cmd == "key":
        print(run_key(meta, a.smoke))
        return
    key = run_key(meta, a.smoke)
    i, k = map(int, a.shard.split("/"))
    U = units(select_cells(a.cells), a.reps, a.unit)
    mine, load = shard_units(U, i, k)
    if a.cmd == "plan":
        print(
            f"shard {i}/{k}: {len(mine)} units, {sum(u[2] - u[1] for u in mine)} replicates, "
            f"{sum(unit_cost(u) for u in mine) / 3600:.2f} CPU-h; shard loads (CPU-h) "
            f"{[round(x / 3600, 2) for x in load]}"
        )
        for u in mine:
            print(*u)
        return
    if a.cmd == "status":
        done = [u for u in mine if os.path.exists(unit_path(a.out, key, *u))]
        nd = sum(u[2] - u[1] for u in done)
        nt = sum(u[2] - u[1] for u in mine)
        print(
            f"shard {i}/{k} key {key}: units {len(done)}/{len(mine)}, replicates {nd}/{nt}"
        )
        return
    meta["seed_name"] = a.seed_name
    meta["study"] = "X151-F5 D7"
    guard(meta, a)
    _defaults_check()
    os.makedirs(os.path.join(a.out, key), exist_ok=True)
    with open(os.path.join(a.out, key, f"provenance-{i}of{k}.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    todo = [(a.out, key, *u, meta) for u in mine]
    print(
        f"{time.strftime('%H:%M:%S')} shard {i}/{k}: {len(mine)} units, jobs {a.jobs}, key {key}, {meta}",
        flush=True,
    )
    n_done = 0
    if a.jobs == 1:
        it = map(run_unit, todo)
    else:
        import multiprocessing as mp

        pool = mp.get_context("fork").Pool(a.jobs, maxtasksperchild=20)
        it = pool.imap_unordered(
            run_unit, sorted(todo, key=lambda t: -unit_cost(t[2:5]))
        )
    for name, ua, ub, cpu, nerr, nviol, what in it:
        n_done += 1
        if what == "done":
            print(
                f"{time.strftime('%H:%M:%S')} {n_done}/{len(todo)} {name} {ua}-{ub} cpu/rep {cpu / (ub - ua):.3f}s "
                f"errors {nerr} violations {nviol}",
                flush=True,
            )
    print(f"{time.strftime('%H:%M:%S')} shard {i}/{k} finished", flush=True)


if __name__ == "__main__":
    main()
