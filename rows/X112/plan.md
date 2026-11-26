# X112 plan, parts (a) and (b), rev 2

Row: X112 "User guide: analyses over time and survival". This plan covers part (a), the false
sentences, and part (b), the continuous-time survival surface. Parts (c) to (g) get their own plans
after (a) and (b) merge.

Base: cleverly-tmle main `045cde7ea`, worktree `/home/user/wt-x112`, branch `claude/x112-a`.
The review (`reviews/ug-time.md`) ran at `d30703e`. Every finding below is re-checked at
`045cde7ea`, and line numbers are at that commit. Probes ran with
`PYTHONPATH=/home/user/wt-x112/src /home/user/cleverly-tmle/.venv/bin/python` on the page's own
continuous-time example: n = 1,000, two causes, default libraries, `random_state=0`.

## Rev 2 (after `plan-review.md`, verdict revise)

Every blocking and should-fix finding is adopted:
- 1-3: S-3 now also names the exact-time refusal (X6) and links the C-TMLE and DR-TMLE owners.
- 4: the grid figure is drawn on the `RegimeMean` fit `risks`, called as
  `cleverly.plotting.curve`, and described as drawn. It says a `RegimeContrast` fit draws only
  differences.
- 5: the refute example uses two refits and prints `summary()`. It states 60 default refits, the
  study's scope in summary, and the subset false-alarm rate.
- 6-7: the label table lists only the cases the page meets. One sentence covers every other
  change from the defaults, with pointers to `support.reason` and the owner's Evidence section.
  The share is pooled over kinds of event, and the floor is 0.246 on `variance_rel_sd`.
- 8: the S-4 table adds only `curve`, `contrast`, `to_frame` and `to_dict`. It says `contrast`
  always reads experimental, and that `rr_regimen` reads supported only with one cut-off.
- 10: the hazard-model subsection adds the CoxHazard-only rule, "may warn", both remedies, and
  that the default library also covers censoring.
- 9 (nit): the restricted-mean figure is dropped.
- 12 (nit): checks use the exact runtime test ids.
- 8 (nit, `ContinuousSurvivalResult.ratio` docstring): the docstring is stale; it goes to X124.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `scope.md`, `reviews/ug-time.md` | the parts and findings. The review file has no body for S-3 or L-1; both are rebuilt below from the scope line and a page read |
| `CLAUDE.md`, `docs/development/writing-for-readers.md` (including "Facts a reader page borrows"), `docs/development/contributing.md` ("Write documentation") | the reader rules, the borrowed-facts owners, the prose procedure |
| `docs/user-guide/survival.md` (840 lines), `docs/user-guide/longitudinal.md` (1,098 lines) | the two pages |
| `docs/technical-reference/continuous-time-survival.md`: "Initial fits" `:35-52`, "Assessment" `:397-456`, "What is refused" `:597-622`, "Evidence" `:624-` | owner of the assessment rows, refusals and label rules |
| `src/cleverly/survival/result.py:28-160, 400-470` | the label constants and reasons (`MEASURED_EVENT_SHARE`, `MEASURED_N`, `IN_SAMPLE_N`, `FUNCTIONALS_N`, `MEASURED_REL_SD`, `RESTRICTED_EVENT_SHARE`, `CAUSES_N`, `RATIO_REASON`) |
| `src/cleverly/survival/cox.py:177-215, 446-470, 603-640` | `CoxHazard`, `StratifiedNelsonAalen`, `select_hazard`, the separation warning |
| `src/cleverly/plotting/__init__.py`, `cleverly.plotting.curve` docstring | `measure=`, `band=` |
| `docs/technical-reference/scope-and-refusals.md:792, 805-821`; `longitudinal-tmle.md:383-388` | `eliminate=` refusals |
| `tests/unit/test_documentation_runtime.py:25-60, 141-170, 310-311` | page fences run as written; `Shrink` touches only `n=` of `make_*` and `density_bins=`, so the hand-built n = 1,000 frame on this page runs at full size |

## 1. Part (a): false or misleading sentences

### S-1 `assess()` paragraph (`survival.md:281-286`): holds

- Page: "The refutation tests and the sensitivity analyses for an unmeasured confounder do not run
  on this fit yet ... The one exception is the E-value".
- Probe: `exact_risks.assess()` returns 16 rows. `refute` and `truncation_curve` are `deferred`
  (refute needs an explicit estimand; the curve needs `include_refits=True`), `simulated_confounding`
  and `evalue` are `deferred` until given their arguments, and the omitted-variable, marginal-bound
  and missingness rows are `unavailable` with a reason. `refute(estimand="ate_regimen[treated vs
  control, relapse @ t=2]", tests=("placebo",), n_replicates=2)` ran in 4.3 s and printed a
  descriptive row (`passed=None`). `truncation_curve()` ran in 5.9 s.
