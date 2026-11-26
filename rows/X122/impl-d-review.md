# Implementation and accuracy review of X122 part (d): `ranking-exposures`

**Verdict: fix then merge.**

Counts: 0 blockers, 3 major, 10 minor.

Reviewed: cleverly-tmle `claude/project-thread-sqe2db` at `c1d0518a` against `origin/main`, with
`.venv/bin/python`. The plan is `plan-d.md` rev 2, with `plan-d-review.md`, and the rules are
`docs/development/example-notebooks.md` and `writing-for-readers.md`. Every check ran in the
session scratch directory, one process at a time.

## What was checked and holds

| item | result |
| --- | --- |
| law tests | `pytest -q tests/unit/test_datasets_discharge_practices.py`: 28 passed in 6.2 s |
| notebook fast tier and links | `pytest -q tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k ranking`: 13 passed |
| docs impact | `python -m tests.docs_impact`: PASS. Only `docs/api/datasets.md` is routed, and it is updated |
| prose ledger | `python -m tests.prose` lists no finding in the notebook, so no ledger row is needed. The `variable-importance.md` row is keyed by hash and still matches |
| probe reproducibility | `sweep.one_seed(1001)` reproduces the committed `sweep.csv` rows for seed 1001 to 6 digits (psi, adjusted p, chain psi, naive) |
| probe log against the page | 254/400, 33/400, 20/400, FDP 0.0158 (SE 0.0035) and the bound 0.0200 match `sweep.log`, and `check` asserts each one |
| refutation noise claim | a rerun of the `refutation` cell gives \|refuted_mean − original\| = 0.000167, 0.000041, 0.000044, 0.000062 and 0.000148, so "no estimate moves by more than 0.0002" is true |
| `assess()` | `attention == ['omitted_confounding']`, 16 rows. The page prints only the attention list (m10) |
| refit timing (m14) | from the stored timestamps: `sensitivity` 0.55 s and `refutation` 15.8 s |
| truths and docstring | the propensity ranges at the 0.1% and 99.9% covariate cube corners recompute by hand: home health expit(−1 ± 1.4·3.09) gives 0.0048 to 0.9653, and navigation, booking, review and teach-back match too. The `total[c]` docstring now names each practice's adjustment (m8) |
| mutation controls | (i) the navigation total check rejects `adjusted[nav]` and (ii) the adjusted check rejects `total[nav]`. The identity witness (`round(W-only followup, 4) == 0.1037`, gap > 0.005) is in place. Shares and `stayed_home_rate` are pinned to 4 decimals. A coefficient leaking teach-back or home health into `outcome_probability` would break `adjusted == total == 0.0`. The residual test's docstring says what it can catch (m7) |
| BH arithmetic | navigation has rank 3: 0.0477·5/3 = 0.0795, which prints as 0.0794 from unrounded p. The nulls share 0.7214 (step-up minimum) |
| method-evidence links | the default cross-fitted TMLE is the stacked construction (`docs/technical-reference/cv-tmle.md:46`), so `stacked-point-treatment-cv-tmle.md` is the right page, and it has a passing binary-outcome `ate` row. `asymmetric-wald-intervals.md` covers MOVER for point-treatment differences of binary means (line 251). `omitted-variable-bound-standard-error.md` is the base-limit study (`ovb-limit-coverage` covers only the part G features). `refuter-calibration-point.md` is the owner for point-treatment `refute` |
| plan-review items | M1 is done (`identify-reading` adds the extra condition, `chain-reading` adds the bias clause, the index cell says "when one candidate causes another"). M3 and M4 are done. m6 to m11, m13 and m14 are done. M2 is partly done (finding 3) and m5 was dropped (finding 11) |
| dropdowns | the page has none, so no main-path explanation is hidden |
| Q7 and the key | Q7 is fair. Every point of its answer is in `chain-heading`, `chain-reading` or `data-reading`. Q1 to Q6 match the page |

Sweep rates computed from the committed `sweep.csv` for this review:

```
all five default intervals cover their adjusted truth    0.760
navigation naive difference < 0                          0.935
home-health naive difference < -0.1                      0.920
navigation adjusted p > 0.05                             0.8625
second-fit navigation interval excludes 0.0165           0.665
second-fit interval covers 0.0506 and excludes 0.0165    0.640
second-fit navigation psi > default psi                  1.000
booking's two estimates within 0.001                     0.635
top two rows are booking and review                      0.9625
```

## Findings

### 1. Major: the overlap reading misstates what the treatment models see

