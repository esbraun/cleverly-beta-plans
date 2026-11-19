"""Time one classifier-route fit, single-threaded, on the tree whose src is first on sys.path.

Usage: python timing.py {point|seq} <repeats>.  ``point``: law G of mtp-density-tails (n = 2,000,
saved draw), Shift(+1), linear outcome, the default classifier stack, five outer folds, q_bounds (-1000, 1000) as the study.  ``seq``:
the sequential-pricing renewal fit of seed 1000 (the page's fit).  Prints each repeat's seconds
and the estimates in full precision.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys, time, warnings
from pathlib import Path
import pandas as pd
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent


def point():
    from sklearn.linear_model import LinearRegression
    from cleverly.estimators import TMLE
    from cleverly.interventions import Shift
    frame = pd.read_parquet(HERE / "law_g_n2000.parquet")
    est = TMLE(policies=(Shift(1.0, cap=None),), outcome_learner=LinearRegression(), treatment_learner=None,
               ratio="classifier", cross_fit=True, n_folds=5, q_bounds=(-1000.0, 1000.0), max_iter=100, tol=1e-10,
               simultaneous=False, random_state=0)
    result = est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
    result = result.single() if hasattr(result, "single") else result
    return {k: (e.psi, e.std_error) for k, e in result.estimates.items()}


def seq():
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler
    from cleverly import (CausalStudy, CrossFitting, LongitudinalTreatment, ModelSpec,
                          RegimeContrast, Runtime, Targeting, TMLEMethod)
    from cleverly.datasets import PRICE_BANDS, PRICE_PLANS, make_sequential_pricing, pricing_protocol
    frame, _ = make_sequential_pricing(10_000, seed=1000)
    design = LongitudinalTreatment(outcome="renewed", treatment=[f"price_{k}" for k in (1, 2, 3)],
                                   baseline=["usage"], time_varying=[[f"engaged_{k}"] for k in (1, 2, 3)],
                                   continuous_treatment=PRICE_BANDS)
    ratio_model = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(),
                                LogisticRegression(C=1e6, tol=1e-8, max_iter=100_000, random_state=42))
    method = TMLEMethod(models=ModelSpec(outcome_learner=LogisticRegression(max_iter=1000, random_state=42),
                                         pseudo_learner=LinearRegression(), treatment_learner=ratio_model,
                                         ratio="classifier"),
                        targeting=Targeting(), cross_fitting=CrossFitting(enabled=False),
                        runtime=Runtime(random_state=1000, n_jobs=1))
    result = (CausalStudy(frame, design=design, protocol=pricing_protocol())
              .identify(RegimeContrast(PRICE_PLANS, reference="natural_prices")).estimate(method=method))
    return {k: (e.psi, e.std_error) for k, e in result.estimates.items()}


if __name__ == "__main__":
    import cleverly
    kind, repeats = sys.argv[1], int(sys.argv[2])
    if len(sys.argv) > 3 and sys.argv[3] == "nosteps":
        # The fits' steps(False) switch, on both callers: no step columns reach the classifier.
        from cleverly.interventions import policy as policy_module
        from cleverly.longitudinal import sequential as sequential_module
        policy_module._policy_steps = lambda *args, **kwargs: None
        sequential_module._policy_steps = lambda *args, **kwargs: None
        print("step columns switched off")
    print("cleverly from", Path(cleverly.__file__).parent)
    fn = {"point": point, "seq": seq}[kind]
    for i in range(repeats):
        t = time.perf_counter(); out = fn(); dt = time.perf_counter() - t
        print(f"{kind} repeat {i}: {dt:.2f} s")
    for k, (psi, se) in out.items():
        print(f"  {k}: psi {psi!r} se {se!r}")
