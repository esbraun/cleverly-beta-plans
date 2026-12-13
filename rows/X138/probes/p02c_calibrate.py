"""X138 p02c: calibration run of plan-a1-rev7.md (revision 7.0) over rev 6.4's section 3.

Usage (from the plans repo root, cleverly-tmle's venv; no OMP/BLAS thread variable set):

    python rows/X138/probes/p02c_calibrate.py designs --designs rows/X138/probes/p02c-designs
    python rows/X138/probes/p02c_calibrate.py queue --designs rows/X138/probes/p02c-designs \
        --out rows/X138/probes/p02c-records
    python rows/X138/probes/p02c_calibrate.py hull --out rows/X138/probes/p02c-records
    python rows/X138/probes/p02c_calibrate.py run --out rows/X138/probes/p02c-records
    python rows/X138/probes/p02c_calibrate.py status --out rows/X138/probes/p02c-records
    python rows/X138/probes/p02c_calibrate.py archive --out rows/X138/probes/p02c-records

``designs`` dumps the eight engine designs (3.3): p09's six, reseeded from ``x138-p02c-p09``,
plus a longitudinal censoring design and a binary-outcome ATE outcome design at 20k rows.

``queue`` writes ``queue.json`` (three randomized complete blocks, the heavy allocation, the
data seeds, the run configuration) and ``heavy.json`` (the heavy manifest with each cell's
estimate, from p02b medians as in the plan's budget). Both are committed before launch.

``hull`` runs the design-only hull LP (3.3) and exits 1 unless the sealed designs outside their
pair's hull are exactly the plan's list. Engine designs are reported, not compared.

``run`` is the one parent process (3.1). It checks the environment and the hull, runs the
burn-in, then the blocks in windows closed by sentinel sets. Each set between windows runs in a
fresh worker (spawn, then a warm-up once per member, then the set), and that worker then runs
the next window's fits (rev 6.3: attempt 1's in-window sets read worker state, not the machine). After block 1 it takes
the single projection and trims or stops (3.4). Rerun unchanged after any crash: it resumes
from the ledger under the restart rules (3.1, rev 6.4): at most two restarts; a restart on the same
VM boot within 2 h of the ledger's last line settles 40-60 min; a restart on a new boot (after a VM
reboot) within 6 h, with the same ``nproc`` and CPU model string as the launch, settles 60-120 min;
either then compares with the original burn-in reference and stops if that fails. On a
stop it exits 2 and the attempt is over; ``archive`` moves its records to
``p02c-attempt-<i>/`` (hashing, never opening, ``sealed.jsonl``) before a fresh attempt.

Files under ``--out`` (3.1 table): ``grid.jsonl`` (grid cells and thread triples),
``sealed.jsonl`` (sealed designs, v brackets, engine designs, sealed thread checks; never
printed, never read here), ``sentinels.jsonl`` (every sentinel fit, set, reference and window
CPU check), ``progress.jsonl`` (the timing-free ledger), and at the end ``sealed.sha256``.

Timing: ``time.process_time_ns`` of the worker around ``fit_learner(..., follow_threads=True)``
inside ``thread_limit(k)``, with ``sample_weight=np.ones(n)``; wall by ``perf_counter_ns``. A fit
under 0.5 s of wall repeats in the same worker until 0.5 s and records the mean.

Rev 7.0 (plan-a1-rev7.md section 3): a window's sets no longer discard it. ``window_close``
records their verdict as ``set_flag``; the status is ``pass``, ``discarded`` (other-process CPU,
requeued as before) or ``crash``. At every window close the parent fits the state model of
``p02c_state.py`` on ``grid.jsonl`` and stops when more than 25% of the estimable and discarded
windows (8 or more) are discarded or are excluded with certainty (60+ pooled repeat fits, or
beyond the band by one se). A window short of 20 repeatable fits for a member is padded with
filler fits (stream ``x138-p02c-filler``) before its closing set; fillers feed the state model
only. V1 runs at the end of block 2. After block 3 the excluded and not-estimable windows'
fits rerun once as block 4 (the top-up). The final state fit then fixes the retained windows
and the measurement rule: two retained measurements per light or sealed-file cell (a sealed
cell short of them stops the attempt), one per heavy cell (a grid cell short of them is dropped
and the hull rerun).

``--dry`` on ``queue`` builds a tiny queue with shortened windows for a smoke test; ``--inject``
on ``run`` (dry queues only) simulates a crash, slow sentinel sets, slow restart settling, a
projection overrun, slow windows (``window_factor``), per-fit noise (``window_noise``) or
other config values (``config``). The environment variables ``P02C_TEST_BOOT_ID`` and ``P02C_TEST_CPU_MODEL``
(dry queues only; a real queue refuses to start with either set) stand in for the boot id and
the CPU model string, to simulate a VM reboot.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import shutil
import statistics
import sys
import time
import warnings
from pathlib import Path

WIN = sys.platform == "win32"
if not WIN:
    import resource

PROBES = Path(__file__).resolve().parent
sys.path.insert(0, str(PROBES))

import p02c_state as SM  # noqa: E402

THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")

import numpy as np  # noqa: E402

TASKS = ("classification", "regression")
MEMBERS = ("hist_gradient_boosting", "random_forest", "lasso")
PAIRS = [(t, m) for t in TASKS for m in MEMBERS]
ROWS = (500, 1_000, 2_000, 5_000, 10_000, 30_000)
MIXED_P = {12: 8, 106: 30, 355: 100}
# (family, width) -> nominal (binary, coded, mid, dense); mixed from the harness layout's recorded
# p02b counts.
FAM = {("binary", 12): (12, 0, 0, 0), ("binary", 106): (106, 0, 0, 0),
       ("binary", 355): (355, 0, 0, 0), ("coded", 12): (0, 12, 0, 0),
       ("coded", 106): (0, 106, 0, 0), ("coded", 355): (0, 355, 0, 0),
       ("continuous", 12): (0, 0, 0, 12), ("continuous", 106): (0, 0, 0, 106),
       ("continuous", 355): (0, 0, 0, 355), ("mixed", 12): (6, 0, 0, 6),
       ("mixed", 106): (85, 0, 0, 21), ("mixed", 355): (285, 0, 0, 70)}
INTERIOR = {106: {"q0.25": (80, 0, 0, 26), "q0.5": (53, 0, 0, 53), "q0.75": (26, 0, 0, 80),
                  "thirds": (35, 35, 0, 36)},
            355: {"q0.25": (266, 0, 0, 89), "q0.5": (177, 0, 0, 178), "q0.75": (89, 0, 0, 266),
                  "thirds": (118, 118, 0, 119)}}
# Lasso classification boundary (3.3): pi per (width, rows) and v, as tabled in the plan.
LCB = {(106, 5_000): {1.5: 0.0398, 2: 0.0530, 3: 0.0795, 4: 0.1060, 6: 0.1590, 10: 0.2650},
       (355, 10_000): {1.5: 0.0666, 2: 0.0888, 3: 0.1331, 4: 0.1775, 6: 0.2663, 10: 0.4438}}
# Lasso regression boundary: rows per (width, kappa), as tabled.
LRB = {106: {1.1: 146, 1.25: 166, 1.5: 199, 2: 265, 3: 398},
       355: {1.1: 488, 1.25: 555, 1.5: 666, 2: 888, 3: 1_331}}
# Sealed holdouts (3.3): rows, (b, c, mid, dense), prevalence (None: regression only), levels.
SEALED = [(500, (0, 50, 0, 200), None, None), (560, (0, 71, 0, 284), None, None),
          (700, (8, 8, 0, 8), 0.30, None), (1_400, (60, 30, 10, 80), 0.40, 200),
          (2_500, (0, 0, 60, 0), 0.50, 128), (3_500, (0, 0, 0, 60), 0.15, None),
          (3_500, (200, 40, 0, 10), 0.08, None), (5_000, (10, 10, 10, 10), 0.025, 64),
          (7_000, (5, 5, 20, 10), 0.50, 128), (15_000, (20, 4, 0, 0), 0.03, None),
          (15_000, (20, 20, 0, 140), 0.25, None), (18_000, (0, 0, 60, 0), 0.50, 64),
          (22_000, (100, 100, 10, 40), 0.50, 200), (45_000, (30, 10, 0, 20), 0.10, None),
          (45_000, (0, 50, 0, 200), 0.35, None), (70_000, (0, 12, 0, 12), 0.20, None),
          (70_000, (120, 30, 10, 20), 0.06, 100)]
BRACKET_SHAPE = (110, 0, 0, 30)
BRACKETS = [(2_400, 2), (2_400, 3), (3_600, 4), (3_600, 6), (6_500, 10)]  # (rows, ladder v0)
THREAD_CHECK_BOOST = [(700, (8, 8, 0, 8), 0.30), (3_500, (0, 0, 0, 60), 0.15),
                      (15_000, (20, 20, 0, 140), 0.25), (45_000, (30, 10, 0, 20), 0.10)]
THREAD_CHECK_ENGINE = ("ipsi_treatment_first", "ipsi_outcome_last", "ate_outcome")
THREAD_CHECK_OTHER = [(700, (8, 8, 0, 8), 0.30), (15_000, (20, 20, 0, 140), 0.25)]
ENGINE = ("ipsi_treatment_first", "ipsi_treatment_last", "ipsi_outcome_last",
          "rare_survival_hazard", "rare_survival_censoring", "ate_outcome",
          "longitudinal_censoring", "ate_binary_outcome_20k")
SENTINELS = {"hist_gradient_boosting": ("continuous", 5_000, 106),
             "lasso": ("binary", 10_000, 106),
             "random_forest": ("mixed", 5_000, 106)}
# Trim order (3.4): item 1 is two cells, item 2 one cell; all three sit in block 3 (R7-m2).
TRIM_ITEMS = [[("regression", "binary", 90_000, 106), ("regression", "coded", 90_000, 106)],
              [("classification", "coded", 90_000, 355)]]
# The plan's out-of-hull list (3.3), sealed designs only.
EXPECTED_OUTSIDE = {
    ("classification", "hist_gradient_boosting"): ["5000x40 pi 0.025", "70000x24 pi 0.2",
                                                   "70000x180 pi 0.06"],
    ("classification", "random_forest"): ["70000x24 pi 0.2"],
    ("classification", "lasso"): ["70000x24 pi 0.2"],
    ("regression", "hist_gradient_boosting"): [], ("regression", "random_forest"): [],
    ("regression", "lasso"): []}

REAL_CONFIG = {
    "window_s": 1800, "burnin_min_s": 3600, "half_s": 1200, "burnin_cap_s": 3 * 3600,
    "settle_min_s": 2400, "settle_cap_s": 3600, "worker_replace_s": 1800,
    "settle_band": 1.05, "median_band": 1.10, "member_band": 1.20, "other_cpu": 0.05,
    "discard_frac": 0.25, "discard_from": 8, "projection_h": 18.0, "hard_h": 20.0,
    "restart_gap_s": 2 * 3600, "max_restarts": 2, "short_fit_s": 0.5, "sentinel_fits": 3,
    "heavy_s": 60.0, "reboot_gap_s": 6 * 3600, "reboot_settle_min_s": 3600,
    "reboot_settle_cap_s": 2 * 3600}
# Rev 6.4 keys. The committed queue.json (rev 6.2 config) predates them, so the run takes them
# from here when the queue lacks them; the launch ledger line records the values used.
REBOOT_KEYS = ("reboot_gap_s", "reboot_settle_min_s", "reboot_settle_cap_s")
TEST_ENV = ("P02C_TEST_BOOT_ID", "P02C_TEST_CPU_MODEL")
DRY_CONFIG = {
    **REAL_CONFIG, "window_s": 6, "burnin_min_s": 24, "half_s": 6, "burnin_cap_s": 120,
    "settle_min_s": 12, "settle_cap_s": 60, "worker_replace_s": 10, "settle_band": 1.5,
    "median_band": 1.5, "member_band": 2.0, "other_cpu": 10.0, "discard_from": 6,
    "sentinel_rows": 1_000, "sentinel_width": 12,
    "projection_h": 1.0, "hard_h": 2.0, "reboot_settle_min_s": 24, "reboot_settle_cap_s": 120,
    "short_fit_s": 0.1}


class Stop(Exception):
    """A stop rule fired: the attempt is over and nothing in it is fitted."""


# ------------------------------------------------------------------------------------------
# Seed streams (3.1): SHA-256 of the JSON list [name, *parts], first 8 bytes little-endian.
# ------------------------------------------------------------------------------------------


def seed_of(name: str, *parts) -> int:
    digest = hashlib.sha256(json.dumps([name, *parts]).encode()).digest()
    return int.from_bytes(digest[:8], "little")


def stream(name: str, *parts) -> np.random.Generator:
    return np.random.default_rng(seed_of(name, *parts))


# ------------------------------------------------------------------------------------------
# Designs
# ------------------------------------------------------------------------------------------


def max_bins() -> int:
    from sklearn.ensemble import HistGradientBoostingClassifier

    return int(HistGradientBoostingClassifier().max_bins)


def kind4(col: np.ndarray, cut: int) -> int:
    distinct = len(np.unique(col))
    return 0 if distinct <= 2 else 1 if distinct <= 32 else 2 if distinct <= cut else 3


def counts4(x: np.ndarray, cut: int) -> list[int]:
    kinds = [kind4(x[:, j], cut) for j in range(x.shape[1])]
    return [kinds.count(k) for k in range(4)]


def _signal(x: np.ndarray, sizes) -> np.ndarray:
    """p02b's signal: linear in the first 8 columns of each class block, plus one interaction."""
    cols, start = [], 0
    for size in sizes:
        cols.extend(range(start, start + min(8, size)))
        start += size
    z = x[:, cols]
    sd = z.std(axis=0)
    z = (z - z.mean(axis=0)) / np.where(sd > 0, sd, 1.0)
    s = z @ np.linspace(0.6, -0.4, len(cols))
    if len(cols) >= 2:
        s = s + 0.3 * z[:, 0] * z[:, 1]
    return s


