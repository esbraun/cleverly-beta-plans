# X319 progress

## Current state

- State: implementation phase. The code of [plan.md](plan.md) rev 7 section 3 and the tests of sections 4 and 6 are written and pushed. Every test module that touches a projection was run once in batches and its failures were fixed.
- Branches: cleverly-tmle `claude/project-thread-95tudv`, based on main since X318 (#1300) merged. Plans: the same name.
- Open PRs: none. The cleverly-tmle PR opens when the study is read and registered.
- Running jobs: none.
- Open decisions: none that block. The choices the implementation made are listed in "Choices of the implementation".
- Other rows on the same files: X313 changes `inference/influence.py` and `inference/cluster.py` (arm estimates only), X299 and X237 share `estimators/base.py` (see the log of [row.md](row.md)), and X323 waits for this area. Whichever lands second merges main.
- Next step: the docs of plan section 7, then the base-against-head probes (plan section 8, step 3), the implementation review, the sizing pilot, the declaration and its design review, and a runner brief.

## Choices of the implementation

What the plan left open, or what the code does differently from it.

1. Each projection estimate carries `deciding`, one `DecidingCombination` per split. A contrast combines them, so it reads its own units. Inputs of different designs (blip nodes) read the smallest df.
2. The unestimable share is the larger of the share one unit sets alone and the share of a direction that no scored row reads.
3. A residual that no equation solved (`ScorePiece.solves=False`: SDR sums, continuous doses) has no pull and no cluster factor.
4. The marginal fluctuation of a stratified fit is a block for each fold and stratum, except for the marginal `effect_modification_ratio`. A stratum's estimates read a subset record.
5. No correction for jackknife or replicate-weight variances, or where the fit's status already withholds inference.
6. A combination of withheld coefficients is read on its own deciding units, so it can have an interval.
7. The hazard walk is one piece over all nodes and causes, with the multinomial event covariance. The projection is one piece over all causes.
8. A blip node has one correction for each cause. Rows that left before the node enter as fixed terms.
9. Bands: a clustered fit with a df never forms the default band. An unclustered one stops only the normal band. `band_reference="t"` gives each member its own t, capped at its deciding df.
10. A band over dense curve points reads only the supports of the dense coefficients.
11. On repeated fits a derived estimate takes the support of the split with the fewest deciding rows.
12. One row in each cluster gives the unclustered SE times `sqrt((n - 1)/n)`, not the identical interval of plan section 4, because the unclustered variance keeps its own divisor.
13. An empty arm-by-feature cell withholds the coefficients of a working model (`MSM`) that read it. The difference projection pools the arms in one contrast column, so nothing is withheld there.
14. The plain SNMM shares the count through `_projection_leverage.combination_df`. Its numbers move by less than 1e-14. [X327](../X327/scope.md) owns the rest.
15. The joint test at one term returns the coefficient's own p-value. `HeterogeneityTest.reference` names the reference used.
16. The working-model plot names the reason of a withheld level, which a coefficient's status does not show.
17. A noiseless outcome can withhold a coefficient, because no residual shows its variance. Accepted.
18. Memory guards count the leverage records. Measured peaks stay below the guards' predictions.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-24: pilot done ([results](pilot/results.md)): both defects confirmed on every projection estimator, and the corrected curve checked exactly. Plan rev 1 written.
- 2026-12-24: plan review 1: the correction and df are right, the hazard piece and the study laws were not. Rev 2 fixes both, matches the joint test's df, and was piloted on the new laws.
- 2026-12-24: plan review 2: the joint test's df failed beyond two terms, and two results skipped the kind rule. Rev 3 reads the joint statistic against its own working law and covers both.
- 2026-12-24: plan review 3: today's chi-square joint test over-rejects on dense fits too. Rev 4 reads every joint test against the new reference.
- 2026-12-24: plan review 4: which df the joint test's few-cluster rules read was open. Rev 5 names the design df.
- 2026-12-24: plan review 5: the bound on a tiny joint p-value was false, and `design_df` did not reach every test. Rev 6 fixes both.
- 2026-12-24: plan review 6: tiny tails underflow to a false zero error. Rev 7 fixes it, and a check of its lines says implement. Plan phase finished. X327 opened for the plain SNMM.
- 2026-12-24: implementation phase. The shared module, every family, the joint test, bands, labels, summaries, memory guards and their tests are written on cleverly-tmle `claude/project-thread-95tudv`.
