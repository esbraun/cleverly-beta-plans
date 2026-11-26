# Review of X121 part (c) plan rev 1 (`conditional-effects`)

Reviewed `rows/X121/plan-c.md` against cleverly-tmle `main` e671bb7c, the findings in
`reviews/ex-conditional-effects.md` and EC-21 and EC-50 of `rows/X122/reviews/ex-coverage.md`. Probe scripts
and logs: `/tmp/claude-0/review/r1.py` to `r5.py` (with `.log`), run in the notebook's namespace through
`/tmp/claude-0/probe/ns.py`, logistic learners, one thread.

**Verdict: revise.** Decision 1 (supported headline) and the projection truth are right. Fix one blocker
before implementing. The sensitivity reading tests the wrong null for the page's decision. Five major
items also need fixing: the held-out and decision probes were run on the old first-half curve, the
method-evidence list is wrong in four rows, the proposed guide row is wrong for the projection, the
regime row's `simulated_confounding()` is missing, and the main path has no word ledger.

## Findings

### B1 (blocker): the sensitivity checks the rise against 0, while the decision breaks even at the coupon cost

Decision 3 and the "What if a confounder is missing?" lesson run `robustness_value()` and
`omitted_confounding()` on `scored` and call it "the net-gain contrast". `scored` reports
`ate_regime[rule vs no coupon]`, which is the **rise** in purchases. The rule pays only while the rise
exceeds the coupon cost of its customers (`coupon_cost` = 0.0456 at cutoff 54, 0.0530 at cutoff 60). The
default `robustness_value()` measures the confounding needed to push the rise to 0, so it overstates
how robust the decision is:

| first-half curve | rv to 0 (rva) | rv to the break-even, `null_hypothesis=coupon_cost` (rva) |
| --- | --- | --- |
| current cv fit, cutoff 54 (`r1.log`) | 0.140 (0.116) | 0.088 (0.063) |
| plan's schedule fit, cutoff 60 (`r5.log`) | 0.135 (0.111) | 0.078 (0.053) |

The plan would publish 0.140 as the robustness of "send coupons by the rule". The supported claim is
0.088 or 0.078. Fix: call `scored.sensitivity.robustness_value(estimand=..., null_hypothesis=coupon_cost)`,
and print the `omitted_confounding()` range minus `coupon_cost` so the reader sees the net-gain range.
Read the robustness value as a floor, following the guide's omitted-variable rule. In the callback, assert
that the break-even rv is below the rv to 0, and that the bound's lower end minus the cost is positive
(or negative, as measured). That second check is a witness that fails if the cost is dropped. The
plan's §5 witness ("the bound range brackets the estimate") cannot fail for this reason.

### M1 (major): the held-out and decision numbers were measured on the curve the plan replaces

`ns.load()` runs the current notebook, so every probe in §0 on `scored`, `held_out` and `first_curve` used
the cv, pooled first-half fit (cutoff 54). These are `refute`, `robustness_value`, `omitted_confounding`,
`support()`, `assess_score` and `compare="spend"`. Decision 1 moves the first half to the schedule
(§2 `score`: "first half now at 5 waves"). On that configuration (`r3.log`, `r5.log`):

- The first-half cutoff is **60**, not 54. The true break-even is 51. Net gain is 0.068 (0.041 to 0.094)
  against a true 0.050, and the coupon cost is 0.053.
- `assess_score`: risk difference -0.0069 (-0.0143, 0.0005). The interval now **includes 0**, so a reading
  that the score beats the best constant has no support on this draw. The calibration slope is 0.81
  (0.51, 1.12) and still contains 1. AUTOC is 0.080 (0.049, 0.111).
- On the full data, `risk_comparison()` gives `t_learner` -0.0273 **below** `curve` -0.0260. The current
  `assessment-reading` sentence "the curve scores clearly lower than ... `t_learner`" flips. Per-arm
  logistic outcome models already see the age slope, which is the cost Decision 1 names. The
  calibration slope is 0.91.

Fix: re-run every probe in §0 on the proposed page before choosing readings and witnesses. Restate the
readings that change: the T-learner comparison, the held-out risk difference, and the cutoff and true
break-even in `title`, `score-reading` and `interpret`. Drop any witness that the new draw breaks. The
plan already lists the slope-contains-1 witness, which holds.

### M2 (major): corrections to the method-evidence list (row check 8)

These study pages are registered under `docs/technical-reference/method-evidence/`:

