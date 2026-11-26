# Review of X119 part (a) implementation: `weekly-outcomes.ipynb` and the interventions dropdown

**Verdict: fix then merge.** Blocker 0, major 1, minor 5, nit 5.

Reviewed branch `claude/project-thread-pdl4cq` (commits `377f98d5`, `c927fe32`, `85933166`) against
`origin/main`, with the plan's rev 2 and `a-plan-review.md`. The new lesson is right. Its nine
shares, the one miss, the exact gap identity, the sweep tie and the decision rule all check out,
and the targeted tests pass. One planned callback pin is missing: the refusals that
`refutation-reading` now states are not tied to the code. Five smaller accuracy and wording
points follow.

## How this was checked

| check | command | output |
| --- | --- | --- |
| runtime, semantics, narration, reader gates | `.venv/bin/python -m pytest -q -n 2 tests/unit/test_documentation_runtime.py -k "weekly or interventions" -p no:cacheprovider` | `18 passed in 23.05s` |
| refit cells | `... -k test_the_derived_refit_cells_are_the_reviewed_ones` | `1 passed, 266 deselected` |
| links and prose ledger | `.venv/bin/python -m pytest -q -n 2 tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py` | `5509 passed in 14.09s` |
| prose report | `.venv/bin/python -m tests.prose --path docs/examples/weekly-outcomes.ipynb` (and interventions) | advisories only (46 and 41 long sentences), no gated finding |
| main-path budget | `.venv/bin/python scripts/render_for_reader_review.py docs/examples/weekly-outcomes.ipynb --output /tmp/claude-0/x119/r.md` | `PASS; 1987 main-path words of 2000` (main: 1976). Interventions: `PASS; 2577 of 2600` (unchanged) |
| execution stamp | `metadata.cleverly_execution.recorded` | `cleverly_commit 377f98d5`, `cleverly_worktree_clean: true` (plan-review nit 13 closed) |
| sweep numbers from the CSV | inline script over `means_sweep.csv` and `weekly_orders_truth()` | counts 388, 376, 381, 386, 377, 381, 379, 382, 378; mean biases from -0.000248 to +0.000421, every \|z\| < 0.6; joint week-3 misses 9 (never 19, win-back contrast 13) |
| refusals on the page's fit | `/tmp/claude-0/x119/impl/refus.py` (page configuration, seed 3000) | see finding 1 |

The stored `means` output reads `never 3 0.552 [0.520, 0.583] truth 0.516 covers False`, the
other eight `True`, `support: ['supported']`, and the week-3 errors `+0.036`, `+0.001`, `-0.009`,
`-0.034`, `-0.045`.

**Probe configuration (check 5).** `means_sweep.py` uses the page's configuration exactly: 12,000
rows, seeds 3000 to 3399, the same `LongitudinalTreatment` columns, the same `win_back` rule,
`LogisticRegression(max_iter=1000, random_state=42)` for outcome, treatment and censoring,
`LinearRegression()` as the pseudo learner, `CrossFitting(enabled=False)`,
`Runtime(random_state=42, n_jobs=1)`, and the default probability limits (the summary prints
`[0.01, 1]`). The only difference is that the page's study carries `protocol=`, which does not
enter the estimate. The callback's first-row tie (`abs=1e-9` on all nine shares) passes and proves
this.

## Findings

### 1. Major: the refusals in `refutation-reading` are not pinned (plan item 6)

The plan says "The callback pins both refusal messages by their stable phrases", and rev 2 does
not withdraw that. The diff of `tests/unit/tutorial_semantics/weekly_outcomes.py` adds no
`refute(...)` refusal. `grep -n "Gaussian\|pre-treatment\|negative_control" weekly_outcomes.py`
finds nothing. The page now states two refusals that no test ties to the code. If X82 adds a
Bernoulli process, the sentence goes stale silently. CLAUDE.md asks that reader pages borrow
refusal facts only from sources tests tie to the code.

The refusals do hold today (`refus.py`, page fit, `ate_regimen[always vs never @ t=1]`):

