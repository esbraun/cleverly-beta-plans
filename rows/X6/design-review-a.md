# X6 part (a): design review of `continuous-survival-variance`

Reviewer: study design review, 2026-11-14. Code at `x6-part-a` head `d5bd2ccb` (declaration
`8a840ff7` to `d5bd2ccb`, estimator change `99c20c7f..HEAD` in `src/cleverly/survival/` and
`src/cleverly/inference/`). Spec: plan rev 5, section 5.1 ("if S") and the ship rule. The rules
are `guide/studies.md` ("Sizing", "Red cells", "Design rules") and
`docs/development/method-benchmarking.md`. Nothing has run. I ran only the design test (15 passed,
1 skipped: the committed-readings test, as expected before a run). I also ran a 2-replicate smoke of
every cell at n = 400 through `_replicate`, `long_rows`, `candidate_readings`, `ship_rule` and
`floors`, writing nothing in the repository. The sizing numbers below come from
`tests/studies/repeated_sizing.py` at this head. The probes are in the session scratchpad
(`smoke.py`, `size.py`).

**Verdict: changes required.** One blocker (F1, sizing) and six majors (F2 to F7) change the
declaration before the pilot is briefed. The minors can land with them.

## What checks out

- **Cells and laws match plan 5.1.** V1 (cause-2 intercept -2.6, times its event-time quartiles),
  V2 ($\omega = (2, -1, 1.5)$; the risks are unchanged and the control's efficient SD rises),
  V3 (n = 500), V4 (`cross_fit=False`) and V7 ($0.3\,(X_3^2 - 1)$ in the cause-1 log hazard). The
  default Cox library is `treatment`, `main` and `interaction`, all linear in $X_3$
  (`cox.py:505-513`), so V7 lies outside every member. `X4 = 1{X3 < 1}` can absorb part of the
  curvature, which is why the pilot witness exists. The truths are quadratures of the closed-form
  CIF, the base law reproduces the registered truths to 1e-10 (design test), and the efficient SD
  reuses the registered closed form with each law's rates and propensity.
- **S is what the code computes.** In the smoke, over 180 target-fits, S ≥ IC everywhere,
  S = max(IC, PV) where `variance_rel_sd` > 0.125 and S = IC elsewhere.
- **The candidates and the N5 control.** `candidate_errors` (`readings.py:128-149`) builds IC, S,
  max, PV, PV-switched, oracle and no-square PV. For each PV candidate it also builds the
  width-matched `ic_k_<c>` = IC × $k_{\mathrm{row}}$, with $k_{\mathrm{row}}$ the candidate's mean SE
  over the IC's in that cell and row, and the paired 99% bootstrap interval of
  cov(candidate) − cov(IC × k). This is the plan's comparison of S with an IC of the same width.
  Each candidate's interval is the shipped one (range-logit levels, identity differences), and
  `test_the_shipped_interval_is_the_estimates` checks it against `make_estimate`.
- **The ship rule is coded as declared.** Harm: across all 90 rows (gated and first-quartile), S's
  SE-ratio interval wholly above 1.07, or its coverage interval wholly above 0.98, while the IC's is
  not. Benefit: one first-quartile row whose paired 99% bootstrap interval of
  $|\mathrm{cov}_{IC} - 0.95| - |\mathrm{cov}_S - 0.95|$ lies above 0. The floors follow plan 5.1
  rules 1 to 3, and the floor is a monotone cap (with a mutation test). The floors read S's rows if
  S ships and the IC's otherwise. The readings are code, written by `extra_artifacts`, and the
  committed-readings test recomputes the ship rule and floors from `candidate-readings.csv`.
- **Calibration at target.** At R = 3,600, SE ratio 1 and coverage 0.95, a row passes with
  0.99923. The 30 first-quartile rows pass together with 0.977, above the guide's 0.95. The
  shrunk-SE control (0.85) lies below the band with probability > 0.9999999.
- **Seeds.** `SEED` 2026611461 and `RESAMPLING_SEED` 2026611462 appear nowhere else under `tests/`
  (design test). Primary draws use `replicate_seed`, the pilot uses `stream_seed(STUDY, "pilot",
  cell, r)` (shown disjoint from the primary for the first 500 draws of each cell), and the readings'
  bootstraps use a `SeedSequence` over (resampling seed, cell, target). The paired candidates share
  fits and bootstrap indices on purpose, because plan 5.1 asks for every candidate and control on the
  same fits.
- **Smoke-run escape.** `refuse_undeclared` skips the pilot check only when `--replicates` is
  given, and `declared_run.run` then refuses the declared count and an output inside the repository.
  A declared run therefore always passes through `pilot_refusals`.
- **Deferred registration edits** (registry import, `EXEMPT_STUDIES`): acceptable, for the same
  reasons as the sibling review. A registered record without artifacts fails the fast tier.

## Findings

**F1 (blocker). The declared 3,600 primaries are below the shared primary rule, and the
mechanism that is meant to raise R ("up to the cap of 7,200") is not coded.**
`continuous_survival_variance.py:68-73`, `:36-42`; `test_..._design.py:27-30`; regenerate
docstring `:257-258`.

- *Scenario.* Plan section 5's preface sizes every study "from the shared rule on a pilot
  (`repeated_sizing.py`)". `primary_replicates(MARGINS, covered, 500, implementations=1)` for 60
  primary rows gives **6,000** at pilot coverage 0.95 or 0.94. Clause (a) binds: at the 0.2 margin,
  a row whose true bias is the design bias of 0.15 SD passes the bias gate with 0.664 at 3,600,
  0.903 at 6,000 and 0.952 at 7,200. The sibling study was sized by the same rule after review c's
  D1 (it now declares 14,800). Here a real but small bias in, say, a V7 cause-1 row would turn a
  primary row red one time in three. That caps $r^*_{\mathrm{prim}}$ and sends the row to
  diagnosis.
- The docstring, the docs page (`continuous-survival-variance.md:60`) and the regenerate script all
  say the pilot "can raise a cell's count up to 7,200". But the record holds one `replicates`, the
  design test pins it to 3,600, and no code computes a count from the pilot. The guide's at-target
  branch also never raises R from a plug-in reading: it extends the pilot to diagnose.
- *Fix.* Set `PRIMARY_REPLICATES` to max(3,600, `primary_replicates(...)` on the committed pilot,
  with `bias_groups` from the pilot's per-row biases), rounded to 400 and capped at 7,200. Assert it
  in the design test from the committed pilot, and make `pilot_refusals` refuse a declaration that
  differs. Drop the "plug-in raises R" wording, or code that rule if it is intended. Restate the
  budget: at 6,000 the primary is about 47 CPU-h, about 50 with the pilot and about 75 with the 1.5
  margin, still under the plan's 90.

**F2 (major). The pilot-extension check accepts any extension and never forces the diagnosis.**
`regenerate.py:311-314`; `pilot.py:175-199`.

- *Scenario.* `pilot_refusals` is satisfied once an extension cell holds more than 500 draws, so
  501 draws pass. The plug-in check is never re-read after the extension, so a confirmed departure
  goes undiagnosed. This is likely here. S's predicted first-quartile over-width rows near 1.035 pass
  with 0.615 at 3,600, and a 500-draw pilot reads the SE ratio only to about ±0.03 (SD
  $1/\sqrt{2 \cdot 499}$), so it can neither confirm nor clear the departure.
- *Fix.* Declare the extension size (for example to 2,000 draws per flagged cell, enough to tell
  1.035 from 1.0). Re-read `plug_in_checks` on the extended pilot. When a row is still below 0.90,
  refuse until a committed diagnosis note names it (a path checked by `pilot_refusals`), as the guide
  asks ("diagnose a confirmed departure before the declaration").

**F3 (major). The V7 halving rule and the witness can read a stale pilot, and "V7 reported" has no
mechanism.** `pilot.py:155-172`; `regenerate.py:306-310`; `law.py:37`.

- *Scenario.* The pilot rows do not record the coefficient they were drawn at. If halving fires,
  `QUADRATIC` becomes 0.15, and `v7_halving` re-read on the 0.3 rows still says "halve", so the
  check passes. But `v7_witness` and V7's plug-in check are then read on draws from the 0.3 law,
  with 0.3 truths. V7 could be gated at 0.15 on a witness measured at 0.3, which overstates its
  non-null bias.
- *Scenario.* A failed witness asks to "re-declare V7 as reported", but nothing declares what that
  means. `CELLS` and `ESTIMANDS` gate V7 in the performance tests, and the harm clause and floors
  read V7's rows.
- *Fix.* Write `quadratic` (or the law's truth hash) into every pilot row. Evaluate halving only on
  rows at 0.3, and require V7 pilot rows at the declared coefficient for the witness and the plug-in
  check. Declare now what reported V7 means: dropped from the gated scenarios, and whether it still
  feeds the harm clause and the floors. The plan's "V7 included" says it feeds the floors only while
  it is gated.

**F4 (major). The declared red-cell reading is looser than `guide/studies.md`.**
`regenerate.py:269-273`.

- *Scenario.* "A red primary row ... moves the record to `reporting` with owner row X6, and the run
  is repeated under the new commit with the same seeds." Under the guide, a red row is finite-sample
  only when its SE ratio's 99% interval contains 1, its coverage is consistent with 0.95 and the
  diagnosis finds no defect. Any other red row is a defect suspect: it is fixed and rerun under a
  fresh declaration, and it never ends as an owner row. As written, a defect would end as an owner
  row. Repeating the run on the same seeds without a change only re-stamps it. This is the same gap
  as review c's D2.
- *Fix.* State the three conditions. A finite-sample red caps $r^*_{\mathrm{prim}}$ and gets an
  owner row. Any other red is a defect suspect that is fixed and then rerun under a fresh
  declaration recording the change. Name what the merge gate is when the floor absorbs a red row: is
  the record still `gated`?

**F5 (major). Nothing declares or code-ties what happens when S fails the ship rule.**
`continuous_survival_variance.py:119-135`, `:298`; `readings.py:364`;
`src/cleverly/survival/result.py:87`; `engine.py:346`.

- *Scenario.* The primary rows and `performance-tests.csv` gate the reported (`std_error` = S)
  interval under the subject `cleverly-continuous-survival-switched`. If the ship rule fails, the
  floors read the IC, but the gated rows still describe S, which would not ship. The library
  default `variance="switched"` and `MEASURED_DEFAULTS["variance"]` are already set, and no test
  ties them to `ship-rule.csv`.
- *Fix.* Declare now how the fallback is published. The point estimates are identical, so one
  option is a declared second implementation `..._ic` whose rows are the same fits at
  `ic_std_error`, and which gates when S does not ship. Add a design test (live once the artifacts
  are committed) asserting that the engine default and `MEASURED_DEFAULTS["variance"]` equal
  `"switched"` if and only if `readings.ships(ship-rule.csv)`.

**F6 (major). The instrument controls are not cells, and their "void the run" verdict is read by
no code.** `readings.py:280-336`; `regenerate.py:279-280`;
`continuous_survival_variance_properties.py` (no family); docs page `:79`.

- *Scenario.* `s_pv130`, `s_never` and `s_shrunk` write `instrument_ok` to `ship-rule.csv`, but no
  test or driver step fails when it is False. The record declares no property family and no
  `DERIVED_CELLS`, so the controls have no named cell in the validation grid. Sharing the fits and
  the bootstrap indices is correct here (the plan asks for paired controls), but the guide's "own
  cells" and "gates read by code" rules are not met.
- *Fix.* Have `extra_artifacts` (or the committed-readings test) fail when any `instrument_ok` is
  False. Give each control a named row or cell the fast tier reads. Also compute the plan's
  "IC fails the calibration rule at the sparsest first-quartile rows" reading in code, as a row of
  `ship-rule.csv`, instead of leaving it as text (`regenerate.py:281-282`).

**F7 (major). The pilot does not check the failure bound.** `pilot.py:79-80`;
`regenerate.py:299-315`; `continuous_survival_variance.py:76`.

- *Scenario.* V3 (n = 500, about 8 sparse-cell events, 10 folds) and V1 (rare cause) are new
  regimes. The registered B1 runs lost 3 of 1,040 fits to `DataError`. If a cell loses more than 1%,
  the declared run fails its bound after about 50 CPU-h, and any re-declaration then follows a
  verdict.
- *Fix.* In `pilot_refusals`, refuse when a cell's pilot failure share (its exact upper bound, or
  plainly its point share) exceeds `FAILURE_BOUND`, and diagnose that cell before the declaration.

**F8 (minor). The shrunk-SE deviation is acceptable but mis-described.**
Docs page `:79`; `readings.py:27-28`, `:318-335`.

- *Scenario.* Under the primary rule a 0.85 SE gives Wald coverage 0.904. The coverage floor
  catches that with only 0.96 per row, so "every gated row red" holds with about 0.09. The deviation
  is therefore right, and plan section 5's preface states the control's power under the calibration
  band. But the page says the control "must fail every gated row" without naming the rule. That
  suggests the merge gate catches a 15% SE shortfall. It catches one only with a per-row power of
  about 0.96.
- *Fix.* Say "fails the calibration rule at every gated row". Report the primary-rule reading of
  `s_shrunk` too, so the gate's sensitivity is on record.

**F9 (minor). The paired interval of the plain coverage difference is missing.**
`readings.py:226-242`.

- *Scenario.* Plan 5.1 asks for "the paired 99% intervals of both differences": candidate − IC and
  candidate − IC × k. Only the second, and the benefit's distance-to-0.95 form, get intervals.
  `coverage_gain` is a point value.
- *Fix.* Add a bootstrapped `gain_{c}` statistic.
- *Nit.* $k_{\mathrm{row}}$ is held fixed inside the bootstrap, so `matched_low/high` slightly
  understate their width. Either note it, or recompute k per draw (cheap).

**F10 (minor). The design test pins too little of what the run decides.**
`test_..._design.py:99-119`.

- *Fix.* Assert the family product over the 30 first-quartile rows (0.977 ≥ 0.95). When
  `floors.csv` is committed, assert all of `floor_values`, not only `r_prim`: the share floor
  against `MEASURED_EVENT_SHARE[0]`, `r_cal` against `MEASURED_REL_SD_EARLY` and `measured_n`
  against `MEASURED_N`. Recompute the point columns of `candidate-readings.csv` (coverage,
  `se_ratio`, `k_row`) from `variance-rows.csv.gz` without the bootstrap, so the committed chain
  from rows to readings is checked.

**F11 (minor). The halving rule's false-fire rate is unstated.** `pilot.py:155-159`.

- *Scenario.* The point coverage of six correlated cause-1 rows over 500 draws falls below 0.93
  with up to about 0.09 at a true 0.95, and with roughly 0.13 per row at a true 0.94. Halving errs
  toward a milder V7, which in turn makes the witness more likely to fail.
- *Assessment.* The deviation (point coverage) is acceptable, as a reading of the plan's
  "predicted below 0.93". Record these rates beside the rule.

**F12 (minor). The budget rests on one fit per cell.** `regenerate.py:261-267`.

- *Scenario.* The 47 CPU-h comes from a single replicate-0 timing per cell (V1 8.5 s, against the
  registered average of 9 s at n = 1,000), and it predates F1 and F2.
- *Fix.* Restate the budget in the runner brief from the pilot's 500 `seconds` per cell, with R
  from F1 and the extension draws from F2.

**F13 (nit).** `ship_rule`'s `s_pv115` expectation reads "fires clause 1 with 0.908 in one base
cell" (`readings.py:287`). That figure is the plan's base-law cell, and none of these cells is that
cell. Write "reported; the plan's 0.908 is for the base cell".

## The implementer's deviations

| deviation | verdict |
| --- | --- |
| registry import and `EXEMPT_STUDIES` wait for artifacts | accept |
| V1 median 1.29 not 1.30 | accept: computed by `event_time_quartiles` on 2,000,000 draws and checked within 0.02 |
| shrunk-SE control under the calibration rule | accept, with F8's wording and the reported primary reading |
| V7 witness = the larger of the two arms' biases | accept: one misspecified arm is enough for a witness |
| halving reads pilot point coverage | accept, with F3 (stale pilot) and F11 |
| added `variance-rows.csv.gz` | accept: the readings need every target of every fit. Expect tens of MB, similar to other committed studies. F10 checks it |
| 5 cells at 3,600 (cap 7,200), pilot 500 | **reject the 3,600** (F1); the cells and the pilot size are right |
| seeds 2026611461/2 | accept |
| budget about 47 CPU-h with margin | restate after F1, F2 and F12 (about 75 at 6,000) |

## Re-review (2026-11-14, `x6-part-a` at `af25277d`)

Scope: `git diff d5bd2ccb..af25277d` (the fix commit `af25277d` and the estimator commit
`663218d3`), the coordinator's decisions, the new 1,000-draw pilot, and
`rows/X6/pilot-runner-brief-a.md` (`ce82ce4`). The design test passes: 18 passed, 1 skipped
(committed readings, not run yet). I ran one pilot fit each of V7 and V4 through `pilot._one`.
The rows carry `quadratic` (0.3 and 0), no refusals, 6.3 s and 3.0 s. I also ran two sizing probes
on `repeated_sizing` (scratchpad `size2.py`, `size3.py`). `663218d3` changes how switched
estimates are carried through transforms and copies. It does not change the default interval,
which `test_the_shipped_interval_is_the_estimates` still matches with the normal quantile, so the
readings are unaffected.

### Status of each finding

| finding | status | evidence |
| --- | --- | --- |
| F1 sizing (blocker) | **closed** | `PRIMARY_REPLICATES` is `PENDING_REPLICATES` (0) until the pilot is committed. `pilot.primary_count` takes the larger of `primary_replicates` (60 gated rows; coverage from the shipped interval; one bias group per cell; both clauses at `PRIMARY_CLAUSE_SHARE`) and `at_target_count()` (3,600, asserted). `pilot_refusals` refuses a count other than the declared one, and stops above 7,200 without truncating, per the coordinator's decision. The design test recomputes the count from the committed pilot. A synthetic calibrated pilot gives 6,000 (asserted) |
| F2 extension | **closed** | flagged on the first 1,000 draws, extended to `EXTENSION_REPLICATES` 2,000, re-read on all draws (`confirmed_departures`). Each row still below 0.90 must be named in a committed `pilot-diagnosis.md`. Residual nit: the check is a substring match, so a file that only mentions the row satisfies it. The X6 thread writes that file, so this is acceptable |
| F3 V7 stale pilot, "reported" mechanism | **closed** | every pilot row records `quadratic`. Halving reads only rows at 0.3; the witness, failure share, count and plug-in check read only rows at the declared coefficient (a test covers the stale case). `V7_GATED` removes V7 from `CELLS`, so it leaves the fits, the gates, the ship rule and the floors. `pilot_refusals` refuses a `V7_GATED` that disagrees with the witness |
| F4 red-cell reading | **closed** | `regenerate.py:51-79` states the guide's three conditions. Any other red row is a defect suspect, fixed and rerun under a fresh declaration, and never an owner row. A floor does not turn a red row green |
| F5 S fails the ship rule | **closed** | it follows the coordinator's decision: the default and `MEASURED_DEFAULTS` revert to `"influence_curve"`, the S rows become reported, and the floors read the IC. `test_the_default_variance_is_the_ship_rules` ties both defaults to `ships(ship-rule.csv)` once it is committed. The merge condition is stated at `regenerate.py:10-15` |
| F6 controls read by code | **closed** | the design test fails on a committed `ship-rule.csv` with any `instrument_ok` False (`instruments_ok`). `ic_sparse_calibration` and `s_shrunk_primary` are computed rows. The controls are still rows of `ship-rule.csv`, not `DERIVED_CELLS`. With the fast-tier assertion that is acceptable for transforms paired on the same fits |
| F7 failure bound | **closed** | `failure_shares` reads the point share per record cell, and `pilot_refusals` refuses above 0.01 |
| F8 shrunk-SE wording | **closed** | docs page `:87-88` names the calibration rule. The primary-rule reading (about 0.96 per row) is reported |
| F9 paired coverage difference | **closed** | `gain_low` and `gain_high` are added. $k_{\mathrm{row}}$ is now recomputed on each resample inside `matched_*` |
| F10 design-test coverage | **closed** | the family product (0.977) is asserted. All four floor values are checked against `MEASURED_REL_SD`, `MEASURED_REL_SD_EARLY`, `MEASURED_EVENT_SHARE[0]` and `MEASURED_N`. The point columns of the candidate readings are recomputed from `variance-rows.csv.gz` |
| F11 halving false-fire rate | **closed** | stated in the pilot docstring at 1,000 draws (at most about 0.014 at a true 0.95) |
| F12 budget | **closed** for the pilot | the brief prices the pilot at about 7.2 CPU-h and asks for the median `seconds` per cell. The declared run's budget is restated after the pilot |
| F13 `s_pv115` text | **closed** | |

### New deviation: 1,000 pilot draws per cell (plan: 500)

**Accept.** My own probe agrees with the implementer's claim. Eight calibrated pilots at 500
draws (60 rows at coverage 0.95, unbiased) gave counts of 6,400 to 33,600. At true coverage 0.94,
one gave no budget up to 50,000. At 1,000 draws the count was 6,000 in 8 of 8, and at coverage
0.945 it was 6,000 in 7 of 8 and 9,600 in the other. Clause (c) prices each row at the 80% lower
bound of its pilot coverage, so at 500 the count is mostly pilot noise. The cost is about 3.6 more
CPU-h. It also halves the false-fire rate of the halving rule and steadies the plug-in trigger.

### Still open

1. **(major risk, not a defect; decide before the pilot reports) The cap is likely to stop the
   declaration.** The count is high whenever a few gated rows truly cover near 0.93.
   - Six rows at 0.93 among 54 at 0.95: counts 7,200 to 36,000, one with no budget; 7 of 8 above
     the cap.
   - Three rows at 0.93: 4 of 8 above the cap.
   - All 60 rows at 0.94: 7 of 8 above the cap.
   - The plan's own S coverages at the base law's sparse gated rows are 0.930 to 0.944 (2.1.4),
     and V1 to V3 are sparser.

   Under the coordinator's decision a count above 7,200 "goes back to the plan". That is allowed:
   a pilot is not a verdict. Fix: decide now what follows, so that the X6 thread does not decide
   it after seeing the pilot. Options are a raised cap with its budget (at 12,000 per cell the
   primary is about 92 CPU-h), or Eric's call on the gated family.
2. **(minor) Brief, step order.** Step 4 ("stop and report without extending if ...") comes
   after step 3 (extend), so a mechanical runner may extend first. Move it ahead of step 3.
   Also say whether the base pilot is committed and pushed on a stop. It should be, because its
   rows are the halving, witness and failure readings the re-design needs.
3. **(minor) Brief, step 7.** Once a pilot is committed, two design tests fail on the placeholder
   count, not one: `test_the_count_is_the_shared_rule_on_the_committed_pilot` and
   `test_a_declared_run_waits_for_the_pilot`, whose refusal list is no longer empty. Name both as
   expected, so the runner does not treat the second as a fault.
4. **(nit) Brief, step 5.** Before committing, check that `git status -s` lists only
   `tests/studies/continuous_survival_variance_pilot.csv.gz`.

Otherwise the brief matches the code: commit `af25277d`, the pilot command and `--resume`
behaviour, block checkpoints of 100, extension by `--cells <c> --draws 2000 --resume`, the
readings it prints, the stop conditions, the thread variables and the keepalive. It makes no
design call.

### Final verdict

**Approve with fixes.** The pilot may run at `af25277d` once open items 2 and 3 are made in the
brief. Item 1 should be decided before the pilot reports, but it does not block starting the pilot.
The declared run waits for the pilot-derived count, which the code and the design test enforce.

## Re-review 2 (2026-11-14, after the pilot; `x6-part-a` at `9512940b`)

Scope: `git diff 789258e6..9512940b`, limited to the study files, the regeneration script, the
design test and the two framework files `tests/studies/evidence/failures.py` and `registry.py`;
the extension brief `rows/X6/pilot-runner-brief-a2.md` (untracked); and Eric's split (V1, V4 and
V7 gated at 6,000; V2 and V3 reported, feeding the floors; X6 (a2) owns both).

Tests run, targeted only: the design test, `test_point_only_scenarios.py` and
`test_adaptive_tmle_trial_design.py` (71 passed, 1 skipped). I also read the committed pilot
directly, and refit pilot draws 0 to 2 of V1, V4 and V2 at `9512940b`.

### (1) The split is implemented as decided

**Yes.**

- `primary_count` loops over `GATED_CELLS` only. The design test asserts the count of 6,000, and
  that adding either reported cell back pushes the count past the cap (V2 finds no count; V3 asks
  for 10,800).
- `StudyRecord.reported_scenarios = REPORTED_CELLS`, so the truth rows of V2 and V3 carry no
  verdict (`legs = []`).
- `floors()` still reads every record cell. V2's rows enter `r_prim`, V3 alone decides
  `measured_n`, and both cells stay in the harm and benefit clauses.
- `extension_cells` and the pilot's failure-share refusal read gated cells only.
- `at_target_count` still counts all 30 first-quartile rows, which is conservative, and the page
  says 30.
- The red-cell readings at `regenerate.py:63-96` are updated. The page and the roadmap name
  (a2) as owner.

Predicted consequence, from the pilot at 6,000. V2's control cause 1 at 1.12 (coverage 0.894,
rung 0.286) and its cause-1 difference at 1.12 (0.907, rung 0.239) should read red under the
primary rule, so `r_prim` should land near 0.23. Gated rows that pass but sit above that rung
will then read experimental: V7 treated cause 2 at 1.12 (0.243) and V1 treated cause 2 at 1.29
(0.315). That follows from the decision and is honest, but the X6 thread should expect it.

