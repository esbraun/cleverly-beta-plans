# X119 (e) plan review: `model-based-over-time`

Plan: `rows/X119/plan-e.md` rev 1. Code: cleverly-tmle `86e18339`. Reviewer: adversarial plan
review (statistics, page rules, callback, code).

**Verdict: amend then implement.**

Counts: blocker 0, major 1, minor 10, nit 2.

Scratch scripts cited below are in
`/tmp/claude-0/-home-user/cef53a9f-1b1e-59af-b9be-77f1cf407f6f/scratchpad/review/` (`r1.py` to
`r5.py`), each run with `/home/user/cleverly-tmle/.venv/bin/python`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Main path is 2,573 of 2,600 words | holds: `render_for_reader_review.py docs/examples/model-based-over-time.ipynb --budget 2600` printed `PASS; 2573 main-path words of 2600` |
| Moving "Try to break the result" to Go deeper frees about 140 words | holds: `refutation-heading` 90 + `refute-reading` 55 words by a token count; `example-notebooks.md` "The page outline" allows it ("may open Go deeper as a lesson"), with no condition on the conclusion (that condition is for the sensitivity section only) |
| MBT-01 note number still wrong; refer to the note by its words | holds: stored `gformula` output prints the natural-treatment note as [3]; on the `RegimeContrast` fit it is [2] (`r4.py`), so naming it by words is right |
| MBT-05 `RegimeContrast` g-formula gives 10.66 [9.49, 11.82] `supported` `G29.g2_g5` | holds (`r1.py`: `GF ate_regimen[always vs never] 10.664 [ 9.493 11.823] supported G29.g2_g5`). `RegimeContrast` reports only the `ate_` row, so the separate `RegimeMean` fit for the levels is needed |
| `RegimeContrast` equals `RegimeMean` + `contrast` (sweep columns unchanged to 1e-9) | holds: `r3.py`, seeds 3100, 3101, 3107, right and wrong models: psi equal to 1e-14, SE to 1e-10, CI ends differ by at most 3.5e-11 |
| MBT-06 g-formula refutation: 12 s, all `descriptive`, placebo t 1.033, rho 1.069, shift -0.004 | holds (`r5.py`: `time 13.2`, `placebo t 1.033 None`, `subset ... rho 1.069 None`, `random_common_cause ... -0.004 None`) |
| MBT-07 in-sample LTMLE 10.42 [9.08, 11.73], `experimental`, nearest `G08.in_sample`, differing on outcome and treatment | holds (`r1.py`: `TM ate_regimen[always vs never] 10.418 [ 9.083 11.73 ] experimental ... Nearest row: G08.in_sample (canonical-categorical-ltmle), differing on outcome, treatment`) |
| LTMLE label reading: nearest study has a binary outcome and a categorical treatment | holds: `_support_rows.py:4624-4631` (`G08`, `treatment=("3", "3")`); the study page `method-evidence/ordinary-categorical-longitudinal-tmle.md` says "complete binary-outcome samples", three levels at two nodes. Add "two decisions" |
| MBT-08 rule estimates: g-formula 5.86 [5.26, 6.46] `supported` `G29.g2_g5`; LTMLE 6.00 [5.17, 6.84] `experimental` | holds (`r1.py`) |
| Targeted truth gain 6.0765, 0.82275 offers per patient | holds: `probe/truth.py` printed `(55.3215, 0.82275) gain ... 6.076499999999996`; by hand, 0.35 + P(S2=1) 0.265 + P(S3=1) 0.20775 = 0.82275 |
| Finite-sum truth is exact for a rule reading only the binary history | holds: `recovery.py` draws `discharge_risk` independently of `lives_alone`, it enters neither flag law (`_symptoms_day10`, `_symptoms_day20`) and enters the score linearly with no product (`_score_mean`), so under a rule of (`lives_alone`, flags) it averages to 0.5 exactly |
| A rule is handed baseline + time-varying columns, no earlier offers | holds: `r1.py` recorded `['lives_alone', 'discharge_risk']`, then `+ symptoms_day10`, then `+ symptoms_day20`, for both g-formula and LTMLE; `regimen.py:273` ("holds no earlier treatment") |
| Forest truth bug: crosses land on the wrong rows when scales interleave | holds: `_forest.py:357-381` slices `truths` (built in row order by `_truth_values`) by panel; `_draw_truth` (`:405-418`) repeats it. `r2.py` on `forest(blips, truth={never, always, ate})`: level panel draws 49.245 on `ey_reference`, 60.46 on `ey_regimen[never]`, 11.215 on `ey_regimen[always]`; the difference panel draws no cross on `ate_regimen[...]`. The same slice feeds `_panel(..., truths=...)` (axis limits) |
| Side finding: known deterministic rule classed `static`; `G29.g2_g5` has no rule cell | holds, at moved lines: `_support.py:1305-1308` (`"stochastic" if plan.has_policy else "static"`), `_support_rows.py:5714-5726` (cells `contrast, policy_b, treat_all, treat_none`, `odds_x2`). The rule cell is on `G29.g1` (`method-evidence/parametric-gformula.md:46,94`) |
| MBT-10 eigenvalues 0.2758, 0.4277, 1, 0.0% near 0 or 1 | holds (`r2.py` printed the `StructuralDiagnostics` summary) |
| MBT-11 bootstrap B = 100 about 21 s, notes print `experimental` | holds (`r4.py`: `B=100 21.1`; note [2] "marks it experimental") |
| Refit rule: a bootstrap cell is not a refit cell and must stay under 60 s | holds: `tests/unit/tutorial_semantics/__init__.py:224` `REFIT_CALLS = {"benchmark", "refute", "simulated_confounding", "stability"}`; `example-notebooks.md` "Rules for code cells" 60 s |
| MBT-13 back-links missing from `user-guide/longitudinal.md` | **wrong**: both exist (finding 3) |
| Refutation gap: B3 two nodes, SN1 intercept-only | holds: `refuter-calibration-longitudinal.md:34-35,189,192` |
| MBT-11 interval status: no published analytic variance | holds: `parametric-gformula.md:189-197`; its evidence is the registered `parametric-gformula` study |
| Sweep takes 10 to 20 minutes | pessimistic: `sweep.log` records 138 s for 400 seeds; with the added fits expect a few minutes. No finding |