def _synthetic(n: int, shape, levels: int | None, rng: np.random.Generator) -> np.ndarray:
    """p02b's synthetic generator, extended with integer-valued mid columns."""
    b, c, m, d = shape
    blocks = []
    if b:
        p = rng.uniform(0.1, 0.5, size=b)
        blocks.append((rng.random((n, b)) < p).astype(float))
    if c:
        lv = np.exp(rng.uniform(np.log(3), np.log(33), size=c)).astype(int).clip(3, 32)
        blocks.append(np.floor(rng.random((n, c)) * lv).astype(float))
    if m:
        blocks.append(np.floor(rng.random((n, m)) * int(levels)).astype(float))
    if d:
        cont = np.empty((n, d))
        cont[:, 0] = rng.standard_normal(n)
        for j in range(1, d):
            cont[:, j] = 0.3 * cont[:, j - 1] + math.sqrt(1 - 0.09) * rng.standard_normal(n)
        blocks.append(cont)
    return np.hstack(blocks)


def make_design(spec: dict, designs_dir: Path | None, cut: int):
    """(x, y) for a queue design spec. Engine designs are read from their ``.npz``."""
    if spec["gen"] == "engine":
        data = np.load(Path(designs_dir) / f"{spec['name']}.npz", allow_pickle=False)
        return np.asarray(data["x"], float), np.asarray(data["y"], float)
    rng = np.random.default_rng(spec["seed"])
    n = spec["rows"]
    if spec["gen"] == "mixed":
        import pandas as pd
        from harness.data import CovariateLayout, covariates

        frame = covariates(n, CovariateLayout(MIXED_P[spec["width"]]), rng)
        x = pd.get_dummies(frame, drop_first=True, dtype=float).to_numpy(dtype=float)
        kinds = [kind4(x[:, j], cut) for j in range(x.shape[1])]
        order = np.argsort(kinds, kind="stable")
        x = x[:, order]
        sizes = [kinds.count(k) for k in range(4)]
    else:
        x = _synthetic(n, spec["shape"], spec.get("levels"), rng)
        sizes = spec["shape"]
    s = _signal(x, sizes)
    if spec["task"] == "classification":
        from scipy.optimize import brentq

        prev = spec["prev"]
        shift = brentq(lambda c: float(np.mean(1 / (1 + np.exp(-(s + c))))) - prev, -40, 40)
        y = (rng.random(n) < 1 / (1 + np.exp(-(s + shift)))).astype(float)
    else:
        y = s + rng.standard_normal(n)
    return x, y


def design_spec(task, family, rows, shape, prev, levels=None, width=None, stream_name=None):
    gen = "mixed" if family == "mixed" else "synthetic"
    key = (f"{task}|{family}|n{rows}|s{'-'.join(map(str, shape))}"
           f"|pi{prev if task == 'classification' else '-'}|L{levels or '-'}")
    name = stream_name or "x138-p02c-data"
    return {"key": key, "gen": gen, "task": task, "family": family, "rows": rows,
            "shape": list(shape), "prev": prev if task == "classification" else None,
            "levels": levels, "width": width if family == "mixed" else sum(shape),
            "seed": seed_of(name, key), "stream": name}


def sentinel_spec(member: str, cfg: dict | None = None) -> dict:
    family, rows, width = SENTINELS[member]
    if cfg and "sentinel_rows" in cfg:  # dry queues: small sentinels
        rows, width = cfg["sentinel_rows"], cfg["sentinel_width"]
    shape = FAM[(family, width)]
    spec = design_spec("classification", family, rows, shape, 0.5, width=width)
    spec["seed"] = seed_of("x138-p02c-sentinel-data", member)
    spec["stream"] = "x138-p02c-sentinel-data"
    return spec


# ------------------------------------------------------------------------------------------
# Estimates: the plan's budget (3.4), from p02b per-cell wall medians and p03b form A.
# ------------------------------------------------------------------------------------------


class Estimator:
    def __init__(self, dry: bool = False):
        self.dry = dry
        if dry:
            return
        from p03b_fit import model_seconds

        self.model_seconds = model_seconds
        rec = PROBES / "p02b-records"
        read = lambda f: [json.loads(line) for line in open(rec / f)]  # noqa: E731
        med: dict = {}
        for r in read("grid.jsonl") + read("holdout.jsonl"):
            if r["set"] == "plain":
                continue
            med.setdefault((r["task"], r["member"], tuple(r["counts"]), r["rows"], r["prev"]),
                           []).append(r["wall_s"])
        self.med = {k: statistics.median(v) for k, v in med.items()}
        self.r90 = {}
        for t in TASKS:
            for m in MEMBERS:
                for w in (106, 355):
                    c = self.c3(FAM[("mixed", w)])
                    self.r90[(t, m, w)] = self.med[(t, m, c, 90_000, 0.5)] / self.med[
                        (t, m, c, 30_000, 0.5)]
                self.r90[(t, m, 12)] = self.r90[(t, m, 106)]
        res = json.load(open(PROBES / "p03b-results.json"))["results"]
        self.A = {k: v["fit_selection"]["A"] for k, v in res.items()}
        eng: dict = {}
        for r in read("engine.jsonl"):
            eng.setdefault((r["family"], r["member"]), []).append(r["wall_s"])
        self.eng = {k: statistics.median(v) for k, v in eng.items()}
        thr: dict = {}
        for r in read("threads-vm.jsonl"):
            thr.setdefault((r["task"], r["member"], r["family"], r["rows"], r["width"],
                            r["threads"]), []).append(r["wall_s"])
        self.thr = {k: statistics.median(v) for k, v in thr.items()}

    @staticmethod
    def c3(shape) -> tuple:
        b, c, m, d = shape
        return (b, c, m + d)

    @staticmethod
    def floor(s: float) -> float:
        return max(s, 0.5) + 0.05

    def cell(self, t, m, shape, n, pi=0.5):
        if self.dry:
            return 0.5
        c = self.c3(shape)
        k = (t, m, c, n, pi)
        if k in self.med:
            return self.med[k]
        if (t, m, c, n, 0.5) in self.med and m != "lasso":
            return self.med[(t, m, c, n, 0.5)]
        if n == 90_000:
            return self.cell(t, m, shape, 30_000, pi) * self.r90[(t, m, sum(shape))]
        if m == "lasso" and pi != 0.5:
            mk = self.c3(FAM[("mixed", sum(shape))])
            return self.med[(t, m, c, n, 0.5)] * self.med[(t, m, mk, n, 0.05)] / self.med[
                (t, m, mk, n, 0.5)]
        raise KeyError(k)

    def sealed(self, t, m, n, shape, pi):
        if self.dry:
            return 0.5
        b, c, mi, d = shape
        if m == "lasso" and t == "classification":
            p = sum(shape)
            v = 0.8 * n * min(pi, 1 - pi) / p
            return n * p * (5e-6 if v >= 3 else 4.5e-5)
        return self.model_seconds("A", self.A[f"{m}|{t}"], n, [b, c, mi + d])

    def engine(self, name, m, task):
        if self.dry:
            return 0.5
        if name == "longitudinal_censoring":
            return self.eng[("rare_survival_censoring", m)]
        if name == "ate_binary_outcome_20k":
            return (self.sealed("classification", m, 20_000, (1, 0, 0, 60), 0.3)
                    if m != "lasso" else 20_000 * 61 * 5e-6)
        return self.eng[(name, m)]

    def triple(self, t, m, family, n, w):
        if self.dry:
            return 1.5
        return sum(self.floor(self.thr[(t, m, family, n, w, k)]) for k in (1, 2, 4))


# ------------------------------------------------------------------------------------------
# Queue (3.2, 3.3)
# ------------------------------------------------------------------------------------------


def _item(file, kind, task, member, spec, threads, est, triple=False):
    cell = f"{file}|{kind}|{member}|{spec['key']}|k{'-'.join(map(str, threads))}"
    return {"cell": cell, "file": file, "kind": kind, "task": task, "member": member,
            "design": spec, "threads": list(threads), "triple": triple, "est_s": est}


def grid_items(E: Estimator) -> list[dict]:
    out = []
    for t, m in PAIRS:
        cls = t == "classification"

        def add(kind, family, n, shape, pi=0.5, levels=None, width=None, est=None):
            spec = design_spec(t, family, n, shape, pi, levels, width)
            s = E.cell(t, m, shape, n) if est is None else est
            out.append(_item("grid", kind, t, m, spec, [1], s))

        for n in ROWS:
            for (f, w), shape in FAM.items():
                add("core", f, n, shape, width=w)
                if cls and f == "mixed":
                    add("core", f, n, shape, 0.05, width=w, est=E.cell(t, m, shape, n, 0.05))
        for n in (2_000, 10_000):
            for w in (106, 355):
                for f, shape in INTERIOR[w].items():
                    add("interior", f, n, shape)
        for (f, w), shape in FAM.items():
            if m == "random_forest" and t == "regression" and w == 355 and f != "mixed":
                continue
            add("90k", f, 90_000, shape, width=w)
        if cls:
            for pi in (0.02, 0.05):
                for f in ("binary", "coded", "continuous"):
                    for n, w in [(n, w) for w in (12, 106) for n in (2_000, 10_000, 30_000)] + [
                            (10_000, 355), (90_000, 106)]:
                        shape = FAM[(f, w)]
                        add("prev", f, n, shape, pi,
                            est=E.cell(t, m, shape, n, 0.05 if m == "lasso" else 0.5))
        for lev in (64, 200):
            sizes = ([(n, w) for w in (12, 106) for n in (1_000, 10_000, 30_000)]
                     if m == "hist_gradient_boosting" else [(10_000, 106)])
            for n, w in sizes:
                add("mid", "mid", n, (0, 0, w, 0), levels=lev,
                    est=E.cell(t, m, FAM[("continuous", w)], n))
        if m == "lasso" and cls:
            for f in ("mixed", "binary"):
                for (w, n), table in LCB.items():
                    for v, pi in table.items():
                        snp = (4.5e-5 if w == 106 else 2.1e-5) if v <= 2 else 5e-6
                        add("lcb", f, n, FAM[(f, w)], pi, width=w,
                            est=0.5 if E.dry else snp * n * w)
        if m == "lasso" and not cls:
            for w, table in LRB.items():
                for kappa, n in table.items():
                    add("lrb", "mixed", n, FAM[("mixed", w)], width=w, est=0.1)
    return out