### (2) The failure-bound exemption for reported cells

**It is sound for gated cells and tested.**

- `failures._rows` overrides the gate only when `over and scenario in record.reported_scenarios`.
  The bound leg keeps `leg_passed = False` and is published, and the reason is `BOUND_REPORTED`.
- Every other scenario takes the unchanged `_gate`.
- `test_point_only_scenarios.py::test_a_reported_cell_publishes_its_failure_bound_and_gates_nothing`
  covers the four corners on this record: V3 losing 72 (red leg, gate passes), V3 losing 10, V1
  losing 72 (gate fails, `bound exceeded`) and V1 losing 10. It also checks that `failures.red()`
  is empty if and only if the gate passed.

Two caveats:

- **(minor) It is a framework rule, not an opt-in.** It also loosens the two other registered
  records that declare reported scenarios: `adaptive_tmle_trial` (`b1y`) and
  `canonical_mtp_policy_variance`. Their declarations relied on the old docstring, "the failure
  bound still gates them". Neither has committed failure files, so no committed verdict moves.
  Tell their owners, or make the rule an explicit field (for example
  `bound_reported_scenarios`).
- **(major, see 4a) The exemption un-gates the bound, but the reported cell's rows still drive a
  floor.** It stays safe only if no reading built on a cell over its bound can loosen the
  library.

