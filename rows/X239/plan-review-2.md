Verdict: **amend then implement**

# X239 plan review 2

Plan rev 2, plans commit `6521e670`. Changes read: `b70a7595..6521e670 -- rows/X239/`. Code read at main
`4940e26b` and in the merged tree of `x221ref` and `origin/audit/x217` (`228c3b37`, no conflict).

Counts: blocker 0, major 2, minor 3, nit 1.

The new study design is sound: every arm's interval claim holds in theory and on fresh draws. Two pieces of
text need fixing first: the rules of the `untargeted` controls, and the scope of the check in `support_for`.

## Previous findings

| finding | resolved? | note |
| --- | --- | --- |
| 1 blocker, targeting invisible | yes | `tables` and `drift` move the estimate. Without the fluctuation, the `tables` cells read an SE ratio of 5.0 to 11.2, so they fail. The control rules are new finding 1 |
| 2 major, check lost on an experimental record | yes for point fits | A prototype gives the planned records (output B). Its scope is new finding 2 |
| 3 major, guarded rows undeclared | yes | The committed rows support the first-commit declarations. Only `ey[high]` is red, and the row states it. See new finding 3 for the new pair |
| 4 major, reversed ratio on `G11.nodes4` | yes | Listed, tested and documented |
| 5 tests that reach no declaring row | yes | |
| 6 callers without a name | yes | See new finding 6 |
| 7 labels and the summary strip | yes | |
| 8 ratio target from its inputs | yes | The reversal and a custom name read `supported` in the prototype |
| 9 declaration incomplete | mostly | Marker, red-cell reading, noise size and illustration are in. The control rules are not (new finding 1) |
| 10 X217 assertions | mostly | One is still missing (new finding 5) |
| 11 pages | yes | |
| 12 pilot paths | yes | Both scripts ran from their arguments |

## New findings

### 1. Major: the `untargeted` controls and "the bias rule" have no working rule in the registry

Section 5 puts them on calibration cells. Three things fail (output A):

- `calibration_verdicts` raises `ValueError` on a cell kind `untargeted`. The `tables` control must leave the band
  above, and only kinds listed in `SE_CONTROL_SIDES` have a side.
- The calibration verdict reads the SE ratio and coverage only. A positive cell with `bias_equivalent=False` passes. So
  "plus the bias rule" is not the registry's rule, as the plan says it is.
- On `drift` the plug-in is a constant, because the outcome regression is 0.5 everywhere. Its SD is 0, its SE-ratio
  interval is NaN, and the bias margin, 0.25 of the cell's own SD, is 0. `bias_discriminated` is then true for any
  nonzero bias, even 1e-9. The gate would pass whatever the size of the bias.

The result is not at risk: the bias is a known number, at least 1.5 targeted SDs. The gate as written shows
nothing, though.

**Fix.**
- On `tables`, add a named SE control kind with side `above`, for example `untargeted_control`.
- On `drift`, declare a separate bias family. Its positives are the targeted estimates of each target, and its controls
  are the plug-ins. Read each control's bias against 0.25 of the **targeted** SD (`standardized_bias_verdict(scale=...)`).
  The smallest case is `ey[mid]`: 0.04 against a margin of about 0.0065.
- Say whether the bias rule also gates the `tables`, `saturated` and `guarded` cells, and through which family.
- Include that rule in the pass probability. `sizing.py` centres the errors and reads no bias.
- Add a design-test case: a constant plug-in with a bias of 0.1 targeted SDs must not pass as a control.

### 2. Major: as written, the check makes every longitudinal estimate on a declaring row experimental

Section 3.3 puts the check in `support_for`, for any row that declares targets, and reads a missing name as
experimental. The longitudinal builders call the same function (`longitudinal/estimator.py:6265`, `:7403`) without a
name, and X221's rows declare targets. The plan says only that `qualify_target` keeps its place there.

Evidence: a prototype of the text as written, on `test_option_outcome_by_arm_witness.py` and
`test_measured_targets.py`, stopped at 45 failures. 36 of the 37 names in the printed tail are X221 study fits, such as
`G11`, `G15` and `G31.*`. With one more condition, `row.key.kind == "point"`, all of `test_measured_targets.py` and
`test_support_key.py` pass, and only the X217 assertions fail (output C).

**Fix.** State that the check in `support_for` runs only when the matched row is a point row. Do not test for a missing
map instead: that would let an unthreaded point caller pass. Add a test that `support_for` with no name returns the same
record as today on a declaring longitudinal row.

