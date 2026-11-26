# Review of the X118 part (a) plan: `point-treatment-tmle.ipynb`

Reviewed: `rows/X118/a-plan.md` against cleverly-tmle branch `x118a` at `3f6dea23`. That commit
differs from the plan's `ffb02ba2` only in `schedules-and-intensity` and two link texts
(`git diff --stat ffb02ba2 HEAD`). The notebook and its callback are the same. All probes ran with
`/tmp/claude-0/x118/probe.py`, and the scripts are in `/tmp/claude-0/x118/review/`.

## Verdict: amend, then implement

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 4 |
| minor | 7 |
| nit | 3 |

The plan covers all 21 findings and EC-25, EC-36 and EC-37, and the three items it calls closed are
closed. The design is sound in outline. Four things must change before work starts:

- The refit cut as planned lands just above the 5-minute rule.
- The "three times" wording it keeps fails the 90%-of-draws rule.
- The decision rule for calling a miss chance treats over-coverage as a failure, and its bias test
  measures statistical significance rather than practical size.
- The planned gloss on `kish` is wrong, and on this fit it prints 212 of 3,000.

## Closed on main: confirmed

| item | check | result |
| --- | --- | --- |
| PT-S1 | stamp `recorded` block; `grep -c "0.1099\|-0.0032"` on the notebook | `cleverly_version 0.2.8`, commit `12d2f15a`, `cleverly_worktree_clean true`; 0 matches; prose reads 0.1098 and -0.0044; callback `:254` reads -0.0044 |
| PT-S3 | `scripts/render_for_reader_review.py docs/examples/point-treatment-tmle.ipynb --output …/render` | `PASS; 1973 main-path words of 2000` (exit 0) |
| PT-S5 | `estimate-reading` dropdown (`pt.txt:357`) | explains note [1] and links "Reading a summary". Only the study link is left (item 6) |

