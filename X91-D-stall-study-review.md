# X91 part D stall fix: study design review before the declared `separable-effects` rerun

Reviewer: independent study-design review (statistics and validation-study method), 2026-11-12.
Subject: worktree `/home/user/wt-stall`, branch `claude/project-thread-vz3voh`, HEAD `647739e`
("Declare the separable-effects rerun from the rerun pilot"). Read against plan
`X91-D-stall-plan.md` rev 2.1 (sections 8 and 11), `X91-D-stall-plan-review.md` finding 9,
`docs/development/method-benchmarking.md` (red cells, declared runs) and
`docs/development/testing-strategy.md`.

## Verdict

**Approve with changes.** The scope (full declared rerun on the same seeds), the sizes and the
decision to keep `cell_separated` fits are sound, and the re-sizing is not a forking path. Before
the run, the declared readings for unconverged fits should be tightened and made checkable by
code, the in-sample defect suspect should be widened, the property-cell threshold should be
recalibrated, and the stale "declared before any run" headers and the declaration commit message
should state the rerun history. None of this changes a size, a margin, a seed or a cell.

## What I ran

All probes from `/home/user/wt-stall`, `PYTHONPATH=src:.`, thread variables 1, the shared venv
(numpy 2.5.4, pandas 3.1.1; the committed run recorded numpy 2.5.3, pandas 3.0.5).

| check | result |
| --- | --- |
| `pytest tests/unit/test_separable_effects_design.py -k "TestTheSizes or TestTheConvergence"` | 9 passed |
| shared primary rule on the pre-fix pilot (`07b5ae4~1`), rerun 1 (`07b5ae4`), rerun 2 (HEAD) | 8,400 / 9,200 / 9,200 |
| rule sensitivity on the lowest cell (`cross_fitted/cif_regimen[sep10, death @ t=2]`, 923) | 924 gives 8,400; 922 gives 10,800; 920 gives 15,200 |
| rerun pilot fits by label, failure, phase | `cross_fitted_16k` 994 converged + 6 `cell_separated`; `calibration_cross_fitted_16k` 7,956 + 44; `dr_mechanism_16k` 293 + 7; every cross-fitted fit `phase=iterative`; no `newton_stalled` |
| `cell_separated` relative scores in the rerun pilot | 6.2e-6 to 2.3e-5 (median 1.3e-5) |
| in-sample refits under HEAD on the pilot seeds: `in_sample_16k` (1,000), `dr_event_16k` (300), `dr_competing_16k` (300), and `both_hazards_wrong` on the `dr_event_16k` seeds (300; this cell has no pilot label) | 1,900 of 1,900 converged, `phase=walk`; estimates equal the committed pilot to within 1e-16 |
| in-sample primary replicates 0, 1, 8,399 refitted from the declared seeds against the committed `replicates.parquet` | estimate and SE differ by at most 9.9e-17 (not bitwise; stack drift); cross-fitted replicate 0 moves by 6.1e-6 |
| the 7 `cell_separated` `dr_mechanism_16k` draws refitted with the correct treatment learner | all 7 also end `cell_separated` (8.4e-6 to 2.7e-5); 5 control draws converge both ways |
| wall time per cross-fitted fit, 4 workers on this 4-core box | 9.4 to 15.8 s converged, 11.7 to 24.7 s `cell_separated` |
| `summarize_properties` on the committed `property-replicates.parquet` | `nonconverged_fits` equal to the committed `properties.csv` |
| committed rows plus synthetic `failure`/`phase` columns through `write_rows`/`read_rows` | the summary is unchanged; `_extra_columns` still lists only `converged` and `relative_score`; `""` comes back as missing, with a pandas `DtypeWarning` |

Probe scripts: `/tmp/claude-0/-home-user/917badd7-710a-57d0-8e71-58ba09250ddd/scratchpad/probe_insample.py`
and `probe_mech.py` in the same directory.

## Answers to the questions asked

### 1. Scope and the legitimacy of re-declaring the size

