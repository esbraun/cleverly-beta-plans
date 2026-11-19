# X6 part (b): design review of `continuous-survival-causes`

Reviewer: independent study design and implementation review, 2026-11-19. Code at `x6-part-b`
head `a0cc7829` (library `9608930e`, declaration `0e2aa71f`, docs `a0cc7829`), diffed against
`8950d563`. Spec: plan rev 5, sections 2.2, 3.2, 4.2, the section 5 preface and 5.3. Rules:
`guide/studies.md` ("Sizing", "Red cells", "Design rules"), `guide/science.md`,
`docs/development/method-benchmarking.md`, and `design-review-a.md` for the sister study's
structure. Nothing declared has run. Probes live in the session scratchpad. I wrote nothing in the
code repository.

**Verdict: declare after fixes.** No blocker. Four should-fix findings (S1 to S4), all cheap and
none of them needing a new pilot. S1 (a seed collision) and S2 (the double-robustness count) change
what the declared run draws, so they must land before the run. S3 and S4 are label texts. The
notes answer the implementer's open questions. Most of them confirm the choice made.

## What I ran

- `tests/unit/test_continuous_survival_causes.py`, `test_continuous_survival_causes_design.py`
  and `test_study_provenance.py`: 212 passed. All of `tests/unit/test_continuous_survival*.py`:
  412 passed. `test_documentation_prose.py`: 25 passed. `ruff check .` and `ruff format --check .`
  are clean.
- I recomputed every pilot reading with the study's own pilot module on the committed
  `continuous_survival_causes_pilot.csv.gz`. The primary count is 7,200 and the calibration count
  3,200 (at-target count 2,400). Plug-in pass at 3,200 is 0.996 (`l1_rd`) and 0.997 (`l3_rd`).
  Shrunk-SE power is 1.000. No pilot fit failed. The control readings match the regenerate
  docstring to the digit.
- A 2-replicate smoke at n = 1,000 ran `draw_and_fit`, `extra_artifacts`,
  `generate_property_rows(budget=2)` and `summarize_properties` end to end. It gave 48 primary
  rows (12 for L1, 36 for L3), both extra tables, and all 15 property cells with derived controls.
- Four source mutations, run through `exec` into the module namespace with the repo untouched.
  The results are in N7.
- Seed streams at the declared counts. The results are in S1.

## What checks out

- **Laws and truths.** `rates` is the base law's $(h_1, h_2)$ plus
  $h_3 = \exp(-2.5 + 0.5X_1 + 0.5X_3 + 0.5Z)$, or $h_1$ alone. The sampler draws the cause by
  inverting $h_l/h$, and the truth is $E\,F_j = E[h_j/h\,(1 - e^{-ht})]$ by split quadrature, the
  plan's closed form. The design test checks every truth against 400,000 counterfactual draws per
  arm, within 4 MC SE. The quartiles reproduce exactly on the 2,000,000 fixed-seed draw: L1 (0.58,
  1.48, 3.24), L3 (0.37, 0.90, 1.86). The efficient SD's closed form holds for any $J$, because
  every non-$j$ cause carries $-g$. It matches the pilot's empirical SD × √n: 1.052 against 1.072
  (L1 RD), and 0.759 against 0.781 (L3 cause-3 RD). The efficient SD only scales the noise control.
- **J = 1 is a genuine single-cause estimand.** The engine names the targets `risk_regimen[...]`
  and `ate_regimen[...]` with no cause, and `curve(scale="survival")` equals 1 − risk to 1e-12
  (`test_a_fit_names_one_risk_per_arm_cause_and_time`). The one-cause PV identity
  $v = c^2 d\Lambda(1 - d\Lambda)$ is tested, and the mutation that drops the square fails it. No
  path silently treats a one-cause fit as two causes with an empty second cause.
