# X6 part (d): design review of the bootstrap pilot's diagnosis and the amended red-cell reading

Reviewer: independent study-design review, 2026-11-21. Code at `claude/x6-bootstrap-pilot`
`0275254e` (worktree `/home/user/x6-bp`), edits read as `git diff 7b4d0f08..0275254e`. Rules:
`guide/studies.md` ("The path of a study", "Red cells", "Calibration budgets across arms"), plan
rev 5 section 5.5. I edited no code and ran no study. My probe reads only the committed pilot CSV
and `continuous_survival_variance/summary.csv`: `rows/X6/exploratory/review-bootstrap-pilot/`
(`recompute.py`, `recompute.out`). `regenerate.pilot_refusals()` returns `[]` at this head.

**Verdict in brief.** The diagnosis is sound. The anchor is the same estimator, and keeping 3,200
is the right count. The amended red-cell reading does not work as written, for three reasons.
Its paired SE condition would reject on 10 of 12 rows. The record it would be read from does not
keep the paired data. And it widens the guide's "finite-sample red" without the owner's sign-off.
All three are cheap to fix before the declaration.

## Q1. Is `v4_in_sample` the same configuration as `b1`'s point fit?

Yes. Nothing I found breaks the anchor.

| setting | `b1` (`continuous_survival_bootstrap.py:174-191`) | `v4_in_sample` (`continuous_survival_variance.py:116, 260-273`) |
| --- | --- | --- |
| law | `registered.sample(n, seed)` | `LAWS["base"].sample(n, seed)`; frames `.equals()` for 3 seeds; truths differ by 0.0 |
| n, times | 1,000; `law.TIMES` (0.46, 1.12, 2.32) | 1,000; `LAWS["base"].times`, the same tuple |
| cross_fit, folds | False; `registered.N_FOLDS`, `LEARNER_FOLDS` | False; the same constants |
| libraries, variance | defaults; default `"switched"` | defaults; default `"switched"` |
| `n_jobs`, `simultaneous` | 1; False | default 1; False |
| Wald interval read | `estimate.ci`, `estimate.std_error` | the same; all 72,000 v4 rows `identity` |

There are three differences, and none matters. (a) `random_state=0` in v4 against the replicate
seed in `b1`. With `cross_fit=False` the seed only places the learner-selection folds and the
saga lasso. The rows are i.i.d., so a fixed seed gives the same law of the estimator.
(b) v4 ran at `4a9504a7`, before the jump bound (`7b4d0f08`). v4 lost 0 of 6,000 fits, the bound
only replaces a refusal, and the replay found the 200 variance fits identical at `rtol 0`.
(c) `n_bootstrap>0` leaves the point fit alone: `_fit_data` builds the result first and only then
calls `_bootstrap` (`engine.py:927-981`). The pilot uses B = 200 against the declared 500, which
moves the mean bootstrap SE by about 0.1%.

## Q2. Is the anchored reading sound?

I recomputed it (`recompute.out`). Every number in the diagnosis table reproduces. Anchored SE
ratios run from 0.972 to 1.003, the anchored family pass at 3,200 is 0.264, and 1.21 red rows are
expected. The pilot plug-in passes match `calibration_checks`, with four at 0.000.

- **SE half: sound.** The quantity is boot/emp = (boot/Wald) × (Wald/emp). Both factors estimate
  population ratios of the same estimator, so taking one factor from each record is valid. The
  paired factor's MC SE (delta method) is 0.0025 to 0.0056, and v4's ratio has a relative MC SD of
  about 0.009, so an anchored ratio is good to about ±0.01. That is well inside the band.
- **Coverage half: model-dependent.** Using v4's coverage for each row assumes percentile minus
  Wald coverage is the same on every row (the pooled -0.003). The row differences (-0.015 to
  +0.010, SE 0.004 to 0.012) do not reject a common value (χ² = 14.6 on 11 df, p = 0.20, ignoring
  the correlation between rows). They do not confirm it either. With each row's own difference,
  the family pass at 3,200 is 0.003 with 3.1 red rows expected. It is still only 0.07 at 5,600,
  0.09 at 6,400 and 0.15 at 7,600, because `ate cause1 @2.32` (0.941 - 0.015 = 0.926) and
  `control cause1 @1.12` (0.937 - 0.0075 = 0.930) sit at or below about 0.93 at any count. The honest
  statement is **1.2 to 3.1 red rows expected at 3,200**, not 1.2.
