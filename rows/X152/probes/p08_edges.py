"""C3/C4 edge cases on the missing-outcome, PAR/PAF and CDE routes."""
import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import (CausalStudy, PointTreatment, ATE, NaturalCourseMean, CounterfactualMean,
    PopulationAttributableRisk, PopulationAttributableFraction, ControlledDirectEffect)
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
def go(tag, df, dkw, est, **kw):
    a = dict(outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR, random_state=1); a.update(kw)
    try:
        r = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw)).identify(est).estimate(**a)
        fr = r.to_frame(); print(f"OK    {tag}: " + "; ".join(f"{e}={p:.4f} [{l:.4f},{u:.4f}] {s}" for e, p, l, u, s in fr[["estimand","psi","ci_lower","ci_upper","support"]].itertuples(index=False)))
    except Exception as e:
        print(f"RAISE {tag}: {type(e).__name__}: {str(e)[:230]}")
M = dict(missingness="D")
m = draw(800, 21, missing=True)
go("missing all observed (D=1) ey_obs cf", m.assign(D=1, Y=m.Y.fillna(0)), M, NaturalCourseMean())
one = m.copy(); one["D"] = 1; one["Y"] = one.Y.fillna(0); one.loc[0, "D"] = 0; one.loc[0, "Y"] = np.nan
go("one nonrespondent ey_obs cf", one, M, NaturalCourseMean())
go("one nonrespondent ey_obs in sample", one, M, NaturalCourseMean(), cross_fit=False)
go("one nonrespondent ATE cf", one, M, ATE())
y_obs_d0 = m.copy(); y_obs_d0.loc[y_obs_d0.D == 0, "Y"] = 1.0
go("Y recorded where D=0 (value 1) ey_obs in sample", y_obs_d0, M, NaturalCourseMean(), cross_fit=False)
go("  reference: Y NaN where D=0", m, M, NaturalCourseMean(), cross_fit=False)
nan_d1 = m.copy(); nan_d1.loc[nan_d1.index[nan_d1.D == 1][:3], "Y"] = np.nan
go("Y NaN where D=1", nan_d1, M, NaturalCourseMean(), cross_fit=False)
go("D boolean", m.assign(D=m.D.astype(bool)), M, NaturalCourseMean(), cross_fit=False)
go("D nullable Int64", m.assign(D=m.D.astype("Int64")), M, NaturalCourseMean(), cross_fit=False)
dn = m.copy(); dn["D"] = dn.D.astype(float); dn.loc[5, "D"] = np.nan
go("D with NaN", dn, M, NaturalCourseMean(), cross_fit=False)
go("D coded 1/2", m.assign(D=m.D+1), M, NaturalCourseMean(), cross_fit=False)
go("no missingness declared but Y has NaN", m, {}, NaturalCourseMean(), cross_fit=False)
go("no missingness declared but Y has NaN, ATE", m, {}, ATE(), cross_fit=False)
# continuous outcome with missingness
mc = m.copy(); mc["Y"] = mc["Y"] * 2.0 + mc["w0"]
go("ey_obs continuous in sample q_bounds", mc, M, NaturalCourseMean(), cross_fit=False, q_bounds=(-5, 7), outcome_learner=LinearRegression())
go("ey_obs continuous in sample no q_bounds", mc, M, NaturalCourseMean(), cross_fit=False, outcome_learner=LinearRegression())
go("ey_obs continuous cf q_bounds (doc: stacked binary only)", mc, M, NaturalCourseMean(), q_bounds=(-5, 7), outcome_learner=LinearRegression())
go("PAF continuous missing in sample (doc: binary only)", mc, M, PopulationAttributableFraction(reference=0), cross_fit=False, q_bounds=(-5, 7), outcome_learner=LinearRegression())
go("PAR continuous missing in sample q_bounds (doc: admitted)", mc, M, PopulationAttributableRisk(reference=0), cross_fit=False, q_bounds=(-5, 7), outcome_learner=LinearRegression())
# three arms
r3 = np.random.default_rng(4); m3 = m.copy(); m3["A"] = np.where(r3.random(len(m3)) < 0.3, 2, m3["A"])
go("3 arms ey_obs missing cf", m3, M, NaturalCourseMean())
go("3 arms par missing cf ref=0", m3, M, PopulationAttributableRisk(reference=0))
# PAR/PAF on complete data
c = draw(800, 22)
go("par default reference", c, {}, PopulationAttributableRisk())
go("par reference=0", c, {}, PopulationAttributableRisk(reference=0))
go("par reference=1", c, {}, PopulationAttributableRisk(reference=1))
go("par reference=5 (not a level)", c, {}, PopulationAttributableRisk(reference=5))
go("paf all-zero outcome", c.assign(Y=0.0), {}, PopulationAttributableFraction(reference=0), cross_fit=False)
go("par string arms ref='ctl'", c.assign(A=np.where(c.A == 1, "trt", "ctl")), {}, PopulationAttributableRisk(reference="ctl"))
go("paf continuous complete in sample (doc: binary)", c.assign(Y=c.Y*2+c.w0), {}, PopulationAttributableFraction(reference=0), cross_fit=False, q_bounds=(-5, 7), outcome_learner=LinearRegression())
go("ey_obs complete continuous cf no q_bounds", c.assign(Y=c.Y*2+c.w0), {}, NaturalCourseMean(), outcome_learner=LinearRegression())
# CDE coding: compare the 1/2-coded Z against an explicit recode
z = draw(800, 23, intermediate=True)
for zz in (0.0, 1.0):
    go(f"CDE Z 0/1, z={zz}", z, dict(intermediate="Z"), ControlledDirectEffect(intermediate=zz), cross_fit=False)
