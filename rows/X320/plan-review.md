**Verdict: amend then implement.**

Plan rev 1 read at plans commit `ff0609291ac1f2c2b2eabe4ffd0971f600d16237`; code at cleverly-tmle `ac229ecbc` (also main on
GitHub at review time). X264 read as `main...audit/x264`, X276 as the files of PR #1281.
Counts: 1 blocker, 3 major, 5 minor, 0 nit.

The finding is real, the main cause is right, and the new axes are the right shape. The plan misses that the structural nested
mean has its own configuration builder, and leaves several unmeasured borrowing routes on the rows it edits.

`INT` is `src/cleverly/validation/_interpretation.py`. Commands ran with `.venv/bin/python`, `OMP_NUM_THREADS=1`.
"shipped" means `refute(tests=("placebo",), n_replicates=20)`.

## Verified claims

| claim | verdict |
| --- | --- |
| Section 0 table | Reproduced. `probe.py haz_held`, `im_held`; `edge.py two_haz_onestep`, `weights`, `axes` (t = 1), `eos_sdr`, `eos_ipw`, `evalue` (hazard and one-step at t = 5 and 1; iterated mean at t = 5 and 1). Each placebo is `L2 True`; each E-value limit has `limit_descriptive=False` |
| INT anchors, `data.py:2384`, `survival/diagnostics.py:1405`, `_path_calibration.py:217` | Correct |
| L1 values | Correct. `refuter_calibration_longitudinal.py:490-505` leaves `survival_model` at the default `"iterated_mean"`; both treatments are declared; the reading is at t = 2; no weights |
| S1, I1, B1, B2, B3 values | Correct. End-of-study fits index at node 2, for example `('always vs never', None, 2)`; two decisions, no weights |
| SN1 values | Correct for the study, but the plan's code cannot record them (finding 1) |
| E4 values | Correct. `canonical_point_survival_hazard.py:229-243`, fresh fit: 5 nodes, `treatment_held=True`, `n_decisions=1`, index `('arm1', None, 5)`, `iterative`, `hazard`, unweighted |
| Path rows | Correct. LF1, LF2, LF3, LF4h and LF4c are held-treatment LD laws, hazard, `one_step`, ten folds (`longitudinal_calibration.py:562-594`). The readings use `initial_hazards`, so `targeting=None` is right, and a fit with either targeting stays covered |
| One-step targeting is refused on the iterated mean | Correct (`edge.py axes`) |
| Held dose with a covariate band is refused by `refute` | Correct (`edge.py dose`; `_band_placebo.py:719-724`) |
| Recording the new facts changes no other reader | Correct. Readers are `refute`, `evalue`, `omitted_variable`, `marginal`, `missingness`, `survival/diagnostics` and `_structural_refute`; each only calls `resolve`. The summaries and plots read the resolution. The `asdict` writers in the studies serialize any field, and no design test compares their column list |
| Linear remainder, nuisance standard | No interval ships and no learner is read. No finding |

## Borrowing routes and where each belongs

| route not recorded on the fit | result now | belongs |
| --- | --- | --- |
| Survival model, decisions, time, hazard targeting, weights | `L2` | here, in the plan |
| Weights on `StructuralNestedMean` | `L2 True`; `data.is_weighted=True`, recorded `weighted=False` | **here**, finding 1 |
| `repeats` above 1 on `LTMLE`, `SDR`, and LJ1's fit | `L2 True` on all three | **here**, finding 2 |
| Dynamic or stochastic regimens on `LTMLE` | `L2 True` | **here**, finding 3 |
| `IPSI` at odds 5; `SequentialIPW` Horvitz-Thompson; `ParametricGFormula(n_draws=2)`; blips on `W1` | `L2 True` on each | **here**, finding 3 |
| Declared known censoring on L1 and E4 fits | `L2`; `known_mechanism=False` | **here**, finding 3 |
| `hazard_pooling="pooled"` on E4 and path fits | E4 not descriptive; path scope has no axis for it | **here**, finding 3 |
| Uncensored survival data under L1 | `L2 True` | nowhere: `coarsened` is a one-sided flag by design (X129) |
| Learners, including `joint_learner` | not an axis | nowhere: X129 decision |
| `horizons=`, a third static regimen, `iterate`, `max_iter`, `alpha_sig` | `L2` | nowhere: same contrast and same estimating equations |
| `g_bounds` that truncate | already `L0`, by inference status | nowhere |
| Weights on LJ1 | `L2` | X322, as the plan says |
| Generated-outcome and plasmode rows | exact reference | nowhere |

## Findings

### 1. Blocker: SN1's fits do not go through `_longitudinal_axes`, so the plan withdraws SN1's own verdicts

`StructuralNestedMeanResult.assessment_family` is `"structural"` (`longitudinal/structural.py:3876`), and `fit_configuration`
sends it to `structural_configuration` (`validation/_structural_refute.py:248-321`). The plan never names that function. Section
3 edits only `_longitudinal_axes`, `_longitudinal_configuration` and the path builder, while section 3.6 restricts both SN1 rows
to `decisions={2}`, `horizons={2}`, `weighted={False}`. As written:

- The measured SN1 fit records `decisions=None` and `horizon=None`, so both SN1 rows lose a licensed verdict. This breaks the
  acceptance line on measured controls. T2 would catch it, but the plan gives no fix.
- A weighted SN1 fit records `weighted=False`, which is false, so the weights route would stay open once the first two are
  filled. Measured: `StructuralNestedMean(...).fit(..., weights="w")` gives `is_weighted=True`, recorded `False`, shipped `L2 True`.
- The structural result has no `parameter_index` and its config has no `survival_model`, so the plan's expressions cannot be
  reused. `_read_configuration` (`refute.py:4579`) turns the resulting `AttributeError` into an unreadable fit with no error.

**Remediation.** Edit `structural_configuration`: `decisions=int(data.n_decisions)`, `horizon=int(data.n_times)` (one
end-of-study outcome), `survival_model=None`, `targeting=None`, `weighted=bool(data.is_weighted)`. Add the weighted structural fit
to T1 and T8, and a structural fit to T2 through the shipped `refute`, not only through `resolve`.

### 2. Major: a repeated cross-fit still borrows every five-fold row

`_longitudinal_axes` writes `cross_fitting=f"folds={folds}"` and drops `repeats`. The field's own docstring and
`structural_configuration` write `folds=k,repeats=R`, and `validation-methods.md` (Structural nested mean refutation) says no
verdict scope covers it. Measured, shipped: `LTMLE(repeats=3)` `L2 True`, `SDR(repeats=3)` `L2 True`, and LJ1's fit with
`repeats=3` `L2 True`. The reported estimate is then a median over splits, which no cell ran.

**Remediation.** Record `folds=k,repeats=R` in `_longitudinal_axes` for `R > 1`. No new axis is needed, and it closes LJ1 without
editing `_band_rows`. In `path_calibration_configuration` keep `folds=k`: those readings use draw 1 alone
(`estimator.py:2602`, `initial_hazards` is `repeats[0]`), which is the fit at `repeats=1`, so withholding them would be wrong.
Add the three fits to T1 and a path fit with repeats to T2.

### 3. Major: design and procedure settings that the study pages exclude still borrow the same rows

The page of the longitudinal study states these limits (`refuter-calibration-longitudinal.md`, Limitations): another regimen kind
"prints no verdict", "other blip features prints no verdict", "Only the shipped 10 draws per unit are in scope". The code does the
opposite. Each fit below is shipped `L2 True` and the plan leaves it so, because no planned axis sees it:

| fit | row | what the cell ran |
| --- | --- | --- |
| `LTMLE`, `DynamicRegimen` or `Stochastic` against `never` | L1 | two static regimens |
| `IPSI`, odds 5 | I1 | odds 2 against the natural course |
| `SequentialIPW(normalization="horvitz_thompson")` | B2 | Hajek |
| `ParametricGFormula(n_draws=2)` | B3 | 10 draws; the page says simulation error is outside the standard error |
| `StructuralNestedMean(blip_features={"A1": ["W1"], "A2": ["W1"]})` | SN1 | intercept-only blips |
| L1's and E4's fits with declared `censoring_probabilities` | L1, E4 | estimated censoring |
| E4's fit with `hazard_pooling="pooled"` (limit 1.608, not descriptive) | E4 | `"node"` |

The acceptance line is "a verdict is given only for the survival model and treatment design its cell measured". Regimen kind and
tilt are treatment design, and the plan's section 9 argument for including targeting and weights applies to the rest. The path rows
also need `hazard_pooling`: a pooled hazard changes the initial hazards that they read. A pooled `TimeToEvent` fit with six nodes
missed the path row only on its event share (0.4855 against at most 0.48).

**Remediation.** Add two axes, recorded by both builders and restricted on the rows of section 3.6:

- `regimens`: the kinds of the regimens in the contrast or level that is read, such as `"static"`, `"dynamic"`, `"stochastic"` or
  `"incremental x2"`. On a path reading it is `None`.
- `procedure`: the one estimator setting that changes the refit: `normalization`, `n_draws`, `"intercept"` or other blips, or the
  hazard pooling of a hazard fit; `None` elsewhere.

Record `known_mechanism=True` when a censoring node is declared, as the path builder does for its censoring clock. On path readings
keep the present clock-specific rule. Add each fit to T1, T4 and T5. The section 1 sentence "restricted to the values their cells
ran" is false until this is done.

### 4. Major: T4 cannot fail for E4, so nothing guards E4's width

T4 says that dropping or widening each axis on E4 makes `check_scope_containment` report it. E4 leaves `replicates` unset and names
no power cell. The function then sets `unrestricted` and skips the product check. Measured, with E4's own fresh configuration as its
size cell:

- as shipped: `axis replicates is unrestricted`, `event-count bound below the size cells`, `no passing power cell`;
- widened to `nodes={5,6}, arms={2,3}`: the identical three messages.

