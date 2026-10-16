# X26 pre-queue design review: the pilot and the recommended option

**Verdict: GO WITH CHANGES.** C1 to C6 are required before the declaration commit. C7 and C8 are
optional.

Reviewed at cleverly-tmle f795f996: `tests/studies/omitted_variable_bound_plugin{,_properties}.py`,
`tests/unit/test_omitted_variable_plugin_design.py`, the study page, `tests/studies/evidence/{failures,property_failures,property_verdicts,red_cells}.py`,
`method-benchmarking.md`, plan §9.9 to §9.10, and the pilot (`_x26/pilot/with_vc`, `no_vc`). I
also read the with-correction pilot pickle
(`scratchpad/pilot2/pilot_1000.pkl`): the per-draw correction shares, the refusal messages, and a
worst-case fill simulation.

## Required changes

| id | change |
| --- | --- |
| C1 | **Study-made failures are booked as package refusals.** `_variance` raises `DataError` when a *control* curve's variance minus the package correction is ≤ 0, and `parameter_rows` computes the control inside the same key. In the pilot, 2 of the 6 unbalanced-ATC losses came from this path: draw 158 ("corrected variance of atc lower is -0.00036") and draw 339 ("atc upper ... -0.0089"). The package returned limits on both draws. Each such loss costs the positive cells a replicate and counts against the implementation's bound. It also inflates `refused` in the nu2 reading. Fix: give the control the positive's *relative* correction, `var_control * (var_pos - c²v) / var_pos`. That value is positive whenever the package's own variance is positive. Apply it to both control kinds and to the primary phase. Declare the construction in `CONFIGURATION["controls"]` and in the page. It matches the design test's reasoning in (c), where the control loses the same share. |
| C2 | **Declare the multinomial cross-fit reds under the existing contract** (Q1). Keep `FAILURE_BOUND = 0.01` and `failure_bound = 0.01`. Add a `RED_CELL_POLICY` rule stating that the 10 property cells of `multinomial_logistic_crossfit` (6 positive, 4 control) and its 3 primary scenarios are expected to read `bound exceeded`. Each is published red with its refusal rate by key, its owner id, and its complete-case SE ratio and coverage. The complete-case values are labelled as not a verdict. Rules 2 to 4 do not apply to a red that only the bound causes. Name the owner id now, because `red_cells` needs it in the roadmap owner table before the docs PR. |
| C3 | **Give an accounting-driven red its own reading.** The worst-case clauses act inside the bound (see Q3). A cell that is green on the complete case and red only through `worst case fails` reads "refusal-limited". It publishes `k`, the complete-case value and the worst-case value. It is not a defect suspect under rule 4. Without this rule, rule 4 sends such a cell to "defect suspect". |
| C4 | **Make the red-cell diagnosis able to see the variance correction.** Rule 2 compares the IJ and the numerical sandwich with the package *curve*. The pilot shows that the curve is not the part that moves. On the same draws the unbalanced ATC ratio is 1.039 without the correction and 0.951 with it (shift −8.5%). The unbalanced ATE shifts by −6.1%, and the three-arm cross-fit cells shift by −5.4 to −7.0%. Rule 4 calls a red cell whose 99% interval excludes 1 a defect suspect. At R = 10,000 the half-width is about 0.018, so a cell near 0.95 always excludes 1. Before the run, add a declared step to rule 2. It records the same-draw ratio without the correction (the `no_vc` probe, kept as code) and the per-draw correction share. Also declare what a red reads when its uncorrected ratio is inside the band. Two readings are possible: an owner row, "variance-correction overshoot, contracting / not contracting at n = 4000", or a defect suspect. Eric chooses. This outcome is predicted, not hypothetical (Q3). |
| C5 | **Record what the pilot falsified in the design test and the page.** (c) asserts nominal power ≥ 0.99 and edge power ≥ 0.6 for the two unbalanced-ATC controls. The pilot reads 1.052 and 1.053, against a predicted 1.11. The cause is the in-sample `CORRECTION_SHARE` bracket of 0.04, which does not hold on that law. The bound's correction share there is about 0.16 (from 1 − (0.951/1.039)²). The per-draw share of ν² is 0.38 on average and reaches 0.89. Keep the assertions as the *design*. Add the pilot's measured ratio and the predicted R = 10,000 outcome to the docstring and the page: power near 0.05, expected "control underpowered". The page states "0.65" and the test asserts 0.6. Make the two agree. |
| C6 | **Put `g_bounds=(0.005, 0.995)` into `CONFIGURATION["fits"]`** for `multinomial_logistic`, `multinomial_logistic_crossfit` and `binary_unbalanced`. The manifest is written from `CONFIGURATION` (`regenerate.py:1480`), and those three entries leave the setting out. The page table and the module comment already state it. Also assert `config.g_bounds_conditional == WIDE_G_BOUNDS` in `test_the_wide_bounds_reach_the_fit`. I checked that both bounds resolve to (0.005, 0.995), but the ATT and ATC read the conditional bound, and no test pins it. |

