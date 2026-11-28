# X122 (a) plan review: exact event times and competing risks (plan rev 1)

Verdict: **amend then implement.**

Counts: 2 blockers, 5 majors, 9 minors, 4 nits.

Reviewed against cleverly-tmle `454e38a` (HEAD of `claude/project-thread-33ha67`). Scratch probes
are in `/tmp/claude-0/x122a-review/` (`mc.py`, `sweep.py` with `summ.py`, `sweep2.py`, `page.py`,
`ev.py`, `ref.py`, `any.py`). Every number below comes from one of them, or from the plan author's
`/tmp/claude-0/x122a/gen.py` quadrature.

Note on the worktree: `git status` in cleverly-tmle shows implementation already under way and
uncommitted: `src/cleverly/datasets/relapse.py` and `tests/unit/test_datasets_relapse.py` are
untracked, and `docs/examples/plots.ipynb` and `src/cleverly/datasets/__init__.py` are modified.
This review judges the plan. Where it used that code (check c), it says so.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `continuous_bootstrap_support` at `src/cleverly/survival/result.py:562`; "measure both and set neither label" at about `:570` | verified (def at 562, the sentence at 569 to 570); it returns `experimental` unconditionally |
| The law equals the `plots.ipynb` `exact-curve` cell (`risk_score ~ N(0,1)`, `expit` offer, the two log-linear cause hazards, dropout at 0.15) | verified against the cell source at HEAD |
| Truths: relapse risk at 3 is 0.2126 (offered) and 0.4251 (not offered), difference -0.2125; RMST difference at 3 is 0.556; RMTL relapse difference -0.421; death difference at 3 -0.0586; relapse RR at 3 0.500 | verified twice. Quadrature (`gen.py`): 0.21258, 0.42509, RMST diff 0.55602, RMTL diff -0.42102, death diff -0.05857. Independent Monte Carlo (`mc.py`, 4,000,000 draws per arm, potential event times by arm): 0.2124 (se 0.0002), 0.4251 (0.00025), difference -0.2127 (0.00032), RMST difference 0.5572 (0.00073), RMTL difference -0.4214 (0.00065), death difference -0.0590 (0.0003), RR 0.4996. Every quadrature truth is within 1.6 MC standard errors |
| Death-prevented truths 0.2357 and 0.4991 (`1 - E exp(-h_relapse t)`) | verified: quadrature 0.23574 and 0.49913; MC 0.2355 and 0.4989 |
| Cause symmetry under the offer | verified: offered relapse and death risks are both 0.2126 at 3 and 0.1213 at 1.5 |
| Study route fits in about 3 s and all 25 rows read `supported`; event shares 0.495 and 0.737 | verified: 3.6 s, `{'supported': 25}`, shares 0.495 and 0.737 (`page.py`) |
| Page-draw estimates: relapse diff at 3 -0.160 (-0.225, -0.094); at 1.5 -0.169; death diff at 3 -0.005 (-0.070, 0.060); RR 0.606 (0.491, 0.748); RMST diff 0.407 (0.249, 0.565); RMTL relapse diff -0.393 (-0.521, -0.264) | verified (`page.py`) |
| "Every interval covers its truth" | **wrong** for the 25-row frame: `rmst_regimen[offered @ t=3]` = 2.1788 (2.0601, 2.2876) against the truth 2.3021 (minor 2) |
| Simple differences: relapse -0.039, death -0.108; mean risk score +0.46 and -0.43 | verified: -0.0387, -0.1084, 0.458 and -0.433 |
| E-value point 3.78, limit 2.94 | **wrong** for seed 2026: `EValue(rr_regimen[...relapse @ t=3], point=2.69, limit=2.01)` (`ev.py`); by hand, 1/0.6057 + sqrt(1/0.6057 (1/0.6057 - 1)) = 2.688. The plan's figures come from another draw, probably `probe5.py`, whose default seed is 11 (minor 1) |
| Refutation: placebo passes (mean -0.0028), noise has no verdict, subset fails (spread ratio 0.578, p = 0.0061) | verified (`ref.py`, 167 s on this machine against the plan's 146 s; inside the 5-minute refit limit). The chi-square-19 reference gives a two-sided p of 0.0061 at rho 0.578 |
| The page fit is inside the refuter calibration scope (two causes, n of at least 1,000, defaults, R = 20, share inside 0.4336 to 0.7946) | verified: the verdict prints, and the scope is at `refuter-calibration-continuous-survival.md` "Result" |
| Deaths as dropouts: risks 0.467 and 0.291; one-cause RR `experimental`, risks and difference `supported` | verified (0.4669 and 0.2906). The plan leaves open whether the offered interval covers: it misses, lower limit 0.2358 against 0.2357 (major 3) |
| `simulated_confounding` is not a qualifying check because the E-value reads the fit (checks rule) | the rule is applied correctly (`example-notebooks.md` "Which checks a page runs") |
| Bootstrap: 500 in-sample refits take about 6 minutes in an ordinary cell, over the 60-second rule | consistent with the plan's own 15 s for 20 refits. A bootstrap fit is not a refit cell (`example-notebooks.md` "Refit cells and the slow tier"), so the 60-second limit applies |
| Default models "three Cox regressions ... logistic for the offer" | three Cox models (`cox.py:796`, `default_library`); the treatment library is a main-terms logistic plus three lasso penalties (`engine.py:342`), see nit 3 |
| Band reads `experimental`; the study route carries it | verified: `SimultaneousBands(rows=12, ..., experimental)` |
| `plots` switch keeps the frame bit for bit | verified on the uncommitted module: `make_relapse_times(n=1000, seed=s)` equals the `gen.draw` construction (columns, values, dtypes) for seeds 3, 2026 and 0. In the modified notebook only the `exact-curve` source changed, and no cell's text output changed |

## Findings

### B1 (blocker). "Leaves death by year 3 about unchanged" is false for the simulated law

Evidence: the true death difference at 3 is -0.0586, a 5.9-point fall (`gen.py`: -0.058572; MC
-0.0590). The page's estimate is -0.005 with interval -0.070 to 0.060. Over 70 draws the death
difference is unbiased (bias 0.0009, coverage 0.914, `sweep2.py`). The draw is simply far from the
truth, and the interval is wide enough to hold no effect and the true 6-point fall alike. The
"At a glance" text and the `estimate` reading would therefore tell the reader something the page's
own truth table contradicts. That misreads absence of evidence as evidence of no effect.

Remediation: write that the data cannot tell whether the offer changes the risk of death by year 3.
The interval runs from a 7-point fall to a 6-point rise, and the true change in this simulation is
a 5.9-point fall. Do not use "about unchanged", "no effect" or "leaves death alone" anywhere,
including `interpret`. In the callback, assert that the interval contains both 0 and the truth, so
that this reading is pinned.

### B2 (blocker). The refutation reading rests on coverage, which cannot support it, and the callback gate passes for that wrong reason

Evidence: the plan reads the subset failure as "the known false-failure rate" because "the
estimate covers its truth here". `check_refits` asserts that coverage as "the claim the reading's
false-failure sentence rests on". But the subset rule tests whether the standard error matches the
refit spread, and one draw that covers its truth says nothing about that. A standard error that is
too large, which is the direction this failure points (refit SD 0.0126 against an expected 0.0218,
rho 0.578, `ref.py`), makes coverage more likely, not less. So the gate passes whatever the truth of
the claim.

Row check (b): the study page does not print the distribution of rho for correct fits. Under its
chi-square-19 reference, a correct fit's rho lies between 0.685 and 1.315 in 95% of draws (scipy
`chi2.ppf`). The study measured a false-alarm rate of 0.080 to 0.095 on another law
(`refuter-calibration-continuous-survival.md`, "Result"), so the null spread is somewhat wider than
the reference. A rho of 0.578 is outside the reference band but within what a slightly overdispersed
null produces.

