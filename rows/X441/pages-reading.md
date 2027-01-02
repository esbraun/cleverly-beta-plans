# X441: reading of the results pages (8be94fae0f)

**Blockers: 0 · Majors: 1 · Minors: 2**

| Severity | Finding |
|---|---|
| Major | The new scoring test accepts changes to smooth-law truths and stored reference hits. It also accepts a one-hit change to the decision cutoff when run alone. |
| Minor | The merged release note overstates when widening occurs and blurs the distinction between the two changes. |
| Minor | The width discussion generalizes two simulated laws to ordinary data and does not specify that the reported statistic is a median of paired ratios. |

**Verification limitation.** The filesystem was read-only, including the scratch directory. I fetched the requested public Git objects into memory and read the five-file change against its parent. I decoded the committed Parquet file and executed the scoring test body with in-memory copies under Python 3.12.14. I could not create the requested Python 3.13 virtual environment, run pytest itself, or run `git apply --check`. The mutation results below are from the executed assertions. I did not run the study or draw its registered root.

## 1. Independent recomputation

I used the interval endpoints and truth in each Parquet row to calculate inclusive hits, then calculated exact two-sided 99% binomial limits. I calculated widths by joining the previous and revised intervals on cell and replicate. I used the summaries only for comparison and for executing the existing test.

`rows/X441/study-reading.md` was present on `origin/main`.

### Coverage and limits

All figures below are percentages. The middle column gives the unrounded result to five decimal places, followed by the printed result.

| Cell | Hits / 16,000 | Recomputed coverage and 99% limits | Printed | Agrees |
|---|---:|---|---|---|
| 0, small12 | 15,277 | 95.48125 (95.04141–95.89377) | 95.5 (95.0–95.9) | Yes |
| 0, previous | 14,296 | 89.35000 (88.70694–89.96951) | 89.4 (88.7–90.0) | Yes |
| 1, small8 | 15,256 | 95.35000 (94.90440–95.76837) | 95.4 (94.9–95.8) | Yes |
| 2, grouped | 15,046 | 94.03750 (93.53893–94.50965) | 94.0 (93.5–94.5) | Yes |
| 3, stacked | 15,504 | 96.90000 (96.52971–97.24207) | 96.9 (96.5–97.2) | Yes |
| 4, stacked | 15,414 | 96.33750 (95.93784–96.70930) | 96.3 (95.9–96.7) | Yes |

The **94.0%–96.9%** range in the release note and evidence page agrees.

### Response subsets

Each entry gives hits divided by the number of samples in that subset, followed by the recomputed percentage and the printed percentage. The last column reports counts, as on the page.

| Cell | No response | Responders agree | Both outcomes | Agrees |
|---|---|---|---|---|
| 0 | 12,152/12,653 = 96.04046 → 96.0 | 3,049/3,269 = 93.27011 → 93.3 | 76/78 | Yes |
| 0, previous | 11,171/12,653 = 88.28736 → 88.3 | 3,049/3,269 = 93.27011 → 93.3 | 76/78 | Yes |
| 1 | 12,978/13,571 = 95.63039 → 95.6 | 2,242/2,392 = 93.72910 → 93.7 | 36/37 | Yes |
| 2 | 11,874/12,594 = 94.28299 → 94.3 | 3,107/3,340 = 93.02395 → 93.0 | 65/66 | Yes |
| 3 | 12,117/12,607 = 96.11327 → 96.1 | 3,303/3,309 = 99.81868 → 99.8 | 84/84 | Yes |
| 4 | 13,088/13,667 = 95.76352 → 95.8 | 2,284/2,291 = 99.69446 → 99.7 | 42/42 | Yes |

In cell 0, all **12,653** empty-subset intervals changed. Neither endpoint changed in any of the **3,347** samples containing a focal responder. The gain was **981 hits**, all in the empty subset. This agrees with the reading.

### Misses

I counted intervals wholly below truth and wholly above truth separately.

| Cell | Below | Above | Total | Agrees with reading |
|---|---:|---:|---:|---|
| 0 | 599 | 124 | 723 | Yes |
| 0, previous | 1,579 | 125 | 1,704 | Yes |
| 1 | 641 | 103 | 744 | Yes |
| 2 | 882 | 72 | 954 | Yes |
| 3 | 488 | 8 | 496 | Yes |
| 4 | 558 | 28 | 586 | Yes |

The page's **599 of 723** is correct.

### Widths

I calculated `(new_high − new_low) / (old_high − old_low)` for each pair and used linear interpolation for the quantiles.