The scope is right. Every cross-fitted fit moves (the rerun pilot moved 100% of the cross-fitted
estimates, by up to 1.34 SE in `cross_fitted_16k`, 1.04 SE in calibration and 1.73 SE in
`dr_mechanism_16k`), so a targeted rerun of only the 165 stalled draws would not describe the
shipped estimator. The in-sample rows refit on the same seeds and reproduce to rounding (see
finding M5), so refitting them costs about 10% of the run and spares the run a targeted
regeneration record.

Re-sizing is legitimate here, and it is not a forking path, for four reasons:

1. **The route is the one the rules allow.** `method-benchmarking.md` "Red cells": a genuine
   defect is fixed and "re-run under a fresh declaration commit that states what changed and
   why. This is allowed after a verdict." The defect here is in the solver, and it was found from
   `convergence.csv`, not from a red verdict.
2. **The rule was committed in advance.** Plan rev 2 section 8 said that if the shared rule gave a
   different `PRIMARY_REPLICATES` on the rerun pilot, the declaration would take it. That was
   written before either rerun.
3. **The old run was green.** The committed gated run at 8,400 passed. The cell that sets the size
   covered 0.9518 (99% CI 0.9454 to 0.9576, floor 0.9) in `performance-tests.csv`. The extra 800
   replicates are not "adding replications to cross a bound".
4. **The size reads a stream no declared cell reads.** The pilot draws from
   `stream_seed(STUDY, "pilot", label, r)` and the declared cells from `replicate_seed`.

Both reruns give 9,200 (rerun 1 at `f2ff022` and rerun 2 at `a9ea944`), so choosing between them
had no effect on the size. One fact should be recorded: the rule is on a knife edge. The lowest
covered count moved 924 to 923, which changed the size from 8,400 to 9,200; 922 would have given
10,800. That is how the shared rule behaves at a 1,000-draw pilot, not a defect, but the
declaration should say it (finding m1).

### 2. Sizes

They are correctly derived. `TestTheSizes` passes at HEAD, and my recomputation gives 8,400 on the
pre-fix pilot and 9,200 on both reruns. `CALIBRATION_REPLICATES = 4,400` passes the pooled rule
(the 4,000 check fails as required), and `ROBUSTNESS_REPLICATES = 2,000` passes the
positive-cell rule and its 1,600 check, with the rerun `dr_mechanism_16k` rows and the unchanged
in-sample labels. The in-sample labels may keep their pre-fix rows because the refits reproduce
them to 1e-16 (table above).

### 3. The declared readings for unconverged fits

The expected share (about 0.6%) is right: pooled 57 of 9,300 cross-fitted pilot fits, 0.61%, 95%
CI 0.46% to 0.79%. But the readings have gaps, one threshold is badly calibrated, and all of
them are prose. See findings M1 to M3 and M6.

### 4. Keeping `cell_separated` fits, and coverage among converged fits

Keeping them is right. The shipped fit returns them with a warning, so the study measures what a
user gets. Dropping them would condition on the outcome of fitting, which is informative here:
separation happens on draws where a small fold-cell holds no event. The red-cell reading
"coverage among converged fits reaches the band" stays logically sound as a diagnostic, and it
decides no verdict. It is now weak, though. At 0.6% unconverged, conditioning can move a row's
coverage by at most about 0.6 percentage points, and in the pilot the separated fits covered
*more* often (0.992 over 246 rows in `cross_fitted_16k`, 0.977 in calibration). The reading can
therefore only account for a near-miss. A clearly red cross-fitted row is a defect suspect
whatever the converged-only coverage shows (finding m2).

### 5. The `failure` and `phase` columns

They are consistent. `convergence()` (`tests/studies/separable_effects.py:195-209`) joins each
label once with `dict.fromkeys`, and the joint walk's one shared record gives one label per fit.
The pilot, the primary rows (through `extra_artifacts` into `convergence.csv`) and the property
rows (`_converged`, `separable_effects_properties.py:203-210`) all call it. `convergence_reading`
now keys only on `converged` (`:347`), so it works on the committed parquet, which lacks the new
columns, and on new rows. The string columns stay out of the property-differential perturbations
because `property_failures._extra_columns` keeps numeric columns only. Two small issues remain
(finding m3).