def triple_items(E: Estimator) -> list[dict]:
    out = []
    cells = sorted({(m, f, n, w) for (t, m, f, n, w, k) in E.thr}) if not E.dry else []
    for t in TASKS:
        for m, f, n, w in cells:
            spec = design_spec(t, f, n, FAM[(f, w)], 0.5, width=w)
            out.append(_item("grid", "triple", t, m, spec, [1, 2, 4],
                             E.triple(t, m, f, n, w), triple=True))
        if E.dry:
            continue
        m = "hist_gradient_boosting"
        extra = [("continuous", 90_000, FAM[("continuous", 106)], 0.5, None, None),
                 ("mixed", 90_000, FAM[("mixed", 106)], 0.5, None, 106),
                 ("mid", 10_000, (0, 0, 106, 0), 0.5, 200, None)]
        if t == "classification":
            extra.append(("binary", 10_000, FAM[("binary", 106)], 0.05, None, None))
        for f, n, shape, pi, lev, w in extra:
            spec = design_spec(t, f, n, shape, pi, lev, w)
            est_shape = FAM[("continuous", 106)] if f == "mid" else shape
            est = E.cell(t, m, est_shape, n) * 2.35
            out.append(_item("grid", "triple", t, m, spec, [1, 2, 4], est, triple=True))
    return out


def sealed_items(E: Estimator, designs_dir: Path) -> list[dict]:
    out = []
    specs = {}
    for n, shape, pi, lev in SEALED:
        for t in TASKS:
            if t == "classification" and pi is None:
                continue
            spec = design_spec(t, "sealed", n, shape, pi if pi is not None else 0.5, lev,
                               stream_name="x138-p02c-sealed-data")
            specs[(n, shape, t)] = spec
            for m in MEMBERS:
                out.append(_item("sealed", "sealed", t, m, spec, [1], E.sealed(t, m, n, shape, pi)))
    for n, v0 in BRACKETS:
        for v in (1.2 * v0, v0 / 1.5):
            pi = round(v * sum(BRACKET_SHAPE) / (0.8 * n), 4)
            spec = design_spec("classification", "bracket", n, BRACKET_SHAPE, pi,
                               stream_name="x138-p02c-sealed-data")
            out.append(_item("sealed", "bracket", "classification", "lasso", spec, [1],
                             0.5 if E.dry else n * 140 * 2.0e-5))
    engine_specs = {}
    for name in ENGINE:
        task = str(np.load(designs_dir / f"{name}.npz", allow_pickle=False)["task"])
        spec = {"key": f"engine|{name}", "gen": "engine", "name": name, "task": task}
        engine_specs[name] = spec
        for m in MEMBERS:
            out.append(_item("sealed", "engine", task, m, spec, [1], E.engine(name, m, task)))
    for n, shape, pi in THREAD_CHECK_BOOST:
        for t in TASKS:
            for k in (2, 4):
                out.append(_item("sealed", "threadcheck", t, "hist_gradient_boosting",
                                 specs[(n, shape, t)], [k],
                                 E.sealed(t, "hist_gradient_boosting", n, shape, pi)))
    for name in THREAD_CHECK_ENGINE:
        spec = engine_specs[name]
        for k in (2, 4):
            out.append(_item("sealed", "threadcheck", spec["task"], "hist_gradient_boosting",
                             spec, [k], E.engine(name, "hist_gradient_boosting", spec["task"])))
    for n, shape, pi in THREAD_CHECK_OTHER:
        for t in TASKS:
            for m in ("random_forest", "lasso"):
                s = E.sealed(t, m, n, shape, pi) / (4 if m == "random_forest" else 1)
                out.append(_item("sealed", "threadcheck", t, m, specs[(n, shape, t)], [4], s))
    return out


def dry_items(designs_dir: Path) -> tuple[list[dict], list[dict], list[dict]]:
    """A handful of small cells for the smoke test, through the same allocation."""
    grid = []
    for t in TASKS:
        for m in MEMBERS:
            for f, n, w in [(f, n, 12) for f in ("binary", "coded", "continuous", "mixed")
                            for n in (500, 800)]:
                grid.append(_item("grid", "core", t, m, design_spec(t, f, n, FAM[(f, w)], 0.5,
                                                                    width=w), [1], 0.5))
    heavy = []
    for i, (f, n) in enumerate((("coded", 600), ("continuous", 700), ("binary", 800),
                                ("coded", 900), ("continuous", 1_000), ("binary", 1_100))):
        t = TASKS[i % 2]
        it = _item("grid", "90k", t, "random_forest",
                   design_spec(t, f, n, FAM[(f, 12)], 0.5, width=12), [1], 100.0 - i)
        heavy.append(it)
    triple = [_item("grid", "triple", "regression", "hist_gradient_boosting",
                    design_spec("regression", "continuous", 500, FAM[("continuous", 12)], 0.5),
                    [1, 2, 4], 1.5, triple=True)]
    sealed = []
    for n, shape, pi in ((600, (2, 2, 2, 6), 0.3),):
        for t in TASKS:
            spec = design_spec(t, "sealed", n, shape, pi, 40, stream_name="x138-p02c-sealed-data")
            for m in MEMBERS:
                sealed.append(_item("sealed", "sealed", t, m, spec, [1], 0.5))
    return grid + triple, heavy, sealed


def allocate(light, heavy, sealed, trim_cells) -> tuple[list[list[dict]], dict]:
    """Three blocks (3.2): light, triples and sealed-file cells once each; trim cells to block 3;
    the other heavy cells in consecutive triples, one per block, by ``x138-p02c-heavy``."""
    trim = [h for h in heavy if h["cell"] in trim_cells]
    drawn = sorted((h for h in heavy if h["cell"] not in trim_cells),
                   key=lambda h: (-h["est_s"], h["cell"]))
    rng = stream("x138-p02c-heavy")
    share = {1: [], 2: [], 3: list(trim)}
    for i in range(0, len(drawn), 3):
        group = drawn[i:i + 3]
        if len(group) == 3:
            for cell, b in zip(group, rng.permutation(3) + 1):
                share[int(b)].append(cell)
        else:
            for cell in group:
                share[int(rng.integers(1, 4))].append(cell)
    blocks = []
    for b in (1, 2, 3):
        items = [dict(it) for it in light + sealed + share[b]]
        order = stream("x138-p02c-order", b).permutation(len(items))
        block = []
        for pos, idx in enumerate(order):
            it = dict(items[int(idx)])
            it["block"] = b
            it["id"] = f"b{b}:{it['cell']}"
            block.append(it)
        blocks.append(block)
    return blocks, share


def trim_cell_keys(heavy) -> list[list[str]]:
    keys = []
    for group in TRIM_ITEMS:
        ks = []
        for t, f, n, w in group:
            match = [h["cell"] for h in heavy if h["task"] == t and h["member"] == "random_forest"
                     and h["design"]["family"] == f and h["design"]["rows"] == n
                     and h["design"]["width"] == w]
            if len(match) != 1:
                raise SystemExit(f"trim cell {(t, f, n, w)} is not a heavy grid cell: {match}")
            ks.append(match[0])
        keys.append(ks)
    return keys


def cmd_queue(args) -> None:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    designs_dir = Path(args.designs)
    if (out / "progress.jsonl").exists():
        raise SystemExit("progress.jsonl exists: archive the attempt first; queue.json is fixed")
    if args.dry:
        light, heavy, sealed = dry_items(designs_dir)
        config = DRY_CONFIG
        trims = [[heavy[0]["cell"], heavy[1]["cell"]], [heavy[2]["cell"]]]
    else:
        E = Estimator()
        config = REAL_CONFIG
        grid = grid_items(E)
        heavy = [g for g in grid if g["member"] == "random_forest" and g["est_s"] >= config[
            "heavy_s"]]
        light = [g for g in grid if g not in heavy] + triple_items(E)
        for g in light:
            g["est_s"] = (E.floor(g["est_s"]) if not g["triple"] else g["est_s"])
        sealed = sealed_items(E, designs_dir)
        for s in sealed:
            s["est_s"] = s["est_s"] if (s["member"] == "random_forest" and s["est_s"] >= config[
                "heavy_s"]) else E.floor(s["est_s"])
        trims = trim_cell_keys(heavy)
    flat = [k for group in trims for k in group]
    blocks, share = allocate(light, heavy, sealed, set(flat))
    seeds = {}
    for it in light + heavy + sealed:
        d = it["design"]
        if d["gen"] != "engine":
            seeds[d["key"]] = {"stream": d["stream"], "seed": d["seed"]}
    for m in MEMBERS:
        seeds[f"sentinel|{m}"] = {"stream": "x138-p02c-sentinel-data",
                                  "seed": sentinel_spec(m, config)["seed"]}
    engine_sha = {}
    if not args.dry:
        for name in ENGINE:
            raw = (designs_dir / f"{name}.npz").read_bytes()
            engine_sha[name] = hashlib.sha256(raw).hexdigest()
    queue = {"plan": "plan-a1-rev6.md rev 6.3", "mode": "dry" if args.dry else "real",
             "config": config, "designs_dir": str(designs_dir), "engine_sha256": engine_sha,
             "trim_items": trims, "blocks": blocks, "seeds": seeds}
    (out / "queue.json").write_text(json.dumps(queue, indent=0) + "\n")
    heavy_sealed = sorted({(s["cell"], s["est_s"]) for s in sealed
                           if s["member"] == "random_forest" and s["est_s"] >= config["heavy_s"]})
    manifest = {
        "heavy_s": config["heavy_s"], "estimate": "p02b per-cell wall medians; 90k from the p02b "
        "30k median times the mixed-family 90k/30k ratio; sealed by p03b form A (plan 3.4)",
        "heavy_grid": [{"cell": h["cell"], "est_s": round(h["est_s"], 1),
                        "block": next(b for b in (1, 2, 3) if h in share[b]),
                        "trim_item": next((i + 1 for i, g in enumerate(trims) if h["cell"] in g),
                                          None)}
                       for h in sorted(heavy, key=lambda h: (-h["est_s"], h["cell"]))],
        "heavy_sealed_file": [{"cell": c, "est_s": round(e, 1), "measured": 3}
                              for c, e in heavy_sealed]}
    (out / "heavy.json").write_text(json.dumps(manifest, indent=1) + "\n")
    per_block = [len(b) for b in blocks]
    est_h = [sum(it["est_s"] for it in b) / 3600 for b in blocks]
    print(f"queue: light {len(light)} (triples {sum(it['triple'] for it in light)}), "
          f"sealed-file {len(sealed)}, heavy grid {len(heavy)} (trim {len(flat)}), "
          f"heavy sealed-file {len(heavy_sealed)}; fits per block {per_block}; "
          f"estimated h per block {[round(h, 2) for h in est_h]}")


# ------------------------------------------------------------------------------------------
# Hull (3.3)
# ------------------------------------------------------------------------------------------


def _coord(n, shape, pi, member, cls):
    b, c, m, d = shape
    x = [math.log(n), b, c] + ([m, d] if member == "hist_gradient_boosting" else [m + d])
    if cls:
        x.append(min(pi, 1 - pi))
    return x


def _inhull(x, P) -> bool:
    from scipy.optimize import linprog

    m = len(P)
    A = np.vstack([P.T, np.ones(m)])
    return linprog(np.zeros(m), A_eq=A, b_eq=np.r_[x, 1], bounds=[(0, None)] * m,
                   method="highs").status == 0


def _label(n, shape, pi, cls):
    return f"{n}x{sum(shape)}" + (f" pi {pi:.3g}" if cls else "")


