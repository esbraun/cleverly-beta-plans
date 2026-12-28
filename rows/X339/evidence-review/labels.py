"""What a user sees today and what the support label rests on: python labels.py

Fits the study's own model (W by row), a site-only V and unequal weights at 32 and 60 clusters, in sample and stacked,
and prints each distinct support label, with its reasons and qualifiers, beside the inference status.
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np, sys, hard
from hard import *
from cleverly.effect_modification import EffectModification
def fit(d, stacked, **kw):
    return TMLE(outcome_learner=GLM(), treatment_learner=GLM(), estimands=None, simultaneous=False, random_state=1, cross_fit=stacked, **({"n_folds": 5} if stacked else {}), **kw).fit(d, outcome="Y", treatment="A", covariates=["W", "V"], id="id").single()
for J in (32, 60):
  for level in ("row", "site"):
    d = hard.make(np.random.default_rng([339, 5]), J, level)
    for stacked in (False, True):
        for nm, kw in (("logit", dict(msm=MSM(design=X, terms=("1", "a", "V", "aV"), design_kind="known", link="logit"))),
                       ("logit weights exp(W)", dict(msm=MSM(design=X, terms=("1", "a", "V", "aV"), design_kind="known", link="logit", weights=h, weights_kind="known"))),
                       ("logit MSM.linear", dict(msm=MSM.linear(modifiers=["V"], link="logit"))),
                       ("cate", dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference")))):
            f = fit(d, stacked, **kw); e = list(f.estimates.values())[-1]
            print(J, level, "stacked" if stacked else "in sample", nm, "|", {x.inference for x in f.estimates.values()}, {x.support.label for x in f.estimates.values()}, "|", str(getattr(e.support, "reasons", ""))[:700])
if "-v" in sys.argv:
    print(e.support); print(f.summary())
