# X290 post-run and docs review

**Verdict: not ready to open.** Reviewed at cleverly-tmle `d3ca759e`. The run, its artifacts and every gated number hold up.
One test fails on this head, and two statements about the evidence need correcting first.

Counts: blocker 1, major 2, minor 6, nit 4. No fix needs a rerun or moves a threshold.

`near` is `docs/technical-reference/method-evidence/dose-response-near-floor.md`.

## Findings

### 1. Blocker: the structural copy test fails after the merge of main

`tests/unit/test_skew_interval.py::test_every_copy_of_an_outcome_family_carries_the_flag` fails:

```
Extra items in the left set: ('estimators/base.py', '_unreported_ratio')
```

Main's `29490634` made `src/cleverly/estimators/base.py:1541-1554` pass `outcome_family=shared_family((a, b))` to `make_estimate`. That call
came in with the merge and does not pass `skew_interval`. It has `scale="ratio"`, which never takes the skew-widened t, so no result is wrong.
The PR body's "Targeted tests ... pass locally" is false on this head.

Fix: add `("estimators/base.py", "_unreported_ratio"): "a ratio is on the log scale"` to `EXEMPT` (line 273). This is a true exemption, like
`ratio_contrast`, and the test's equality keeps it from going stale. List it in the PR body. Rerun this file after any further merge of main.

### 2. Major: the heavy-tail coverage pools fits that the library labels experimental

`near:114-115`, `near:128`, `near:199` and `dose-response.md:381-382` quote 0.945 and 0.942 with no word on support. In that arm 7.8% of the fits at (0.8, 3.8)
and 34.1% at (1.2, 3.8) fall below the floor. Those fits read `experimental`, not `supported`. Among the fits a user would see as `supported`:

| pair | supported fits | coverage (exact 99%) |
| --- | ---: | --- |
| heavy (0.8, 3.8) | 7,377 | 0.944 (0.937 to 0.951) |
| heavy (1.2, 3.8) | 5,273 | 0.939 (0.930 to 0.947) |

At (1.2, 3.8) the supported-only upper limit, 0.9468, lies below the audit's alarm of 0.948. "No pair raises the alarm" (`near:96`) holds only for the pooled
reading, where the upper limit is 0.9481. Plan section 7 lists coverage among supported fits as reported, and `near-floor-intervals.csv` has it. The page never mentions it.
The `sieve` arm has the same gap: 3.9%, 32.9%, 5.1% and 35.6% of its fits are below the floor (table order), while `near:3-5` describes pairs "just above" it.
Every gated fit is above the floor.

Fix: state the below-floor shares of the `heavy` and `sieve` arms. Quote the supported-only coverage of both heavy pairs on the page and in `dose-response.md`, and say
that the second lies below the alarm. Limit the alarm sentence to the gated pairs.

### 3. Major: "The $t$ gives nearly all of the extra width" on the Gaussian law is false

`near:121-123`. From the rows, the shipped Gaussian intervals are on average 9.7% to 12.6% wider than Wald, and the t quantile accounts for 59% to 60% of that at each pair.
The skew part gives the other 40%. The acceleration averages about 0 over fits, but its mean absolute value is 0.018 to 0.023, and each fit widens one side by it.
What the t does give is nearly all of the extra *coverage*: 0.9565, 0.9615, 0.9593 and 0.9599 without the skew part, against 0.9566, 0.9615, 0.9594 and 0.9601 with it.

Fix: "The $t$ gives nearly all of the extra coverage. The skew part still widens one side of each interval, by sampling noise in the acceleration, and
accounts for about 40% of the extra width."

### 4. Minor: the stratified label's new sentence is unclear and contradicts two other texts

`src/cleverly/estimators/dose_response.py:1313-1316` prints: "No registered cell gates a stratified pair near the support floor. At the lowest pair of one stratum, the current
interval covered 0.940 (dose-response-near-floor, reported)."