def hull_lists(queue: dict, removed: set[str] = frozenset()) -> tuple[dict, dict]:
    cut = 255
    items = {it["cell"]: it for b in queue["blocks"] for it in b}
    sealed_out, engine_out = {}, {}
    for t, m in PAIRS:
        cls = t == "classification"
        pts = {tuple(_coord(it["design"]["rows"], it["design"]["shape"],
                            it["design"]["prev"] or 0.5, m, cls))
               for it in items.values() if it["file"] == "grid" and not it["triple"]
               and it["task"] == t and it["member"] == m and it["cell"] not in removed}
        P = np.array(sorted(pts), float)
        outside, eng = [], []
        seen = set()
        for it in items.values():
            if it["file"] != "sealed" or it["task"] != t or it["member"] != m or it["threads"] != [
                    1] or it["design"]["key"] in seen:
                continue
            seen.add(it["design"]["key"])
            d = it["design"]
            if d["gen"] == "engine":
                data = np.load(Path(queue["designs_dir"]) / f"{d['name']}.npz", allow_pickle=False)
                shape = counts4(np.asarray(data["x"], float), cut)
                pi = float(np.mean(data["y"])) if cls else 0.5
                if not _inhull(np.array(_coord(len(data["y"]), shape, pi, m, cls)), P):
                    eng.append(d["name"])
                continue
            if it["kind"] == "bracket" or queue["mode"] == "dry":
                ok = _inhull(np.array(_coord(d["rows"], d["shape"], d["prev"] or 0.5, m, cls)), P)
                if not ok:
                    outside.append(_label(d["rows"], d["shape"], d["prev"], cls) + (
                        " (bracket)" if it["kind"] == "bracket" else ""))
                continue
            if not _inhull(np.array(_coord(d["rows"], d["shape"], d["prev"] or 0.5, m, cls)), P):
                outside.append(_label(d["rows"], d["shape"], d["prev"], cls))
        sealed_out[(t, m)] = outside
        engine_out[(t, m)] = eng
    return sealed_out, engine_out


def check_hull(queue: dict, verbose: bool = True) -> bool:
    sealed_out, engine_out = hull_lists(queue)
    ok = True
    for key in PAIRS:
        expected = EXPECTED_OUTSIDE[key] if queue["mode"] == "real" else sealed_out[key]
        same = sorted(sealed_out[key]) == sorted(expected)
        ok &= same
        if verbose:
            print(f"hull {key[1]} {key[0]}: outside {sealed_out[key] or 'none'}"
                  f"{'' if same else f'  MISMATCH, plan: {expected}'}; "
                  f"engine outside {engine_out[key] or 'none'}")
    return ok


def cmd_hull(args) -> None:
    queue = json.loads((Path(args.out) / "queue.json").read_text())
    ok = check_hull(queue)
    print("HULL OK" if ok else "HULL MISMATCH")
    sys.exit(0 if ok else 1)


# ------------------------------------------------------------------------------------------
# Worker
# ------------------------------------------------------------------------------------------


def _n_iter(fitted, member: str):
    if member != "lasso":
        return None
    model = fitted.named_steps["model"] if hasattr(fitted, "named_steps") else fitted
    n_iter = getattr(model, "n_iter_", None)
    return None if n_iter is None else np.asarray(n_iter).tolist()