- **J = 3 targeting and covariance.** On an exact 2,048-row law with three causes, the IC equals
  the complex-step Gateaux derivative to 1e-12, and PV equals the population second moment to 1e-10
  with a nonzero cross block. Targeting from hazards that ignore W reaches the truth, and the
  incidences plus survival sum to one. The hazards run from 1/8 to 3/8, so every squared and cross
  term is far from zero.
- **Rows and gates.** Part (a) kept the share floor at 0.40, so plan 5.3's own conditional gives
  the median and upper quartile: 6 rows for L1 and 18 for L3 (the plan's "9/27" is the
  all-quartile branch). The first quartile rides on every row and publishes in `early-time.csv`
  with no verdict. The primary rule is the shared `Margins`.
- **Sizing.** The primary count is 7,200, the smallest multiple of 400 passing the shared rule on
  the first 800 draws. It is bound by L3's control cause-1 risk at 0.9 (coverage 0.926). That is
  above the 1,000 minimum, under the 7,600 cap, and not truncated. The design test recomputes it
  and `pilot_refusals` refuses a mismatch (the mutation test with +400 does refuse). The failure
  bound is 0 of 2,000 per cell, with predicted exceedance at 7,200 below 1e-8.
- **Driver.** `refuse_undeclared` skips the pilot check only with `--replicates`, and
  `declared_run.run` refuses the declared count as a smoke run and refuses a repo-internal output.
  `pilot_refusals` reads both counts, the cap, the 2,000-draw extension, failures, the plug-in
  check and the uninformative-control set. The pilot, including its extension, is committed. The
  declared run writes `targeting-readings.csv` and `early-time.csv` through `extra_artifacts`,
  beside the standard set. The module list is complete (provenance test).
- **Red-cell reading** (`regenerate.py` docstring). It states the guide's three conditions for a
  finite-sample red, owner row X6, "defect suspect, fix, fresh declaration" otherwise, and never
  an owner row for a defect. A void run is declared for an informative control or a derived
  control that fails. Each verdict is a `passed` column of a gated record, so the fast tier reads
  it.
- **Seeds across studies.** `2026611561` and `2026611562` appear nowhere else under the repo. The
  primary streams of this study share no value with the registered, variance and functionals
  studies' first 2,000 draws per cell.
- **Docs.** The technical-reference page and roadmap row say the study is declared with its pilot
  committed and that its declared run has not been made. They claim no result.

## Findings

**S1 (should-fix, before the run). A primary draw and a calibration draw share a seed, and the
disjointness test reads too few draws to see it.** `tests/studies/continuous_survival_causes.py:74`;
`tests/unit/test_continuous_survival_causes_design.py:71-89`.

- *Scenario.* At the declared counts (primary 7,200 per cell, pilot 2,000 per cell, control pilot
  400 per law, robustness 1,000 per law, calibration 3,200 per label) the 27,600 seeds hold 27,599
  distinct values. `replicate_seed(STUDY, "l1_cf_1k", 369)` equals
  `stream_seed(STUDY, "property_sample", "interval_calibration", "l1_rd", 1527)` = 3260786487.
  Both draw L1 at n = 1,000 with the same engine, so the calibration cell's replicate 1,527 is the
  primary cell's replicate 369, bit for bit. Seeds are 32-bit, so a birthday collision at this
  size has probability about 0.09. The effect on any verdict is nil (one of 3,200). It still
  breaks the guide's "distinct seeds" rule and the test's own claim ("never share a seed"). The
  test checks only the first 800 draws of each stream, so it passes.
- *Fix.* Change only `SEED`. Primary draws use `SeedSequence(entropy=SEED)`, while the pilot,
  robustness and calibration streams use `RESAMPLING_SEED` through `stream_seed`, so the committed
  pilot stays valid and no pilot reruns. I checked `2026611563` to `2026611566`. Each appears
  nowhere under `tests/`, and each gives 14,400 primary seeds disjoint from all the declared
  stream seeds, at robustness 1,600 too (S2). Extend `test_the_streams_are_disjoint` to the
  declared counts (`PRIMARY_REPLICATES`, `EXTENSION_DRAWS`, `CONTROL_DRAWS`,
  `ROBUSTNESS_REPLICATES`, `CALIBRATION_REPLICATES`). It then fails at the current seed and passes
  at the new one.