### (3) The extension brief

**Mechanical and correct.** One minor addition is below.

- Commit, setup and the precheck of 1,000 draws match the code.
- `--cells c --draws 2000 --resume` continues from draw 1,000 on the same streams, filtered by
  `quadratic`.
- The readings use the right calls: `confirmed_departures(rows, 6000)`, and
  `plug_in_checks(first=True)`, which reproduces the trigger.
- It commits only the csv.gz, and it does not write the diagnosis.
- The cells are right. At 6,000 the first 1,000 draws flag V1 (treated cause 1 at 0.52, SE ratio
  1.034, plug-in 0.88) and V4 (four rows: the cause-1 difference at 0.46 has SE ratio 0.919 and
  plug-in 2e-5, so a confirmed departure and its diagnosis are near certain for V4).
- The count cannot change, because `primary_count` reads only draws below 1,000. The expected
  test failures are named correctly.

*Library code for draws 1,001 to 2,000 does not matter.* Between `e6d5a70d` and `9512940b`,
`src/cleverly/survival`, `inference` and `_summary` differ by about 1,270 lines: PR C's
functionals, diagnostics, `policy.py` and the storage fields. I refit pilot draws 0, 1 and 2 of
V1, V4 and V2 at `9512940b`. Estimate, switched SE, IC SE, PV SE, `variance_rel_sd` and the
initial estimate equal the committed rows exactly (maximum absolute difference 0.0 over 9 fits,
18 targets each). The fit on these laws is unchanged, so the two halves of each extended pilot
come from the same estimator.