## Findings

### 1. (major) The targeted lesson's cost figure is a truth that real data cannot give, and its ratios are uncertified

Evidence: plan "A targeted plan for limited navigators" prints "expected offers per patient, gain per
offer" and reads the "share of the always gain kept with a fraction of the offers". The offer count
comes from the new `recovery_offer_count`, a property of the simulated law (`truth.py`: 0.82275).
The page's own data cell says "Real data have no `truth`, so drop every line that uses it", so on
real data the lesson's main point, cost, disappears. "Gain per offer" would divide an estimated gain
by a true count. The kept share (5.86 / 10.66 here) is a ratio of two estimates with no interval;
`example-notebooks.md` "Rules for markdown cells" bars reading a one-draw relation as a multiplier.

The expected offers under the rule is identified and estimable with the library's own TMLE. It is
P(`lives_alone`) + E[S2 under the rule] + E[S3 under the rule]. E[S2] is a one-decision fit with
outcome `symptoms_day10` and the rule `r1`; E[S3] is a two-decision fit with outcome
`symptoms_day20`, treatments (`offer_discharge`, `offer_day10`) and rules (`r1`, `r2`). Both outcomes
are binary, which the LTMLE study rows cover more closely.

Remediation: either (a) estimate the offer count as above (LTMLE, in sample, GLM) and print it beside
the truth, or (b) print the count once as a fact of the simulated program, say in plain words that
real data would need it estimated, and drop "gain per offer". In both cases compute the kept share
with `result.contrast(lambda v: v[1] / v[0], [targeted, always])` on the three-plan fit so it has an
interval, or quote it from the truths (6.08 / 11.22) as a law fact. Pin whichever number the reading
quotes in `_check_targeted`.

### 2. (minor) The dataset test's witness does not test the rule path

Evidence: plan "Code outside the notebook" names as the nonzero witness "a rule that ignores the flags
differs from the targeted one". That only shows the function is not constant in its rule. The real
guard is the Monte Carlo comparison, and only if the test's simulator applies each rule itself. Today
`_intervened` (`tests/unit/test_datasets_recovery.py:38-51`) takes a fixed plan only.

Remediation: extend `_intervened` to call each rule row by row on the drawn history, independently of
the new truth code. Add a deliberate mutation in the style of
`test_a_wrong_law_fails_the_same_comparison`: a truth that feeds the rule's day-10 offer into the
score but not into `_symptoms_day20` must fail the same comparison. By hand that term moves the mean
by about 0.38 points, against a tolerance near 0.06 at 1,000,000 draws. Also test that the
node-1 rule sees only `lives_alone` and node 2 no `symptoms_day20`. Then pin the callback's truth
against the literals 6.0765 and 0.82275, not against the same function.

