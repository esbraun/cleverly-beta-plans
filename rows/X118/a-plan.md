# X118 part (a) plan: `point-treatment-tmle.ipynb`

Source: `reviews/ex-point-treatment-tmle.md` (21 findings, main `d30703e`), plus the scope's EC-25,
EC-36 and EC-37 (`rows/X122/reviews/ex-coverage.md`). Re-checked on cleverly-tmle main `ffb02ba2`
(2026-11-26) by reading the notebook, its stored timestamps, and probes on its own `result`.
Main path today: 1,973 of 2,000 words.

## Closed on main already

| finding | evidence |
| --- | --- |
| PT-S1 stale outputs and the two prose quotes | re-executed on 0.2.8 (`9d351ce6`); prose reads 0.1098 and -0.0044 |
| PT-S3 main path over budget | 1,973 of 2,000 (`9e439343`) |
| PT-S5 note [1] unexplained | the `estimate-reading` dropdown now reads note [1] and links "Reading a summary"; only the study link is left (item 6) |

## Changes

1. **PT-S2 benchmark all four characteristics.** `sensitivity` benchmarks `discharge_risk` and
   `medication_burden` only, so "more than three times that of any recorded characteristic" cannot
   be checked on the page (true margin 3.1 against `prior_utilization`, review probe). Benchmark all
   four in a loop, print each `cf_d` (and `cf_y`), keep the two bounds the reading quotes, and plot
   all four on the contour. Reading: "about three times that of the strongest recorded
   characteristic, `prior_utilization`"; At a glance and `interpret` keep their wording, which stays
   true. Callback: the existing `3 * max < tipping < 4 * max` moves from the slow tier to whatever
   tier holds `sensitivity` (it is a refit cell, so `check_refits`), now on printed values.
2. **PT-S4 refit budget.** Stored refit cells sum to 384 s (refutation 207, generated outcomes 122,
   simulated confounding 49, sensitivity 6) against the 5-minute rule. Cut: `generated-outcomes` to
   10 draws ("a small R", the smallest `refute` accepts), about -61 s; the simulated-confounding grid
   to treatment (0, 0.2, 0.4) by outcome (0, 1, 2), 9 cells instead of 16, about -21 s. The prose
   quotes only values on the kept points except 0.0215 at 0.4 (kept) and the induced association
   range (re-read). Measure the new total with `execute_notebook.py` and report it. Fix
   `example-notebooks.md:250` ("about 11 seconds") to the measured non-refit span.
   `marginal_bounds` in `REFIT_CALLS` is shared infrastructure: report only, as the review says.
3. **PT-S6 + PT-U1: re-run the page's sweep on the shipped interval, and add the conditional
   effects.** The committed `sweep.csv` intervals are plain Wald (`psi ± 1.96 se`), while the page
   prints the skew-widened t. Extend `reviews/notebook-review/probes/point-treatment-tmle-final/sweep.py`
   with `ATT()`, `ATC()` and `CounterfactualMean()` on each draw's `flexible` fit (estimate, CI,
   covers) and re-run all 200 draws (seeds 6000 to 6199, 4 workers, about 25 min); then re-run
   `summarize.py` with lines for the new rows. Every number the page quotes from `summary.log` is
   re-read from the new log and the callback's `_assert_committed_numbers` follows it. Decision
   rule for the conditional-effects reading, fixed now: a row's miss on the page draw may be called
   chance only if that row's 200-draw coverage has a Monte Carlo interval holding 0.95 and its mean
   bias is within 2 MC SE of zero; otherwise the reading names the bias.
