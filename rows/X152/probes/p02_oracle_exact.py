"""Exact identities with oracle nuisances, in sample (C2, T1): missing-outcome natural course,
missing-outcome arm means and ATE, PAR and PAF (complete and missing), the CDE, and the known
mechanism with a wrong outcome regression. Each estimate equals the hand TMLE to 1e-9."""
import warnings, numpy as np
from cleverly import (CausalStudy, PointTreatment, ATE, CounterfactualMean, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction, ControlledDirectEffect, ATT)
from _law import *
warnings.simplefilter("ignore")
n = 2000
def est(df, estimand, dkw, **kw):
    st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw))
    r = st.identify(estimand).estimate(cross_fit=False, random_state=1, **kw)
    return r, r.to_frame().set_index("estimand")
def rep(tag, got, want, tol=1e-9):
    d = abs(got - want); print(f"{'PASS' if d < tol else 'FAIL'} {tag}: got {got:.12f} hand {want:.12f} diff {d:.2e}")

# 1. missing-outcome natural course
df = draw(n, 11, missing=True)
W = df[list(COV)].to_numpy(); A = df.A.to_numpy(); D = df.D.to_numpy(); Y = np.nan_to_num(df.Y.to_numpy())
m = Q_bin(A, W); pi = pi_true(A, W)
r, fr = est(df, NaturalCourseMean(), dict(missingness="D"), outcome_learner=Oracle("Q"), missingness_learner=Oracle("pi"), treatment_learner=Oracle("g"))
R = D == 1
e = solve_eps(Y[R], logit(m[R]), 1/pi[R])
ms = expit(logit(m) + e/pi); psi = ms.mean()
IC = D/pi*(Y - ms) + ms - psi
rep("ey_obs missing psi", fr.loc["ey_obs", "psi"], psi)
print("   se lib", fr.loc["ey_obs", "std_err"], "hand sqrt(mean D^2/n)", np.sqrt(np.mean(IC**2)/n), "centered", IC.std(ddof=1)/np.sqrt(n))

# 2. missing-outcome arm means, ATE
g = g_true(W)
r, fr = est(df, ATE(), dict(missingness="D"), outcome_learner=Oracle("Q"), missingness_learner=Oracle("pi"), treatment_learner=Oracle("g"))
psis = {}
for a in (0, 1):
    ga = g if a == 1 else 1-g; pia = pi_true(np.full(n, a), W); Qa = Q_bin(np.full(n, a), W)
    Ra = R & (A == a)
    e = solve_eps(Y[Ra], logit(m[Ra]), 1/(ga[Ra]*pia[Ra]))
    psis[a] = expit(logit(Qa) + e/(ga*pia)).mean()
print("   frame index:", list(fr.index))
rep("missing ATE psi", fr["psi"].iloc[0], psis[1]-psis[0])

# 3. PAR/PAF missing (separate fluctuations, one stack)
for E, name, f in ((PopulationAttributableRisk(reference=0), "par", lambda o, a0: o-a0),
                   (PopulationAttributableFraction(reference=0), "paf", lambda o, a0: 1-a0/o)):
    r, fr = est(df, E, dict(missingness="D"), outcome_learner=Oracle("Q"), missingness_learner=Oracle("pi"), treatment_learner=Oracle("g"))
    rep(f"{name} missing", fr["psi"].iloc[0], f(psi, psis[0]))

# 4. complete PAR/PAF and ey_obs = mean(Y)
dc = draw(n, 12)
W = dc[list(COV)].to_numpy(); A = dc.A.to_numpy(); Y = dc.Y.to_numpy(); g = g_true(W)
r, fr = est(dc, NaturalCourseMean(), {}, outcome_learner=Oracle("Q"), treatment_learner=Oracle("g"))
rep("ey_obs complete = mean(Y)", fr["psi"].iloc[0], Y.mean())
QA = Q_bin(A, W); Q0 = Q_bin(np.zeros(n), W)
# arm-0 mean: one-column fluctuation on arm 0 rows (disjoint support from arm 1)
R0 = A == 0
e = solve_eps(Y[R0], logit(QA[R0]), 1/(1-g[R0]))
psi0 = expit(logit(Q0) + e/(1-g)).mean()
for E, name, val in ((PopulationAttributableRisk(reference=0), "par", Y.mean()-psi0),
                     (PopulationAttributableFraction(reference=0), "paf", 1-psi0/Y.mean())):
    r, fr = est(dc, E, {}, outcome_learner=Oracle("Q"), treatment_learner=Oracle("g"))
    rep(f"{name} complete", fr["psi"].iloc[0], val)
    print("   ci", fr["ci_lower"].iloc[0], fr["ci_upper"].iloc[0], "scale", fr.get("interval_scale", [None]).iloc[0] if "interval_scale" in fr else None)

# 5. CDE (complete outcomes)
dz = draw(n, 13, intermediate=True)
W = dz[list(COV)].to_numpy(); A = dz.A.to_numpy(); Y = dz.Y.to_numpy(); Z = dz.Z.to_numpy(); g = g_true(W)
for z in (0.0, 1.0):
    r, fr = est(dz, ControlledDirectEffect(intermediate=z), dict(intermediate="Z"), outcome_learner=Oracle("Qz"), intermediate_learner=Oracle("qz"), treatment_learner=Oracle("g"))
    QAZ = Q_bin(A, W, Z); ps = {}
    for a in (0, 1):
        ga = g if a else 1-g; qa1 = qz_true(np.full(n, a), W); qa = qa1 if z == 1 else 1-qa1
        Ra = (A == a) & (Z == z)
        e = solve_eps(Y[Ra], logit(QAZ[Ra]), 1/(ga[Ra]*qa[Ra]))
        ps[a] = expit(logit(Q_bin(np.full(n, a), W, np.full(n, z))) + e/(ga*qa)).mean()
    rep(f"CDE z={z}", fr["psi"].iloc[0], ps[1]-ps[0])

# 6. known mechanism + deliberately wrong Q: still the hand TMLE at g0
dk = dc.copy(); dk["p0"] = 1 - dk["p1"]
W = dc[list(COV)].to_numpy(); A = dc.A.to_numpy(); Y = dc.Y.to_numpy(); g = dc.p1.to_numpy()
st = CausalStudy(dk, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0: "p0", 1: "p1"}))
r = st.identify(ATE()).estimate(cross_fit=False, random_state=1, outcome_learner=Oracle("Q", wrong=1.5), treatment_learner=Tripwire())
Qw = lambda a: expit(logit(Q_bin(a, W)) + 1.5*np.sin(3*W[:, -1]))
ps = {}
for a in (0, 1):
    ga = g if a else 1-g; Ra = A == a
    e = solve_eps(Y[Ra], logit(Qw(A))[Ra], 1/ga[Ra])
    ps[a] = expit(logit(Qw(np.full(n, a))) + e/ga).mean()
rep("known g0 + wrong Q, ATE", r.to_frame()["psi"].iloc[0], ps[1]-ps[0])
