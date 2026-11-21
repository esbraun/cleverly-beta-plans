# Review: shortening the survival-bootstrap studies (X6)

Reviewed: cleverly-tmle 551582c4 (vs a8e83edd), and plans `rows/X6/study-shortening.md` at f3c2c8c.
Checks run: `pytest -q -n 4 tests/unit/test_continuous_survival_bootstrap.py` (23 passed),
`tests/unit/test_documentation_prose.py` (25 passed), `python -m tests.prose` (no new
finding on the edited page). I also recomputed the gate and the futility table from the pilot,
and profiled replicate-shaped fits (n = 1,000, in sample, one thread).

## Part 1: code. Verdict: MERGE AFTER FIXES (small, docs/comments only; the logic is right)

The central claim holds. In `_target` (src/cleverly/survival/engine.py:1695-1797),
`variance` decides only whether `_Predictable` is added as a final-pass reader. `psi`,
`score` and `influence` come from the step passes (`_chunked.py:779-783`). The final pass
(`_chunked.py:792-805`) adds only `dlam/survival/incidence`, and engine.py:1729-1730 discards
those. `_Predictable` draws nothing from `rng`. The off-grid draws happen before the walk,
whatever the variance. Block size comes from `chunk_size(n, J, M)` (engine.py:1479), which
does not read the variance. `variance` changes only `resident_count`, which does not change the
result. `build_estimates` (result.py:946-973) uses `predictable` only for the SE and the
`covariance_rule` label. Support reads the IC `variance_rel_sd` under either variance.

1. **(a) Readers of `bootstrap.std_errors`: confirmed none besides the band.** The only reader in
   src is `bootstrap_band` -> `studentized_critical_value` (inference/bootstrap.py:627), which
   runs only under `simultaneous` (result.py:680-692). `to_frame`/`summary`/`plot` read `draws`
   only (`_summaries.replicate_rows`, line 388). `longitudinal/estimator.py:8042` belongs to a
   different estimator. Neither study module (tests/studies/continuous_survival_bootstrap*.py)
   reads it. The new `_replica` test also checks that a band fit keeps `switched`. OK.
2. **(b) Walk, stop rule, floors, off-grid share: independent of `variance`.** Confirmed (see
   above). One edge case: "every replicate bitwise unchanged" holds for each replicate that
   fits. Under the default (non-explicit) budget, a replicate's own memory check now predicts a
   smaller peak. So a replicate that would have been refused for memory could now fit, which
   changes the kept set. That is benign and only shrinks failures. Severity: info.
3. **(c) Memory budgeting is still conservative, but now over-predicts. Low.**
   `_memory_shape` passes `switched = self.variance == "switched"` (engine.py:1122), and
   `bootstrap_phase(switched)` sizes each replicate at the switched peak (`_memory.py:514-540`).
   Without a band the replicate now runs `influence_curve`, so the fit-level preflight can refuse
   a budget that the replicates would fit. The `influence_curve` hint in `check_memory`
   (`_memory.py:614-620`) then overstates the saving still available. `_replicate_budget`'s
   promise that a replicate never refuses its own budget still holds, because the IC peak is at
   most the switched peak. Fix: size the replicate phase with
   `switched and simultaneous` (pass the band flag into `bootstrap_phase`, or compute it in
   `_memory_shape`). `_plan_bootstrap` counts model fits only, so it is unaffected.
4. **(d) Tests: meaningful, with a real nonzero witness.**
   tests/unit/test_continuous_survival_bootstrap.py:241-251 asserts `plain.psi == estimate.psi`
   bitwise on each draw and stored SE == IC SE. The witness `any(plain SE != switched SE)` passes,
   so the fixture's curves are sparse enough for the switch to act. Mutation check: dropping
   the `if` makes the stored SE equal the switched one, which the witness catches. Forcing IC
   under a band fails the new test at :476-481. Gap (nit): only the in-sample path has a
   bitwise unit check. Cross-fitted rests on the note's manual 2 x 12 draws. One cross-fitted
   draw in the same test would close it cheaply.
