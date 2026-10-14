# X31 `vector-mtp` study design: pre-run re-check (Opus high)

Reviewed: cleverly-tmle `claude/project-thread-11hqi6` at `8b0e5b9b`, diff `d62c0181..8b0e5b9b`.
Read-only. Nothing in the repository was edited, and the working tree is clean. I checked the
remediation against the original review (`X31-study-design-review.md`), the remediation record
(`X31-progress.md`, "Study design remediation"), the plan's section 12, the lmtp 1.5.4 source
copies (`scratchpad/x31design/lmtp_src/`), and the estimator code.

Probes (scratchpad `x31re/`). Every stream is fresh (`recheck_*`), so none is a declared stream.

| probe | what | result |
| --- | --- | --- |
| `mytmle.py` | an independent re-implementation of the one-node `LTMLE` (quasi-binomial GLM, `D1^2`, `D2^2`, intercept fluctuation weighted by the ratio, EIF SE) | with the package's own `node_ratio` it equals the package to every printed digit, and the IC to 1.8e-15. The SE differs only by ddof (1999/2000) |
| `cfsim.py` | the same estimator with the **closed-form** ordered ratio, 40,000 replications, ordered law, `full`, n = 2,000 | std. bias 0.006, **SE ratio 0.9927 (MC SE 0.0035)**, coverage 0.9474, efficiency emp. 0.9989, rep. 0.9916 |
| `paired.py` | 240 paired draws: the package's density-route fit against the closed-form-ratio fit on the same draw | corr 0.9982; sd(diff) 0.059 bound-SD; package variance excess over closed form +0.012 (SE 0.008) bound-SD^2; package mean SE / closed form 1.0048 |
| `repro.py`, `repro2.py` | `generate_property_rows(budget=2)` at `n_jobs=1` against `n_jobs=3`, and a chunked per-fit-set assembly | serial = parallel exactly; chunked = serial exactly (CSV text equal with `float_precision="round_trip"`) |
| `run_properties_chunked.py` | a resumable chunked driver (below), smoke at budget 2 | decompressed output byte-identical to `generate_property_rows(n_jobs=1, budget=2)` |
| `pytest tests/unit/test_vector_mtp_design.py -n 3` | the design gate | 28 passed (5 min 27 s) |

## Verdict

**The Python property phase is clear to run**, with one operational condition (H1 below): use
a resumable, chunked run, not the single `generate_property_rows` call. The statistical design
of the Python phase has no BLOCKER. Every original finding is fixed in substance. B1 and H1 are
correct on the R side as far as I can check without lmtp. The open question on the ordered density
positive (0.968) is Monte Carlo noise, not a missing influence-curve term (section 2).

## 1. The original findings

