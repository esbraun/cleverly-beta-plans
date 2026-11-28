"""Probe 8 (plan-f4-j4 rev 3): a level fit with an empty (arm, Z = z) cell.

Run from the cleverly-tmle root: PYTHONPATH=. .venv/bin/python <this file>.
Part 1: stratum W2 = 1 holds no Z = 1 row (review r2 finding 2). Part 2: no strata, no (A = 1, Z = 1) row."""
print("== part 1: stratified, W2 = 1 has no Z = 1 row")
import warnings; warnings.simplefilter("ignore")
import numpy as np
import tests.unit.test_learned_rule_intermediate as T
from cleverly.interventions import Static
f = T.cde_frame(800, 0).copy()
f.loc[f.W2 == 1, "Z"] = 0
print("rows W2=1:", int((f.W2==1).sum()), "Z=1 there:", int(((f.W2==1)&(f.Z==1)).sum()))
fit = {**T.FIT, "strata": ["W2"]}
for extra in [{}, {"interventions":[Static(1)]}]:
  for z_known in [None]:
    try:
        res = T.fit_cde(f, fit, cv_evaluation=False, **extra)
        for z in (0.0, 1.0):
            r = res[z]
            for k, e in r.estimates.items():
                print(z, k, round(e.psi,4), e.support.label, None if e.ci is None else tuple(round(c,3) for c in e.ci))
            eps = r.fluctuations["regime"].epsilon if "regime" in r.fluctuations else None
            print("  eps", np.round(np.asarray(eps),4) if eps is not None else None)
    except Exception as ex:
        print("raised", type(ex).__name__, str(ex)[:300])
# known rule CDE (non-learned) same data, stacked strata
from cleverly.interventions import Rule
try:
    res = T.fit_cde(f, fit, cv_evaluation=False, learned_rule=None, interventions=[Static(1)])
    for k,e in res[1.0].estimates.items(): print("known", k, round(e.psi,4))
except Exception as ex:
    print("known regime fit raised", type(ex).__name__, str(ex)[:300])
print("== part 2: unstratified, no (A = 1, Z = 1) row")
import tests.unit.test_learned_rule_intermediate as T
f = T.cde_frame(800, 0).copy()
f.loc[f.A == 1, "Z"] = 0
print("A=1,Z=1 rows:", int(((f.A==1)&(f.Z==1)).sum()))
try:
    res = T.fit_cde(f, T.FIT, cv_evaluation=False)
    for z in (0.0, 1.0):
        for k, e in res[z].estimates.items():
            print(z, k, round(e.psi,4), None if e.ci is None else tuple(round(c,3) for c in e.ci))
except Exception as ex:
    print("raised", type(ex).__name__, str(ex)[:400])
