# Fix-7 plan review (rev 1)

**Verdict: amend then implement.**

Plans commit read: `c3b6a62` (`rows/Fix-7/plan.md` rev 1). Code: cleverly-tmle `305c37c`.

Counts: **1 blocker, 8 major, 6 minor, 1 nit.**

All numbers below were recomputed in scratch scripts run from `/home/user/cleverly-tmle` with
`PYTHONPATH=. .venv/bin/python`; the command and its output are given with each finding and in the
appendix. One command was refused by the permission check: reading the first rows of
`tests/diagnostics/rm18_boundary/bd-p2-rows.csv.gz` to compute a Part C pass probability at R = 800.
I did not retry it, and finding 5 is written without that number.

## Verified plan claims

| claim | verdict |
| --- | --- |
| A: `NULL_N = 4_000` at `stochastic_categorical_ltmle_properties.py:125-126`, used by the power fit set at `:525-526` | verified |
| A: exact power 0.5365 at n = 4,000; 7,460 for 0.80 (`test_stochastic_categorical_ltmle_design.py:320-344`) | verified |
| A: `design_power` at n = 10,000 gives 0.9004; pass probability at R = 800 above 0.999; 8,000 gives 0.827 and 0.23 | verified (0.9004 / 1.0; 0.8267 / 0.2255) |
| A: `MINIMUM_POWER = 0.80` at `property_verdicts.py:94` | verified |
| A: a new stream suffix leaves the published cell name unchanged | **wrong as written**: the label is the cell name (finding 9) |
| B: OW-C `b_inf` -0.022051, SD 0.064628 (0.06231 to 0.06692), `p_1200` 0.7188 | verified against `ow-c-reading.csv` |
| B: discrimination 0.995 / 0.973 at R = 3,200; 0.971 / 0.907 at 2,400; 0.988 / 0.949 at 2,800 | verified unconditionally; **not** given the registered prefix (finding 2) |
| B: control learners are `DummyClassifier("prior")` / `DummyRegressor("mean")`, `weighted_longitudinal_properties_common.py:195-293` | verified (`_learners`, `:191-216`) |
| B: `NECESSITY_REPLICATES` at `weighted_longitudinal_properties_common.py:42`, shared with the cross-fitted study | verified. A per-study override inside `_payloads(record)` leaves the cross-fitted payloads, and so its results, unchanged |
| B: `rm18_shared.exact_selected_frame` and the OW-C formula at `run.py:160-200` exist | verified (`rm18_shared.py:531`; `b_inf`, `discrimination_probability` at `run.py:178-193`) |
| C: `lmtp` native SE `sd(eif * w)/sqrt(n)`, `run_study.R:57-62`; HT and Hájek at `:76-80`; `row_for` at `:90-104` | verified |
| C: `regenerate.py:2411-2427` refuses `--skip-reference` for a study with `extra_artifacts` or a `reference_artifacts` hook | verified. The crossfit study declares both (`canonical_weighted_ltmle_crossfit.py:49`, `:144`), so a complete local rerun is required |
| C: BD-P2 at 19,892 draws: native inconclusive (-0.0345 / -0.0337), Hájek equivalent (-0.0020 / -0.0049) | verified (`bd-p2-comparisons.csv`) |
| C: BD-P2 took 16,350 s on 16 cores | verified (`rm18_boundary/run.log:147-150`) |
| C: the page sentence "native Horvitz-Thompson influence-curve intervals" | verified (`cross-fitted-weighted-end-of-study-longitudinal-tmle.md:34`) |
| D: `PRIMARY_REPLICATES = 200` at the four cited lines | verified |
| D: pass probability at R = 200 is 0.455; at R = 1,000 the row passes above 0.999, the six-row family above 0.99, and a row at 0.94 coverage passes at 0.98; 800 gives 0.987 / 0.94 | verified (0.4547; 0.9997; 0.9985; 0.9776; 0.9864 / 0.9376) |
| D: `declared_run.py:214-229` refuses `--replicates` | verified (`:220-224`) |
| D: primary seeds are per-replicate prefixes, and the property trials draw from separate streams | verified: `replicate_seed(STUDY, scenario, index)` (spawn key `(scenario, replicate)`), properties from `stream_seed(STUDY, stream, name, trial)` in all four modules |
| E: `R_BIAS = 400` at `canonical_adaptive_iptw.py:91`; per-row pass 0.984 at b = 0 | verified (0.98413) |
| E: 80 gated bias rows pass family-wise at 0.23 with about 1.4 reds; 31 calibration cells at 0.12 with about 2.0 reds | verified (0.234 / 1.43; 0.132 / 1.96) |
| E: 1,200 is the smallest R at which the gated bias family reaches 0.95 | **wrong** (finding 1) |
| E: calibration 3,200 gives about 0.92 and 4,000 about 0.99 | verified (0.926; 0.993; 3,600 gives 0.977) |
| E: property seeds are per-replicate prefixes | verified (`adaptive_iptw_properties.py:129`, `:133`: `stream_seed(STUDY, "property_sample", scene, r)`) |
| commit `69de6f8` as the control precedent | not verifiable locally (the clone is shallow); the roadmap cites it at line 591 |
| "21 published red cells" | true only if all eight `RM18-boundary` cells are counted. Fix-7 addresses 15 (finding 14) |