| finding | status | evidence |
| --- | --- | --- |
| B1 `mtp = FALSE` | **fixed** | `lmtp_vector_adapter.R:93-105` calls `cf_density_ratios(task, learners_trt, TRUE, control, progress)`. The runner (`vector_mtp_runner.R:149`) and the parity script (`vector_mtp_parity.R:51`) reach it only through `lmtp_vector_density_ratios`. `test_every_vector_path_ratio_fit_passes_mtp_true` parses all four vector-path R files and asserts `TRUE` and no `lmtp_tmle_with_folds`. Its reader is shown to see `FALSE` in the shared adapter (`test_the_argument_reader_sees_the_mtp_flag`). lmtp `followed_rule` returns all-TRUE under `mtp = TRUE` (`utils.R:24-27`). |
| B1 witness | fixed, wording nit (L3) | `vector_mtp_parity.py:157-163`. Under `mtp = FALSE`, lmtp's positive fraction falls to the unmoved share, so the witness fails as intended. |
| H1 feature inside the learner | **fixed** | R `logratio_learner` computes `log(pmax(r, 1e-13))` from each row's own `F, D1, D2, W1, W2` (`vector_mtp_logratio.R:86-101`). lmtp's `stack_data` swaps only the node's treatment columns (`density_ratios.R` copy), so each stacked copy reads its own value. Python `OracleLogOdds._feature` does the same. One plan per fit on both sides (`CLASSIFIER_PLANS`, runner `classifier_plans`, gate tests). The R `ordered_ratio` matches the Python one line for line, and the grid straddles every break (`test_the_parity_grid_straddles_every_break`). The 0.999 screens agree (`VECTOR_RATIO_SCREEN`, `screen_classifier`). The exception is withdrawn (`canonical_vector_mtp.py:132-135`). |
| H2 | fixed | `publication_policy="reporting"`; the red-cell reading is declared (`canonical_vector_mtp.py:120-141`). |
| H3 sizing | fixed (oversized, see M2) | `CALIBRATION_REPLICATES` sized by `test_the_calibration_family_survives_its_probe_error` (joint 0.933 at probe -1 MC SE). The bands are the shared `Margins()` and the shared `EFFICIENCY_RATIO_BAND = (0.90, 1.10)` (the same in `cde_tmle`, `categorical_longitudinal`). They are not tuned. |
| H4 parity outcomes | fixed | `compare` returns `exact` only below `SMOKE_GATE`. It returns `blocked` for every other reading, the sub-`1e-4` case included, until a named cause is recorded (`vector_mtp_parity.py:165-183`). Main exits nonzero unless `exact`. |
| M1 | fixed | `flag_scaled__declared_preimage` is in `PROBE_BIAS` and the bias family products. |
| M2 Jacobian / image controls | **fixed, and they discriminate in both directions** | See below. |
| M3 four legs | fixed | `ROBUSTNESS_CONFIGURATIONS` (`vector_mtp_properties.py:134-139`). `outcome_correct` = correct Q with the marginal oracle density, and `RichPseudo` at the first node. The union-model band (0.1, 10) admits the measured SE ratios of 1.33 to 1.76. |
| M4 | deferred by method | R-smoke budget method recorded. Under the new rule this no longer gates the merge. |
| L1 to L5 | fixed | `density_defect` takes `*args` (the HEAD 6-argument `cut` against the 7-argument `_enumerate` was a real `TypeError`, confirmed in `git show d62c0181`). It refuses a nested patch, and the test checks the restore. LTMLE `n_jobs` defaults to 1 (`longitudinal/estimator.py:4067`), so no sub-process escapes the patch. |

**M2 in detail.** The Jacobian defect sets every positive term weight to 1. The only non-unit
slope is the `D1` scale, because the `D2` shift has slope 1. The image defect feeds the
evaluated value's own doses into `_image`, and `_image` is called only at
`joint_density.py:901`. Both match `common.ordered_ratio(..., defect=...)`. The test
`test_each_ordered_defect_is_the_closed_form_defect` gives corr > 0.99 and means within 0.01, and
it passed here. The positive arm is the witness for the component. If the package dropped the
Jacobian or read the shifted `D1`, the declared arm would carry the exact-law shift. That shift is
0.47 SD (Jacobian, Hajek standardization) or 1.02 SD (image), and the bias rule's positive limit
at R = 1,000 is 0.168. So the declared arm fails, and the displacement collapses to 0, below
0.10. With the correct component, the declared arm reads -0.014 and -0.009 SD (Hajek, 8,000) and
passes with probability near 1. The control arms clear `bias_discriminated` by more than 4 MC SE.
`crossed` is the correct fix for the blind `full`/image cell (exact-law shift 0.000). Its truth,
its identity test and its simulation check pass.

## 2. The ordered density positive (SE ratio 0.968, coverage 0.940)

**Reading: acceptable Monte Carlo noise. There is no defect and no missing influence-curve term.**

- The EIF of a known, piecewise-smooth policy is `r (Y - Q) + Q(d(A,H),H) - psi` (Díaz et al. 2023).
  The ordered read of the natural `D1` changes `r` and `d`, not the form, and `d` is a known
  function of observed values. The package's IC is exactly this. My re-implementation reproduces
  it to 1.8e-15 from the package's own `node_ratio`.