Commits `9d351ce6` ("Re-execute the offline example notebooks on 0.2.8") and `9e439343` ("Trim 17
example notebooks to the main-path budget") exist. The cited lines `example-notebooks.md:250`
("about 11 seconds") and `:372` ("No tutorial fits `ATC`") are correct, and
`technical-reference/point-treatment-tmle.md:31` still says the tutorial "demonstrates the
conditional-population effects".

## Findings

### 1. Major: the planned refit cut leaves the page at about 305 s, over the 300 s rule

Stored cell timestamps (a script over `metadata.execution`; output below):

```
refutation 206.9   sensitivity 5.7   generated-outcomes 121.6   simulated-confounding 49.1
refit total 383.3   non-refit 26.0
```

The arithmetic for the plan's cut:

- `generated-outcomes` costs 121.6 / 40 draws = 3.04 s a draw, so 10 draws save 60.8 s.
- The 16-cell grid costs about 3 s a cell. The 3×3 grid saves about 21 s, as the plan says.
- Item 1 adds two benchmarks. Each took 1.6 to 1.8 s here (`r6.py`: `prior_utilization … 1.8s`,
  `age … 1.6s`), and this machine runs about 1.8 times as fast as the stamp machine, so they add
  about 5 s on the stamp machine.

Net: 383.3 − 60.8 − 21 + 5 ≈ **306 s**. The plan says "measure and report" but sets no target and
no fallback. The two measurements of the same cells also differ by 14% (337 s in the review, 383 s
in the stamp), so a run that lands at 299 s on one machine is not safely under the rule.

The 10-draw cut itself is sound. `_MINIMUM_BAND_DRAWS = 10` (`validation/refute.py:214`) is the
floor that `refute` accepts, the checks table calls for "a small `R`" (`example-notebooks.md:321`),
and the claims hold: both bias intervals widen (t on 9 df) and still contain 0, since the 400-draw
bias is 0.0879. Readings and callback move from 20 to 10 (`check_refits` `:207`
`test.n_replicates == 20`).

**Better cut for the grid.** Use treatment (0, 0.4) by outcome (0, 1, 2). The `simulated-confounding-reading` quotes only
0.1666, 0.1088 (outcome 2), 0.0215 (treatment 0.4), 0.0578, the induced range 0.0146 to 0.0412
(treatment 0 and 0.4), and the calibration rows. A smaller grid does not move any of them
(`r6.py`):

```
((0.0, 0.2, 0.4), (0.0, 1.0, 2.0)) 16.3s   …(0.0,2.0) 0.1088 … (0.4,0.0) 0.0215 0.0412 … discharge_risk treatment 0.3753
((0.0, 0.4), (0.0, 1.0, 2.0)) 10.0s        …(0.0,2.0) 0.1088 … (0.4,0.0) 0.0215 0.0412 … discharge_risk treatment 0.3753
```

So the "re-read" in item 2 becomes a check that the kept values are byte-identical. The callback's
`_check_surface` monotone and `max(treatment) >= 0.3753` assertions hold on two rows.

**Fix.** Take the 2×3 grid, which brings the total to about 296 s. Set a target of 285 s or less,
measured on the stamp run of `execute_notebook.py`. Fix the fallback now, in this order:

1. Drop `benchmark_covariates` from `simulated_confounding`, which saves 2 refits (about 5 s). The
   calibration claim moves to the claim ledger: the reading already says its scales do not match
   the grid's.
2. If the page is still over, report to the orchestrator that the rule conflicts with the page.
   The default-`R` refutation that `example-notebooks.md:320` requires costs 207 s, 69% of the
   budget, before any other refit.

### 2. Major: "more than three times" and "about three times" fail the 90%-of-draws rule

`example-notebooks.md:274` says a relation that holds on fewer than 90% of swept draws must be
qualified, or the numbers quoted without a multiplier "such as 'about three times'". Item 1 writes
"about three times that of the strongest recorded characteristic". It also keeps At a glance
("more than three times as much as any recorded characteristic") and `interpret` ("far more than
either benchmarked characteristic"), calling them true. They are true on the page draw (0.2392 /
0.0766 = 3.12; `r6.py`: `prior_utilization 0.2973 0.0766`).

The committed sweep has only two of the four benchmarks and no tipping strength. An approximate
tipping point can still be computed per draw: psi − 1.645·se = S·sqrt(c/(1−c)), with S = 0.27859·
sqrt(nu2/4.4183) scaled from the shown draw. That approximation gives 0.2423 on the page draw,
against the printed 0.24. The command was run over `sweep.csv`:

```
approx tipping 5/50/95% [0.207, 0.232, 0.257]
share draws with tipping <= 3*max(two benchmarked cf_d): 0.425 85
ratio tip/max 5/50/95%: [1.37, 2.51, 3.18]
```

With only `discharge_risk` and `medication_burden` counted, the ratio is 3 or less on about 85 of
200 draws, and adding the other two covariates can only raise that count. The relation is far
below 90%.

**Fix.** The sweep re-run (item 3) is the place to settle this. Add the `prior_utilization` and
`age` benchmarks (about 2 s each) and the cell's bisection (40 cheap `omitted_confounding` calls)
to `sweep.py`. Then fix the rule in advance: a multiplier only if ratio > 3 on at least 90% of
draws. The expected outcome is that it fails, so write the printed numbers instead, for example
"a weight strength of 0.24, against 0.077 for `prior_utilization`, the strongest recorded one in
this sample". Apply this in At a glance, `sensitivity-reading` and `interpret`, where "either"
also becomes wrong once four characteristics are benchmarked. These are main-path cells with 27
words of slack, so measure them again.

### 3. Major: the decision rule is two-sided and its bias test is too sensitive

The rule says a miss is chance only if "the 200-draw coverage has a Monte Carlo interval holding
0.95 and its mean bias is within 2 MC SE of zero". It is fixed in advance, which is right, but it
is flawed in three ways (`scipy.stats.binom`, n = 200):

```
accepted counts (Wald MC interval holds 0.95): 183 to 194
0.9 P(accept)= 0.285   0.92 0.662   0.95 0.926   0.97 P(accept)= 0.557
one-sided exact: accept if count >= 185;  P(accept) 0.9: 0.143  0.92: 0.463  0.93: 0.673
```

- **Over-coverage counts as a failure.** A row covering 195 of 200 or more is rejected, but an
  interval that covers too often cannot explain a miss. The page's own `lin_q_flex_g` row (195 of
  200, MC SE 0.011) would fail.
- **"Monte Carlo interval" is not defined.** The rule does not say Wald or Wilson, or at what
  level.
- **The bias test measures significance, not size.** The MC SE of a mean bias is about SD/√200 ≈
  0.0004 (summary.log: empirical SD 0.0057). The test therefore flags a bias of 0.07 to 0.1
  standard errors. That bias costs well under 1 point of coverage and cannot explain the ey[0]
  miss on the page draw: 0.3939 [0.3853, 0.4025] against 0.4044, a 2.4 SE miss (`r4.py`). The
  reading would then name a bias that does not explain the miss.

**Fix.** Call a miss chance when both of these hold:

- (a) The count of covering draws is not significantly below 95% by a one-sided exact binomial
  test, which means at least 185 of 200.
