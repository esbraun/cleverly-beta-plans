# X135 (2): design review of the `lmtp` comparator of `mtp-pricing-censored`

Reviewer: Opus 5.5, medium effort, 2026-12-03. Subject: cleverly-tmle branch
`claude/project-thread-nybilo` @ f5d8def7, against the design note
`rows/X135/mtp-pricing-censored-design.md`. `lmtp` 1.5.4 source at f04a2b47 (`R/tmle.R`,
`R/sdr.R`, `R/eif.R`, `R/theta.R`, `R/Task.R`, `R/Vars.R`, `R/utils.R`, `R/sl.R`, `R/checks.R`,
`R/lmtp_control.R`) read line by line against the adapter and the NumPy mirror. R is not
installed here, so every R claim below rests on that reading and on Python measurements.

## What I measured (scripts in the session scratchpad, not committed)

| check | scope | result |
| --- | --- | --- |
| mirror on refit inputs vs committed `replicates.parquet` | all 1,000 x 2 scenarios | max abs diff 1.21e-12 (confirms the note) |
| NA pattern `check_lmtp_data` needs | all 2,000 draws | `L_t`, `A_t` observed iff `C_{t-1} = 1`; `C_t` missing iff the unit did not reach node t; `Y` observed iff `C_3 = 1`; `C_t` takes only 0 and 1 |
| first-node screen z, `(mean - 1) / (sd / sqrt(n))` | all 2,000, both plans | `natural_prices` within +/-0.14; `price_up` -2.83 to 2.58; no trip at 5 |
| R `glm.fit` default stopping (relative deviance 1e-8, `mustart`) emulated in place of the mirror's Newton solver, for the last-node GLM and the fluctuation | all 2,000 | estimate max 2.3e-9 (LTMLE), 6.4e-12 (SDR); SE max 1.4e-11 |
| mutation moves, mirror | all 2,000 | `drop_censoring_factor`: least SE move 8.2e-4; `swap_censoring_factors`: least `ey_regimen` estimate move 1.15e-4 (SDR, `price_up`) |
| targeting move, committed LTMLE rows, `abs(estimate - initial_estimate)` | 1,000 | median 1.8e-5 (`natural_prices`), 2.0e-4 (`price_up`), 2.0e-4 (contrast) |
| subject refit, declared censoring learner vs the same learner converged (`tol=1e-12`) | 150 x 2 | estimate moves median 4e-6, max 4.7e-5; 91% of rows above 1e-6 |
| subject refit on `W1 * (1 + 4e-16)` (a rounding-level perturbation) | 150 x 2 | estimate moves 1.04e-6 and 1.10e-6 on 2 of 300 (0.7%); 5.7% above 1e-9 |
| driver dry path: `compared_record`, `check_comparator_declaration`, `_archive_columns`, `_reference_input` through the spawn pool (jobs 2) | 4 keys | accepted; 2,000 paired keys; 27 archive columns; NaN written as empty fields; about 0.28 MB per member (about 570 MB of archives) |
| targeted pytest | `test_mtp_pricing_censored_reference.py`, `test_study_provenance.py -k mtp_pricing`, `test_docs_map.py`, `test_test_tiers.py` | pass |

## Findings

### 1. Blocker: the refit inside `reference_sample` reproduces the committed fit only on the platform that wrote it, and G1 will misread any drift as an `lmtp` mismatch

The joint ratio carries the learned retention of `law.censoring_learner()`, which is
`LogisticRegression(C=1e6, max_iter=2_000)` (`tests/studies/mtp_pricing_censored_common.py:110-112`):
L-BFGS at sklearn's default `tol=1e-4`, so the fit stops well short of the optimum. The result
therefore depends on the optimizer's path. Converging the same learner moves the subject's estimate
by a median of 4e-6 and a maximum of 4.7e-5. A rounding-level perturbation of one input
column (relative 4e-16) moved the estimate by more than 1e-6 on 0.7% of replicates. That is the
kind of difference another BLAS or another scipy build introduces. The committed run was written
in the cloud (`tests/canonical/mtp_pricing_censored/run.log:1-11`: `/home/user`, 4 cores). The
comparator runs on the local queue machine. On that machine a refit will reproduce some replicates
only to about 1e-6, and R will then faithfully reproduce the drifted refit. G1 needs every paired
replicate within 1e-6 (`parity.py:54`), so it fails against the committed subject rows, and
`parity.csv` presents the failure as an `lmtp` mismatch. The fast test cannot catch this: it reads 3
replicates (`test_mtp_pricing_censored_reference.py:31`), and only about 1 replicate in 150 flips.
X91's inputs needed no fit, so this is the first reference-only run that is exposed to it.