### 3. (minor) MBT-13 is already fixed on main

Evidence: `docs/user-guide/longitudinal.md:1031` ("Estimate structural blips") and `:1090`
("Simulate the parametric g-formula") both link `../examples/model-based-over-time.ipynb`.

Remediation: drop the two back-link edits. Update `:1090` only if the page's comparison now includes
LTMLE ("compares it with structural blips and LTMLE").

### 4. (minor) The interval-status sentence oversells the bootstrap

Evidence: plan main path step 4 says Go deeper "checks it with the bootstrap". The interval's
evidence is the registered `parametric-gformula` study (`parametric-gformula.md:194-197`; the row
reads `supported`). One draw's bootstrap is labelled `experimental` (`r4.py` note [2]), and it
compares rather than checks.

Remediation: write that no published formula gives this interval, that `cleverly` derives one, that
the simulation study (end of page) checks its coverage on other data, and that Go deeper compares it
with the bootstrap on this draw.

### 5. (minor) The method-evidence gaps leave out the bootstrap and misname the LTMLE study page

Evidence: plan Go deeper `method-evidence` lists gaps for the model check, refutation and rule only.
The bootstrap lesson is a fit that no study covers (`r4.py` note [2]). The LTMLE row names the slug
`canonical-categorical-ltmle`, while the page to link is
`method-evidence/ordinary-categorical-longitudinal-tmle.md` (`tests/studies/canonical_categorical_ltmle.py:31`).
That study includes a history-dependent deterministic plan, which bears on the targeted LTMLE fit.

Remediation: add one gap sentence for the bootstrap interval. Link the LTMLE row to
`ordinary-categorical-longitudinal-tmle.md` and say "binary outcome, three levels at two
decisions". In the rule gap sentence say that the LTMLE study has a dynamic plan on that law and the
g-formula study a rule cell on law G1.

### 6. (minor) The sweep has no decision rule for new columns that do not cover

Evidence: plan "Callback and probe" adds LTMLE and targeted coverage columns and says readings quote
them "only where needed". Neither LTMLE in sample at max weight 63.5 (`r1.py` summary) nor the rule
fits have been swept. `example-notebooks.md` requires a sweep near nominal before a miss is called
chance.

Remediation: state in the plan that if any new count falls outside about 371 to 388 of 400, the
reading names the measured bias or under-coverage and does not say "both intervals hold" as a
general statement. Also list the new columns' counts in `UNPRINTED_DECIMALS` with `sweep.log` as
source, and assert them in `_check_probe_log`.

### 7. (minor) Cells the plan does not list still read removed names

Evidence: the `sensitivity` cell reads `difference.psi` and `difference.std_error` and builds the
gain by `fit.contrast(...)` on `RegimeMean`. `compare-reading` and `UNPRINTED_DECIMALS["0.3"]` read
the plan-mean rows, which the gain-only table drops. The `compare-heading` says the blip model's plan
means "sit beside both g-formula fits". The `failure-reading` quotes 62.38 (61.70 to 63.04), a level
the gain-only `failure-mode` cell no longer prints. Gates would catch these, but the plan should list
them.

Remediation: add `sensitivity` (switch to `RegimeContrast`, read `result[CONTRAST]`),
`compare-heading`, `failure-reading` and the `0.3` entry to the plan's cell list.

### 8. (minor) The overlap figure's companion prints different numbers from the ones it plots

Evidence: plan prints `blips.structural_diagnostics.summary()` (eigenvalues, share near 0 or 1)
before `plotting.overlap(blips)`, which draws each time point's offer probabilities
(`docs/api/plotting.md:123-124`). The gate
`test_every_published_figure_has_a_non_image_companion` (`test_documentation_runtime.py:677-704`)
passes on any printed text, so it passes here for the wrong reason.

Remediation: in the same cell, print the plotted values: per decision, the quantiles (min, 5%,
median, 95%, max) of the fitted offer probabilities. Keep the positivity summary.

### 9. (minor) The truth extension's contract is incomplete

Evidence: plan specifies 0, 1 or a callable per node returning 0 or 1. `DynamicRegimen` nodes may also
be `Stochastic` nodes, and a rule may return booleans or labels (`regimen.py:283-290`).

