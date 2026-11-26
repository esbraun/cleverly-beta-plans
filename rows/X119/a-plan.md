# X119 part (a) plan: `weekly-outcomes.ipynb`

Source: `reviews/ex-weekly-outcomes.md` (16 findings, main `d30703e`). Re-checked on cleverly-tmle
main `86e18339` (2026-11-26) by reading the notebook and running probes on its own `result`
(`LogisticRegression`, in-sample LTMLE, seed 3000). The page passes the main-path gate today:
1,976 words of 2,000 (`scripts/render_for_reader_review.py`).

## Findings already closed on main

| finding | closed by | evidence on `86e18339` |
| --- | --- | --- |
| WO-S1 stale version stamp | release re-execution (0.2.8) | `setup` prints `cleverly 0.2.8`; this PR re-executes again anyway |
| WO-S2 wrong replay reason, no F13/F16 links | `54c46317`, `47dc6528` | sensitivity dropdown gives the F13 reason (orders enter the next record), links F13 and F16, names the tracking-loss tilt |
| WO-U2 balance over time, WO-U3 weights figure, WO-U4 cap curve, WO-U9 influence rows | X108 (`db67dade`, `62f82cbd`) | Go deeper lesson "Weights and balance week by week": `balance`, `caps` cells |
| WO-P1 main path over budget | X108 trim (`9e439343`) | 1,976 of 2,000 |

## Changes

1. **WO-U1 + WO-S4: each plan's own curve.** New Go deeper lesson "Each plan's weekly order share"
   (cells `means-heading`, `means`, `means-reading`), placed directly after `method-evidence`, so it
   is the first lesson after the evidence table and reads next to the estimate. `means` fits
   `RegimeMean(plans)` with the page's `ltmle`, prints the nine shares with interval and truth (the
   truth keys `ey_regimen[...]` exist in `truth`), and draws `means_result.plot(...)` with the truth
   overlay. Probe values: `never` 0.513, 0.521, 0.552; `always` 0.681, 0.632, 0.628; `win_back`
   0.611, 0.606, 0.598; all `supported`. `never` at week 3 (0.520 to 0.583) misses its true 0.516;
   the other eight cover. Reading (three to four sentences): each effect on the main path is the gap
   between a plan's curve and `never`'s; the never-curve's week-3 miss is the same draw's miss that
   win-back's week-3 contrast shows. Before the reading calls that miss chance, a seed sweep of this
   fit: new probe `reviews/notebook-review/probes/weekly-outcomes/means_sweep.py` (seeds 3000 to
   3399, the page's in-sample LTMLE `RegimeMean`, coverage, mean bias and SE ratio of the nine rows,
   `means_sweep.csv` and `means_sweep.log`; separate files so the committed `sweep.*` stay as they
   ran). The reading uses "chance" only if every row covers near 0.95; otherwise it names the bias.
   The callback pins the nine rounded shares, the one miss, the figure title, and the sweep numbers
   the reading quotes (`UNPRINTED_DECIMALS` plus an assertion against `means_sweep.log`).
   This makes `longitudinal-tmle.md:541` ("fits this curve for a weekly order") true; its sentence
   stays.
2. **WO-S3: the LTMLE conservative-interval claim.** The `ltmle-reading` dropdown says the interval
   "stays valid ... and can be conservative" with both mechanisms estimated and cites the SDR
   anchor. The reference states that only for SDR (`longitudinal-tmle.md:2986`) and, for LTMLE, with
   the treatment declared and only censoring estimated (`:1815`). No LTMLE passage states it for both
   estimated, and the source cannot be read first-hand here. So limit the sentence to what the
   reference states for LTMLE (the estimate stays on target if either the outcome models or the offer
   and tracking models are right, Theorem 2 of van der Laan and Gruber 2012, cited at `:1808`) and
   let the page's 400-draw sweep (already in the dropdown) carry the interval. Link
   `longitudinal-tmle.md#repeated-outcomes`.