So widening an axis is never reported. `test_sensitivity_limit_coverage_registry.py` does not call the function; it checks only
that each row covers its cell, which a wider row also passes.

**Remediation.** In that test module, assert for E4 that each new axis equals the set of values its named cell recorded. Then
mutate the row (drop, widen) and show that the assertion fails. Keep T4's containment form for L1, and add it for one path row, whose
containment does run.

### 5. Minor: the "nearest fits studied" text can move to LJ1

LJ1 leaves the new axes unset, so they add mismatches to L1 and none to LJ1. A weighted one-step hazard fit of a held binary
treatment, 3 visits, n = 9,000, now differs from L1 on 1 axis and from LJ1 on 5. After the plan L1 has 6, so `resolve` picks LJ1 and
the text describes a continuous-dose band study without naming the survival model, the weights or the targeting. X264 does not
prevent it: it compares LJ1 with `ratio_routes` removed. No verdict changes. Either restrict LJ1 on the new axes too, agreed with
X264, or break the choice by method, outcome family and treatment kind first. Add this fit to T1's text check.

### 6. Minor: `parameter_index` may itself be `None`

`LongitudinalResult.parameter_index` is typed `dict | None` (`estimator.py:2474`). Section 3.1 covers a missing key only. Use
`(result.parameter_index or {}).get(estimand)`; otherwise `_read_configuration` hides the error and the fit loses any row.

### 7. Minor: "another targeting scheme (None)"

An iterated-mean fit read against E4 has `targeting=None`, and `plain_mismatches` prints that text to the user. Give `None` its own
words, such as "no hazard targeting", and add the case to T6.

### 8. Minor: the page list is incomplete

Add to section 7: the SN1 scope paragraph in `validation-methods.md` (Structural nested mean refutation); the
Limitations lines quoted in finding 3; and the axis list, which already omits node count, weights, targeting and others. That page's
Result also says that the registry holds 20 rows, and it holds 13. The example notebooks that run `refute` or an E-value on
longitudinal fits need a rerun check; `discharge-to-readmission` and `longitudinal-survival` are the likely ones.

### 9. Minor: the reason given for the LJ1 exemption is not quite true

LJ1 needs no edit for four of the five facts: hazard and one-step are refused on its end-of-study outcome (measured), the contrast
reads the last node, and a held band is refused. The fifth, weights, does borrow it (measured `L2`), and so do repeats. The conclusion
holds because X322 owns the weights and finding 2's fix covers the repeats. Say so in section 1 and in the containment
comment, and do not let T7 read as proof that LJ1 cannot be borrowed.

## Compatibility

- **X264.** The textual edits are adjacent but separable. `ratio_routes` is checked only on band rows and the new axes only on
  the others, so the containment checks do not conflict. `_band_design` prefers a band row only for a band draw, so it never
  captures a `markov` reading. The one semantic interaction is finding 5.
- **PR #1281.** `path_method` will name `SurvivalDRTMLE(guard=())` as `"LTMLE"`. Its estimator defaults to `survival_model="hazard"`,
  so the plan's path restriction keeps that reading covered. Its placebo configuration keeps the class name and stays uncovered. Add
  this fit to T2 if #1281 merges first.

## Wrongly withheld verdicts

None in the plan's table beyond SN1 (finding 1). The point-survival studies have cells for one-step targeting and for t = 1 and 3,
but they measured risks and differences, not the risk-ratio interval that E4 licenses. A path fit with either targeting stays
covered, correctly. Path fits with repeats need the exception in finding 2.

## Would each test fail if its piece were wrong?

T1: yes for the listed fits; add those of findings 1 to 3. T2: yes, and it exposes finding 1. T3: yes for L1 to SN1 and the path rows;
for E4 only against a row that is too narrow. T4: yes for L1, no for E4 (finding 4). T5 and T6: yes. T7: yes for the refusal, but see
finding 9. T8: yes; add the structural fit and a fit with no index.

## Open questions

- *Include horizon, targeting and weights:* yes, for the reason given. The same reason brings in findings 2 and 3.
- *Separate axes, not a longer method name:* yes.
- Section 5, no study run: agreed. No recorded cell changes.

## Remediation (plan rev 2)

| finding | decision | section changed |
| --- | --- | --- |
| 1 | adopted | 0, 3.6, T1, T2, T8 |
| 2 | adopted, with the path exemption | 3.2, 3.7, T1, T2 |
| 3 | adopted: axes `regimens` and `procedure`, and declared censoring. Also found: the E-value reads only the numerator's configuration | 3.3 to 3.5, 3.8, 3.10, T1 |
| 4 | adopted | T4 |
| 5 | adopted, by ordering the candidates | 3.12, T1 |
| 6 | adopted | 3.1, T8 |
| 7 | adopted | 3.9, T6 |
| 8 | adopted | 7 |
| 9 | adopted; other regimens on LJ1 join X322 | 1, T7 |