| fit on the page | study page | plan said | correction |
| --- | --- | --- | --- |
| headline EP curve at the schedule | `ep-cate.md` | `ep-cate` | right. Gap sentence: the study measured n = 1,000 to 4,000 (k = 3 to 5) on hte3 laws with continuous outcomes and ensemble learners. The page's k = 6 at 8,000 rows, binary outcome and logistic learners were not measured, and the label key holds neither n nor the learner. The label rests on conditions C1 to C6 that the user judges. Say that in plain words |
| trial EP, log ratio, `size=1` | none | `ep-crr` | wrong. `ep-crr` measures the **schedule**. `ep_status` says that no registered study measures the log-ratio EP curve at a fixed size. Write a gap sentence and name `ep-crr` as the nearest study |
| curve checks (`calibration`, `risk_comparison`, `stability`) | `ep-assessment.md` | same | right (k = 4 at n = 2,000, another law) |
| `modifier_stability` on the additive projection | `conditional-projection.md` | not listed | add it |
| ranking, `targeting_curve` and `compare=` | `targeting-curves.md` | same | right. The paired difference reads `experimental` for a binary outcome. Say so |
| held-out score `assess_score` | `score-assessment.md` (and `score-assessment-compositions.md`) | "if one is registered" | it is registered and reads `supported`. Its limits say n = 2,000 and parametric or spline nuisances |
| TMLE projection, coefficients, test and band | `conditional-projection.md` | same | right. The band's summary note cites a registered band study. Link the one the reference names (`default-simultaneous-bands.md` or the projection page itself) |
| regime contrast `scored` | `deterministic-point-treatment-regimes.md` (nearest) | gap sentence | name it as the nearest study and state the difference the label prints ("differing on family"): that study uses exact treatment probabilities |
| learned-rule contrast | `learned-rule-contrast.md` (T44, plug-in rule beside known regimes, binary outcome), `learned-rule-ep.md` and `learned-rule-ep-declared.md` | gap sentence | link these as the nearest studies. The gap: an EP rule learner beside a known regime, on a continuous net outcome. Even the plug-in rule on `net` reads "Nearest row: T44.stacked, differing on outcome" (`r4.log`) |
| `refute` on `scored` | `refuter-calibration-point.md` covers point-treatment verdicts only | "no study backs one" | right. Link it when saying that no verdict prints |

### M3 (major): the proposed guide row and the "curve has none" sentences are wrong for the TMLE projection

`validation-methods.md` "Regime, shift, and MSM parameters" derives the omitted-variable bound for the
difference-scale `cate_projection[term]` (axis `effect_modification`) as well as for regimes. A log-ratio
coefficient refuses with `implementation_gap`. The EP curve's own refusal says so ("Fit
ConditionalContrast(..., model=curve.model.basis) with method='tmle' and run robustness_value on that
fit"). On the page's projection, `robustness_value(estimand="cate_projection[cos1(age)]")` gives rv 0.091
(rva 0.074), and `omitted_confounding` gives 0.0687 to 0.1327 at 0.03 (`r1.log`).

- The §3 sensitivity-table row "a conditional effect curve or projection (none runs on the curve; run the
  regime row ...)" misstates the projection. Write two rows. The EP curve has no bound and refers to the
  projection on its basis. The difference-scale projection takes `omitted_confounding()` and
  `robustness_value()` on a coefficient. The log-ratio projection refuses.
- On the page, scope "the curve has none" to the EP curve and point to the projection lesson. "The
  effect falls with age" is half the page's conclusion. Under the checks rule, the cos1 bound adds to that
  conclusion, so print it in the projection lesson (one line, no refit) and summarize it in `interpret`.

### M4 (major): the regime row's `simulated_confounding()` is missing

The guide's sensitivity row for "a regime ..." names `omitted_confounding()` on the contrast **and**
`simulated_confounding()` where the intervention has a known density. A known deterministic `Rule` has
one. `scored.sensitivity.simulated_confounding(estimand=..., grid=ConfounderStrengthGrid(treatment=(0,
0.1, 0.2), outcome=(0, 0.2, 0.4)))` runs 9 cells in 1.9 s (`r2.log`). Binary strengths must lie in
[0, 0.5]. Add it to the sensitivity lesson as a refit cell, add it to `REFIT_CELLS` in notebook order,
and put its assertions in `check_refits`. Read it with the row's caveat: the surface is not a bound, and
a treatment-only cell measures misclassification. Alternatively, record in the plan a true reason it
does not apply.

### M5 (major): no word ledger for a page at 1,977 of 2,000 (row check 6)

The main path gains a `protocol` cell and its reading, an overlap reading that names the model, label
sentences, the cv and pooled sentence, the pointer to the interval lesson, model checks with a
calibration figure, the rule's own overlap, the learned-rule pointer, and refutation and sensitivity
findings in `interpret`. That is plausibly 150 to 250 words. The cuts named (pooled-model lesson,
hand-computed SE claims, overlap bullet, shorter `estimate-heading`) are not counted. Fix: give a
per-cell before and after count from `render_for_reader_review.py`. Cuts that fit the guide:

- Move the ranking half of `score` (the `targeting_curve` code and the AUTOC paragraph of `score-reading`,
  about 90 words) into the "Check the score on held-out customers" lesson, beside `assess_score` and
  `compare="spend"`. That groups the held-out score checks, and `title` does not quote the AUTOC.
- Put the stand-in explanation in `assessment-heading` and the score-equation reading in Details
  dropdowns, which the gate does not count.
