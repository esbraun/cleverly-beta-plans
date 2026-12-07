"""X177 review 2: PositivityReport grading at its band edges, and BalanceRow / TimeBalanceRow
field docs against the frame columns."""
import dataclasses, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import positivity_report, covariate_balance, BalanceRow, TimeBalanceRow
from cleverly.sensitivity import positivity as P
warnings.simplefilter("ignore")
rng = np.random.default_rng(0); n = 2000
w = rng.normal(size=n); a = (rng.random(n) < 1 / (1 + np.exp(-w))).astype(float)
f = pd.DataFrame({"W": w, "A": a, "Y": a + w + rng.normal(size=n)})
res = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-30., 30.), random_state=0, estimands=("ate",)).fit(f, outcome="Y", treatment="A").single()
rep = positivity_report(res)
print("STRAIN", P.STRAIN_SHARE, "SERIOUS", P.SERIOUS_SHARE)
for frac in (P.STRAIN_SHARE, np.nextafter(P.STRAIN_SHARE, 1), P.SERIOUS_SHARE, np.nextafter(P.SERIOUS_SHARE, 1)):
    loads = {k: {**v, "clipped_fraction": 0.0} for k, v in rep.group_score_load.items()}
    r2 = dataclasses.replace(rep, truncated={**rep.truncated, "fraction": float(frac)}, group_score_load=loads, mechanisms={})
    print(f"fraction {frac!r}: severity {r2.severity}; summary header result line:", [l for l in str(r2.summary()).splitlines() if "Result" in l][0].strip()[-45:])
# combined row reads the same grade
row = res.diagnostics.capability("support") if hasattr(res.diagnostics, "capability") else None
print("severity", rep.severity, "verdict starts:", rep.verdict()[:60] if callable(rep.verdict) else rep.verdict[:60])
bf = covariate_balance(res, draws=0).to_frame()
fields = [f.name for f in dataclasses.fields(BalanceRow)]
print("BalanceRow fields not in frame:", [x for x in fields if x not in bf.columns], "frame cols not fields:", [c for c in bf.columns if c not in fields])
doc = BalanceRow.__doc__
print("BalanceRow fields without a doc entry:", [x for x in fields if f"{x} :" not in doc])
tdoc = TimeBalanceRow.__doc__; tf = [f.name for f in dataclasses.fields(TimeBalanceRow)]
print("TimeBalanceRow fields without a doc entry:", [x for x in tf if f"{x} :" not in tdoc])
