"""P04: benchmark() by hand: the short refit, the gains, rho (Remark 8), delta_psi; edge cases."""
import numpy as np, pandas as pd, traceback
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, ATT, CausalStudy, PointTreatment
from _common import guide_fit, ADJ

frame, study, fit = guide_fit()
b = fit.sensitivity.benchmark(covariates=("W1",), random_state=1)
short_study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W2", "W3", "W4")))
short = short_study.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
el_l, el_s = fit.sensitivity.elements(), short.sensitivity.elements()
print("psi_short lib", b.psi_short, "hand", short["ate"].psi)
print("sigma2 long/short lib", b.sigma2_long, b.sigma2_short, "hand", el_l.sigma2, el_s.sigma2)
print("nu2 long/short lib", b.nu2_long, b.nu2_short, "hand", el_l.nu2, el_s.nu2)
gy = el_s.sigma2 / el_l.sigma2 - 1; gd = el_l.nu2 / el_s.nu2 - 1
print("gain_y", b.gain_y, gy, "gain_d", b.gain_d, gd)
dpsi = fit["ate"].psi - short["ate"].psi
rho_hand = dpsi / np.sqrt((el_s.sigma2 - el_l.sigma2) * (el_l.nu2 - el_s.nu2))
print("delta_psi lib", b.delta_psi, "hand (long - short)", dpsi, " rho lib", b.rho, "Remark-8 hand", rho_hand)
print("sign convention: delta_psi = psi_long - psi_short ?", np.isclose(b.delta_psi, dpsi), " = short - long ?", np.isclose(b.delta_psi, -dpsi))

def attempt(label, f):
    try:
        r = f(); print(label, "->", r if not hasattr(r, "to_dict") else r.to_dict())
    except Exception as ex:
        print(label, "->", type(ex).__name__, str(ex)[:300])

attempt("all covariates", lambda: fit.sensitivity.benchmark(covariates=ADJ, random_state=1))
attempt("unknown covariate", lambda: fit.sensitivity.benchmark(covariates=("Z",), random_state=1))
attempt("treatment as covariate", lambda: fit.sensitivity.benchmark(covariates=("A",), random_state=1))
attempt("string not tuple", lambda: fit.sensitivity.benchmark(covariates="W1", random_state=1))
attempt("empty", lambda: fit.sensitivity.benchmark(covariates=(), random_state=1))
attempt("duplicate", lambda: fit.sensitivity.benchmark(covariates=("W1", "W1"), random_state=1))
attempt("no covariates arg", lambda: fit.sensitivity.benchmark(random_state=1))
attempt("seed None (fit seed 1) equals seed 1", lambda: fit.sensitivity.benchmark(covariates=("W2",)).to_dict() == fit.sensitivity.benchmark(covariates=("W2",), random_state=1).to_dict())
# strong covariate: gain_d >= 1 -> bound refuses with ValueError (documented)
rng = np.random.default_rng(0); n = 2000
X = rng.normal(size=(n, 3)); A = rng.binomial(1, 1 / (1 + np.exp(-2.5 * X[:, 0])))
Y = A + 3 * X[:, 0] + X[:, 1] + rng.normal(size=n)
df = pd.DataFrame({"X1": X[:, 0], "X2": X[:, 1], "X3": X[:, 2], "A": A, "Y": Y})
sf = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("X1", "X2", "X3"))).estimate(
    ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
bs = sf.sensitivity.benchmark(covariates=("X1",), random_state=1)
print("strong covariate", bs.to_dict())
attempt("bound from strong benchmark", lambda: sf.sensitivity.omitted_confounding(benchmark=bs).summary())
# ATT benchmark
att = study.estimate(ATT(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
attempt("ATT benchmark", lambda: att.sensitivity.benchmark(covariates=("W1",), random_state=1))
attempt("benchmark from other estimand", lambda: att.sensitivity.omitted_confounding(benchmark=b))
# categorical covariate and dotted names
df2 = frame.copy(); df2["cat.x"] = pd.Categorical(np.where(df2["W2"] > 0, "hi", "lo")); df2 = df2.rename(columns={"W3": "w 3"})
st2 = CausalStudy(df2, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "cat.x", "w 3", "W4")))
f2 = st2.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
attempt("categorical name", lambda: f2.sensitivity.benchmark(covariates=("cat.x",), random_state=1))
attempt("space name", lambda: f2.sensitivity.benchmark(covariates=("w 3",), random_state=1))
attempt("summary categorical", lambda: str(f2.sensitivity.benchmark(covariates=("cat.x",), random_state=1).summary())[:400])