- The same estimator with the closed-form ratio over 40,000 replications gives an SE ratio of
  0.9927 ± 0.0035, coverage 0.9474, and empirical efficiency 0.999. The small deficit is the usual
  in-sample IC deflation, and it is far inside [0.93, 1.07].
- The binned oracle ratio adds almost nothing. Over 240 paired draws, the package minus the
  closed-form estimate has SD 0.059 bound-SD, with corr 0.998. The package's variance excess is
  +0.012 ± 0.008. Combined, the package cell's expected SE ratio is about 0.991 (± about 0.006),
  and its empirical efficiency is about 1.005.
- The remediation probe (0.968, MC SE 0.014; efficiency 1.032, MC SE 0.015) is about 1.6 to 1.8
  MC SE from that. One such reading among six positives is unremarkable. The same law and plan on
  the classifier route reads 0.990 and 1.003. The 2,400-draw probe itself already passes the
  declared rule: SE-ratio CI [0.935, 1.005] and coverage CI lower about 0.928 are both inside
  their bands.
- The band is the shared registry default (`Margins()`, asserted in `test_the_declared_numbers`),
  so it is honest. R = 19,200 is not tuned to pass a bad cell. It is a size driven by a noisy
  probe, and it is oversized (M2).

## 3. Findings

### BLOCKER

None.

### HIGH

**H1. The recorded cloud command is one 30-hour, non-checkpointed job.**
- Evidence: the property phase is about 122 CPU-hours (`canonical_vector_mtp.py:153-179`;
  remediation budget). On this 4-core container that is about 31 hours of wall time. The
  docstring's 10.5 hours assumes 12 workers.
- `generate_property_rows` is one `map_parallel` call over about 110,000 payloads
  (`vector_mtp_properties.py:536-558`). `map_parallel` has no checkpointing
  (`cleverly/utils/parallel.py:29-52`), and the regenerate checkpoints do not cover it. One
  interruption (session end, the 2-hour background-task cap, OOM) loses the whole phase.
- Fix: run it chunked and resumable. `x31re/run_properties_chunked.py` fits each fit set in
  replicate chunks (default 1,200, about 30 minutes at 4 workers). It skips finished chunk files.
  `assemble` reproduces `generate_property_rows` exactly: concat, then `calibration_controls`,
  then column order and sort, then the same `write_csv`. Verified byte-identical decompressed at
  budget 2.
- Run it detached (`setsid nohup ... &`) with `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`,
  `--jobs 4`. Then run `assemble` and copy `property-replicates.csv.gz` and `properties.csv` to
  `tests/canonical/vector_mtp/`. The file name inside the gzip header is `property-replicates.csv`
  either way, so the bytes match a local run.

### MEDIUM

**M1. No Python-only merge path exists yet for the new rule.**
- `regenerate` publishes only with a reference phase, and `--skip-reference` needs committed
  lmtp rows, which do not exist. The fast tier fails 54 `vector-mtp` ids while the artefacts are
  absent (remediation record).
- The manifest records one module set for both phases, and three R files are in
  `STUDY.modules` (`canonical_vector_mtp.py:362-367`).
- Fix (orchestrator):
  - Define how the row merges on the property artefacts alone: reference rows pending, and the
    fast-tier gates that read them deferred.
  - Freeze the property-determining modules (`canonical_vector_mtp.py`,
    `vector_mtp_properties.py`, `vector_mtp_common.py`, `oracle_density_bins.py`,
    `fractional_glm.py`, `evidence/*`) between the cloud run and the later local R run. Or declare
    any edit as result-neutral in `tests/canonical/provenance-revisions.md`.
  - Consider running the Python primary fits (`draw_and_fit`, 4 x 1,000, 2.1 CPU-hours) in the
    cloud too. Their truth rows are Python-only verdicts.

