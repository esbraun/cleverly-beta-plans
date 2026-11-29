# Fix-7 study-design faults: plan

Rev 6, 2026-11-29. Code at cleverly-tmle main `305c37c`.

Fix-7 holds five red-cell owners whose cells are red because of how their study was sized or
declared, not because of a defect in `cleverly`: `F1-power-design`, `RM18-ordinary-weighted`,
`RM18-boundary` (the `lmtp` SE convention only), `X82-short-study-sanity` and
`adaptive-iptw-composite-l3`. The TRACKER said each would be re-declared "at the study's next
regeneration". No open row regenerates any of these studies (checked 2026-11-29: X81's plan
section 5 leaves `adaptive-iptw` alone; no other row names them), so waiting leaves the 14 red
cells Fix-7 re-declares (15 with the ordinary-weighted calibration cell, which regenerates with
them) published with no end date. This plan re-declares each design and
regenerates each study on its own, one cleverly-tmle PR per part.

The row closes when its five parts merge: three owners close (`F1-power-design`,
`X82-short-study-sanity`, `adaptive-iptw-composite-l3`) and two are narrowed
(`RM18-ordinary-weighted` keeps its calibration cell, `RM18-boundary` keeps its six cells outside
the paired comparison), if every re-declared cell passes. A re-declared cell that reads red keeps
its owner with the new reading after the diagnosis in "Red cells".

## 0. Sources read

No new theory is used. Every rule below is a repository rule.

| source | locator | what it gives |
| --- | --- | --- |
| `guide/studies.md` | "Sizing", "Design rules", "Red cells" | power cells reach the floor before declaration; calibration families sized family-wise; primaries at 1,000 or more; "Influence-curve centring must match the comparator"; be choosy about reruns; no gaming |
| cleverly-tmle `docs/development/testing-strategy.md` | "Targeted reruns" | a targeted rerun needs a fixed design (sizes preserved, `:93`), so every part here is a complete rerun |
| cleverly-tmle `docs/roadmap.md` | lines 50, 588, 589, 591, 606, 625, 626 | each owner's reading and its closing condition |
| `tests/diagnostics/rm18_ordinary_weighted/ow-c-reading.csv` | OW-C | `b_inf` = -0.022051, fresh SD 0.064628 (99% 0.0623 to 0.0669), `p_1200` = 0.7188 |
| `tests/diagnostics/rm18_boundary/bd-p1-comparisons.csv`, `bd-p2-comparisons.csv`, `pilot.csv` | BD-P1, BD-P2 | native (uncentred) `lmtp` SE: coverage-difference bounds -0.0345 / -0.0337 at 19,892 draws, inconclusive; Hájek (centred) SE: -0.0020 / -0.0049, equivalent; on the registered 800 draws BD-P1 reads all three paired rows equivalent under Hájek; `cleverly` rows calibrated (SE ratio 0.99 to 1.00) |
| commit `69de6f8` (GitHub) | message and diff | the control precedent: a weakened control is re-declared with an exact-law design test and a partner mutation, positives unmoved, no margin changed |

## 1. Scope

Five parts, each a complete rerun under a declaration committed before its run. No margin, floor,
band or reading rule moves in any part. Section 5 declares, before any run, the expected reading
and the routing of every cell that is red today in each regenerated study.

Out of scope: the six `RM18-boundary` "truth satisfies the gate" cells outside the paired
comparison (five in `canonical-multi-arm-ctmle-selector`, `canonical-drtmle` and
`canonical-multi-arm-drtmle`, which are not regenerated, and `double_robustness/static__both_wrong`
of `weighted-ltmle-crossfit`, which part C regenerates and section 5 routes), the
`RM18-ordinary-weighted` calibration cell (routed in section 5), and the not-scheduled owners in
TRACKER's fix section.

### Part A: `stochastic-categorical-ltmle` power cell (`F1-power-design`)

The fault: `power/mix__alternative` shares `NULL_N = 4_000`
(`tests/studies/stochastic_categorical_ltmle_properties.py:125-126`, used at `:525-526`), copied
from `canonical-categorical-ltmle` where the contrast is 0.125. Here it is -0.0488, so the exact
power is 0.5365 (`tests/unit/test_stochastic_categorical_ltmle_design.py:320-344`). The guide's
"Power cells" rule (exact-law power at the floor before declaration) was not met.

The fix: a new `POWER_N = 10_000` for the power fit set only. By
`design_power(contrast, EFFICIENCY_SD["mix"], n)` the exact power is 0.9004, and
`power_cell_pass_probability(0.9004, 800)` is above 0.999 (checked at `305c37c`). 8,000 gives
power 0.827 and pass probability 0.23 at R = 800. The law, R = 800 and the floor
(`MINIMUM_POWER = 0.80`, `tests/studies/evidence/property_verdicts.py:94`) stay.