- (b) |mean bias| ≤ 0.25 × the mean standard error.

If (a) fails, name the under-coverage. If (b) fails, name the bias in units of the standard error.
Report a significant bias that falls below the (b) threshold in the dropdown. State the power in
the plan: P(call chance | true coverage 0.90) = 0.14, and 0.46 at 0.92. That is adequate for "near
nominal" (`:275`), not for a validation claim.

### 4. Major: the `kish` gloss is wrong, and the number contradicts the printed effective sizes

Item 5 reads `kish` as "the count of equally weighted patients behind the estimate". The code
defines it as `(Σ D_i²)² / Σ D_i⁴ = n / κ̂`, "the Kish effective sample size of the squared curve"
(`inference/sparse.py:13`). That is the effective size behind the **variance estimate**, not
behind the estimate. On this fit (`r2.py`):

```
kish 212.368276  skewness -0.942512  kurtosis 14.126404  variance_rel_sd 0.066147  edgeworth_loss 0.000144
```

A reader who sees 212 of 3,000 next to the assessment's effective sample sizes, 1212 of 1396 and
1448 of 1604, would conclude that the fit is fragile. Note [1] also says "250 or more degrees of
freedom", which is a different quantity (Satterthwaite).

The gloss comes from `example-notebooks.md:323`, which is a contributor rule that this row should
not edit. Report it to the orchestrator.

**Fix.** Choose one of these:

- (a) Keep `influence()` on the ATE and read it as the precision of the standard error. The
  per-patient contributions are heavy-tailed (kurtosis 14) and skewed (−0.94). The variance
  estimate therefore rests on about 212 equal contributions, its relative SD is 0.066, and so the
  standard error is uncertain by about 3%. The skewness is why note [1] widens one side.