*Minor addition.* Name the failure-share refusal ("`<cell>` lost ... of its pilot fits") as a
possible extra failure of `test_a_declared_run_waits_for_the_pilot`, and make it a
stop-and-report. V1 reads 8 of 1,000 now, and on 2,000 draws it can pass 0.01 (4b).

### (4) To fix before the declared run

**4a (major). V3 can lower `MEASURED_N` from a cell whose bound is exempt, and the documents say
it cannot.**

- *Code.* `readings.floor_values` sets `measured_n = 500` when every V3 primary row passes. The
  pilot's V3 rows all pass (worst coverage 0.933), so `MEASURED_N` will probably fall to 500.
- *Documents.* The docs page (`continuous-survival-variance.md:69-70`), `regenerate.py:94-96` and
  the roadmap's (a2) entry say that the configurations of the reported cells "stay experimental
  until (a2) moves them". For V3 that is false.
- *Selection.* The readings are complete-case, and V3 lost 1.2% of its pilot fits when the initial
  hazard fit's survival reached zero before the last horizon. Those are not random draws, and the
  exemption lets the loss be any size.
- *Fix.* Choose one of two. Either `measured_n` falls to 500 only when V3's failure share is
  within the bound and its rows pass with the lost replicates counted as misses. Or V3 does not
  feed `MEASURED_N` until (a2), and the decision text is updated. In either case, make the three
  documents say what the code labels.

  V2 has the same wording problem. No heavy-weight fit is detected as such. A heavy-weight
  estimate reads experimental only where its `variance_rel_sd` exceeds `r_prim`. Replace
  "configuration stays experimental" with that statement.

