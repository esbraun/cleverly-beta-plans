# X130 A3 implementation review 3: the framework registration and its primary phase

Reviewed: `claude/project-thread-vt4nh2-a3` in `/home/user/tmle-a3`, head ad666333d. The commits are:

- 372f9ecf4: the merge of main's Part B;
- 67fabc7f7: the committed run and its properties adapter;
- c850de139: the record module and the primary phase;
- ad666333d: prose.

The run is at 59462249 and is not re-reviewed here. Its rules were reviewed in review 2, and every one held.

**Verdict: fix first.** The fix is a declaration edit of a few lines to the record module, with no code logic change, and then the primary can run. The adapter, the seeds, the scope and the merge are sound. The issue is P1: the binomial primary row is likely to come out red (about 40% to 50%), and its route is not declared before the run.

## Checks run

- **Targeted tests:** 336 passed in total.
  - 125 in `test_learner_assessment_reassignment_run.py`, `test_reassignment_pilot.py` and `test_reassignment.py`.
  - 211 in `test_learner_assessment.py`, `test_learner_assessment_dose.py`, `test_learner_assessment_reassignment_design.py` and `test_check_summaries.py`.
- **Property files regenerated in a scratch directory.** Both are byte-identical to the committed ones (`cmp` on `properties.csv` and `property-replicates.parquet`).
- **Primary smoke:** `smoke_primary(3)` ran six fits with no error, about 2.7 s per fit. 2,000 fits come to about 1.5 CPU-h, which agrees with the declared ~1.4.
- **Expected primary readings,** computed from the study's own measurements of the two pipelines on the real law and from the reassignment readings (below).

## Is the primary phase meaningful?

**What its rows claim.** `reference=None`, so `equivalence.csv` stays header-only, as in Part A. Each scenario gets one `summary.csv` row and one `performance-tests.csv` row under the default `Margins()`, all at 99% confidence:

- the bias CI lies within 0.25 empirical SD;
- the two-sided Clopper-Pearson lower bound of the coverage is at least 0.90;
- the SE-ratio CI lies inside [0.80, 1.20].

These rows say nothing about the reassignment verdict, and no primary could. What they establish is that the pipeline each family's size claim rests on is actually valid on the real law. That matters: a false-alarm gate is only a size cell if its pipeline is valid, so the row is a meaningful anchor and not decoration.

- **For L1 P-ok2 at n = 1000,** the row adds evidence the run lacked. Its entry simulation ran only at n = 4000; the n = 1000 value is the pilot's recorded entry.
- **For L2 P-ok3 at n = 4000,** it replaces the pilot's recorded entry (R = 2000, a different implementation) with one from the library itself.

**P-ok2's product bias at n = 1000: not a concern.** The pilot's direct simulation read +0.116 SD at n = 1000 with an SE ratio of about 0.97 (`RECORDED_ENTRIES`). The run's entry at n = 4000 read +0.082 SD with an SE ratio of 0.89 and coverage of 0.917. The reassignment readings agree: bias 0.069 / 0.090 SD and SE ratio 0.995 / 0.894 at n = 1000 / 4000. The bias does not grow from 1000 to 4000; the SE ratio is what degrades. At n = 1000:

- expected coverage is about 0.941 (from bias 0.116 and SE ratio 0.97), which passes the 0.90 floor with probability about 0.98;
- the bias equivalence passes with probability about 0.95 (the estimate must stay below 0.168 SD; its sampling SD is 0.032).

The L1 row should be green with probability of about 0.93.

**P-ok3 at L2 n = 4000: likely red on coverage.** The pilot's direct simulation read bias +0.053 SD with an SE-ratio CI of [0.885, 0.942]. The run's reassignment reading agrees: SE ratio 0.913, coverage 0.920. Expected coverage is therefore about 0.926. Under the two-sided 99% Clopper-Pearson floor with 1,000 replicates, the chance of a pass is:

| true coverage | 0.920 | 0.925 | 0.930 |
| --- | --- | --- | --- |
| P(pass) | 0.30 | 0.53 | 0.75 |

The bias (0.05 SD) and the SE ratio (about 0.91, with a CI of about ±0.05) pass. So the L2 row is red with probability of roughly 0.4 to 0.6. This is a finite-sample limit of the fixed-capacity booster propensity (100 iterations, depth 2) at n = 4000, which the study has already measured twice. It is not a defect, and it does not touch the reassignment verdict, whose size gate B2 for P-ok3 held at 0 of 80. See P1.

## Seeds