- Move the rule's overlap (`scored.diagnostics.support()`) into the refutation lesson, which already
  reads `scored`.

### m1 (minor): Decision 5's second reason is wrong, and the two estimands differ

"Because the learned-rule fit reads `experimental`" does not separate the two routes: the hand split's
`scored` also reads `experimental`. Keep the first reason. Add that `LearnedRuleContrast` estimates the
average value of the rules learned in each fold, not the value of one rule a team can deploy. Its truth is
at most the best possible 0.054, while the estimate is 0.070 (0.052, 0.089), so the reading must not
present 0.070 as near the truth. The net-outcome construction itself is right:
E[net(d)] − E[net(0)] = rise − 0.08 P(d = 1). The `q_bounds=(-0.08, 1.0)` cover the outcome's range, and
there is no hidden refusal. Sensitivity is unavailable on this stacked report, so say so in one sentence
if the reading needs it.

### m2 (minor): write the schedule as the study declares it

At n = 8,000 and 4,000 the plan's `3 + int(np.log2(n / 1000))` equals the study's
`max(1, 3 + floor(log2(n / 1000)))` (`tests/studies/ep_cate.py:164`): it gives 6 and 5. Below
1,000 rows it differs, because `int` truncates toward zero (at n = 500 it gives 3, the study 2). The
`max(1, ...)` guard is also missing. The library cannot catch this: any callable size reads "schedule"
(`ep.py` `mode`), so the label reads `supported` for any callable. Readers copy the cell, so write
`size=lambda n: max(1, 3 + math.floor(math.log2(n / 1000)))`.

### m3 (minor): CE-M5's `modifier_stability()` is left conditional

The fast-tier budget allows it. The non-refit cells get faster under Decision 1 (`calibration` 2.6 s
and `risk_comparison` 1.8 s on the schedule fit, against 18.4 s for the cv `assessment` cell). The new
cells total about 6 s plus 7.4 s for `modifier_stability`. Include it, as CE-M5 asks.

### m4 (minor): dropped parts of findings

- CE-P1: "also give the trial section its own record, or say it reuses none" is not addressed.
- CE-S3: the first uses of `targeting` (`score-reading`) and `estimand` (`targeting-reading`) have no plain
  definition. The render report still lists them.

### m5 (minor): order of the Go deeper lessons

The outline lets "Try to break the result", "What if a confounder is missing?" and "How we know the
method works" **open** "Go deeper". The plan opens with the projection lesson and leaves `method-evidence`
after the trial. Put refutation and sensitivity first and method-evidence next. Each reading quotes only
its own section, so the order costs nothing.

### m6 (minor): projection truth, constant column (row check 5)

The target is right. Age is U(18, 80), the tech-ref target is the unweighted least-squares projection
under $P_V$, and $\tau$ depends on age alone, so least squares on a fine uniform grid is $P_V$. The
result is 0.1096, 0.0871, 0.0095, -0.0043, and every coefficient interval covers it. However,
`Cosine(["age"], 3).evaluate(grid, by_age)` already returns 4 columns with the constant first. "Least
squares ... with an intercept" invites a second constant column. `lstsq` would then return the
minimum-norm split of the intercept and a wrong truth. State in the callback that `evaluate` supplies
the constant, and assert `X.shape[1] == 4`.

### nits

- §3: the worked-examples rows "Conditional effects on a declared basis", "Targeting curves" and
  "External scores" already exist (`example-notebooks.md` L405 to L407). Update them; do not add them. X88
  is not in `docs/roadmap-delivered.md` (only in the plans archive). Drop the stale sentence because no
  open item matches it, and do not cite the private archive.
- Decision 4: "estimating a known propensity does not lose efficiency" is right for a model that contains
  the truth (here the constant 0.5). Say "loses nothing and can sharpen the estimate when the outcome
  model is wrong", which is the stronger true statement.

## Row checks with no finding

- **1. Decision 1.** Right on the merits. `ep_status` reads `supported` only for
  `("difference", "schedule", "curve")` with `outcome_by_arm=True`, no declared learner and no extras. The
  schedule has EPL Theorem 5 behind it and cross-validation has none. RMSE is similar across data seeds
  2 to 5. The schedule matches at this page's sizes (m2 covers the form). The plan rightly keeps the
  trial off the schedule: at 2,000 rows the schedule fit reads `supported` and gives 1.77 at severity 0.
- **2.** The regime bound is derived (`validation-methods.md` L972ff). Running the checks on `scored`
  rather than `ATE()` is the right target for the decision, apart from B1, M3 and M4.
- **3.** The reason is correct and correctly scoped (nit only). Declared probabilities do turn both trial
  fits `experimental` (`p5.log`). The trial log-CRR truth is exactly −0.8 severity, so the slope truth
  −0.8 is the projection's own.
- **7.** Fast tier: credible, under 30 s for the non-refit cells. Refit: `refute` 15.8 s,
  `simulated_confounding` 1.9 s and `stability` on the schedule curve, well under 5 minutes. Re-time
  `stability` after the switch.