**4b (major). V1's gated failure bound is at real risk.**

- V1 lost 8 of 1,000 pilot fits to `DataError`. At 6,000 the allowance is 60. The chance of
  exceeding it is 0.039 at a true rate of 0.008, 0.19 at 0.009 and 0.47 at 0.010.
- The 95% exact upper bound on V1's rate is 0.014. The pilot's point-share check (≤ 0.01) does
  not price that.
- A red bound fails the gated record after about 50 CPU-h, and the remedy would then come after a
  verdict.
- *Fix.* On V1's 2,000 extended draws, refuse when the predicted probability of exceeding 60 at
  6,000 is above about 0.10. Decide now what follows if it is: Eric's call, or a diagnosis of the
  survival-reaches-zero `DataError` as a defect, which the guide's red-cell rule makes it. The
  same mechanism is behind V3's losses.

**4c (expected, not a defect).** V4's first-quartile cause-1 difference (SE ratio 0.919 over
1,000 draws) will almost surely be a confirmed departure. Its `pilot-diagnosis.md` is design work
for the X6 thread before the declaration. In-sample S running low at the first quartile is the
reading to explain.

**Verdict.** **Approve with fixes.** The extension brief can run now at `9512940b`, preferably
with the minor addition in (3). The declared run waits on 4a, 4b and the V4 diagnosis (4c). The
framework note in (2) is minor.

