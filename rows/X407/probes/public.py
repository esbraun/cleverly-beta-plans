from collapse import *
from cleverly import CausalStudy, LongitudinalTreatment, RegimeMean

warnings.simplefilter("ignore")
if root.name == "x369":
    LTMLE._resolve_tilts = resolved
for declaration in [None, {"A1": {0: "P", 1: "P"}}]:
    for t in (T, S):
        nodes, c = mixed(t)
        try:
            study = CausalStudy(
                panel(),
                design=LongitudinalTreatment(
                    outcome="Y",
                    treatment=("A1", "A2"),
                    baseline=("W",),
                    time_varying=((), ()),
                    treatment_probabilities=declaration,
                ),
            )
            ident = study.identify(RegimeMean([DynamicRegimen("p", nodes)]))
            r = ident.estimate(
                method="tmle",
                outcome_learner=LinearRegression(),
                pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(),
                q_bounds=(-9.0, 9.0),
                n_folds=5,
                random_state=0,
            )
            print(est(r).psi, c)
        except Exception as e:
            print(type(e).__name__, str(e)[:220], c)
