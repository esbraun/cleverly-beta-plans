from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/docs/technical-reference/longitudinal-tmle.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    "| the full-refit bootstrap and longitudinal sensitivity-bound estimation | not written yet | the bootstrap needs a resampling and replay contract. Sensitivity-bound estimation needs a sample estimator and sampling theory for its bound functionals |\n",
    "| longitudinal sensitivity-bound estimation | not written yet | a sample estimator and sampling theory for its bound functionals. [F16](../roadmap.md#f16-longitudinal-sensitivity-bound-estimation) holds the stop |\n",
)
sub(
    "| `alpha_sig=`, `simultaneous=`, `n_multiplier=`, `multiplier_kind=` | interval level, and the simultaneous bands across the reported regimens |\n",
    "| `alpha_sig=`, `simultaneous=`, `n_multiplier=`, `multiplier_kind=` | interval level, and the simultaneous bands across the reported regimens |\n"
    "| `n_bootstrap=`, `bootstrap_resampling=` | the full-refit bootstrap. [The bootstrap contract](#the-full-refit-bootstrap) states what each replicate resamples and refits |\n",
)
sub(
    "## Variations\n",
    r"""## Functionals of a fitted result

Each method below reads the influence curves of the reported estimates. Each one is an exact
delta-method or linear-functional computation, so it needs no new theory. Each derived estimate
takes the inference status, the covariance rule and the cluster unit of its inputs.

| method | value | influence curve |
| --- | --- | --- |
| `ratio(a, b)` | $\psi_a / \psi_b$, interval on the log scale | $IC_a/\psi_a - IC_b/\psi_b$ |
| `ratio(a, b, kind="or")` | the ratio of the odds, interval on the log scale | $IC_a/(\psi_a(1-\psi_a)) - IC_b/(\psi_b(1-\psi_b))$ |
| `ratio(a, b, view="survival")` | the ratio of $1 - \psi_a$ and $1 - \psi_b$ | the same curves after $\psi \mapsto 1 - \psi$ and $IC \mapsto -IC$ |
| `rmst(d, tau)` | $\tau - \sum_{t=1}^{\tau-1} F_d(t)$ | $-\sum_{t=1}^{\tau-1} IC_{F_d(t)}$ |
| `rmtl(d, tau, cause)` | $\sum_{t=1}^{\tau-1} F_{d,j}(t)$ | $\sum_{t=1}^{\tau-1} IC_{F_{d,j}(t)}$ |

The ratio curves are those of `lmtp_contrast(type = "rr")` and `type = "or"` in `lmtp` 1.5.4
(`R/contrasts.R`, lines 19 to 57). A ratio of two `ey_regimen`, `risk_regimen` or `cif_regimen`
levels at one cause and horizon takes the name `rr_regimen[a vs b @ t=h]`. The survival view
takes `survival_rr_regimen[...]`. The view is refused on an end-of-study fit, and on a fit that
declares two or more causes, for the reason `curve()` gives. An odds ratio of end-of-study means
needs a binary outcome. `concrete` reports a relative risk of cumulative incidence with a
linear-scale interval and no arm covariance. This package uses the joint curve and the log scale,
as `lmtp` does.

Let $T$ be the node of the first event, with $T = K + 1$ for a unit that is event-free through
node $K$. Then $\mathrm{RMST}_d(\tau) = E[\min(T^d, \tau)]$ for $2 \le \tau \le K + 1$. The
restricted mean time lost to cause $j$ is $E[(\tau - \min(T^d, \tau))\,\mathbb 1\{J = j\}]$.
Royston and Parmar (2013) define the RMST. Andersen, Hansen and Klein (2004) define the time lost
to one cause. The unit is the node index. For nodes $\Delta$ apart, the RMST in calendar time is
$\Delta \times \mathrm{RMST}$. On a competing-risk fit, $F_d$ is the sum of the cause-specific
incidences, so `rmst` needs every declared cause. `rmst` refuses a fit that omits a horizon below
$\tau$, an end-of-study fit, and a working-model fit.

`tests/unit/test_contrast_conveniences.py` checks each row on the exact laws. A four-node law in
`tests/studies/survival_grid_law.py` states the RMST truth by enumeration over the event times. It
sums no risk curve.

### The full-refit bootstrap

`LTMLE(n_bootstrap=B)` refits the whole estimator on `B` resamples. The contract is the table.

| question | contract |
| --- | --- |
| the unit | one row of the wide table: the whole trajectory of a unit, with its censoring and event nodes. A censored row and an event row resample as whole rows |
| a cluster | `bootstrap_resampling="auto"` resamples whole clusters when `id=` is declared. Each drawn occurrence gets its own cluster code. `"cluster"` without `id=` is refused before any learner |
| weights | the weights resample with their rows and are renormalized to mean one. They are not derived again |
| what a replicate refits | everything: the outer split, the treatment and censoring mechanisms, every backward regression and fluctuation for every regimen, cause and horizon, and the working-model projection. The replicate uses the same regimens, reference, horizons, bounds and learner specifications, with `simultaneous=False` |
| the outer split | a replicate draws its split from the fit's own `random_state`, as the point-treatment bootstrap does. Two copies of one unit can fall in different folds |
| what a replicate returns | the point estimate of every reported parameter |
| a failed replicate | it is dropped and counted in `n_failed`, and it is not drawn again. A resample that leaves a regimen with no followers fails |
| status | a replicate carries no status. The fit's status names the bootstrap columns. Under `few_cluster_plugin` the summary prints `bootstrap sd` and `percentile range` |
| replay | `truncation_curve()` does not rerun the bootstrap. Its check at the fitted bound compares the estimates without their bootstrap summaries |
| random draws | `run_bootstrap` spawns the stream from `random_state`. The stream draws nothing the fit uses, so every analytic field of the fit is unchanged. `tests/unit/test_ltmle_bootstrap.py` pins a committed `canonical-ltmle` row at `n_bootstrap=0` and at `n_bootstrap=2` |
| parallel layers | the replicates run in parallel over `n_jobs`, and each replicate fit runs with one worker |
| licensing scope | the [full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md) measures the percentile interval with correctly specified logistic and linear GLM nuisances at $n = 1000$. No result covers a data-adaptive nuisance. Cai and van der Laan (2020) is the warning for that case |

## Variations
""",
)
sub(
    "| several horizons, causes, regimens, and their contrasts | Theorem 3 for each parameter | each parameter has its own recursion on one shared split, and the report stacks their influence curves | a fixed-dimension stack by Cramér–Wold, then linearity or the delta method for each contrast | the survival-curve and competing-risk studies |\n",
    "| several horizons, causes, regimens, and their contrasts | Theorem 3 for each parameter | each parameter has its own recursion on one shared split, and the report stacks their influence curves | a fixed-dimension stack by Cramér–Wold, then linearity or the delta method for each contrast | the survival-curve and competing-risk studies |\n"
    "| ratios of regimen levels, RMST and RMTL | the stacked curves of the row above | a log ratio is a smooth function of two levels. RMST and RMTL are fixed linear combinations of the risks below the horizon | the delta method, and linearity | the ratio and RMST cells of the [full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md) |\n"
    "| the full-refit bootstrap | the estimator of each row above | refit the whole estimator on each resample | none for this estimator. The percentile interval is licensed only where the registered study measures it, with correctly specified GLM nuisances at $n = 1000$ | the bootstrap cells of the [full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md) |\n",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