- (b) Move it to the "Who gains" lesson, where it changes the reading. The ATC interval prints a
  `df` column of 126.4 and a different note [1] ("widens it when a few rows carry most of the
  uncertainty"), and its influence row reads `kish 61.87, variance_rel_sd 0.125813` (`r4.py`).
  The ATC curve does rest on few patients. But 0.1258 is 0.6% above `SPARSE_INFLUENCE_THRESHOLD`
  = 0.125 (`sparse.py:80`, `sparse` property `:139`), so print `kish` and the relative SD rounded,
  never the report's sparse reading or `.sparse`, which can flip between machines.

Option (b) passes the checks rule more clearly, because the reading then explains a printed
interval.

### 5. Minor: two prints would show rows that do not run

`example-notebooks.md:147` says a capability list prints "only the rows that run". Two planned
prints break that rule:

- Item 5 prints `effect.available_methods()` "with the reason line for the rest". On this fit the
  repr is `MethodAvailabilities(fit=tmle, adaptive_iptw, collaborative_tmle, drtmle, 8 do not)`
  (`r1.py`).
- `result.sensitivity.run_all()` returns ten rows: seven `completed`, three `deferred`
  (`benchmark`, `simulated_confounding`, `marginal_bounds`) and two `not_applicable`
  (`missingness`, `tipping_gamma`, each with a 300-character reason). Its `omitted_confounding`
  row is a new bound at default strengths 0.03/0.03, interval [0.1581, 0.1751], which nothing on
  the page has defined.

The statuses do not depend on earlier calls: `r7.py` printed `after benchmark changed: {}` and
`after marginal changed: {}`. The fast and slow tiers therefore print the same thing.

**Fix.**

- Print only the four methods that fit.
- Print `run_all()` as the check and status columns for `completed` and `deferred`, with the
  deferred rows' `next_steps`. Drop `not_applicable`, and leave out the default-strength bound
  numbers.
- The `marginal_bounds` row reads "not run by default because it refits the models". That supports
  the report that it belongs in `REFIT_CALLS` (shared infrastructure, report only).

### 6. Minor: the "Who gains" cell and reading need four constraints

Probes on `flexible` (`r2.py`, `r4.py`): ATT 0.1833 [0.1720, 0.1946], ATC 0.1520 [0.1391, 0.1644]
with `df 126.4`, ey[1] 0.5605 [0.5499, 0.5708], ey[0] 0.3939 [0.3853, 0.4025]. The truths are
0.1773, 0.1505, 0.5673 and 0.4044. The fits take 1.9 to 2.1 s each, and all of them miss the
truth in the same direction.

- **Print a custom table** of estimate, interval and truth. The `CounterfactualMean` summary also
  prints "Simultaneous 95% bands" and a note [2] that "cleverly marks them experimental", and the
  ATC summary prints a `df` column. Each would need a reading (`:256-257`, R12). Print the cap in
  the same cell so that 0.025 is a decimal of its own section.
- **Word the cap correctly.** "The probability caps differ for ATT and ATC (0.025)" is ambiguous.
  Both are 0.025 against the ATE's 0.0114 (headers `[0.025, 0.975]` and `[0.0114, 0.9886]`), and
  0.025 is "this package's choice" (`utils/bounds.py:126-129`), not derived.
- **Base "larger among offered patients" on something sound.** The fits are separate, so
  `result.contrast` (`:278`) is not available. Two non-overlapping 95% intervals imply a
  difference significant at 5% whatever the correlation, so the reading may say so. Otherwise
  lean on the truths. If the reading orders the two estimates, record the share of draws with
  ATT estimate > ATC estimate in the sweep (rule `:274`).
- **Commit to the misses and keep the names.** Item 4 must read the ey[0] miss by the item 3
  rule, and may note that ey[1] is low as well, so the shift cancels in the ATE. Do not rebind
  `result`, `estimate` or `effect` (`truncation-curve`, `evalue`, `odds-bounds` and the callback
  read them). Do not read a refit-bound name (`name`, `test`, `report`, `bias`, `record`, `bound`,
  `low`, `high`, `cells`) without rebinding it first. Either would make the cell a refit cell
  (`refit_cells`, `tutorial_semantics/__init__.py:467`).

### 7. Minor: the sweep re-run is the right design but is under-specified

Re-running all 200 draws is right. Extending only for the new estimands would leave the ATE and
failure-mode intervals as plain Wald (PT-S6), and the omitted-variable limits on code from before
6fb0dd9. The truths are population constants (`navigation_data` seed 21 and seed 6000 both give
`ate 0.162858, att 0.177342, atc 0.150529`), so per-draw coverage is well defined. Cost: about 16 s
per seed today, plus three fits of 2 to 3.5 s, plus about 5 s for finding 2. On 4 workers that is
about 23 min, which matches the plan.

**What depends on `summary.log` and may move:**

- `estimate-reading`: 189 of 200, and 0.98.
- `failure-reading` table: 195, 190 and 30 of 200, and −0.0022, −0.0006, −0.0218. The sentence
  "its mean error is larger than the regression's" compares −0.0218 with `plugin.log`'s −0.018,
  which is not re-run.
- `sensitivity-reading` dropdown: "excluded zero on every draw" (the limits now read the shipped
  interval rule).
- 0.431 is computed from the hard-coded `SHOWN` values, which still match the page.
- Callback `_assert_committed_numbers` (`:121-130`): five exact strings and four regexes.
  `UNPRINTED_DECIMALS` `:85-92`.

**Add to the plan:**

- (a) Log the commit, `cleverly.__version__` and the numpy, pandas and scikit-learn versions in
  `sweep.log`. PT-S6 noted the old log names a bridge worktree and no commit.
- (b) Anchor the callback's string checks with their row label, so a new row with the same
  coverage text cannot satisfy them (`"coverage 0.945 (MC SE 0.016; 189 of 200)" in summary` is
  unanchored today).
- (c) Record ATC `kish` and `df` per draw, to explain an ATC under-coverage.
- (d) The four benchmarks and the tipping point from finding 2.

### 8. Minor: the item 6 wording copies study results, and the evidence links are incomplete

`example-notebooks.md:350` says "Do not copy study results, cell names, or citations". "The four
`double_robustness` cells (positive cells pass, the both-wrong control's bias falls outside the
margin)" does both. The study's facts (`stacked-point-treatment-cv-tmle.md:114-121`, rows
`:144-147`):

- the law is another one, with ATE 0.2368749;
- the "correct" models are correctly specified parametric ones;
- n is 700 (2,000 in one cell).

Its one-correct cells keep the SE ratio near 1, so they do not back the main-path sentence "With
only one right model, the interval may lose its 95% coverage". The link must not be placed as
evidence for it.

The same study checks `att`, `atc`, `ey0` and `ey1` against R `tmle3` on a bounded continuous law
with GLMs (rows `:43-67`). That is the evidence the "Who gains" lesson needs, and the plan does not
add it. Separately, `odds-reading` says "The study behind them used linear models and at least
8,000 patients" with no link to `method-evidence/marginal-bound-limit-coverage.md`, which breaks
[Facts a reader page borrows](writing-for-readers.md); that page exists, and PT-U4 named it.

**Fix.** Write: "the same study also checks the estimate when one or both models are deliberately
wrong, and the effects among offered and other patients, on other simulated data with parametric
models". Add a gap sentence: no study covers ATT or ATC with boosted models. Link
`marginal-bound-limit-coverage.md` from `odds-reading`.