**Evidence.** In `assessment-reading`, the page says "These come from fitted logistic models that see
only the three recorded characteristics". The overlap table comes from `ranking`, the default run.
That run's treatment model for each practice is fitted on its whole adjustment set, which
`src/cleverly/variable_importance.py:578-584` builds as the characteristics plus the other four
candidates. That set goes to `_prepare(covariates=adjustment_set)`. The `identify` output prints the
same thing ("transition_navigation adjusts for: the three characteristics and followup_booked,
..."). The notebook rule "an overlap reading names the fitted model that it comes from" is broken
on a factual point.

**Fix.** Write "fitted logistic models of each practice on the three characteristics and the other
four practices, which cannot see anything unrecorded". Add a callback assertion that every
`ranking.to_frame()["adjustment_set"]` row holds all seven other columns, so the description
stays tied to the code.

### 2. Major: `identify` prints adjustment sets that the notebook builds itself, and attributes them to `variable_importance_plan`

**Evidence.** In `identify-heading`, the page says "`variable_importance_plan` lists what each fit will
adjust for, and counts the model fits". `PlannedFits` (`src/cleverly/_planned_fits.py:126-157`)
carries rows, candidates, multipliers, notes and totals, and no adjustment set. The `identify`
cell prints `f"{name} adjusts for: the three characteristics and {', '.join(others)}"` from a
loop over `candidates`. That output is the notebook's own string, not the library's. The output
would stay the same if the library adjusted differently, for example under
`adjust_for_other_candidates=False`. `chain-heading` says "navigation's fit adjusts for the three
characteristics only" (true, `variable_importance.py:578`). Neither claim is pinned: the callback
never reads `adjustment_set`.

**Fix.** Keep `planned.total_fits` in `identify`, and reword: "`variable_importance_plan` counts the
model fits before fitting anything; each fit adjusts for the characteristics and the other four
practices". Print the real sets from the result, either `table["adjustment_set"]` in `estimate`
or the two navigation rows in `chain`. Assert both in the callback: the default sets have size 7,
and `second.loc["transition_navigation", "adjustment_set"]` equals the three characteristics.

### 3. Major: two draw-specific relations are stated without qualification, and the probe does not record one of them (M2 and M3 only partly met)

**Evidence.**

- In `chain-reading`, the page says "the new interval contains the true 0.0506 and excludes 0.0165, the
  value with bookings held". This is the page's central lesson. The exclusion holds on 66.5% of
  swept draws, and the conjunction holds on 64.0% (table above, from `sweep.csv`). `sweep.log`
  does not record this rate, so no reading can cite it.
- In `estimate-reading`, the page says "Each of the five intervals contains its true value". All five
  cover on 76.0% of draws.
- The rule (`example-notebooks.md`, "Rules for markdown cells", first row) and plan rev 2, M3 ("the
  reading qualifies any relation the probe shows holds on < 90% of draws") both require a
  qualifier. The callback pins both relations as true on this draw, which is fine.

**Fix.** Write "in this sample, the new interval contains the true 0.0506 and excludes 0.0165". Add
`second-fit navigation interval excludes the adjusted truth` (and, optionally, `all five default
intervals cover`) to `sweep.py`'s `summarize`. Regenerate the log from the committed CSV, which
needs no new fits. Then either quote the rate with the probe as source (in `UNPRINTED_DECIMALS`,
asserted in `check`) or keep only the qualifier. Write "In this sample each of the five intervals
contains its true value".

### 4. Minor: the multiplicity lesson drops the Benjamini-Hochberg (BH) condition where it states the guarantee

**Evidence.** `multiplicity-heading` says "The Benjamini-Hochberg adjustment raises the p-values so
that ... the expected share with no effect stays at or below the chosen level", with no condition
and no "over repeated studies". `multiplicity-reading` says "near the 0.02 the adjustment promises
here". Summary note [2] and `estimate-reading` both say that these fits do not guarantee the
independence or positive dependence the bound needs, so "promises" contradicts the page.

**Fix.** In the heading cell, write "... stays at or below the chosen level on average over repeated
studies, when the tests are independent or move together". In the reading, write "near 0.02, the
bound the adjustment gives here when its condition holds (0.05 times two no-effect practices out
of five)".

### 5. Minor: "the formal version of holding the booking fixed" mislabels the population-impact quantity

**Evidence.** `where-next` says population-impact "estimates an effect with a later step held at one
level for everyone, the formal version of holding the booking fixed". The controlled direct effect
there sets the visit to one level for every patient (`population-impact.ipynb` line 43, "when
every patient has that visit"). Navigation's default row is
$E_{W,A_2}[Q(1,A_2,W)-Q(0,A_2,W)]$, which holds each patient's own booking. That is a mixture of
the two fixed-level controlled direct effects, weighted by the observed booking law, and not
either one. The task asked for this controlled-direct-effect reading. The main path is correct
("while each patient's booking stayed as it was"). Only this sentence overreaches.

**Fix.** Write "... estimates an effect with a later step set to one level for everyone, a controlled
direct effect. Navigation's first row here averages such effects over the bookings patients
actually had."

### 6. Minor: "adjusting for the offer alone" is inaccurate

**Evidence.** `chain-reading` says "The booking's estimate barely moves (0.0892 against 0.0893), because
adjusting for the offer alone is enough for it". The second fit of the booking adjusts for the
three characteristics and the offer (`chain-heading`, and `variable_importance.py:578-580`).

**Fix.** Write "because adjusting for the characteristics and the offer, without the other practices,
is enough for it".

### 7. Minor: the callback leaves several reading claims unpinned, and one bound is looser than the prose

**Evidence** (`tests/unit/tutorial_semantics/ranking_exposures.py`):

- `check_refits` asserts the noise move `< 0.0003`, while `refutation-reading` says "no ... more than
  0.0002" (measured maximum 0.000167).
- These claims have no assertion:
  - "With each practice shuffled, the refits average close to zero";
  - "the 70% refits spread about as much as the `expectation` column predicts" (ratios 0.80 to 1.10
    on the rerun);
  - "The one check that needs attention, unmeasured confounding" (`assessment-reading`);
  - "cannot run its simulated-confounder check here";
  - "teams offered navigation largely by `discharge_risk`".

**Fix.**

- Tighten the noise bound to `< 0.0002`.
- Assert `abs(placebo refuted_mean) < 2 * refuted_sd` for each candidate.
- Assert `0.75 < refuted_sd / expectation scatter < 1.25` for each subset row, or reword the claim.
- In `check`, assert `[i.name for i in ranking.assess().attention] == ["omitted_confounding"]` (it
  is not a refit), and assert that the simulated-confounding row did not run.

### 8. Minor: the subset reading's "for a sample of that size" misdescribes the expectation

**Evidence.** The `expectation` value is SE·√(0.3/0.7): for navigation 0.0149·0.655 = 0.0098. That is
the scatter of 70% subsample estimates around the full-sample estimate. The standard error at
2,800 rows would be about SE/√0.7 = 0.018. The `refutation-heading` sentence "spread as much as
the standard error predicts for that size" and the reading "for a sample of that size" invite the
second reading.

**Fix.** Write "spread about as much as the `expectation` column predicts for random 70% subsamples
of these patients".

### 9. Minor: sensitivity reading gaps

**Evidence.**

- The printed column `at the 95% limit` (rva) is never explained in prose, which breaks the rule "give
  every printed library word a plain meaning".
- `interpret` says "The booking's effect survives a confounder as strong as any recorded
  characteristic". `lower` and `upper` are bias-adjusted bounds on the estimate
  (`src/cleverly/sensitivity/omitted_variable.py:2488-2491`), not confidence limits. The claim is
  about the point estimate and should say so.
- `sensitivity-reading` writes "because teams offered navigation largely by `discharge_risk` (weight
  side 0.195)". That attributes the width to one side, while its outcome side, 0.108, is as large.
  The omitted-variable reading rule asks for both sides to be named.
- The survive / not-survive relations come from one draw, and no sweep measures them. The review's
  lower end is 0.012.

**Fix.**

- Add one clause: "the second column is the same strength for the 95% interval to reach zero".
- In `interpret`, write "the booking's estimate stays above zero ... in this sample".
- In `sensitivity-reading`, name both sides: "outcome side 0.108, weight side 0.195".

### 10. Minor: the probe's "simple difference" rate measures something other than its label and the plan

**Evidence.** `sweep.py` `summarize` labels the rate "simple difference more than one SE from the
truth", and it computes `abs(naive - total_truth) > std_err`. `std_err` is the TMLE fit's
standard error, not the naive difference's. It also ignores the side. Plan rev 2 M2 asked for "the
share where each naive difference lies on the wrong side of the truth by more than its SE". The
page quotes none of these rates, so no reading is wrong. The relations the page does narrate hold
on 93.5% (navigation naive < 0) and 92.0% (home health < −0.1) of draws.

**Fix.** Either relabel the rate "... more than the TMLE standard error from the truth", or record
the narrated relations directly: `naive < 0` for navigation, and `naive < -0.1` for home health.

### 11. Minor: plan m5 was dropped without a record

**Evidence.** Plan rev 2, m5 put the outcome-model sentence, scoped to the default fit, on the page,
with the chain fit's slightly off outcome model in a Details dropdown. The page has neither. That
makes no claim false, because the page never says a model is right. The deviation is not recorded
in the answer key's claim ledger or in `progress.md`.

**Fix.** Record in the ledger that the sentence was dropped because the page makes no model
correctness claim, or add the dropdown.

### 12. Minor: the method-evidence wording understates why no verdict prints

**Evidence.** The refutation row says "other laws". The verdict rows of
`refuter-calibration-point` (cell T2) are scoped to `LogisticRegression(C=inf,max_iter=2000)`
(`src/cleverly/validation/_interpretation.py:1036, 1066-1075`). The page uses the default
penalized `LogisticRegression(max_iter=1000)`, so the learner fingerprint also falls outside the
scope. The stacked study also ran ten folds where the page runs five. `refutation-reading`'s "use
other laws and models" is right. The table is the weaker of the two.

**Fix.** In the refutation row, write "another law, with unpenalized logistic models". In the stacked
row, write "another law, ten folds, unpenalized GLM learners".

### 13. Minor: "show no effect at this size" is ambiguous

**Evidence.** In `interpret`, the page says "Teach-back and home-health referrals show no effect at this
size". The size could mean the sample or the effect.

**Fix.** Write "show no effect detectable with 4,000 patients".

## Notes, no change needed

- The probe runs `random_state=seed` while the page runs `random_state=0`. The probe docstring says
  so, and varying the fold seed is the better sweep.
- The law's Monte Carlo checks reuse `law.CHANCES` and `law.outcome_probability`, so they verify
  the enumeration and not the coefficients. The 4-decimal pins on the shares, the stay-home rate
  and the four nonzero truths cover the coefficients, as m7 asked.

## Round 2

**Verdict: merge after three minor wording fixes. No blocker or major remains.**

Counts: 0 blockers, 0 major, 3 minor.

Reviewed at `27f8fc0d`, using commits `b288d215..27f8fc0d` and the rebuilt reader view.

### Checks

| check | result |
| --- | --- |
| fast tier and links | `pytest -q tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k ranking`: 13 passed |
| prose | `python -m tests.prose --path docs/examples/ranking-exposures.ipynb`: no gated finding |
| `sweep.log` against the committed CSV | `summarize(read_csv("sweep.csv"))` reproduces it byte for byte |
| subset statistic | a rerun of `refute` gives the ratios 0.924, 0.825, 0.801, 1.102 and 1.100. All lie inside the new `(0.75, 1.25)` assertion, and the noise maximum, 0.000167, is below 0.0002 |
| numbers in the rewritten prose | every number matches a stored output or the log: 0.089 (about 9 points), 0.044 (4), 0.059 (6), 0.0794, 0.0477, 0.7214, 0.0361, 0.0070, 0.0448, 54%, every value in the sensitivity table (0.094/0.050/0.063, 0.099/0.028, 0.108/0.195, the bounds), 254/400, 33, 20, 0.0158 (0.0035), 0.0061 and 0.0892/0.0893 |
| added claims | "standard error, the largest of the five" holds (home health 0.017) and is asserted. The note that `cleverly` adds an `experimental` mark where no study covers a fit agrees with `docs/user-guide/results-assessment.md:95-100` |

### Round-1 findings

| finding | status |
| --- | --- |
| 1, 2 | resolved. The overlap reading names both runs' models. `identify` prints only the fit count. The real `adjustment_set` prints in `estimate` and `chain`, and `check` asserts all three sets |
| 3 | resolved. Both relations read "in this sample", the log records 266/400 and 304/400, and `check` asserts that each is below 360/400 |
| 4 to 10, 12, 13 | resolved as proposed |
| 11 | the coordinator dropped the sentence on purpose. The ledger entry is still to be written |

### R2-1. Minor: "the others agree across runs here" has no printed output behind it

**Evidence.** `chain-reading` says "navigation from the second run; the others agree across runs
here". The `chain` cell prints only navigation and the booking for the second run. A rerun gives the
second-run estimates:

| practice | first run | second run |
| --- | --- | --- |
| review | 0.0439 | 0.0434 |
| teach-back | -0.0046 | -0.0042 |
| home health | -0.0065 | -0.0075 |

The claim is true, but no stored output shows it and no assertion checks it.

**Fix.** Either print every second-run row in `chain`, or write "the booking agrees across runs".
If the rows are printed, assert in `_check_chain` that each non-navigation difference is below its
standard error.

### R2-2. Minor: At a glance states the sensitivity result without "in this sample"

**Evidence.** At a glance says "navigation's answer would not survive a hidden factor as strong as
discharge risk". This rests on one draw and on the point bound (−0.088). `interpret` qualifies the
same relation, but At a glance does not.

**Fix.** Write "in this sample, navigation's estimate would not stay above zero under a hidden
factor as strong as discharge risk".

### R2-3. Minor: the refutation reading overstates what descriptive checks show

**Evidence.** `refutation-reading` says "So each fit reacts as it should to these known changes".
Every verdict is `descriptive`, and the same paragraph says that no pass or fail line applies.

**Fix.** Write "In this sample each fit reacts to these known changes as expected, though no
calibrated rule judges it".