| Cell and risk | Pairs | Median, recomputed → printed | 95th percentile, recomputed → printed | Agrees |
|---|---:|---|---|---|
| 0, treated | 16,000 | 1.18855150 → 1.19 | 1.26742405, unprinted | Yes |
| 5, moderate, untreated | 4,000 | 1.01039100 → 1.01 | 1.11731646 → 1.12 | Yes |
| 5, moderate, treated | 4,000 | 1.02352204 → 1.02 | 1.22346310 → 1.22 | Yes |
| 6, poor, untreated | 4,000 | 1.01139663 → 1.01 | 1.20779348 → 1.21 | Yes |
| 6, poor, treated | 4,000 | 1.00000000 → 1.00 | 1.15659223 → 1.16 | Yes |

No missing pair or nonpositive previous width was excluded.

The replacement of the exploratory **1.23** with the confirmation's **1.22** is correct.

### Other outputs

| Output | Hits | Recomputed percentage and 99% limits | Printed | Agrees |
|---|---:|---|---|---|
| Cell 2, untreated/natural risk | 14,920 | 93.25000 (92.72298–93.75109) | 93.3 on page, 93.25 (92.7–93.8) in reading | Yes |
| Cell 1, risk ratio | 14,940 | 93.37500 (92.85236–93.87164) | 93.4 | Yes |
| Cell 2, attributable fraction | 14,945 | 93.40625 (92.88471–93.90177) | 93.4 | Yes |

The lowest ungated coverage is indeed the grouped untreated-to-natural risk ratio. The reading's statement that the three results clear 92% is correct, including their lower limits.

### Counts, sizes and decisions

| Quantity | Recomputed | Agrees |
|---|---:|---|
| Confirmation cells | 5 | Yes |
| Width cells | 2 | Yes |
| Fits in each confirmation cell | 16,000 | Yes |
| Fits in each width cell | 4,000 | Yes |
| Distinct fit keys | 88,000 | Yes |
| Cell 0 readings | 144,000 | Yes |
| Cells 1–4 readings | 128,000 each | Yes |
| Cells 5–6 readings | 40,000 each | Yes |
| Total readings | 736,000 | Yes |
| Duplicate output keys | 0 | Yes |
| Missing lower or upper endpoints | 0 | Yes |
| Withheld or missing expected readings | 0 | Yes |
| Stored hits differing from inclusive endpoint hits | 0 | Yes |
| Cautions recorded | None, all values `unavailable` | Yes |
| Decisions satisfied | 6/6 | Yes |

For **14,808** hits the exact lower limit is **91.99938923%**. For **14,809** it is **92.00584353%**. Thus 14,809 is the first passing count. All five revised readings pass. The previous reading has 14,296 hits and no losses, so it satisfies the required failure.

Some design numbers cannot be recovered independently from the output rows. The Parquet file contains readings, not the original participant data.

- `tests/studies/x441.py:154–171` and the design establish 2,000 rows, probabilities .012 and .008, treatment probability .5, focal response .02, focal risk .9 and other risk .05.
- The corresponding stored treated truths are .0602 and .0568. Untreated truth is .05. These agree with `.05 + .85 × prevalence`.
- The design establishes grouping in fours, five stacked folds and nominal 95% intervals. The 99% limits quantify coverage uncertainty.
- The historical X426 figures, including 89.6%, 88.4%, 34%–51%, over 99% and 1.5, cannot be recomputed from X441 rows. They concern different draws or comparisons. I have kept them separate.

**Conclusion:** I found no numerical discrepancy in the new X441 results or in their comparison with the study reading.

## 2. Merged release note

**The underlying distinction is sound, but the merged wording needs qualification.**

`docs/development/releases.md:88–95` says that TMLE widens intervals when a group has few or no observed outcomes. That is too broad.

The relevant code shows why.

- `_hidden.py:473–497` requires an eligible cut with no observed outcome or a common observed outcome. A small number of observations by itself is insufficient.
- `_hidden.py:1286–1288,1546–1552` applies the slope floor to levels and differences.
- `_hidden.py:1567–1583` retains the separate calculations for ratios and differences.
- `_hidden.py:1584–1592` applies the additional empty-group radius only to `kind == "level"`. It subtracts the baseline variance once and takes the maximum against the earlier allowance.
- `tmle.py:12782–12802,13662–13665,13901–13918` supports eligible fixed regimes as well as individual arms.
- `_hidden.py:1414–1437` excludes unsuitable records, including nonzero tilt.

The earlier X426 comparison concerns binary risks, differences and ratios. Its `few` row on the coverage page gives 35.7%, 33.8% and 51.3% previously, then 99.7%, 99.5% and 99.7% respectively. The rounded release figures are consistent with those entries.

The later X441 comparison concerns the extra allowance for levels. The five coverage decisions concern treated risk. Fixed regimes are within the implementation, but those five cells do not establish their coverage.

The earlier release paragraph also explicitly preserved the withholding rules. I would restore that statement and distinguish the two changes, as in the patch.

## 3. Scoring test and mutations

The original `test_committed_results` passed in the in-memory harness. Each data mutation was made on a fresh copy immediately after decoding, so the file digest check could not mask the scoring assertion.