On this page's law, my sweep finds the reported standard error close to the spread of the
estimates, slightly conservative if anything. Over 90 draws the relapse difference at 3 has a mean
SE of 0.0338 against an empirical SD of 0.0314 (ratio 1.08), bias 0.0001 and coverage 0.978
(`sweep.py`, seeds 100 to 189). Over 70 other draws the ratio is 1.11 and coverage 0.971
(`sweep2.py`, seeds 300 to 369).

What the reading may claim:
- the subset test fails on 8 to 9.5% of correct fits in its calibration study, on another law;
- this failure says the refits varied less than the standard error predicts, which would point to
  an interval wider than needed, not too narrow;
- a page probe of this law (committed under `reviews/notebook-review/probes/exact-event-times/`,
  at least 60 draws) finds the standard error about equal to the estimates' spread. Quote it under
  `UNPRINTED_DECIMALS` and assert it against the probe log, as `example-notebooks.md` "Rules for
  markdown cells" requires.

What it must not claim: that this failure *is* a false alarm; that covering the truth shows the
standard error is right; or that 1 in 11 is the rate on this law.

Remediation: rewrite the reading as above, add the probe, and replace the coverage assertion in
`check_refits` with assertions on the probe's SE ratio (and on rho < 1, the direction the reading
names).

