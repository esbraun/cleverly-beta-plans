### Known stochastic policies

A plan node can hold a known policy density instead of a label or a rule. The unit then draws its
arm at that node with probability $q_t(a \mid H_t)$. Write the node as a
`Stochastic(q, name, density_kind="known")` inside a `DynamicRegimen`:

```python
import numpy as np
import pandas as pd

from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen


LEVELS = ["high", "low", "standard"]  # each node's levels, sorted


def first(history):
    return np.tile([0.5, 0.25, 0.25], (len(history), 1))


def second(history):
    # Draw the first node's arm again with probability one half.
    drawn = pd.get_dummies(history["A1"]).reindex(columns=LEVELS, fill_value=0)
    drawn = drawn.to_numpy(dtype=float)
    return 0.5 * drawn + 0.25 * (1.0 - drawn)


mix = DynamicRegimen(
    "mix",
    (
        Stochastic(first, "first", density_kind="known"),
        Stochastic(second, "second", density_kind="known"),
    ),
)
```

The density function receives the policy frame: the history $[W, L_1, \ldots, L_t]$ and the
earlier treatments as labels. It never receives $A_t$, a censoring indicator, or a later column.
It returns one column per level in `treatment_levels[t - 1]` order, or a dataframe whose columns
are the levels. `resolve_plans` evaluates it once, before any learner. A density that is one-hot
on every reachable row resolves as the rule it equals, and `config.policy_point_mass_nodes` names
that node.

Write $\pi_t(a \mid h)$ for the node's intervention density. The table gives each part of the
estimator at the two kinds of node.

| part | label or rule node | policy node |
| --- | --- | --- |
| $\pi_t(a \mid h)$ | $1\{a = d_t(h)\}$ | $q_t(a \mid h)$ |
| rows that stay on the plan | the rows whose observed arm is the assigned arm | the rows whose observed arm has $q_t > 0$ |
| node regression | covariate history, on the rows that stay on the plan | one fit with the current arm and the arms of earlier policy nodes as columns, predicted at every level |
| value carried to node $t - 1$ | $Q^*_t(H_t)$ | $\sum_j q_t(j \mid H_t)\, Q^*_t(j, H_t)$ |
| clever covariate | $1 / \operatorname{bound}(\prod_{s \le t} g_s c_s)$ | $\prod_{s \le t} \pi_s(A_s \mid H_s) / \operatorname{bound}(\prod_{s \le t} g_s c_s)$ |
| fluctuation | intercept, offset $Q_t$ at the observed arm, loss weight $w R_t$ | the same, and every level's prediction moves by the same $\epsilon_t$ |

The influence curve is the integrated one:

$$
D^*(O) = \bar Q^*_1(H_1) - \Psi + \sum_{t=1}^{T} R_t\,\{Z_t - Q^*_t(A_t, H_t)\},
$$

with $\bar Q^*_1$ the carried value at node 1 and $R_t$ the clever covariate. The fluctuation is
the `ltmle::UpdateQ` placement. It is also the `lmtp` placement in `R/tmle.R`, where the natural
prediction is the offset and the shifted prediction takes the same coefficient.

The mechanism is evaluated at the observed history at a policy node. `g_bounds` bounds the
cumulative denominator only, with its `CalcCumG` meaning. The numerator is at most one, so
$R_t \le 1/\text{lower}$. A side effect follows: when $\prod q$ and $\prod g c$ are both below the
lower bound, the bound shrinks a moderate ratio. At $\prod q = \prod g c = 0.001$ and a lower bound
of 0.01, the ratio is 1 unbounded and 0.1 bounded. `share_truncated` counts denominator truncation,
so a truncated cell need not carry a large ratio.

The base result is Díaz, Williams, Hoffman and Schenck (2023). The table gives each step of the
extension and the condition it reads.