## Optional changes

| id | change |
| --- | --- |
| C7 | Narrow `except CapabilityError` in `parameter_rows` to the `corrected_nonpositive` bound-variance refusal, and re-raise anything else. A study bug that surfaces as a `CapabilityError` would otherwise be recorded as a failed replicate, not stop the run. The stop rule for 20 consecutive failures bounds the waste, so this is optional. |
| C8 | Before the 68 CPU-h run, run an n = 4000 pilot of `binary_unbalanced` and `binary_known` on `x26_pilot_sample`: 1,000 draws, in sample, about 1 CPU-h, with and without the correction. It changes no declared setting. It tells Eric now whether the C4 cells contract, so the run does not end in an undecided defect suspect. |

## Q1. How to declare the multinomial cross-fit refusal rate

The contract has no per-scenario bound. `property_accounting` reads one scalar,
`module.FAILURE_BOUND` (at most 0.05). `StudyRecord.failure_bound` is per implementation.
method-benchmarking.md states "every registered study declares 0.01" for both phases. A
"different bound for that scenario" therefore needs new shared machinery. Raising the module bound
would relax all 80 cells to cover 10, which is the silent relaxation to avoid. It would also not
turn the cells green. With 420, 270 and 170 lost draws, the S2 worst case puts coverage at
0.898 to 0.930, and the S5 worst-case point puts the SE ratio at 0.76 to 0.88. The honest record
is therefore an **expected red, declared before the run** (C2). That fits the RM42b rule: the
cells carry the label and the measured refusal rate. One point is still open. `SupportKey` (`src/cleverly/_support.py`)
describes fits, and the OV accessor has no support row. Decide where the "measured shortfall:
refusal X%" label attaches before the docs PR. The bound's refusal table or its docstring are the
likely places. This does not block the run.

## Q2. The unbalanced-ATC controls

Declaring them non-separating is acceptable. A redesign now would retune on pilot data, either by
moving the intercept or by picking a control that the pilot shows separates. The control
withholds the mechanism term. On this law the term is small, because the control arm is the
81% majority, and the correction takes a larger share. The band therefore cannot see the term's
omission here. Other controls witness the same code path: 26 inflated controls, including the
unbalanced ATT (1.153 and 1.169), plus mutation M12 and the unit witnesses. Under rule 5 the cells
stay controls, read "control underpowered" with the ratio, and need an owner in the ledger
(C5). Do not move them to the diagnostic role after the pilot. That change would remove a red from
the record. One alternative needs no tuning. If Eric wants a separating unbalanced-ATC control,
add the RM22-style "without the share term" control as a *new* declared cell. Size it in the
design test from population quantities only.

## Q3. Predicted outcome at R = 10,000

The 99% SE-ratio half-width is 0.017 to 0.021, so a cell passes only when it reads about 0.948 to
1.052. The coverage pass needs about 0.9265 or more. The table shows the complete-case fail chance
from the pilot as a flat-prior prediction. It excludes the multinomial cross-fit cells, which are
red by the bound (C2).

