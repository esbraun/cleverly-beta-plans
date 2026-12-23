# X290 implementation review 1

**Verdict: merge after fixes** (cleverly-tmle `f7fd846f`, against plan rev 3.1). The interval, its exclusions, its copies and the
band rules are correct. The tutorial is not in a state that passes CI.

Counts: blocker 0, major 1, minor 5, nit 3.

## Verified, no finding

- **Rule.** `_takes_skew` reads no df, so it does not recurse. `effective_df` keeps the old result for a continuous outcome and gives
  a flagged estimate a df only where its interval uses one. Range-logit, MOVER, clustered, `reference_df`, `curve_t_reference`,
  ratio and transformed estimates ignore the flag. The limits match a hand computation, with skew on either side.
- **Copies.** Every site that copies an outcome family was read. Medians, mixtures and smooth contrasts keep the flag only when all
  inputs have it; ratios and transforms drop it; `bound_limits` strips it. No compatibility code was added.
- **One fit traced** (audited seed 60000, 18 pairs): interval, label, `to_frame()`, both summaries, support report, curve plot,
  influence plot and `assess()` agree. The few-rows limit is attached after the band's label. The four below-floor pairs keep their own reason.
- **Mutations on a scratch copy.** 9 of 12 were killed: few-rows on below-floor pairs, shortfall needing both sides, the strip, the df
  without exclusions, the `curve_t` exclusion, median `any`, few-rows before the band label, and the plot naming another stratum
  (two). The three that survived are findings 2 and 3.
- **Recorded-before: "stands" is right for both studies.** The coverage gates are floors, and the npcausal paired gate counts only a
  coverage shortfall (`comparison.py:447`). In one registered-law fit at n = 4,000 the calibration pair (1, 2.5) had df 2,398 and
  widened by 0.42%, which matches the row's "about 2,500" and "0.4%". The cell's upper limit is 0.956 against a 0.98 band. No other
  study fits `DoseResponseTMLE`.
- **Numbers.** The design test's pilot counts and 0.985 match `pilot/size.txt` and `blk/`. The four binary Wald coverages are quoted correctly
  (their wording is finding 4).
- **Allow-lists added, each needed:** `EXEMPT` in `test_skew_interval.py` (two sites, pinned by equality); `WIDER_THAN_WIDTH` for
  `dose_response:direct` and `:study` (the df column makes the table 81 wide); two `tests/tiers.py` entries.
- **Docs impact.** The tool lists ten pages as MISSING. None is stale, so each takes a waiver with a true reason: `api/plotting.md`,
  `user-guide/plots.md`, `pull-requests.md`, `testing-strategy.md`, `adaptive-iptw.md`, `continuous-time-survival.md`,
  `point-treatment-tmle.md`, `results-assessment.md`, `sensitivity.md`, `survival-exact-times.md`.
- **Checks run.** The eight changed or closest test modules: 375 passed. Ruff (lint and format) is clean, and so is mypy on
  `dose_response.py` and `influence.py`. A second selection of documentation, summary, plot, roadmap, tier and evidence tests:
  10,388 passed, 3 failed (finding 1).
- **Not checked:** the docs site build, the `slow` notebook refit, Python 3.11 and 3.12, and the zipper plot. `zipper` takes a study's
  summaries and not a fit, so it has no dose-pair input until the near-floor study has run.

## Findings

### 1. Major: the tutorial quotes a stale width and fails three fast tests

`docs/examples/dose-response.ipynb`, cell 24 (`compare-reading`), and the page as a whole.

- Cell 24 says "0.052 against 0.071 at 15% off". The re-run output in cell 23 prints 0.072. This is a printed output of the page, not one of the
  probe numbers that are being re-run.
- The main path is 2,148 words against a budget of 2,000. It was 1,991 at the merge base.