### 9. Minor: the reason given for declining PT-U5 and PT-U7 is false

The decline says "`plots.ipynb` draws them on a fit of this law". But `plots.ipynb` loads
`make_weak_overlap(n=1_500, …)`, not `navigation_data`, and it draws `covariate_balance` but no
calibration or influence figure. A grep for
`plotting.calibration`/`plotting.influence`/`navigation_data` returned none. The ex-plots
proposal PL-M3a is not merged.

**Fix.** Keep the decline and give a true reason. Balance of recorded covariates is no evidence
about the missing confounder, and the page already reads the calibration slope (0.96) and the
effective sizes, so neither figure changes the conclusion (checks rule `:334`). Item 9's link text
for `plots.ipynb` must not say it draws "the figures of these checks" on this fit.

### 10. Minor: item 1 has callback and main-path details to fix

- The `3 * max < tipping < 4 * max` assertion is already in `check_refits` (`:475`), so nothing
  moves between tiers. The change is to read the cell's own records instead of refitting four
  benchmarks, which saves about 8 s in the slow tier.
- Keep the names `strong`, `benchmark`, `strong_bounds` and `bounds`, which `check_refits` reads
  (`:453-488`).
- Three main-path sentences assume two benchmarks:
  - `sensitivity-heading`: "as strong as `discharge_risk` or `medication_burden`";
  - `sensitivity-reading`: "both benchmarked characteristics sit far to its left";
  - `interpret`: "either".

  The plan should list them and re-measure the budget (1,973 of 2,000).

### 11. Minor: the checks list is missing two gates

PT-S1 drifted because nothing ran `execute_notebook.py --check`. Add it after the final execution
(`example-notebooks.md:464-469`). `CLAUDE.md` asks for `nox -s docs` before handoff, not a bare
`sphinx-build -W`. Add `python -m tests.docs_impact --worktree --body-file <body>` with the body
draft.

### 12. Nit: the score-check print

On this machine the report's `to_frame()` shows `ratio 0.0` for both rows (`r2.py`), not "~1e-9".
Printing `passed` and the worst ratio as `f"{ratio:.2f}"`, which gives "0.00", meets
`example-notebooks.md:246` literally. "below 0.01" is equivalent. Do not print `scores.one_line`:
it prints "worst |score| 0.00e+00", a raw residual.

### 13. Nit: incoming references and family table

`grep -rn point-treatment-tmle docs` finds no reference that breaks. The `cross-fitting` and
`randomized-pilot` sentences still hold, and so do `plots` where-next, `twins` where-next,
`sensitivity.md:587`, `refutation.md:539`, `assessment.md:647`, `estimands.md:132` and
`index.md:23`. Small updates:

- `example-notebooks.md:371` should add counterfactual means to the point-treatment entry.
- `estimands.md:132` ("runs an `ATE`") can add the ATT and ATC.
- `example-notebooks.md:250` should give the measured span: 26.0 s today, plus about 6 to 10 s for
  the three new fits, still under 60 s.

### 14. Nit: EC-36 is only partly covered

EC-36 also names `planned_fits()`, `result.validate()` and `replayability`. Add them to Declined
with a reason, or add `planned_fits()` to the keep lesson.

## The two new lessons and the checks rule

"Who gains" is a comparison between estimands whose difference is the lesson (`:169`). It
qualifies if the mechanism is named before the output, which `data-reading` already does, and if
the constraints of finding 6 hold.

The keep lesson is mostly workflow: `available_methods`, save and load are not checks. Its
`run_all()` qualifies only as a pointer to what else runs, and `influence()` adds to the conclusion
only as finding 4 reads it.

API names checked: `effect.available_methods()` (`study.py:6736`), `result.sensitivity.run_all()`
(`assessment.py:7186`), `result.diagnostics.influence()` (`:3820`),
`result.diagnostics.planned_refits()` (`:4185`), `refute(checkpoint=…)`,
`CrossFitting(n_folds=5, repeats=3)` (`methods.py:653`), `result.save(path)` and
`cleverly.load(path)`. All run. The save and load round trip in a `TemporaryDirectory` took 0.03 s,
with an equal `psi` and `ci` and no warning on the same version (`r1.py`). The reading should not
promise that a file from another version loads correctly: the warning is the only promise.

## Declines

The PT-U2 decline is sound and can cite `example-notebooks.md:327`, which already scopes this page
to `simulated_outcome` and `plasmode`. The PT-U6 and PT-U10 declines are sound. The PT-U5 and
PT-U7 declines need a new reason (finding 9).