## Findings

### 1. Blocker: Part E's bias-family sizing does not reach 0.95 at R_BIAS = 1,200

The plan says 1,200 is "the smallest R with family pass probability at least 0.95 over the gated
bias rows". Three of the 80 gated rows are `root_n_points` ladder rungs. They run on
`R_LADDER = 1_000` (`canonical_adaptive_iptw.py:92`, scenes `p_ladder_*` at `:714`), not on
`R_BIAS`, so raising `R_BIAS` never moves them, and their product caps the family at 0.897.

Command: `/tmp/claude-0/fix7-review/e.py` (appendix A5). It imports
`tests.unit.test_adaptive_iptw_study_design` and applies `_passes(reader, b, R)` to every
`bias_readers()` row that is not routed, with `max(scene R, R_BIAS)` for the bias scenes and
`R_BIAS` for the extra fits. Output:

```
n gated bias rows 80
bias R 400 family 0.234 expected reds 1.43
bias R 1000 family 0.883 ...   bias R 1200 family 0.894 ...   bias R 1400 family 0.896
root_n_points n_500 p_ladder_500 b 0.126 scene R 1000 p 0.912
root_n_points n_1500 p_ladder_1500 b 0.099 scene R 1000 p 0.9856
non-ladder 800 0.9299   non-ladder 1000 0.9843   non-ladder 1200 0.9968   ladder prod 0.8966
R_LADDER 1200 ... 80-row family at R_BIAS 1200 0.9507
R_LADDER 1400 ... 0.9767     R_LADDER 1600 ... 0.9883
```

The family is also undefined. The design test's own "bias_ladder_necessity" family
(`expected_chance_reds`, `test_adaptive_iptw_study_design.py:757-791`) adds the necessity
displacement terms and the ladder slope, and the plan names neither.

Remediation. Declare the family's members exactly: the bias rows, the ladder rungs, the targeted
necessity rows, the displacements and the slope. Size every stream that hosts them. With R_BIAS at
1,200, R_LADDER must rise to 1,400. At 1,200 the family reaches 0.951, which leaves no margin for
the displacement terms. The other option is to declare the ladder as its own family, give the
reason, and size it under its own rule. State the step: over the 77 non-ladder rows, 1,000 is the
smallest multiple of 200 (0.984) and 1,200 the smallest multiple of 400 (0.997). The design test
must assert the family probability over the declared members, with the old counts as the mutation.

### 2. Major: Part B's sizing ignores the registered prefix and misstates the gaming argument

