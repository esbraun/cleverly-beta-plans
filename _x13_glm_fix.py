from pathlib import Path

p = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13/tests/studies/fractional_glm.py")
s = p.read_text(encoding="utf-8")


def edit(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)


edit(
    """study that already fitted it fits the same numbers.  ``tests/canonical/provenance-revisions.md``
records that judgement for each study whose manifest predates the move.
\"\"\"
""",
    """study that already fitted it fits the same numbers.  ``tests/canonical/provenance-revisions.md``
records that judgement for each study whose manifest predates the move.

A fit whose coefficients do not converge in ``max_iter`` steps used to raise.  It now returns
its last iterate with :class:`QuasiBinomialSeparationWarning` when the deviance has converged
by R's ``glm.control`` rule, as R's ``glm`` returns its fit with a warning.  That is the
quasi-complete separation case: a covariate cell with no event, whose coefficient diverges
while the fitted values and the deviance settle.  Every fit that converged before takes the
same iterates and stops at the same step, because only the branch that raised changed.  A fit
whose deviance has not settled still raises.
\"\"\"
""",
)
edit("import math\nfrom typing import Any\n", "import math\nimport warnings\nfrom typing import Any\n")
edit("from scipy.special import expit\n", "from scipy.special import expit, xlogy\n")
edit(
    """class QuasiBinomialGLM(BaseEstimator):""",
    """#: R's ``glm.control(epsilon=)``: the relative deviance change at which ``glm`` stops.
DEVIANCE_EPSILON = 1e-8


class QuasiBinomialSeparationWarning(RuntimeWarning):
    \"\"\"The coefficients diverged while the deviance converged, so the last iterate is kept.\"\"\"


def deviance(target: np.ndarray, fitted: np.ndarray, weights: np.ndarray) -> float:
    \"\"\"The weighted binomial deviance of a fractional target, with ``0 log 0 = 0``.\"\"\"
    terms = xlogy(target, target) - xlogy(target, fitted)
    terms += xlogy(1.0 - target, 1.0 - target) - xlogy(1.0 - target, 1.0 - fitted)
    return float(2.0 * np.sum(weights * terms))


class QuasiBinomialGLM(BaseEstimator):""",
)
edit(
    """        for _ in range(self.max_iter):
            fitted = expit(design @ coefficient)""",
    """        previous = coefficient
        for _ in range(self.max_iter):
            previous = coefficient
            fitted = expit(design @ coefficient)""",
)
edit(
    """        else:
            raise RuntimeError("quasibinomial IRLS did not converge")
        self.coef_ = coefficient[1:][None, :]""",
    """        else:
            before = deviance(target, expit(design @ previous), weights)
            after = deviance(target, expit(design @ coefficient), weights)
            if abs(after - before) / (abs(after) + 0.1) >= DEVIANCE_EPSILON:
                raise RuntimeError("quasibinomial IRLS did not converge")
            warnings.warn(
                f"quasibinomial IRLS coefficients did not converge in {self.max_iter} steps, "
                "but the deviance did: quasi-complete separation, last iterate kept",
                QuasiBinomialSeparationWarning,
                stacklevel=2,
            )
        self.coef_ = coefficient[1:][None, :]""",
)
p.write_bytes(s.encode("utf-8"))