3. **WO-U7: the last week of the figure.** `plotting.notes(ltmle_fig)` still says "At the last one
   the interval is drawn as a bar and the band as brackets". The reading says the shading widens
   toward week 3. Add "at week 3 the interval is a bar and the band a pair of brackets" and trim the
   same number of main-path words elsewhere in `ltmle-reading` so the page stays under 2,000.
4. **WO-U6: IPSI is not a TMLE.** One sentence in the `ipsi-reading` Details dropdown: `IPSIMethod`
   is a one-step estimator, which adds a correction to the model-based estimate instead of a
   targeting step; the TMLE route to a softer policy is a risk-ratio tilt of the offer
   (`RiskRatioTilt`, fitted by LTMLE or SDR), a different quantity, whose rows read `experimental`
   (probe: 0.0273, 0.0148, 0.0140, all `experimental`). Link
   `longitudinal-tmle.md#ipsi-on-a-repeated-outcome`. No code cell, since an `experimental` row does
   not earn a comparison.
5. **WO-U8: the cross-fitting comment.** The `ltmle` comment advises `CrossFitting(n_folds=5)` for
   flexible learners. Keep the advice (it is the general condition for flexible learners, stated in
   `cross-fitting.ipynb` and the user guide) and add "`cross-fitting.ipynb` shows why". No booster fit.