### M1 (major). The identification conditions miss positivity for staying in follow-up

Evidence: plan section 2, `identify`, lists exchangeability, treatment positivity, independent
censoring, and consistency with no interference. A risk by year 3 under censoring also needs every
patient, in each arm and at every risk score, to have a nonzero chance of staying in follow-up
until year 3. The engine divides by $\hat\pi(a \mid L)\hat S_c(t^- \mid a, L)$
(`continuous-time-survival.md`, the `support()` row). The plan prints the censoring quantiles in
`assessment`, but the condition that they check is not listed. CLAUDE.md requires that a condition
a claim needs stays in the text.

Remediation: add "every patient, offered or not, has some chance of staying in follow-up through
year 3 (the data can check this: the follow-up panels of the overlap figure)". Also state that the
competing-risk risk needs no assumption about how relapse and death depend on each other, which
sets up the deaths-as-dropouts lesson.

### M2 (major). The any-event lesson misses its truth on this draw and does not plan for its label

Evidence (`any.py`): for the offered arm, `result.contrast(lambda v: v[0] + v[1], ...)` at 3 gives
0.4979 (0.4409, 0.5550) against the truth 0.4252, so the interval misses. Not offered gives 0.6623
(0.6122, 0.7125) against 0.6962, which covers. Both rows read `experimental`. The plan says "with
the truth" and pins neither the miss nor the label. `example-notebooks.md` (rules for markdown
cells) requires a 60-draw sweep before a miss is called sampling variation, and requires a
`result.contrast` row to be read with the label it prints.

