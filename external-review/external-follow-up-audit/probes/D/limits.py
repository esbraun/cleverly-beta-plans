"""Public support metadata on six fixed cases and a neighboring control."""
import json
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import CTMLE, DRTMLE
from tests.studies.support_cases import frame
from tests.studies import canonical_ctmle_derivative as derivative

def glm():
    return LogisticRegression(max_iter=2000)

def dr(arms=2, mar=False, pooled=True):
    opts = dict(cross_fit=not mar, simultaneous=False, random_state=0,
                estimands=("ey", "ate") if arms==3 else ("ate",),
                outcome_learner=glm(), treatment_learner=glm(),
                reduced_outcome_learner=LinearRegression(),
                reduced_treatment_learner=glm(),
                reduced_mechanism_residual_learner=LinearRegression())
    if arms==3:
        opts.update(reference=0.0)
    if mar:
        opts.update(randomized=True, missingness_learner=glm(), n_multiplier=1000)
    elif pooled:
        opts.update(reduced_crossfit="pooled")
    return DRTMLE(**opts)

def inspect_fit(expected, make, arms=2, strata=False, mar=False):
    rec = dict(expected=expected, arms=arms, strata=strata, mar=mar, n=2000, seed=1,
               matches=[], estimates=[])
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            rec["phase"] = "fixture"
            data = frame(2000, seed=1, arms=arms, strata=strata, delta=mar, known=mar)
            roles = dict(outcome="Y", treatment="A", covariates=["W1","W2"])
            if strata:
                roles.update(strata=["V"], covariates=["W1","W2","V"])
            if mar:
                roles.update(delta="Delta", treatment_probabilities={float(i):f"p{i}" for i in range(arms)})
            rec["phase"] = "constructor"
            estimator = make()
            rec["phase"] = "fit"
            result = estimator.fit(data, **roles).single()
            rec["phase"] = "read"
            for name,e in result.estimates.items():
                s = e.support
                rec["estimates"].append(dict(name=name, row=s.row, label=s.label,
                      reason=s.reason, limits=s.limits, evidence=s.evidence,
                      inference=e.inference, supplied=bool(e.supplies_inference)))
                if s.row == expected:
                    rec["matches"].append(name)
            rec["phase"] = "matched" if rec["matches"] else "inconclusive"
        except Exception as exc:
            rec.update(error=type(exc).__name__, message=str(exc))
        rec["warnings"] = [[w.category.__name__,str(w.message)] for w in captured]
    print(json.dumps(rec, allow_nan=False), flush=True)


inspect_fit("D01", dr)
inspect_fit("D02", lambda: dr(3), arms=3)
inspect_fit("D03", dr, strata=True)
inspect_fit("D09", lambda: dr(3, mar=True), arms=3, mar=True)
inspect_fit("C02.greedy", lambda: CTMLE(strategy="greedy", reference=0.0,
            outcome_learner=glm(), treatment_learner=glm(), cross_fit=False,
            simultaneous=False, random_state=0, estimands=("ate",)), arms=3)
inspect_fit("C10.in_sample", lambda: derivative.estimator(lambdas=derivative.declared_pair()))
inspect_fit("D13", lambda: dr(pooled=False), strata=True)
