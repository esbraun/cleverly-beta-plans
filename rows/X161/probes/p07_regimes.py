"""Point deterministic/dynamic regimes: RegimeMean/RegimeContrast with Static and known Rule; truth smoke;
Rule edge cases (refusals, bad returns, string arms, rule on absent level)."""
import warnings; warnings.simplefilter("ignore")
from base import *
import cleverly
from cleverly import RegimeMean, RegimeContrast
from cleverly.interventions import Static, Rule
from sklearn.linear_model import LogisticRegression
df, tr = synth(n=2000, seed=5)
rule = Rule(lambda w: np.where(w["W1"] > 0, 1, 0), name="W1>0", rule_kind="known")
def m(fe=False, enabled=True): return smethod(n_folds=5, fold_evaluation=fe, enabled=enabled)
for est in (RegimeMean([Static(1), rule]), RegimeContrast([Static(1), rule]), RegimeContrast([rule, Static(0)], reference="never" if False else None)):
    for fe in (False, True):
        try:
            r = sstudy(df).estimate(est, method=m(fe))
            print(type(est).__name__, "FE" if fe else "stacked", {k: (round(r[k].psi, 4), round(r[k].std_error, 4), r[k].support.label, r[k].support.row) for k in r.keys()})
        except Exception as e: print(type(est).__name__, fe, type(e).__name__, str(e)[:250])
# truth of the rule value on this law
rng = np.random.default_rng(99); W1, W2 = rng.normal(size=10**6), rng.normal(size=10**6)
q = lambda a: expit(-0.2 + 0.5*W2 + 1.0*(a==1)*W1)
print("truth rule", q((W1>0).astype(float)).mean(), "truth static1", q(np.ones_like(W1)).mean())
cases = [
 ("Rule no kind", lambda: Rule(lambda w: w["W1"] > 0, name="r")),
 ("Rule estimated", lambda: Rule(lambda w: w["W1"] > 0, name="r", rule_kind="estimated")),
 ("Rule bad kind", lambda: Rule(lambda w: w["W1"] > 0, name="r", rule_kind="fixed")),
 ("rule returns bools", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: w["W1"] > 0, name="r", rule_kind="known")]), method=m())),
 ("rule returns level 2", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: np.full(len(w), 2), name="r", rule_kind="known")]), method=m())),
 ("rule returns NaN", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: np.where(w["W1"] > 0, 1.0, np.nan), name="r", rule_kind="known")]), method=m())),
 ("rule returns wrong len", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: np.ones(5), name="r", rule_kind="known")]), method=m())),
 ("rule returns probabilities", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: expit(w["W1"]), name="r", rule_kind="known")]), method=m())),
 ("rule reads non-covariate", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: (w["Y"] > 0).astype(int), name="r", rule_kind="known")]), method=m())),
 ("rule returns Series w/ index", lambda: sstudy(df).estimate(RegimeMean([Rule(lambda w: pd.Series(np.where(w["W1"] > 0, 1, 0), index=w.index[::-1]), name="r", rule_kind="known")]), method=m())),
 ("duplicate regime names", lambda: sstudy(df).estimate(RegimeMean([Static(1), Rule(lambda w: np.ones(len(w)), name="always 1", rule_kind="known")]), method=m())),
]
for lab, f in cases:
    try:
        r = f(); out = {k: round(r[k].psi, 4) for k in r.keys()} if hasattr(r, "keys") else repr(r)[:100]
    except Exception as e: out = f"{type(e).__name__}: {str(e)[:220]}"
    print(f"{lab:30s} {out}")
d3 = df.copy(); d3["A"] = np.where(df.A == 1, "drug", "placebo")
r = sstudy(d3).estimate(RegimeMean([Rule(lambda w: np.where(w["W1"] > 0, "drug", "placebo"), name="r", rule_kind="known")]), method=m())
print("string arms rule", {k: round(r[k].psi, 6) for k in r.keys()})
r = sstudy(df).estimate(RegimeMean([rule]), method=m()); print("numeric arms rule", {k: round(r[k].psi, 6) for k in r.keys()})