Remediation: accept booleans, refuse any output outside {0, 1} with a `ValueError`, and refuse a
`Stochastic` node, naming the reason. A known stochastic plan is also a finite sum, so supporting it
is cheap if wanted. Pass each node only the columns available at that node.

### 10. (minor) Docs for the new dataset function

Evidence: `docs/api/datasets.md:160` says "Five names serve the model-based-over-time tutorial", with
a table and an autosummary (`:165-177`). `docs/api/object-index.rst:321` lists
`recovery_score_truth`. The plan mentions only "docs/api page for datasets if it lists functions".

Remediation: add `recovery_offer_count` (if kept after finding 1) to the table, the autosummary and
`object-index.rst`, change "Five" to "Six", and update the `recovery_score_truth` table line to say
it accepts a rule. `docs/examples/index.md:205` (methods column) should name LTMLE as the comparison.
No new module, so `tests/docs_map.py` needs nothing.

### 11. (minor) Two LTMLE numbers on one page, and a bootstrap note that counts hidden rows

Evidence: the page will print in-sample LTMLE 10.42 and `check_model`'s cross-fitted five-split
average 10.41 (stored `compare` output). The bootstrap fit's summary on the one-row `RegimeContrast`
says "The bootstrap bands cover all 3 rows at once" (`r4.py` note [3]).

Remediation: in `compare-reading` say in one clause that `check_model` refits LTMLE on five fold
splits, which explains the second number. In the bootstrap cell print only the analytic and bootstrap
SE and interval lines, not the full summary. Send the "3 rows" wording to X124 if it misstates the
bands.

### 12. (nit) Callback pins

`_check_targeted` "rule truth ... equals the dataset value" should assert literals (see finding 2).
Later Go deeper cells must not reuse names bound in `refute` (`columns`, `test`), or they become
refit cells. `test_the_derived_refit_cells_are_the_reviewed_ones` would catch it.

### 13. (nit) At a glance

One clause in `title` naming the LTMLE cross-check (10.42, 9.08 to 11.73) would put the TMLE result
where readers look first, for about 20 words. Optional (see open question 2).

## Checks with no finding

- TMLE comparison column: fair. Every offer logit is main terms in the history (`recovery.py`
  docstring, `make_recovery_score`), so LTMLE's treatment models are right, and its double
  robustness makes it consistent even though a main-terms sequential score regression misses the
  offer by `lives_alone` product. In-sample GLM fits are Donsker, `q_bounds` (0, 100) holds every
  draw. Say in the reading which of its models hold here.
- Refutation on the reported fit, `REFIT_CELLS = ("refute",)`, `check_refits` on `result`: correct.
- Forest fix test: a structural fit with interleaved scales is a true witness: under the bug the
  difference panel has no cross and the level crosses shift (`r2.py`). Also assert the difference
  panel's axis limits include 11.215.
- The g-formula refit cost (13 s) and bootstrap (21 s) fit their budgets.

## Open questions

1. **Move the refutation?** Yes. `example-notebooks.md` names it as the lesson that may open Go
   deeper, needs no conclusion condition (unlike sensitivity), and the convention across 8 pages puts
   it right after "How we know the method works". The sensitivity section must stay on the main path.
2. **TMLE as a comparison column enough?** Yes for this page, whose index row
   (`docs/examples/index.md:39`) is "model the whole process". `sequential-offers` reports LTMLE.
   Conditions: the identify reading and `compare-reading` say LTMLE is the route when only plan
   means are wanted and why it needs fewer models; LTMLE is the cross-check of the targeted plan
   (and, per finding 1, can estimate its cost). Nit 13 is the cheap way to make it visible.
3. **Plotting fix in scope?** Yes. Eric's "fix within the row" outranks `scope.md`'s routing line,
   the bug is confirmed (`r2.py`), it is small and has a real witness. Commit it separately and tell
   the coordinator so the plots owner does not duplicate it. The page's own figure (scalar truth, one
   scale) does not hit the bug.
4. **Rule label?** Print it and cite the evidence; do not suppress it. Classing a known deterministic
   rule as `static` is the library-wide convention (the `G08` comment at `_support_rows.py:4623`
   puts a dynamic plan in the same key), so the label is not a code error. The reading should name
   what exists: the g-formula study's rule cell is on law G1 (binary outcome), and this page's sweep
   counts coverage of the rule on this law. Keep the side finding with the coordinator for the
   g-formula evidence owner.