(a) The plan keeps the registered first 1,200 draws, which is right. But it sizes R as though all
3,200 draws were fresh. The committed prefix reads a bias of -0.019501, less displaced than
`b_inf` = -0.022051 (`tests/canonical/weighted_ltmle/properties.csv`, `static__untargeted`).
Conditional on that prefix, R = 3,200 discriminates with probability 0.986 at the fresh SD and only
0.920 at its 99% upper end. That is below the plan's own criterion of "at least 0.95 across the SD
interval".

Command (appendix A3). The mean is `(1200*pre + m*Xnew)/R` with `Xnew ~ N(b_inf, sd/sqrt(m))`, and
the cell discriminates when that mean is below `-0.25 sd - t_.995 sd/sqrt(R)`:

```
2800 0.064628 0.9633 | 2800 0.066923 0.8442
3200 0.064628 0.9863 | 3200 0.066923 0.9201
3600 0.064628 0.995  | 3600 0.066923 0.9601
4000 0.064628 0.9982 | 4000 0.066923 0.9805
```

(b) The plan's defence says "more replications make a control fail more surely, which makes the
test stricter, not easier". At the cell level this is backwards. A control cell *passes* when its
bias interval excludes the margin, so a larger R makes the red cell easier to turn green. That is
exactly the shape that the "no buying replications" rule targets.

R is still the legitimate route here, for a different reason. The control is a discrimination
(power-type) cell, and guide "Sizing", "Power cells", requires exact-law power at the floor before
declaration. `p_1200` = 0.719 is below `MINIMUM_POWER` = 0.80, so the declared design broke a rule
that existed when it was declared. The input that sizes the new R is `b_inf`, an exact-law
population quantity that no draw moves. The margin, the law and the estimand stay. The red draws
stay in the reading.

On the other side: the population effect, 0.341 SD against a margin of 0.25, is a weak witness
that targeting matters. Re-declaring the law would make a stronger control. But the roadmap's own
closing condition asks only that the control discriminate, and the plan correctly notes that a
stronger law moves every positive.

Larger R also tightens the positive `targeted` cells' equivalence intervals and steadies the
family's displacement, a point estimate with population value about 0.32 against a threshold of
0.25. Neither hides anything: the positives read 0.035 SD and -0.009 SD, far inside the margin.

Remediation. Size conditional on the prefix (3,600 is the smallest multiple of 400 at 0.95 or more
across the interval), or justify 3,200 with the conditional numbers stated. Rewrite the defence
around the power rule and `b_inf`, and drop "stricter, not easier".

### 3. Major: Part C's change to `run_study.R` breaks the crossfit `reference_artifacts` hook

`canonical_weighted_ltmle_crossfit.py:167-168` raises
`RuntimeError("lmtp diagnostic native standard errors differ from the primary rows")` unless
`std_error == native_std_error` exactly. Part C sets `std_error` to the Hájek value, so the complete
local rerun fails in the hook after the R phase. The plan lists this module for "declaration text"
only.

Remediation. Rewrite the hook's checks:

- `std_error == hajek_std_error` exactly. This is the witness that the primary rows read the Hájek
  convention, and the one the plan's section 4 asks for.
- `native_std_error == ht_std_error` (unchanged).
- Keep the HT ≠ Hájek nonzero witness (`:171-172`).

Add a fast test that feeds the hook a frame whose `std_error` is the native column and expects a
refusal (the mutation).

### 4. Major: red-cell readings in the regenerated studies are not declared before the runs

The plan says the other red cells of a regenerated study "are re-read and routed as the regeneration
finds them". Guide "Red cells" requires each reading to be declared before the run. The regenerated
studies hold these red cells besides Fix-7's own (command in appendix A6, over `red_cells.CLAIMS`):

