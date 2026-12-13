"""X170 p01: known truth, exact identities, invariances, path agreement (C2, T9).

$PY p01_identities.py N OUTDIR
Checks on the law in law.py (two causes, horizons 0.5,1,2, restricted horizon 2):
 a  estimates vs closed-form truth (z-scores);
 b  curves in [0,1], nondecreasing over horizons, cause risks sum <= 1;
 c  rmst + sum_j rmtl = tau exactly; ate = difference of levels; rr = ratio of levels;
 d  random_state rerun bit-for-bit;
 e  n_jobs=1 vs n_jobs=4 (threads_per_fit=1) bit-for-bit;
 f  max_memory_bytes forcing chunks vs unconstrained;
 g  save/load round trip;
 h  time scale x10 (times and horizons) -> risks equal, rmtl x10 (in sample, Cox main);
 i  arm relabel (A -> 1-A): risks swap;
 j  row permutation (in sample, Cox main): risks equal;
 k  covariate affine rescale (in sample, Cox main): risks equal.
"""
import json
import sys
import tempfile
import time
import warnings

import numpy as np

import cleverly
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from law import draw, truth

n = int(sys.argv[1])
out_dir = sys.argv[2]
H = (0.5, 1.0, 2.0)
TAU = 2.0
f = draw(n, seed=1)
base = ["x1", "x2"]
kw_fit = dict(time="time", event="event", treatment="A", baseline=base)
res = {}


def est(frame=f, horizons=H, taus=(TAU,), **kw):
    kw.setdefault("random_state", 0)
    m = ContinuousSurvivalTMLE(horizons, restricted_horizons=taus, **kw)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = m.fit(frame, **kw_fit)
    return r, sorted({f"{x.category.__name__}: {str(x.message)[:200]}" for x in w})


def vec(r):
    return {k: (v.psi, v.std_error) for k, v in r.items()}


def maxdiff(a, b):
    return max(max(abs(a[k][0] - b[k][0]), abs(a[k][1] - b[k][1])) for k in a)


t0 = time.perf_counter()
r0, w0 = est()
res["wall_default"] = round(time.perf_counter() - t0, 1)
res["warnings_default"] = w0
v0 = vec(r0)
tr = truth(H, (TAU,))
z = {}
for (kind, a, j, t), val in tr.items():
    if kind == "risk":
        key = f"cif_regimen[{a}, {j} @ t={t:g}]"
    else:
        key = f"rmtl_regimen[{a}, {j} @ t={t:g}]"
    e = r0[key]
    z[key] = round((e.psi - val) / e.std_error, 2)
res["a_z"] = z
# b
cur = r0.curve()
lv = cur[cur["scale"] == "level"]
ok_range = bool(((lv["psi"] >= 0) & (lv["psi"] <= 1)).all())
mono = True
for (arm, cause), g in lv.groupby(["arm", "cause"]):
    mono &= bool(np.all(np.diff(g.sort_values("time")["psi"].to_numpy()) >= 0))
sums = lv.groupby(["arm", "time"])["psi"].sum()
res["b"] = {"in_range": ok_range, "monotone": mono, "max_cause_sum": float(sums.max())}
# c
c = {}
for arm in ("0", "1"):
    s = r0.rmst(arm, TAU).psi + sum(r0.rmtl(arm, TAU, j).psi for j in ("1", "2"))
    c[f"rmst+rmtl-tau arm {arm}"] = s - TAU
for j in ("1", "2"):
    for t in H:
        d = r0[f"ate_regimen[1 vs 0, {j} @ t={t:g}]"].psi - (
            r0[f"cif_regimen[1, {j} @ t={t:g}]"].psi - r0[f"cif_regimen[0, {j} @ t={t:g}]"].psi
        )
        q = r0[f"rr_regimen[1 vs 0, {j} @ t={t:g}]"].psi - (
            r0[f"cif_regimen[1, {j} @ t={t:g}]"].psi / r0[f"cif_regimen[0, {j} @ t={t:g}]"].psi
        )
        c[f"ate-diff {j} {t}"] = d
        c[f"rr-ratio {j} {t}"] = q
res["c_max_abs"] = max(abs(x) for x in c.values())
res["c"] = c
# d
r1, _ = est()
res["d_rerun_maxdiff"] = maxdiff(v0, vec(r1))
# e
t0 = time.perf_counter()
r2, w2 = est(n_jobs=4, threads_per_fit=1)
res["e_njobs4_wall"] = round(time.perf_counter() - t0, 1)
res["e_njobs4_maxdiff"] = maxdiff(v0, vec(r2))
# f
for budget in (300_000_000, 60_000_000):
    try:
        r3, w3 = est(max_memory_bytes=budget)
        res[f"f_budget_{budget}_maxdiff"] = maxdiff(v0, vec(r3))
    except cleverly.CleverlyError as exc:  # type: ignore[attr-defined]
        res[f"f_budget_{budget}"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    except Exception as exc:
        res[f"f_budget_{budget}"] = f"{type(exc).__name__}: {str(exc)[:300]}"
# g
with tempfile.TemporaryDirectory() as d:
    p = r0.save(f"{d}/fit.cleverly")
    back = cleverly.load(p if isinstance(p, str) else f"{d}/fit.cleverly")
    res["g_load_maxdiff"] = maxdiff(v0, vec(back))
    res["g_load_curve_equal"] = bool((back.curve()["psi"].to_numpy() == cur["psi"].to_numpy()).all())
# h-k in sample with Cox main terms everywhere
lib = dict(cross_fit=False, hazard_library=[CoxHazard("main")], censoring_library=[CoxHazard("main")])
ri, _ = est(**lib)
vi = vec(ri)
fs = f.copy()
fs["time"] = fs["time"] * 10
rs, _ = est(frame=fs, horizons=tuple(10 * h for h in H), taus=(10 * TAU,), **lib)
h = {}
for k, (psi, se) in vi.items():
    k2 = k
    for t in H:
        k2 = k2.replace(f"@ t={t:g}]", f"@ t={10 * t:g}]")
    scale = 10.0 if ("rmtl" in k or "rmst" in k) else 1.0
    h[k] = abs(rs[k2].psi - scale * psi)
res["h_timescale_maxdiff"] = max(h.values())
fa = f.copy()
fa["A"] = 1 - fa["A"]
ra, _ = est(frame=fa, **lib)
res["i_relabel_maxdiff"] = max(
    abs(ra[f"cif_regimen[{1 - a}, {j} @ t={t:g}]"].psi - ri[f"cif_regimen[{a}, {j} @ t={t:g}]"].psi)
    for a in (0, 1) for j in ("1", "2") for t in H
)
perm = np.random.default_rng(5).permutation(n)
rp, _ = est(frame=f.iloc[perm].reset_index(drop=True), **lib)
res["j_rowperm_maxdiff"] = maxdiff(vi, vec(rp))
fx = f.copy()
fx["x1"] = 100 * fx["x1"] + 7
fx["x2"] = 0.01 * fx["x2"] - 3
rx, _ = est(frame=fx, **lib)
res["k_affine_maxdiff"] = maxdiff(vi, vec(rx))
print(json.dumps(res, indent=1, default=str))
with open(f"{out_dir}/p01_n{n}.json", "w") as fh:
    json.dump(res, fh, indent=1, default=str)