4. **PT-U1 + PT-S7: "Who gains" lesson under Go deeper** (cells `who-gains-heading`, `who-gains`,
   `who-gains-reading`, after `go-deeper`'s generated-outcomes lesson). One `identify` and
   `estimate` each for `ATT()`, `ATC()` and `CounterfactualMean()` with `flexible`, printed against
   the truths; a three-to-five sentence reading: the effect among offered patients is larger, as
   `data-reading` says, and the probability caps differ for ATT and ATC (0.025). This makes
   `technical-reference/point-treatment-tmle.md:31` true, and `example-notebooks.md:372` changes to
   "point-treatment-tmle (ATT, ATC), twins-causal-inference (ATT)".
5. **EC-36, EC-37, EC-25, PT-U8: "Keep the fit and see what else runs" lesson under Go deeper**
   (cells `keep-heading`, `keep`, `keep-reading`): `effect.available_methods()` (the four methods
   that fit, with the reason line for the rest), `result.save()` and `cleverly.load()` in a
   `TemporaryDirectory` with the equal estimate printed, `result.sensitivity.run_all()` (its
   completed and deferred rows, which say what needs an explicit argument), and
   `result.diagnostics.influence()` (`kish`, the count of equally weighted patients behind the
   estimate). Reading names `VersionMismatchWarning` as the only cross-version promise. All four run
   in under 1 s (probe). PT-U9 (why TMLE and where the other three methods appear) goes in this
   reading, not on the main path, so the budget holds.
6. **PT-U4, PT-P2, PT-S5 link: `method-evidence`.** Add the stacked study's four
   `double_robustness` cells (positive cells pass, the both-wrong control's bias falls outside the
   margin, on another bounded nonlinear law) as the registered evidence for the failure-mode lesson,
   with one link from the failure-mode dropdown saying its n and learners differ from the page's;
   link `asymmetric-wald-intervals` for the interval; add the sentence that the page's own probes
   check its readings and are not a simulation study that validates the method. No study numbers
   copied.
7. **PT-P1 score check.** Print the score equations as pass or fail and "ratio to threshold below
   0.01" (the raw ratio is ~1e-9, machine noise, so it is not printed). Keep the reading sentence.
8. **PT-U3, PT-U11 comments.** In `refutation`: `result.diagnostics.planned_refits(...)` counts the
   refits before a long run, and `checkpoint=` resumes one. In `estimate`: `CrossFitting(n_folds=5,
   repeats=3)` averages over splits; `cross-fitting.ipynb` shows it. Comments only.
9. **PT-P3 where-next.** Add `plots.ipynb` (the figures of these checks), `conditional-effects.ipynb`,
   `randomized-pilot.ipynb`, and `../technical-reference/point-treatment-tmle.md`; drop the
   ATT-and-save sentence that items 4 and 5 make redundant.

## Declined

- **PT-U2 `dummy_outcome`.** `placebo` already checks a known zero, and the refit budget is the
  binding limit (item 2).
- **PT-U5 balance, PT-U7 calibration and influence figures.** `plots.ipynb` draws them on a fit of
  this law; item 9 links it. The page's own checks already print the slope and the effective sizes.
- **PT-U6 forest figure of the failure mode.** The printed table carries the lesson, and the
  figure's reading would need main-path words the budget does not have.
- **PT-U10 `assess().summary()`.** `run_all()` in item 5 gives the same "what else runs" view for
  the sensitivity checks; one pointer is enough.

## Checks

`ruff format`/`check`; `scripts/execute_notebook.py` from a committed tree; fast tier
`pytest tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k
point-treatment`, `test_the_derived_refit_cells_are_the_reviewed_ones` by name, the narration and
reader-gate tests; slow tier `-k point-treatment-tmle -m slow`; `python -m tests.prose`
and `--update`; `python -m tests.docs_impact`; `sphinx-build -W`. The sweep re-run is a review probe
in cleverly-tmle `reviews/notebook-review/probes/point-treatment-tmle-final/`, not a registered study.

## Rev 2: remediation of `a-plan-review.md` (amend then implement; 0 blocker, 4 major, 7 minor, 3 nit)

All findings accepted. Changes to the plan above:

1. (major 1) Refit budget. The grid becomes treatment (0, 0.4) by outcome (0, 1, 2); every quoted
   value is byte-identical on the kept cells (review `r6.py`), so the callback asserts the kept
   values unchanged. Target: refit total 285 s or less on the stamp run of `execute_notebook.py`.
   Fallback in order: (i) drop `benchmark_covariates` from `simulated_confounding` (2 refits, the
   calibration sentence goes); (ii) if still over, report the rule conflict to the coordinator (the
   default-`R` refutation alone is 207 s). The PR body reports the measured total.
2. (major 2) No multiplier unless it holds on 90% of draws. The sweep adds the four benchmarks and
   the cell's tipping search per draw. Rule fixed now: "three times" (or any multiplier) only if
   tipping / max benchmark `cf_d` > 3 on at least 180 of 200 draws; otherwise At a glance,
   `sensitivity-reading` and `interpret` quote the printed numbers (tipping strength 0.24 against
   0.077 for `prior_utilization`, the strongest recorded one in this sample).
3. (major 3) Decision rule for a miss, replacing item 3's: a row's miss on the page draw is chance
   only if (a) at least 185 of 200 draws cover (one-sided exact binomial test at 5% against 0.95)
   and (b) |mean bias| <= 0.25 x the row's mean standard error. If (a) fails the reading names the
   under-coverage; if (b) fails it names the bias in standard errors; a statistically significant
   bias below (b)'s threshold goes in the dropdown. Power: P(chance | coverage 0.90) = 0.14, 0.46 at
   0.92, adequate for "near nominal" only.
4. (major 4) `kish` moves to "Who gains" (option b): the ATC interval's `df` column (126) and note
   [1] are explained by the ATC curve resting on few patients (`kish` about 62, relative SD of the
   variance about 0.13). Printed rounded only; `.sparse` and the sparse reading are never printed
   (0.6% above the threshold). The keep lesson drops `influence()`. The `example-notebooks.md:323`
   gloss ("equally weighted patients behind the estimate") is reported to the coordinator, not
   edited here.
5. (minor 5) Keep lesson prints the four methods that fit, and `run_all()` as check and status for
   `completed` and `deferred` rows with the deferred rows' next step; no `not_applicable` rows, no
   default-strength bound numbers.
6. (minor 6) "Who gains" prints a custom table (estimate, interval, truth, cap) and never the
   summaries. Cap wording: ATT and ATC both cap at 0.025 against the ATE's 0.0114. "Larger among
   offered patients" rests on the truths and on the non-overlapping intervals; if the reading
   orders the estimates the sweep's share of draws with ATT > ATC is quoted. The ey[0] miss is read
   by rule 3; ey[1] low too, so the shift cancels in the ATE. New names only (`gains_*`); no rebind
   of `result`, `estimate`, `effect`, and no read of a refit-bound name.
7. (minor 7) Sweep: log commit, `cleverly.__version__`, numpy, pandas, scikit-learn in `sweep.log`;
   record ATC `kish` and `df` per draw; the four benchmarks and tipping point; anchor every callback
   string check to its row label. Everything listed in the review's "what depends on `summary.log`"
   is re-read, including the failure-reading comparison with `plugin.log`'s -0.018.
8. (minor 8) Item 6 wording: "the same study also checks the estimate when one or both models are
   deliberately wrong, and the effects among offered and other patients, on other simulated data
   with parametric models", plus the gap sentence (no study covers ATT or ATC with boosted models).
   No cell names, no results; not placed as evidence for the one-right-model coverage sentence.
   "Who gains" links the same study page. `odds-reading` links
   `method-evidence/marginal-bound-limit-coverage.md`.
9. (minor 9) PT-U5/U7 decline reason: balance of recorded covariates says nothing about the
   missing confounder, and the page already reads the calibration slope and effective sizes, so
   neither figure changes the conclusion. Item 9's `plots.ipynb` link says it draws these checks'
   figures on another simulated dataset.
10. (minor 10) The `3*max` assertion stays in `check_refits` and reads the cell's own records
    instead of refitting. Names `strong`, `benchmark`, `strong_bounds`, `bounds` kept. The three
    two-benchmark sentences (`sensitivity-heading`, `sensitivity-reading`, `interpret`) are
    rewritten; main path re-measured.
11. (minor 11) Checks add `execute_notebook.py --check` after the final execution, `nox -s docs`
    (or `sphinx-build -W` if nox is absent, said in the PR), and `tests.docs_impact` with the body.
12. (nit 12) Score check prints `passed` and the worst ratio as `f"{ratio:.2f}"`; not `one_line`.
13. (nit 13) `example-notebooks.md:371` adds counterfactual means; `estimands.md:132` adds ATT and
    ATC; `:250` gives the measured non-refit span.
14. (nit 14) EC-36: `planned_fits()` joins the keep lesson's comment line; `result.validate()` and
    `replayability` declined (no conclusion on this page changes; the technical reference owns
    them).

## Implementation review (`a-impl-review.md`: fix then merge; 0/0/7/6)

All minors fixed on the branch before the PR: sample qualifiers on the ATT/ATC non-overlap (137 of
200, pinned) and on `prior_utilization` as the strongest weight-side characteristic; the 0.24
crossing sentence split; "about a tenth of the average standard error or less" (ey1 0.102, check
at 0.11); `marginal_bounds` deferred because it refits; non-refit span about 30 s; the bisection
edge counted as `ratio > 1 + 1e-6` (still 194 of 200); Adaptive IPTW reports no interval with an
estimated treatment model. Nits applied except the repeated `import cleverly` (code edit would
need re-execution). Coordinator asked this row to fix the `kish` gloss too: `example-notebooks.md`
and five over-time `caps-reading` cells now say the count is the rows the standard error rests on.
Measured refit total 202 s, non-refit about 30 s. PR cleverly-tmle #831.