```
weighted-ltmle-crossfit {'RM18-fixed-weights': 2, 'RM18-boundary': 3}
  RM18-boundary ['double_robustness/static__both_wrong', paired always, paired treat...]
  RM18-fixed-weights ['interval_calibration/static__correctly_specified', 'paired ey_regimen[never]']
weighted-ltmle {'RM18-ordinary-weighted': 5}
adaptive-iptw {'adaptive-iptw-flexible-learner': 3, 'adaptive-iptw-finite-sample': 16, 'adaptive-iptw-composite-l3': 1}
```

- The plan places the six "truth satisfies the gate" `RM18-boundary` cells "in four other studies".
  One of them, `double_robustness/static__both_wrong`, is in `weighted-ltmle-crossfit` and
  regenerates in Part C.
- The paired `ey_regimen[never]` row of `RM18-fixed-weights` reads `underpowered` under the native
  SE. Under the Hájek SE, on the registered 800 draws, it reads `equivalent` (BD-P1 Hájek: lower
  bound -0.01875 against -0.025; `bd-p1-comparisons.csv` row 4). BD-P1 is a 3.4 s reread of the
  committed rows (`run.log:79-90`). So Part C will turn that row green. `red_cells.findings` refuses
  a claimed row that is not red, so `RM18-fixed-weights`' claim must drop it in the same PR, and the
  roadmap row at line 588 must change too. Neither is in the plan.
- In `adaptive-iptw`, Part E's resizing is expected to clear `bias/ate__rate` and the 14
  `targeting_necessity` rows of `adaptive-iptw-finite-sample`. That owner's rows and prose then
  change as well.

Remediation. Add a pre-run table, per regenerated study, of every currently red cell: its owner,
its expected reading after the change, and its routing (stays red with this owner, closes, or is a
defect suspect). Add `RM18-fixed-weights` and `adaptive-iptw-finite-sample` to the owner edits.

### 5. Major: Parts A and E regenerate band-rerun composites without the band-rerun bookkeeping

Both `tests/canonical/stochastic_categorical_ltmle/manifest.json` and
`tests/canonical/adaptive_iptw/manifest.json` are `targeted_band_rerun` composites (command in
appendix A7: `stochastic_categorical_ltmle True targeted_band_rerun`,
`adaptive_iptw True targeted_band_rerun`). Both studies are in `tests/canonical/band-rerun-plan.json`
(lines 35 and 2468).

A full regeneration of a planned study must enter `band_rerun.REGENERATED`
(`tests/studies/evidence/band_rerun.py:202`) with its run commit, and `regenerated_findings` then
holds the manifest to that commit. `tests/unit/test_band_rerun.py:130-131` uses `adaptive-iptw` as
its example of a study that is *not* regenerated (`assert not band_rerun.regenerated("adaptive-iptw")`),
so that test fails after Part E. Neither file is in the plan's code table.

Remediation. Add `REGENERATED` entries for both slugs with the run commits and reasons. Change
`test_band_rerun.py:130-131` to another composite study, or to a mutant manifest. List both files
under Parts A and E.

### 6. Major: Part E contradicts the study's declared obligation on `pending_reference`

`canonical_adaptive_iptw.py:60-64` says: "The next result-determining regeneration of this study
clears pending_reference and comparison." The pairing study `adaptive-iptw-pairing` has run. Part E
is that regeneration, but the plan says the comparator stays "pending", `drtmle`, "unchanged".

Remediation. Either clear `pending_reference` and `PENDING_REASON`, set `comparison` as the comment
requires, and update the page and the validation grid, or state why this regeneration does not, and
rewrite the comment so that it no longer promises it.

### 7. Major: Part E's defence holds for calibration, not for the bias family

The plan defends raising R for currently red cells by saying the sizing rule was not met at
declaration. For the 31 calibration cells this is true. Guide "Sizing", "Calibration budgets across
arms", requires a family-wise pass probability of 0.95 or more, and `R_CAL` = 2,000 was sized
per row at 0.90 (`test_adaptive_iptw_study_design.py:624-630`). The family reads 0.132.