```
('simulated_outcome',) CapabilityError :: simulated_outcome cannot replace an original outcome family='binomial' with the registered 'gaussian' process; the first catalog requires matching Gaussian outcome configurations. X82 in docs/roadmap.md tracks this. ...
('plasmode',) CapabilityError :: plasmode cannot replace an original outcome family='binomial' with the registered 'gaussian' process; ...
('simulated_outcome',) CapabilityError :: simulated_outcome on a longitudinal panel has a held-history truth for the Gaussian processes only; BernoulliAdjustmentOutcome has none. X82 ...
('negative_control_outcome',) CapabilityError :: a pre-treatment control is one value per unit, and a repeated outcome reads one value per node. Pass negative_control_kind=None for a control at every node
```

**Fix.** Add a `_check_refutation_limits(namespace)` that calls `refute(result, ...)` with
`n_replicates=5` four times under `pytest.raises(CapabilityError, match=...)`. Use the phrases
"matching Gaussian outcome configurations" (default `simulated_outcome` and `plasmode`), "for the
Gaussian processes only" (`BernoulliAdjustmentOutcome()`), and "a pre-treatment control is one
value per unit" (`order_0`, `negative_control_kind="pre_treatment"`). Also assert `"X82"` in the
first message and the roadmap anchor in `_prose("refutation-reading")`. These calls refuse before
they refit, so they cost nothing.

### 2. Minor: the SDR/LTMLE interval sentence links a section that states neither result and drops a condition

The new sentence in the `ltmle-reading` dropdown reads: "With a wrong outcome model and right offer
and tracking models fitted by maximum likelihood, the technical reference states that the interval
stays valid, though possibly wider than it needs to be, for SDR, and for LTMLE only when the offer
chances are known." It has three problems.

- **The link.** It goes to `#repeated-outcomes` (`longitudinal-tmle.md:530-615`). That section
  holds neither statement: `sed -n 530,615p | grep -i conservative` is empty. The SDR result is in
  "SDR on a repeated outcome" (the table row at `:2986`). The LTMLE result is in "Known node
  mechanisms" (`:1815`: "With the treatment declared and the censoring estimated ... the interval
  is conservative for a correctly specified parametric censoring model"). Rev 2 item 6 named
  `#repeated-outcomes`, but the plan review proposed it only as the anchor for the general double
  robustness.
- **A dropped condition.** The SDR row needs "no binding `g_bounds`". The old text had "and no
  weight at the cap", and the new text drops it. CLAUDE.md: "A condition a claim needs stays."
  This fit meets it (max weight 45.1 under a cap of 100), but the sentence states the general
  result.
- **Scope.** "for LTMLE only when the offer chances are known" can read as the reference saying
  LTMLE's interval fails otherwise. The reference is silent on that case. It does not deny the
  result.

