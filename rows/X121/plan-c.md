# X121 part (c) plan: the `conditional-effects` notebook, rev 1

Base: cleverly-tmle `main` e671bb7c (0.2.8). Branch `claude/project-thread-gz6521` in both repos.
Findings: `rows/X121/reviews/ex-conditional-effects.md` (CE-S1 to S7, CE-M1 to M8, CE-P1 to P3),
plus EC-21 (calibration figure) and EC-50 (external-score check) from `rows/X122/reviews/ex-coverage.md`.
Docs-only part: no study, no code change under `src/`.

## 0. What was re-checked on current main

Every probe below ran on e671bb7c in the notebook's own namespace (`frame`, `trial`, logistic
learners, `MPLBACKEND=Agg`, one thread). Probe scripts sit in the session scratch dir; numbers are
the ones the plan relies on.

| finding | state on e671bb7c |
| --- | --- |
| CE-S1 "TMLE ... (below)" | gone: the X108 trim rewrote `identify-reading`; TMLE is now defined in `estimate-reading`. No action beyond keeping the first use defined |
| CE-S2 stamp | fixed: re-executed on 0.2.8 (`9d351ce6`) |
| CE-S3 budget | the page passes at 1,977 of 2,000 main-path words after the X108 trim (`9e439343`). Every addition below is paid for by a cut on the main path or goes after "Go deeper" (Eric 2026-11-25) |
| CE-S4 to S7, M1 to M8, P1 to P3 | still open; each probe reproduces the review's numbers (below) |
| headline label | `curve.status` is `experimental` for two reasons, not one: the cross-validated size, and the pooled outcome regression (`ep_status`, `src/cleverly/estimators/ep.py:812-850`). The page names only the first |

Key probes:

- Headline at the ep-cate schedule, `Sieve.default(by_age, size=lambda n: 3 + int(np.log2(n / 1000)))`
  (the declared $k(n)$ of `docs/technical-reference/method-evidence/ep-cate.md`, 6 at 8,000 rows,
  5 at 4,000), `outcome_by_arm=True`: `supported`, 0.4 s, effects at 20..80 = 0.299, 0.262, 0.159,
  0.114, 0.059, 0.008, 0.014 (truth 0.239, 0.217, 0.163, 0.087, 0.033, 0.011, 0.003); RMSE over
  ages 18..80 0.032 (cv pooled fit 0.028). Stable over `random_state` 0..2. On data seeds 2..5 the
  two configurations have similar RMSE (0.008/0.012, 0.041/0.039, 0.018/0.013, 0.014/0.012), so
  seed 1 is a draw where both run high (the ATE fit reads 0.131 against a true mean effect of
  about 0.11).
- TMLE projection `ConditionalContrast(by_age, model=Cosine(["age"], 3))`, `outcome_by_arm=True`:
  0.8 s, all four rows `supported`; intercept 0.132 (0.109, 0.155), cos1 0.101 (0.077, 0.124),
  cos2 0.015, cos3 0.008; `heterogeneity_test()` chi-square 72.985 on 3 df; `effect_curve(grid=7
  ages)` band at 0.95 (critical value 2.638), `predict(interval=True)` at 20/50/80: 0.306 (0.246,
  0.365), 0.105 (0.065, 0.145), -0.001 (-0.065, 0.064). The projection's own truth (least squares
  of `true_uplift` on `Cosine(["age"], 3).evaluate(grid, by_age)` with an intercept over a fine
  uniform age grid, which is $P_V$ here) is 0.1096, 0.0871, 0.0095, -0.0043: every coefficient
  interval covers it.
- Two modifiers, `Modifiers(["age", "spend"], ...)`, `Additive(Cosine(["age"], 3), Linear(["spend"]))`:
  0.7 s, spend coefficient -0.025 (-0.109, 0.060), `supported`.