For the bias rows the guide has no family-wise rule. `R_BIAS` = 400 met the per-row target of 0.90
that it was declared under (0.984; `test_r_bias_is_the_smallest_multiple_of_200...`). So the bias
resize is a new rule, adopted after two positive cells read red by chance. Guide "Red cells", "Be
choosy about reruns", says to rerun only when a diagnosis points at a code defect, and the
composite-l3 diagnosis found none.

It is also the only route that changes that cell. With `R_BIAS` unchanged, the same 400 seeds give
the same red reading again. The owner's closing condition, "closes at the next regeneration",
therefore cannot be met without more R, which the plan does not say.

The resize is defensible, but on other grounds:

- The study's verdict is a family conjunction: the 14 necessity rows go red through
  `bias/ate__rate`. A conjunction should be sized family-wise.
- The red draws stay as the prefix, so this is a second look, not a redraw. At the margin a
  two-look equivalence test at most about doubles the per-look 0.005 false-pass rate.
- An independent 4,000-draw diagnostic on disjoint seeds reads -0.011 SD.
- Conditional on the prefixes, both red rows pass at 1,200: composite-l3 combines to about -0.058 SD
  ± 0.075, and `ate__rate` to about 0.109 SD ± 0.075 (arithmetic from the prefix and fresh-draw
  values in the roadmap, line 625, and the plan).

Remediation. Replace the defence with the argument above, declare the family-wise bias rule as
the rule for this study's family (and propose it for `guide/studies.md` "Sizing" through the usual
channel), and state the two-look inflation bound.

### 8. Major: Part D would close `X82-short-study-sanity` without the recheck the owner asks for

The owner (`roadmap.md:626`) reads the SDR row's SE ratio of 0.9271 as "a signal to recheck at a
larger size". The truth gate reads SE through the sanity screen [0.80, 1.20]
(`registry.py:45`), which cannot see a 7% shortfall. At R = 1,000 the row can pass every leg while
its SE-ratio interval excludes 1. The coverage floor is weak against that shortfall: at a true
coverage of 0.932, about what SE ratio 0.93 implies, the conditional pass probability of the row is
0.72.

Command (appendix A4; prefix covers from each `summary.csv`, with k* = 925 of 1,000):

```
0.95  eos 0.9977 ... family 0.9974
0.94  eos 0.9376 surv 0.9909 gauss 0.987 ... family 0.911
0.932 eos 0.7222 surv 0.9193 ... family 0.5463
```

Remediation. Before the run, declare that S1's (`end_of_study/ate`) SE-ratio 99% interval is read
against 1, and against the calibration band [0.93, 1.07], as a published diagnostic. If it excludes
1, the row is a defect suspect and is diagnosed before the owner closes, even when the truth gate is
green. The probabilities at perfect calibration are confirmed, also conditional on the prefixes
(family 0.997).

### 9. Major: Part A's stream label is the published cell name

`_cells_of` builds the cell from the fit set's label (`stochastic_categorical_ltmle_properties.py:915-917`:
`base = f"{family}/mix__{stream}"` with `stream = label`). `_seed` hashes the same label (`:548-549`).
So the label `"alternative_n10000"` publishes `power/mix__alternative_n10000`, which is a relabelled
cell. It also fails `test_the_declared_cells_are_the_cells_a_run_publishes` and the truth-binding
gate against `PROPERTY_CELLS`. `FIT_SET_SIZES` and `FAILURE_PROBE_200` are keyed by the label too
(`test_stochastic_categorical_ltmle_design.py:49-75`).

The pre-declaration failure probe covers streams 0 to 199 of the *old* fit set only. The new
(n, seed) set has not been probed.