| Change | Result | Observed message or failing assertion |
|---|---|---|
| Cutoff 14,809 → 14,810 | **Passed** | No message |
| Cutoff 14,809 → 15,505 | Failed | `AssertionError` at `assert s.verdict("delivered_floor", reading.Counts(16000, withheld, hits, 0))` |
| First truth .05 → .06 | Failed | `Not equal to tolerance rtol=1e-12, atol=0`; `Mismatched elements: 1 / 144000 (0.000694%)`; maximum absolute difference `.01` |
| First replicate index 0 → 16,000 | Failed | `AssertionError` at `assert found.is_unique and found.sort_values().equals(keys.sort_values())` |
| First stored `covered` bit flipped | Failed | `AssertionError` at `assert np.array_equal(rows.covered, (rows.low <= rows.truth) & (rows.truth <= rows.high))` |
| Last truth, cell 6 `old_ey1`, increased by \(10^{-9}\) | **Passed** | No message |
| First paired `would_cover` changed from 1 to 0 | **Passed** | No message |

The plain assertions have no custom failure messages. Pytest's rewritten assertion display was unavailable.

### Which checks actually have force?

- **Gate.** Lines 180–184 score the observed counts using the current `s.verdict`. They catch a change that reverses a decision. They do not independently fix the cutoff. The existing `test_cutoff_and_losses`, lines 20–35, already checks the boundary separately.
- **Truth.** Lines 167–174 cover only cells 0–4. The 80,000 smooth-law readings receive no independent truth check. Their stored truths enter both sides of the hit calculation.
- **Index.** Lines 162–166 have force. They compare the full key multiset and require uniqueness.
- **Hit.** Line 175 has force for `covered`. It does not check the 32,000 populated `would_cover` readings against the corresponding previous intervals.
- **Decisions.** Lines 188–189 are not empty on the actual CSV. The six parsed values are Boolean `True`. However, counting six passing values does not establish that they belong to the six required cell/arm combinations. Converting arbitrary nonempty strings with `astype(bool)` is also unsafe.
- **Withholding.** Line 176 checks consistency between missing endpoints and the flag. It does not independently require zero withheld readings.

The patch checks the smooth truths against independently calculated 60-node Gaussian quadrature, joins reference fields to their previous-interval rows, fixes the cutoff, requires no withholding and checks the identities of the decisions.

The patched scoring body passed on the committed data. The changed reference hit then failed with `Arrays are not equal` and `Mismatched elements: 1 / 96000`. The changed smooth truth failed with `Mismatched elements: 1 / 40000`. The original truth, index and hit mutations continued to fail.

## 4. Scope of the claims

The clearest overstatement is in `docs/technical-reference/policy-ratio-interval.md:51–52`.

> Smooth covariates show the price in ordinary data, on 4,000 samples each:

Two particular smooth laws with specified logistic probabilities, 2,000 rows and in-sample fitting cannot establish the cost in ordinary data generally.

I would replace that passage with:

> For each sample we divided the revised 95% interval width by the previous width on the same fit. For treated risk in `small12` in sample the median ratio was 1.19. The table gives ratios for two smooth laws, each with 4,000 in-sample fits of 2,000 rows.

I would also clarify the response columns. The focal group is **treated people with the mark**, as shown by `x441.py:159–164`. The mark alone occurs with probability 1.2% or 0.8%. The focal group occurs with probability 0.6% or 0.4%. The treatment and response percentages are probabilities, not fixed sample proportions.

The rest of the new coverage reporting is appropriately limited to the five treated-risk settings. The descriptive subset percentages are observations, not conditional coverage guarantees. Grouping independent rows in fours does not establish performance under arbitrary dependence. The design and plan also expressly exclude a general guarantee for mixed outcomes, misspecified response probabilities and multiple empty levels shifting a regime together.

## 5. Separate X413 frame question

At `082ae39793`, the only difference I found in `tests/unit/test_result_frames.py` was line 20.

`SHARED = ("estimand", "psi", "support")`

becomes

`SHARED = ("estimand", "psi", "cautions", "caution_counts", "assumptions")`

**Yes**, the replacement is consistent with the stated move from labels to cautions. The common schema should expose those three fields even when a particular estimate has no cautions.

**The presence test is at least as strong for its stated purpose.** It requires all three replacement columns across the same six result families, with the same inference, row-count and estimand checks.

It has two limits.

- `set(SHARED) <= columns` permits the old `support` column to remain alongside the new ones.
- It does not check that the values carry the right cautions, counts or assumptions. The previous test likewise did not verify the label values.

The module docstring still refers to a support label. Reading this file alone establishes the intended schema and test strength, but cannot prove that every implementation supplies the correct values.

I have excluded X413 from the patch.

## Repair

The patch is commit `codex/x441-pages-fix` on 8be94fae0f: two pages and the scoring test. Its tests pass (5), run by pytest on Python 3.13 on the committed rows, and ruff is clean.