The type-I cell keeps `NULL_N = 4_000`. It passes, its size is right, and the pair's purpose (an
inert test cannot pass the type-I cell) holds at both sizes: the same Wald test rejected at 0.5575
at n = 4,000 in the run the manifest baseline records (`cef2aa6`/`6016304`), so it is not inert. The declaration says so.

Seeds: the power fit set gets a separate seed-suffix field, read only by `_seed`
(`:548-549`), so its draws are fresh. The fit-set label stays `alternative`, because `_cells_of`
builds the published cell from it (`:915-917`) and `FIT_SET_SIZES` and `FAILURE_PROBE_200` key on
it; the published cell name `power/mix__alternative` is unchanged. Fresh seeds matter here:
`law.sample` draws `rng.choice(size=n)`, so with the old seed the first 4,000 rows at n = 10,000
would be the red run's sample. The failure probe (`failure_probe`, streams 0 to 199) was rerun on
the new fit set before the run: 0 failures in 200 (`a-failure-probe.txt` beside this plan).

Publication policy: the study stays `reporting` for this run, so the manifest's policy matches the
record (`test_method_evidence.py:569`). Once `F1-power-design` closes it is listed under
"reporting without red"; a return to `gated` waits for a later regeneration. The module's
"Re-registration" docstring states this and the new `POWER_N`.

The design test replaces the post-run reading test at `:320-344` with a pre-run sizing test:
`POWER_N`, the exact power (at least 0.88) and the pass probability (at least 0.95), with the
mutation that `NULL_N` gives a pass probability below 0.05.

Band-rerun bookkeeping: the committed manifest is a `targeted_band_rerun` composite and the study
is in `tests/canonical/band-rerun-plan.json`, so the slug joins `band_rerun.REGENERATED`
(`tests/studies/evidence/band_rerun.py:202`) with its run commit and reason.

Run: complete Python rerun with `--skip-reference`, written to an empty scratch `--output` outside
the repository from a clean pushed checkout with no symlinked `.venv`, then copied into the study
directory, so the manifest records a clean tree and `band_rerun.REGENERATED` accepts it. The `lmtp` primary rows stay valid (the
primary law, n, seeds and subject code are untouched, and the study has no `extra_artifacts` or
`reference_artifacts` hook). Smoke at `305c37c` on one cloud core: 0.26 s per power fit at
n = 10,000, 0.20 s per overfit fit, 0.06 s per calibration fit; the property phase is about
4 CPU-h. Cloud, one runner.

### Part B: `weighted-ltmle` static untargeted control (`RM18-ordinary-weighted`)

The fault: `targeting_necessity/static__untargeted` is a control whose exact-law bias `b_inf` is
0.341 of its SD against a margin of 0.25 SD, so the registered 1,200 replicates discriminate it
with probability 0.72 (OW-C), below `MINIMUM_POWER` = 0.80. A control is a discrimination cell,
and the guide's "Power cells" rule (power at the floor before declaration) was not met. The four
targeting cells share one draw, so the family reads red when the control is not discriminated.

Options weighed:

1. Re-declare the control's law (the roadmap's wording). The control already uses the least
   informative outcome learners (`DummyClassifier("prior")`, `DummyRegressor("mean")`,
   `weighted_longitudinal_properties_common.py:195-293`), so a stronger misspecification has no
   room. A stronger confounding law would make a stronger witness that targeting matters, but it
   moves every cell of the study, positives included, and needs a new exact-law design for each.
2. Size the targeting family from the control's exact-law displacement. The control's estimand,
   law and margin stay. R is chosen from `b_inf`, a population quantity no draw moves, and the
   registered draws stay in the reading as its prefix.

A larger R does make a red control cell easier to turn green, which is the shape the "no buying
replications" rule targets. Option 2 is still the right one, because the declared design broke a
rule that existed when it was declared (power below the floor), the input that sets the new R is
the exact law, not the observed reading, and nothing else about the test moves. The roadmap's own
closing condition asks only that the control discriminate. Choose 2; the roadmap line is rewritten
to match.

Size, conditional on the registered prefix: the first 1,200 draws read a bias of -0.019501
(`tests/canonical/weighted_ltmle/properties.csv`), less displaced than `b_inf`. With the mean
`(1200 * prefix + m * new) / R` and the new draws at `b_inf`, the discrimination probability is