6. **WO-P2: refused checks in the refutation reading.** One sentence in `refutation-reading` (a Go
   deeper lesson, so no budget cost): the checks on generated outcomes with a known effect need a
   continuous outcome for now ([X82](../roadmap.md#x82-...)), and the test on an order before the
   campaign needs one control value per week, while `order_0` is one value per customer. Both
   refusals re-run on main (`CapabilityError`, messages quoted in the probe log). The callback pins
   both refusal messages by their stable phrases.
7. **Interventions, other thread's item.** `interventions.ipynb` cell `refute-regimes-reading`
   points readers at `reviews/x86d/` and `reviews/x86d-bounded/` "in the project's plans
   repository", which is private and no longer holds them. Remove both paths and say the runs were
   made when the page was reviewed. The numbers stay (they are words, not decimals, except the band
   ends -0.2 and 0.2, which are the band's definition); the callback's two `UNPRINTED_DECIMALS`
   reasons drop the path too. Re-execution is not needed for a markdown-only edit.

## Declined

- **WO-S5 the datasets page.** "Seven names serve the weekly-outcomes tutorial" says the names are
  provided for that tutorial's program, the same wording as the offers, pricing and
  model-based-over-time paragraphs of `docs/api/datasets.md`; it does not say the page imports each.
  Not a defect.

- **WO-U5 more odds tilts.** `weekly_orders_truth()` holds only `natural course` and `odds x2`, so
  more tilts print without truth, and the main-path `ipsi` cell has no word room. The page's
  decision is one nudge; the technical reference states the multi-tilt dose-response. Not a defect.

## Checks

`ruff format` and `ruff check` on the notebook; `scripts/execute_notebook.py` on weekly-outcomes;
`pytest tests/unit/test_documentation_runtime.py -k "weekly-outcomes or interventions"`,
`tests/unit/test_documentation_links.py -k "weekly or interventions"`, the narration and reader-gate
tests for both pages; `python -m tests.prose` and `--update`; `python -m tests.docs_impact`;
`nox -s docs`. Slow tier: `pytest -q tests/unit/test_documentation_runtime.py -k weekly-outcomes -m
slow` (the `refute` refit cell's output must still match after re-execution). The new means sweep
takes about 10 minutes on 4 cores; it is a review probe like `sweep.py`, not a registered study.

## Rev 2: remediation of `a-plan-review.md` (amend then implement; 0 blocker, 4 major, 5 minor, 5 nit)

All findings accepted. Changes to the plan above:

1. (major 1) Interventions: option (b). Cut the repeated-draw outcomes from the
   `refute-regimes-reading` dropdown (400 refits, which test passes or fails the band, the half and
   fifth of a standard error, the fractional-logit follow-up), since no committed source holds them.
   Keep the method sentences (the point-treatment page shows the test; the nudge's test redraws the
   offers because its truth reads the true offer chances; the raise has none because a continuous
   intensity cannot be redrawn). The ±0.2 band leaves the prose with the claims; drop its two
   `UNPRINTED_DECIMALS` entries if no decimal remains. The PR body lists the dropped claims and why.
2. (major 2, minor 7) WO-U6 sentence in the page's own words, no "targeting": `IPSIMethod` is not a
   TMLE; it adds a weighted average of the models' errors to the model-based estimate in one pass
   (a one-step estimator) instead of LTMLE's correction step. The TMLE route is a risk-ratio tilt
   (`RiskRatioTilt`, LTMLE or SDR), a different quantity that, unlike doubling the odds, needs every
   customer to have some chance of a code; its rows read `experimental` on this fit. Link
   `longitudinal-tmle.md#incremental-interventions-over-time`.
3. (major 3) Decision rule for the means sweep: call the never week-3 miss chance if the
   `ey_regimen[never @ t=3]` row's mean bias is within 2 MC SE of zero and its coverage's 95% Monte
   Carlo interval holds 0.95; report the other rows as a range; name a row only if its coverage is
   below 0.92 or its bias beyond 3 MC SE; record joint week-3 misses. Disclosure: the sweep
   (`means_sweep.py 3000 400 2`, 480 s) ran before this rule was written into the plan; the
   reviewer set the rule from a 100-draw pilot only. Result: never week 3 coverage 0.953 (381 of
   400), bias -0.0001 (MC se 0.0008); all nine rows 0.940 to 0.970 (376 to 388 of 400), biases
   within 1 MC SE except none beyond 3; joint misses 9 of 400. The rule passes; the reading may call
   it chance.
4. (major 4) Callback pins: `means_sweep.csv` first row equals `means_result` to 1e-9, log header
   and seeds; `ey(plan) - ey(never) == ate(plan)` to 1e-12 for the six rows; integer counts built
   from the CSV and matched in the prose; the `means` cell prints the week-3 errors itself, so the
   reading quotes only its own cell; every row `supported`; exactly one miss (`never @ t=3`);
   `REFIT_CELLS` unchanged; the figure notes.
5. (minor 5) The reading treats the week-3 misses as one error in this sample (never's share too
   high shows in both week-3 contrasts) and names `means_sweep.py`.
6. (minor 6) WO-S3: "The technical reference states this interval result for SDR, and for LTMLE only
   when the offer chances are known, so for this fit the page's simulation checks the interval:"
   then the existing 400-draw sentence. Anchor `longitudinal-tmle.md#repeated-outcomes`.
7. (minor 8) Callback: assert the F13 reason phrase and the F13/F16 anchors in `sensitivity-reading`.
8. (minor 9) The means reading keeps off the band, or says it is experimental and the week-3 bar.
9. (nits) WO-S5 declined (done above). The probe path is cleverly-tmle
   `reviews/notebook-review/probes/weekly-outcomes/`. Run
   `test_the_derived_refit_cells_are_the_reviewed_ones` by name and `tests.prose` on both pages;
   re-execute from a committed tree. List `user-guide/longitudinal.md:839` and
   `longitudinal-tmle.md:541` as now-true in the docs-impact body. WO-U5 decline leads with the
   page's one-nudge question and the checks rule ("Which checks a page runs").

## Implementation review (`a-impl-review.md`: fix then merge; 0/1/5/5)

All findings fixed on the branch before the PR: refusal pins for the two refused checks (major 1);
SDR and LTMLE interval sentence now links `#sdr-on-a-repeated-outcome` and `#known-node-mechanisms`
and keeps the "no weight at the cap" condition (2); the pre-campaign control sentence gives the
code's reason (3); the interventions dropdown names the SE and interval bands and says the raise
runs only the version that keeps its intensities (4); the risk-ratio tilt is defined in plain words
and its sentence pinned (5); the row-naming rule and "Eight of the nine" asserted (6); nits 7 to 11
applied. PR cleverly-tmle #816.
