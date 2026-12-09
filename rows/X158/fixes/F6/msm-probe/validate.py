"""Validate msm_core's current submodel against the library fit (worktree origin/claude/x158-f2).

Library: TMLE(msm=MSM.linear(doses=interval)), oracle Q, the A1 OracleHazard (true bin hazards
on the fit's edges) or the F2 study's IntervalNormalHazard, in sample.  Reimplementation: the
fit's own density (``result.nuisance.density.density_at``), its own coarse nodes and masses,
closed-form Q.  Usage: python validate.py [hazard] seeds...
"""
import sys
import warnings

import msm_core as C  # noqa: F401  (sets sys.path)
import numpy as np
from cleverly.estimators import TMLE
from cleverly.learners.density import bin_edges, default_density_bins
from cleverly.msm import MSM

LW = C.LW


def hazard(kind, edges):
    if kind == "oracle":
        return LW.OracleHazard(edges=edges)
    from tests.studies.stratified_incremental_msm_properties import IntervalNormalHazard
    return IntervalNormalHazard(edges=edges)


def library_fit(frame, interval, kind):
    a = frame["A"].to_numpy()
    edges = bin_edges(a, default_density_bins(a.size))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = TMLE(msm=MSM.linear(doses=interval), outcome_learner=LW.OracleQ(),
                 treatment_learner=hazard(kind, edges), cross_fit=False, random_state=0,
                 max_iter=100, tol=1e-12).fit(
            frame, outcome="Y", treatment="A", treatment_kind="continuous",
            covariates=["W1", "W2"]).single()
    assert np.array_equal(r.nuisance.density.edges, edges)
    return r


def reimplement(frame, r, interval):
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy(); n = a.size
    msm = r.nuisance.msm
    k = msm.coarse
    nodes = np.asarray(msm.dose_values[:k]); mass = msm.coarse_weights[0]
    nodes2, mass2 = C.rule(a, interval)
    assert np.allclose(nodes, nodes2, atol=0, rtol=1e-15) and np.allclose(mass, mass2, rtol=1e-13)
    d = r.nuisance.density
    g_obs = d.density_at(a)
    g_nodes = np.column_stack([d.density_at(np.full(n, x)) for x in nodes])
    return C.estimators(y, a, C.oracle_q(frame, a), C.oracle_q(frame, nodes[None, :]),
                        g_obs, g_nodes, nodes, mass, interval)


if __name__ == "__main__":
    kind = sys.argv[1]
    for seed in map(int, sys.argv[2:]):
        for name, iv in C.INTERVALS.items():
            for n in (2000,):
                frame = LW.alarm_sample(n, seed)
                r = library_fit(frame, iv, kind)
                lib = np.array([[r[k].psi, r[k].std_error] for k in ("msm[(intercept)]", "msm[a]")])
                mine = reimplement(frame, r, iv)["cur"]
                d = np.abs(lib - np.column_stack([mine[0], mine[1]]))
                print(f"{kind} seed {seed} {name} n={n}: lib beta {lib[:,0]} se {lib[:,1]} | "
                      f"max|d beta| {d[:,0].max():.2e} max|d se| {d[:,1].max():.2e}", flush=True)
