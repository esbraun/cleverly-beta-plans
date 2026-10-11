"""X15 implementation review probe 5: simulated confounding on the study law, known vs dropped."""

from __future__ import annotations

import warnings

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment, TMLEMethod
from cleverly.sensitivity import simulated_confounding
from cleverly.sensitivity.simulated_confounding import ConfounderStrengthGrid
from tests.studies import known_mechanism_law as law
from tests.studies.canonical_known_mechanism import OutcomeGLM

warnings.simplefilter("ignore")
frame = law.sample(2000, 11)
print("truth ate", law.truth(2)["ate"])
for label, learner in (("prior", DummyClassifier(strategy="prior")), ("logistic", LogisticRegression(max_iter=1000))):
    design = PointTreatment(
        outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), treatment_probabilities={0.0: "p0", 1.0: "p1"}
    )
    effect = CausalStudy(frame, design=design).identify(ATE())
    res = effect.estimate(
        TMLEMethod().with_overrides(
            outcome_learner=OutcomeGLM("wrong"), treatment_learner=learner, cross_fit=False, random_state=0
        )
    )
    out = simulated_confounding(
        res, "ate", grid=ConfounderStrengthGrid(treatment=(0.0, 0.01), outcome=(0.0,)), random_state=0
    )
    print(label, "known fit", round(res.estimates["ate"].psi, 4))
    print(out.to_frame()[["treatment_strength", "outcome_strength", "estimate", "displacement"]])