Fix:
- **(a)** In `reference_sample` (`canonical_mtp_pricing_censored.py:406-418`), compare the refit's own
  `result_rows(...)` estimate and `std_error` with the committed `replicates.parquet` row (cached
  per worker), and raise when any differs by more than 1e-9. The refit result is already in hand, so
  the check is free. The input phase then stops in minutes, before any R time, with the right
  attribution.
- **(b)** In the brief, run the input phase on the queue machine first. One option is a
  `--reference-prefix` smoke over all replicates of the input phase only. The other is a short
  script calling `reference_sample` for all 2,000 keys: about 0.5 s per refit, about 17 CPU-min.
- **(c)** Name the fallback for a trip. Write the inputs in a cloud session at this commit, where all
  2,000 refits match to 1.2e-12. Copy `reference-inputs.json`, `samples__*.csv.gz`, `truth*.csv`
  and `subject-plugins.csv` (about 570 MB) into the queue run's `--cache` directory.
  `_reference_only_phase` reuses inputs whose `keys` and `environment` match
  (`regenerate.py:1640-1667`).
- **(d)** State this cost in the design note's Q1 paragraph: the refit's determinism is bound to
  the platform.

### 2. Major: the provenance revision row claims a hash the run will not record

`provenance-revisions.md` (new row for `tests/studies/mtp_pricing_censored_reference.py`) says that
"the reference-only run records it under `generated_with.reference.input_module_sha256`". The driver
builds that block from the study file plus `study_module_hashes(record)` (`regenerate.py:2626-2638`).
That function hashes only `record.modules` (`tests/studies/evidence/manifest.py:576-587`), and
`STUDY.modules` does not list the reference module (`canonical_mtp_pricing_censored.py`,
`modules=(...)`). The module builds the ratio, the shifts and the mutation switch, so it determines
the R inputs. Precedent: X91's committed reference-only manifest (07eb7bae3) has no
`eliminated_competing_reference.py` in `input_module_sha256`, although its revision row makes the
same claim.

Fix, pick one:
- **(a)** Add an optional study-module attribute, for example
  `REFERENCE_INPUT_MODULES = ("tests/studies/mtp_pricing_censored_reference.py",)`, and have the
  driver merge it into `input_module_sha256`. This is one line in `_regenerate`, plus a unit test
  in the driver's tests, and it also makes X91's claim true for future runs.
- **(b)** Reword both revision rows to say that the input module's bytes are fixed by the run's
  commit (`git` in the run key and `run.log`), not by a manifest hash.

### 3. Minor: the stated mutation floors come from 10 replicates; the full sweep is lower but still clears the gate

The module docstring (`mtp_pricing_censored_reference.py:49-56`) and the test comment
(`test_mtp_pricing_censored_reference.py:106-109`) give least moves of 9.3e-4 (`drop`, SE) and
1.9e-3 (`swap`, estimate). Over all 1,000 replicates the least moves are 8.2e-4 and 1.15e-4
(SDR, `price_up`; LTMLE 1.14e-3). Both still clear `MUTATION_FACTOR * G1_TOLERANCE = 1e-5` by
more than 10x on every replicate, so the declared readings ("every row moves >= 1e-5") hold.
Under `drop_censoring_factor` the estimate barely moves: the least move is 8e-8 on LTMLE
`natural_prices`. Reading the SE for that mutation is therefore right, and should stay that way.

Fix: quote the full-sweep minima in the docstring and in the design note.

Both mutations pass every fatal screen: node 1 is untouched, zeros stay where `C_t != 1`, and
values stay finite and non-negative. Both reach G1 through the weights. So they show that the gate
reads the supplied ratio, in both the TMLE fluctuation weights and the EIF.

### 4. Minor (answers Q2): a risk-set control needs no R-side switch; pin its reach in the mirror instead

An R switch that fits node t on `C_{t-1} = 1` would only exercise `lmtp`'s own code, not the
subject, and the reference-only run cannot mutate the subject. The defect class that matters is
the subject's prediction risk set: predicting node t only on `C_t = 1` instead of `C_{t-1} = 1`.
That defect would show directly in G1, because `lmtp` derives its risk sets independently from
the C columns. I narrowed the mirror's prediction set at nodes 2 and 3 to `C_t = 1`, with `lmtp`'s
`na.rm` semantics. This moved `ey_regimen` estimates by 3.4e-3 to 5.0e-3 and the contrast by
1.6e-4 to 1.1e-3 on replicates 0 to 2 of both scenarios, which is 160x to 5,000x G1. Note that the
mirror's strict `_eif` guard raises on this mutation, whereas `lmtp` would silently drop the
terms (`R/eif.R`, `rowSums(..., na.rm = TRUE)`).

Fix, optional: add a fast deliberate-mutation test that runs the narrowed-risk-set mirror against
the committed rows (expected move >= 1e-4), and cite it as the reach of G1 for risk-set errors.

