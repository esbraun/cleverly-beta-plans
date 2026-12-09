"""C2 exact invariances on the X152 routes, in sample with a deterministic logistic learner:
row order, column order, a non-default index, float32 covariates, dotted column names, arm
relabelling (A -> 1 - A flips the ATE sign; PAR's reference follows the label), intermediate
relabelling (Z -> 1 - Z with z flipped), and the known-mechanism columns swapped with the arms."""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from _law import draw, COV
from cleverly import (CausalStudy, PointTreatment, ATE, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction, ControlledDirectEffect)
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=2000, tol=1e-12)
TOL = 1e-6  # deterministic in-sample fits; logistic solver tolerance only

def fit(df, dkw, est, cov=COV, out="Y", trt="A"):
    r = CausalStudy(df, design=PointTreatment(outcome=out, treatment=trt, adjustment=cov, **dkw)).identify(est).estimate(
        outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR, cross_fit=False, random_state=0)
    f = r.to_frame(); f = f if isinstance(f, pd.DataFrame) else f.to_pandas()
    return np.array(f.psi, float), np.array(f.std_err, float)

fails = 0
def check(tag, a, b, sign=1.0):
    global fails
    d = max(np.max(np.abs(a[0] - sign * b[0])), np.max(np.abs(a[1] - b[1])))
    ok = d < TOL; fails += not ok
    print(f"{'pass' if ok else 'FAIL'}  {tag:60s} max|diff|={d:.2e}")

miss = draw(1500, 61, missing=True); cde = draw(1500, 62, intermediate=True); kn = draw(1500, 63); kn["p0"] = 1 - kn["p1"]
routes = [("missing ey_obs", miss, dict(missingness="D"), NaturalCourseMean()),
          ("missing PAR", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0)),
          ("missing PAF", miss, dict(missingness="D"), PopulationAttributableFraction(reference=0)),
          ("missing ATE", miss, dict(missingness="D"), ATE()),
          ("CDE z=1", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1)),
          ("known ATE", kn, dict(treatment_probabilities={0: "p0", 1: "p1"}), ATE())]
for tag, df, dkw, est in routes:
    base = fit(df, dkw, est)
    perm = np.random.default_rng(1).permutation(len(df))
    check(f"{tag}: row order", base, fit(df.iloc[perm], dkw, est))
    check(f"{tag}: column order", base, fit(df[df.columns[::-1]], dkw, est))
    check(f"{tag}: non-default index", base, fit(df.set_index(pd.Index(np.arange(len(df)) * 7 + 3)), dkw, est))
    f32 = df.copy(); f32[list(COV)] = f32[list(COV)].astype("float32")
    a32 = fit(f32, dkw, est); d = np.max(np.abs(base[0] - a32[0]))
    print(f"{'pass' if d < 1e-4 else 'FAIL'}  {tag + ': float32 covariates (tol 1e-4)':60s} max|diff|={d:.2e}"); fails += d >= 1e-4
    ren = {c: f"cov.{c} x" for c in COV}
    check(f"{tag}: dotted/spaced covariate names", base, fit(df.rename(columns=ren), dkw, est, cov=tuple(ren.values())))
    ren2 = {"Y": "out.come", "A": "treat ment"}
    check(f"{tag}: dotted outcome, spaced treatment", base, fit(df.rename(columns=ren2), dkw, est, out="out.come", trt="treat ment"))

# arm relabel A -> 1 - A
flip = lambda d: d.assign(A=1 - d.A)
check("missing ATE: A -> 1-A flips sign", fit(miss, dict(missingness="D"), ATE()), fit(flip(miss), dict(missingness="D"), ATE()), sign=-1)
check("missing PAR: reference follows the label", fit(miss, dict(missingness="D"), PopulationAttributableRisk(reference=0)),
      fit(flip(miss), dict(missingness="D"), PopulationAttributableRisk(reference=1)))
check("CDE: A -> 1-A flips sign", fit(cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1)),
      fit(flip(cde), dict(intermediate="Z"), ControlledDirectEffect(intermediate=1)), sign=-1)
check("CDE: Z -> 1-Z with z flipped", fit(cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1)),
      fit(cde.assign(Z=1 - cde.Z), dict(intermediate="Z"), ControlledDirectEffect(intermediate=0)))
check("known ATE: arms and declared columns swapped", fit(kn, dict(treatment_probabilities={0: "p0", 1: "p1"}), ATE()),
      fit(flip(kn), dict(treatment_probabilities={0: "p1", 1: "p0"}), ATE()), sign=-1)
check("missing ATE: string arm labels", fit(miss, dict(missingness="D"), ATE(reference=0)),
      fit(miss.assign(A=np.where(miss.A == 1, "trt", "ctl")), dict(missingness="D"), ATE(reference="ctl")))
print("FAILS", fails); sys.exit(1 if fails else 0)