5. **(e) Docs: the cost claim is overstated. Low, but fix before merge (CLAUDE.md: claims need
   evidence).** The docstring (engine.py:1009-1013) and the technical reference
   (docs/technical-reference/continuous-time-survival.md:261-264) both say "about three quarters
   of the cost". The note measures 1.24x in sample (cost 0.81) and 1.08x cross-fitted (0.93).
   Suggest "about a fifth less in sample, less when cross-fitted", or drop the figure. The
   technical-reference line also runs well past the page's wrap width (cosmetic).
6. **Public field semantics. Low.** `ContinuousSurvivalResult.bootstrap` (result.py:1135-1137)
   says each replicate holds the "standard error of each estimate". It is now the IC SE, while
   the fit reports the switched SE. `BootstrapResult.std_errors` (inference/bootstrap.py:164-167)
   already says "influence-curve standard error", which is now right without a band and wrong
   with one. Add one clause to the result docstring naming which SE is stored.

## Part 2: study design. Verdict: APPROVE WITH CHANGES

Lever 1 and the decision not to cut R are approved. Lever 3 is correctly not recommended.
Lever 2 (the futility look) should not be declared as written (findings 8 and 9). Either drop
it, or re-scope it as below.

7. **Arithmetic: verified.** 3,200 x 501 x 1.303 s = 579 CPU-h, and /1.24 = 468. 1,000 x 501 x
   3.46 s = 481, and /1.08 = 446. The totals, the B = 200 column (187, 179), 234, and the
   expected 333 to 454 (from 2,280 and 3,103 expected fits) all reproduce. I recomputed the
   critical count: the lower 99% CP limit is >= 0.90 at 2,924/3,200, plus 1,471/1,600,
   1,835/2,000 and 925/1,000. The plug-in family pass reproduces: 0.711 at 3,200, 0.308 at
   2,000, 0.012 at 1,000. My 20,000-run simulation reproduces every row of the futility table:
   0.95 -> (0, 1.000, 1.000); 0.925 -> (0.023, 0.910, 0.898, 3,163); plug-in -> (0.058,
   0.715, 0.705); Jeffreys -> (0.577, 0.153, 0.150, 2,278). The rule stops when a row's
   interim count is below 1,449 (0.9056).
8. **Futility stop conflicts with the project's coverage-reading rule. Medium-high.**
   guide/studies.md:107-108 says to confirm an under-coverage reading on at least 3,000 disjoint
   draws before narrating it. The look stops in exactly the case where the record will narrate
   under-coverage, and leaves 1,600 draws. Confirming then costs about as much as the fits the
   stop saved. The note's line that the red-cell reading is unchanged understates the cost.
   The reading is unchanged, but its resolution is halved. The declared diagnosis (paired
   coverage difference lower 99% limit above -0.025) on the weakest row (treated cause 2 at
   1.12, discordance 0.06, pooled difference -0.003) concludes with probability 0.85 at
   1,600 against 0.99 at 3,200. That makes a stopped run more likely to read the defect as the
   bootstrap's. The calibration table, which R = 3,200 was kept to resolve
   (tests/studies/continuous_survival_bootstrap.py:42-46), also loses that resolution. The
   saving is about 3% expected under the plug-in coverages. It is large only under the Jeffreys
   predictive, the world where the run is red and needs the most resolution.
9. **The note understates what implementing the look takes. Medium.** Seeding supports it:
   `replicate_seed` spawns on `(scenario, replicate)` (tests/studies/evidence/seeds.py:26-37),
   and per-replicate checkpoints exist (tests/studies/evidence/replication.py:12-14, 480-525).
   So a continued run equals the unstaged one. But the shared declared-run driver
   (tests/canonical/declared_run.py:144-202) has no staged or interim mode. It refuses every
   flag except `--output/--jobs/--fresh`, and `--replicates` is smoke-only (:205-230).
   `StudyRecord.replicates = 3,200`, and the verdict's failure worst case counts against
   `requested` (tests/studies/evidence/failures.py:438, 469-473). So a 1,600-row artifact
   must not be read with 1,600 "missing" fits. It needs a registry field for the look, a
   verdict path that reads a stopped record at its run size, fast-tier acceptance, and design-test
   coverage. That makes it a harness change plus a re-declaration with its own design review
   (guide step 2), not a driver tweak. Two further points: the look must wait for indices 0 to
   1,599, not the first 1,600 to finish (fit time could correlate with coverage), and it should
   count withheld fits as uncovered, as the gate does.