- `SEED` 20271308 and `RESAMPLING_SEED` 20271309 collide with no other registered root. The X130 roots are 20271301 to 20271303 and 20271306; `learned_rule_intermediate` uses 20271311 and 20271312.
- `test_the_primary_seeds_are_their_own` checks four things:
  - the 2,000 declared primary seeds are distinct;
  - they are disjoint from the smoke stream;
  - they are disjoint from every arm, fit and entry seed of the run (`run_seeds()`);
  - they are outside every `PRIOR_SEED_RANGES` interval (sketch, phase 0, the review samples, the pilot).
- The docstring's reason for 20271308 over 20271307 (the latter hit a prior range) is recorded.
- Each replicate uses one integer as both its draw seed and its fit seed, as Part A does. That is harmless, because the draw and the fit use separate generators.

## Can the adapter alter results?

No.

- `learner_assessment_reassignment_properties.py` fits nothing. `run_rows()` refuses if any of these is true:
  - the committed rows do not hash to `RUN_ROWS_SHA256` (SHA-256 over every `.jsonl` file, in name order, each name followed by its bytes);
  - an arm is incomplete;
  - a sample errored;
  - a reading lies outside its own interval;
  - an entry has a missing or errored chunk.
- `property_rows_from()` refuses if the families' cells differ from `PROPERTY_CELLS`.
- `rule_verdicts()` recomputes every rule from the property rows. A rule cell that disagrees with its readings fails, and mutation tests show that a moved reading or count moves its rule, and that a lost entry draw unsettles its gate.
- The regenerated files are byte-identical to the committed ones (checked above). The unit test compares them at rtol 1e-12 / 1e-9, which follows the policy of tolerating library rounding.
- `STUDY.modules` hashes the record and the adapter, and the record hashes the rows, so the framework manifest binds the rows its properties came from.
- The study modules (`learner_assessment_reassignment.py`, `_learner_assessment_laws.py`, `_learner_assessment_rules.py`) are byte-unchanged since 59462249. The library changes since the run are additive (a `units=` parameter, dose checks, mediation) or touch refusal text only (`_reassignment.py`). `test_reassignment_pilot.py`'s library rebuild of pilot samples still passes at the head.
- The `diagnostic` cells (readings and entries) publish `passed=True`, including P-mis's entries. This is the framework's convention for a diagnostic cell, which states no verdict, so it is not an overclaim.

## Is the registered scope contained in its cells?

Yes.

- **Gaussian:**
  - n runs from 1000 to 4000;
  - covariates per row are at most 0.006;
  - the size cells are L1-1000 P-ok2 and P-qg, and L1-4000 P-ok2, P-ok4 and P-qg;
  - the power cells are L1-1000 and L1-4000 P-mis.
- **Binomial:**
  - n = 4000 only;
  - covariates per row are at most 0.0015;
  - the size cells are L2-4000 P-ok3, P-ok4 and P-qg;
  - the power cell is L2-4000 P-mis;
  - the event floor is 565.
- `test_each_row_cites_cells_that_held_and_lies_inside_them` runs `check_scope_containment` on all six rows and finds them empty. `test_each_row_stops_at_the_sizes_its_family_ran` pins (n_min, n_max) to each family's cell sizes.
- The event floor is correct. The smallest event-or-non-event count in either arm, over each kind's cited samples, is 520 for the size cells and 565 for the power cell. The bound is the larger of the two, so both kinds reach down to it. `test_the_event_counts_redraw` redraws all four arms and gets 551, 520, 544 and 565.
- B5 (L2-1000 P-qg, 0 of 120) is a guard that can withdraw the binomial rows but is cited by none. That is right, because binary detection at n = 1000 was not measured.
- The registry theory text matches the run: no valid-pipeline false alarm at 80 to 120 samples per gated arm, and P-mis detected in 27 to 30 of 30. Every rule in `verdicts.json` passed, with 0 withheld and 0 errors.

## The merge with main's Part B

The merge is right.

- **Seed order.** Main's `_SEED_ORDER` is `(*DEFAULT_CHECKS, "subsample", *DOSE_CHECKS)`. The merge appends `"reassignment"` at the end, so every Part B check keeps its seed. `learners()`'s reassignment seed moved from index 5 to index 7. That does not matter: A3 never shipped, and the study calls `refute(..., random_state=seed)` directly, whose child seed tags are unchanged.
- **`ALL_CHECKS`** is `(*DEFAULT, *DOSE, "subsample", "reassignment")`, and the `learners()` docstring lists both sides.
- **Refusal order in `reassignment_refusal`** (`src/cleverly/validation/_reassignment.py`), all correct. It runs:
  1. the API redirection for a non-TMLE fit;
  2. longitudinal (Part C);
  3. a continuous treatment;
  4. the two-phase and case-control design records;
  5. the learner tools' remaining refusal;
  6. a weighted fit;
  7. observation processes and clusters;
  8. arms.