| R | at SD 0.064628 | at SD 0.066923 (99% upper) |
| ---: | ---: | ---: |
| 2,800 | 0.963 | 0.844 |
| 3,200 | 0.986 | 0.920 |
| 3,600 | 0.995 | 0.960 |
| 4,000 | 0.998 | 0.981 |

(plan review appendix A3). R = 3,600 is the smallest multiple of 400 at 0.95 or more across the SD
interval, and is declared. The larger R also narrows the positive `targeted` cells' equivalence
intervals and steadies the family displacement (population value about 0.32 against 0.25); the
positives read 0.035 SD and -0.009 SD today, far inside the margin, so neither hides anything.

The design test computes `b_inf` on the exact selected frame (`rm18_shared.exact_selected_frame`
and the OW-C formula, `tests/diagnostics/rm18_ordinary_weighted/run.py:160-200`), asserts the
conditional probability at the declared R over the SD interval, and carries a partner mutation:
with the weights dropped from the untargeted plug-in `b_inf` moves (the diagnostic's nonzero
witness), and the registered design's unconditional `p_1200` = 0.719 is below 0.80 (at R = 1,200
the conditional probability is not defined: the run is the prefix).

Second look: the registered 1,200 draws are read again inside the 3,600. At the margin a two-look
test at most about doubles the per-look 0.005 false-discrimination rate, to about 0.01, which the
declaration states.

Code care: `NECESSITY_REPLICATES` lives in `tests/studies/weighted_longitudinal_properties_common.py:42`
and `_payloads(record)` is its only reader for both studies. The override is keyed by the record
(or passed from `weighted_ltmle_properties.generate_property_rows`), so the cross-fitted study's
payloads and results do not move (its module hash changes; that is recorded, not gated). The new
targeting seeds (replicates 1,200 to 3,599) collide with no registered or OW diagnostic seed (plan
review appendix A8).

Run: complete Python rerun with `--skip-reference`; the R `ltmle` reference rows stay valid (the
primary law, seeds and n are unchanged, and `reference_sha256` covers only the Dockerfile and R
sources). Budget from a smoke before the brief; the OW diagnostics suggest a few CPU-h. Cloud.

### Part C: `weighted-ltmle-crossfit` comparator SE convention (`RM18-boundary`)

The fault: every paired row compares `cleverly`'s centred influence-curve SE with `lmtp`'s native
SE, `sd(eif * w) / sqrt(n)`, which is uncentred
(`tests/canonical/weighted_lmtp_ltmle/run_study.R:57-62`, `:76-80`, `row_for` at `:90-104`; the
ATE rows use `ife`'s Horvitz-Thompson SE, `:127-139`). The two red paired rows measure the
convention, not the implementations. `guide/studies.md` "Design rules" says "Influence-curve
centring must match the comparator".

The declaration: the paired comparison reads the Hájek (centred) standard error,
`sd(w * (eif - estimate)) / sqrt(n)`, computed by the harness from `lmtp`'s EIF, for every paired
row, the ATE rows included (one convention per comparison). This is the harness's SE on `lmtp`'s
influence function, not the SE `lmtp` reports, and the page says so. `cleverly` does not change. The
native and Horvitz-Thompson columns stay in `reference-inference.csv.gz` as published diagnostics.

The evidence the declaration rests on is BD-P2's 19,892 fresh paired draws (Hájek equivalent on
both rows). The registered 800 draws are re-analysed, and BD-P1 already read them equivalent under
Hájek, so the rerun confirms a known result on those draws; the declaration says so. The swap cannot
hide a real difference: the mean-difference and RMSE legs read no SE, and `cleverly`'s own
calibration is gated independently.

Code:

- `run_study.R` `row_for`: `std_error` takes `hajek_standard_error` and the interval is rebuilt
  from it; `native_std_error` keeps the native value. A gated R-runner hash changes, which the
  complete rerun records anew (result-determining, so no provenance-revisions entry).
- The `reference_artifacts` hook (`tests/studies/canonical_weighted_ltmle_crossfit.py:144-193`)
  refuses today any run where `std_error != native_std_error` (`:167-168`). Its checks become:
  `std_error == hajek_std_error` exactly (the witness that the primary rows read the Hájek
  convention), `native_std_error == ht_std_error` (unchanged), and the HT-differs-from-Hájek
  nonzero witness (`:171-172`). A fast test feeds the hook a frame whose `std_error` is the native
  column and expects a refusal.
- A Python-side swap from the committed `reference-inference.csv.gz` was rejected:
  `regenerate.py:2411-2427` refuses `--skip-reference` here, and a second reading path would leave
  the primary rows and the R source describing different conventions.

