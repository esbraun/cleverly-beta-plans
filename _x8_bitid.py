"""X8 one-off: dump every golden fit's full arrays (psi, curves, epsilon, targeted preds) for an exact pre/post comparison."""
import pickle, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
import cleverly
from tests.unit import _stratified_alternating_support as s
out = {}
f = s.frame()
for name, build in s.GOLDEN.items():
    r = build(f)
    out[name] = {
        "estimates": {k: (float(e.psi), np.asarray(e.influence_curve).copy()) for k, e in r.estimates.items()},
        "fluct": {g: (np.asarray(fl.epsilon).copy(), {a: np.asarray(v).copy() for a, v in fl.targeted.arms.items()}) for g, fl in r.fluctuations.items()},
    }
path = sys.argv[1]
if len(sys.argv) > 2 and sys.argv[2] == "compare":
    before = pickle.load(open(path, "rb"))
    worst = 0.0
    for name in before:
        b, a = before[name], out[name]
        assert set(b["estimates"]) <= set(a["estimates"]), (name, set(b["estimates"]) - set(a["estimates"]))
        for k, (psi, ic) in b["estimates"].items():
            worst = max(worst, abs(psi - a["estimates"][k][0]), float(np.max(np.abs(ic - a["estimates"][k][1]))))
        for g, (eps, arms) in b["fluct"].items():
            worst = max(worst, float(np.max(np.abs(eps - a["fluct"][g][0]))))
            for arm, v in arms.items():
                worst = max(worst, float(np.max(np.abs(v - a["fluct"][g][1][arm]))))
        print(name, "ok")
    print("MAX ABS DIFF", worst)
else:
    pickle.dump(out, open(path, "wb"))
    print("wrote", path, cleverly.__file__)