## Re-review 3 (V3 gated, rerun pilot, diagnosis)

Scope: `9512940b..95566eb8` (study, readings, pilot, regenerate.py, design test,
`pilot-diagnosis.md`), against Eric's 2026-11-14 19:10Z decision. Ran the design test,
`test_point_only_scenarios.py` and `test_study_provenance.py` (199 passed, 1 skipped);
`regenerate.pilot_refusals()` returns `[]` at head. Recomputed every diagnosis number from the
committed pilot and refit all five V3 refusals.

### (1) Gating implements the decision, nothing else moves: yes

`REPORTED_CELLS = {v2}` (`continuous_survival_variance.py:149`); `MARGINS`, `FAILURE_BOUND`,
`PRIMARY_REPLICATES = 6,000`, the cap, the ship rule and `r_prim`/share-floor logic are unchanged.
`primary_count` on the 48 gated rows reads 6,000 (asserted). `at_target_count` still covers all 30
first-quartile rows. `reported_bounds_gate=False` now exempts V2 only, and the test pins that the
same 40/2,000 loss is refused in V3 and not in V2.

### (2) MEASURED_N: sound

Because V3 is gated, any red V3 primary row or a V3 failure share above 0.01 fails the record, so
`measured_n = 500` is in effect "the record passes"; the `1,000` branch is reachable only on a failed
record (witness test at `test_..._design.py:178`). Below the bound the V3 readings are complete-case
over at most 60 lost fits, all explicit refusals (a user gets no interval), so the reading
describes the returned intervals. *Minor:* "a lost V3 replicate counts against it"
(`regenerate.py:74-76`, readings docstring) overstates: losses up to 60 do not count; say that.