### 6. Stale or misleading text

See finding M4. Nothing in the rewritten text is numerically false: 50/9,000 = 0.56%, 7/300 =
2.3% and 44/8,000 = 0.55% all check. Several claims need different wording: the "declared before
any run" headers, "bit for bit" for in-sample rows, and the 2.3% expectation for
`mechanism_wrong`.

### 7. Cost and run form

The run form is adequate: `declared_run.py` takes `--output/--jobs/--fresh`, checkpoints every
replicate, and keys the scratch by a resume key that covers the code, so a stale checkpoint
cannot be reused. The cost estimate is low for this box (finding M5).

## Findings

### Major (fix before the declared run)

**M1. The declared readings are prose only; make them code, and run the separation check on the
pilot first.** `regenerate.py:40-49` declares four defect suspects, and no code reads any of them.
The project rule is that declared gates are read by code where possible, and every one of these
can be. Add a function (in `tests/studies/separable_effects.py` or a post-run step of
`regenerate.py`) and a fast-tier test over the committed `convergence.csv` and
`property-replicates.parquet`. It should assert:

- each in-sample fit has `converged == 1` and `phase == "walk"`;
- no `newton_stalled` fit has `relative_score > 1e-6`;
- `failure` is one of `""`, `cell_separated`, `newton_stalled`;
- the `cell_separated` share of each cross-fitted fitted cell is at most its threshold (M3);
- each `cell_separated` relative score is at most a declared ceiling (M6).

Because the record is gated and these are not verdicts, the test can land in the registration
commit and fail it, which sends the run to diagnosis. That matches "diagnosed before
registration".

