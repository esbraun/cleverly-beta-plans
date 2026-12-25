<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqYRcAnGTaLPycFnooHYrDKZ)_

## What this changes

A clustered fit with few effective clusters in an arm got an interval that was too wide, because the leverage factor of independent rows was read on clusters. This change gives clustered point TMLE its own rule. It scales only the residual part of each arm by the level that the clusters' own leverage implies, and it reads a Student t whose degrees of freedom follow the clusters that decide the estimate. Unclustered intervals do not change.

It also fixes three things found on the way. A fold-evaluated attributable fraction now reads each fold's own slope. The sparse-arm label of a repeated fit reads every draw. A post-fit contrast matches the fitted one after repeated splits.

Read `src/cleverly/inference/cluster.py` first, then "Clustered arm estimates" in `docs/technical-reference/inference.md`.

Row: X313

## Evidence

- New study `clustered-arm-reference`: 253 of 254 gates pass. The SE ratio is 0.974 to 1.032 on every law, against 1.118 to 1.227 under the replaced rule. The one red cell, an ATT where one cluster holds nearly the whole reference arm, was declared before the run. It is published as failed, accepted as a named exception, and owned by `X313-one-cluster-arm` under F44.
- Limits the study states: at high cluster counts, with the treatment assigned by cluster, the ATT covers 0.92 to 0.94 and the arm means 0.936 to 0.940 on two laws.
- Regenerated: `clustered-unequal-cvtmle` (all green), `clustered-few-cluster-tmle` (all green), `clustered-site-composition` (seven reds, two more than before, all predicted; the lowest coverage is 0.866, 0.876 before), `few-cluster-floor-stacked` (12 reds against 44, all at 4 and 5 clusters, below the shipped floor of 9; the interval on equal clusters now covers 0.927 to 0.933 at 6 to 9 clusters, where it covered above that before), `few-cluster-arm-means` (123 reds against 246, none of them a positive cell at or above a shipped floor; at those floors the arm means cover 0.915 to 0.954), `few-cluster-floor-tmle` (59 reds against 117, none a positive or control cell at or above a shipped floor; from those floors to 10 clusters the intervals cover 0.922 to 0.956), `few-cluster-fold-variance` (green from the shipped floor of 4 training clusters; three cells below it are red), `sparse-arm-support` (all gates pass, which closes the exception that 0.2.12 shipped with; its share bar no longer covers the law with the treatment assigned by cluster, where the old average would still miss, and the page says so).
- Reruns that land after this merge: `few-cluster-point-estimands`, listed in `tests/canonical/reruns-pending.md`. Its committed cells still read the wider interval, and `X313-few-cluster-width` owns them.
- Shared tests and lists edited: the memory budget, the red-cell ledger and its exception list, the support dispositions, the study registry, the method-evidence tests, the asymmetric and interval audits, the study seed roots and the tiers.
- Few-cluster coverage falls, by design, because the old intervals were too wide. From the shipped floors to 10 clusters the ATE intervals cover 0.927 to 0.956 and the arm means 0.915 to 0.954. The studies declare a bound of 0.90. Each page names the cells that newly fail; all of them lie below a shipped floor, are controls that a law cannot make fail, or are pooled comparisons with another interval.
- A contrast now refuses a gradient that is not finite. Before, it returned an interval of `nan`.
- Every regenerated study ran `python -m tests.canonical.<study>.regenerate` as declared, on the seeds of its last run. Point estimates did not move. `sparse-arm-support` ran under its own revised declaration.

## Docs

Docs-waiver: docs/development/pull-requests.md: the pull request procedure does not change
Docs-waiver: docs/development/testing-strategy.md: only a new study joins an existing tier
Docs-waiver: docs/user-guide/assessment.md: names no clustered interval rule or its values
Docs-waiver: docs/user-guide/results-assessment.md: no result field or method that it names changes
Docs-waiver: docs/user-guide/sensitivity.md: states no clustered degrees of freedom or multiplier

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes (CI)
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI; the changed areas passed locally)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aQB11BApLGSV9KDD2