### (3) Diagnosis

Numbers: all six rows reproduce (bias/SD, S and IC ratios, median `variance_rel_sd`; S>IC 0.62
not 0.61 for the V4 difference); V3 lost 5/2,000 (3 DataError jump, 2 CapabilityError no treated
cause-2 event by 0.46, all five refit to the same messages); exceedance 0.00014. Neither refusal is
the removed floor: the jump check is pre-existing (X91 G) and reads only the grid up to the last
target time (`engine.py:590, 650`); the CapabilityError is a well-posed refusal.

*Major (wording and evidence, before the declaration commit).* At 6,000 every under-width row
(ratios 0.933 to 0.960) will read red with its 99% SE-ratio interval excluding 1, which
`guide/studies.md` classes a defect suspect, not a finite-sample red. The file must say so and give
the route: no gate; share floor stays 0.40 (already certain from V2's early rows at 0.83 to 0.89);
the shortfall goes to (a2). Support the V4 in-sample attribution with the paired evidence the
pilot already holds: the same rows read 1.013/1.018 (S) and 0.986/0.998 (IC) in V7 and 0.985/0.978
in V3, both cross-fitted. Also V4 control cause 1 and the difference are not "sparse"
(rel SD 0.17 to 0.22; IC short only in four V4 rows, not "every"); fix that sentence.
*Minor:* say whether the three jump refusals arise in the factual or counterfactual arm, since the
old defect was counterfactual extrapolation.

### (4) Budget: correct

Medians 5.80/5.97/2.45/2.34/5.75 (V3 2.50 over 2,000) give 22.3 s, 39 CPU-h, V3 about 4, V2 10.4.
*Minor:* `regenerate.py:85` speaks of V3's extension in the future tense; it is done.

### (5) Design-test relaxation: fair

`<= FAILURE_BOUND` replaces a pin of the old pilot's state and duplicates the next line; the real
check is `failure_refusals`.

### (6) Other

- *Major (merge, not the run).* The functionals regeneration from impl Review 2 is still not in
  the repo: `regenerate.py:10-12` names only `continuous-time-survival`, and plan 5.2 still says
  "if S does not ship, neither study regenerates", which bc630ef4 made false (both studies' failures
  are the removed refusal). State both regenerations unconditionally.
- *Minor.* `regenerate.py:32-34` still says a failure-bound cell is "diagnosed in
  pilot-diagnosis.md"; the refusal now says a diagnosis does not lift it.
- Module list complete (`_required` minus `modules` is empty). Screen and clause-binding rows are
  not due until the study is registered with results.

**Verdict: approve with fixes.** Fix the diagnosis (major 3) in the declaration commit; then the
declared run can start. The regeneration plan (major 6) must be settled before merge.
