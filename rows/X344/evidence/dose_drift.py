"""X344: the drift of the dose-shift bound (cell O5's law) as its models gain columns, in SE.

PYTHONPATH=<cleverly-tmle> python dose_drift.py OUT.csv N NOISE DRAWS [MODEL] [ATOMS]
The law is tests.discrete_law_shift plus NOISE independent normal covariates, which both nuisances
fit. MODEL `pairs` is the study's learner (every pairwise product), `main` keeps the law's own cells
saturated and adds the noise as main terms; `outcome` gives `pairs` to the outcome model and keeps the noise out of the
density; `cubic` adds every product of three inputs to the outcome model. `drift` is an end's error less the sample mean of its exact influence
curve, over its standard error (as in X328's ovb_drift.py).
"""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity import omitted_variable as ov
from tests import discrete_law_shift as law
from tests.studies import sensitivity_limit_laws as laws

OUT, N, NOISE, DRAWS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
MODEL = sys.argv[5] if len(sys.argv) > 5 else "pairs"
D = np.array(law.SHIFTED)
ALPHA = law.clever_covariate(law.CAP)

def main_design(x):
    """The law's saturated pairs, and the noise covariates once. Covariates lead or follow."""
    x = np.asarray(x, float)
    # Noise columns are the only ones with more than ten distinct values.
    noise = np.array([len(np.unique(x[:50, j])) > 10 for j in range(x.shape[1])])
    if not hasattr(main_design, "mask") or main_design.mask.get(x.shape[1]) is None:
        main_design.mask = {**getattr(main_design, "mask", {}), x.shape[1]: noise}
    noise = main_design.mask[x.shape[1]]
    own = PolynomialFeatures(2, interaction_only=True, include_bias=False).fit_transform(x[:, ~noise])
    return np.hstack([own, x[:, noise]])

def without_noise(x):
    return main_design(x)[:, :-NOISE] if NOISE else main_design(x)

class Narrow(LogisticRegression):
    """The law's saturated density without the noise covariates, declared a fixed finite fit."""
    cleverly_learner_family = "donsker"
    def cleverly_design_columns(self, columns):
        return columns
    def fit(self, X, y, sample_weight=None):
        return super().fit(without_noise(X), y, sample_weight)
    def predict_proba(self, X):
        return super().predict_proba(without_noise(X))

def learner(density=False):
    if density and MODEL.startswith("narrow"):
        return Narrow(C=1e8, max_iter=2000, solver="newton-cholesky")
    if density and MODEL == "outcome":
        return make_pipeline(FunctionTransformer(without_noise), LogisticRegression(C=1e8, max_iter=2000, solver="newton-cholesky"))
    degree = 3 if MODEL == "cubic" and not density else int(MODEL[6:]) if MODEL.startswith("narrow") else 2
    head = (PolynomialFeatures(degree, interaction_only=True, include_bias=False) if MODEL != "main"
            else FunctionTransformer(main_design))
    return make_pipeline(head, LogisticRegression(C=1e8, max_iter=2000, solver="newton-cholesky"))

def one(seed):
    rng = np.random.default_rng([3441, seed, N, NOISE])
    f = laws.sample(laws.shift_exact_frame(), N, rng)
    noise = [f"V{i}" for i in range(NOISE)]
    f = pd.concat([f, pd.DataFrame(rng.normal(size=(N, NOISE)), columns=noise)], axis=1)
    main_design.mask = {}
    est = TMLE(outcome_learner=learner(), treatment_learner=learner(True), cross_fit=False, simultaneous=False,
               g_bounds=(.01, .99), random_state=0, density_bins=4,
               policies=[Shift(0.0, cap=law.CAP, name="natural course"), Shift(law.DELTA, cap=law.CAP, name="+1")])
    r = est.fit(f, outcome="Y", treatment="A", covariates=["W1", "W2", *noise], dose_atoms=law.DOSES).single()
    w = (f.W1 + 2 * f.W2).to_numpy(int); a = f.A.to_numpy(int); y = f.Y.to_numpy(float)
    q, al, moved = law.Q[w, a], ALPHA[w, a], ALPHA[w, D[a]]
    psi, s2, nu2 = laws.shift_terms("+1"); nat = laws.shift_terms("natural course")[0]
    rows = []
    for name, tgt, n2, phi in (
        ("ey_policy[+1]", psi, nu2, al * (y - q) + law.Q[w, D[a]] - psi),
        ("ate_policy[+1 vs natural course]", psi - nat, nu2 - 1, al * (y - q) + law.Q[w, D[a]] - y - (psi - nat))):
        scale = np.sqrt(s2 * n2)
        phi_b = (n2 * ((y - q) ** 2 - s2) + s2 * (2 * moved - al ** 2 - nu2)) / (2 * scale)
        rows.append(dict(estimand=name, strength=0.0, end="point", drift=r[name].psi - tgt - phi.mean(), sd=phi.std() / N ** .5))
        for cy, cd in ((.03, .03), (.3, .2)):
            s = np.sqrt(cy * cd / (1 - cd))
            b = ov.omitted_variable_bounds(r, name, cf_y=cy, cf_d=cd, level=.95)
            for side, end, lim in ((-1, "lower", b.ci_lower), (1, "upper", b.ci_upper)):
                c, t = phi + side * s * phi_b, tgt + side * s * scale
                rows.append(dict(estimand=name, strength=round(s, 4), end=end, drift=getattr(b, end) - t - c.mean(),
                                 sd=c.std() / N ** .5, covered=float(side * (lim - t) >= 0), licensed=b.limit_reading.licensed))
    return [dict(n=N, noise=NOISE, model=MODEL, seed=seed) | x for x in rows]

if __name__ == "__main__":
    start = time.time()
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        rows = pd.DataFrame([x for found in pool.imap_unordered(one, range(DRAWS)) for x in found])
    rows.to_csv(OUT, index=False)
    rows["z"] = rows.drift / rows.sd
    g = rows.groupby(["estimand", "strength", "end"]).agg(z=("z", "mean"), se=("z", "sem"), cov=("covered", "mean"), lic=("licensed", "mean"))
    print(f"n={N} noise={NOISE} {MODEL} draws={DRAWS} {time.time()-start:.0f}s"); print(g.round(4).to_string(), flush=True)