**Fix.** "With a wrong outcome model, right offer and tracking models fitted by maximum likelihood,
and no weight at the cap, the technical reference shows the interval stays valid, though possibly
wider than needed, for [SDR](../technical-reference/longitudinal-tmle.md#sdr-on-a-repeated-outcome).
For LTMLE it shows this only when the offer chances are known
([known chances](../technical-reference/longitudinal-tmle.md#known-node-mechanisms)), so for this
fit the page's simulation checks the interval."

### 3. Minor: the pre-campaign control sentence gives the wrong reason

The new sentence is: "the test on an outcome measured before the campaign needs one control value
for each week, while `order_0` is one value per customer". That implies a per-week pre-campaign
measure would make the test run. The code refuses `negative_control_kind="pre_treatment"` on
**every** repeated outcome, whatever the control's shape (`src/cleverly/validation/refute.py:1323-1327`):
"a pre-treatment control is one value per unit, and a repeated outcome reads one value per node.
Pass negative_control_kind=None for a control at every node". The alternative it offers is a
different test, a control outcome at every week that the offers cannot affect. A measure taken
before the campaign is one value per customer by nature. Also, `order_0` is an adjustment column,
so even a point-outcome fit would refuse it ("equals the adjustment column", `refute.py:1336`;
the interventions callback pins this refusal at `interventions.py:453`).

**Fix.** "and the test on an outcome measured before the campaign does not run on a weekly
outcome, which it would compare week by week, while such a measure is one value per customer. The
weekly form of that test needs a series, one value per week, that the codes cannot affect, and
these data hold none."

### 4. Minor: the interventions dropdown describes the test only partly, and "no such test" is now ambiguous

The dropdown now says the test "checks that the refits center on that effect". The verdict reads
three bands: bias, standard-error ratio and coverage (`EquivalenceBands` in
`src/cleverly/validation/_readings.py:289-291`: `bias=0.20`, `se_ratio=(0.85, 1.15)`,
`coverage=(0.88, 0.99)`). Next, "The raise has no such test, because `cleverly` cannot yet redraw a
continuous intensity." Before this change the dropdown said the raise passes, which showed that
"such test" meant the redrawing test. That sentence is gone, so a reader takes "no such test" to
mean the raise has no test on simulated scores at all. That is false. The refusal of `plasmode`
on the raise redirects to `tests=('simulated_outcome',)` (`refute.py:3165-3170`).

**Fix.** "... refits many times, and checks that the refits center on that effect and that their
standard errors and intervals have the right size. For the nudge, the test must redraw the offers
too (`plasmode`) .... For the raise, only the version that keeps the recorded intensities runs,
because `cleverly` cannot yet redraw a continuous intensity." Also update the docstring of
`_check_generated_limits` (`interventions.py:463`, "as the refutation Details state"). The Details
no longer mention the screen's Gaussian refusal it checks.

### 5. Minor: the IPSI paragraph's "risk-ratio tilt" is undefined, "TMLE route" covers SDR, and the prose is barely pinned

- **Undefined term.** "Risk-ratio tilt" appears nowhere else on the page. Run
  `grep -n -i "tilt" weekly-outcomes.reader.md` over the render: the only other hit is the
  sensitivity tilt at line 1298. A data scientist cannot tell what the policy does. Say it in plain
  words: "a policy that, with a factor of 1.5, sends a code to some customers who would not get one,
  so each customer's chance of no code falls by that factor" (`RiskRatioTilt` docstring,
  `src/cleverly/interventions/policy.py:801-806`, for `delta > 1`).
- **SDR is not a TMLE.** "The TMLE route ... (`RiskRatioTilt`, fitted with LTMLE or SDR)" calls
  SDR a TMLE route. `sdr-heading` says SDR "replaces the correction step". Write "The route
  through this page's other methods" or "The doubly robust route".
- **Pins.** The callback pins only "`IPSIMethod` is not a TMLE". Also assert "`RiskRatioTilt`",
  "`experimental`" and "some chance of a code" in `_prose("ipsi-reading")`, next to the existing
  label check, so the sentence and the fit cannot drift apart.

The statistics hold. IPSI's estimate is the mean of $\bar m_1$ plus weighted residual and
mechanism terms, and "Nothing is fluctuated" (`src/cleverly/longitudinal/ipsi.py` module
docstring). For $\delta>1$ the risk-ratio tilt treats untreated units with probability
$1-1/\delta$, so it needs overlap for the codes (`policy.py:801-808`).

### 6. Minor: the callback does not enforce the rest of the declared sweep rule or "Eight of the nine"

Rev 2 item 3 says to "name a row only if its coverage is below 0.92 or its bias beyond 3 MC SE".
The reading names no row, which is right today: the lowest count is 376/400 = 0.940 and the largest
\|z\| is 0.54. No assertion holds that true, though. A re-run that pushed a row to 0.91 would
leave the prose silent and the test green. The phrase "Eight of the nine intervals hold their true
values" is also not asserted. Only `missed == [never @ t=3]` is computed.

**Fix.** In `_check_means`, assert for each of the nine stems that
`frame[f"{stem}_covers"].mean() >= 0.92` and that the absolute mean bias is under
`3 * bias.std() / sqrt(DRAWS)`. Also assert `"Eight of the nine intervals hold" in reading`.

### 7. Nit: "within 0.0004 of zero" is exceeded

The largest absolute mean bias is 0.000421 (`always_3`, CSV script above), so "within 0.0004" is
slightly false. The callback checks `round(..., 4) == 0.0004`, which is a rounding check, not a
bound. **Fix.** Write "within 0.0005 of zero", change the `UNPRINTED_DECIMALS` key, and assert
`max(abs(biases)) < 0.0005`.

### 8. Nit: two phrases in `means-reading` overstate or miscount

- "that one error makes up most of ... `always`'s week-3 shortfall (-0.034)". Never's +0.036 is
  more than the whole -0.034, because always's own share is +0.001. Write "nearly all of win-back's
  week-3 miss (-0.045) and all of `always`'s week-3 shortfall (-0.034)". The callback's
  `abs(never_error) > abs(contrast_error) / 2` supports both.
- "not three separate misses". Only two of the three rows miss, since `always`'s week-3 interval
  covers. Write "not three separate errors".
- "because both fits use the same models" is loose. The contrast fit estimates each plan's share
  the same way and subtracts. Write "because the effect fit estimates each plan's share the same
  way and subtracts them".

### 9. Nit: the week-3 drawing sentence is ambiguous, and the main path grew

"intervals (dark) and simultaneous bands (light) widen ...; at week 3 they are drawn as a bar and
brackets" leaves the reader to match the bar and the brackets to the two marks by order. Plan item
3 had "at week 3 the interval is a bar and the band a pair of brackets". The plan also said to trim
the same number of words elsewhere in `ltmle-reading`. That was not done: the main path went from
1976 to 1987 words of 2000. **Fix.** Use the plan's wording and trim about 11 words (for example
"as fewer customers stay on plan and tracked" to "as fewer customers remain").

### 10. Nit: the means dropdown's "the same 400 draws" points to another section

The draws it calls "the same" are named only in `ltmle-reading`, sections away. **Fix.** "repeats
this fit on 400 draws, seeds 3000 to 3399, the same as above".

### 11. Nit: the `UNPRINTED_DECIMALS` key `"0.0004"` is page-wide

The other new-style entries in `interventions.py` carry a cell prefix (for example
`"refute-regimes-reading: 0.2"`). A bare `"0.0004"` would also excuse the same decimal in any other
reading. **Fix.** Key it as `"means-reading: 0.0004"`, or after finding 7 as
`"means-reading: 0.0005"`, if the narration test supports the prefixed form, as the removed
interventions keys suggest.

## Plan conformance (rev 2)

| item | status |
| --- | --- |
| 1 interventions option (b) | done: repeated-draw outcomes and both `UNPRINTED_DECIMALS` entries removed, method sentences kept. See finding 4. The PR body's list of dropped claims could not be checked (no PR body in the diff) |
| 2 WO-U6 wording, overlap, link `#incremental-interventions-over-time` | done, with no "targeting". See finding 5 |
| 3 decision rule | never-row rule asserted in the callback. The rule passes on the log. The other-row naming rule is not asserted (finding 6). Joint misses recorded in the log (9 of 400) |
| 4 callback pins | first-row tie 1e-9, header, seeds, gap identity 1e-12 with a `gap > 0.04` witness, CSV-built counts in prose, every row `supported`, the one miss, figure title and notes, `REFIT_CELLS` unchanged: all done |
| 5 one error, "in this sample", names `means_sweep.py` | done. See finding 8 |
| 6 WO-S3 wording | done as written. See finding 2 |
| 7 F13 phrase and F13/F16 anchors | done |
| 8 means reading off the band | done |
| 9 nits | clean-tree re-execution done. Refit-cells test run by name passes. Docs-impact body not checked |
| original item 3 (trim words) | not done (finding 9) |
| original item 5 (`cross-fitting.ipynb shows why`) | done |
| original item 6 (refusal pins) | **not done** (finding 1) |

## Checked and correct (no finding)

- **The means lesson numbers.** 0.513, 0.681, 0.036, -0.045 and -0.034 are all printed by the
  lesson's own `means` cell, and the narration and own-section tests pass. "Eight of the nine",
  "376 to 388" and "381" match the CSV. "About one draw in 20" matches 19 of 400 never week-3
  misses. The joint-miss count (9 of 400, against 0.6 expected if independent) bears out the "one
  error" reading.
- **The callback.** The checks are meaningful. The gap identity carries a nonzero witness. Every
  count comes from the CSV. The never-row rule is computed from the CSV, not hard-coded. The
  risk-ratio fit is real, with `delta=1.0` as the natural course.
- **Writing.** No banned vocabulary ("targeting" and "nuisance" are absent from the new prose). No
  em dashes. Every new paragraph has six sentences or fewer (means-reading 5, ipsi addition 5,
  refutation addition 2, ltmle dropdown paragraph 4).
- **IPSI one-step description.** It matches `ipsi.py` and `longitudinal-tmle.md:3006-3008`.
- **`cross-fitting.ipynb shows why`** in the `ltmle` comment, as planned.
