# Review of PR g, commit `29275bdbb` (`claude/x112-g-remaining`)

Scope: `git show 29275bdbb` only (`docs/user-guide/longitudinal.md`, `survival.md`, `estimands.md`).
Line numbers are in the commit's tree.

## Verdict

**Approve.** No blocking findings. Every factual claim checked out by probe against the commit's
`src/`. The non-blocking items below are wording and reader-help improvements; take them in this
PR if convenient, otherwise drop them.

## Checks run

| check | result |
| --- | --- |
| `sphinx-build -W --keep-going -b html docs ... -j 8` | exit 0, no warnings |
| `test_documentation_runtime.py -k "user-guide/longitudinal.md or user-guide/survival.md or user-guide/estimands.md"` | 3 passed (longitudinal 7.1 s, estimands 3.7 s, survival 70.8 s while sphinx ran in parallel; survival's only change is prose) |
| `test_documentation_links.py`, `test_documentation_examples.py` | 5505 passed |
| `pytest tests -k prose` (ledger gate) and `python -m tests.prose` | 35 passed; no unjudged or stale rows for the three pages |
| em dashes in the diff | none |
| added fast-tier runtime | the four plot fences, run unshrunk: bootstrap 0.01 s, influence 0.01 s, curve 0.15 s, repeats 0.01 s |

## Claims probed (all hold)

Probes ran every `longitudinal.md` fence in order, unshrunk, in one namespace
(`/tmp/claude-0/x112g/probe*.py`).

- **Bootstrap plot (`:702-712`).** `bootstrap(result, name="ate_regimen[never vs always]")` draws
  10 histogram bins, a normal density (240-point line), two lines labelled "95% BCa interval" and
  one "Reported estimate". Subtitle: 20 replicates. x-axis "Difference in mean Y". The `name=` is
  needed: without it the plot draws `ey_regimen[always]`, the first key.
- **Influence plot (`:747-756`).** Ranks rows by squared influence; y is "Share of the sum of
  squared influence values"; a reference line "Even spread" on the diagonal. `notes(fig)` says
  "Kish effective count: 40 of 300 rows." for the named key. (The plan's 25 of 300 was the
  default key `ey_regimen[always]`; the commit is right to say 40 with `name=`.)
- **Result keys, N-1 (`:776`, `:817`).** The page's `RegimeContrast` fit `means` reports only the
  three `ate_regimen[always vs never @ t=h]` keys. A `RegimeMean` fit on the same design reports
  the six `ey_regimen[d @ t=h]` keys. `truth` holds both.
- **Curve plot (`:803-813`).** On `means`: one panel with the pointwise interval, a band, a
  "No difference" line; note "The fit estimates only the differences between regimens, so no
  regimen's own curve is drawn." The band is the multiplier band (note). On a `RegimeMean` fit it
  draws both plans (10 lines, legend band + interval).
- **Repeats plot (`:1278-1285`).** Points per repeat, a reported-estimate line, the interval as a
  shaded span; note "each point is the estimate from one fold split".
- **Refutation paragraph (`:1581-1587`).** On the page's first fit: `planned_refits()` and
  `refute()` without `estimand=` raise `CapabilityError ... estimand 'ate' was not requested in
  this fit`. With `estimand="ate_regimen[never vs always]"` (the first fit's real key),
  `planned_refits` shows 20 draws/refits for each of the three default tests (60 refits).
  `sample_limit=300` on a 600-unit fit prints "Units refuted: 300 of 600 (sample)" and adds one
  `sampled_baseline` refit. `checkpoint=RefutationCheckpoint(d)` on `bootstrap_stability`
  (8 draws), interrupted after 3 progress events, resumed on the second call
  (`RefutationProgress(..., resumed=1)`, `resumed=2`, ...). `refutation.md` "Go deeper" holds
  "Count the refits before a long test", "Save the draws as they finish" and "Refute a sample of a
  large fit"; the long-draw tests (`dummy_outcome`, `simulated_outcome`, `plasmode`,
  `bootstrap_stability`, `bootstrap_measurement_error`) are all listed as running on a
  longitudinal fit in validation-methods "Longitudinal refutation".
- **Balance paragraph (`:1589-1592`).** `covariate_balance(result)` from `cleverly.sensitivity`
  on the page's first fit returns a `BalanceOverTime` with confounding, feedback and censoring
  blocks. `assessment.md` heading "Balance when treatment repeats over time" exists and its example
  uses `make_longitudinal` (n=600, seed 0), the same simulator as the first example (n=2000,
  seed 11).
- **Tutorial links.** `weekly-outcomes.ipynb`: three plans (`never`, `always`, `win_back`) for a
  free-shipping code, weekly share ordering, an SDR section ("A second method: sequentially doubly
  robust estimation"), and doubled odds vs the scoring system's current chance (IPSI).
  `model-based-over-time.ipynb`: "Three offers after discharge", the g-formula gives the main
  answer, blip models give each single offer's effect. `separable-effects.ipynb`: a water pill
  with a fluid-clearing part that prevents readmission and a potassium-lowering part that can cause
  a fatal rhythm. `estimands.md:627` anchor resolves (link test).
- **Namespace hygiene.** All three new plot fences call `cleverly.plotting.<fn>` qualified; the
  only bare `curve` binding is the truncation-curve frame at `:1545`, after every plot fence, and
  `overlap` stays bound from `:65`. The influence fence reuses the `import cleverly.plotting` of the
  bootstrap fence three paragraphs earlier in the same section.

## Blocking

None.

## Non-blocking

1. **`:803` the prose name `curve` collides with the method `means.curve(...)`.** The sentence sits
   between `means.curve(scale="mean")` in the fence above and the table row `curve(scale="mean")`
   below, so "pass the fit to `curve`" reads as the method. Replace with:
   "To draw the same rows over time, pass the fit to `cleverly.plotting.curve`:"

2. **`:747` "plot it" refers to "the standard error".** Replace with:
   "To see how few rows carry the standard error, plot the influence values:"

3. **`:710-712` the bootstrap description leaves out the estimate line, and "lopsided" is loose.**
   The figure also draws the reported estimate. BCa moves away from the percentile limits when the
   draws sit off-centre around the estimate (bias correction) or the influence curve is skewed
   (acceleration), which is what "Percentile or BCa" says; a lopsided histogram is a symptom, not
   the mechanism. Suggested:
   "The histogram shows the 20 resampled differences, the curve is a normal density with their mean
   and spread for comparison, and the vertical lines mark the reported estimate and the BCa limits.
   When the draws sit off-centre around the estimate or trail off to one side, the BCa limits move
   away from the percentile limits, as "Percentile or BCa" explains."

4. **Plot notes carry the experimental label, and the page never says so for these plots.** On the
   page's fits, `notes(fig)` says the bootstrap interval is experimental (bootstrap plot) and the
   curve and band are experimental (curve plot). The plot docstrings ask the reader to read
   `notes` before publishing, and `survival.md:102` prints them. One clause would cover it, e.g.
   after `:812`: "`cleverly.plotting.notes(fig)` says which parts of a figure are `experimental`;
   here the curve and its band are." (Optional; the label tables elsewhere on the page already
   say it.)

5. **`:1585-1586` the reader cannot tell which tests "with long draw counts" are, or where
   `RefutationCheckpoint` comes from.** The default three tests do not take a checkpoint, so the
   sentence helps only once a reader adds a generated-outcome or bootstrap test. Suggested:
   "On the tests that run hundreds of draws, such as `dummy_outcome`, `plasmode` and
   `bootstrap_stability`, `checkpoint=RefutationCheckpoint(folder)` from `cleverly.validation`
   saves each draw as it finishes, so a stopped run resumes."

6. **`:1581` "about 20 times by default".** Each of the three default tests refits exactly 20 times
   (60 refits in all on the first fit). Suggested: "Each default test refits the whole analysis 20
   times, so on a long panel a refutation takes time."

7. **`:1587` and `:1590-1591` cite headings in quotes instead of linking them.** Both target
   headings are already anchor-linked from their own pages (`refutation.md:131`
   `#count-the-refits-before-a-long-test`, `assessment.md:302`
   `#balance-when-treatment-repeats-over-time`), so they count as headings meant to stay. Suggested:
   "[Count the refits before a long test](refutation.md#count-the-refits-before-a-long-test),
   [Save the draws as they finish](refutation.md#save-the-draws-as-they-finish) and
   [Refute a sample of a large fit](refutation.md#refute-a-sample-of-a-large-fit) show each one."
   and
   "...call `covariate_balance(result)` from `cleverly.sensitivity`.
   [Balance when treatment repeats over time](assessment.md#balance-when-treatment-repeats-over-time)
   shows it on a fit to data from the same simulator as the first example here."

8. **`:776-777` "or the difference between plans, as this example does" attaches loosely.**
   Suggested: "A `RegimeMean` fit reports each plan's mean outcome at every horizon, and a
   `RegimeContrast` fit, as here, reports the difference between plans."

9. **`:1162` the IPSI tutorial pointer follows the `RiskRatioTilt` paragraph.** A reader may take
   it as a risk-ratio example; the tutorial fits Kennedy's odds tilt. Either move the sentence to
   the end of the paragraph after the IPSI fence (`:1133-1137`), or write: "The
   [weekly orders tutorial](../examples/weekly-outcomes.ipynb) fits the odds tilt, doubling each
   customer's odds of a free-shipping code over three weeks."

10. **`:756` the narrated "40 of 300" is not test-gated.** It is right today, but no assertion
    ties it to the fence, so a library rounding change could move it silently. Acceptable for a
    reader page; drop the number ("gives the Kish count, the effective number of rows") if you
    want it drift-proof.

11. **`survival.md:662-664`** "raises the risk of death" is true of the simulated clinic only.
    Optional: "...a simulated water pill whose fluid-clearing part...".
