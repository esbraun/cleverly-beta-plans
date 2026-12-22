<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqVS185KeD8BYn7KynJYmMuK)_

## What this changes

A clustered interval describes a population of clusters. If treatment works only in some kinds of cluster, a sample can miss them, and the interval is then short and off target with nothing in the data to show it. Every clustered interval, band and p-value now states that condition. The summary's new `cluster_population` note counts the clusters that could have shown such a difference (those with observed outcomes in the treatment group that has the fewest), gives the share of the population that a kind of cluster can make up and still be absent from 1 in 20 samples, and quotes the lowest coverage measured in simulation.

No estimate, standard error, interval, reference, floor or support label changes. Read `src/cleverly/_support.py` (`CLUSTER_POPULATION`) first, then `sampled_clusters` in `src/cleverly/inference/cluster.py`.

## Evidence

- `tests/unit/test_cluster_population.py`: the condition appears once on each surface, and is absent from an unclustered or replicate-weight fit, moves no interval, and the count is right by arm, stratum, weight, missing outcome, regimen and censoring.
- Study `clustered-site-composition` (new, `reporting`, 270,000 property fits): where a tenth of the clusters respond to treatment, the 95% interval covers 0.876 to 0.939 of the time for the average effect and the treated mean at 26 to 104 clusters. In five of 104 cells the exact 99% lower end of coverage is below the 0.90 floor, each as declared before the run, and `X238-rare-clusters` owns them. Where half or all clusters respond, coverage is 0.947 or more. The readings are stated limits of `T11.in_sample`, `T11.stacked` and `T12`.

Edits to shared tests: `test_support_label.py`, `test_support_surfaces.py`, `test_outcome_tail.py` and `test_outcome_tail_grid.py` pin the new texts, and `tests/tiers.py` lists the new design test. `test_support_surfaces.py` also gains a test that an outcome condition stays the reason of a label it alone caused. `support_dispositions.ROW_STUDY` now maps a study to a tuple of studies, and `test_support_dispositions.py` reads it so.

## Docs

`docs/user-guide/inference.md` and `docs/technical-reference/inference.md` gain a section each. The output, longitudinal, data-design, scope, exceptions, plots, sensitivity, validation, results and roadmap pages link them.

Docs-waiver: docs/development/pull-requests.md: routed through tests/tiers.py, whose only change is one new design test
Docs-waiver: docs/development/testing-strategy.md: routed through tests/tiers.py, whose only change is one new design test
Docs-waiver: docs/technical-reference/adaptive-iptw.md: its cluster rules, floors and references are unchanged
Docs-waiver: docs/technical-reference/blip-projections.md: its cluster variance and references are unchanged
Docs-waiver: docs/technical-reference/conditional-effects.md: its cluster variance, tests and floors are unchanged
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: its cluster rules are unchanged, and inference.md owns the condition
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: its cluster rules are unchanged, and inference.md owns the condition
Docs-waiver: docs/technical-reference/replicate-weights.md: replicate variance does not carry the condition and is unchanged
Docs-waiver: docs/technical-reference/structural-dynamic-effects.md: its cluster floors and references are unchanged
Docs-waiver: docs/user-guide/assessment.md: no check, threshold or printed verdict it describes changes
Docs-waiver: docs/user-guide/conditional-effects.md: its Status line and label rules are unchanged, and inference.md owns the note
Docs-waiver: docs/user-guide/longitudinal-estimators.md: its cluster limits are unchanged, and longitudinal.md links the condition
Docs-waiver: docs/user-guide/longitudinal-plans.md: the support labels it explains do not change, and longitudinal.md links the condition
Docs-waiver: docs/user-guide/rank-exposures.md: ranking, adjustment and the experimental threshold are unchanged
Docs-waiver: smallest_arm: internal helper on a result's cluster count, never called by a user

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4bkcLw1xoqa4zXE4M9