| item | statement |
| --- | --- |
| base result | Section 2, journal page 849, admits a random regime $d(a_t, h_t, \varepsilon_t)$ whose randomizer is drawn independently across units and of $U$, with a law that does not depend on $P$. The section places $\varepsilon_t$ in $L_t$. Theorem 3, page 853, then covers the estimator that records the randomizer |
| step | the integrated estimator above. Its curve is $E[D_{aug} \mid O]$, the conditional expectation of the Theorem 3 curve given the data without the randomizer. Its remainder is the conditional expectation of the Theorem 3 remainder. The Eligibility rule lists this step as the chain rule with a known weight |
| conditions met by construction | no $Q_t$ reads a randomizer; each ratio reads its own node only; the randomizers are independent across nodes; $q_t$ reads $H_t$ only |
| identification | sequential exchangeability, consistency, and positivity $g_t c_t > 0$ wherever $q_t > 0$. The policy history excludes $A_t$, so Assumption 2 suffices and Assumption 3 is not needed |
| inherited conditions | the Theorem 3 rate condition, bounded ratios, and a policy density known and fixed before the fit (`density_kind="known"`) |

The same construction runs on every composition the fit supports. The table gives each one and
its evidence.

| composition | what changes | evidence |
| --- | --- | --- |
| cross-fitting | each fold's untargeted recursion carries the fold's policy mean. The parent stitches the held-out per-level predictions, and the pooled fluctuation moves them | `tests/unit/test_pooled_longitudinal_policy_targeting.py` recomputes the stitch by hand and holds three mutations |
| censoring, survival, competing risks | the pseudo-outcome is unchanged and composes the carried policy mean | exact-law curves on the survival and competing-risk laws in `tests/unit/test_influence_gateaux_longitudinal_policy.py` |
| observation weights | the weight enters every regression and the loss weight, never $R_t$ | the weighted exact law in the same file |
| clusters | the split, the inner groups, the cluster-summed curve and the status are target-agnostic | `tests/e2e/test_ltmle_multivalue.py` |
| `msm=` over policy cells, in sample and cross-fitted | the stacked fluctuation moves each policy cell's per-level predictions along that cell's block of the design | `tests/unit/test_longitudinal_policy_msm.py`, at one and at five folds |
| contrasts, bands, `longitudinal_truncation_curve` | none; they read the stacked curves and the frozen plans | `tests/unit/test_longitudinal_policy_plumbing.py` replays a policy fit |

A level that the policy can draw at an at-risk row must also appear among the rows the node is
fitted on. Otherwise its design column is all zero, and the regression extrapolates where no
residual of the curve can see it. `LTMLE.fit` refuses that sample before any learner, per outer
training fold.

A deterministic rule receives the history frame, which holds no earlier treatment. A rule that
must read an arm drawn at an earlier policy node, such as "continue the arm drawn at the first
node", is a one-hot `Stochastic` node that reads the policy frame. It resolves as that rule.

Two neighbouring targets are outside this section. The table names the owner of each.

| target | why it is not a known policy | owner |
| --- | --- | --- |
| a policy that reads the natural value $A_t$, such as a categorical modified treatment policy | its ratio reads the fitted mechanism, and identification needs Assumption 3 | [X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) part (b) |
| a policy density that depends on $P$, such as an incremental odds tilt | page 850 records that multiply robust estimation "is not generally possible" for such a regime; the curve needs a mechanism-derivative term | [X19](../roadmap.md#x19-incremental-interventions-over-time) |

`tests/unit/test_influence_gateaux_longitudinal_policy.py` holds the exact-law evidence. The point
estimate and the curve equal the g-formula of
`tests/discrete_law_longitudinal_policy.py` and its Gateaux derivative to $10^{-10}$, on mixed
plans in both orders and on a partial-support policy. Mutations M1 to M9 each move the estimate
or the curve by more than $10^{-4}$. A misspecified initial fit gives every node a coefficient above
0.05 and pins the per-level update. A one-hot policy is its rule bit for bit. On an augmented law
that records a uniform randomizer, the integrated curve is the mean of the recorded curve over the
randomizer, and its variance is smaller.

The registered study `stochastic-categorical-ltmle` pairs the in-sample fit with R `lmtp` 1.5.4.
`lmtp` takes one shifted value per unit, so `tests/canonical/lmtp_policy_adapter.R` realises each
policy by copying every unit four times. Copy $c$ takes its shifted arm from row $c$ of the node's
allocation table, and every policy probability is a multiple of one quarter. The pre-declaration
smoke run paired the policy mean to $1.5 \times 10^{-10}$ against a gate of $10^{-6}$.
