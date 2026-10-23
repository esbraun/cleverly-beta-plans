# Accuracy review, round 3: msm-projections.ipynb (4b27823)

## Verdict: APPROVE WITH CHANGES

One major finding. The new closing sentence of sensitivity-reading turns a sufficient condition into a necessary one ("only a factor weaker than 0.394 on both sides is sure…"). The page's own 0.18 sentence, three lines earlier, contradicts it. The blame is partly mine: my round 2 suggested wording ("only a missing factor weaker than 0.394 on both sides is surely harmless") had the same flaw. Everything else is minor.

I checked every number in the changed prose against stored output, and all of them match:
- 0.644 = 0.6399 − (−0.0038)
- 0.206 = (1.4642 − 0.6399)/4
- 0.269 → 0.148
- rho −0.34 and −0.44
- 0.57, 0.394, 0.204, 0.18
- 94%, from 3762/4000 in `sweep.log`

The suggested fix to finding 1 costs about +3 words, which brings the main path from 1,994 to about 1,997.

## Key decision: approve with amendments

- **Q7 is approved as written.** It now cites failure-mode (output) and estimate-arms (output), and it accepts the estimated gains as a second route. failure-reading now narrates those gains, so the second route is on the main path.
- **Q6 and Q2/Q4 need these amendments:**
  - "Not the gain from one extra contact" is now only in At a glance. 4b27823 cut it from both failure-reading ("It describes no single extra contact") and interpret ("The slope is not the gain from one more contact"). Change Q6's cells for this item to "title" only, or restore the clause (finding 3).
  - Q2 and Q4 are still correct.
- **Stale ledger rows:**
  - plan "slope … not the effect of one more contact | kept: failure-reading, title, interpret": now only title.
  - failure-reading "read slope as best linear summary, not effect of one more contact; nothing about ten contacts | kept": now "between one and six contacts", and the per-contact clause is dropped from this cell.
  - interpret row: "per-contact" is no longer in interpret, and "With a real score, the slope is in that score's units" was dropped. The ledger does not record either change.
  - data-reading "true means 0 (-0.0000), 0.60, 1.44 … | kept": the prose no longer states the three true means. They are printed in output and used in association-reading. Change the fate to "simplified".
  - sensitivity-reading "RVs … | kept (0.394, 0.367, 0.204)": 0.367 is no longer in the prose, only in output. Update this row, unless finding 1's fix restores 0.367.
- **Round 2's stale rows are fixed:** in-sample (row 71), the death condition (row 63), the refute rows moved under Go deeper, and "score-side-maximal" (row 142).

## Round 2 status

| # | status |
| --- | --- |
| 1 ("safe only if no missing factor rivals…") | **Replaced, but the new sentence is wrong in a new way.** It now has "in the worst case" and the 0.394 threshold, but "only" makes the condition necessary, which is false (finding 1). |
| 2 (aligned-rho claim) | **Fixed.** "Lined up as discharge risk and age are (`rho` -0.34 and -0.44)" is now a conditional, and it names only the two measured alignments, not support need's sign fallback. |
| 3 ("reaches 0") | **Fixed** ("reaches 0 on the weight side"). |
| 4 (in-sample condition) | **Fixed** ("safe for simple regressions like these because they barely overfit"). This is an acceptable plain version of the limited-complexity (finite-dimensional, parametric) condition for in-sample TMLE. |
| 5 (overlap "for `high`") | **Fixed** ("flagged thin overlap, thinnest for `high`"). |
| 6 (surface "their scores") | **Fixed** ("subtracts a multiple of the hidden variable from every score", which matches simulated_confounding.py:845). |
| 7 (`truth.py` path) | **Fixed** (full path). |
| 8 (contrast adequacy) | **Fixed** ("an interval … that excludes zero shows that the line does not fit; with more than three schedules, test each one"). One nit: with more levels, separate tests multiply the error rate. This is not blocking, because the code comment already says to pick another row. |
| 9 (callback comments, rho witness) | **Fixed.** No "Step N" comments remain (only the variable name `step7_miss`). `abs(record.rho) < 0.9` together with `worst.lower < 0 < aligned.lower` is a real witness. The assessment check now collapses whitespace across split streams. |

## Specific checks you asked for

- **0.394 or 0.367?** `robustness_value` returns `rv`, where the bias-adjusted point estimate reaches 0, and `rva`, where the one-sided 95% limit does (omitted_variable.py:3149-3152, 2579-2640).
  - The page's "range of slopes" is the point range: [−0.342, 0.880] is 0.269 ± 0.611.
  - So 0.394 is the right number for "the slope above zero" in that sense.
  - The board quotes an interval, though, and the same paragraph's 0.18 is a lower-limit quantity. The correct threshold for the interval is 0.367.
  - My recommendation is to name both (finding 1).