Remediation. Add a separate seed-suffix field to the power fit set, read only by `_seed`, and keep
the label `alternative` (and so the cell name). Rerun `failure_probe(200)` for the new fit set and
record it. The new seeds pass the `(law, seed)` distinct-stream check by construction, so there is
no finding there. The fresh seeds are right: `law.sample` draws `rng.choice(size=n)`, whose first
4,000 rows at n = 10,000 equal the red run's sample. Keeping the label would make the new reading
contain the red rows.

### 10. Minor: a crossfit pin that Part C will move is missing from the plan

`tests/unit/test_rm18_fixed_weights_diagnostic.py:36-46` pins the committed crossfit
`properties.csv` efficiency ratio and its interval to 6 decimals (`DECLARED_EFFICIENCY`). A complete
rerun on a floating stack can move the last digits. `test_rm18_boundary_diagnostic.py:165` and
`:395` also read the crossfit artifacts; the plan lists that file. Remediation: add the
fixed-weights test to Part C's list. Freeze its declared value as a constant of the diagnostic run
rather than reading the live artifact, or retire it with the reading.

### 11. Minor: Part E's primary phase grows silently, and R_CAL is left open

`PRIMARY_REPLICATES = R_CAL` (`canonical_adaptive_iptw.py:1025`), so raising `R_CAL` also raises the
primary truth rows to 3,600 or 4,000. The README's "2,000" text (`README.md:90`) and the declared-run
count change with it. The plan leaves R_CAL as "3,600 or 4,000". A declaration must fix one, and
3,600 is the smallest multiple of 400 at 0.95 or more (0.977). The plan names the "arm-pooled
predictive rule", but the computation it reports is the perfect-calibration family product with
`SE_NOISE` (the guide's fallback rule, per arm at target). Remediation: fix R_CAL, name the rule
that is computed, and declare the primary's new size, or decouple it.

### 12. Minor: the docs list misses a page

`docs/technical-reference/evidence.md:524` narrates the power cell ("underpowered at its declared
size ... 0.5365"). The study docstring at `canonical_stochastic_categorical_ltmle.py:46-49` does too.
Neither is in section 7. Every other owner reference that grep finds in `docs/`, `tests/` and `src/`
(`red_cells.py`, `support_dispositions.py`, `_support_rows.py`, `red-cells.md`, `roadmap.md`, the
F1 and adaptive-iptw method-evidence pages) is covered by the plan's lists.

### 13. Minor: Part C re-analyses draws whose outcome is already known

BD-P1 has already read the Hájek convention on the registered 800 draws: all three rows are
equivalent. So the rerun confirms a known result. The independent evidence is BD-P2's 19,892 fresh
draws, and the declaration should say so. After the change the inference leg reads an SE that the
harness computes from `lmtp`'s EIF, not `lmtp`'s own reported SE, and the page should say that too.

Swapping the convention cannot hide a real difference in the paired rows. Mean difference and RMSE
do not read an SE. The coverage and calibration legs get easier for `cleverly`, but `cleverly`'s
calibration is gated independently (SE ratio 0.99 to 1.00), and the passing ATE rows stay passing.
The ATE rows use `ife`'s HT SE (`run_study.R:127-139`), and the swap applies to them as well, which
is consistent with "one convention".

### 14. Minor: two owners are narrowed, not closed

`RM18-ordinary-weighted` keeps `interval_calibration/static__correctly_specified`, which reruns on
the same 2,400 seeds and will most likely read red again. `RM18-boundary` keeps its six other cells.
Section 1 says "a part closes its owner when the re-declared cells pass", and section 8 says
"Fix-7 closes when the last part merges". State that the row closes when two owners are narrowed
and three are closed, and correct "21 red cells" (it counts all 8 `RM18-boundary` cells; Fix-7
addresses 15).

### 15. Minor: the clustered calibration cell's reading at larger R

`ey0__known_clustered__correctly_specified` reads 1.031 (0.990 to 1.072). At R = 3,600 or more, a
true ratio of 1.03 passes the band [0.93, 1.07]. "Resolves" would then mean equivalent within 7%,
not calibrated at 1. Declare the reading in those words.

### 16. Nit: Part A's size/power pair at two sizes

Keeping the type-I cell at 4,000 is consistent. `MINIMUM_POWER` exists so that an inert test cannot
pass the type-I cell, and the same Wald test rejects at 0.5575 at n = 4,000 (committed), so it is not
inert at either size. Say so in the declaration. There is no collision with
`test_no_two_families_share_a_declared_stream`: it keys on `(law, seed)`, and a new suffix gives a
new seed.

## Check results with no finding

- **Part B override.** `_payloads(record)` is the only reader of `NECESSITY_REPLICATES` for both
  studies. An override keyed by `record.slug`, or a parameter from
  `weighted_ltmle_properties.generate_property_rows`, leaves the crossfit payloads and results
  unchanged. The new targeting seeds (replicates 1,200 to 3,999) collide with none of the 117,455
  OW diagnostic seeds or the 18,000 registered ones (appendix A8), so
  `rm18_seeds.weighted_seeds()`, which reads the live payloads, keeps its assignment.
- **Parts D and E seeds.** The draws are per-replicate prefixes. Confirmed in `seeds.py`
  (`replicate_seed` spawn key `(scenario, replicate)`; `stream_seed` hashes labels) and in each draw
  function (see the claims table).
- **Run routes.** A and B are complete reruns with `--skip-reference`. Neither declares
  `extra_artifacts` or a hook, and `_reference_rows` reuses the committed reference rows. C is a
  complete local rerun, which the hook refusal and the gated R hash both require. D and E are
  complete reruns with no reference. A targeted rerun is ineligible everywhere because "fixed
  design" fails (`testing-strategy.md:93`).
- **Witnesses.** Each part has a mutation that can fail: old n, old R, native column, R = 200, old
  R_BIAS/R_CAL. B's dropped-weights `b_inf` is a nonzero witness. C needs the hook mutation from
  finding 3.
- **Part E cost.** A fit-volume proxy (fits × n × R per scene, primary included) scales the run by
  2.0 to 2.1 for (1,200, 3,600 or 4,000), and by 2.14 with R_LADDER at 1,400 (appendix A9). That is
  about 8 to 9 CPU-h from the README's 4, so the plan's ~10 CPU-h is not an underestimate.
  `expected_chance_reds` must be recomputed: `test_the_declared_expected_counts_are_the_computed_ones`
  (`:794-797`) pins it, and the manifest records it. The plan's design-test edit covers both, but
  should name them.

## Open questions

1. **R instead of a law change (Part B).** Yes, R. The ground is the power rule and the exact-law
   `b_inf`, not "stricter", and the size is conditional on the prefix (finding 2). Rewrite the
   roadmap line.
2. **Hájek for every paired row (Part C).** Yes, one convention per comparison. Declare the
   consequence for `RM18-fixed-weights`' `[never]` row (finding 4) and fix the hook (finding 3).
3. **Whole-study family sizing (Part E).** In scope: the calibration family breaks an existing guide
   rule, and the bias family is a family conjunction. Size it correctly (finding 1) and defend it
   honestly (finding 7).

## Appendix: commands

All run from `/home/user/cleverly-tmle` with `PYTHONPATH=. .venv/bin/python`. The scratch scripts
were deleted after the review. Their essential lines are below.

- **A1** (Part A): `design_power(-0.048828125, 1.505307, n)`, then `power_cell_pass_probability(pw, 800)`.
  Output: `4000 0.5365 0.0 | 8000 0.8267 0.2255 | 9000 0.8681 0.9945 | 10000 0.9004 1.0`.
  At the committed empirical SD of 1.5431: `10000 0.8858 1.0`.
- **A2** (Part B, unconditional): `run.discrimination_probability(abs(b)/sd, R)`.
  Output: `0.064628 [1200 0.7188, 2400 0.9706, 2800 0.9877, 3200 0.9951]`,
  `0.066923 [1200 0.5691, 2400 0.906, 2800 0.9483, 3200 0.9726, 3600 0.9858]`.
- **A3** (Part B, given the prefix): see finding 2, with `pre=-0.019501`, `npre=1200`.
- **A4** (Part D): coverage leg by Clopper-Pearson `beta.ppf(0.005, k, R-k+1) >= 0.90`, bias leg
  `|Z| < 0.25 sqrt(R) - t`, SE leg normal on the log scale with SD `1/sqrt(2R)` inside
  [0.8, 1.2]. Output: `200 kmin 191 cov.95 0.4547 bias 0.6501 se 0.8282 family6 0.0002`,
  `800 ... family6 0.9864 row@.94 0.9376`, `1000 kmin 925 cov.95 0.9997 cov.94 0.9776 cov.91 0.0517 family6 0.9985`.
  The conditional version is in finding 8.
- **A5** (Part E): see finding 1. Calibration:
  `cal R 2000 family 0.132 expected reds 1.96 | 3200 0.926 | 3600 0.977 | 4000 0.993`.
  `expected_chance_reds()` gives `{'calibration': 1.956, 'bias_ladder_necessity': 1.467}`.
- **A6**: iterate `red_cells.CLAIMS` over the eight regenerated slugs (finding 4).
- **A7**: per manifest, `'composite' in m`, `m.get('generation_mode')` (finding 5).
- **A8**: `rm18_seeds.weighted_seeds()` OW parts, `rm18_shared.weighted_registered_seeds(ORDINARY)`,
  and new `stream_seed(ORD, "property_sample", "targeting_necessity", "targeted", r)` for r in
  1,200 to 3,999. Output: `diag seeds 117455 registered 18000`, `colliding [0, 0, 0]`, `[0, 0, 0]`,
  `internal dup 0`.
- **A9**: proxy sum over `SCENES` of `len(fits) * n * R` plus the extra fits and the primary.
  Output: `(1200, 3600, 1000) 2.0`, `(1200, 4000, 1000) 2.1`, `(1200, 4000, 1400) 2.14`.
- **Refused**: reading the first five rows of `bd-p2-rows.csv.gz`. Not retried.

## Remediation (plan rev 2)

| finding | outcome | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | Part E table, section 5 | family members declared; `R_LADDER` 1,400; design test asserts the declared family |
| 2 | adopted | Part B | R = 3,600 conditional on the prefix; defence rewritten on the power rule and `b_inf` |
| 3 | adopted | Part C code | hook checks rewritten; mutation test |
| 4 | adopted | section 5 readings table, Part C, section 7 | `RM18-fixed-weights` `[never]` routed; `static__both_wrong` placed correctly; `adaptive-iptw-finite-sample` routed |
| 5 | adopted | Parts A and E, section 3 | `REGENERATED` entries; `test_band_rerun.py:130-131` |
| 6 | adopted | Part E comparator | clears `pending_reference` per the module comment, or rewrites it with a reason |
| 7 | adopted | Part E | defence rewritten (conjunction, second look, disjoint diagnostic); guide rule proposed in a separate plans PR after the part merges |
| 8 | adopted | Part D | S1 SE-ratio diagnostic declared; defect suspect if it excludes 1 |
| 9 | adopted | Part A | separate seed-suffix field, label unchanged; failure probe rerun |
| 10 | adopted | section 3 | fixed-weights test listed, frozen constant |
| 11 | adopted | Part E | `R_CAL` = 3,600, rule named, primary size declared |
| 12 | adopted | sections 3, 7 | `evidence.md:524`, study docstring |
| 13 | adopted | Part C | evidence is BD-P2; harness SE stated |
| 14 | adopted | intro, scope | 15 cells; three close, two narrow |
| 15 | adopted | section 5 | clustered cell reading worded |
| 16 | adopted | Part A | type-I pairing stated |