- The pilot's Wald SE ratios sit 0.3 to 2.3 MC SDs below v4's on 10 of 12 rows (resampled pilot
  SDs). The deepest are treated cause 2 at 2.32 (-2.27) and at 1.12 (-1.94). A maximum near 2.2
  across 12 correlated rows is within chance, so this is Monte Carlo spread, not a property of the
  law.

## Q3. Is amending the reading now legitimate, and can it be computed?

**Timing: legitimate.** The pilot draws on its own streams, and guide step 1 asks for the red-cell
reading to be declared before the first run, which this does. Using v4 instead of extending the
pilot (guide line 100, "extend the pilot of any arm…") is defensible, because v4 is 6,000 disjoint
fits of the same estimator. An extension would add only the row-level percentile−Wald difference.
The diagnosis should say this in one sentence (S2).

**Content: three defects.**

- **B1. The paired SE condition rejects almost always.** "The 99% interval of the row's mean
  bootstrap SE over its mean Wald SE contains 1" (`regenerate.py:58-63`) is a test of exact
  equality. At 3,200 fits the paired MC SE shrinks to 0.0009 to 0.0020. The true paired ratios
  differ from 1 by up to 3% (pilot 0.983 to 1.030, and the diagnosis does not call that a defect).
  At the pilot's point values, the interval excludes 1 on **10 of 12 rows**. Only `control cause2
  @2.32` and `treated cause1 @2.32` would keep it. So nearly every red row would read as a defect
  suspect, which is the opposite of what the diagnosis predicts ("about 1.2 such rows").
  Fix: write the condition as equivalence, for example the 99% interval of the paired ratio inside
  (0.95, 1.05). Make the coverage condition one-sided: the upper 99% limit of percentile minus Wald
  is at least 0. As written, a two-sided "contains 0" sends a red row whose percentile interval
  covers *better* than the Wald to the defect suspects.
- **B2. The record cannot compute it.** The shared driver writes `replicates.parquet` with only
  `REPLICATE_COLUMNS` (`tests/canonical/regenerate.py:2458`, `schema.py:18-33`), so
  `wald_std_error` and `wald_covered` are dropped. `calibration.csv` keeps per-variant aggregates
  (mean SE ratio, coverage and their intervals), from which the point paired ratio and the point
  coverage difference follow, but neither paired interval does: that needs per-fit pairs or the
  discordant counts. Fix: before the declaration, have `calibration()` (or a new extra artifact)
  publish per row the paired SE ratio with its 99% interval, the discordant counts (percentile
  only, Wald only), and the paired coverage-difference interval. Name the methods, for example a
  fit-level percentile bootstrap on a named `stream_seed`, and Newcombe's paired interval or an
  exact conditional binomial. Add a nonzero witness (a Wald SE scaled by 0.9 must exclude the
  equivalence margin). The guide requires declared gates to be "read by code, not by eye", and a
  reading that sends a row to an owner should be held to the same standard.
- **B3. It widens the guide's "finite-sample red".** `guide/studies.md:80-84` says a red
  calibration row is a finite-sample red "**only when**" its SE-ratio interval contains 1 *and* its
  coverage is consistent with 0.95. Only then does it go to `reporting` with an owner, and any
  other red is a defect suspect. The new branch (`regenerate.py:59-63`) sends exactly the case the
  guide excludes, coverage near 0.926 to 0.937 and not consistent with 0.95, to the finite-sample
  route. The substance is reasonable: the shortfall belongs to the in-sample TMLE, which v4 already
  publishes at 0.937 to 0.951. But "finite-sample" also asserts that the gap closes as n grows,
  which nothing at n = 1,000 shows. Fix: call it "a shortfall shared with the in-sample Wald on the
  same fits", and record Eric's written OK for owner-routing it as a departure from the guide.
  Without that OK, keep such a row a defect suspect whose diagnosis (the paired readings) is
  declared in advance.

Related, mechanical: `b1` is `gated` with a `scientific_failures` hook. A red row makes the
declared run stop after it publishes (`regenerate.py:2663`, `declared_run.py:15-16`). Once the
study is registered, `test_a_gated_study_hook_reports_nothing` fails on it. The guide moves a
finite-sample red to `reporting`, so the route exists. The declaration should state it for this
study, because a red row is now the likely outcome (S1).

## Q4. Count and gate

**Keep 3,200 and the calibration rule.** Fix B1 to B3. Do not raise the count:

- Under the pooled model, 6,400 buys 0.97, but under the row-level differences it buys 0.09.
  More fits narrow the interval around a coverage shortfall that v4 already measures at 6,000
  fits. A green won that way says nothing new about the bootstrap. Buying replications for a pass
  is what the guide's "Never game" names.
- The informative reading is the paired comparison with the Wald. At 3,200 it is already sharp:
  paired SE ratio ±0.002 to ±0.005 and coverage difference ±0.003 to ±0.011 at 99%. The paired readings would give
  each red row (1.2 to 3.1 expected) a clean diagnosis.
- No outcome moves a label (plan 8.9: in sample, experimental until the theorem's conditions are
  read). The cap of 7,600 is not binding, and `at_target_count()` = 3,200 is the guide's rule.
- Do not change the gate either: gating against the Wald after seeing the pilot would change the
  claim, and the at-target branch sized this one.

## Q5. Factual checks of the edited text

Correct, all recomputed: the pilot draws and losses (400 and 50; 0 fits; 3 of 80,000 refits; bound
in 101 refits of 46 draws, and 17 of 7 cross-fitted); every coverage and SE-ratio range in
`regenerate.py` (the Wald 0.913 and 0.953 are 365/400 and 381/400 rounded half-up); first quartile
0.910 to 1.003; failure exceedance 0.005 and cross-fitted 0.30; shrunk-control power at least
0.90 (the minimum is 0.9004); cross-fitted readings over all 18 targets; budgets 580 and 482
CPU-h, so the roadmap's 1,060; and v4's 0.954 to 1.003 and 0.937 to 0.951.

- **S1.** Say in `regenerate.py`'s red-cell readings what happens mechanically to a red `b1` row:
  the run stops, the study moves to `reporting` with an X6 owner row, and it enters
  `EXCLUDED_HOOKS`.
- **S2.** The diagnosis should give the 1.2 to 3.1 range (Q2). Roadmap line 711 and
  `regenerate.py:48` state "about 1.2 red rows" alone. Also add the sentence on why v4 replaces a
  pilot extension.
- **N1.** `pilot-diagnosis.md:223`: the paired MC SE is 0.0025 to 0.0056, not 0.003 to 0.005.
- **N2.** `pilot-diagnosis.md:256`: a row whose true coverage is about 0.931 fails with
  probability about one half. "Below 0.931 fails" overstates it; write "more likely fails than
  passes".
- **N3.** `pilot-diagnosis.md:233`: "the pilot's 400 samples spread more than the law does" reads
  as a finding. It is chance spread (Q2); say so.
- **N4.** `regenerate.py` "about 46 CPU-h": the pilot's `seconds` column sums to 29.9 (in sample)
  + 9.7 (cross-fitted) = 39.6 CPU-h. Either quote that or name what the extra 6 CPU-h were.
- **N5.** `pilot_refusals` accepts a row as diagnosed when its name appears anywhere in
  `pilot-diagnosis.md`, which is a substring test. That is fine today, because the file named no
  row before this section. But a future edit could satisfy it by accident.
- Technical reference line 315 and the roadmap's other edits: accurate. "Wait for idle capacity
  on a local machine" is a scheduling statement that I cannot check.

**Verdict: declare after fixes** (B1 condition as equivalence and one-sided; B2 paired readings
published by code with a witness; B3 renamed and owner-approved or left a defect suspect; S1, S2).