- **"0.18 … if it explained all the remaining score variation".** This is correct under worst-case alignment: `omitted_variable_bounds` defaults to `rho=1.0`, and `ci_lower` is the lower one-sided 95% limit (:2507-2510). It is also correctly placed under "With a `rho` of size 1". The wording "the lower limit" is ambiguous, though (finding 2).
- **"Lined up as … the range stays above zero".** Correct. The bound uses |rho| (:2325-2327, 2599), and the stored aligned ranges are [0.063, 0.474] and [0.109, 0.428].
- **"Dropping discharge risk moves the slope from 0.269 to 0.148, so it is a strong confounder".** Correct. `psi_short` is a full refit without the covariate (:3085-3126). A shift of 0.121 is about 14 SE, and its benchmark strengths are cf_y 1.000 (capped) and cf_d 0.570.
- **Estimated gains (0.644, 0.206).** Both are correct and printed. For the wording "for each later contact", see finding 4.
- **trend-reading.** "None of the library's registered simulation studies covers this setup; the nearest, T18, uses a two-level treatment" matches the support sentence ("Nearest row: T18 (point-msm), differing on treatment"). "A separate simulation for this page, on 4,000 data sets … 94%" matches `sweep.log` slope_cover 3762/4000 = 0.9405 (Wilson 0.9327 to 0.9474), which is the ordinary interval. "Contact counts differ" correctly renders the invertible-Gram condition.
- **"No good or bad direction".** Acceptable. The page overrides the program protocol's outcome ("as a share of the maximum score") with "synthetic units, with no documented range". The protocol cell already says "the score has no worst value", and the generator gives no direction.
- **At a glance, sensitivity-heading and interpret** are accurate as written, apart from findings 1 and 3. sensitivity-heading's "The alignment, `rho`, runs from -1 to 1, and the worst case has a size of 1" matches the |rho| code. At a glance's "in the worst case a missing factor as strong as … could erase the trend" matches both worst ranges crossing zero.

## Findings

**1. Major. Cell: sensitivity-reading.**
- Quote: "So in the worst case only a factor weaker than 0.394 on both sides is sure to leave the slope above zero, and program staff must judge…"
- Problem: Being below 0.394 on both sides is sufficient, not necessary. "Only … is sure" says that every other confounder might erase the trend, and that is false. The bias bound is |rho|·S·√(cf_y·cf_d/(1−cf_d)), which is small whenever either strength is small.
- Evidence:
  - The page's own previous paragraph says that at cf_y = 1 it takes cf_d = 0.18 to pull even the lower limit to zero. So cf_y = 1 with cf_d = 0.10 leaves both the slope and its lower limit above zero, although cf_y is far above 0.394.
  - A factor with cf_d = 0 is harmless at any cf_y. The support-need row shows this: range [0.269, 0.269].
  - Separately, 0.394 guards the point estimate, not the interval (0.367).
- Fix: drop "only" and state the guarantee directly, for example: "So in the worst case a factor weaker than 0.394 on both sides cannot pull the slope to zero (0.367 for its lower 95% limit), and program staff must judge whether one as strong as discharge risk or age is missing." That is about +3 words.

**2. Minor. Cell: sensitivity-reading.**
- Quote: "one at only 0.18 on the weight side would pull the lower limit to zero"
- Problem: "The lower limit" is not defined on the main path, because 0.367 was cut from the prose. Right after "a range of slopes that reaches below zero", a reader takes it to mean the lower end of that range. That end reaches zero at cf_d ≈ 0.204 when cf_y = 1, not 0.18. The 0.18 is the lower one-sided 95% limit (the bisection uses `.ci_lower`).
- Fix: "would pull the lower 95% limit to zero". If finding 1's wording is adopted, the term is defined there.

**3. Minor. Cells: interpret, failure-reading.**
- Quote: interpret now reads "…beside it. The slope says nothing beyond six contacts." Before 4b27823 it also said "The slope is not the gain from one more contact". failure-reading lost "It describes no single extra contact".
- Problem: The page's main caveat, the misreading Q7 tests, now appears only in At a glance. It is still on the main path, so no condition is lost, and cutting the triple repetition (persona T4) was legitimate. But "What the analysis tells the board" is the paragraph a reader copies into a report, and it no longer warns against the per-contact reading. interpret's "rises by about 0.27 … per assigned contact" is accurate as a line description.
- Fix (optional): add a short clause to interpret, for example "…beside it, since 0.27 is not the gain from any one contact." Otherwise, update the key and ledger as above.

**4. Minor. Cell: failure-reading.**
- Quote: "0.644 from `low` to `medium`, then 0.206 for each later contact."
- Problem: 0.206 is the average gain over the four contacts from `medium` to `high`. The data have no schedules with 3 to 5 contacts, so nothing shows each later contact adding 0.206. At a glance's "far more than each later one" has the same small overreach, but it is only a comparison, so it is acceptable.
- Fix: "then 0.206 per contact, on average, from `medium` to `high`" (about +3 words; or drop "each").

**5. Minor (rendering, not a claim). Cells: assessment, sensitivity.**
- Quote: the stored stdout is split into separate outputs. In assessment, "checks that need attention:" and " ('support',)" are two separate blocks. In sensitivity, the output is split into three.
- Problem: If myst-nb does not merge streams (`docs/conf.py` has no `nb_merge_streams`), the rendered page shows a dangling "checks that need attention:" box with the answer in the next box. The callback was changed to tolerate the split.
- Fix: re-execute so that each cell has one stream, or set `nb_merge_streams = True`.

**6. Nit. Cell: sensitivity (output).**
- Quote: "range at its own rho -1.00 [0.269, 0.269]" (support need)
- Problem: The heading says that "the worst case has a size of 1", so a reader may take support need's −1.00 for a worst-case alignment. It is the `sign(delta)` fallback (:3115-3116). It is harmless here because cf_d = 0, and the prose rightly names only risk and age.
- Fix: none needed. Optionally, leave support need out of the aligned-range line.

## Files referenced
- /home/user/cleverly-tmle/docs/examples/msm-projections.ipynb
- /home/user/cleverly-tmle/src/cleverly/sensitivity/omitted_variable.py (lines 2325-2327, 2381-2390, 2507-2510, 2579-2640, 3085-3126, 3136-3236)
- /home/user/cleverly-tmle/reviews/notebook-review/probes/msm-projections-final/sweep.log
- /home/user/cleverly-tmle/tests/unit/tutorial_semantics/msm_projections.py
- /home/user/cleverly-beta-plans/reviews/x88/msm-projections/key.md
