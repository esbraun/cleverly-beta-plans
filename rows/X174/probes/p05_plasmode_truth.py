"""X174 p05: longitudinal plasmode truth and contrast sign (tmle 4b50873d).

(a) Sign: ate_regimen[never vs always] equals mean[never] - mean[always] on the fit, and the
    plasmode truth is levels[0] - levels[1] for the same label.
(b) Truth: law.truth (exact when enumerable, else Monte Carlo) against a brute-force average of
    forced-regimen draws (propensity forced to 1 or 0, censoring removed) from law.draw.
(c) One refute(plasmode) reading: truth, expectation, statistic.
"""
from __future__ import annotations

import dataclasses
import sys
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly.validation import GaussianAdjustmentOutcome, refute
from cleverly.validation._longitudinal_plasmode import LongitudinalPlasmodeLaw

C = "ate_regimen[never vs always]"
COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def main(n, draws, history_effect):
    frame = make_longitudinal(n=n, seed=11)[0]
    # A continuous outcome, so the Gaussian plasmode applies (plasmode refuses a binomial fit).
    frame["Y"] = frame["Y"] + np.random.default_rng(1).normal(0.0, 0.5, len(frame))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = LTMLE({"always": 1, "never": 0}, n_folds=1, random_state=3, simultaneous=False,
                    outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                    treatment_learner=LogisticRegression(max_iter=1000),
                    censoring_learner=LogisticRegression(max_iter=1000)).fit(frame, **COLS)
    print("estimands:", list(res.keys()) if hasattr(res, "keys") else res)
    names = [k for k in res.keys()]
    vals = {k: float(res[k].psi) for k in names}
    print({k: round(v, 5) for k, v in vals.items()})
    law = LongitudinalPlasmodeLaw.fit(res)
    proc = GaussianAdjustmentOutcome(history_effect=history_effect)
    regs = {r.label: r for r in res.config.regimens}
    print("enumerable:", law.enumerable)
    for lab, forced in (("always", 1.0), ("never", 0.0)):
        exact = law.truth(proc, regs[lab], draws=None if law.enumerable else 2000, seed=5)
        mc = law.truth(proc, regs[lab], draws=400, seed=7)
        forced_law = dataclasses.replace(law, censoring=tuple(None for _ in law.censoring))
        object.__setattr__(forced_law, "_propensity", lambda node, history, f=forced: np.full(history.shape[0], f))
        means = []
        for s in range(draws):
            panel = forced_law.draw(proc, seed=10_000 + s, name="p05")
            means.append(np.nanmean(np.asarray(panel.outcome, dtype=float)))
        means = np.array(means)
        bf, bse = means.mean(), means.std(ddof=1) / np.sqrt(draws)
        z = (bf - exact[0]) / np.sqrt(bse**2 + exact[1] ** 2)
        print(f"{lab}: truth={exact[0]:.5f} (se {exact[1]:.5f}) mc400={mc[0]:.5f} (se {mc[1]:.5f}) "
              f"brute={bf:.5f} (se {bse:.5f}) z={z:+.2f}")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = refute(res, estimand=C, tests=("plasmode",), random_state=1, simulated_outcome=proc)["plasmode"]
    print("plasmode fields:", {k: getattr(r, k, None) for k in
          ("statistic", "statistic_pvalue", "passed", "rung", "expectation")})
    print("detail:", r.detail[:600])


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]))