- "Lowest pair" can mean dose, coverage or support. The size (8,000), the bandwidth and dose, and the learned nuisances are missing.
- After "near the support floor" it reads as a near-floor pair. It is not one: X95 gives its mean node Kish as 139, and none of the 4,000 fits was below the floor.
- The exact 99% interval, 0.930 to 0.949, excludes 0.95. The label does not say that this is short of nominal.
- `dose-response.md:422` says "No stratified pair and no band cites it", and the comment at `dose_response.py:1211` says stratified pairs "never cite it". The label now names the study.
  The evidence tuple rightly omits it.

Fix: "At bandwidth 1 and dose 0.25 in one stratum, at n = 8,000 with declared sieve learners, the current interval covered 0.940 (99% interval 0.930 to 0.949), below the nominal 0.95
(dose-response-near-floor, reported without a gate)." Change the doc and the comment to say that a stratified pair's limits quote one reported cell, and that its evidence does not list the study.

### 5. Minor: X95 quotes the gated coverage without its condition

`docs/roadmap.md:1959-1961`: "measures the shipped interval at four supported pairs just above the floor, where it covers 0.946 to 0.962". This is n = 2,000 with the true nuisances on one law.
The item is about when intervals fail, so the omission matters.

Fix: add "at n = 2,000 with the true nuisances", and "It covered 0.940 at a stratified pair and 0.942 to 0.945 on a heavy-tailed law, reported without a gate", with finding 2's correction.

### 6. Minor: "cover as well as the true-nuisance fits or better" overstates one pair

`near:124-125`. The paired differences are -0.0025 (SE 0.0030), 0.0153 (0.0028), 0.0013 (0.0030) and 0.0145 (0.0025). The first is negative.

Fix: "The learned fits cover 0.015 more at the two upper doses, and at the two lower doses the difference is within its Monte Carlo error."

### 7. Minor: the PR body misstates the control

"its declared control arm fails the floor as required". The declared rule is an upper 99% limit below 0.945, not the 0.940 floor, and it applies to the two bandwidth-1 pairs only.
The upper limits are 0.9379 and 0.9378.

Fix: "At the two bandwidth-1 pairs the Wald control's upper 99% limit is 0.938, below the declared ceiling of 0.945."

### 8. Minor: the PR body's list of shared edits is incomplete and one entry is wrong

- `tests/unit/test_summary_contract.py` does not say that the pairs "belong to the skew-widened intervals". It adds four entries to the width allow-list `WIDER_THAN_WIDTH`, because the
  new df column makes the table 81 wide.
- `tests/unit/test_dose_response.py` is missing. It drops the assertion that the band contains every pair's interval, and compares only the fixed part of the band's limits.
  Plan section 6 says that these edits go in the body.
- The `UNROUTED` entry in `test_regenerated_study_routes.py`, and finding 1's exemption, should be named as allow-list entries.

Fix: correct the three lines.

### 9. Minor: the tutorial's evidence section does not say which interval the study scored

`docs/examples/dose-response.ipynb`, cell 31. It says the simulation study "checked the bias and coverage of each interval" and that the acceptance study "measured the intervals near that floor
and accepted it". Both scored the narrower Wald interval, and the new study is not mentioned.

Fix: one sentence: "Both used an earlier, narrower interval; [a later study](../technical-reference/method-evidence/dose-response-near-floor.md) measured the current one at four points near the floor, with the true models."

### 10. Nit: a stale sentence on the label's limits

`dose-response.md:451-454` says that the `limits` of each interval's label repeat "sizes from 1,000 to 8,000". They now name each cell with its own size. Fix: "The `limits` of each interval's label name the cells."

### 11. Nit: "Nearly all misses" and an unmeasured cause

`near:128-129`. The truth is above the interval in 86% and 90% of the misses, and no stored column shows the "because". Fix: "About nine in ten misses", and "consistent with" in place of "because".

### 12. Nit: two waivers are loosely worded