- Owner: the assessment table at `continuous-time-survival.md:407-420`.
- Edit: replace `:283-286` ("The refutation tests ... shows.") with two sentences: refutation
  (placebo, random common cause, subset), the truncation curve and the simulated-confounder stress
  test run when you call them, and `assess()` lists them as waiting for that call; the
  omitted-variable bound, the marginal bound and the missingness tilt are refused for this fit, each
  with its reason. Link the owner's "Assessment" section. The refute example itself is S-5 in part (b).

### S-2 "No simultaneous band is drawn" (`survival.md:299-302`): holds

- Probe: `type(exact_risks.simultaneous)` is `SimultaneousBands` for the page's study-route fit.
- Code: `src/cleverly/survival/data.py` sets `simultaneous=True` when `Inference.simultaneous` is
  unset; `plotting.curve` draws `result.simultaneous` unless `band="bootstrap"` or `band="none"`.
- Edit: "`curve` draws ... and nothing is drawn between those times, because the fit estimates no
  risk there. The brackets at each time mark the simultaneous band, which holds at all the
  reported times at once; a study fit computes it by default, and a direct `ContinuousSurvivalTMLE`
  fit needs `simultaneous=True`. `band="none"` drops it, and `band="bootstrap"` draws the bootstrap
  band of a fit with `n_bootstrap=`." Check the bracket wording against the figure's own note
  (`notes(fig)`) during implementation.

### S-3 `eliminate=` scope (`survival.md:492-494`): holds