### 5. Minor: the queue command must omit `--reference-deadline`

`check_comparator_declaration` calls `reference_costs` when a deadline is passed
(`regenerate.py:1378-1380`). That call raises "has no committed sizing inputs for the cap", because
this study has no entry in `x59_smoke.STUDIES` (`regenerate.py:1849-1851`). The budget (finding 9)
needs no cap.

Fix: say so in the brief and in queue item 68.

### 6. Nit: cross-check the SE convention inside R

The runner computes `sd(ic) / sqrt(n)` from `result$estimate@eif` (`run_study.R:211`), as X91
did. That matches the subject (mirror SE agrees to 1e-14), and the SD does not change under
centring or under a permutation from aggregating by id.

Fix, cheap guard on `ife` 0.2.3's slot semantics: add a fatal check in the adapter that
`abs(sd(ic) / sqrt(n) - result$estimate@std_error) < 1e-10` for a plan mean.

### 7. Nit: state the expected plain-smoke maximum in the brief

From the `glm` emulation, a correct run reads at most about 2.3e-9 (LTMLE estimate) and about
1e-11 (SE, and the SDR estimate). A plain-smoke maximum above about 1e-8 therefore signals drift
in the inputs (finding 1) or a mirror gap. It is not solver noise.

### 8. Nit: say what G1 carries for targeting

Unlike X91, where saturated nuisances made the fluctuation zero, the LTMLE targeting move here is
a median of 1.8e-5 (`natural_prices`) and 2.0e-4 (`price_up`). That is 18x to 200x G1, so
estimate parity does check the fluctuation weights on most replicates. The least move is 7.6e-8.

Fix: add one sentence to the design note and to the reference module docstring.

### 9. Nit: noise in the run log

Every refit emits a multi-line `SparseInfluenceWarning` (`price_up` Kish 38). That is about 2,000
warnings in the input phase.

Fix: wrap `_subject_fit` in `warnings.catch_warnings()` inside `reference_sample`, as the unit
test already does (`test_mtp_pricing_censored_reference.py:47-49`).

### 10. Nit (answers Q4): docs

The method-evidence page's comparator paragraph (`mtp-pricing-censored.md:91-96`) stays accurate
until registration, and the R inputs still carry `ratio__<plan>__<node>`. One sentence is now
stale: the Reproduction paragraph (`mtp-pricing-censored.md:189-190`) says that `regenerate.py`
"runs no reference process while the comparator is pending". `--reference-only` now does run one.

Fix: edit that sentence now, or at registration with the rest of the page.

## Answers to the note's open questions

1. **The refit is acceptable in principle.** The ratio is a learned factor the record declares,
   and no committed sample holds it. **The refit-equals-committed test is not enough.** It reads
   3 replicates on the platform that wrote the record. It needs the per-replicate guard and the
   queue-machine pre-flight of finding 1.
2. **The two mutations exercise the weight path given the ratio**, in both the fluctuation and
   the EIF, and they clear the gate everywhere. No R switch is needed. The risk-set reach is better
   shown by a mirror mutation against the committed subject (finding 4).
3. **I found nothing the mirror misses that moves a number past 1e-8.**
   - **SuperLearner with one learner.** `method.NNLS` normalises its single coefficient to exactly
     1, unless NNLS returns 0, which cannot happen with positive pseudo-outcomes. `onlySL`
     predictions are then the full-data `glm`, which is least squares at nodes 1 and 2 and binomial
     at node 3.
   - **`fix_censoring_ind`.** It maps missing `C_t` to 0 in both the natural and the shifted data.
     That equals the mirror's `nan -> False`. The shifted C columns are never read.
   - **`make_folds(V = 1)`.** It is replaced by `fold_list`, with training equal to validation.
   - **`folds = 1`.** It passes `assert_number(lower = 1)`.
   - **`k = Inf`.** The history is `W1, L1, A1, ..., Lt, At`, without C (`R/Vars.R:89-108`).
   - **`check_lmtp_data`.** It passes on every draw.
   - **Ratio weights.** `cf_tmle` takes the cumulative weights (`compute_weights(.., 1, tau)`).
     `cf_sdr` and `theta_dr` take the raw ratios and cumulate inside `eif`. The adapter passes raw
     ratios to all three, which is correct.
   - **Clipping.** TMLE clips to `[1e-5, 1 - 1e-5]` before and after the fluctuation; SDR does not
     clip. Both match the mirror.
   - **Other controls.** `.trim` is never read, because `cf_density_ratios` is not called.
   - **The one solver difference.** `glm`'s 1e-8 deviance stopping moves the estimate by at most
     2.3e-9.
   - **Reading the archive.** Pandas writes NaN as an empty field, which `fread` reads as NA, and
     the R code selects columns by name. I found no path to an R error.
