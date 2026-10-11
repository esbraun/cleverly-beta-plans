from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    assert "\r\n" not in text, rel
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "technical-reference/longitudinal-tmle.md",
    [
        (
            """and `censoring_probabilities=` in `LTMLE.fit` or in `LongitudinalData.from_frame`. In the study
API, declare them with `LongitudinalTreatment(treatment_probabilities=...,
censoring_probabilities=...)`. A declared node fits no learner.
""",
            """and `censoring_probabilities=` in `LTMLE.fit` or in `LongitudinalData.from_frame`. In the study
API, declare them with `LongitudinalTreatment(treatment_probabilities=...,
censoring_probabilities=...)`. A time-to-event input declares its baseline mechanism as a level to
column mapping, in `LongitudinalData.from_time_to_event(treatment_probabilities=...)` or in
`TimeToEvent(treatment_probabilities=...)`. A declared node fits no learner, so the fold-support
check skips it.
""",
        ),
        (
            """value on an at-risk row is refused with the row count. A node may give an arm probability one, as a
SMART does for the units it does not re-randomize. A declared zero for the arm an at-risk unit took
is refused, because the data contradict it.
""",
            """value on an at-risk row is refused with the row count. A node may give an arm probability one, as a
SMART does for the units it does not re-randomize. A declared zero for the arm an at-risk unit took
is refused, because the data contradict it. A declared retention of zero for a unit that stayed is
refused for the same reason.

A declared zero can also leave a regimen unidentified. The fit refuses such a regimen before any
learner. The check reads the rows that followed the plan through the previous node and are at risk
at this one.

| node | refused when, on a row at risk under the plan |
| --- | --- |
| label or rule | the declared probability of the assigned arm is zero |
| known stochastic policy | the policy puts mass on an arm whose declared probability is zero |
| modified treatment policy | the policy sends a unit to a level whose declared probability is zero |
| declared censoring | the declared retention of a unit that took the plan's arm is zero |

No unit with such a history can follow the regimen, so its mean there would extrapolate the
outcome regression. The message names the regimen, the node and the row count.
`tests/unit/test_known_node_mechanisms.py` checks a SMART whose responders keep their first arm with
certainty: the regimen that switches them is refused, and `always` is fitted.
""",
        ),
        (
            """| static, dynamic and known stochastic plans, `msm=`, cross-fitting, clusters, survival and competing risks, `n_bootstrap=` | supported. A bootstrap replicate carries the declared values of its own rows |
| a continuous node | refused. A known density is not supported |
| a modified treatment policy at a declared node | refused. The policy's ratio numerator reads the mechanism at the levels the policy sends a unit to |

The nuisance report shows `LONGITUDINAL_KNOWN_MECHANISM` in place of each declared node's row.
""",
            """| static, dynamic and known stochastic plans, `msm=`, cross-fitting, clusters, survival and competing risks, held and time-to-event designs, `n_bootstrap=` | supported. A bootstrap replicate carries the declared values of its own rows |
| a modified treatment policy at a categorical declared node | supported. The ratio numerator $g^d_t(A_t\\mid H_t)$ reads the declared matrix by the discrete formula. A declared node is the degenerate estimate $g_n=g_0$, so the remainder, a product of the ratio error and the outcome error, is zero |
| a continuous node | refused. A known density is not supported |

The nuisance report shows `LONGITUDINAL_KNOWN_MECHANISM` in place of each declared node's row.
`LongitudinalConfig.known_factors` names the declared treatment and censoring columns, and the
summary prints them on one line.
""",
        ),
        (
            """regression with every factor declared returns the truth, with and without declared censoring. The
registered `known-node-mechanisms` study pairs the fit with R `ltmle` at a numeric `gform`.
""",
            """regression with every factor declared returns the truth, with and without declared censoring. It
also checks that a declared factor and a learner that returns it give one fit, for a modified
treatment policy, a held survival design, competing risks and a time-to-event container. The
registered `known-node-mechanisms` study pairs the fit with R `ltmle` at a numeric `gform`.
""",
        ),
    ],
)

