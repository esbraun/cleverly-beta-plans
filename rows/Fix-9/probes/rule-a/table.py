"""Rule (a), the one-sided observed bound, on impl-review-4's cases.  Kinds: ``a`` (the branch
code), ``parent`` (both sides of the observed range, 9debbd19's rule), ``inf`` (cf1fc429's
rule: +-inf without a declaration) and ``declared`` where a support exists."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import cleverly.interventions.policy as pm
from tests.unit import test_classifier_policy_steps as t
from tests import mtp_density_tails_law as law
from cleverly.data import CausalData
from cleverly.interventions import Shift, Support
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
REAL = pm._policy_steps
INF = np.inf
def make(kind):
    def build(b, frame, n, bounds, observed, atoms=()):
        if bounds is not None or kind == "a":
            return REAL(b, frame, n, bounds, observed, atoms)
        if kind == "inf":
            return REAL(b, frame, n, (np.full(n, -INF), np.full(n, INF)), observed, atoms)
        nat = np.asarray(observed, float)
        def steps(dose, rows, fold, train):
            lo, hi = nat[train].min(), nat[train].max()
            return REAL(b, frame, n, (np.full(n, lo), np.full(n, hi)), observed, atoms)(dose, rows, fold, train)
        return steps
    return build
def run(kind, data, pol):
    pm._policy_steps = make(kind)
    try:
        return PolicySet.evaluate_by_classifier((pol,), data, t.Logit(), make_folds(data.n, 5, random_state=0)).ratio[:, 0]
    finally:
        pm._policy_steps = REAL
K = ("a", "parent", "inf")


def main():
    K = ("a", "parent", "inf")
    for k in K:
        vals = []
        for d in range(5):
            pm._policy_steps = make(k)
            try:
                rn, r0 = t._held_out_maximum(d); vals.append(round(rn / r0, 3))
            finally:
                pm._policy_steps = REAL
        print("W11b r_n/r0", k, vals, flush=True)
    def cd(frame, cov=("W1", "W2"), support=None):
        data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=list(cov), treatment_kind="continuous")
        return data if support is None else data.with_dose_declarations(support)
    for case, pol, shift in (("G", Shift(1.0, cap=None), 1.0), ("Gneg", Shift(-1.0, cap=None), -1.0), ("T_und", Shift(1.0, cap=law.HIGH), None), ("S", Shift(1.0, cap=None), 1.0)):
        name = {"Gneg": "G", "T_und": "T"}.get(case, case)
        res = {k: [] for k in K}; res["declared"] = []; bottom = {k: [] for k in K}
        for d in range(10):
            frame = law.draw(name, 2000, 555000 + d); w1, w2, a, _ = law.columns(frame)
            r0 = law.r0("T", a, w1, w2) if case == "T_und" else law.pdf(name, a - shift, w1, w2) / law.pdf(name, a, w1, w2)
            for k in K:
                rn = run(k, cd(frame), pol); res[k].append(float(np.sqrt(np.mean((rn - r0) ** 2))))
                if case == "T_und": bottom[k].append(float(np.median((rn - r0)[a < law.LOW + 1])))
            if case == "T_und":
                rn = run("a", cd(frame, support=Support(law.LOW, law.HIGH)), pol); res["declared"].append(float(np.sqrt(np.mean((rn - r0) ** 2))))
        extra = "  bottom bias med " + " ".join(f"{k} {np.median(v):+.3f}" for k, v in bottom.items()) if case == "T_und" else ""
        print(case, "  ".join(f"{k} med {np.median(v):.4f} mean {np.mean(v):.4f}" for k, v in res.items() if v) + extra, flush=True)
    res = {k: [] for k in K}; res["declared"] = []; low = {k: [] for k in K}
    for d in range(10):
        rng = np.random.default_rng(d); n = 2000
        w = rng.uniform(0, 1, n); rate = 1 + 0.5 * w; a = rng.exponential(1 / rate)
        frame = pd.DataFrame({"W": w, "A": a, "Y": rng.normal(a + w)})
        r0 = np.where(a >= 0.5, np.exp(rate * 0.5), 0.0)
        for k in K:
            rn = run(k, cd(frame, ("W",)), Shift(0.5, cap=None)); res[k].append(float(np.sqrt(np.mean((rn - r0) ** 2)))); low[k].append(float(np.mean(rn[a < 0.5])))
        rn = run("a", cd(frame, ("W",), Support(0.0, np.inf)), Shift(0.5, cap=None)); res["declared"].append(float(np.sqrt(np.mean((rn - r0) ** 2))))
    print("Exp", "  ".join(f"{k} med {np.median(v):.4f} mean {np.mean(v):.4f}" for k, v in res.items()) + "  mean r_n on a<0.5 " + " ".join(f"{k} {np.mean(v):.3f}" for k, v in low.items()), flush=True)


if __name__ == "__main__":
    main()