### 3. Minor: the guarded `low vs mid` pair would be declared on correct nuisances alone

The point of the guard is an interval that stays valid when one nuisance is inconsistent. The two pairs measured today
have `corrected_mar_inference` cells for that (`composite_three_arm_ate_low` and `_mid`, `outcome_drift` and
`mechanism_drift`, all passing). The new pair gets the `tables` arm only. Section 2 says that evidence for one functional
does not carry to another. The guarded levels and ratios are on the same footing already, so this is minor.

**Fix.** Either add `outcome_drift` and `mechanism_drift` cells for the guarded difference, or state in the limits of
`D10.three_arm` which targets were measured with one wrong nuisance. The cells cost about 2.8 CPU-hours at
R = 6,000 (2 x 6,000 x 0.85 s), and less under the registry's coverage-floor rule at a smaller R.

### 4. Minor: the red-cell reading contradicts test 5

Section 5 leaves a red target undeclared. Section 4 test 5 says that "every scored target must be declared". X221's
`test_each_scored_target_is_declared` ignores the `passed` flag, so one red target in the new study fails it. Test 5
also asks for a "gated passing cell" for each declared target, which the red `ey[high]` of `D10.three_arm` does not have.

**Fix.** For point rows: a target is declared exactly when all its gated cells pass, with a pinned exception for a red
target whose shortfall the row states (`ey[high]`, as X221's `RED` map does). A target with any red cell and no stated
shortfall must be undeclared.

### 5. Minor: one more X217 assertion changes

`test_option_outcome_by_arm_witness.py:391` (`test_derived_intervals[binary_stacked]`) requires the target sentence once
on `ratio()` and `contrast()`. With `own_target=True`, `ratio()` reads the inputs' records from before the check. The
combined record is experimental for "licenses no derived estimate", so `qualify_target` returns early and the
sentence is gone (output D). The label does not change.

**Fix.** List line 391. Expect 0 for `ratio()` and 1 for `contrast()`, or have the point path add the reason to an
experimental derived record too. The second also gives a ratio of sparse levels both reasons.

### 6. Nit: four of the five callers cannot pass the name yet

At `tmle.py:4969`, `:5692`, `:5780` and `:8927` the call sits in a `support_of=` callback that receives a status, or a
status and the degrees of freedom. The name has to go through `inference/replicate.py` and
`inference/cluster_jackknife.py`, whose callbacks the longitudinal fits share. Name those files in section 3.3.

## Checks with no finding

- **`drift` theory.** With the true, fixed mechanism, the product remainder is exactly zero for any outcome regression,
  including the fluctuated one. So the estimate is the mean of its own curve at the limit of the fluctuation, and the
  plug-in variance is consistent, not only conservative. The delta method carries this to differences and ratios. With an
  *estimated* mechanism and a wrong outcome regression the interval would be conservative. The plan does not claim
  otherwise.
- **`tables`, `saturated`, `guarded` theory.** Correct nuisances give the efficient curve. The saturated logistic
  regressions are finite-dimensional, so the Donsker marker is true.
- **Calibration on fresh seeds** (output E): coverage 0.935 to 0.953 and SE ratio 0.971 to 1.023 over 34 cells.
- **Other controls.** The 0.70 standard error and the added noise use shared kinds with a declared side.
  On `tables` the plug-in fails for the stated reason: its SD is 5 to 11 times below the targeted standard error.
- **Movement floors.** The smallest medians on fresh draws are 0.644 on `tables` (floor 0.3) and 1.555 on `drift` (floor 1).
- **Cell count.** 17 x 3 + 3 = 54.
- **Pass probability.** 1.00 calibrated and 0.955 at my draws' plug-in values, for `tables` and `drift` jointly at
  R = 6,000. The plan's 0.995 is one pilot's plug-in value. Both exceed 0.90. A primary clears the 0.90 coverage floor
  with probability above 0.9999 at a true coverage of 0.94.
- **Cost.** 2.34 CPU-hours, against the plan's 2.5.
- **`support_for` on point fits** (output B). Sparse and restamped records show both reasons and keep a `row_record`. A
  withheld record of a measured target stays supported. `ratio()` regains no support on sparse inputs.
- **Rows without targets.** Unaffected once finding 2 is fixed: `test_support_key.py` passes, and so do the
  in-sample T53 fits.
- **Where the map is filled.** `classify_point_fit` is the right place. `classify_key` caches by key, and the key does not
  hold the arm labels.

## Commands and outputs

Library `.venv/bin/python`, `OMP_NUM_THREADS=1`. Scripts were in scratch, now deleted.

**A.** Merged tree: `calibration_verdicts` on hand-built rows, `standardized_bias_verdict(np.full(6000, b), margin=.25,
confidence_level=.99)` and `ratio_intervals` on a constant estimate.
```
untargeted: ValueError unknown calibration cell kind 'untargeted'
biased positive passes calibration: [True]
constant -0.04: bias=-0.04, interval=(-0.04, -0.04), margin=0.0, scale=0.0
constant -1e-9: bias=-1e-09, interval=(-1e-09, -1e-09), margin=0.0, scale=0.0
ratio on constant: se_ratio (nan, nan)
```

**B.** Prototype of sections 3.1 to 3.5 with the point-row condition. Three-arm ordinary fit, n = 4,000, seed 5, the row
patched to the risk ratio (2, 0) only. "Target" is whether the reason names the measured targets.
```
ratio rr mid/high name=x   supported
ratio rr high/mid name=x   supported
ratio or mid/high name=x   experimental | target True  | row_record supported
sparse ey[mid]             experimental | target True  | row_record experimental, note in it: True
restamp ey[mid]            experimental | target True  | row_record experimental
withheld ey[mid]           experimental | target True  | row_record supported
withheld rr[mid vs high]   supported
ratio rr on sparse inputs  experimental | target False | row_record None
ratio or on sparse inputs  experimental | target False | row_record None
```

**C.** `pytest -n 3` on the prototype.
```
as written, --maxfail=30, two modules:                     45 failed, 46 passed (stopped early)
point rows only, the two modules and test_support_key.py:   9 failed, 276 passed
the 9: test_means_and_retarget (6, stacked), test_derived_intervals[binary_stacked],
       test_registered_cells, test_missing_name_and_sparse_restamp
```

**D.** Prototype, `_regular_fit("binary_stacked", ("ey1", "ey0"))`, count of each sentence in the reason.
```
ey1       experimental | target sentence: 1 | no derived: 0
ratio rr  experimental | target sentence: 0 | no derived: 1
ratio or  experimental | target sentence: 0 | no derived: 1
contrast  experimental | target sentence: 1 | no derived: 1
```

**E.** `pilot_arms.py {tables,drift} 3000 2400 3 OUT.csv` with the seed base changed to 55110000, then
`sizing.py 6000 tables.csv drift.csv`.
```
tables wall 49.8 | coverage 0.9354 to 0.9508 | ratio 0.9706 to 1.0158 | moved 0.6442 to 0.6870 | uratio 4.9978 to 11.2185
drift  wall 47.2 | coverage 0.9379 to 0.9529 | ratio 0.9820 to 1.0225 | moved 1.5546 to 7.4365 | usd 0.0, uratio inf
6000 calibrated per arm [1. 1.] joint 1.0
6000 pilot plug-in per arm [0.97 0.985] joint 0.9554
```

**F.** Cost: 8,000 x 0.85 (guarded) + 16,000 x 49.8 x 3 / 4,800 (`tables`) + 12,000 x 47.2 x 3 / 4,800 (`drift`) +
12,000 x 104.7 x 3 / 4,800 (`saturated`, the plan's wall time) = 8,437 CPU-seconds, or 2.34 hours. The guarded rate is the
plan's own. I did not rerun the `guarded` or `saturated` pilots.

**G.** `tests/canonical/drtmle_composite/performance-tests.csv`, `cleverly` rows: 20 of 21 pass, and the red one is
`ey[high]`. `properties.csv`: all `corrected_mar_inference`, `interval_calibration` and `ordinary_targeting` rows pass.

## Remediation (plan rev 3)

| finding | adopted | where |
| --- | --- | --- |
| 1 | yes | Section 5: `untargeted_control` with side `above` on `tables`; a `target_bias` family for all 54 cells, whose `drift` controls read the targeted SD; a design-test case; the bias rule's effect on the pass probability |
| 2 | yes | Section 3.3: the check runs on point rows only. Test and mutation added |
| 3 | yes, the first fix | Section 5: `corrected_mar_inference` cells for the guarded pair, with a pilot |
| 4 | yes | Section 4.5: declared exactly when all gated cells pass, with `ey[high]` pinned |
| 5 | yes, the second fix | Section 3.4: the point path adds the target reason to an experimental derived record, so line 391 holds as it stands |
| 6 | yes | Section 3.3 names both files |
