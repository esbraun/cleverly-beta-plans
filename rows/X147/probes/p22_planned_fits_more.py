"""planned_fits against counted fits: mediation, trial with external data, conditional contrast (TMLE and EP), long panel; constant-outcome rerun."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
import _count
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cv
from cleverly import CausalStudy, MediatedTreatment, TrialWithExternalData, PointTreatment, LongPanel, RegimeContrast
from cleverly.bases import Modifiers, Linear, Cosine
from _common import run
def check(label, eff, method, **kw):
    try:
        p = eff.planned_fits(method, **kw)
    except Exception as e:
        print(label, "| planned_fits", type(e).__name__, str(e)[:200]); return
    _count.reset()
    try:
        eff.estimate(method, **kw)
    except Exception as e:
        print(label, "| estimate", type(e).__name__, str(e)[:200], "[plan", p.total_candidate_fits, "]"); return
    g = _count.total()
    ok = g == p.total_candidate_fits if p.exact else p.min_fits <= g <= p.total_candidate_fits
    print(label, "|", "OK" if ok else "MISMATCH", "planned", p.total_candidate_fits, "exact" if p.exact else f"upper(min {p.min_fits})", "counted", g, dict(_count.COUNTS))
rng = np.random.default_rng(0); n = 600
w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2)); z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2))
visits = pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y})
med = CausalStudy(visits, design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"), intermediate_confounder="Z"))
LM = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), intermediate_learner=LogisticRegression(), pseudo_learner=LinearRegression(), random_state=0)
eff = med.identify(cv.InterventionalMediation())
for mm in [x.name for x in eff.available_methods() if x.available]:
    check(f"mediation interventional {mm}", eff, mm, **LM)
med2 = CausalStudy(visits, design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2")))
eff = med2.identify(cv.NaturalMediation())
for mm in [x.name for x in eff.available_methods() if x.available]:
    check(f"mediation natural {mm}", eff, mm, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression(), random_state=0)
# trial with external data
src = (rng.random(n) < 0.4).astype(float)
at = np.where(src == 1, rng.binomial(1, 0.5, n), rng.binomial(1, expit(0.5 * w1)))
yt = (rng.random(n) < expit(0.3 * at + 0.5 * w1)).astype(float)
trial = CausalStudy(pd.DataFrame({"W1": w1, "W2": w2, "A": at, "Y": yt, "S": src}), design=TrialWithExternalData(outcome="Y", treatment="A", adjustment=("W1", "W2"), source="S"))
eff = trial.identify(cv.TrialATE(population="trial"))
for mm in [x.name for x in eff.available_methods() if x.available]:
    check(f"trial {mm}", eff, mm, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0)
# conditional contrast
cc = CausalStudy(visits, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
eff = cc.identify(cv.ConditionalContrast(Modifiers(["W1"], domains={"W1": (-4, 4)}), model=Linear(["W1"])))
for mm in [x.name for x in eff.available_methods() if x.available]:
    check(f"conditional contrast {mm}", eff, mm, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0)
# long panel (guide example)
rows, bought = [], {}
for customer in range(400):
    age, eng, offers = rng.normal(), rng.normal(), 0
    for week in (10, 20, 30):
        offer = rng.random() < 1 / (1 + np.exp(-0.5 * eng)); stays = week == 30 or rng.random() < 0.9
        rows.append((customer, week, age, eng, "offer" if offer else "none", float(stays)))
        if not stays: break
        offers += offer; eng = 0.6 * eng + 0.5 * offer + rng.normal(scale=0.7)
    else:
        bought[customer] = float(rng.random() < 1 / (1 + np.exp(-(0.5 * eng + 0.4 * offers - 0.5))))
panel = pd.DataFrame(rows, columns=["customer", "week", "age", "eng", "offer", "active"]); panel["bought"] = panel["customer"].map(bought)
lp = CausalStudy(panel, design=LongPanel(unit="customer", time="week", treatment="offer", baseline=["age"], time_varying=["eng"], censoring="active", outcome="bought"))
eff = lp.identify(RegimeContrast({"always": "offer", "never": "none"}, reference="never"))
for mm in [x.name for x in eff.available_methods() if x.available]:
    for cf in (True, False):
        check(f"long panel {mm} {'cf' if cf else 'in'}", eff, mm, outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), cross_fit=cf, random_state=0)
# constant continuous outcome rerun
from _common import law, fit
cy = law(); cy["Y"] = 5.0
run("constant continuous outcome, in sample", lambda: fit(cy, cross_fit=False, outcome_learner=LinearRegression()).to_frame()[["psi", "std_err", "ci_lower", "ci_upper"]].values.tolist())