Remediation: either drop the lesson (`any-event` is not in the scope's list), or keep it with:
- a probe of at least 60 draws of this contrast's coverage. RMST of the offered arm, which is the
  same quantity integrated, covers in 69 of 70 draws (`sweep2.py`), so a nominal result is likely;
- a reading that names the miss and the `experimental` label;
- callback assertions of both.

### M3 (major). The deaths-as-dropouts draw misses its own truths, and its difference matches the other estimand

Evidence: the one-cause risk of the offered arm at 3 is 0.2906 (0.2358, 0.3522) against the
death-free truth 0.23574, so the interval misses, by 0.0001. Printed at three decimals, it reads
"0.236" against "0.236". The one-cause difference at 3 is -0.1763 (-0.2523, -0.1003) against its
own truth -0.2634, so that interval misses too. It does contain the competing-risk difference
-0.2125. A reader comparing differences would conclude the reverse of the lesson.

Over 90 draws the one-cause fit is unbiased for the death-free quantity: offered risk bias -0.0001
with coverage 0.956, not-offered bias 0.0018 with coverage 0.956, difference bias -0.0019 with
coverage 0.978 (`sweep.py`). So the misses are this draw, not the method. The plan's parenthesis,
"the method's dropout model must absorb that", is also misleading. Death plus dropout has hazard
0.15 + exp(-2 - 0.5x - 0.5a), which no Cox model fits exactly. The fit stays consistent because the
relapse hazard model is correctly specified (double robustness), not because the dropout model
absorbs anything.

Remediation:
- Print and read the arm risks, not the difference. Show four decimals for the offered risk, or
  state the miss outright.
- Cite a committed 60-draw probe for the death-free estimand's coverage, and say the miss is this
  draw.
- Replace the parenthesis with the double-robustness reason, or drop it.
- Say once that the death-free truth assumes removing death leaves each patient's relapse hazard
  unchanged, an assumption no data can check.
- Assert the misses in the callback.

### M4 (major). The page invents a scenario and a new `StudyProtocol` instead of joining the health program

Evidence: `docs/README.md` "The examples contract" (lines 39 to 41) says a new tutorial joins the
care-transition program "unless the method needs a law that the program lacks". The protocol step
of `example-notebooks.md` says to start from `navigation_protocol()` or
`longitudinal_navigation_protocol()` and to "Write a new `StudyProtocol` only when neither helper
fits the design". The program already has discharge, readmission and death after discharge
(`longitudinal-survival.ipynb` uses `longitudinal_navigation_protocol()`). The plan writes
`relapse_program_protocol()` from scratch and gives no reason. Part (f)'s plan took the same point
as a major and derived its helper with `replace`, citing `team_readmission_protocol` as the
precedent (`plan-f.md:21-22`).

Remediation: frame the page in the program, for example "navigation offered at discharge;
readmission, or death before readmission, in exact years". Build the helper as
`replace(longitudinal_navigation_protocol(), ...)`, and assert `changed_fields` in the callback. The
frame stays bit for bit the same (event codes 1 and 2, columns `offered` and `risk_score`), and the
tutorial passes its own `causes=` labels, so `plots` is untouched. If the plan keeps the relapse
story, it must state in the plan and in `docs/README.md` which law the program lacks. I found none.

### M5 (major). The doc page list is conditional where the contract makes it mandatory

Evidence:
- `docs/README.md` lines 22 to 37 hold the method-entry-to-tutorials table, and it has **no row**
  for `continuous-time-survival.md`. The contract says every method entry has a tutorial and that
  they "link to each other in both directions" (lines 17 to 19).
- The plan makes both the README row ("check") and the technical entry's link to the tutorial
  ("if `tests.docs_impact` lists it") conditional.
- `tests/docs_map.py:528-539` (the continuous-time area) has `see=(UG + "survival-competing-events.md",)`
  with no notebook. Dataset modules map to their own small areas (`docs_map.py:680-697`), not to the
  survival area the plan names.
- `docs/user-guide/survival-competing-events.md:12` sends competing-risk readers only to
  `longitudinal-survival.ipynb`.

Remediation: make these unconditional:
- a row in `docs/README.md`: continuous-time survival → plots, exact-event-times;
- a link from `continuous-time-survival.md` (its Evidence section or first paragraph) to the
  tutorial;
- the notebook added to the continuous-time area's `see=`;
- `datasets/relapse.py` in a dataset area whose `see=` names the notebook (following
  "heart-failure data");
- a link in `survival-competing-events.md` for exact times.

### Minor

1. **The E-value numbers are wrong.** Seed 2026 gives point 2.69 and limit 2.01, not 3.78 and 2.94
   (`ev.py`). Fix sections 0 and 2. The reading must also carry the two conditions the tool prints:
   the unmeasured confounder does not affect leaving follow-up given the offer and risk score, and
   the confidence-limit E-value is descriptive (`limit_descriptive True`; `validation-methods.md`
   E-value table). Put both in the new sensitivity-table row.
2. **"Every interval covers its truth" is false.** It fails for `rmst_regimen[offered @ t=3]`:
   2.179 (2.060, 2.288) against 2.302. The planned prints (`rmst(..., versus=...)`) show only the
   difference, which covers. If any cell prints the arm levels, read the miss; offered RMST covers
   in 69 of 70 draws (`sweep2.py`). Correct the section 0 sentence.
3. **"A fifth of the true" is a multiplier on a draw-specific ratio.** Over 90 draws the simple
   relapse difference averages -0.0883 (SD 0.0263), about 0.42 of the truth. Only 17% of draws come
   as close to zero as -0.06 (`summ.py`), and the callback relation (above half the truth) holds on
   71%. `example-notebooks.md` says to quote the printed numbers with no multiplier. Do so, and say
   that part of the gap also comes from patients who left follow-up being counted as event-free.
   In the large sample, censoring moves the simple difference from -0.1006 to -0.0887 and
   confounding moves it from -0.2127 to -0.1006.
4. **The simulated-confounding sentence states an unprinted probe result.** It says the planted
   factor barely correlates with the offer, which depends on the grid. The plan quotes "at most
   0.5", but `probe5.py` ran treatment strengths up to 1.0. Use the rule's form instead: name the
   check in one sentence and link `point-treatment-tmle.ipynb`. Otherwise cite a committed probe in
   `UNPRINTED_DECIMALS`.
5. **The truth tests may share the module's `_rates` with the truth.** If the Monte Carlo test
   draws potential times through the module's `_rates`, a wrong coefficient there passes both the
   quadrature and the Monte Carlo test. Draw the Monte Carlo potential outcomes from the copied
   inline `plots` construction, with the offer forced to each arm. That ties the truth to the
   generator the frame test pins.
6. **The `plots` reading should name the generator.** The data-step rule in `example-notebooks.md`
   says "Name the generator in the reading", but the plan changes only the cell's data lines. Add
   `make_relapse_times` to `exact-curve-reading`. This is a markdown edit, so the stamp is
   unaffected.
7. **The word budget is tight.** Twelve main-path sections, with refutation and its new
   probe-based reading on the main path, are close to the 2,000-word cap. Decide now that
   Refutation opens Go deeper if the measure fails, as the outline rule allows, rather than
   trimming conditions.
8. **The callback should pin the band label and the any-event label.** Pin
   `result.simultaneous.label == "experimental"`. Pin the any-event label if the lesson stays
   (M2).
9. **The continuous-time sensitivity row should say what `simulated_confounding()` reads here.**
   The new row in `example-notebooks.md` should say that it runs on this fit (descriptive; the
   capability row at `continuous-time-survival.md`), so that a later page knows the checks-rule
   condition is what excludes it.

### Nits

1. The uncommitted module names `RELAPSE_ARMS` and `RELAPSE_CAUSES` where the plan says `ARMS` and
   `CAUSES`. Align the plan or the code.
2. The hook: the bootstrap studies "measure both and set neither label" (`result.py:569-570`).
   The roadmap sentence should say the future lesson still reads `experimental` unless X6 changes
   the label.
3. "logistic for the offer": the default is a main-terms logistic and three lasso logistics,
   chosen by cross-validation (`engine.py:342`).
4. `relapse_times_truth` refuses a restricted cut-off that is not a horizon, but the engine accepts
   one past the last target time (`continuous-time-survival.md`, the functionals limits). The
   refusal is fine for this page. Say in its docstring that it is the generator's choice.

## Section 6 answers

1. **n = 1,000.** Keep it. The verdict scope requires n of at least 1,000, all 25 rows read
   `supported`, and the refutation took 146 to 167 s. At 2,000 it would pass the 5-minute refit
   limit. Dropping tests would lose the calibrated subset reading, and the noise test has no verdict
   anyway.
2. **Moving `plots` to the module.** Move it. The scope names the move (`scope.md` part (a)), the
   frame is bit for bit the same, and no text output changes (verified on the uncommitted edit).
   Own-one-notebook still applies: make sure no open thread owns `plots.ipynb`, and touch only the
   `exact-curve` lines and the generator name in its reading (minor 6).
3. **Is the E-value enough?** Yes, by the checks rule: it is the sensitivity output that reads the
   page's own fit, so the near-null surface does not qualify. Read it with its conditions and the
   descriptive limit (minor 1), and state the refused bounds in one sentence.

## Row checks

- (a) Truths are confirmed by independent Monte Carlo (Verified table). The page fit was re-run
  because the E-value, coverage and one-cause numbers needed it, which found B1, M2, M3 and minor 1
  and 2.
- (b) See B2. The reading is honest only if it reports the study's rate as another law's, gives
  the direction of the failure, and rests the claim that the standard error is fine on a probe of
  this law, not on coverage.
- (c) Safe and in scope. The frame is bitwise equal for seeds 3, 2026 and 0, and the uncommitted
  `plots` edit changed only the `exact-curve` source and no text output.