- Decision contrast `scored` (`RegimeContrast` on the held-out half): `robustness_value()` rv
  0.140 (rva 0.116); `omitted_confounding()` range 0.0932 to 0.1404 at cf 0.03;
  `diagnostics.refute(estimand="ate_regime[rule vs no coupon]")` 15.8 s, 3 tests, no verdict;
  `diagnostics.support()` least supported regime `rule`, min probability 0.103. The regime bound
  is derived (`docs/technical-reference/validation-methods.md` "Regime, shift, and MSM
  parameters", line ~972; sensitivity table row "a regime ..." of `example-notebooks.md`).
- The curve itself refuses `refute` and every sensitivity entry (`projection_sensitivity_refusal`).
- `curve.diagnostics.score_equations()` and `nuisance_models()` run with no refit.
- Held-out score: `assess_score("priority", computed_from=["age"], score_kind="external")` 0.2 s,
  `supported`; `targeting_curve(..., compare="spend", compare_computed_from=["spend"])` 2.4 s,
  `experimental` (paired difference measured for a continuous outcome only).
- Library-learned rule: on `net = bought - 0.08 * coupon`,
  `LearnedRuleContrast(rule=LearnedRule(loss="ep", modifiers=by_age, sieve=<schedule>),
  against=(Static(0, name="no coupon"),))` with `LinearRegression` outcome, logistic treatment,
  `q_bounds=(-0.08, 1.0)`: 1.1 s, gain 0.070 (0.052, 0.089), `experimental`; true best-possible net
  gain 0.054.
- Trial: EP at the schedule with `outcome_by_arm=True` reads `supported` but gives a risk ratio of
  1.77 at severity 0 (truth 1.00) at 2,000 rows, a boundary wiggle; declaring
  `treatment_probabilities=` turns both the EP curve and the TMLE projection `experimental`
  (`ep_status` "declared treatment probabilities"; the projection's registry row). The TMLE
  projection `model=Linear(["severity"])`, `scale="log_ratio"`, `outcome_by_arm=True` with the
  fitted logistic treatment model reads `supported`: slope -0.998 (-1.439, -0.557), truth -0.8
  (the simulated log risk ratio is exactly $-0.8\,\text{severity}$).
- `StudyProtocol` (`src/cleverly/protocol.py:36`) has the ten fields of the guide's table.

## 1. Scope and decisions

### Decisions, with the reason for each

1. **Headline EP fit moves to the measured configuration (CE-M2).** `Sieve.default(by_age,
   size=<ep-cate schedule>)` and `outcome_by_arm=True`, so the headline reads `supported`. Reason:
   the label is the library's statement that a registered study measured this exact composition;
   the cv-size pooled fit departs from it twice. The cost is that the "correction recovers what a
   pooled outcome model misses" lesson goes (with per-arm logistic models the outcome model already
   sees an age slope); that lesson is not the point of the page, and the page's question (who gains,
   whom to target) is unchanged. The sentence that cross-validation picking the size, or one pooled
   outcome model, makes a fit experimental stays, in one sentence of `estimate-reading`. Every
   number the prose and the callback quote is re-pinned from the new execution.
