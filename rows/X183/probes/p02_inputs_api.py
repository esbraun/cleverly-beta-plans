"""X183 p02: C3 input edge cases, C4 errors, C7 API consistency and global state, for every make_* generator.

Run: OMP_NUM_THREADS=1 python p02_inputs_api.py > out/p02_inputs_api.txt  (cleverly-tmle 828bb2c7)
"""
from __future__ import annotations

import inspect
import random
import warnings

import numpy as np
import pandas as pd

import cleverly.datasets as d

GENS = sorted(k for k in dir(d) if k.startswith("make_")) + ["navigation_data"]
SIZE_ARG = {"make_team_readmission": "n_teams", "make_biased_sample": "n_population"}


def call(name, size, **kw):
    f = getattr(d, name)
    arg = SIZE_ARG.get(name, "n")
    if name == "make_team_readmission":
        kw.setdefault("team_size", 5)
    return f(**{arg: size}, **kw)


def outcome(fn):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = fn()
        return "ok", r, [str(x.message)[:80] for x in w]
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {str(e)[:110]}", None, []


def frame_rows(r):
    f = r[0]
    return len(f)


def truth_equal(a, b, skip_sample=True):
    if isinstance(a, pd.DataFrame):
        return a.equals(b)
    ka = {k for k in a if not (skip_sample and k.startswith("sample_"))}
    kb = {k for k in b if not (skip_sample and k.startswith("sample_"))}
    if ka != kb:
        return False
    return all(np.allclose(a[k], b[k], equal_nan=True) for k in ka)


print("== C3/C4: sizes 0, 1, 2, -1, 2.5, '10', True ==")
for g in GENS:
    row = []
    for size in (0, 1, 2, -1, 2.5, "10", True):
        st, r, w = outcome(lambda: call(g, size, seed=1))
        if st == "ok":
            st = f"ok rows={frame_rows(r)}"
        row.append(f"{size!r}->{st}")
    print(g, " | ".join(row))

print("\n== C3: seed handling (None, Generator, negative, numpy int, float) ==")
for g in GENS:
    res = []
    for seed in (None, np.random.default_rng(3), -1, np.int64(5), 1.5, "a"):
        st, r, _ = outcome(lambda: call(g, 50 if g != "make_team_readmission" else 10, seed=seed))
        res.append(f"{type(seed).__name__}:{seed if not isinstance(seed, np.random.Generator) else 'Gen'}->{st if st != 'ok' else 'ok'}")
    print(g, " | ".join(res))

print("\n== C7: reproducibility, seed sensitivity, truth independent of seed/n, global RNG untouched ==")
for g in GENS:
    n = 200 if g != "make_team_readmission" else 20
    np.random.seed(123)
    random.seed(123)
    s_np = np.random.get_state()[1].copy()
    s_py = random.getstate()
    a = call(g, n, seed=7)
    b = call(g, n, seed=7)
    c = call(g, n, seed=8)
    big = call(g, 2 * n, seed=9)
    np_same = np.array_equal(np.random.get_state()[1], s_np)
    py_same = random.getstate() == s_py
    rep = a[0].equals(b[0]) and truth_equal(a[1], b[1], skip_sample=False)
    differ = not a[0].equals(c[0])
    t_seed = truth_equal(a[1], c[1])
    t_n = truth_equal(a[1], big[1])
    ttype = type(a[1]).__name__
    print(f"{g}: reproducible={rep} seed_changes_frame={differ} truth_same_across_seed={t_seed} "
          f"truth_same_across_n={t_n} global_np_untouched={np_same} global_random_untouched={py_same} "
          f"frame={type(a[0]).__name__} truth={ttype}")

print("\n== C7: backends ==")
for g in GENS:
    n = 100 if g != "make_team_readmission" else 10
    a = call(g, n, seed=4)
    out = []
    for be in ("pandas", "polars", "bogus", "PANDAS"):
        st, r, _ = outcome(lambda: call(g, n, seed=4, backend=be))
        if st == "ok":
            f = r[0]
            try:
                pdf = f.to_pandas() if hasattr(f, "to_pandas") else f
                same = list(pdf.columns) == list(a[0].columns) and np.allclose(
                    pdf.select_dtypes("number").to_numpy(dtype=float),
                    a[0].select_dtypes("number").to_numpy(dtype=float), equal_nan=True)
                st = f"ok {type(f).__module__.split('.')[0]} same_values={same} same_truth={truth_equal(a[1], r[1], False)}"
            except Exception as e:  # noqa: BLE001
                st = f"ok but compare failed {type(e).__name__}: {e}"[:120]
        out.append(f"{be}->{st}")
    print(g, " | ".join(out))

print("\n== C7: signature consistency (seed keyword-only, backend present, defaults) ==")
for g in GENS:
    sig = inspect.signature(getattr(d, g))
    p = sig.parameters
    print(g, "seed_kwonly=", p.get("seed") and p["seed"].kind == p["seed"].KEYWORD_ONLY,
          "backend=", "backend" in p, "size_default=", next(iter(p.values())).default)