for zz in (1.0, 2.0):
    go(f"CDE Z 1/2, z={zz}", z.assign(Z=z.Z+1), dict(intermediate="Z"), ControlledDirectEffect(intermediate=zz), cross_fit=False)
go("ey_obs all-zero outcome", draw(800, 22).assign(Y=0.0), {}, NaturalCourseMean(), cross_fit=False)
go("ey_obs all-zero outcome missing", m.assign(Y=m.Y*0), M, NaturalCourseMean(), cross_fit=False)
# CDE
z = draw(800, 23, intermediate=True)
I = dict(intermediate="Z")
go("CDE Z all 1, z=0", z.assign(Z=1), I, ControlledDirectEffect(intermediate=0.0), cross_fit=False)
go("CDE Z 3 levels", z.assign(Z=np.where(z.w0 > 1, 2, z.Z)), I, ControlledDirectEffect(intermediate=1.0), cross_fit=False)
zn = z.copy(); zn["Z"] = zn.Z.astype(float); zn.loc[3, "Z"] = np.nan
go("CDE Z with NaN", zn, I, ControlledDirectEffect(intermediate=1.0), cross_fit=False)
go("CDE Z boolean", z.assign(Z=z.Z.astype(bool)), I, ControlledDirectEffect(intermediate=1.0), cross_fit=False)
go("CDE Z coded 1/2, z=1", z.assign(Z=z.Z+1), I, ControlledDirectEffect(intermediate=1.0), cross_fit=False)
go("CDE z=True", z, I, ControlledDirectEffect(intermediate=True), cross_fit=False)
go("CDE contrast=ATT", z, I, ControlledDirectEffect(intermediate=1.0, contrast=__import__("cleverly").ATT()), cross_fit=False)
try:
    ControlledDirectEffect(intermediate=1.0, contrast="ate"); print("OK    CDE contrast string accepted")
except Exception as e: print(f"RAISE CDE contrast string: {type(e).__name__}: {str(e)[:150]}")
go("CDE estimand without intermediate declared", z, {}, ControlledDirectEffect(intermediate=1.0), cross_fit=False)
go("intermediate declared, ATE requested", z, I, ATE(), cross_fit=False)
go("CDE with missing outcomes", z.assign(D=np.random.default_rng(3).binomial(1, .8, len(z))).pipe(lambda d: d.assign(Y=d.Y.where(d.D == 1))), dict(intermediate="Z", missingness="D"), ControlledDirectEffect(intermediate=1.0), cross_fit=False)
go("CDE NaturalCourseMean", z, I, NaturalCourseMean(), cross_fit=False)