| cell (positive) | pilot SE ratio | pilot coverage | P(fail) | driver |
| --- | --- | --- | --- | --- |
| unbalanced ATC lower / upper | 0.951 / 0.953 | 0.935 / 0.937 | 0.51 / 0.48 | correction shift −8.5% (systematic) |
| binary_known ATC lower | 0.964 | 0.931 | 0.45 | coverage and ratio, no correction effect |
| ridge cross-fit ATT upper | 1.040 | 0.964 | 0.37 | upper edge |
| cross-fit ATT lower | 1.040 | 0.959 | 0.32 | upper edge |
| unbalanced ATE lower / upper | 0.961 / 0.969 | 0.939 / 0.941 | 0.31 / 0.20 | correction shift −6.1% (systematic) |
| binary_known ATT lower | 0.964 | 0.938 | 0.27 | |
| ridge ATT upper; ridge ATE upper; ridge cross-fit ATE upper | 1.035; 1.030; 1.028 | | 0.19 to 0.25 | upper edge |
| multinomial ATC upper; cross-fit ATC upper | 0.974; 0.980 | 0.937; 0.939 | 0.20; 0.14 | |

The sum is about 5.6 expected reds. A flat prior overstates the risk. Across cells the pilot
ratios have a spread of 0.024, against 0.022 expected from sampling alone, so the upper-edge cells
probably regress toward about 1.02. Two predictions are robust. First, the unbalanced ATC pair is
more likely red than not, because the correction shift was measured on the same draws. Second,
unbalanced ATE and binary_known ATC lower are each about a 1-in-4 risk. Rule 4 makes both
defect suspects, which is why C4 matters.

**The worst-case accounting adds reds inside the bound.** I simulated the S5 fill (SE at the
survivor minimum, estimates split between the survivor extremes) at R = 10,000 with each cell's
pilot loss count. The SE ratio drops by about `k/R × range²/2`, which is about 4% at k = 60
whatever R is. These are the predicted worst-case points (the clause needs about 0.948):

| cell | k | worst-case point |
| --- | --- | --- |
| unbalanced ATC lower / upper | 60 | 0.92 / 0.90 |
| cross-fit ATC upper | 60 | 0.94 |
| unbalanced ATE lower / upper | 30 | 0.943 / 0.947 |
| cross-fit ATT upper | 60 | 0.950 |

Expect up to 4 extra cells at "worst case fails". Without C1, the unbalanced ATC cells have 20
more losses. A smaller R does not help: the shift depends on k/R, and the interval widens.

## Q4. WIDE_G_BOUNDS

The setting is justified. The default bounds put a fitted logit within 3 SE in 27 to 52% of draws
(probe), and the design test (b) predicts the same order. Clip probability at 0.005 is below 1e-12,
so the TMLE fits equal untruncated fits. The value came from the probe before the pilot, not from
the pilot. It is declared in the module comment, the page table and the page limitations. It is
missing from `CONFIGURATION` (C6). The pilot still refused 0.2 to 0.3% of draws by
`truncation_active` at the declared bounds, where the design predicted 0.0. The page states this
honestly. Keep the claim scope "untruncated regime, declared bounds". The page already says that
default bounds on these laws refuse 27 to 52% of fits. Keep that sentence in the shipped
limitations.

## Q5. Other defects and cost

- C1 is the only defect that would distort the run. The other points are declaration gaps.
- Seeds: the primary phase (`replicate_seed` with `SEED_OWNERS`), the property phase
  (`property_sample`, keyed on the scenario), the pilot (`x26_pilot_sample`) and the design probe
  (20262605) are distinct. The three parameters of a draw share one sample in both phases. No
  problem found.
- nu2 extras: `extra_artifacts` and `account_failures` are consistent. `refused` equals the lost
  primary keys, and the unit test covers the mismatch. The reading does not split `refused` by
  key. `failures.csv` messages carry the key, so the page can quote it.
- Cost: 68 CPU-h is about 10.5 s per draw × 10,000 × 2 phases, and both phases run 10,000. The
  multinomial cross-fit scenario costs about 17 CPU-h (25%) for a declared red. That is the price
  of the recommended option. The option "drop the scenario" saves that time but loses the
  measured refusal rate. Tell Eric this number.
- Information for the pending decision: without the correction, the unbalanced ATC reads in band
  (1.039 and 1.045) and its controls separate. In exchange, five cross-fit positives move to 1.067
  to 1.078, at the upper edge or above it. Neither option is free of red cells.
