"""X157 C2 exact identities, point incremental TMLE (binary A, binary Y, in sample, logistic learners)."""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from _common import *

f, g, Q = point_law(4000, seed=1)
out = []
def rec(name, val, tol):
    status = "pass" if abs(val) <= tol else "FAIL"
    out.append((name, val, tol, status)); print(f"{status:4} {name}: {val:.3e} (tol {tol:g})")

# E1: delta=1 natural course equals mean(Y); SE equals sd(Y)/sqrt(n)
r = fit(f, [Incremental(1.0), Incremental(2.0)])
e = est(r)
psi1, se1 = e["ey_ipsi[natural course]"]
y = f.Y.to_numpy()
rec("E1 delta=1 estimate - mean(Y)", psi1 - y.mean(), 1e-6)
rec("E1 delta=1 SE / (sd(Y)/sqrt n) - 1", se1 / (y.std(ddof=0) / np.sqrt(len(y))) - 1, 1e-3)
# score equations
try:
    print(r.diagnostics.score_equations())
except Exception as x:
    print("score_equations raised", type(x).__name__, x)

# D5 scale free and {1: d} == d
base = est(fit(f, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0]
scaled = est(fit(f, [Incremental(1.0), Incremental({0: 3.0, 1: 6.0}, name="s")]))["ey_ipsi[s]"][0]
keyed = est(fit(f, [Incremental(1.0), Incremental({1: 2.0}, name="k")]))["ey_ipsi[k]"][0]
rec("D5 scale free {0:3,1:6} - 2.0", scaled - base, 1e-8)
rec("D5 {1:2} - 2.0", keyed - base, 1e-8)
inv = est(fit(f, [Incremental(1.0), Incremental({0: 0.5}, name="k0")]))["ey_ipsi[k0]"][0]
rec("D5 {0:0.5} - 2.0", inv - base, 1e-8)

# D6 relabel: A'=1-A, delta 0.5 on A' == delta 2 on A
f2 = f.copy(); f2["A"] = 1 - f2["A"]
flip = est(fit(f2, [Incremental(1.0), Incremental(0.5)]))["ey_ipsi[odds x0.5]"][0]
rec("D6 relabel 1-A x0.5 - A x2", flip - base, 1e-6)
# string labels: second sorted level is "yes"
f3 = f.copy(); f3["A"] = np.where(f.A == 1, "yes", "no")
try:
    s = est(fit(f3, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0]
    rec("D6 string labels no/yes - 0/1", s - base, 1e-6)
except Exception as x:
    print("FAIL string labels raised", type(x).__name__, str(x)[:200])
# string labels where sorted order differs from code order: "treated"/"control"
f4 = f.copy(); f4["A"] = np.where(f.A == 1, "control", "treated")
try:
    s4 = est(fit(f4, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0]
    half = est(fit(f, [Incremental(1.0), Incremental(0.5)]))["ey_ipsi[odds x0.5]"][0]
    rec("D6 labels control(=1)/treated(=0): x2 hits 'treated' (A=0) == A x0.5", s4 - half, 1e-6)
except Exception as x:
    print("FAIL label raised", type(x).__name__, str(x)[:200])
# boolean treatment
f5 = f.copy(); f5["A"] = f.A.astype(bool)
try:
    s5 = est(fit(f5, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0]
    rec("D6 bool treatment - 0/1", s5 - base, 1e-6)
except Exception as x:
    print("FAIL bool raised", type(x).__name__, str(x)[:200])

# row permutation (in sample, deterministic learners)
perm = np.random.default_rng(5).permutation(len(f))
fp = f.iloc[perm].reset_index(drop=True)
rec("C2 row permutation", est(fit(fp, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0] - base, 1e-8)
# non-default index
fi = f.copy(); fi.index = fi.index * 7 + 3
rec("C2 non-default index", est(fit(fi, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0] - base, 1e-10)
# column order
fc = f[["Y", "W3", "A", "W1", "W2"]]
rec("C2 column order", est(fit(fc, [Incremental(1.0), Incremental(2.0)]))["ey_ipsi[odds x2]"][0] - base, 1e-6)

# contrast symmetry and Mean vs Effect consistency
rr = fit(f, [Incremental(0.5, name="lo"), Incremental(2.0, name="hi")], reference="lo") if False else None
a = est(fit(f, [Incremental(0.5, name="lo"), Incremental(2.0, name="hi")]))
print(sorted(a))
c = a.get("ate_ipsi[hi vs lo]")
if c:
    rec("contrast = mean difference", c[0] - (a["ey_ipsi[hi]"][0] - a["ey_ipsi[lo]"][0]), 1e-10)

# study path vs engine path; save/load
study = cv.CausalStudy(f, design=cv.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
sr = study.estimate(cv.IncrementalMean([Incremental(1.0), Incremental(2.0)]),
                    outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
                    treatment_learner=LogisticRegression(C=1e6, max_iter=1000), cross_fit=False, random_state=0)
print("study estimates", {k: float(v.psi) for k, v in sr.estimates.items()}, "labels", {k: v.support for k, v in sr.estimates.items()})
rec("R1 study vs engine (x2)", float(sr.estimates["ey_ipsi[odds x2]"].psi) - base, 1e-10)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.cleverly")
    sr.save(p)
    back = cv.load(p)
    rec("R1 save/load to_frame", float((back.to_frame().select_dtypes("number") - sr.to_frame().select_dtypes("number")).abs().max().max()), 0.0)
print(sr.summary())
# support report guaranteed interval
try:
    sup = sr.diagnostics.support()
    print(sup)
except Exception as x:
    print("support raised", type(x).__name__, str(x)[:300])
print("SUMMARY", sum(o[3] == "FAIL" for o in out), "fails of", len(out))