Failing in `tests/unit/test_documentation_runtime.py`, each for `docs/examples/dose-response.ipynb`:
`test_every_narrated_decimal_matches_a_stored_output`, `test_every_narrated_decimal_reads_an_output_in_its_own_section` and
`test_every_notebook_passes_the_gated_reader_measures`.

Fix: write 0.072, and cut about 150 words or move them after "Go deeper". Rerun the three tests after the probe numbers land.

### 2. Minor: no test fails when a shortfall on the lower side is missed

`src/cleverly/estimators/dose_response.py:1277`, `_past_band`. Replacing `low < band_low or high > band_high` with
`high > band_high` passes all of `test_dose_response_intervals.py`. A pair with negative acceleration passes the band on its lower
side first, so that half can break unseen.

Fix: add the mirrored case to `test_a_pair_that_passes_on_one_side_is_listed_even_when_its_slice_is_wider`.

### 3. Minor: the structural copy test accepts a wrong value

`tests/unit/test_skew_interval.py`, `_copy_sites`. It asks only that `skew_interval` is passed. With `skew_interval=False` hard-coded in
`_strata.py:944`, or in `_tilt_targeting.py:758` and `:777`, the file still passes. No dose pair reaches those sites today, so no result
is wrong. The `iptw.py`, `tmle.py`, `two_phase.py` and `survival/result.py` sites rest on the same check.

Fix: require the value to read a `skew_interval` attribute, and list the one constant (`_limits.py`, a strip) as an exemption.

### 4. Minor: the pilot coverage is described as that of supported pairs

`docs/technical-reference/dose-response.md:363-366`: "on supported binary pairs at a node Kish size just above 60, it covered 0.934 to
0.939". The pilot counts every draw. It does not compute the node Kish size or the label, and plan section 3 says that such cells pool
draws below the floor. It also uses the exact density and not a library fit.

Fix: "at four binary pairs whose expected Kish size is 73 to 74, over all draws, with the true outcome regression and dose density".

### 5. Minor: one pair's own summary still blames "a skewed outcome"

`src/cleverly/inference/_summaries.py:150` calls `estimates_table` without `skew_cause`. So `result.estimate(1.0, 0.1).summary()`
prints "widened further on the side where a skewed outcome makes misses more likely" for a yes/no outcome. Plan 5.6 asks for both causes
on dose pairs, and `result.summary()` gives them.

Fix: when the estimate has `skew_interval`, pass a cause that names a large weight or an uncommon or extreme outcome.

### 6. Minor: two planned test changes are absent

- Plan section 6, "study route equals direct fit": `_facts` in `tests/unit/test_dose_response_study.py:128` does not compare the
  support limits, `effective_df`, `few_rows_pairs` or `band_shortfalls`. A route that lost the few-rows limit would pass.
- Plan section 8: `test_rule_widened_interval.py` has no `skew_interval` case. `test_interval_reference.py` has one.

Fix: add the four fields to `_facts`, and one flagged estimate with `rule_widened=True`.

### 7. Nit: docstrings that still limit the rule to a continuous outcome

`influence.py:1839-1841`, `:2582` and `:3653`; `inference/sparse.py:41-46`; and the `_INTERVAL_NOTE` text at `sparse.py:83`. The note is not
wrong in use, because only the longitudinal estimator raises that warning.

Fix: add "or one that declares `skew_interval`".

### 8. Nit: a contrast of two pairs gives a false extra reason

`smooth_contrast` over (1, 0.1) and (0.5, 0.25) was experimental before and still is. Its reason now also says "This estimate combines
estimates of two support rows", because the two few-rows limits quote different df values. The label is right.

Fix: none needed now. Handle it when X95 part (d) ships a contrast of doses.

### 9. Nit: "names the few carrying rows"

`dose-response.md`, the table under "Intervals near the floor": the limit states that few rows carry the interval and gives the df. It
does not name rows. Fix: "a limit on the support label that says few rows carry the interval, with the df".