Run: complete rerun with R, so local (R downloads are blocked in the cloud). BD-P2's 19,892 paired
draws took 16,350 s on 16 cores, so 800 replicates are well under an hour of R time plus the Python
phase. Local Study queue item, ahead of the pending R comparator items 64 to 66 because it moves
Python verdicts of a fix row.

### Part D: refutation sanity phases (`X82-short-study-sanity`)

The fault: the primary (sanity) phase of `refuter-calibration-longitudinal`,
`refuter-calibration-point`, `refuter-calibration-band` and `refuter-sampled` declares
`PRIMARY_REPLICATES = 200` (`tests/studies/refuter_calibration_longitudinal.py:291`,
`refuter_calibration_point.py:221`, `refuter_calibration_band.py:226`, `refuter_sampled.py:240`).
At true coverage 0.95, 200 replications cannot clear the 0.90 floor at 99% confidence (pass
probability 0.455), and the project rule is primaries at 1,000 or more, which the declaration did
not meet.

The fix: `PRIMARY_REPLICATES = 1_000` in each. At perfect calibration the coverage leg (the binding
one) passes with probability above 0.997 per row and the six-row family above 0.99, also
conditional on the registered prefixes (family 0.997); at a true coverage of 0.94 the family passes
with probability 0.911 given the prefixes (0.873 unconditionally). The 200 registered draws are
read again inside the 1,000; the two-look bound of Part E (at most about 0.01 per row at the floor)
applies and is stated. 800 meets neither the primaries rule nor the 0.94 case as well. Each study's
design test asserts the truth-gate pass probability at the declared count, with the mutation that
200 gives a family probability below 0.05. The sanity phase shares no fits with the property cells
(`draw_and_fit` builds only primary rows; property trials use their own streams), and
`replicate_seed` depends on the replicate index only, so the first 200 draws are the registered
ones and the property cells do not move. `tests/canonical/declared_run.py:214-229` refuses
`--replicates`, so the count changes in the module.

The SE-ratio recheck the owner asks for. The truth gate's SE screen [0.80, 1.20] cannot see a 7%
departure, so the declaration adds a published SE-ratio reading of every one of the six rows,
declared before the run, by the direction of the 99% bootstrap interval:

| interval | reading | consequence |
| --- | --- | --- |
| entirely below 1, no independent evidence | anti-conservative SE | defect suspect: diagnosed with paired fresh-seed arms ("Red cells") before the owner closes, whatever the truth gate reads |
| any interval, on a row with independent evidence (this row comes first) | read against that evidence | consistent when this interval overlaps the evidence's 99% SE-ratio interval; a defect suspect when the two are disjoint |
| entirely above 1, no independent evidence | conservative SE | published as conservative when the lower end is at or below 1.07; a defect suspect when the whole interval lies above 1.07 (the SE is more than 7% too large, outside the calibration band) |
| contains 1, inside [0.93, 1.07], no independent evidence | calibrated within the band | none |
| contains 1, leaves [0.93, 1.07], no independent evidence | under-resolved | published as such; no consequence for the owner, since the truth gate is unchanged |

Two rows carry a signal today. `refuter-calibration-longitudinal`'s `end_of_study/ate` (the SDR
fit) read 0.9271; its interval excludes 1 at 1,000 draws with probability 0.017 at a true ratio of
1 and 0.78 at 0.93 (plan review 2, finding 3). `refuter-sampled`'s `gaussian/ate` (the T1 Gaussian
fit) read 1.197 (99% 1.066 to 1.373), above 1; given that prefix its interval still excludes 1 with
probability 0.14 at a true ratio of 1 and 0.31 at 1.015. That row's independent evidence is the
same study's 1,000 I2-F trials of the same configuration on other seeds (SE ratio 1.015, coverage
0.950), which read calibration, not conservativeness. So the sampled row's interval, in any
direction, is read against the I2-F trials' 99% SE-ratio interval (1.0152, about 0.958 to 1.082),
computed from the committed `trials.csv` (`full_estimate`, `full_std_error`) by `se_ratio_interval`
with the seed `stream_seed(STUDY, "fix7", "i2f-se-ratio")`, declared here: overlapping means the two agree, and disjoint is a defect suspect
diagnosed before the owner closes. The I2-F interval is read from the `cell == "I2-F"` rows of
`trials.csv` as committed at `305c37c`; the regenerated file must reproduce it, and a test checks
that. The other five rows have no independent evidence and take the "no independent evidence" row
of the table.

The table is applied in code, not by eye: `se_ratio_reading` in `test_refuter_sanity_sizing.py`
classifies an interval, a test feeds it one interval per table row and recomputes the I2-F
interval, and the registration PR publishes the six readings it returns. Every defect suspect
(below 1, disjoint from I2-F, or whole interval above 1.07) is diagnosed with paired fresh-seed
arms ("Red cells").

