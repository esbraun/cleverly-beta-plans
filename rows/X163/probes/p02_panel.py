"""X163 probe 02: long panel ingestion, round trip, refusals, wide/long agreement, dynamic rule."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongPanel, RegimeContrast
from cleverly.longitudinal import DynamicRegimen, each_node, LongitudinalData, LTMLE

warnings.simplefilter("ignore")
rng = np.random.default_rng(5)
rows, bought = [], {}
for customer in range(1500):
    age, eng, offers = rng.normal(), rng.normal(), 0
    for week in (10, 20, 30):
        offer = rng.random() < 1 / (1 + np.exp(-0.5 * eng))
        stays = week == 30 or rng.random() < 0.9
        rows.append((customer, week, age, eng, "offer" if offer else "none", float(stays)))
        if not stays:
            break
        offers += offer
        eng = 0.6 * eng + 0.5 * offer + rng.normal(scale=0.7)
    else:
        p = 1 / (1 + np.exp(-(0.5 * eng + 0.4 * offers - 0.5)))
        bought[customer] = float(rng.random() < p)
panel = pd.DataFrame(rows, columns=["customer", "week", "age", "eng", "offer", "active"])
panel["bought"] = panel["customer"].map(bought)
design = dict(unit="customer", time="week", treatment="offer", baseline=["age"], time_varying=["eng"],
              censoring="active", outcome="bought")
data = LongitudinalData.from_long_panel(panel, **design)
print("history_names(2)", data.history_names(2), data.panel.decision_times)
back = data.to_long_panel()
print("back cols", list(back.columns), back.shape, panel.shape)
# round trip check on shared columns
m = panel.merge(back, on=["customer", "week"], suffixes=("", "_b"), how="outer", indicator=True)
print("merge indicator", m["_merge"].value_counts().to_dict())
for c in ["age", "eng", "offer", "active", "bought"]:
    if c + "_b" in m:
        a, b = m[c], m[c + "_b"]
        same = ((a == b) | (a.isna() & b.isna())).mean()
        print(f"roundtrip {c}: frac equal {same:.4f}", a.dtype, b.dtype)
# shuffled rows give same container
d2 = LongitudinalData.from_long_panel(panel.sample(frac=1, random_state=3), **design)
print("unit ids equal", np.array_equal(np.asarray(data.unit_ids), np.asarray(d2.unit_ids)))

kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
engaged = DynamicRegimen("engaged", each_node(lambda h, t: np.where(h[f"eng@{t}"] > 0, "offer", "none"), 3), rule_kind="known")
regs = {"never": ("none",) * 3, "always": ("offer",) * 3, "engaged": engaged}
long_res = LTMLE(regs, reference="never", n_folds=2, random_state=0, **kw).fit(data)
print(long_res.to_frame()[["estimand", "psi", "std_err", "support"]].to_string())
# study path with LongPanel
st = CausalStudy(panel, design=LongPanel(**design))
sres = st.estimate(RegimeContrast(regs, reference="never"), n_folds=2, random_state=0, **kw)
print(sres.to_frame()[["estimand", "psi", "std_err", "support"]].to_string())

# Refusals
def tryit(name, fn):
    try:
        fn(); print(f"REFUSAL MISSING: {name}")
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {str(e)[:160]}")
bad = panel.copy(); bad.loc[bad.index[5], "age"] = 99.0
tryit("baseline varies within unit", lambda: LongitudinalData.from_long_panel(bad, **design))
dup = pd.concat([panel, panel.iloc[[0]]])
tryit("duplicated unit-time", lambda: LongitudinalData.from_long_panel(dup, **design))
gap = panel[~((panel.customer == panel.customer.iloc[0]) & (panel.week == 20))]
tryit("gap", lambda: LongitudinalData.from_long_panel(gap, **design))
late = panel[~((panel.customer == panel.customer.iloc[0]) & (panel.week == 10))]
tryit("late entry", lambda: LongitudinalData.from_long_panel(late, **design))
strt = panel.assign(week=panel.week.map({10: "w10", 20: "w20", 30: "w30"}))
tryit("string times no times=", lambda: LongitudinalData.from_long_panel(strt, **design))
d3 = LongitudinalData.from_long_panel(strt, **{**design, "times": ["w10", "w20", "w30"]})
print("string times with times= ok", d3.panel.decision_times)
st_wrong = strt.assign(week=strt.week.map({"w10": "a", "w20": "c", "w30": "b"}))
d4 = LongitudinalData.from_long_panel(st_wrong, **{**design, "times": ["a", "c", "b"]})
print("declared order respected", d4.panel.decision_times)
outv = panel.copy(); outv.loc[outv.index[0], "bought"] = 1 - (outv.loc[outv.index[0], "bought"] or 0)
tryit("outcome varies within unit", lambda: LongitudinalData.from_long_panel(outv, **design))
nocens = panel.copy(); nocens["active"] = 1.0
tryit("stop with no censoring 0", lambda: LongitudinalData.from_long_panel(nocens, **design))
tryit("rule reads later node", lambda: LTMLE({"never": ("none",)*3, "peek": DynamicRegimen("peek", each_node(lambda h, t: np.where(h["eng@3"] > 0, "offer", "none"), 3), rule_kind="known")}, reference="never", n_folds=2, random_state=0, **kw).fit(data))
tryit("inline callable", lambda: LTMLE({"never": ("none",)*3, "x": ("offer", lambda h: np.where(h["eng@2"] > 0, "offer", "none"), "none")}, reference="never", n_folds=2, random_state=0, **kw).fit(data))
tryit("rule_kind None", lambda: DynamicRegimen("x", ("offer",)*3, rule_kind=None))
tryit("rule_kind estimated", lambda: DynamicRegimen("x", ("offer",)*3, rule_kind="estimated"))
const = panel.assign(offer=panel.groupby("customer")["offer"].transform("first"))
tryit("treatment constant within unit", lambda: LongitudinalData.from_long_panel(const, **design))
ev = panel.rename(columns={"eng": "eng@1"})
tryit("generated-name collision", lambda: LongitudinalData.from_long_panel(ev, **{**design, "time_varying": ["eng@1"]}))
tryit("no baseline", lambda: LongitudinalData.from_long_panel(panel, **{**design, "baseline": []}))
# numeric unit ids that are strings, NaN in eng at later node
nan_mid = panel.copy(); idx = nan_mid.index[(nan_mid.week == 20)][0]; nan_mid.loc[idx, "eng"] = np.nan
tryit("NaN in time-varying after first node", lambda: LongitudinalData.from_long_panel(nan_mid, **design))
lead = panel.copy(); lead.loc[lead.week == 10, "eng"] = np.nan
dl = LongitudinalData.from_long_panel(lead, **design)
print("leading missing ok; omitted:", dl.panel.omitted, dl.history_names(2))
