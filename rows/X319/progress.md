# X319 progress

## Current state

- State: implementation phase. Code, tests and docs are written. Implementation reviews [1a](impl-review-1a.md) to [6](impl-review-6.md) and the independent review are fixed. Reviews 5 and 6 also cover the study's declaration. The sizing pilot is [read](sizing/reading.md) and the sizes are set.
- Branches: cleverly-tmle `claude/project-thread-95tudv`. Plans: the same name.
- Open PRs: none. The cleverly-tmle PR opens when the study is read and registered. Its body is drafted in [pr-body.md](pr-body.md).
- Running jobs: the study `projection-thin-cells`, four cloud shards by [study/brief.md](study/brief.md) at `b5268477`. Checkpoints: plans branches `claude/x319-projection-thin-s1-ckpt` to `-s4-ckpt`.
- Open decisions: none that block.
- Other rows on the same files: X313 changes `inference/influence.py` and `inference/cluster.py` (arm estimates only), X299 and X237 share `estimators/base.py` (see the log of [row.md](row.md)). Whichever lands second merges main.
- Next step: when all four shards report, restore them, run `--merge` at `b5268477` under Python 3.13.18 and the lock's versions, read the gates by the declared reading, then register (plan section 8).
- Registration so far (cleverly-tmle branch, after `b5268477`): descriptions, registry entry, the kind `wald_t` of `T49.known`, support case, audit label, evidence tests and the study page without results (`RESULT-PENDING`). Still to do with the artifacts: `T_REFERENCE_CELLS` from `counts.csv`, `cluster_limits.py` if it asks, `memory_budget.py`, `clause-bindings.csv`, the audit screens, the validation grid row, `index.md`, `evidence.md`, `method-benchmarking.md` line 139, and the row table of `conditional-effects.md`.
- Probes: done. 22 studies move and stand ([reading.csv](probes/reading.csv), rows and notes written by [ledger.py](probes/ledger.py)). The largest median SE shift is 2.4%, no interval is lost and no gate limit is crossed. `few_cluster_point_estimands` is pending a rerun already ([reading](probes/few-cluster-reading.md)).
- To file at the close: with `targeting_scheme="fold"`, a fold that holds no row of a projection feature raises a raw `LinAlgError` ([review 4](impl-review-4.md), 2).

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
13. An empty arm-by-feature cell withholds the coefficients of a working model (`MSM`) that read it. The difference projection pools the arms in one contrast column, so its empty cells are found by a scan of the patterns, on a saturated basis only (`empty_cells`). A cell counts as empty when one stratum leaves it empty. A targeting fold does not count, because it lacks an arm by chance.
14. The plain SNMM shares the count through `_projection_leverage.combination_df`. Its numbers move by less than 1e-14. [X327](../X327/scope.md) owns the rest.
15. The joint test at one term returns the coefficient's own p-value. `HeterogeneityTest.reference` names the reference used.
16. The working-model plot names the reason of a withheld level, which a coefficient's status does not show.
17. A noiseless outcome can withhold a coefficient, because no residual shows its variance. Accepted.
18. Memory guards count the leverage records. Measured peaks stay below the guards' predictions.
19. A withheld estimate keeps the status it had in `design_status`, which a contrast of it reads.
20. The joint reference draws over every fitted coefficient and then selects the tested ones (independent review, finding 2).
21. Silent cells (plan rev 8): a coefficient of a longitudinal working model that only separated or lone silent cells set is withheld (`constant_cells`).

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
- 2026-12-24: implementation reviews 1a, 1b, 2 and 3 and the independent review. Every finding is fixed with a test that fails without the fix. The last ones: the joint test left the untested intercept out of its law and rejected up to 7% at 5%, and an empty arm-by-level cell kept a supported interval. The study is written and the brief of its sizing pilot is ready.
- 2026-12-24: implementation review 4 checked the fixes and found one minor point, fixed. Main merged; X299's chi-square witness in `test_projection_wald.py` now reads the joint law. `d36fd988` is pinned for the sizing pilot, and 13 of its blocks started from that commit.
- 2026-12-24: every registered study on the changed path was refitted in pairs at `ecf4ec94` and `f419db36` or `d36fd988`. No rerun is needed. The `recorded-before.md` rows and notes are on the branch.
- 2026-12-24: the sizing pilot is read. `rows_competing` showed an older gap: a survival working model gave a narrow interval to a coefficient of a cell without an event. The library now withholds it (plan rev 8), and review 5 corrected the rule. The refits of 16 longitudinal studies hold no such cell, so none reruns ([probe](probes/silent_cell_probe.py)). Sizes set, misses 0.076.
- 2026-12-24: review 6 found that the separation rule ran out of memory from 30,000 rows. Fixed and checked by a second reviewer. Main merged, 8,805 affected tests pass, `b5268477` pinned. A declared shard started from that commit, was stopped, and resumed from a restored pack.