Run: complete reruns, no R reference in any of the four, cloud. Last wall times on 4 cores:
682 s, 6,123 s (resumed), 393 s on 16 cores, 3,220 s. One runner runs all four in sequence; budget
from a smoke of the primary fit of each.

### Part E: `adaptive-iptw` family sizing (`adaptive-iptw-composite-l3`)

The owner's one cell cannot close any other way: the study's streams are per replicate, so a
regeneration at `R_BIAS = 400` refits the same 400 seeds and reads the same red. The question is
whether a larger R is a design fix or a rerun bought to turn a chance red green.

The calibration family broke an existing rule: `R_CAL = 2_000` was sized per cell at 0.90
(`tests/unit/test_adaptive_iptw_study_design.py:624-630`), while "Calibration budgets across arms"
requires a family-wise pass probability of 0.95; the 31 cells pass together with probability
0.13.

The bias family met its per-row rule (`R_BIAS = 400`, 0.984 at b = 0), so resizing it is a new rule
for this study, and is defended on these grounds:

- The study's verdicts are a family conjunction. The 14 `targeting_necessity` rows go red through
  `bias/ate__rate` alone, so the family's pass probability, 0.23 at the declared sizes, is the
  probability the study reads as its design says. A conjunction is sized family-wise.
- The red draws stay as the prefix, so this is a second look at the same cells, not a redraw. At
  the margin a two-look equivalence test at most about doubles the per-look 0.005 false-pass rate,
  to about 0.01, which the declaration states.
- An independent diagnostic on 4,000 disjoint draws reads composite-l3 at -0.011 SD (99% -0.052 to
  0.030), so the prefix's -0.153 SD is not the population value.
- Conditional on the prefixes, at the declared sizes, composite-l3 combines to about -0.058 SD
  (± 0.075) and `ate__rate`, whose prefix is its 600 raised draws, to about 0.121 SD, both inside
0.25 (`ate__rate` passes with probability about 0.996 given its prefix).

The rule is declared for this study's family, and proposed for `guide/studies.md` "Sizing" in a
separate plans PR once the part merges, so the guide change is reviewed on its own.

The family's members, declared: the gated bias rows (positive and control), the `root_n_points`
ladder rungs, the targeted `targeting_necessity` rows, their displacements and the ladder slope;
the flexible-learner rows and the diagnostic `spread` row stay routed out (`PRE_ROUTED`). Every
stream that hosts a member is sized:

| constant | today | declared | why |
| --- | ---: | ---: | --- |
| `R_BIAS` | 400 | 1,200 | the smallest multiple of 400 with the 77 non-ladder bias rows at 0.997 (1,000 gives 0.984) |
| `R_LADDER` | 1,000 | 1,400 | the ladder rungs run on `R_LADDER` (`canonical_adaptive_iptw.py:92`, scenes `p_ladder_*` at `:714`), and the n = 500 rung alone passes with 0.912 at 1,000; the 80-row family reads 0.951 at 1,200 and 0.977 at 1,400 (review appendix A5), and 1,400 leaves room for the displacement and slope terms |
| `R_RAISED` | `p_rate` 600, `rm` 800 | `{}` | both raised scenes are below the new `R_BIAS`, and the design test's per-scene smallest count starts at `R_BIAS` |
| `R_CAL` | 2,000 | 4,400, set by the rule below | the per-arm-at-target fallback rule of "Calibration budgets across arms" with the study's `SE_NOISE`, both clauses |

