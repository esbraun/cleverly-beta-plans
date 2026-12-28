import sys, warnings, json

warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
sys.path.insert(1, ".")
from tests.unit.test_asymmetric_default import _frame
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly

print(cleverly.__file__)
out = {}
for seed in (8, 13, 17):
    for binary in (True, False):
        for cf in (True, False):
            data = _frame(seed, binary=binary)
            if not binary:
                data["Y"] = data.Y.clip(-10, 20)
            fit = (
                TMLE(
                    q_bounds=None if binary else (-10, 20),
                    outcome_learner=LogisticRegression() if binary else LinearRegression(),
                    treatment_learner=LogisticRegression(),
                    simultaneous=False,
                    cross_fit=cf,
                    n_folds=3,
                    random_state=0,
                )
                .fit(data, outcome="Y", treatment="A", covariates=["W"])
                .single()
            )
            for name, e in fit.estimates.items():
                out[str((seed, binary, cf, name))] = [
                    float(x).hex() for x in (e.psi, e.std_error, *e.ci)
                ]
if sys.argv[1] == "src":
    before = json.load(open("../tmp/bits.json"))
    print(len(out), [k for k in out if out[k] != before[k]])
else:
    json.dump(out, open("../tmp/bits.json", "w"))
