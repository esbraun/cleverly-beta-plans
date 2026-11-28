"""Probe 9 (plan-f4-j4 rev 4): a fit of one level equals that level of the two-level fit.

Run from the cleverly-tmle root: PYTHONPATH=. .venv/bin/python <this file>.
Compares the level-0 result of TMLE.fit (both levels) with _prepare_shared(levels=(0.0,)) plus
_fit_single, and with TMLE.refit(intermediate_value=0.0), on the intact table and on probe 8 part 1."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
import tests.unit.test_learned_rule_intermediate as T
from cleverly.interventions import Static
f = T.cde_frame(800, 0).copy()
cases = {"intact": f.copy()}
g = f.copy(); g.loc[g.W2 == 1, "Z"] = 0; cases["W2=1 no Z=1"] = g
for name, fr in cases.items():
  for fit, kw in [({**T.FIT, "strata": ["W2"]}, dict(cv_evaluation=False)),
                  ({**T.FIT, "strata": ["W2"]}, dict(cv_evaluation=False, learned_rule=None, interventions=[Static(1)])),
                  (T.FIT, dict(cv_evaluation=True))]:
    if name != "intact" and "strata" not in fit: continue
    est = T.cde_tmle(**kw)
    both = est.fit(fr, **fit)
    prepared = both[0.0].data
    r = est._resolved(prepared)
    estimands = r._intermediate_preflight(prepared)
    shared = r._prepare_shared(prepared, (0.0,), estimands)
    one = r._fit_single(prepared, intermediate_value=0.0, shared=shared)
    ref = est.refit(prepared, intermediate_value=0.0)
    for k, e in both[0.0].estimates.items():
        print(name, kw.get("cv_evaluation"), "known" if "interventions" in kw else "learned", k,
              "shared-one diff", abs(one.estimates[k].psi - e.psi), "var diff", abs(one.estimates[k].variance - e.variance),
              "refit diff", abs(ref.estimates[k].psi - e.psi))
