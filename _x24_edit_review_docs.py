from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/inference.md",
    [
        (
            "| a baseline-stratum estimate | $J_s-2$, with $J_s$ the positive-mass cluster count of the stratum |\n",
            "| a baseline-stratum estimate | $J_s-2$, with $J_s$ the positive-mass cluster count of the stratum |\n"
            "| a fold-evaluated estimate over $V$ validation folds: the `cv_evaluation=True` report and the `fold_evaluated` report of `cv_targeting` | $\\min(J-2, J-V)$. Its variance centers the cluster totals in each fold, so it estimates one mean per fold and keeps $J-V$ degrees of freedom, the pooled within-group count |\n",
        ),
        (
            """cluster totals, whose classical reference has $J-1$ degrees of freedom. R `ltmle` uses $J-1$. So
$J-2$ is conservative by one degree of freedom here.""",
            """cluster totals, whose classical reference has $J-1$ degrees of freedom. R `ltmle` uses $J-1$. So
$J-2$ is conservative by one degree of freedom on the in-sample and stacked reports. A
fold-evaluated report has fewer degrees of freedom, $J-V$, and takes $\\min(J-2, J-V)$. An
implementation review measured the difference at 2 clusters per fold: at $J=10$ and $V=5$,
$t_{J-2}$ covered 0.935 and $t_{J-V}$ covered 0.955 over 1,500 draws.""",
        ),
        (
            """`FEW_CLUSTER_THRESHOLD` and `MINIMUM_INTERVAL_CLUSTERS` in `cleverly._inference_status` hold
the counts 40 and 4.""",
            """`FEW_CLUSTER_THRESHOLD` and `MINIMUM_INTERVAL_CLUSTERS` in `cleverly._inference_status` hold
the counts 40 and 10.""",
        ),
    ],
)
edit(
    "docs/technical-reference/cv-tmle.md",
    [
        (
            """A fold-evaluated fit with `id=` therefore needs at least 2 clusters in every validation fold.
`TMLE` raises `CapabilityError` before any learner when a realized or supplied fold holds 1.""",
            """The centered rule estimates one mean per fold, so its variance has $J-V$ degrees of freedom. Below
40 clusters a fold-evaluated estimate therefore takes a $t$ reference with $\\min(J-2, J-V)$
degrees of freedom ([few clusters](inference.md#few-clusters)).

A fold-evaluated fit with `id=` therefore needs at least 2 clusters in every validation fold, and
so does a fit with `targeting_scheme="fold"`, which builds each fold's estimate with a clustered
variance. `TMLE` raises `CapabilityError` before any learner when a realized or supplied fold
holds 1.""",
        ),
        (
            """| `cv_evaluation=True` with `id=` and a validation fold that holds 1 cluster | `CapabilityError` before any learner | "Request at most {J // 2} folds (CrossFitting(n_folds=...)), or use the stacked report (cv_evaluation=False, CrossFitting(fold_evaluation=False))." The message names the cluster count, the fold count and the fold. The fold-evaluated variance compares cluster totals inside each fold |""",
            """| `cv_evaluation=True` or `targeting_scheme="fold"` with `id=`, and a validation fold that holds 1 cluster | `CapabilityError` before any learner | "Request at most {J // 2} folds (CrossFitting(n_folds=...)), or use the stacked report (cv_evaluation=False, CrossFitting(fold_evaluation=False))." Under fold targeting the second remedy reads "one pooled fluctuation (targeting_scheme="pooled")". The message names the setting, the cluster count, the fold count and the fold. Each fold's variance compares cluster totals inside the fold |""",
        ),
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            """| `cv_evaluation=True` with `id=` when a validation fold holds 1 cluster | [the algorithm as implemented](cv-tmle.md#the-algorithm-as-implemented). The fold-evaluated variance takes the variance of the cluster totals inside each fold, and 1 total has none.""",
            """| `cv_evaluation=True` or `targeting_scheme="fold"` with `id=`, when a validation fold holds 1 cluster | [the algorithm as implemented](cv-tmle.md#the-algorithm-as-implemented). Each fold's variance takes the variance of the cluster totals inside the fold, and 1 total has none.""",
        ),
    ],
)
edit(
    "docs/roadmap.md",
    [
        (
            """| the fold-evaluated variance at few clusters per fold | a calibration result for the centered fold cluster variance. The package measures it and requires 2 clusters per fold |""",
            """| the fold-evaluated variance at few clusters per fold | a calibration result for the centered fold cluster variance. The package requires 2 clusters per fold and gives the report $\\min(J-2, J-V)$ degrees of freedom, the pooled within-fold count. The few-cluster study measures it at 2, 4 and 6 clusters per fold, beside a reported $J-2$ arm |
| a validation fold with a zero-mass cluster | none. The fold check counts every cluster label, and the degrees of freedom count only clusters with positive weight mass. A fold of one positive-mass cluster and one zero-mass cluster passes the check, and its variance reads one real total |""",
        ),
    ],
)
print("ok")
