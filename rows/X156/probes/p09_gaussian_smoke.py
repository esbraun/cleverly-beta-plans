"""X156 p09: C2 Monte Carlo smoke on the supported composition (T-point-shift-learned-density):
Gaussian outcome, density route, learned HistGradientBoosting density on 40 bins, cross-fitted
(3 folds), degree-2 outcome model, declared q_bounds. 200 replicates at n = 2,000, Shift(+0.5)
uncapped and capped at 1.5, and Scale(1.2). Alarm rule (plan C2): coverage below 0.90 or
|bias| above 4 MC SE and above 0.1 outcome SD.

Law: W ~ N(0, I2), A | W ~ N(0.5 W1 - 0.3 W2, 1), Y = 0.4 A + 0.075 A^2 + 0.5 W1 + N(0, 1),
so the outcome model is correct and the truth under a map d is E[0.4 d(A) + 0.075 d(A)^2 + 0.5 W1].
Run: python -I p09_gaussian_smoke.py [reps]
"""
import sys, os, warnings, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from joblib import Parallel, delayed
import _law as L

REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
N = 2000
LO, HI = -12.0, 12.0  # declared outcome range, wider than any draw at this n


def draw(n, seed):
    f = L.draw(n, seed)
    rng = np.random.default_rng(10_000 + seed)
    f["Y"] = 0.4 * f.A + 0.075 * f.A ** 2 + 0.5 * f.W1 + rng.standard_normal(n)
    return f


def maps():
    return {"+0.5": lambda a: a + 0.5,
            "+0.5 cap1.5": lambda a: np.where(a + 0.5 > 1.5, a, a + 0.5),
            "x1.2": lambda a: a * 1.2}


def truths():
    f = L.draw(4_000_000, 123)
    a, w1 = f.A.to_numpy(), f.W1.to_numpy()
    return {k: float(np.mean(0.4 * m(a) + 0.075 * m(a) ** 2 + 0.5 * w1)) for k, m in maps().items()}


def one(seed):
    warnings.simplefilter("ignore")
    from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
    from cleverly.interventions import Shift, Scale
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.linear_model import LinearRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures
    f = draw(N, seed)
    pols = [Shift(0.5, cap=None, name="+0.5"), Shift(0.5, cap=1.5, name="+0.5 cap1.5"), Scale(1.2, cap=None, name="x1.2")]
    r = CausalStudy(f, design=L.design()).estimate(
        MTP(pols), outcome_learner=make_pipeline(PolynomialFeatures(2), LinearRegression()),
        treatment_learner=HistGradientBoostingClassifier(max_depth=2, learning_rate=0.05, max_iter=200, l2_regularization=1.0),
        ratio="density", density_bins=40, n_folds=3, q_bounds=(LO, HI), random_state=seed)
    fr = r.to_frame()
    return {row.estimand: (row.psi, row.std_err, row.ci_lower, row.ci_upper, row.support) for row in fr.itertuples()}


if __name__ == "__main__":
    t0 = time.time()
    tr = truths()
    res = Parallel(n_jobs=4)(delayed(one)(s) for s in range(REPS))
    sd_y = float(np.std(draw(200_000, 999).Y))
    print(f"n={N} reps={REPS} wall={time.time() - t0:.0f}s outcome sd={sd_y:.3f}")
    for k, t in tr.items():
        key = next(e for e in res[0] if k in e)
        psi = np.array([r[key][0] for r in res]); se = np.array([r[key][1] for r in res])
        cov = np.mean([(r[key][2] <= t <= r[key][3]) for r in res])
        mcse = psi.std(ddof=1) / np.sqrt(len(psi)); bias = psi.mean() - t
        alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * sd_y)
        print(f"{k}: truth={t:.4f} mean={psi.mean():.4f} bias={bias:+.4f} mcse={mcse:.4f} sd={psi.std(ddof=1):.4f} "
              f"mean_se={se.mean():.4f} se/sd={se.mean() / psi.std(ddof=1):.2f} cov={cov:.3f} label={res[0][key][4]} "
              f"{'ALARM' if alarm else 'ok'}")