**S2 (should-fix, before the run). The double-robustness positive cells are not sized. At the
plan's 1,000 draws they pass together with only 0.936 on the plug-in reading.**
`continuous_survival_causes_properties.py:82`; `continuous_survival_causes_pilot.py:81`.

- *Scenario.* A positive cell's 99% bias interval must lie inside ±0.2 SD. The control pilot
  (400 draws) reads standardized biases +0.053 (`l1_c1`), −0.005 (`l3_c1`) and +0.065 (`l3_c3`).
  `bias_equivalent_probability` at 1,000 gives 0.981, 1.000 and 0.955, a product of 0.936.
  Integrating over the pilot's own uncertainty (SD about 0.05 on 400 draws) gives 0.86, 0.95,
  0.82, a product of 0.67. The red-cell reading makes a red `mechanism_correct` a defect suspect
  of the J-cause tilt. A cell that goes red one time in 15 by design would send the row into a
  diagnosis of a defect that likely does not exist. Every other gated family here is sized to at
  least 0.95 (primary clauses at `PRIMARY_CLAUSE_SHARE`, calibration family 0.993).
- *Fix.* Raise `ROBUSTNESS_REPLICATES` to 1,600: plug-in product 0.997, predictive 0.82 (2,000
  gives 0.9997 and 0.87). The cost is 600 more draws per law at about 12.5 s for the four fits of one
  draw index across both laws, about 2.1 CPU-h, for a total near 28 CPU-h (42 with the margin), still under the
  plan's 50. Record the count's rule in the design test (plug-in family at least 0.95), and state
  the study-wide designed chance of a red, as the guide asks before any rerun decision. The plan's
  "1,000 draws per law" (5.3) needs a one-line amendment. The controls are unaffected: with biases
  of 1.08 to 3.42 SD their power is 1.000 at either count.

**S3 (should-fix). Two support texts state, before the run, that the causes study measures one
and three causes.** `src/cleverly/survival/result.py:144-148`, `:170-174`, `:371-372`.