The fourth suspect (refit every `cell_separated` primary fit and confirm that no clipped cell
holds an event of its cause) checks exactly the defect class that `a9ea944` fixed. It has not
been run on the 57 `cell_separated` fits of the pilot that the declaration reads: plan section 11
reports only that the ten first-rerun fits refit as `cell_separated`, which the label rule says
and which does not test the event condition. Write it as a script now. It needs access to the
reported `SeparableState` (or the record's clipped rows) and the per-row events, and it should
flag a fold-cell whose logit at the observed level lies within `_BOUND_MARGIN` of the lower clip
while its rows hold an event, or of the upper clip while a row lacks one. Run it on the 57 pilot
fits, at about 20 core-minutes, before the declared run, and extend it after the run to the
property cells' fits (about 50 more), not only the primary ones.

**M2. The in-sample suspect misses the case it exists for, and the label list is open.**
`walk_separable` sets `phase` to the phase that reached the *best* state
(`separable.py:1010-1011`). An in-sample fit that leaves the walk and whose fallbacks do not
improve on it reports `phase="walk"` and is unconverged. "Any in-sample fit whose `phase` is not
`walk`" therefore does not catch it, and the `cell_separated` thresholds cover only cross-fitted
cells. Declare instead that any in-sample fit that is unconverged, or whose phase is not `walk`,
is a defect suspect. Also name `max_iter_reached` and `line_search_exhausted`, in any scenario, as
defect suspects (neither appeared in either rerun). My probe supports declaring the in-sample
condition strictly: all 1,900 in-sample fits converged in the walk, including 300
`both_hazards_wrong` fits. That cell has no pilot label, so until now its "in sample, unchanged"
status rested on the six fits of the plan review.

### Moderate

**M3. Recalibrate the property-cell threshold; the 2.3% for `mechanism_wrong` is a stream
fluctuation, not a property of the cell.** The 5% threshold for "a property cell" is one number
over cells with very different expectations:

- `cross_fitted_sep01_death_t3` is the *same* `LTMLE` fit as primary `cross_fitted`, read on one
  estimand (`CALIBRATION_CELLS` uses `study.CROSS_FITTED`). Its expectation is 0.55%, so 5% is
  9x the expectation and detects nothing the primary 1.5% would not (P(more than 220 of 4,400) is
  about 1e-107 even at 0.73%, the pilot's upper 95% bound).
- `mechanism_wrong` is also the full primary cross-fitted fit, with a constant treatment model.
  Refitting its seven separated pilot draws with the correct treatment learner gives
  `cell_separated` on all seven. Separation is a property of the draw (an empty fold-cell), not
  of the mechanism. 7/300 against the pooled 50/9,000 is unusual (Fisher p = 0.002; binomial
  P(X >= 7 | 0.56%) = 0.0016) but has no mechanism behind it. So the regenerate.py text "stopped
  short in 2.3% of its rerun pilot fits" sets the wrong expectation for a fresh stream.

Declare one expectation for every cross-fitted cell (about 0.6%, pooled from the pilot) and one
threshold per fitted cell scaled to it. 1.5% for each cross-fitted cell is consistent with the
primary threshold: at 2,000 fits and a true rate of 0.6%, P(more than 30) is below 1e-4. A
crossing routes to diagnosis, not to a verdict, so a stricter line costs little. Count fitted
cells only: `calibration_controls` copies the base rows, so the derived
`noise_control`/`shrunken_se_control` cells repeat the same unconverged fits (the committed
`properties.csv` shows 90 in each of the three `cross_fitted_sep01_death_t3` rows).

**M4. Stale headers and the declaration commit.**

- `tests/studies/separable_effects.py:27` "**Scope** (declared before any run)" and `:30`
  "**Size** (declared before any run)", `regenerate.py:9` "Red-cell readings (declared before any
  run)", and `separable_effects_properties.py:3` "Two families, fixed before any run" are no
  longer true. One declared run exists (`b29490dc`, 8,400 replicates, gated, green). Say "declared
  before the first run at 8,400; re-declared after the stall fix, from the rerun pilot, before the
  second run", and keep the existing "No cell is re-sized, re-drawn or downgraded after a verdict
  is seen" sentence (`regenerate.py:14`). That sentence stays true only if the text records that
  this re-size follows a defect fix under a rule fixed in advance, not a verdict.
- The red-cell route asks for "a fresh declaration commit that states what changed and why".
  Commit `647739e` says what moved in the declaration but not what changed in the estimator or
  why the study reruns. Add a short paragraph to the study docstring, which outlives the commit
  message: the defect (165 of 8,400 cross-fitted primary fits `newton_stalled` at 6e-4 to 1e-2,
  estimates up to 2.4 SE from the solved TMLE), the fix commits (`bb531c3`, `a9ea944`), the size
  rule fixed in advance, and the knife edge (m1).
- `regenerate.py:46-49` and plan section 8 say that in-sample rows are "bit for bit unchanged" and
  "reproduce". The code path is unchanged, but on the current stack the refits differ from the
  committed rows by up to 9.9e-17 (M5). Say "reproduce to rounding".

**M5. Cost: budget about 50 core-hours and about 14 hours of wall time on this box.** On this
4-core box with 4 workers, a cross-fitted fit takes 9.4 to 15.8 s when it converges and 11.7 to
24.7 s when it ends `cell_separated`, not the 7 s assumed (that figure probably comes from the
local runner). The run holds 15,600 cross-fitted fits (9,200 primary, 4,400 calibration, 2,000
`mechanism_wrong`), about 52 core-hours at 12 s, plus about 3.4 core-hours of in-sample and engine
fits. The committed run took 6,471 s wall on 4 cores for the whole study, so expect 5 to 8 times
that. Prefer the local runner. The run form supports resume: keep the scratch and the checkpoints
until merge, as `declared_run.py` says, and do not run the fast suite beside it.

Add one cheap post-run witness: the in-sample rows of replicates 0 to 8,399 equal the committed
rows within 1e-12 (`csv_text` will differ in the last digits, so compare values with a
tolerance). It shows that the walk path is unchanged across the whole run, at no fitting cost.

**M6. Declare a numeric ceiling for `cell_separated` relative scores.** "At most about 2e-5"
(`separable_effects.py:48`, `regenerate.py:41`, `longitudinal-tmle.md`) cannot be checked. The
pilot maximum is 2.3e-5, and one of my refits reached 2.7e-5 (draw 292 of `dr_mechanism_16k` with
the correct mechanism). Declare a defect-suspect ceiling of 1e-4. That is about four times the
pilot maximum and still well below the 6e-4 floor of the old stalls.

### Minor

**m1. Record the knife edge.** Add one sentence to the "Size" paragraph: the rule gives 8,400 at
924 covered and 9,200 at 923, and both reruns gave 9,200. A reader then sees that the size
followed the rule and was not chosen.

**m2. Say what the converged-only reading can explain.** In `regenerate.py:18-21`, add that with
about 0.6% unconverged fits, conditioning moves a coverage row by at most about 0.6 points, so the
route explains only a near-miss (section 4 above).

**m3. Empty strings and the dtype.** `write_rows` round-trips through CSV. An empty `failure`
comes back as missing, pandas raises a `DtypeWarning` on the mixed column, and a column with no
failure at all would be read as float. Pass `dtype={"failure": "string", "phase": "string"}` to
`write_rows` for the property rows, or state that readers use `fillna("")`. `convergence.csv`
has the same `""`-to-NaN behaviour under default `read_csv`.

**m4. Docs wording.** `longitudinal-tmle.md` gives "0.6% of 9,000 two-fold fits" and leaves out
the seven `mechanism_wrong` fits. Either give the pooled 57 of 9,300, or keep 9,000 and say it
covers the primary and calibration labels. The numbers will be replaced from the run anyway.

**m5. Line length.** `regenerate.py:49` (137 characters) and `separable_effects_pilot.py:5`
(146) are past 100. E501 is off for tests, so this is cosmetic.

## Confirmed without change

- Seeds: the declared replicates use `replicate_seed(STUDY, scenario, r)`, and the first 8,400
  per scenario are the old run's draws. The pilot uses its own named stream.
- `FAILURE_BOUND = 0.01` counts raises, and the docstring and regenerate.py now say so (plan
  review finding 9).
- `TestTheConvergence` asserts `phase == {"walk"}` for an in-sample fit and the four-column
  `convergence.csv`.
- No cross-fitted fit in the rerun pilot reached the Jacobian phase or ended `newton_stalled`; the
  1e-6 line of plan section 8 was not crossed.
- One `n` (16,000) for every row of the record.

## Response (implementing thread, 2026-11-12, cleverly-tmle acdb9fb)

| finding | resolution |
| --- | --- |
| M1 readings prose only | `separable_effects.primary_suspects` and `separable_effects_properties.convergence_suspects` read them; `test_the_committed_run_holds_no_suspect` requires none (red until the rerun lands). `tests.studies.separable_effects_separation` refits every `cell_separated` fit; all 57 pilot fits pass (after restricting to levels a target moves: two fits held level-2 cells at the clip, a level no regimen reads); under the code before a9ea944 it flags draw 6110 (9 rows) |
| M2 in-sample suspect | in-sample fits are suspects if unconverged or phase != walk; any unconverged cross-fitted failure other than `cell_separated` is a suspect |
| M3 property threshold | one 1.5% ceiling for every fitted cross-fitted cell; derived controls not counted; the mechanism label's 7/300 recorded as a pilot fluctuation with your refit as evidence |
| M4 headers, commit message, bit for bit | headers say "declared before the first run, revised before the rerun"; acdb9fb's message says what changed and why; "unchanged up to rounding" |
| M5 cost | runner brief quotes ~55 core-hours; post-run check that in-sample rows of replicates 0 to 8,399 equal the previous run's within 1e-12 is declared |
| M6 ceiling | 1e-4, read by code |
| minors | knife edge recorded in Size; converged-only reading limited to a near miss; readers fill empty failures; docs figure names the 7 mechanism fits |