2. **Intervals come from the TMLE projection under "Go deeper", not on the main path (CE-M1,
   CE-M5).** The main path is at the budget, and Eric's 2026-11-25 decision puts new analyses after
   "Go deeper". `estimate-reading` keeps one sentence pointing to that lesson. The lesson reports
   the projection's own truth beside the estimates, since the interval is for the projection onto
   the declared cosines, not for the true curve (the review's caution on age 20).
3. **Refutation and sensitivity run on the decision contrast `scored`, under "Go deeper" (CE-P2,
   CE-P3).** A curve refuses both; the decision the page recommends is the rule's net gain, which
   is the regime contrast, and the regime bound is derived. `interpret` states in plain words what
   both found and which conditions no check covers, as the outline requires when the sensitivity
   lesson opens "Go deeper". `refute` adds a refit cell (about 16 s; slow tier).
4. **Trial keeps the fitted treatment model (rejects half of CE-M7).** In a trial the logistic
   treatment model contains the truth, estimating a known propensity does not lose efficiency, and
   declaring the probabilities makes both fits `experimental` today. The reading says so in one
   sentence. The other half of CE-M7 ships: the TMLE `Linear(["severity"])` log-ratio projection with
   its interval, beside the existing fixed-size EP curve.
5. **Library-learned rule as a Go deeper comparison (CE-M6).** `LearnedRuleContrast` on the net
   outcome uses all 8,000 rows and gives the gain over no coupons with an interval; the page keeps
   the hand split on the main path because it scores a rule fixed before the scoring fit, which is
   what a team would deploy, and because the learned-rule fit reads `experimental` here. One
   sentence in `score-reading` points to the lesson.
6. **X122 (b) overlap.** This part ships, on this page, the projection coefficients with intervals
   (cosine on the coupon data, linear on the log-ratio trial), the heterogeneity test, the band,
   `assess_score` and the paired `compare=` targeting curve. X122 (b) keeps the indicator
   (categorical) modifier, the logit link if it has one, and the controlled-direct-effect curve,
   and links this page for the rest. Recorded in `rows/X122/progress.md` in the same plans PR.

### Out of scope

- `OptimalRuleValue` (EC-40) and the other learned-rule losses: X121 (b) `treatment-rules` owns
  them.
- Any change under `src/`. A finding that needs one goes to X124 or X123.

## 2. The page, cell by cell

Main path (gated, at most 2,000 words):

| cell | change |
| --- | --- |
| `title` | Re-pin numbers; caveat becomes "no interval for the curve itself, and the conclusion rests on age, spend and visits explaining who got a coupon"; `supported` label in plain words. CE-S7: "the interval for the net gain is the page's only interval for the rule's value" or drop the sentence |
| `plan`, `setup`, `data`, `association` and readings | unchanged except a trim where needed |
| `protocol-heading`? no: the protocol joins the "State the question" section | new code cell `protocol` before `identify` (CE-P1): a `StudyProtocol` for the coupon question, printed with `"\n".join(protocol.summary_lines())`; `CausalStudy(..., protocol=protocol)`. One-sentence reading in `identify-heading` |
| `identify-reading` | CE-S5: the overlap bullet no longer quotes 0.16 to 0.90; it says the check follows the fit. The dropdown's "fourth fails because cross-validation chooses" becomes "holds: the schedule fixes the number of waves before the fit". Remove the `NARRATION_SOURCES` entry |
| `estimate-heading` | Shorter: one outcome model per arm, six waves fixed in advance by a rule in the sample size (`Sieve.default(..., size=...)`), the correction in one sentence; keep the Details dropdown |
| `estimate` | The supported call. Print the table, waves used, label, and overlap range |
| `estimate-reading` | Read the curve against the truth; the overlap reading names the logistic treatment model and what it cannot see (CE-S5); label `supported` and what it covers (a study, no interval); one sentence that a cv size or a pooled outcome model reads experimental; one sentence pointing to the interval lesson under Go deeper |
| `assessment` | Keep `calibration()` and `risk_comparison()`. Add `plotting.calibration(calibration)` (EC-21) with the bins printed beside it, and the model checks (CE-M8): `score_equations()` printed as pass/fail and the ratio to its threshold (never a raw residual), and the out-of-fold treatment-model range already printed. `nuisance_models()` is printed only if the reading uses it |
| `assessment-reading` | Re-pinned. Drop the hand-computed "slope uncertain by about 0.1" and "each group about 3 points" claims that need private `_out_of_fold`/`_pieces`; point instead to the held-out score lesson, which prints the slope's interval with a public call (CE-M3) |
| `targeting`, `targeting-reading` | Re-pinned (cutoff 57 expected on the full data) |
| `score`, `score-reading` | Re-pinned (first half now at 5 waves). Add the rule's own overlap (`scored.diagnostics.support()`, CE-M8). One sentence pointing to the learned-rule lesson (CE-M6) |
| `interpret` | Add the refutation and sensitivity findings in plain words, the conditions no check covers, and keep the random-holdout advice |

"Go deeper" (ungated):

| lesson (level 3) | cells | content |
| --- | --- | --- |
| How sure are we? A simpler curve with intervals | `projection`, `projection-reading` | CE-M1, CE-M5: TMLE projection on `Cosine(["age"], 3)` with coefficients, heterogeneity test, `effect_curve` band and `predict(interval=True)` at 20/50/80, the projection's truth computed from `Cosine(...).evaluate`, a figure of the curve with its band (or `plotting` equivalent, values printed beside). Then the `Additive(Cosine(age), Linear(spend))` fit: spend coefficient with interval, as the answer to "does the effect depend on spend?". `modifier_stability()` only if the fast-tier time allows (7.4 s); otherwise the spend coefficient alone answers the question |
| Try to break the decision | `refute`, `refute-reading` | CE-P2: `scored.diagnostics.refute(estimand=...)`, read in plain words; no verdict prints and no study backs one for this fit; one sentence that the curve itself refuses `refute`. Refit cell |
| What if a confounder is missing? | `sensitivity`, `sensitivity-reading` | CE-P3: `scored.sensitivity.robustness_value()` and `omitted_confounding()` on the net-gain contrast, read per the guide's omitted-variable rules (side each strength measures, the robustness value as a floor); one sentence that the curve has none |
| Check the score on held-out customers | `held-out-score`, reading | CE-M3, CE-M4, EC-50: `assess_score` on the held-out half (calibration slope and intercept with intervals, risk difference), and `targeting_curve(..., compare="spend")` with its `experimental` note |
| Let the library learn the rule | `learned-rule`, reading | CE-M6: `LearnedRuleContrast` on the net outcome, compared with the hand split; `experimental` and why |
| A trial (existing) | `trial` + reading | CE-M7: add the TMLE linear log-ratio projection with its interval and truth; the treatment-model sentence of decision 4 |
| How we know the method works (existing `method-evidence`) | markdown | CE-S4: the guide's table: one row per fit (EP curve: `ep-cate`; trial EP: `ep-crr`; curve checks: `ep-assessment`; ranking: `targeting-curves`; projection: `conditional-projection`; held-out score: the `assess_score` study if one is registered, else the gap sentence; regime contrast and learned rule: gap sentences), law note per row, gap sentences, link to "Validation issues special to this method". Heading becomes the landmark "How we know the method works" |
| Stability (existing) | unchanged code; reading re-pinned |

`where-next`: the guide link no longer says it is the only place with intervals.

## 3. Other files

- `tests/unit/tutorial_semantics/conditional_effects.py`: re-pin every check; new checks for each
  new reading (projection covers its own truth coefficient by coefficient; spend interval contains
  0; refutation and sensitivity numbers; held-out slope interval contains 1; learned-rule interval
  above 0; trial slope interval covers -0.8); remove the private `_out_of_fold`/`_pieces`
  computation and the `UNPRINTED_DECIMALS` entries it backed; `REFIT_CELLS = ("refute", "stability")`
  in notebook order; `assert_protocol_recorded(NOTEBOOK, "protocol", protocol, curve, scored, ...)`.
- `docs/development/example-notebooks.md` (CE-S6): worked-examples rows "Conditional effects on a
  declared basis" (this page: EP curve and the TMLE projection), "Targeting curves" (unchanged),
  "External scores" (this page: `assess_score`), "Value of a learned treatment rule" (add this
  page's `LearnedRuleContrast`); a sensitivity-table row "a conditional effect curve or projection"
  (none runs on the curve; run the regime row on the decision's contrast, as this page does);
  drop the stale X88 sentence at L12-15 (X88 delivered; check `docs/roadmap-delivered.md`).
- `docs/examples/index.md` rows 31 and 208: the "curve has no confidence interval" description
  and the method list gain the projection with intervals.
- `docs/user-guide/conditional-effects.md:493`: the worked-example sentence names the projection.
- `tests/prose-report.md` refreshed; `tests.docs_impact` run and every listed page read.

## 4. Checks

- Fast tier for this page: `pytest tests/unit/test_documentation_runtime.py -k conditional-effects`
  and the slow refit test `-k conditional-effects -m slow`, plus
  `test_the_derived_refit_cells_are_the_reviewed_ones` by name, the link test, `tests.prose`,
  `render_for_reader_review.py` (main path at most 2,000), `execute_notebook.py --check`,
  `ruff format/check` on the notebook, `nox -s docs`.
- Non-refit cells under 60 s with `execute_notebook.py`; refit cells (`refute`, `stability`) under
  5 minutes.
- Reader review (the guide's persona review) since most readings are rewritten.
- Claim ledger in the PR body: each claim moved or dropped, with its reason (the "pooled outcome
  model misses the age pattern; the correction recovers it" claim, the hand-computed slope SE and
  group SE claims).

## 5. Witnesses

Docs-only part; the exact-law rule applies to the callback's relations. Each new relation must be
able to fail: the projection-truth check compares against a truth computed independently of the
fit (the basis evaluated on a grid), the spend check asserts the interval contains 0 and is
narrower than a stated width, and the sensitivity check asserts the robustness value is positive
and below 1 and the bound range brackets the estimate.

## 6. Rev 2: remediation of the plan review (`plan-c-review.md`)

| finding | resolution |
| --- | --- |
| B1 wrong null | `robustness_value(null_hypothesis=coupon_cost)` beside the default; the `omitted_confounding()` range printed and read against the cost; callback witness: the cost-null rv is strictly below the zero-null rv and equals the value recomputed with the cost |
| M1 stale numbers | every number re-probed on the schedule curve (first-half cutoff 60, net gain 0.068 (0.041, 0.094) against a true 0.050; `t_learner` now scores better than the curve and the reading says so; the held-out risk difference interval includes 0 and the reading says the score's calibration is not distinguishable from a constant on this draw). The cutoff rule becomes "the age before the curve first falls below the cost", which states the page's assumption that the effect falls with age and cannot jump to 80 on a wiggle at the far end (the old "oldest age above the cost" gave 80 in 13 of 200 swept draws); it gives the same cutoff on this draw |
| M2 evidence list | method-evidence table rebuilt from the reviewer's list: `ep-cate` (gap: 1,000 to 4,000 rows, other laws, ensembles), `ep-assessment`, `targeting-curves`, `score-assessment`, `conditional-projection` (incl. `modifier_stability`), `deterministic-point-treatment-regimes` (nearest for the rule contrast), `refuter-calibration-point` (nearest for refute), `learned-rule-contrast`/`learned-rule-ep`/`learned-rule-ep-declared` (gap: EP rule learner on a continuous net outcome), trial EP fixed size: no study (`ep-crr` measures the schedule) |
| M3 projection bound | the projection lesson adds `robustness_value()` and `omitted_confounding()` on `cate_projection[cos1(age)]`; the guide's new sensitivity row splits: EP curve and log-ratio projection none; difference-scale projection coefficient the bound |
| M4 simulated confounding | `scored.sensitivity.simulated_confounding(grid=...)` in its own refit cell in the sensitivity lesson; `REFIT_CELLS` updated |
| M5 word ledger | the ranking half of `score` moves into the held-out-score lesson; stand-in and score-equation detail go into Details dropdowns; the rule's overlap goes into the refutation lesson; the gate is run after every edit |
| m1 | decision 5's reason corrected: both read experimental; the learned rule uses all rows but estimates the average value of the fold rules |
| m2 | `max(1, 3 + floor(log2(n / 1000)))` |
| m3 | `modifier_stability()` included |
| m4 | the trial gets its own short `StudyProtocol`; "targeting" and "estimand" avoided or defined |
| m5 | Go deeper opens with refutation, sensitivity and "How we know the method works" |
| m6 | callback asserts `evaluate()` returns 4 columns |