**M2. Two cells are oversized. This is optional, and only for speed.**
- `longitudinal_vector_ordered_density` at 19,200 costs about 32 CPU-hours. With section 2's
  estimate (0.991, 1 SE toward failing 0.985), R = 4,800 passes every leg with probability above
  0.999, and it saves about 24 CPU-hours (about 6 hours of wall time at 4 workers).
- `DOUBLE_ROBUST_REPLICATES = 2,000` was raised for one cell (point `outcome_correct`, 0.873 at
  1,000). The eight `LTMLE` DR cells pass at 1,000 with probability at least 0.99. Per-cell DR
  replicates would save about 14 CPU-hours.
- Either change is a pre-run re-sizing by the declared rule, not a margin change. Record this
  probe in `PROBE_CALIBRATION` and the docstring if you adopt it. Keeping the current sizes is
  statistically harmless.

**M3. Record the section 2 diagnosis in the design test.**
- The remediation left the 0.968 cell as an open concern.
- Fix: add the closed-form-ratio reduction (40,000 replications: SE ratio 0.9927, coverage
  0.9474) and the paired package probe (240 draws) as records. The pre-run declaration then says
  why the cell is expected to pass, and it reads the result honestly if it does not.

### LOW

- **L1.** The classifier `PROBE_CALIBRATION` rows come from the pre-remediation `OracleLogOdds`
  (sklearn `LogisticRegression`, lbfgs `tol=1e-4`). The current one is `QuasiBinomialGLM`
  IRLS, `vector_mtp_common.py:1238-1242`. It is the same unpenalized MLE, so the effect on SE
  ratios is negligible. State that provenance in the record.
- **L2.** The `jacobian_necessity` description reads "the inverse derivative of each dose map"
  (`evidence/descriptions.py`, PROPERTIES). Only the `D1` scale has a non-unit Jacobian under
  `full`. Say "the `D1` map's inverse derivative", or "every non-unit Jacobian".
- **L3.** The nonzero witness compares 1.0 with 1.0 under `mtp = TRUE`. The package's floored
  log-ratio classifier never predicts 0, and lmtp bounds at `.Machine$double.eps`. It is not
  "the rows with a positive true ratio" (`canonical_vector_mtp.py:88-89`). It still fails under
  `mtp = FALSE`. Fix the wording only.
- **L4. Product, not study.** The vector density route's bin-crossing warning misfires on a gated
  dose map.
  - Under `flag scaled`, the warning counts every row, rows the dose map never moves included, and
    reports about 42% crossing.
  - It also says "the clever covariate is exactly one" for the rest. That is false where the flag
    moves (`interventions/policy.py:2876-2886` → `learners/density.py:964-985`).
  - Fix: compute the crossing share over the rows where that component moved, or reword the
    warning for vector nodes.
- **L5.** The docstring budget gives 12-worker wall time only. Add the cloud figure (about 31
  hours at 4 workers) and the chunked procedure.

## 4. Python-only phase: can it run on its own, and is it reproducible?

- **Yes.** `generate_property_rows` depends on nothing in R. It reads `vector_mtp_common`, the
  oracle learners, and `stream_seed(STUDY, "property_sample", family, label, r)`, and each fit is
  deterministic (`random_state=0`, oracle nuisances).
- `calibration_controls` seeds its noise by `stream_seed(record, "efficiency_noise", label)`. The
  bootstrap in `summarize_properties` is seeded too.
- Reproducibility probe: serial = 3 workers, exactly. The chunked assembly is CSV-text-identical.
  The gzip bytes differ only by the file name stored in the gzip header (verified: decompressed
  identical).
- `--skip-properties` (`tests/canonical/regenerate.py:1043-1060`) copies committed
  `property-replicates.csv.gz` and `properties.csv` from `tests/canonical/vector_mtp/` into the
  run. So the local R run can reuse the cloud artefacts at the same commit, or at a later commit
  with the M1 provenance rule.
- The design gate passes (28 tests).