The waivers are sound: no waived page is stale. But `AdaptiveIPTW` and the continuous-time result copy the estimate's flag, which is false there. They do not pass false. `docs/api/plotting.md` holds prose
as well as signatures. Fix: "copies the flag, which is false there", and "the page does not describe the dose curve's caption".

### 13. Nit: the body's Docs list omits four edited pages

`docs/user-guide/inference.md`, `policies.md`, `reading-output.md` and `docs/references.md`. Fix: add them.

## Checked and right

**Order and integrity**

- The declaration `0a173895` was committed at 03:48:53, the run started at 03:58:41 and ended at 16:28:12, and its commit `414602c5` is the declaration's child.
- `dose_response_near_floor.py`, its properties module, `regenerate.py`, `smoke.py`, the law and `dose_response.py` (study) are byte-identical from the declaration to HEAD. No threshold, pair, seed, size or rule moved.
- The manifest records the pin and a clean tree. Every artifact hash matches, the manifest matches `run.log`, and all ten module hashes match the files at the pin. `property_verdicts.py` differs now
  because main added an X239 entry that this study does not read.
- The design test's only change is the class that reads the committed run.

**Numbers.** My own script, on the two parquet files:

- All 15 pairs' coverage and exact 99% limits, Wald coverage, miss sides, t coverage, SE ratios and past-band shares equal the committed table and the page. The recomputed skew-t limits give every stored hit.
- Gated lower limits run from 0.9427 to 0.9556, all at or above 0.940. Both Wald controls and all eight quarter-width controls are below 0.945. No fit was lost.
- The four primary rows match: coverage 0.9470 to 0.9487, largest standardized bias 0.0280.
- The ranges in `dose-response.md`, the grid row, X95 and the constants in `dose_response.py` are right to the digits printed. About 50 core-hours is right.

**Library.** On six fresh fits (binary, Gaussian and sieve, two seeds each) with main's `src` and with this branch's, estimates, standard errors, band limits and pair labels are equal bit for bit,
and each new interval contains the old one. "The band does not change" is true of its numbers. Its label gains limits. The tutorial probe's estimates differ from the committed ones in 19% of rows because
the old files came from an older engine (`dd485959`), not from this row.

**Registration and shared edits.** Each is needed, and none weakens a check:

| edit | judgment |
| --- | --- |
| `test_method_evidence.py`, per-row rule | needed. It recomputes both verdict sides from the published limits and the declared constants |
| `test_method_evidence.py`, `ENDPOINT_GATED_PROPERTIES` and `DIAGNOSTIC_PROPERTIES` | needed. The gated families are checked by that rule, and the reported one has no verdict |
| `EXEMPT_STUDIES` | needed. The study measures no point row, and the reason is true |
| `test_regenerated_study_routes.py`, route and `UNROUTED` | needed. The test asserts that an unrouted study reaches no route, so the entry is pinned |
| `test_summary_contract.py`, `WIDER_THAN_WIDTH` | needed for the df column. The test is an equality, so a stale entry fails |
| `test_asymmetric_default.py` | needed. The mutation follows the check to its new method and still breaks it |
| `test_rule_widened_interval.py`, `test_interval_reference.py` | additions only |
| `test_dose_response.py` | needed. Containment in the band no longer holds, and `test_dose_response_intervals.py` tests the shortfall. The fixed band limits are still compared exactly |
| `registry.py`, `descriptions.py`, `document.py`, `asymmetric_audit.py`, both screens, `clause-bindings.csv`, `tiers.py` | the new study's rows only |

**Merge of main.** `origin/main` is an ancestor of HEAD. `recorded-before.md` differs from main by two added rows and no deletion, and `_support_rows.py` by one added entry. The support text and
inference sections of #1269, #1272 and #1273 are intact, and nothing here contradicts them. Finding 1 is the one interaction.

**Docs.** No other page describes a Wald interval for a current dose pair. `tests.docs_impact` passes with the draft body.