- **Step 3 (continuous treatment) is required now.** Main's `learner_tools_refusal` no longer refuses a continuous dose (Part B ships it). Without this step a dose fit would fall through to the arms check and get the wrong text.
- **Step 4 (design records) is right.** Main added a generic `SAMPLING_DESIGN_CONDITION` to `learner_tools_refusal` that speaks of share refits the reassignment test does not make, so the design-specific records must come first. `test_a_sampling_design_meets_its_own_record` pins this.
- **The texts for missing outcome, missing treatment, intermediate, cluster and shift** now read "is not built (Part B shipped without it)", pinned by `test_a_later_part_names_its_part`. They are true, but see P3.

## Findings

**P1 (should-fix before the run). The binomial primary row has a 40% to 60% chance of red, and its route is not declared.**

- **Where.** In `tests/studies/learner_assessment_reassignment_record.py`, the "Red reading" docstring says only that a red is "printed and diagnosed".
- **Why it matters.** The study's own measurements (above) put P-ok3's real-law coverage at L2 n = 4000 at about 0.926, against a floor that needs about 0.925 for an even chance. A red under `reporting` needs a diagnosis and an owner row in the roadmap's red-cell table. Deciding that route after seeing the number looks post hoc, even when it is honest.
- **Fix: keep the pipelines.** Switching the L2 primary to P-ok4, whose SE-ratio CI is [0.946, 1.008], because it is more likely to pass would make the test easier. P-ok3 is the pipeline the binomial claim centres on.
- **Fix: add to the record docstring and the README before the run:**
  - the expected readings, with their sources: L1 P-ok2 coverage about 0.94 with an SE ratio of about 0.97; L2 P-ok3 coverage about 0.926 with an SE ratio of about 0.91, from `RECORDED_ENTRIES` and the `L2-4000-P-ok3` readings;
  - the pre-declared diagnosis of a red L2 coverage row: a finite-sample SE shortfall of the fixed-capacity booster propensity, already measured, and not a defect;
  - the route: `reporting`, with a named owner row;
  - a statement that a red L1 row, which is not expected, is a defect suspect.

This edits only the record module, before it is hashed into the primary's manifest.

**P2 (should-fix, docs). The roadmap still credits Part B with the reassignment plasmode.**

- **Where.**
  - In `docs/roadmap.md`, the X130 table row (B) lists "the tools for a continuous treatment, an observation process and a clustered fit (the reassignment plasmode there)".
  - Line 152 says "Parts A and B ship".
  - The Part B prose ends with "the learned plasmode on a dose waits for A3". That is stale now that A3 has shipped, and A3's scope excludes a dose.
- **Why it matters.** The library refuses exactly those structures with "is not built". The roadmap should name the remaining work.
- **Fix:** mark the reassignment law for a dose, an observation process and a cluster as open under X130 (for example, a row or a sentence saying it is not built), and drop "waits for A3".

**P3 (nit). The refusal text is a historical aside.**

- **Where.** `_later_part` in `src/cleverly/validation/_reassignment.py` writes "is not built (Part B shipped without it)".
- **Why it matters.** The parenthetical describes project history and will go stale.
- **Fix:** say "is not built (X130)" and let `roadmap="X130"` carry the pointer, once P2 gives the roadmap a line to point to. Update `test_a_later_part_names_its_part` to match.

**P4 (nit). The hash refusal has no test of its own, and the check depends on path equality.**

- **Where.** In `tests/studies/learner_assessment_reassignment_properties.py:106`, the hash is checked only when `run == record.RUN`. Another path to the same directory (relative, or through a symlink) skips it. `test_the_rows_hash_to_the_record` pins the committed hash, but nothing shows that a tampered row is refused.
- **Fix:** compare `run.resolve() == record.RUN.resolve()`, and add a monkeypatched-hash test that expects the `RuntimeError`.

**P5 (nit). The theory text states a conjecture as fact.**

- **Where.** `_REASSIGNMENT_THEORY` in `src/cleverly/validation/_interpretation.py`, and the comment in `test_each_row_stops_at_the_sizes_its_family_ran`, say a valid pipeline's product of nuisance errors "grows with n in SD units".
- **Why it matters.** P-ok2's own measurements read +0.116 SD at n = 1000 and +0.082 SD at n = 4000. The scope cap is the right conservative choice, but the reason should be stated as possible, not certain.
- **Fix:** write "can grow with n", so the false-fail rate beyond the largest n run is unmeasured.

**P6 (nit, framework limit, no action needed for the run). The scope is a box.**

The gaussian scope allows covariates per row up to 0.006 at any n from 1000 to 4000. At n = 4000 that is 24 covariates, while the n = 4000 cells had 6. The shared per-axis containment check accepts this, and other registered rows do the same. Record it as a known extrapolation, or tighten it to 6 covariates (`covariates_per_row_max` from the n = 4000 cells), if the docs claim the scope cell by cell.