edit(
    "technical-reference/point-treatment-tmle.md",
    [
        (
            """image. The curve is not the efficient one when the score is known. Hahn (1998) gives a smaller ATT
bound for a known propensity score than for an unknown one. The g-weighted plug-in
$P_n\\{g_0(\\bar Q^*_1-\\bar Q^*_0)\\}/P_n g_0$ attains it, and the package does not ship it.
""",
            """image. The curve is not the efficient one when the score is known. Hahn (1998) gives a smaller ATT
bound for a known propensity score than for an unknown one, as read from the abstract. By the
remainder algebra above, the g-weighted plug-in $P_n\\{g_0(\\bar Q^*_1-\\bar Q^*_0)\\}/P_n g_0$ has
the smaller curve. The package does not ship it.
""",
        ),
        (
            """`Stochastic(density_kind="known")` fit at $q_\\delta(g_0)$.
""",
            """`Stochastic(density_kind="known")` fit at $q_\\delta(g_0)$.

**Modified treatment policies.** A discrete `policies=` fit reads $g$ only in the ratio
$g^d/g$, and the plug-in reads the observed treatment. A declared $g_0$ is the degenerate estimate
$g_n=g_0$. The remainder is a product of the ratio error and the outcome error, so it is zero, and
the shipped curve at $(\\bar Q_\\infty,g_0)$ is exact. The fit evaluates the discrete formula at the
declaration. `tests/unit/test_known_treatment_mechanism.py` checks that the fit equals the fit
whose learner returns $g_0$, at two and three arms. `ratio="classifier"` learns the ratio, so it
is refused beside a declaration.
""",
        ),
        (
            """| the placebo refutation and simulated confounding | dropped, because a permuted or simulated treatment has a mechanism of its own. The refit estimates it, and the report says so |
""",
            """| the placebo refutation | dropped, because a permuted treatment has a mechanism of its own. The refit estimates it, and the report says so. The permuted treatment is independent of $W$, so the re-estimated null stays centred |
| simulated confounding | carried as the flipped mechanism. The flip of strength $s$ is independent of $W$, so the flipped treatment's mechanism is $g_s(a\\mid W)=(1-s)\\,g_0(a\\mid W)+s\\,g_0(1-a\\mid W)$. Each cell declares $g_s$, and its refit fits no treatment learner |
""",
        ),
        (
            """| `policies=` | `CapabilityError` | a modified treatment policy reads the mechanism in its estimand and in its ratio, and the known-mechanism translation is written for `incremental=` only |
""",
            """| `policies=` with `ratio="classifier"` | `CapabilityError` | the classifier learns the ratio that the declaration fixes. Pass `ratio="density"` |
""",
        ),
        (
            """| `DRTMLE(evaluation=...)` whose companion declares no mechanism | `CapabilityError` | the companion's mechanism must be its own declaration. Declare the same columns on it |
""",
            """| `DRTMLE(evaluation=...)` whose companion declares no mechanism | `CapabilityError` | the companion's mechanism must be its own declaration. Declare the same columns on an evaluation frame, or pass a `CausalData` companion that declares its own |
""",
        ),
    ],
)

edit(
    "technical-reference/scope-and-refusals.md",
    [
        (
            """| a declared known treatment mechanism beside `policies=`, a continuous treatment, or a modified treatment policy at a declared `LTMLE` node | [known treatment mechanism](point-treatment-tmle.md#known-treatment-mechanism). A known density is not supported, and the translation to a known stochastic regime is written for `incremental=` only. Each refuses before any learner. `tests/unit/test_known_treatment_mechanism.py` and `tests/unit/test_known_node_mechanisms.py` pin the texts |
""",
            """| a declared known treatment mechanism beside a continuous treatment or `policies=` with `ratio="classifier"`, and a declared `LTMLE` design that leaves a regimen unidentified | [known treatment mechanism](point-treatment-tmle.md#known-treatment-mechanism). A known density is not supported, and the classifier learns the ratio that the declaration fixes. A declared zero on the arm a regimen needs leaves no unit able to follow it. Each refuses before any learner. `tests/unit/test_known_treatment_mechanism.py` and `tests/unit/test_known_node_mechanisms.py` pin the texts |
""",
        ),
    ],
)
print("ok")