def worker_main(conn, designs_dir: str | None, short_fit_s: float,
                cpus: list[int] | None = None) -> None:
    pin(cpus)  # rev 7.2: the laptop's worker runs on the run cores only
    from cleverly.learners import thread_limit
    from cleverly.learners._fitting import fit_learner
    from cleverly.learners.library import default_library

    libraries = {t: dict(default_library(t, random_state=0)) for t in TASKS}
    cut = max_bins()
    cache: dict = {}

    def data(spec):
        if spec["key"] not in cache:
            cache.clear()
            cache[spec["key"]] = make_design(spec, Path(designs_dir) if designs_dir else None, cut)
        return cache[spec["key"]]

    def one(template, x, y, member, k, diag=None):
        w = np.ones(len(y))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with thread_limit(k):
                r0 = own_usage()
                c0, w0 = time.process_time_ns(), time.perf_counter_ns()
                fitted = fit_learner(template, x, y, w, follow_threads=True)
                c1, w1 = time.process_time_ns(), time.perf_counter_ns()
                r1 = own_usage()
        if diag is not None:  # rev 7.0 diagnostics: user and system CPU, page faults
            diag["user_s"] += r1[0] - r0[0]
            diag["sys_s"] += r1[1] - r0[1]
            diag["minflt"] += r1[2] - r0[2]
        return (c1 - c0) / 1e9, (w1 - w0) / 1e9, fitted

    def timed(template, x, y, member, k):
        cpus, walls, total = [], [], 0.0
        diag = {"user_s": 0.0, "sys_s": 0.0, "minflt": 0}
        while True:
            cpu, wall, fitted = one(template, x, y, member, k, diag)
            cpus.append(cpu)
            walls.append(wall)
            total += wall
            if total >= short_fit_s:
                break
        n = len(cpus)
        return {"cpu_s": sum(cpus) / n, "wall_s": sum(walls) / n,
                "reps": n, "n_iter": _n_iter(fitted, member),
                "loadavg": loadavg(), "user_s": diag["user_s"] / n,
                "sys_s": diag["sys_s"] / n, "minflt": diag["minflt"] / n}

    while True:
        try:
            cmd, payload = conn.recv()
        except EOFError:  # the parent died; the restart starts a new worker
            return
        if cmd == "quit":
            conn.send(("ok", None))
            return
        try:
            if cmd == "warmup":
                for t in TASKS:
                    spec = design_spec(t, "mixed", 500, FAM[("mixed", 12)], 0.5, width=12)
                    spec["seed"] = seed_of("x138-p02c-warmup", t)
                    x, y = make_design(spec, None, cut)
                    for m, template in libraries[t].items():
                        one(template, x, y, m, 1)
                conn.send(("ok", None))
            elif cmd == "sentinel":
                member = payload["member"]
                x, y = data(payload["spec"])
                fits = [one(libraries["classification"][member], x, y, member, 1)[:2]
                        for _ in range(payload["fits"])]
                conn.send(("ok", fits))
            elif cmd == "fit":
                it = payload
                x, y = data(it["design"])
                cnt = counts4(x, cut)
                res = []
                for k in it["threads"]:
                    r = timed(libraries[it["task"]][it["member"]], x, y, it["member"], k)
                    r["threads"] = k
                    res.append(r)
                prev = float(np.mean(y)) if it["task"] == "classification" else None
                conn.send(("ok", {"counts": cnt, "rows": int(x.shape[0]),
                                  "encoded_width": int(x.shape[1]),
                                  "observed_prev": prev, "fits": res}))
            else:
                conn.send(("error", f"unknown command {cmd}"))
        except Exception as exc:  # reported to the parent, which stops
            import traceback

            conn.send(("error", f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"))


# ------------------------------------------------------------------------------------------
# Parent
# ------------------------------------------------------------------------------------------


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # a line cut by a crash
    return out


# ---- platform layer (rev 7.2) --------------------------------------------------------------
# Linux reads /proc. Windows (the laptop run, plan-a1-rev7.md section 12) uses psutil and the
# processor topology: the parent and every worker are pinned to one logical processor on each of
# four performance cores ("run cores"), and other-process CPU is read over all logical
# processors of those four cores ("watch set"), so hybrid efficiency cores and the rest of the
# machine never enter a measurement.


def _win_cores() -> list[dict]:
    """Physical cores from GetLogicalProcessorInformationEx(RelationProcessorCore): each core's
    efficiency class and logical processors (group 0 only; this laptop has one group)."""
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    size = wintypes.DWORD(0)
    k32.GetLogicalProcessorInformationEx(0, None, ctypes.byref(size))
    buf = ctypes.create_string_buffer(size.value)
    if not k32.GetLogicalProcessorInformationEx(0, buf, ctypes.byref(size)):
        raise OSError(ctypes.get_last_error(), "GetLogicalProcessorInformationEx")
    cores, off = [], 0
    while off < size.value:
        rel, rsize = ctypes.c_uint32.from_buffer(buf, off).value, \
            ctypes.c_uint32.from_buffer(buf, off + 4).value
        if rel == 0:  # PROCESSOR_RELATIONSHIP: Flags, EfficiencyClass, Reserved[20], GroupCount
            eff = ctypes.c_ubyte.from_buffer(buf, off + 9).value
            ngroups = ctypes.c_uint16.from_buffer(buf, off + 30).value
            lps = []
            for g in range(ngroups):  # GROUP_AFFINITY: KAFFINITY Mask, WORD Group, WORD[3]
                base = off + 32 + 16 * g
                mask = ctypes.c_uint64.from_buffer(buf, base).value
                group = ctypes.c_uint16.from_buffer(buf, base + 8).value
                if group != 0:
                    raise OSError("processor groups other than 0 are not supported")
                lps += [i for i in range(64) if mask >> i & 1]
            cores.append({"eff": eff, "lps": sorted(lps)})
        off += rsize
    return sorted(cores, key=lambda c: c["lps"][0])


def cpu_plan() -> dict | None:
    """Rev 7.2 (Windows only): the run cores and the watch set. Performance cores are those of
    the highest efficiency class; the first is left to the system (interrupts and deferred
    calls favour it) and the next four are used, one logical processor each."""
    if not WIN:
        return None
    cores = _win_cores()
    top = max(c["eff"] for c in cores)
    perf = [c for c in cores if c["eff"] == top]
    if len(perf) < 5:
        raise SystemExit(f"{len(perf)} performance cores; the laptop run needs 5 (one left "
                         "to the system, four to run on)")
    use = perf[1:5]
    return {"run": [c["lps"][0] for c in use], "watch": [lp for c in use for lp in c["lps"]],
            "perf_cores": len(perf), "all_cores": len(cores)}


def pin(cpus: list[int] | None) -> None:
    if cpus:
        import psutil

        psutil.Process().cpu_affinity(list(cpus))


def own_usage() -> tuple[float, float, float]:
    """This process's user CPU, system CPU and page faults (minor faults on Linux; all page
    faults on Windows, which does not split them). Diagnostics only."""
    if WIN:
        import psutil

        p = psutil.Process()
        t = p.cpu_times()
        return t.user, t.system, float(p.memory_info().num_page_faults)
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime, r.ru_stime, float(r.ru_minflt)


def loadavg() -> list[float] | None:
    return list(os.getloadavg()) if hasattr(os, "getloadavg") else None


def boot_id() -> str:
    if os.environ.get("P02C_TEST_BOOT_ID"):
        return os.environ["P02C_TEST_BOOT_ID"]
    if WIN:
        # The kernel's boot counter (review 12): psutil's boot time is the wall clock less the
        # uptime, so a clock-sync step or rounding edge could turn a same-boot restart into a
        # new boot.
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SYSTEM\CurrentControlSet\Control\Session Manager"
                                r"\Memory Management\PrefetchParameters") as key:
                return f"win-boot-{winreg.QueryValueEx(key, 'BootId')[0]}"
        except OSError as exc:
            raise SystemExit(f"cannot read the Windows BootId counter: {exc}") from exc
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        return "unknown"


def hardware() -> dict:
    """``nproc --all`` and the CPU model string(s) of /proc/cpuinfo (rev 6.4); on Windows the
    registry's processor name and, rev 7.2, the run cores and watch set."""
    if WIN:
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                models = [str(winreg.QueryValueEx(key, "ProcessorNameString")[0]).strip()]
        except OSError:
            models = []
    else:
        try:
            models = sorted({line.split(":", 1)[1].strip()
                             for line in Path("/proc/cpuinfo").read_text().splitlines()
                             if line.startswith("model name")})
        except OSError:
            models = []
    model = " | ".join(models) or "unknown"
    if os.environ.get("P02C_TEST_CPU_MODEL"):
        model = os.environ["P02C_TEST_CPU_MODEL"]
    hw = {"nproc": os.cpu_count(), "cpu_model": model}
    plan = cpu_plan()
    if plan is not None:
        hw["cpus"] = plan
    return hw


def proc_busy_s(watch: list[int] | None = None) -> float | None:
    """Busy CPU seconds of the machine (Linux) or of the watch set (Windows, rev 7.2)."""
    if WIN:
        import psutil

        per = psutil.cpu_times(percpu=True)
        # On Windows psutil's "system" is kernel time less idle. Interrupt and DPC time are
        # part of kernel time; `idle` prints them separately so the run records their size.
        return sum(per[i].user + per[i].system for i in watch or range(len(per)))
    try:
        f = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
    except OSError:
        return None
    user, nice, system, idle, iowait, irq, softirq = (int(v) for v in f[:7])
    return (user + nice + system + irq + softirq) / os.sysconf("SC_CLK_TCK")


def intr_dpc_s(watch: list[int] | None = None) -> float | None:
    """Interrupt plus DPC seconds over the watch set (Windows only; reported by ``idle``)."""
    if not WIN:
        return None
    import psutil

    per = psutil.cpu_times(percpu=True)
    return sum(per[i].interrupt + per[i].dpc for i in watch or range(len(per)))


def pid_cpu_s(pid: int) -> float:
    if WIN:
        import psutil

        try:
            t = psutil.Process(pid).cpu_times()
        except psutil.Error:
            return 0.0
        return t.user + t.system
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    except OSError:
        return 0.0
    return sum(int(v) for v in fields[11:15]) / os.sysconf("SC_CLK_TCK")


HARNESS = "plan-a1-rev7.md rev 7.2 (review 12)"  # the queue may predate it; the launch records both


def run_config(queue: dict, inject: dict | None = None) -> dict:
    """The run's configuration: rev 6.4 and rev 7.0 keys the queue lacks come from this file
    (dry or real defaults); a dry queue's ``--inject`` may override any key."""
    dry = queue["mode"] == "dry"
    base = DRY_CONFIG if dry else REAL_CONFIG
    state = SM.STATE_DRY if dry else SM.STATE_REAL
    cfg = {**{k: base[k] for k in REBOOT_KEYS}, **state, **queue["config"]}
    return {**cfg, **((inject or {}).get("config") or {})}


def item_lookup(queue: dict):
    """Item of a ledger fit id: queue ids, ``t:<id>`` top-up reruns (block 4) and fillers."""
    by_id = {it["id"]: it for blk in queue["blocks"] for it in blk}
    by_cell = {it["cell"]: it for blk in queue["blocks"] for it in blk}

    def item_of(ev_or_id):
        ev = ev_or_id if isinstance(ev_or_id, dict) else {"id": ev_or_id}
        i = ev["id"]
        if ev.get("filler"):
            return {**by_cell[ev["cell"]], "block": ev["block"], "id": i, "filler": True}
        if i.startswith("t:"):
            return {**by_id[i[2:]], "block": 4, "id": i}
        return by_id[i]
    return item_of


def repeat_cells(queue: dict) -> set[str]:
    """Cells queued in two or more blocks: light grid cells, triples and sealed-file cells."""
    seen: dict[str, int] = {}
    for blk in queue["blocks"]:
        for c in {it["cell"] for it in blk}:
            seen[c] = seen.get(c, 0) + 1
    return {c for c, n in seen.items() if n >= 2}


def filler_pool(queue: dict, cfg: dict) -> dict[str, list[dict]]:
    """Filler cells per member: light single-thread grid cells (not triples) queued in every
    block with an estimate of at most ``filler_max_est_s``, in block 1's items, sorted by cell."""
    rep = repeat_cells(queue)
    pool: dict[str, list[dict]] = {m: [] for m in MEMBERS}
    for it in queue["blocks"][0]:
        if (it["file"] == "grid" and not it["triple"] and it["threads"] == [1]
                and it["cell"] in rep and it["est_s"] <= cfg["filler_max_est_s"]):
            pool[it["member"]].append(it)
    return {m: sorted(v, key=lambda it: it["cell"]) for m, v in pool.items()}


class Run:
    def __init__(self, out: Path, inject: dict):
        self.out = out
        self.queue = json.loads((out / "queue.json").read_text())
        self.cfg = run_config(self.queue, inject)
        self.item_of = item_lookup(self.queue)
        self.repeat = repeat_cells(self.queue)
        self.pool = filler_pool(self.queue, self.cfg)
        self.inject = inject
        if inject and self.queue["mode"] != "dry":
            raise SystemExit("--inject is for dry queues only")
        for var in TEST_ENV:
            if os.environ.get(var) and self.queue["mode"] != "dry":
                raise SystemExit(f"{var} is a dry-queue test hook; unset it")
        self.boot_seq = 0
        # Rev 7.1 (review 11): inside block 4 the hard stop cuts the top-up and finalizes.
        self.in_topup = False
        self.cut = False
        self.f_grid = out / "grid.jsonl"
        self.f_sealed = out / "sealed.jsonl"
        self.f_sent = out / "sentinels.jsonl"
        self.f_prog = out / "progress.jsonl"
        self.worker = None
        self.worker_seq = 0
        self.conn = None
        self.worker_born = 0.0
        self.set_count = 0
        self.window_sets = 0
        self.fits_this_session = 0
        self.n_sealed = sum(1 for b in self.queue["blocks"] for it in b if it["file"] == "sealed")
        # Rev 7.2: on Windows the parent and workers run on the run cores; Linux unpinned.
        self.cpus = self.watch = None

    # ---- clock and files ---------------------------------------------------------------

    def clock(self) -> float:
        return self.clock0 + (time.monotonic() - self.mono0)

    def _append(self, path: Path, rec: dict) -> None:
        with path.open("a", newline="\n") as h:
            h.write(json.dumps(rec) + "\n")
            h.flush()
            os.fsync(h.fileno())

    def ledger(self, rec: dict) -> None:
        self._append(self.f_prog, rec)

    def sentinel_rec(self, rec: dict) -> None:
        self._append(self.f_sent, {**rec, "clock": round(self.clock(), 3), "t_unix": time.time(),
                                   "session": self.session, "boot_seq": self.boot_seq})

    def stop(self, reason: str):
        self.ledger({"ev": "stop", "reason": reason})
        self.write_sha()
        raise Stop(reason)

    def write_sha(self) -> None:
        digest = hashlib.sha256(self.f_sealed.read_bytes()).hexdigest() if self.f_sealed.exists() \
            else hashlib.sha256(b"").hexdigest()
        (self.out / "sealed.sha256").write_text(f"{digest}  sealed.jsonl\n", newline="\n")

    # ---- worker ------------------------------------------------------------------------

    def call(self, cmd, payload=None):
        self.conn.send((cmd, payload))
        status, value = self.conn.recv()
        if status != "ok":
            self.kill_worker()
            self.stop(f"worker error on {cmd}: {value}")
        return value

    def new_worker(self) -> None:
        self.kill_worker()
        ctx = mp.get_context("spawn")
        parent, child = ctx.Pipe()
        self.worker = ctx.Process(target=worker_main,
                                  args=(child, self.queue["designs_dir"],
                                        self.cfg["short_fit_s"], self.cpus), daemon=True)
        self.worker.start()
        self.worker_seq += 1
        self.conn = parent
        self.call("warmup")
        self.worker_born = self.clock()

    def kill_worker(self) -> None:
        if self.worker is not None:
            try:
                self.conn.send(("quit", None))
                self.conn.recv()
            except (OSError, EOFError):
                pass
            self.worker.join(timeout=30)
            if self.worker.is_alive():
                self.worker.kill()
            self.worker = None

    # ---- sentinels ---------------------------------------------------------------------

    def run_set(self, phase: str) -> dict:
        """One reading per member, each the median of 3 fits (CPU seconds)."""
        self.set_count += 1
        sid = f"{self.session}:{self.set_count}"
        readings = {}
        if phase == "window":
            self.window_sets += 1
        slow = self.inject.get("slow_window_sets", []) if phase == "window" else []
        for member in MEMBERS:
            fits = self.call("sentinel", {"member": member, "spec": sentinel_spec(member, self.cfg),
                                          "fits": self.cfg["sentinel_fits"]})
            factor = self.inject.get("slow_factor", 3.0) if self.window_sets in slow and \
                self.session == 0 else 1.0
            if phase == "settle" and self.session > 0:
                factor = self.inject.get("slow_settle_factor", 1.0)
            for i, (cpu, wall) in enumerate(fits):
                self.sentinel_rec({"type": "fit", "phase": phase, "set": sid, "member": member,
                                   "i": i, "cpu_s": cpu * factor, "wall_s": wall * factor,
                                   "pid": self.worker.pid})
            readings[member] = statistics.median(c for c, _ in fits) * factor
        rec = {"type": "set", "phase": phase, "set": sid, "readings": readings}
        if self.reference:
            rec["pass"] = self.set_pass(readings)
        self.sentinel_rec(rec)
        return rec

    def set_pass(self, readings: dict) -> bool:
        ratios = [readings[m] / self.reference[m] for m in MEMBERS]
        med, mb = self.cfg["median_band"], self.cfg["member_band"]
        return (1 / med <= statistics.median(ratios) <= med) and all(
            1 / mb <= r <= mb for r in ratios)

    def settle(self, phase: str, min_s: float, cap_s: float) -> tuple[list[dict], list[dict]]:
        """Sets until, for every member, the median of the last ``half_s`` of readings is within
        the settle band of the median of the ``half_s`` before them (3.1).

        Returns (before, last), the sets of the two halves."""
        start = self.clock()
        sets: list[tuple[float, dict]] = []
        self.new_worker()
        while True:
            if self.clock() - self.worker_born >= self.cfg["worker_replace_s"]:
                self.new_worker()
            rec = self.run_set(phase)
            now = self.clock()
            sets.append((now, rec))
            self.check_hard()
            if now - start >= min_s:
                half = self.cfg["half_s"]
                last = [r for t, r in sets if t > now - half]
                before = [r for t, r in sets if now - 2 * half < t <= now - half]
                if last and before:
                    ok = all(1 / self.cfg["settle_band"]
                             <= statistics.median(r["readings"][m] for r in last)
                             / statistics.median(r["readings"][m] for r in before)
                             <= self.cfg["settle_band"] for m in MEMBERS)
                    if ok:
                        return before, last
            if now - start >= cap_s:
                self.stop(f"{phase} did not settle by its cap ({cap_s / 3600:.2f} h)")

    def check_hard(self) -> None:
        if self.clock() < self.cfg["hard_h"] * 3600:
            return
        if self.in_topup:
            # Rev 7.1 (review 11): abandon the rest of the top-up and finalize; the excluded
            # windows stay excluded and the measurement rule decides. The open window still
            # pads and closes as usual.
            if not self.cut:
                self.cut = True
                self.ledger({"ev": "topup_cut", "clock": self.clock()})
                print(f"TOPUP CUT at clock {self.clock() / 3600:.2f} h", flush=True)
            return
        self.stop(f"run clock reached {self.cfg['hard_h']} h")

    # ---- state from the ledger -----------------------------------------------------------

    def replay(self) -> dict:
        blocks = {b + 1: [it for it in blk] for b, blk in enumerate(self.queue["blocks"])}
        blocks[4] = []
        item_of = item_lookup(self.queue)
        st = {"launched": False, "burnin_done": False, "open": None, "windows": 0,
              "closed": [], "restarts": 0, "block_end": set(), "projection": None,
              "stopped": None, "finished": False, "trimmed": set(), "fits": 0, "boot": None,
              "hw": None, "boot_seq": 0, "topup": None, "v1_block2": None, "state_final": None,
              "excluded": [], "fillers": 0, "dropped": [], "topup_cut": False}
        for ev in _jsonl(self.f_prog):
            e = ev["ev"]
            if e == "launch":
                st["launched"], st["boot"] = True, ev["boot_id"]
                st["hw"] = ev.get("hw")
            elif e == "burnin_end":
                st["burnin_done"] = True
            elif e == "restart":
                st["restarts"] = ev["n"]
                if ev.get("boot_id"):
                    st["boot"] = ev["boot_id"]
                    st["boot_seq"] = ev.get("boot_seq", st["boot_seq"])
            elif e == "window_open":
                st["open"] = {"window": ev["window"], "block": ev["block"], "fits": [],
                              "open_pass": ev["open_pass"]}
                st["windows"] = max(st["windows"], ev["window"] + 1)
            elif e == "fit" and ev.get("filler"):
                st["fillers"] += 1  # fillers are not queue items: nothing to pop or requeue
            elif e == "fit":
                head = blocks[ev["block"]][0]
                if head["id"] != ev["id"]:
                    raise SystemExit(f"ledger and queue disagree at {ev['id']} (head {head['id']})")
                blocks[ev["block"]].pop(0)
                st["open"]["fits"].append(ev["id"])
                st["fits"] += 1
            elif e == "window_close":
                fits = st["open"]["fits"] if st["open"] else []
                st["closed"].append(ev["status"])
                if ev["status"] != "pass":
                    self.requeue(blocks, ev["block"], ev["window"], [item_of(i) for i in fits])
                st["open"] = None
            elif e == "block_end":
                st["block_end"].add(ev["block"])
            elif e == "projection":
                st["projection"] = ev
            elif e == "trim":
                st["trimmed"].update(ev["cells"])
                blocks[3] = [it for it in blocks[3] if it["cell"] not in ev["cells"]]
            elif e == "v1_block2":
                st["v1_block2"] = ev
            elif e == "state_exclude":
                st["excluded"] = ev["windows"]
            elif e == "topup":
                st["topup"] = ev
                blocks[4] = [item_of("t:" + i) for i in ev["ids"]]
            elif e == "topup_cut":
                st["topup_cut"] = True
            elif e == "state_final":
                st["state_final"] = ev
            elif e == "drop":
                st["dropped"] = ev["cells"]
            elif e == "stop":
                st["stopped"] = ev["reason"]
            elif e == "finish":
                st["finished"] = True
        if st["topup_cut"]:
            blocks[4] = []  # crash closes after the cut requeue nothing into the top-up
        st["blocks"] = blocks
        return st

    @staticmethod
    def requeue(blocks, block, window, fits) -> None:
        rng = stream("x138-p02c-requeue", block, window)
        if not blocks[block]:
            blocks[block] = [fits[int(i)] for i in rng.permutation(len(fits))]
            return
        for it in fits:
            blocks[block].insert(int(rng.integers(0, len(blocks[block]) + 1)), it)

    # ---- the run -----------------------------------------------------------------------

    def main(self) -> None:
        for var in THREAD_VARS:
            if os.environ.get(var):
                raise SystemExit(f"{var} is set; p02c runs with thread_limit only (3.1). Unset it.")
        if not check_hull(self.queue, verbose=False):
            check_hull(self.queue)
            raise SystemExit("hull list differs from the plan's: stopping before the burn-in")
        if self.queue["mode"] == "real":
            for name, sha in self.queue["engine_sha256"].items():
                f = Path(self.queue["designs_dir"]) / f"{name}.npz"
                if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
                    raise SystemExit(f"engine design {name} differs from queue.json")
        hw_now = hardware()
        if "cpus" in hw_now:
            self.cpus, self.watch = hw_now["cpus"]["run"], hw_now["cpus"]["watch"]
            pin(self.cpus)
            print(f"PINNED to logical processors {self.cpus}; watching {self.watch}", flush=True)
        st = self.replay()
        self.sealed_done = sum(1 for ev in _jsonl(self.f_prog)
                               if ev["ev"] == "fit" and self.item_of(ev)["file"] == "sealed")
        if st["stopped"]:
            raise SystemExit(f"this attempt stopped ({st['stopped']}); archive it and start a "
                             "fresh attempt from the same queue.json")
        if st["finished"]:
            print("RUN COMPLETE (already)")
            return
        sents = _jsonl(self.f_sent)
        self.reference = next((r["reference"] for r in sents if r.get("type") == "reference"),
                              None)
        self.mono0 = time.monotonic()
        self.new_boot = False
        self.long_settle = False
        if not st["launched"]:
            self.session = 0
            self.clock0 = 0.0
            self.ledger({"ev": "launch", "boot_id": boot_id(), "hw": hardware(),
                         "plan": self.queue["plan"], "harness": HARNESS,
                         "mode": self.queue["mode"],
                         "rev64_config": {k: self.cfg[k] for k in REBOOT_KEYS},
                         "rev70_config": {k: self.cfg[k] for k in SM.STATE_KEYS},
                         "config": self.cfg})
        else:
            self.session = st["restarts"] + 1
            last = max(p.stat().st_mtime for p in (self.f_prog, self.f_sent, self.f_grid,
                                                    self.f_sealed) if p.exists())
            stamped = [r for r in sents if "clock" in r]
            self.clock0 = (stamped[-1]["clock"] + max(0.0, last - stamped[-1]["t_unix"])
                           if stamped else 0.0)
            gap = time.time() - last
            n = st["restarts"] + 1
            now_boot, hw = boot_id(), hardware()
            self.new_boot = now_boot != st["boot"]
            self.boot_seq = st["boot_seq"] + (1 if self.new_boot else 0)
            # A boot after the launch's keeps the long settling until one settling on it has
            # completed, so a new-boot restart that dies mid-settle is not followed by a short
            # one on the same boot (review 9).
            self.long_settle = self.boot_seq > 0 and not any(
                r.get("type") == "settle_span" and r.get("boot_seq") == self.boot_seq
                for r in sents)
            # Stamp the resumed clock before any other write: otherwise a session that dies
            # before its first sentinel leaves the restart line's mtime as the latest stamp, and
            # the next restart would count the downtime before it (review 9).
            self.sentinel_rec({"type": "session_start", "new_boot": self.new_boot})
            self.ledger({"ev": "restart", "n": n, "boot_id": now_boot, "new_boot": self.new_boot,
                         "boot_seq": self.boot_seq, "hw": hw})
            if n > self.cfg["max_restarts"]:
                self.stop(f"a third restart would be needed (restart {n})")
            # Rev 6.4: a new boot is a crash restart on (possibly) another host. The hardware
            # must match the launch's; the longer settling and the comparison with the original
            # reference (drive) decide whether the machine state matches.
            if st["hw"] is None:
                self.stop("the launch recorded no hardware (pre-6.4 ledger); start a fresh attempt")
            if hw["nproc"] != st["hw"]["nproc"]:
                self.stop(f"restart with nproc {hw['nproc']}, launch had {st['hw']['nproc']}")
            if hw.get("cpus") != st["hw"].get("cpus"):
                self.stop(f"restart with cores {hw.get('cpus')}, launch had "
                          f"{st['hw'].get('cpus')}")
            if hw["cpu_model"] != st["hw"]["cpu_model"]:
                self.stop(f"restart on CPU model {hw['cpu_model']!r}, launch had "
                          f"{st['hw']['cpu_model']!r}")
            limit = self.cfg["reboot_gap_s"] if self.new_boot else self.cfg["restart_gap_s"]
            if gap > limit:
                self.stop(f"{'new-boot' if self.new_boot else 'same-boot'} restart "
                          f"{gap / 3600:.2f} h after the ledger's last line (limit "
                          f"{limit / 3600:.0f} h)")
            if st["open"] is not None:
                o = st["open"]
                self.ledger({"ev": "window_close", "window": o["window"], "block": o["block"],
                             "status": "crash"})
                st = self.replay()
            print(f"RESTART {n}: clock {self.clock0 / 3600:.2f} h, gap {gap / 60:.1f} min, "
                  f"{'new boot ' + str(self.boot_seq) if self.new_boot else 'same boot'}",
                  flush=True)
        try:
            self.drive(st)
        finally:
            self.kill_worker()

    def drive(self, st: dict) -> None:
        cfg = self.cfg
        if st["topup_cut"]:
            # Rev 7.1: after a top-up cut only the finalize remains; it needs no settling.
            self.cut = True
            if 4 not in st["block_end"]:
                self.ledger({"ev": "block_end", "block": 4})
            if st["state_final"] is None:
                self.finalize()
            self.ledger({"ev": "finish"})
            self.write_sha()
            print("RUN COMPLETE", flush=True)
            return
        self.in_topup = st["topup"] is not None and 4 not in st["block_end"]
        if not st["burnin_done"]:
            print("BURN-IN", flush=True)
            self.reference = None
            before, last = self.settle("burnin", cfg["burnin_min_s"], cfg["burnin_cap_s"])
            sets = before + last
            self.reference = {m: statistics.median(r["readings"][m] for r in sets)
                              for m in MEMBERS}
            self.sentinel_rec({"type": "reference", "reference": self.reference})
            self.ledger({"ev": "burnin_end"})
            # The burn-in's last set opens the first window, judged against the new reference.
            open_pass = self.set_pass(last[-1]["readings"])
            print("BURN-IN END", flush=True)
        else:
            if self.reference is None:
                self.stop("no reference recorded")
            # Rev 6.4: a new boot settles as long as a burn-in (D2's slow first hour), capped at
            # 2 h; the reference stays the launch's burn-in reference.
            lo, hi = ((cfg["reboot_settle_min_s"], cfg["reboot_settle_cap_s"]) if self.long_settle
                      else (cfg["settle_min_s"], cfg["settle_cap_s"]))
            print("SETTLING" + (" (new boot)" if self.long_settle else ""), flush=True)
            t_settle = self.clock()
            _, last = self.settle("settle", lo, hi)
            recent = {m: statistics.median(r["readings"][m] for r in last) for m in MEMBERS}
            self.sentinel_rec({"type": "settle_compare", "new_boot": self.new_boot,
                               "long_settle": self.long_settle,
                               "ratios": {m: recent[m] / self.reference[m] for m in MEMBERS}})
            if not self.set_pass(recent):
                self.stop(("new-boot" if self.new_boot else "restart")
                          + " settling failed its comparison with the original reference")
            opener = self.run_set("settle")
            open_pass = opener["pass"]
            # The settling span is not block work: the projection does not scale it (3.4).
            self.sentinel_rec({"type": "settle_span", "start": t_settle, "end": self.clock()})
            print("RESUME", flush=True)
        self.window_start = None
        self.last_set_end = self.clock()
        closed = list(st["closed"])
        window = st["windows"]
        blocks = st["blocks"]
        block1_start = next((r["clock"] for r in _jsonl(self.f_sent)
                             if r.get("type") == "block_start" and r["block"] == 1), None)
        for b in (1, 2, 3, 4):
            if b == 4 and st["topup"] is None:
                self.topup(blocks)
            if b in st["block_end"]:
                if b == 1 and st["projection"] is None:
                    self.project(blocks, block1_start)  # crashed between block end and projection
                if b == 2 and st["v1_block2"] is None:
                    self.check_v1()
                continue
            if b == 4:
                self.in_topup = True
            if b == 1 and block1_start is None:
                block1_start = self.clock()
                self.sentinel_rec({"type": "block_start", "block": 1})
            while blocks[b]:
                if self.cut and self.window_start is None:
                    blocks[b].clear()
                    break
                if self.window_start is None:
                    # The set that opens this window ran in a fresh worker (close_window, or
                    # the burn-in or settling worker, which ran only sets); that worker runs
                    # this window's fits (3.1, rev 6.3).
                    if self.worker is None:
                        self.new_worker()
                    self.ledger({"ev": "window_open", "window": window, "block": b,
                                 "open_pass": open_pass})
                    cur = {"window": window, "block": b, "fits": [], "open_pass": open_pass}
                    window += 1
                    self.window_start = (self.clock(), proc_busy_s(self.watch),
                                         pid_cpu_s(self.worker.pid), self._own_cpu())
                it = blocks[b].pop(0)
                self.run_fit(it, cur)
                cur["fits"].append(it)
                self.check_hard()
                if (self.clock() - self.last_set_end >= cfg["window_s"] or not blocks[b]
                        or self.cut):
                    self.pad(cur)
                    open_pass = self.close_window(cur, blocks, closed)
            self.ledger({"ev": "block_end", "block": b})
            print(f"BLOCK {b} END at clock {self.clock() / 3600:.2f} h", flush=True)
            if b == 1:
                self.project(blocks, block1_start)
            if b == 2:
                self.check_v1()
        self.in_topup = False
        if st["state_final"] is None:
            self.finalize()
        self.ledger({"ev": "finish"})
        self.write_sha()
        print("RUN COMPLETE", flush=True)

    def _own_cpu(self) -> float:
        t = os.times()
        return t.user + t.system

    def run_fit(self, it: dict, cur: dict) -> None:
        crash_at = self.inject.get("crash_after_fits")
        res = self.call("fit", it)
        base = {"id": it["id"], "cell": it["cell"], "block": it["block"],
                "filler": bool(it.get("filler")),
                "window": cur["window"], "session": self.session, "boot_seq": self.boot_seq,
                "clock": round(self.clock(), 1),
                "pid": self.worker.pid, "worker_seq": self.worker_seq, "kind": it["kind"],
                "task": it["task"], "member": it["member"], "design": it["design"]["key"],
                "counts": res["counts"], "rows": res["rows"],
                "encoded_width": res["encoded_width"], "observed_prev": res["observed_prev"]}
        path = self.f_sealed if it["file"] == "sealed" else self.f_grid
        factor = float(self.inject.get("window_factor", {}).get(str(cur["window"]), 1.0))
        noise = float(self.inject.get("window_noise", {}).get(str(cur["window"]), 0.0))
        for f in res["fits"]:
            if factor != 1.0 or noise:  # dry injection only: a slow or noisy window
                z = stream("x138-p02c-smoke-noise", it["id"], f["threads"]).standard_normal()
                g = factor * math.exp(noise * z)
                f = {**f, "cpu_s": f["cpu_s"] * g, "wall_s": f["wall_s"] * g}
            self._append(path, {**base, **f})
        ev = {"ev": "fit", "id": it["id"], "block": it["block"], "window": cur["window"]}
        if it.get("filler"):
            ev.update({"filler": True, "cell": it["cell"]})
        self.ledger(ev)
        self.fits_this_session += 1
        if it.get("filler"):
            print(f"filler {it['cell']} cpu {res['fits'][0]['cpu_s']:.3f}", flush=True)
        elif it["file"] == "sealed":
            self.sealed_done += 1
            print(f"sealed fit done ({self.sealed_done} run, {self.n_sealed} queued); timing not "
                  "shown", flush=True)
        else:
            f0 = res["fits"][0]
            print(f"grid {it['id']} cpu {f0['cpu_s']:.3f}" + (
                " (triple)" if it["triple"] else ""), flush=True)
        if crash_at and self.session == 0 and self.fits_this_session >= crash_at:
            print("INJECTED CRASH", flush=True)
            os._exit(3)

    def close_window(self, cur: dict, blocks: dict, closed: list) -> bool:
        # The closing set runs in a fresh worker, never in the worker that ran the window's
        # fits (3.1, rev 6.3); the fresh worker then runs the next window. Other-process CPU
        # subtracts the old worker's share, the whole of the new worker and the parent.
        t0, busy0, w0, own0 = self.window_start
        old_delta = pid_cpu_s(self.worker.pid) - w0
        self.new_worker()
        rec = self.run_set("window")
        wall = self.clock() - t0
        busy1 = proc_busy_s(self.watch)
        new_cpu = pid_cpu_s(self.worker.pid)
        other = None
        if busy0 is not None and busy1 is not None and wall > 0:
            other = ((busy1 - busy0) - old_delta - new_cpu
                     - (self._own_cpu() - own0)) / wall
        self.sentinel_rec({"type": "window_cpu", "window": cur["window"],
                           "other_cpu_frac": other})
        noisy = other is not None and other > self.cfg["other_cpu"]
        # Rev 7.0: the sets' verdict is recorded, not acted on; only other-process CPU discards.
        set_flag = bool(cur["open_pass"] and rec["pass"])
        status = "discarded" if noisy else "pass"
        self.ledger({"ev": "window_close", "window": cur["window"], "block": cur["block"],
                     "status": status, "set_flag": set_flag})
        if status != "pass":
            self.requeue(blocks, cur["block"], cur["window"],
                         [it for it in cur["fits"] if not it.get("filler")])
        closed.append(status)
        print(f"WINDOW {cur['window']} {status} ({len(cur['fits'])} fits, set flag "
              f"{'pass' if set_flag else 'FAIL'})", flush=True)
        self.window_start = None
        self.state_check()
        self.last_set_end = self.clock()
        self.check_hard()
        return rec["pass"]

    # ---- rev 7.0: state model, filler, V1, top-up, final state ---------------------------

    def grid_records(self) -> list[dict]:
        return _jsonl(self.f_grid)

    def pass_windows(self) -> set[int]:
        return {w for w, s in SM.window_status(_jsonl(self.f_prog)).items() if s == "pass"}

    def state_check(self) -> None:
        """R10-M2: the 25% stop over estimable and discarded windows (8 or more), counting an
        excluded window only when its exclusion is certain. Crash and not-estimable windows do
        not count."""
        status = SM.window_status(_jsonl(self.f_prog))
        passing = {w for w, s in status.items() if s == "pass"}
        discarded = sorted(w for w, s in status.items() if s == "discarded")
        state = SM.fit_state(self.grid_records(), passing, self.cfg)
        c = SM.classify(state, self.cfg, sorted(passing))
        den = len(c["estimable"]) + len(discarded)
        num = len(c["counted_excluded"]) + len(discarded)
        self.ledger({"ev": "state_check", "estimable": len(c["estimable"]),
                     "excluded": c["excluded"], "counted_excluded": c["counted_excluded"],
                     "discarded": len(discarded), "not_estimable": len(c["not_estimable"])})
        print(f"STATE estimable {len(c['estimable'])}, excluded {c['excluded']} (counted "
              f"{c['counted_excluded']}), discarded {len(discarded)}, not estimable "
              f"{len(c['not_estimable'])}", flush=True)
        if den >= self.cfg["discard_from"] and num / den > self.cfg["discard_frac"]:
            self.stop(f"{num} of {den} estimable or discarded windows excluded with certainty "
                      f"or discarded (limit {self.cfg['discard_frac']:.0%})")

    def pad(self, cur: dict) -> None:
        """R10-M3: before its closing set, pad a window to ``filler_target`` repeatable fits per
        member with filler fits from ``x138-p02c-filler`` (window, member)."""
        target = self.cfg["filler_target"]
        have = {m: 0 for m in MEMBERS}
        for it in cur["fits"]:
            if it["file"] == "grid" and 1 in it["threads"] and it["cell"] in self.repeat:
                have[it["member"]] += 1
        for m in MEMBERS:
            need = target - have[m]
            pool = self.pool[m]
            if need <= 0 or not pool:
                continue
            rng = stream("x138-p02c-filler", cur["window"], m)
            for idx in rng.choice(len(pool), size=min(need, len(pool)), replace=False):
                it = {**pool[int(idx)], "block": cur["block"], "filler": True,
                      "id": f"f{cur['window']}:{pool[int(idx)]['cell']}"}
                self.run_fit(it, cur)
                cur["fits"].append(it)
                self.check_hard()

    def retained_now(self, state: dict, windows) -> list[int]:
        return [w for w in sorted(windows)
                if w in state["table"] and SM.in_band(state["table"][w], self.cfg)]

    def check_v1(self) -> None:
        """R10-m10: V1 on the data at the end of block 2, over the pass windows the state is
        fitted on (as at the freeze); a failure there stops the attempt."""
        records, passing = self.grid_records(), self.pass_windows()
        res = SM.v1(records, passing, self.cfg)
        self.ledger({"ev": "v1_block2", "pass": res["pass"], "evaluable": res["evaluable"],
                     "strata": [d["strata"] for d in res["directions"]],
                     "rms": [d["rms"] for d in res["directions"]],
                     "max_abs": [d["max_abs"] for d in res["directions"]]})
        verdict = ("PASS" if res["pass"] else "FAIL" if res["evaluable"] else
                   "not evaluable (no stratum in a direction): checked again at the freeze")
        print(f"V1 at block 2 end: {verdict} (strata "
              f"{[d['strata'] for d in res['directions']]}, rms "
              f"{[d['rms'] for d in res['directions']]})", flush=True)
        if res["evaluable"] and not res["pass"]:
            self.stop("V1 failed at the end of block 2: one state per (window, member) does not "
                      "describe the held-out repeats")

    def topup(self, blocks: dict) -> None:
        """Rev 7.0 3.4: exclude out-of-band and not-estimable windows and rerun their fits once,
        as block 4, in an order from ``x138-p02c-requeue`` ("topup", 1)."""
        progress = _jsonl(self.f_prog)
        passing = {w for w, s in SM.window_status(progress).items() if s == "pass"}
        state = SM.fit_state(self.grid_records(), passing, self.cfg)
        c = SM.classify(state, self.cfg, sorted(passing))
        reasons = {**{str(w): "band" for w in c["excluded"]},
                   **{str(w): "not estimable" for w in c["not_estimable"]}}
        excluded = sorted(int(w) for w in reasons)
        self.ledger({"ev": "state_exclude", "windows": excluded, "reasons": reasons})
        ids = [ev["id"] for ev in progress if ev.get("ev") == "fit" and not ev.get("filler")
               and ev["window"] in excluded]
        order = stream("x138-p02c-requeue", "topup", 1).permutation(len(ids))
        ids = [ids[int(i)] for i in order]
        self.ledger({"ev": "topup", "ids": ids})
        blocks[4] = [self.item_of("t:" + i) for i in ids]
        print(f"TOP-UP: windows {excluded} excluded ({reasons}); {len(ids)} fits rerun as "
              "block 4", flush=True)

    def finalize(self) -> None:
        """The last state fit: retained windows, connectivity, the measurement rule."""
        progress = _jsonl(self.f_prog)
        passing = {w for w, s in SM.window_status(progress).items() if s == "pass"}
        pre = [w for ev in progress if ev.get("ev") == "state_exclude" for w in ev["windows"]]
        cand = sorted(passing - set(pre))
        state = SM.fit_state(self.grid_records(), passing, self.cfg)
        lost = [w for w in cand if w in state["disconnected"]]
        if lost:
            self.stop(f"windows {lost} are not connected to the others through shared cells")
        retained = self.retained_now(state, cand)
        state = SM.reanchor(state, retained)
        final_excl = {str(w): ("band" if w in state["table"] else "not estimable")
                      for w in cand if w not in retained}
        self.ledger({"ev": "state_final", "retained": retained, "excluded": final_excl,
                     "table_sha256": SM.table_sha256({w: state["table"][w] for w in retained})})
        trimmed = {c for ev in progress if ev.get("ev") == "trim" for c in ev["cells"]}
        got: dict[str, int] = {}
        for ev in progress:
            if ev.get("ev") == "fit" and not ev.get("filler") and ev["window"] in retained:
                c = self.item_of(ev)["cell"]
                got[c] = got.get(c, 0) + 1
        cells = {it["cell"]: it for blk in self.queue["blocks"] for it in blk
                 if it["cell"] not in trimmed}
        short_sealed, dropped = [], []
        for c, it in sorted(cells.items()):
            need = 2 if c in self.repeat else 1
            if got.get(c, 0) >= need:
                continue
            (short_sealed if it["file"] == "sealed" else dropped).append(c)
        if short_sealed:
            self.stop(f"{len(short_sealed)} sealed-file cell(s) have fewer than 2 retained "
                      "measurements; no sealed design is dropped (rev 7.0 3.4)")
        if dropped:
            self.ledger({"ev": "drop", "cells": dropped})
            sealed_out, _ = hull_lists(self.queue, trimmed | set(dropped))
            self.ledger({"ev": "hull_after_drop",
                         "outside": {f"{m}|{t}": v for (t, m), v in sealed_out.items()}})
        print(f"FINAL STATE: retained {len(retained)} windows, excluded {final_excl or 'none'} "
              f"(after top-up; state_exclude before it {sorted(set(pre)) or 'none'}); "
              f"dropped grid cells {len(dropped)}", flush=True)

    def project(self, blocks: dict, start: float | None) -> None:
        q = self.queue["blocks"]
        est_b1 = sum(it["est_s"] for it in q[0])
        start = start if start is not None else 0.0
        # Rev 6.4: restart settling inside block 1 counts in the run clock but is not scaled.
        settling = sum(r["end"] - r["start"] for r in _jsonl(self.f_sent)
                       if r.get("type") == "settle_span" and r["start"] >= start)
        wall_b1 = self.clock() - start - settling
        trims = self.queue["trim_items"]
        trimmed: list[str] = []

        def value():
            rem = sum(it["est_s"] for blk in q[1:] for it in blk if it["cell"] not in trimmed)
            # R10-m10: the top-up reserve is part of the single projection.
            return (self.clock() + wall_b1 * rem / est_b1) / 3600 + self.cfg["topup_reserve_h"]

        if self.inject.get("projection_add_h"):
            base = value

            def value():  # noqa: F811 -- dry injection only
                return base() + self.inject["projection_add_h"]

        proj = value()
        self.ledger({"ev": "projection", "hours": round(proj, 3),
                     "topup_reserve_h": self.cfg["topup_reserve_h"]})
        print(f"PROJECTION {proj:.2f} h", flush=True)
        for group in trims:
            if proj <= self.cfg["projection_h"]:
                break
            trimmed.extend(group)
            blocks[3] = [it for it in blocks[3] if it["cell"] not in group]
            self.ledger({"ev": "trim", "cells": group})
            proj = value()
            self.ledger({"ev": "projection", "hours": round(proj, 3), "after_trim": True})
            print(f"TRIM {len(group)} cell(s); PROJECTION {proj:.2f} h", flush=True)
            sealed_out, _ = hull_lists(self.queue, set(trimmed))
            self.ledger({"ev": "hull_after_trim",
                         "outside": {f"{m}|{t}": v for (t, m), v in sealed_out.items()}})
        if proj > self.cfg["projection_h"]:
            self.stop(f"projection {proj:.2f} h exceeds {self.cfg['projection_h']} h after "
                      "trimming")


def cmd_run(args) -> None:
    out = Path(args.out)
    inject = json.loads(args.inject) if args.inject else {}
    try:
        Run(out, inject).main()
    except Stop as exc:
        print(f"STOP: {exc}", flush=True)
        sys.exit(2)


def cmd_status(args) -> None:
    out = Path(args.out)
    run = Run.__new__(Run)
    run.out = out
    run.queue = json.loads((out / "queue.json").read_text())
    run.f_prog = out / "progress.jsonl"
    st = run.replay()
    left = {b: len(v) for b, v in st["blocks"].items()}
    print(json.dumps({"fits": st["fits"], "left_per_block": left, "windows": st["closed"].count(
        "pass"), "discarded": st["closed"].count("discarded"), "crash": st["closed"].count(
        "crash"), "restarts": st["restarts"], "boots": st["boot_seq"] + 1,
        "blocks_done": sorted(st["block_end"]),
        "projection": st["projection"] and st["projection"]["hours"],
        "fillers": st["fillers"], "state_exclude": st["excluded"],
        "topup_fits": None if st["topup"] is None else len(st["topup"]["ids"]),
        "topup_cut": st["topup_cut"],
        "v1_block2": st["v1_block2"] and st["v1_block2"]["pass"],
        "retained": st["state_final"] and len(st["state_final"]["retained"]),
        "dropped": len(st["dropped"]), "stopped": st["stopped"], "finished": st["finished"]}))


def cmd_archive(args) -> None:
    out = Path(args.out)
    i = args.attempt or 1
    while args.attempt is None and (out.parent / f"p02c-attempt-{i}").exists():
        i += 1
    dest = out.parent / f"p02c-attempt-{i}"
    if dest.exists():
        raise SystemExit(f"{dest} exists; choose another --attempt")
    dest.mkdir()
    sealed = out / "sealed.jsonl"
    digest = hashlib.sha256(sealed.read_bytes() if sealed.exists() else b"").hexdigest()
    for name in ("grid.jsonl", "sealed.jsonl", "sentinels.jsonl", "progress.jsonl",
                 "sealed.sha256"):
        if (out / name).exists():
            shutil.move(str(out / name), dest / name)
    (dest / "sealed.sha256").write_text(f"{digest}  sealed.jsonl\n", newline="\n")
    print(f"archived to {dest}; queue.json and heavy.json stay for the next attempt")


# ------------------------------------------------------------------------------------------
# Engine designs (3.3): p09 reseeded, plus two new designs
# ------------------------------------------------------------------------------------------


def cmd_designs(args) -> None:
    import types

    # p09 imports p02b only for ``class_counts`` in its own ``main``; p02b imports cleverly
    # names that the pinned commit no longer has, so stand in a module (not used here).
    sys.modules.setdefault("p02b_calibrate", types.SimpleNamespace(class_counts=None))
    import p09_engine_designs as p09  # sets OMP_NUM_THREADS for its own process only
    import witness_data as wd
    from harness import data as datamod
    from harness.data import Truth, expit

    out = Path(args.designs)
    out.mkdir(parents=True, exist_ok=True)
    rng = stream("x138-p02c-p09")
    seeds = {name: int(rng.integers(1, 2**31 - 1)) for name in ("ipsi", "ate", "rare_survival",
                                                               "ate_binary")}

    def ate(seed: int, n: int, binary: bool):
        def build():
            p = 60
            r = np.random.default_rng(seed)
            x = np.empty((n, p))
            x[:, 0] = r.standard_normal(n)
            for j in range(1, p):
                x[:, j] = 0.3 * x[:, j - 1] + math.sqrt(1 - 0.09) * r.standard_normal(n)
            a = (r.random(n) < expit(0.4 * (x[:, 0] - x[:, 1] + x[:, 2]))).astype(np.int8)
            s = x[:, :8] @ np.linspace(0.6, -0.4, 8) + 0.3 * x[:, 0] * x[:, 1]
            y = ((r.random(n) < expit(s + a - 0.5)).astype(float) if binary
                 else s + a + r.standard_normal(n))
            import pandas as pd

            names = [f"x{j + 1:03d}" for j in range(p)]
            frame = pd.DataFrame(x, columns=names)
            frame["A"] = a
            frame["Y"] = y
            truth = Truth(law={"family": "x138_p02c_ate", "n": n, "p": p, "seed": seed,
                               "binary": binary}, values={"ate": 0.0}, mc_se={"ate": 0.0},
                          design={"outcome": "Y", "treatment": "A", "adjustment": names})
            return frame, truth
        return build

    wd.WITNESSES["c_ipsi"] = {**wd.WITNESSES["ipsi"], "data": lambda: datamod.make(
        "longitudinal", n=10_000, p=20, nodes=3, categorical="codes", n_truth=20_000,
        seed=seeds["ipsi"])}
    wd.WITNESSES["c_ate"] = {**wd.WITNESSES["ate"], "data": ate(seeds["ate"], 5_000, False)}
    wd.WITNESSES["c_rare_survival"] = {**wd.WITNESSES["rare_survival"],
                                       "data": lambda: wd._survival(-5.2, seeds["rare_survival"])}
    # q_bounds="law" does not apply to a binary outcome, so the binary ATE runs without it.
    wd.WITNESSES["c_ate_binary"] = {**wd.WITNESSES["ate"], "options": {},
                                    "data": ate(seeds["ate_binary"], 20_000, True)}
    picked = {}
    caps = p09.capture("c_ipsi")
    picked.update(p09.select("ipsi", caps))
    cens = [c for c in caps if c["task"] == "classification" and c["y"].mean() > 0.9]
    picked["longitudinal_censoring"] = max(cens, key=lambda c: c["x"].shape[1])
    picked.update(p09.select("rare_survival", p09.capture("c_rare_survival")))
    picked.update(p09.select("ate", p09.capture("c_ate")))
    caps = p09.capture("c_ate_binary")
    outcome = [c for c in caps if c["task"] == "classification"]
    picked["ate_binary_outcome_20k"] = max(outcome, key=lambda c: c["x"].shape[1])
    cut = max_bins()
    for label in ENGINE:
        c = picked[label]
        np.savez_compressed(out / f"{label}.npz", x=c["x"], y=c["y"], task=np.array(c["task"]),
                            name=np.array(label))
        print(label, c["task"], c["x"].shape, "counts4", counts4(c["x"], cut), flush=True)
    (out / "seeds.json").write_text(json.dumps({"stream": "x138-p02c-p09", **seeds}, indent=1)
                                    + "\n")


def cmd_idle(args) -> None:
    """Rev 7.2 pre-flight (plan section 12): with nothing of ours running, read other-process
    CPU over the watch set once a minute for ``--minutes`` and pass only if every minute is
    within the run's other-CPU limit. Also prints the core plan and the CPU clock's step."""
    hw = hardware()
    print(json.dumps(hw, indent=1), flush=True)
    watch = hw["cpus"]["watch"] if "cpus" in hw else None
    if watch:
        pin(hw["cpus"]["run"])
    # The smallest nonzero step of the process CPU clock (Windows counts in scheduler ticks).
    steps, last, t_end = [], time.process_time_ns(), time.perf_counter() + 2.0
    while time.perf_counter() < t_end and len(steps) < 50:
        now = time.process_time_ns()
        if now != last:
            steps.append(now - last)
            last = now
    step_ms = statistics.median(steps) / 1e6 if steps else None
    print(f"process CPU clock step: {step_ms} ms", flush=True)
    limit = REAL_CONFIG["other_cpu"]
    worst = 0.0
    for minute in range(args.minutes):
        b0, o0, t0 = proc_busy_s(watch), sum(os.times()[:2]), time.monotonic()
        i0 = intr_dpc_s(watch)
        time.sleep(60)
        b1, o1, t1 = proc_busy_s(watch), sum(os.times()[:2]), time.monotonic()
        i1 = intr_dpc_s(watch)
        other = ((b1 - b0) - (o1 - o0)) / (t1 - t0)
        worst = max(worst, other)
        extra = "" if i0 is None else f"; interrupt+DPC {(i1 - i0) / (t1 - t0):.3f} CPUs"
        print(f"minute {minute + 1}: other-process CPU {other:.3f} CPUs (limit {limit}){extra}",
              flush=True)
    verdict = "PASS" if worst <= limit else "FAIL"
    print(f"IDLE {verdict}: worst minute {worst:.3f} CPUs, limit {limit}", flush=True)
    sys.exit(0 if verdict == "PASS" else 1)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("designs")
    p.add_argument("--designs", required=True)
    p = sub.add_parser("queue")
    p.add_argument("--designs", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--dry", action="store_true")
    for name in ("hull", "status"):
        sub.add_parser(name).add_argument("--out", required=True)
    p = sub.add_parser("archive")
    p.add_argument("--out", required=True)
    p.add_argument("--attempt", type=int, help="attempt number of the folder; default the first "
                   "free one (attempt 1's records are on claude/x138-calibrate-c, so pass 2 there)")
    p = sub.add_parser("idle")
    p.add_argument("--minutes", type=int, default=15)
    p = sub.add_parser("run")
    p.add_argument("--out", required=True)
    p.add_argument("--inject", help="dry queues only: JSON with crash_after_fits, "
                   "slow_window_sets, slow_factor, slow_settle_factor, projection_add_h, "
                   "window_factor {window: factor}, window_noise {window: log sd}, config {key: "
                   "value}")
    args = parser.parse_args()
    sys.path.insert(0, str(PROBES.parents[2] / "external-review" / "library-audit-2026-12-06"))
    {"designs": cmd_designs, "queue": cmd_queue, "hull": cmd_hull, "run": cmd_run,
     "status": cmd_status, "archive": cmd_archive, "idle": cmd_idle}[args.cmd](args)


if __name__ == "__main__":
    main()