4. **Docs:** see finding 10. No change is required before the run.

## Sizes, budget and pass probability

- **Sizes.** 1,000 paired replicates per scenario at n = 2,400, every one graded under G1.
- **Pass probability.** With inputs equal to the committed fits, the pass probability is
  essentially 1. The solver gap is at most 2.3e-9 against 1e-6. The first-node screen comes no
  closer than |z| = 2.83 against a trip at 5.
- **Inputs.** Measured at about 0.5 s per refit, so the 2,000 inputs take about 17 CPU-min.
- **R.** Per replicate: 2 plans x 3 nodes of `SuperLearner` with 2-fold CV (18 `glm` fits), 6
  fluctuations, and about 15 `%and%` loops over 2,400 rows. I estimate 0.5 to 2 s per replicate,
  so 0.3 to 1.1 CPU-h.
- **Total.** About 1 to 1.5 CPU-h, well inside the 10 CPU-h stop rule. Wall time is under an hour
  on the queue machine. The 256,000-line chunk holds about 106 replicates, so memory is small.

## Verdict

Fix first. Finding 1 needs at least the per-replicate refit guard (1a) and the queue-machine
pre-flight with a named fallback (1b, 1c). Finding 2 needs a choice of fix. Every other finding
can ride along.

## Re-review (d31bba828)

Scope: the remediation diff `f5d8def76..d31bba828`, limited to the `mtp-pricing-censored` files and
`provenance-revisions.md`. I did not review the `longitudinal-incremental` lines in either file,
nor the `tests/tiers.py` line, which belongs to that thread.

**Finding 1 (adopted).**
- `sample` now refits with warnings silenced and compares each estimand's `psi` and `std_error`
  with the committed row. It raises `RefitDrift` above `REFIT_TOLERANCE = 1e-9`
  (`mtp_pricing_censored_reference.py`, `sample`). Those are the same quantities `result_rows`
  writes as `estimate` and `std_error`, so the comparison is like for like.
- The probe `_archive_columns` calls the hook too, so a drifting replicate 0 stops the run before
  any archive is written.
- Run here over all 2,000 keys: no `RefitDrift`.
- The new test shifts one committed estimate by 1e-8 and gets the refusal.
- `test_mtp_pricing_censored_reference.py` passes (16 tests).
- The laptop pre-flight and the cloud-inputs fallback are in the brief. Leaving the fallback
  decision to the row thread is fine.

**Finding 2 (adopted, reworded).** The row now says, accurately, that the reference-only run
hashes only the study module and `record.modules`, so it records no hash for this module either.
That is acceptable: the run's commit pins the bytes.

**Finding 3 (adopted).** The floors match my sweep: 8.2e-4 and 1.15e-4. The test thresholds on
replicate 0 are unchanged and still hold.

**Findings 4 and 10 (not adopted).** I accept both reasons. Finding 4 was optional, and G1's reach
for that class is measured in finding 4 above. The finding 10 sentence can wait for the
registration PR.

**Findings 5 to 9.** I accept moving them into the brief's readings.

### R1. Minor (new): `_committed_rows` breaks once the registration commits the `lmtp` rows

`_committed_table` (`canonical_mtp_pricing_censored.py`) indexes all of `replicates.parquet` by
`(scenario, replicate, estimand)` and does not filter on `implementation`. After the run lands,
the parquet holds `lmtp` rows under the same keys. `table.loc[(s, r, name), "estimate"]` then
returns a two-row Series, and `float()` raises `TypeError`. I reproduced this by concatenating a
copy of the rows relabelled `lmtp`.

The run itself is unaffected, because its workers read the committed directory before any
`lmtp` row exists. After registration, however, three fast tests would fail:
- `test_the_hook_writes_what_the_columns_state`
- `test_a_refit_that_drifts_from_the_committed_row_is_refused`
- the `_archive_columns` probe in any later run

Fix: filter on `rows["implementation"] == STUDY.implementation` in `_committed_table`. Adding a
two-implementation case to the drift test would pin it. The unit test's own `_committed()` has
the same shape. It reads `.loc[...]` row-wise, so it would also return two rows; filter it too.

Verdict: run. Fix R1 before the run if convenient. It must be fixed before the registration commit.

### R1 fixed (01efdac5)

`subject_index` in `canonical_mtp_pricing_censored.py` keeps only `implementation ==
STUDY.implementation` before indexing; `_committed_table` and the unit test's `_committed()` both
use it. New test `test_the_committed_rows_ignore_a_committed_comparator` appends a copy of the rows
relabelled `lmtp` (estimates moved by 1) and checks the index is unchanged. Reference test file: 17
passed. The brief runs at 01efdac5.
