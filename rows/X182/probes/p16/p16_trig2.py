"""Batch 2 triggers, built on the sweep fixtures in tests/unit/_capability_sweep_support.py."""
from __future__ import annotations
import csv, sys, warnings
sys.path.insert(0, ".")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cl
import tests.unit._capability_sweep_support as S
from tests.conftest import linear_in_sample as LIS
from cleverly.estimators import TMLE, CTMLE, DRTMLE, AdaptiveIPTW
from cleverly.datasets import make_binary_outcome, make_linear_ate, make_missing_outcome, make_longitudinal, make_multi_arm
warnings.simplefilter("ignore")
lin, _ = make_linear_ate(n=400, seed=2)
mis, _ = make_missing_outcome(n=400, seed=4)
binf, _ = make_binary_outcome(n=400, seed=17)
LR = lambda: LogisticRegression(max_iter=1000)
def tm(frame=lin, **kw):
    return TMLE(**LIS(**kw)).fit(frame, outcome="Y", treatment="A", **{k: v for k, v in ROLE.items()}) if False else None
def T(frame=lin, roles=None, **kw):
    return TMLE(**LIS(**kw)).fit(frame, outcome="Y", treatment="A", **(roles or {})).single()
def IP(frame=lin, roles=None, **kw):
    return S._iptw(**kw).fit(frame, outcome="Y", treatment="A", **(roles or {})).single()
b0 = binf.copy(); b0.loc[b0.A == 0, "Y"] = 0; b0.loc[b0.index[b0.A == 0][:1], "Y"] = 1
b1 = binf.copy(); b1.loc[b1.A == 1, "Y"] = 0
def IPSI(**kw):
    frame, _ = make_longitudinal(n=400, seed=12)
    st = cl.CausalStudy(frame, design=cl.LongitudinalTreatment(outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]))
    from cleverly.interventions import Incremental
    return st.identify(cl.IncrementalEffect([Incremental(1.0), Incremental(2.0)])).estimate(method=cl.IPSIMethod(**kw), random_state=5)
def IPK(**kw):
    from tests.unit._capability_sweep_support import known_mechanism
    frame = known_mechanism.point_frame()
    return S._iptw(cross_fit=True, n_folds=3, repeats=3, **kw).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2"], treatment_probabilities=frame[["p0","p1"]].to_numpy(dtype=float))
nanA = lin.copy(); nanA.loc[:5, "A"] = np.nan
CASES = [
    (108, "invalid_declaration", lambda: T(nanA)),
    (111, "implementation_gap", lambda: S.fit_shift_missing().sensitivity.missingness()),
    (118, "different_estimand", lambda: S.fit_learned_rule_repeats().sensitivity.simulated_confounding()),
    (127, "invalid_declaration", lambda: IPSI(targeting=cl.Targeting(max_iter=5))),
    (161, "inference_gap", lambda: S.fit_constant_arm_cell().sensitivity.evalue()),
    (167, "invalid_declaration", lambda: S.fit_split_plan().diagnostics.refute(tests=("bootstrap_stability",), n_replicates=1)),
    (168, "implementation_gap", lambda: S.fit_mixed_mtp().diagnostics.refute(tests=("placebo",), estimand="ey_regimen[natural]")),
    (179, "inference_gap", lambda: S.fit_replicate_brr(replicate_variance="refit", cross_fit=True, n_folds=2)),
    (188, "invalid_declaration", lambda: S.fit_replicate_brr().diagnostics.refute(tests=("bootstrap_stability",), n_replicates=1)),
    (193, "implementation_gap", lambda: S.fit_rr_tilt().sensitivity.omitted_confounding()),
    (209, "implementation_gap", lambda: T(binf, cross_fit=True, n_folds=2, cv_evaluation=True, estimands=("ate",)).sensitivity.evalue()),
    (210, "implementation_gap", lambda: S.fit_cde().sensitivity.evalue()),
    (277, "api_redirection", lambda: cl.CausalStudy(S.dose_frame(), design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=[c for c in S.dose_frame().columns if c not in ("Y","A")], treatment_kind="continuous")).identify(cl.ATE(reference=0)).estimate("adaptive_iptw")),
    (278, "api_redirection", lambda: IP(incremental=(0.5, 2.0))),
    (286, "invalid_declaration", lambda: IP(alpha=0.1)),
    (290, "inference_gap", lambda: S.fit_iptw_repeats_known.__wrapped__() if False else IPK(simultaneous=True)),
    (327, "implementation_gap", lambda: S.fit_dose_response().diagnostics.refute()),
    (328, "implementation_gap", lambda: S.fit_dose_response().sensitivity.simulated_confounding()),
    (352, "inference_gap;api_redirection", lambda: S.fit_atmle().sensitivity.omitted_confounding()),
    (380, "implementation_gap", lambda: S.fit_mediation_natural().diagnostics.refute()),
    (381, "implementation_gap", lambda: S.fit_mediation_natural().sensitivity.simulated_confounding()),
    (382, "invalid_declaration", lambda: S.fit_mediation_natural().sensitivity.missingness()),
    (971, "implementation_gap", lambda: S.fit_eliminated().diagnostics.refute(tests=("dummy_outcome",), estimand="risk_regimen[always @ t=2]")),
    (207, "invalid_declaration", lambda: T(b0, cross_fit=True, n_folds=2, cv_evaluation=True, estimands=("ate","ey0")).sensitivity.evalue()),
    (208, "invalid_declaration", lambda: T(b1, cross_fit=True, n_folds=2, cv_evaluation=True, estimands=("ate","ey0")).sensitivity.evalue()),
    (1147, "implementation_gap", lambda: S.fit_ltmle().sensitivity.omitted_confounding()),
    (1186, "different_estimand", lambda: S.fit_incremental().diagnostics.truncation_curve()),
    (1194, "inference_gap", lambda: T(binf, cross_fit=True, n_folds=2, repeats=2, simultaneous=True)),
    (1275, "implementation_gap", lambda: TMLE(**LIS(estimands=("att",))).fit(make_multi_arm(n=400, seed=1)[0], outcome="Y", treatment="A").single().sensitivity.marginal_bounds(estimand="att[low vs high]")),
    (1285, "implementation_gap", lambda: S.fit_learned_rule_arms3(learned_rule=__import__("cleverly.interventions",fromlist=["x"]).LearnedRule(loss="blip", learner=LinearRegression()))),
]
def run(fn):
    try:
        out = fn(); return "no refusal", type(out).__name__
    except cl.CleverlyError as e:
        r = getattr(e, "refusal", None)
        return (r.reason.value if r is not None else "uncoded:" + type(e).__name__), str(e)[:240]
    except Exception as e:
        return "other:" + type(e).__name__, str(e)[:240]
if __name__ == "__main__":
    only = set(map(int, sys.argv[2:]))
    w = csv.writer(open(sys.argv[1], "w", newline="")); w.writerow(["line", "stated", "got", "status", "message"])
    for line, stated, fn in CASES:
        if only and line not in only: continue
        got, msg = run(fn); st = "pass" if got in stated.split(";") else "check"
        w.writerow([line, stated, got, st, msg]); print(line, stated, got, st, msg[:200].replace("\n"," "), flush=True)