- *Scenario.* `CAUSES_LIMITS` ("One cause and three causes are measured on the registered law
  ...") is appended to every fit with `causes != 2`. That includes today's experimental one- and
  three-cause fits and every fit with four or more causes, which no study measures. The >3 reason
  says "`continuous-survival-causes` [measures] one and three". Until the declared run passes,
  both claims are false, and an experimental label then reads as if it were backed by a
  measurement. The `MEASURED_CAUSES` comment (`:130-133`) names only `performance-tests.csv`, but
  the design test also requires every `properties.csv` cell of the law.
- *Fix.* Attach `CAUSES_LIMITS` only when `causes in MEASURED_CAUSES`, or reword it as a
  declaration ("`continuous-survival-causes` is declared to measure ..."). Use the same tense in
  the >3 reason, and name both files in the comment. Add one assertion to
  `test_the_causes_condition_of_the_support_rule`: with `MEASURED_CAUSES = {2}`, a one-cause
  estimate's limits do not say "are measured".

**S4 (should-fix; implementer's question 6). The new reasons route to X91, which no longer owns
them.** `src/cleverly/survival/result.py:158-159`.

- *Scenario.* `_experimental` tags every continuous-time experimental label `("X91",)`. Roadmap
  X91 now says its continuous-time part (g) is delivered and "X6 holds what the continuous-time
  TMLE leaves open". The refusals in `cox.py:42`, `engine.py:83` and `data.py:16` already use X6,
  and X6 (b) is the row that owns one and three causes. A user who follows the tag lands on an
  item that points elsewhere.
- *Fix.* Tag `_experimental` with `("X6",)`. It is one line, and no test pins `"X91"` for the
  continuous-time labels. If the implementer wants the change kept to this PR's reasons, tag at
  least the causes reasons X6. The whole function is simpler and true for every reason it carries.

## Notes (the implementer's questions, then the rest)

**N1 (question 1: calibration cells not in 5.3). Keep them gated.** The plan's "Shrunk-SE (0.85):
power 1.000" control has nothing to be derived from without a calibration positive
(`calibration_controls` derives from `__correctly_specified`). The registered two-cause record,
whose support these numbers of causes join, gates its own `both_rd` calibration cell, so a
supported one- or three-cause interval should meet the same bar. At 3,200 the pair passes with
0.993 on the plug-in reading. Choosing L3's cause-3 RD (the added cause) over the binding cause-1
control risk is a defensible reading, not a weak one: cause 3 is the term the plan says could go
wrong. Amend plan 5.3 to list the two cells and their 3,200.

**N2 (question 2: the plug-in reuses the TMLE SE). Acceptable, with precedent.**
`cde_tmle_properties.py:205-218` builds its `targeting_necessity` untargeted control the same way
(`control_row(standard_error=targeted SE)`). The `double_robustness` family applies
`UNION_MODEL_SE_BAND` (0.1 to 10) to every cell, so the plug-in needs some SE, and the band is
vacuous for it (pilot SE ratio 1.08 to 1.12). The verdict reads only the bias, as the docstring
says. The published `covered` and `rejected` of the plug-in rows (`properties.py:194-198`) are
artefacts of a borrowed interval. Say so on the study page at registration, or move the plug-in to
its own bias family read by `bias_role_verdicts` with a unit SE (as
`conditional_projection_properties.py` and `known_sample_weights_properties.py` do). The second
route is cleaner but not required.

**N3 (question 3: the factual-tilt control shares draws with the positive). Acceptable here.**
The lesson behind "own cells with distinct seeds" is that a check must have its own named cell
(a grid row) with a verdict read by code. Each control here has both: it is in
`property_cells["double_robustness"]` and passes or fails in `properties.csv`. Plan 5.3 asks for
"the same fits with `tilt="factual"`", and the targeting-necessity control cannot be anything but
the same fit. Pairing makes each contrast exact, while separate draws would add noise and no
information. Review a accepted the same pairing for the variance study's instrument controls
(F6), and only asked for named cells, which this study already has. The marginal verdict of each
cell is unaffected by the pairing; only their joint law is correlated. The docstring states the
sharing (`properties.py:150`). L3's `c1` and `c3` labels also share fits, which is fine for the
same reason.

**N4 (question 4: `MEASURED_CAUSES` stays {2} until registration). Right.**
`test_the_measured_causes_are_pending_until_the_run` pins {2} while no record exists. Once one
exists it recomputes the set from `performance-tests.csv` (all rows of the cell present and
passed) and from `properties.csv` (every `l1_` or `l3_` cell passed), and requires equality. It
therefore fails in both directions: a number of causes added early, or one left out after it
passed. The test does not read the failure accounting. A failure-bound breach fails the gated
record elsewhere, so this is a note only.

**N5 (question 5: `CAUSES_N` = 1,000). Right.** The 500-unit floor came from the two-cause
variance study, and this study measures n = 1,000 only. The witness test shows a measured
one-cause fit at n = 600 reads experimental while a two-cause fit at 600 reads supported. The
borrowed rel-SD and event-share floors are per-target quantities, measured with two causes and
applied to one and three. That is the same extrapolation inside the 0.40 to 0.85 window that the
two-cause record already makes, and the same as the registered study, which gates only the median
and upper quartile.

**N6 (question 7: calibration read on 2,000 draws, primary on the first 800). Legitimate. It does
not bias the size toward passing.**

- The extension was required by the guide's fallback, not chosen. On 800 draws the plug-in pass at
  3,200 was 0.757 (`l1_rd`) and 0.722 (`l3_rd`), below 0.90, and the predictive rule found no
  count. The guide says to extend any arm below 0.90 and diagnose a confirmed departure. On 2,000
  draws the departure did not confirm (ratios 0.995, 1.001; plug-in 0.996, 0.997).
- At 2,000 draws the predictive SD is well inside the band, so the arm-pooled rule applies again.
  Its 3,200 exceeds the at-target count of 2,400, so the declared count satisfies both branches.
- The primary rule on all 2,000 draws gives 6,000, so reading it on the declared first 800 gives
  the larger count (7,200). Neither choice understates a count.
- I checked that the extension ran the same estimator. Mean reported SE across the gated rows is
  0.02865 against 0.02867 (L1) and 0.02392 against 0.02396 (L3) in the two halves, with steps 2.68
  against 2.57 and 3.81 against 3.82. Only the empirical SDs moved, by sampling. The library
  commit `9608930e` changes labels only. The optional continuation has a theoretical
  optional-stopping effect, but it is small with 800 of 2,000 draws shared, and it is bounded by
  the at-target count.
- Suggested: record in the regenerate docstring the commit on which each pilot block ran. The
  pilot rows carry no code identity.

**N7 (exact-law tests and mutations).** My four source mutations:

| mutation | effect |
| --- | --- |
| cause-major target blocks in `evaluate_rows` | 5 tests fail |
| other causes' clever covariate zeroed in `_martingale_block` | the J = 3 PV identity fails |
| score's residual ratio summed over cause 1 only | IC, targeting and PV tests fail |
| cause 3 dropped from the shared term of `_direction` | **all pass** |

The last survivor is benign. The direction only shapes the path, and the walk stops on the score
that `evaluate` computes correctly. Under the mutation the exact-law walk takes 10 steps instead of
8 and still reaches the truth to 1e-8. Validity does not rest on that term, so no witness is owed.
The plan's T-b2 mutation text ("drop cause 3 from the tilt, the sum fails") cannot fail as written,
because the walk's jumps sum to one by construction. The implemented freeze mutation reads the bias
instead, which is the right witness. Amend plan 4.2 to match. The docs' "reorder the targets" test
re-reads the IC in the other order rather than mutating the code, but my source mutation confirms
the claim holds.

**N8 (pilot checks of the property cells).** `failure_refusals` (`pilot.py:425`) reads only the
primary cells. The control pilot (800 draws, 1,600 fits, no failure) covers the wrong-hazard fits informally,
and the calibration fits are the primary configuration. There is no risk at this pilot, but a
re-pilot would not be checked. `accounting_allowance` (`pilot.py:453`) is unused, and
`failure_refusals` ends with a stray `del record`.

**N9 (docs).** The roadmap row says a number of causes joins "once every gated row of its law
passes". The technical reference (and the code) say every gated row *and cell*. Align the roadmap.
`STUDY.document` names `method-evidence/continuous-survival-causes.md`, which does not exist yet.
Like the sister study, registration (registry import, page, `EXEMPT_STUDIES`) is deferred to the
results PR. A registered record without artifacts would fail the fast tier, so the deferral is
correct.

**N10 (plan amendments the declaration implies).** In 5.3: "9 rows for L1, 27 for L3" resolves to
6 and 18 under the 0.40 floor. Add the calibration cells (N1) and the double-robustness count
(S2). State "control pilot 400 draws per law" next to the primaries' 800, and replace the budget
with 26 CPU-h (28 after S2).

## Budget (re-derived)

From pilot medians on one thread: the primary is 7,200 × (2.48 + 5.37) s = 15.7 CPU-h, calibration
3,200 × 7.86 s = 7.0, and double robustness 1,000 × (1.98 + 1.97 + 4.29 + 4.30) s = 3.5. The total
is 26.2 CPU-h, or 28.3 at 1,600 robustness draws (S2), and about 42 with the 1.5 margin. Cloud.