`R_CAL`, by both clauses of the fallback rule (`guide/studies.md:136-139`). First clause: at
target, the 31-cell family passes with probability 0.977 at 3,600, the smallest multiple of 400 at
0.95 or more. Second clause: the committed 2,000-draw reading is each cell's plug-in pilot. A
confirmed departure is a cell whose 2,000-draw SE-ratio interval excludes 1 or whose coverage
interval excludes 0.95; there is none (the clustered cell, the furthest, reads 1.031 with 0.990 to
1.072, and no coverage interval excludes 0.95; plan review 4), so no cell is diagnosed before the
declaration. Each cell's plug-in pass probability is then computed conditional on its 2,000-draw
prefix, with the spread of `calibration_pass_probability` (`tests/studies/canonical_full_refit_bootstrap.py`)
and the study's `SE_NOISE` = 0.03: the mean of the combined run is `(2,000 * prefix + m * plug-in)
/ R` and its spread that of the `m = R - 2,000` new draws. This model is fixed here because the
alternative (the committed bootstrap half width) gives 400 fewer. At 3,600 only the clustered cell
is below 0.90 (0.86); the six cells green today clear it given their prefixes (lowest 0.905). At
4,400 the clustered cell reaches 0.93 (plan review 3). `R_CAL` = 4,400 is declared, the smallest
multiple of 400 at which every cell is at 0.90 or more and the family at target is above 0.95.

The design test reads the 31 pilot readings (SE ratio, its interval and coverage) from a frozen
constant table in the test, transcribed from the committed `properties.csv` at `305c37c`, not from
the artifact, because the regeneration overwrites that file.

The design test asserts the family probability over exactly these members at the declared counts,
with the old counts as the mutation, and recomputes `expected_chance_reds`
(`test_the_declared_expected_counts_are_the_computed_ones`, `:794-797`; the manifest records it).
The existing per-row smallest-R tests (`test_r_cal_is_the_smallest_multiple_of_200...` `:624-630`,
`test_r_bias_is_the_smallest_multiple_of_200...` `:649-654`, `test_r_ladder_is_the_smallest...`
`:684-703`) and `test_each_bias_scene_runs_the_smallest_count_that_passes_its_rows` (`:656-670`)
are replaced by the family-wise assertions, keeping each per-row floor (0.90) as a separate check
at the new counts. These are gate rewrites; the PR body names them. The declared family as a whole,
displacements and slope included, reads 0.962 at `R_BIAS` 1,200 and `R_LADDER` 1,400 (review 2,
finding 4), and those are the smallest sizes at which it reaches 0.95.

`PRIMARY_REPLICATES = R_CAL` (`canonical_adaptive_iptw.py:1025`), so the primary truth rows rise to
4,400 too; that is declared, and the README's "2,000" (`README.md:90`) changes with it.

Comparator: `canonical_adaptive_iptw.py:60-64` says the next result-determining regeneration clears
`pending_reference` and `comparison`. Clearing them is the wrong record, and Part E keeps both.
`pending_reference="drtmle"` with `PAIRED_ELSEWHERE = {"adaptive-iptw": "adaptive-iptw-pairing"}`
(`tests/studies/evidence/navigation.py:56`) is how the registry says this study's comparator ran in
another study: the pending-comparators table built from it (`navigation.py:180-200`) is the reader's
pointer to the pairing evidence, `test_method_evidence.py:4450-4462` pins it, and
`registry.py:359-365` and `:443-447` would force `comparison=None` and refuse the `drtmle`
`failure_bound`. `navigation.py:51-54` already says the study keeps its `pending_reference`, so
the module comment is what was wrong. Part E rewrites that comment, and with it every sentence the
regeneration would otherwise write again stale: `PENDING_REASON` (it says the comparator runs
"have not run"; it becomes "ran in `adaptive-iptw-pairing`"), the configuration's reference string
(`canonical_adaptive_iptw.py:1109`) and the README's sentence (`README.md:66-68`). The record's
fields, the page's comparator state and the grid row stay.

Band-rerun bookkeeping: `adaptive-iptw` is a `targeted_band_rerun` composite in
`band-rerun-plan.json`, so it joins `band_rerun.REGENERATED`, and
`tests/unit/test_band_rerun.py:130-131`, which uses `adaptive-iptw` as its example of a study that
is not regenerated, switches to another composite study that stays (or to a mutant manifest).

Run: complete Python rerun, no R reference. Budget: a fit-volume proxy scales the 4 CPU-h full run
by about 2.14 at these sizes (review appendix A9), and `R_CAL` = 4,400 adds about 22% to the calibration scenes and the primaries, so about 11 CPU-h. Cloud, one runner, or
two if the driver shards. Smoke first.

## 2. Theory

No estimator, estimand, influence curve or interval changes, so there is no linear-remainder
verdict to give. Part C changes which comparator standard error a paired verdict reads; the
centred form is the one whose estimand matches `cleverly`'s influence-curve variance.

## 3. Code

| part | files |
| --- | --- |
| A | `tests/studies/stochastic_categorical_ltmle_properties.py` (`POWER_N`, the power fit set's seed suffix), `tests/unit/test_stochastic_categorical_ltmle_design.py`, `tests/studies/canonical_stochastic_categorical_ltmle.py` (docstring `:43-49`), `tests/studies/evidence/band_rerun.py`, `tests/canonical/stochastic_categorical_ltmle/*` |
| B | `tests/studies/weighted_longitudinal_properties_common.py` (per-record override), `tests/studies/canonical_weighted_ltmle.py`, a design test (the study's own, or a new `tests/unit/test_weighted_ltmle_design.py`), `tests/canonical/weighted_ltmle/*` |
| C | `tests/canonical/weighted_lmtp_ltmle/run_study.R`, `tests/studies/canonical_weighted_ltmle_crossfit.py` (hook checks and declaration text), a hook mutation test, `tests/canonical/weighted_lmtp_ltmle/*` |
| D | the four study modules, four design tests, the four artifact directories |
| E | `tests/studies/canonical_adaptive_iptw.py` (constants; the comparator comment), `tests/unit/test_adaptive_iptw_study_design.py` (family-wise tests replacing the per-row smallest-R tests), `tests/studies/evidence/band_rerun.py`, `tests/unit/test_band_rerun.py`, `tests/canonical/adaptive_iptw/*` (README too) |
| every part | `tests/studies/evidence/red_cells.py`, `tests/studies/evidence/support_dispositions.py`, `src/cleverly/_support_rows.py`, any `EXPECTED_RED`/`PRE_ROUTED` sets, for every owner section 5 routes |

Tests that rebuild a reading from committed artifacts a part moves are rewritten in the same PR,
with the declared value frozen as a constant of the diagnostic run where the diagnostic stays, or
retired with the reading where it ends: `test_stochastic_categorical_ltmle_design.py:320-344` (A),
`test_rm18_ordinary_weighted_diagnostic.py` (B), `test_rm18_boundary_diagnostic.py` (`:165`, `:395`)
and `test_rm18_fixed_weights_diagnostic.py:36-46` (`DECLARED_EFFICIENCY`, read from the crossfit
`properties.csv`) (C), `test_adaptive_iptw_composite_l3_reading.py` (E). These are shared-test
edits; each PR body lists them and the implementation review confirms none weakens a gate.

## 4. Tests

Each part's design test carries a nonzero witness or a mutation: A, `NULL_N` fails the pass
probability; B, dropping the weights moves `b_inf`, and R = 1,200 fails the discrimination
probability; C, the hook refuses a frame whose `std_error` is the native column; D, R = 200 fails
the family probability; E, the old `R_BIAS`, `R_LADDER` and `R_CAL` fail the family probabilities.
Targeted test runs only, per the project instructions.

## 5. Studies

| part | study | change | R / n | pass probability | place | budget |
| --- | --- | --- | --- | --- | --- | --- |
| A | `stochastic-categorical-ltmle` | power cell n, fresh seeds | 800 at 10,000 | > 0.999 (power 0.900) | cloud | ~4 CPU-h |
| B | `weighted-ltmle` | targeting family R | 3,600 at 2,000 | control discriminated with 0.960 to 0.995, given the prefix | cloud | smoke |
| C | `weighted-ltmle-crossfit` | comparator SE convention | 800 at 2,000 (unchanged) | BD-P1 reads equivalent on these draws | local (R) | < 2 h |
| D | four refuter studies | sanity R | 1,000 | family 0.997 given the prefixes | cloud | smoke |
| E | `adaptive-iptw` | bias, ladder and calibration family R | 1,200; 1,400; 4,400 | bias family 0.962, calibration family above 0.95 at target, every cell at 0.90 or more given its prefix | cloud | ~11 CPU-h |

Declared readings, before any run, for every cell red today in a regenerated study:

| study | cells (owner) | expected after the change | routing |
| --- | --- | --- | --- |
| `stochastic-categorical-ltmle` | `power/mix__alternative` (`F1-power-design`) | passes | owner closes; if red, diagnose (power vs exact 0.900) |
| `weighted-ltmle` | the four `targeting_necessity` cells (`RM18-ordinary-weighted`) | pass, the control discriminated and the family clause met | leave the owner |
| `weighted-ltmle` | `interval_calibration/static__correctly_specified` (`RM18-ordinary-weighted`) | red again most likely: same 2,400 seeds, reading `finite-sample, contracting` (OW-A: SE-ratio interval 0.9788 to 1.0059 at n = 32,000) | stays with `RM18-ordinary-weighted`, which narrows to this cell |
| `weighted-ltmle-crossfit` | paired `ey_regimen[always]`, `[treat then continue if l2 positive]` (`RM18-boundary`) | equivalent (BD-P1 Hájek) | leave `RM18-boundary` |
| `weighted-ltmle-crossfit` | `double_robustness/static__both_wrong` (`RM18-boundary`) | unchanged: no SE convention enters it, same draws, reading `resolved: truth satisfies the gate` | stays with `RM18-boundary` |
| `weighted-ltmle-crossfit` | paired `ey_regimen[never]` (`RM18-fixed-weights`) | equivalent: BD-P1 Hájek lower bound -0.01875 against -0.025 on the registered draws | leaves `RM18-fixed-weights`; its claim in `red_cells.py` and the roadmap row at line 588 change in part C |
| `weighted-ltmle-crossfit` | `interval_calibration/static__correctly_specified` (`RM18-fixed-weights`) | unchanged: `cleverly`'s own calibration, same draws | stays with `RM18-fixed-weights` |
| `weighted-ltmle-crossfit` | the two ATE paired rows (green today) | stay `equivalent` under Hájek: lower bounds -0.01125 and -0.00875, calibration excess upper 0.0140 and 0.0168 | none |
| `weighted-ltmle-crossfit` | the `lmtp` truth rows (green today, published comparator readings with no gate) | `[always]` coverage 0.9625 to 0.9300, SE ratio 1.0897 to 0.9226; `[never]` 0.94875 to 0.9400, 1.0316 to 0.9990; `[treat then continue]` 0.97125 to 0.94125, 1.1109 to 0.9604; ATE always 0.9375 to 0.9350, 0.9810 to 0.9756; ATE treat then continue 0.9475 to 0.9450, 0.9888 to 0.9832; all ten still pass. An `lmtp` SE ratio near 0.92 is a published comparator reading | none |
| refuter studies | the six truth rows (`X82-short-study-sanity`) | pass; the SE-ratio readings of Part D are read before the owner closes | owner closes if all six pass and no row is a defect suspect under the Part D table, or each suspect's diagnosis with paired fresh-seed arms ("Red cells") finds no defect. Every suspect is diagnosed after the run and before the part's registration PR opens |
| `adaptive-iptw` | `bias/ey_low__composite_l3` (`adaptive-iptw-composite-l3`) | passes (prefix-conditional -0.058 SD) | owner closes |
| `adaptive-iptw` | `bias/ate__rate` and the 14 `targeting_necessity` rows (`adaptive-iptw-finite-sample`) | pass (prefix-conditional 0.121 SD against design b 0.086) | leave `adaptive-iptw-finite-sample` |
| `adaptive-iptw` | `interval_calibration/ey0__known_clustered__correctly_specified` (`adaptive-iptw-finite-sample`) | at R = 4,400 it passes the band [0.93, 1.07] with probability 0.93 given its prefix; a pass means equivalent within 7%, not calibrated at 1, and is published in those words | leaves the owner on a pass; stays with it on a red |
| `adaptive-iptw` | the six calibration cells green today whose unconditional plug-in pass probability is below 0.90 at 3,600 | pass (each at 0.905 or more given its prefix at 3,600, more at 4,400) | a red is read by "Red cells": a finite-sample red (SE-ratio interval contains its plug-in value and coverage is consistent with 0.95) joins `adaptive-iptw-finite-sample`; any other red is a defect suspect |
| `adaptive-iptw` | the three flexible-learner rows (`adaptive-iptw-flexible-learner`) | red at any R (standardized bias +1.18, -0.72, +0.83) | stay |

Any other change of verdict in a regenerated study is a defect suspect until explained; the stack
floats, so last-digit changes are expected and tolerated. A re-declared cell that reads red is
diagnosed first under "Red cells"; a finite-sample red keeps its owner with the new numbers.

Each part gets an Opus medium design review before its runner starts, then a smoke, then a brief.

## 6. Plots and assessment

Nothing changes: no estimator, engine, target or option is added.

## 7. Docs

Per part: the generated tables of the study's method-evidence page and its prose where it narrates
a routed cell; `docs/technical-reference/method-evidence/red-cells.md` (generated); the roadmap's
Red-cell owners rows and prose (lines 461-500, 588, 589, 591, 606, 625, 626) and the Fix 4 line at
50; the validation grid where a cell count or comparator state changes;
`docs/technical-reference/evidence.md:524` (A, the power-cell narration). Part C also rewrites the
page's "native Horvitz-Thompson influence-curve intervals" sentence (page `:34`, `:125`) and says
the SE is the harness's Hájek form on `lmtp`'s EIF. Part E updates the adaptive-iptw page's
comparator state. `python -m tests.docs_impact` per PR.

## 8. Order of work

The parts touch different studies and can run in parallel; they share the owner tables
(`red_cells.py`, `support_dispositions.py`, `_support_rows.py`, roadmap lines 588 to 626), so PRs
merge in the order they are ready and a later one brings in main only when GitHub shows a conflict.
Start order: D and A first (smallest, cloud), then E and B (cloud), with C queued locally as soon as
its code is reviewed. Fix-7 closes when the last part merges.

## 9. Open questions

None open. Settled in this revision, with the plan review's answers: part B sizes R rather than
changing the law, on the power rule and `b_inf`; part C applies the Hájek SE to every paired row;
part E sizes the whole study family-wise.