10. **The look's statistics are sound as far as they go.** A futility-only stop can only turn a
    pass into a red, so it cannot inflate a false pass. Every stop leaves a row below 1,471/1,600,
    so the declared CP gate at the stopped size also reads red, which keeps the two consistent.
    Caveats (low): the simulation treats the 12 rows as independent. The miss indicators
    correlate only weakly (mean pairwise 0.09). Resampling whole pilot replicate vectors gives
    P(stop) 0.059 and family pass 0.719/0.710, so the conclusion stands. The plug-in conditional
    power is slightly more aggressive than a Jeffreys predictive rule at 0.01, which stops below
    1,444 instead of 1,449. Also, the independent-row Jeffreys predictive (pass 0.15) does not
    shrink the worst rows toward the pooled 0.932, so it likely overstates the stop probability
    and the saving.
11. **B = 200 argument: correct, and not recommending it is right.** Endpoint SD is
    sqrt(p(1-p)/B)/phi(1.96): 0.189 at B = 200 and 0.120 at B = 500. Coverage loss is about
    1.96 phi(1.96) sigma^2: 0.0041 and 0.0016. The BCa z0 SE at B = 200 is about 0.089. All
    agree. One nit: the B-noise of the bootstrap SD does not fully average out. The SD has a
    systematic downward bias of about 1/(4B), which is 0.125% of the SE ratio at B = 200 and
    0.05% at 500. It is still negligible, but it is a bias, not noise.
12. **Not cutting R: right.** At the pilot's 0.9175 to 0.92 weakest rows, the CP floor needs a
    large R (family 0.31 at 2,000 and 0.01 at 1,000). The calibration reading's resolution is
    a second reason. The study's docstring line "The primary rule needs far fewer fits"
    (continuous_survival_bootstrap.py:45-46) is true only at coverage near 0.95, and the pilot
    contradicts it. Worth correcting at the next edit of that module.
13. **Missed lever: drop the whole final pass in replicates. Low-medium, bitwise.** A replicate
    returns only `psi`, the SE and `jump_bound_share` (engine.py:2543-2547). Its
    `off_grid_share` is never read, and its `rng` is not used after the off-grid draws (local
    to `_target`). With IC variance, the remaining final pass is the `_OffGrid.add` reader plus,
    when every block is kept, a whole-state rebuild (`_chunked.py:792`) whose output engine.py
    discards at once. In my profile of IC replicate-shaped fits, `_final_rows` takes about 7.6%
    of the fit, `_OffGrid.add` 3.6% of it. So a replicate flag that skips the off-grid reader
    and the all-kept final pass would save roughly 5 to 8% in sample (less cross-fitted). It
    would be bitwise neutral for every replicate psi, with the same kind of witness test as
    lever 1. The same discarded rebuild also runs on every ordinary fit when all blocks are
    kept, which is worth a look on its own.
14. **Other lever (info): an efficacy look with alpha spending** could stop green at 1,600 when
    every row clears a stricter interim CP limit. At true 0.95 nearly every run would stop
    early. It conflicts with keeping R = 3,200 for the calibration resolution, and it buys
    little at the pilot's 0.93. I mention it only so the choice is explicit, and do not
    recommend it.

Recommended changes to the note: drop lever 2, or re-scope it as a harness feature. A
re-scoped look would need a declared confirmation rule that meets guide/studies.md:107, an
interim read on indices 0 to 1,599 with failures counted as misses, and a design review.
Correct the "three quarters" cost figure. Add lever 13 as a bitwise follow-up.
