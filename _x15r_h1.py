"""H1 edits for the X15 post-run review. Run from the worktree root."""

from pathlib import Path


def ed(path, pairs):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a))
        s = s.replace(a, b)
    p.write_bytes(s.encode("utf-8"))


ed(
    "docs/technical-reference/point-treatment-tmle.md",
    [
        (
            r"""With $g=g_0$ the remainder $P_0\{(g-g_0)/g\,(\bar Q-\bar Q_0)\}$ is zero. The estimate is then
consistent for any limit $\bar Q_\infty$ of the outcome regression. Its influence curve is
exactly $D^*(\bar Q_\infty,g_0)$. Moore and van der Laan (2009), Section 2, state the consistency.
Their Section 5 states that inference with the true mechanism is not conservative. The table gives
the curve each fit reports.""",
            r"""The claims of this paragraph hold when every mechanism the fit divides by is declared. For a
point treatment, that is complete data with no `intermediate=`. With $g=g_0$ the remainder
$P_0\{(g-g_0)/g\,(\bar Q-\bar Q_0)\}$ is zero. The estimate is then consistent for any limit
$\bar Q_\infty$ of the outcome regression. Its influence curve is exactly
$D^*(\bar Q_\infty,g_0)$. Moore and van der Laan (2009), Section 2, state the consistency.
Their Section 5 states that inference with the true mechanism is not conservative. The table gives
the curve each fit reports.""",
        ),
        (
            r"""| arm means, ATE, RR, OR, PAR, PAF, regimes, MSMs, a controlled direct effect, missing outcomes | the ordinary curve at $g_0$, which is the exact influence curve | Moore and van der Laan (2009), Sections 2 and 5 |""",
            r"""| arm means, ATE, RR, OR, PAR, PAF, regimes and MSMs, on complete data | the ordinary curve at $g_0$, which is the exact influence curve | Moore and van der Laan (2009), Sections 2 and 5 |
| missing outcomes (`delta=`) and a controlled direct effect (`intermediate=`) | the ordinary curve at $g_0$ and at the estimated second mechanism. The declaration replaces the treatment mechanism only. The observation mechanism $\hat\pi$, or the intermediate mechanism $\hat q_z$, is still estimated. The remainder is the product of that mechanism's error and the outcome error, so the ordinary TMLE conditions apply. The interval is established when both are consistent at a product rate. It is not established for a wrong outcome regression | the missing-outcome and controlled-direct-effect contracts above |""",
        ),
        (
            r"""| the declared design mechanism | an interval that is not conservative, for any outcome learner |""",
            r"""| the declared design mechanism, on complete data with no `intermediate=` | an interval that is not conservative, for any outcome learner |""",
        ),
    ],
)

ed(
    "docs/user-guide/data-design.md",
    [
        (
            r"""- Every method divides by the declared probabilities and fits no treatment learner. The estimate
  is then consistent for any outcome learner, and the interval is not conservative.""",
            r"""- Every method divides by the declared probabilities and fits no treatment learner. On complete
  data, the estimate is then consistent for any outcome learner, and the interval is not
  conservative. With missing outcomes, the fit still estimates the missingness mechanism, and the
  outcome learner must also be consistent.
  [Known treatment mechanism](../technical-reference/point-treatment-tmle.md#known-treatment-mechanism)
  gives each case.""",
        ),
    ],
)

ed(
    "docs/technical-reference/inference.md",
    [
        (
            r"""A fit on data that declares its treatment mechanism reads the same rule. Its curve is evaluated at
the declared $g_0$, where it is the estimator's exact influence curve for any outcome regression.
The interval is therefore not conservative. An estimated mechanism gives the ordinary curve at""",
            r"""A fit on data that declares its treatment mechanism reads the same rule. Its curve is evaluated at
the declared $g_0$. When every mechanism the fit divides by is declared, as for a complete-data
`TMLE`, the curve is the estimator's exact influence curve for any outcome regression. The
interval is therefore not conservative. A fit that still estimates a second mechanism, such as
the missingness mechanism of `delta=`, needs that mechanism and the outcome regression both
consistent. Under the `"Q"` guard, `DRTMLE` reports the curve at its fluctuated mechanism
([DR-TMLE contract](dr-tmle/theorem.md#a-known-treatment-mechanism)). An estimated mechanism
gives the ordinary curve at""",
        ),
    ],
)

ed(
    "src/cleverly/estimators/tmle.py",
    [
        (
            r"""            :meth:`~cleverly.data.CausalData.from_frame` are read too.  With a known
            mechanism the estimator is consistent for any outcome learner and its interval is
            not conservative (Moore and van der Laan 2009, Sections 2 and 5).  The declaration is""",
            r"""            :meth:`~cleverly.data.CausalData.from_frame` are read too.  On complete data with
            no ``intermediate=``, a known mechanism makes the estimator consistent for any
            outcome learner and its interval not conservative (Moore and van der Laan 2009,
            Sections 2 and 5).  With ``delta=`` or ``intermediate=`` the second mechanism is
            still estimated, and the ordinary TMLE conditions apply.  The declaration is""",
        ),
    ],
)

ed(
    "src/cleverly/data/known_mechanism.py",
    [
        (
            r"""that known mechanism instead of an estimate of it.  With :math:`g = g_0` the TMLE remainder
:math:`P_0[(g - g_0)/g \cdot (\bar Q - \bar Q_0)]` is identically zero, so the estimator is
consistent for any outcome-regression limit and its influence curve is
:math:`D^*(\bar Q_\infty, g_0)` exactly (Moore and van der Laan 2009).""",
            r"""that known mechanism instead of an estimate of it.  When every mechanism a fit divides by is
declared (a complete-data point TMLE, or an LTMLE with every node factor declared), the
remainder is identically zero.  For a point treatment it is
:math:`P_0[(g - g_0)/g \cdot (\bar Q - \bar Q_0)]` at :math:`g = g_0`.  The estimator is then
consistent for any outcome-regression limit and its influence curve is
:math:`D^*(\bar Q_\infty, g_0)` exactly (Moore and van der Laan 2009).  A fit that still
estimates a second mechanism, such as the missingness mechanism of ``delta=``, keeps the
ordinary conditions for that mechanism and the outcome regression.""",
        ),
    ],
)
print("ok")