**Checks run.** Skew, intervals, dose response, design, routes, rule-widened, interval-reference and asymmetric-default modules: 373 passed, 1 failed (finding 1). Method evidence, support rows, recorded-before, tiers
and docs map, filtered to this study: 1,842 passed. Study route: 108 passed. Summary contract, prose and links, filtered: 3,334 passed. Dose notebook runtime: 10 passed. Ruff is clean.
Interval and asymmetric audits: 240 filtered tests passed, then the run hit my time limit before the last few, so CI has to confirm those two modules.

**Not checked:** mypy, the strict docs build, the `slow` refit cells, Python 3.11 and 3.12, and the tutorial's probe numbers beyond the test that ties them to their logs.

## Second review

**Verdict: ready to open.** Reviewed at cleverly-tmle `1168f5cb` (`git diff d3ca759e HEAD`) with the draft body. All 13 findings are fixed. One minor finding and two nits remain, and none blocks.

| finding | status | check |
| --- | --- | --- |
| 1 copy test | fixed | `test_skew_interval.py` passes, and the exemption's reason is true |
| 2 below-floor fits | fixed | all six rows of the new table, both `dose-response.md` figures and the alarm sentence match the CSV and my own count from the parquet |
| 3 Gaussian width | fixed | recomputed at two pairs from the mean t quantile and the mean absolute acceleration: the skew part gives 38% and 39% of the extra width |
| 4 stratified label | fixed | 0.940 (0.930 to 0.949) matches. The page and the comment now agree with the label |
| 5 X95 | fixed | n, the true nuisances and the ungated figures are stated. See nit A |
| 6 learned nuisances | fixed | differences 0.0153 and 0.0145 at the upper doses, -0.0025 and 0.0013 (SE 0.0030 each) at the lower |
| 7 control wording | fixed | upper limits 0.9379 and 0.9378, below 0.945 |
| 8 shared edits | fixed | the three lines are right |
| 9 tutorial | fixed | names the earlier interval, the four points and the true models |
| 10 label limits | fixed | |
| 11 heavy misses | fixed | the truth is above in 86% and 90% of the misses, and the cause is now "consistent with" |
| 12 waivers | fixed | |
| 13 Docs list | fixed | |

**No overclaim found.** The page, X95, the tutorial and the label each say that the gated arms use the true nuisances, and the page limits the gate to four pairs of one law.

**The changed tests bite.** Changing a below-floor share, a coverage, a limit or a dose in the new page table fails the page test. Raising the label's stratified coverage or its lower limit by 0.001
fails the label test. Raising the upper limit from 0.949 to 0.950 passes, because the measured value is 0.949499 and the tolerance is 0.000501. That is a rounding tie and needs no change.

### Remaining

- **A. Nit, `docs/roadmap.md:1958-1963`.** "Every coverage quoted below is that of the Wald interval" is followed at once by five coverages of the shipped interval.
  Fix: move that sentence to the end of the paragraph, or write "Every coverage quoted from the next paragraph on is that of the Wald interval".
- **B. Nit, `src/cleverly/estimators/dose_response.py:1319`.** "bandwidth 1 and dose 0.25" and "n = 8,000" are typed into the label, and no test ties them to the study. The coverage beside them is tied.
  Fix: in `test_the_labels_quote_the_measured_coverage`, compare the `bandwidth`, `dose` and `n` of the `strata` row with the label's text. All three are right today.
- **C. Minor, new, `/tmp/body.md` ("Docs").** The body does not mention `reviews/notebook-review/probes/dose-response/`, where this branch rewrites ten tutorial probe outputs and edits two scripts, most of the diff's lines.
  Fix: add "The tutorial's probes are rerun with the new interval. Some estimates also move, because the old files came from an older engine", as the first review found.

**Checks run.** Skew interval, near-floor design, dose-response intervals, documentation prose and documentation links: 7,928 passed. `tests.docs_impact` passes with the draft body. Ruff check and format are clean on the paths I ran
(`src`, `tests/unit`, and `docs` for format).

**Not checked:** mypy, the strict docs build, the slow refit cells, and the audit modules that the first review left to CI.