print("\n== C4: option validation ==")
cases = {
    "point_survival arms=1": lambda: d.make_point_survival(100, seed=1, arms=1),
    "point_survival arms=5": lambda: d.make_point_survival(100, seed=1, arms=5),
    "point_survival causes=0": lambda: d.make_point_survival(100, seed=1, causes=0),
    "point_survival causes=3": lambda: d.make_point_survival(100, seed=1, causes=3),
    "point_survival n_times=0": lambda: d.make_point_survival(100, seed=1, n_times=0),
    "point_survival n_times=1": lambda: d.make_point_survival(100, seed=1, n_times=1),
    "point_survival dose='bogus'": lambda: d.make_point_survival(100, seed=1, dose="bogus"),
    "point_survival layout='bogus'": lambda: d.make_point_survival(100, seed=1, layout="bogus"),
    "point_survival layout='wide'": lambda: d.make_point_survival(100, seed=1, layout="wide"),
    "point_survival cluster_size=0": lambda: d.make_point_survival(100, seed=1, cluster_size=0),
    "point_survival hazard_scale={9:2}": lambda: d.make_point_survival(100, seed=1, hazard_scale={9: 2.0}),
    "point_survival hazard_scale={1:-1}": lambda: d.make_point_survival(100, seed=1, hazard_scale={1: -1.0}),
    "point_survival grid short (discrete)": lambda: d.make_point_survival(100, seed=1, grid=(1, 2)),
    "point_survival grid unsorted": lambda: d.make_point_survival(100, seed=1, continuous_event_time=True, grid=(3, 1, 2, 4, 5)),
    "clustered cluster_size=0": lambda: d.make_clustered(100, seed=1, cluster_size=0),
    "clustered cluster_size=1": lambda: d.make_clustered(100, seed=1, cluster_size=1),
    "clustered family=bogus": lambda: d.make_clustered(100, seed=1, family="bogus"),
    "multi_arm family=bogus": lambda: d.make_multi_arm(100, seed=1, family="bogus"),
    "longitudinal cluster_size=0": lambda: d.make_longitudinal(100, seed=1, cluster_size=0),
    "offers policy=bogus": lambda: d.make_sequential_offers(100, seed=1, policy="bogus"),
    "exact horizons=(-1,)": lambda: d.make_exact_readmission(100, seed=1, horizons=(-1.0,)),
    "exact horizons=()": lambda: d.make_exact_readmission(100, seed=1, horizons=()),
    "exact restricted=(1e6,)": lambda: d.make_exact_readmission(100, seed=1, restricted_horizons=(1e6,)),
    "contact tilts bogus level": lambda: d.make_contact_schedules(100, seed=1, tilts={"x": {"nope": 1.0}}),
    "shift_dose policy cap below shift": lambda: d.make_shift_dose(100, seed=1, policies=((0.5, -10.0, "bad"),)),
    "shift_dose duplicate labels": lambda: d.make_shift_dose(100, seed=1, policies=((0.5, None, "a"), (1.0, None, "a"))),
    "weak_overlap strength=-1": lambda: d.make_weak_overlap(100, seed=1, strength=-1.0),
    "missing_outcome strength=nan": lambda: d.make_missing_outcome(100, seed=1, strength=float("nan")),
    "linear_ate effect=inf": lambda: d.make_linear_ate(100, seed=1, effect=float("inf")),
    "biased_sample heterogeneity=nan": lambda: d.make_biased_sample(400, seed=1, heterogeneity=float("nan")),
    "longitudinal_truth a1=2": lambda: d.longitudinal_truth(2.0, 0.0),
    "survival_truth horizon=0": lambda: d.survival_truth(1.0, 1.0, 0),
    "survival_truth horizon=99": lambda: d.survival_truth(1.0, 1.0, 99),
    "competing_truth cause=bogus": lambda: d.competing_truth(1.0, 1.0, "bogus", 2),
    "repeated_truth plan=bogus": lambda: d.repeated_truth("bogus", 2),
    "repeated_truth horizon=99": lambda: d.repeated_truth("always", 99),
    "heart_failure_truth dose=7": lambda: d.heart_failure_truth(7, 0),
    "heart_failure_truth first=bogus": lambda: d.heart_failure_truth(0, 0, first="bogus"),
    "exact_readmission_truth horizons=(0,)": lambda: d.exact_readmission_truth((0.0,)),
    "team_readmission_truth offer=2": lambda: d.team_readmission_truth(2.0, 0.0),
    "pricing_truth factors=(-1,)": lambda: d.pricing_truth((-1.0,)),
    "price_rise factor=0": lambda: d.price_rise(0.0),
    "recovery_score_truth bogus offer": lambda: d.recovery_score_truth("x", "y", "z"),
    "contact_schedules_truth reference=bogus": lambda: d.contact_schedules_truth(reference="bogus"),
    "treatment_rule_value grid_points=1": lambda: d.treatment_rule_value(lambda f: np.ones(len(f)), grid_points=1),
}
for k, fn in cases.items():
    st, r, w = outcome(fn)
    if st == "ok":
        desc = type(r).__name__
        if isinstance(r, tuple):
            desc = f"frame rows={len(r[0])}"
        elif isinstance(r, float):
            desc = f"float {r:.6g}"
        st = f"ACCEPTED -> {desc}" + (f" warnings={w}" if w else "")
    print(f"{k}: {st}")