- Page: "`eliminate=` works ... on every longitudinal estimator except structural nested means."
- Probe: on `make_point_survival(n=600, causes=2)` with `eliminate=["death"]`,
  `CollaborativeTMLEMethod()` and `DRTMLEMethod()` both raise `CapabilityError` ("SurvivalCTMLE does
  not take eliminate=", "SurvivalDRTMLE does not take eliminate="), X62.
- Owner: `scope-and-refusals.md:792` (C-TMLE and DR-TMLE row) and `:805-821`.
- Edit: "... and on every longitudinal estimator except structural nested means and the
  collaborative and doubly robust survival fits (`CollaborativeTMLEMethod`, `DRTMLEMethod`)", with a
  link to `scope-and-refusals.md#eliminated-competing-events`. Note for X116: `longitudinal-tmle.md:383-386`
  omits the same two; that page is X116's.

### L-1 learned policies "outside this estimator's contract" (`longitudinal.md:40-41`): holds

- Rebuilt finding: the review lists L-1 in group A ("false or misleading") with no body. A read of
  `longitudinal.md` finds one sentence that the same page contradicts: ":40-41 An empirically
  learned policy needs inference for the policy-learning step and is outside this estimator's
  contract." `:302-316` teaches `LTMLE(regimens=LearnedRegimen())`, with a registered study.
- Edit: "A plan learned from the same data needs its own inference for the learning step, so it is
  not a `DynamicRegimen`; [Declare a dynamic rule](#declare-a-dynamic-rule) shows the learned plan
  `LearnedRegimen`, which splits the rows so that each row is scored under rules learned without it."
  Shorter wording is fine as long as it keeps the point that a rule estimated from the sample is
  not a `rule_kind="known"` declaration.
- If the implementation read finds another sentence that better matches "false or misleading",
  fix it too and record it in the PR body.

PR (a) is these four edits, on `claude/x112-a`. No code change.

## 2. Part (b): the continuous-time survival surface

All edits on `survival.md`, section "Exact event times, without a grid" (`:194-393`).

### S-4 result surface table

- Probe: `ContinuousSurvivalResult` has `curve(scale=, times=)`, `contrast(function, names, ...)`,
  `ratio`, `rmst`, `rmtl`, `to_frame()`, `to_dict()`, `plot(...)`, `summary()`.
  `curve(scale="survival")` on the two-cause fit raises `CapabilityError` ("1 - one cause's incidence
  is not event-free survival ... Use scale='risk', or contrast() of the incidences of every cause
  for their sum"). The study fit's keys include `rr_regimen[...]` beside `ate_regimen[...]`.
- Edit: after the restricted-means example (`:350`), a table:

  | call | what it gives |
  | --- | --- |
  | `curve()` | a frame of every risk with its interval, one row per arm, cause and time |
  | `ratio(a, b)` | the risk ratio of the two arms at one cause and time |
  | `rmst(arm, tau)`, `rmtl(arm, tau, cause)` | restricted means, at a cut-off declared in `restricted_horizons=` |
  | `contrast(function, names)` | any smooth function of reported estimates, such as the sum of two causes' risks, with its interval |
  | `to_frame()`, `to_dict()` | every estimate as a table or a dictionary |

  Then one sentence: with two or more causes, `curve(scale="survival")` and
  `ratio(..., view="survival")` are refused, because one minus one cause's risk is not the chance of
  being free of every event; `contrast` of all the causes' risks gives that chance. Link the
  owner's "What is refused". Mention `rr_regimen[...]` in one clause where the continuous fit's
  keys are described (the review notes `:117-118` is right for grid fits).
- A `contrast` example is optional; include it only if it stays under three lines and runs in
  under a second (it refits nothing).

### S-5 figures and a refute call

- Edits:
  1. Grid section (`:96-112`): add `curve(curve)` beside `overlap`, one sentence on what it draws
     (each plan's risk at the horizons with intervals, the difference below, the number still
     followed). Check that `plotting.curve` accepts a `RegimeContrast` grid fit with
     `horizons=(2, 4)`; if it needs every grid time, draw `hazard_curve` in the hazard section
     instead and say so in the PR.
  2. Continuous section, the plotting block (`:290-297`): add `curve(exact_fit, measure="rmst")` to
     the restricted-means subsection, with one sentence (points with pointwise intervals at each
     declared cut-off).
  3. After the rewritten `assess()` paragraph: one runnable refute call,
     `exact_risks.diagnostics.refute(estimand="ate_regimen[treated vs control, relapse @ t=2]",
     tests=("placebo",), n_replicates=4)`, printed. Cost about 9 s. Prose: the placebo shuffles the
     treatment and refits, so the refitted difference should sit near zero; with the default 20
     refits on a fit inside the calibrated scope (two causes, n at least 1,000, default settings,
     a target time holding 43% to 79% of the events) it prints a verdict, and otherwise only
     numbers. `planned_refits(estimand=...)` gives the cost before running. Link
     `method-evidence/refuter-calibration-continuous-survival.md`.
     The fast tier runs this fence at full size, so keep `n_replicates=4`; say in the prose that
     four refits is for the example and the default is 20.

### X-3 one table of the label rules

- Owner: `continuous-time-survival.md#evidence` and `cleverly.survival.result`. The reader page
  borrows; it states the cases a reader meets and links the owner for the rest.
- Edit: replace the four paragraphs `:259-279` with one paragraph naming the first study and its
  finding (unbiased, 94% to 95% at the median and upper quartile), then:

  | the fit | an estimate reads `supported` when |
  | --- | --- |
  | two causes, cross-fitted, default models and settings | n is at least 500, at least 40% and at most 85% of the observed events of any cause have happened by its time, and its influence curve is not sparse (the relative SD of its variance at most about 0.25) |
  | one or three causes | the same, from 1,000 people |
  | `cross_fit=False` | two causes, no restricted means, from 1,000 people |
  | with `restricted_horizons=` | n of at least 1,000 and one cut-off at or before the last time in `horizons=`; `rmst` and `rmtl` also need 67% to 85% of the events by the cut-off |
  | four or more causes, your own hazard or treatment models, or a capped event rate | never; every estimate reads `experimental` |

  Then one sentence keeping the page's worked reading ("By time 0.5 about a fifth had, so the first
  line reads `experimental`") and the link to the owner for every other condition.
  Check each row against `result.py` while writing; the risk-ratio rule (`RATIO_REASON`: a ratio
  of a fit without restricted horizons reads experimental) goes in a clause of the restricted-means
  row, since the page's ratio example sits there. Keep the second and third study links.
- The prose tool's `unlinked-claim` rule will ask for the owner link in the same paragraph; the
  table's paragraph carries it.

### UG-P4 choosing hazard models

- Probe: `estimate(..., hazard_library=(CoxHazard("main"), CoxHazard("interaction", penalty=1.0)),
  censoring_library=(StratifiedNelsonAalen(),))` ran through the study route in 2.2 s; the summary
  names the models, and every estimate reads `experimental` (non-default library).
- Owner: `continuous-time-survival.md#initial-fits`; `cox.py` docstrings.
- Edit: a subsection "Choose the event-rate models" after the memory paragraph:
  the default library (three Cox models: treatment alone, main terms, main terms with treatment
  interactions, chosen by cross-validated partial likelihood), how to pass `hazard_library=` and
  `censoring_library=` to `estimate()`, `StratifiedNelsonAalen` for a censoring rate that depends
  only on the arm, `penalty=` on `CoxHazard` for separated data, and that a non-default library reads
  `experimental`. One runnable example (the probe, 2.2 s). One sentence on the separation warning:
  a `ConvergenceWarning` naming the coefficients that may be infinite when a cause has no events in
  one arm or a covariate orders the event times, and `penalty=` as the remedy. `select_hazard` is the
  selection routine the library uses; name it only in the link text if at all (a reader never calls it).

### Size and order

- PR (b) adds about 70 lines and removes about 20. One page, so one PR.
- After both PRs: prose procedure, `nox -s docs`, the targeted runtime test for both pages
  (`pytest tests/unit/test_documentation_runtime.py -k "survival or longitudinal"`), and the reader
  review on the rewritten section (it is a large rewrite of one section, not of the whole page, so
  run it on the section).

## 3. Checks

- `python -m tests.prose`, judge each finding, `--update`, reasons in `tests/prose-report.md`.
- `pytest -q tests/unit/test_documentation_runtime.py -k "survival.md or longitudinal.md"`,
  `tests/unit/test_documentation_links.py`, `tests/unit/test_documentation_examples.py`.
- `nox -s docs` (the `-W` build).
- `ruff format` over the tree.
