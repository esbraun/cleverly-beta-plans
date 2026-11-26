# Review of X112 plan, parts (a) and (b), rev 1

**Verdict: revise.** Part (a) is right in substance and has already been committed on
`claude/x112-a` (`5b318bd28`, on top of `045cde7ea`, landed while this review ran); it needs two
small fixes (findings 2 and 3). Part (b) has one blocking defect (the grid `curve` figure, finding 4)
and an X-3 table that is incomplete in ways a reader acts on and sits badly with the borrowed-facts
rule (findings 6 and 7). Fix those before implementing (b).

Probes ran at `045cde7ea` source (`PYTHONPATH=/home/user/wt-x112/src`), scratch
`/tmp/claude-0/x112-review/p1.py` to `p8.py`, on the page's own n = 1,000 two-cause frame.

## Part (a)

### 1. S-1, S-2, L-1 verdicts hold; the committed text is mostly good (no action, except as noted)

- S-1: `assess()` gives 16 rows. Refute, truncation curve, simulated confounding and E-value are
  deferred (the report's next steps name the four direct calls). The omitted-variable rows (5),
  missingness rows (2) and worst-case bound are `unavailable` with reasons. The old sentence was
  false. Note that the plan's own S-1 edit dropped the E-value sentence; the committed text in
  `5b318bd28` keeps it, which is correct.
- S-2: `type(exact_risks.simultaneous)` is `SimultaneousBands`; `notes(curve(exact_risks))` says
  "The simultaneous band drawn is the multiplier band ... drawn as brackets" and "The simultaneous
  band is experimental". The plan's proposed wording ("which holds at all the reported times at
  once") overstated an unmeasured band; the committed text adds "No study has measured this band
  yet, so it reads `experimental`", which fixes that. Keep it.
- L-1: `longitudinal.md:40-41` at `045cde7ea` read "An empirically learned policy needs inference
  for the policy-learning step and is outside this estimator's contract", contradicted by
  `:302-316`. That is the right sentence. A skim of the rest of the page (Declare temporal roles,
  Declare a dynamic rule, Diagnostics `:1013-1075`) found no better "false or misleading" candidate.
  (`:1069` says `evalue()` reads "two static plans at one horizon of a `TimeToEvent` fit", which is
  true of the binned fit the page is about; the continuous fit also takes it, but that is the
  survival page's to say.)
- Paragraph length: the rewritten `assess()` paragraph is now six sentences, the limit. Its third
  sentence ("The checks that refit the analysis, namely the refutation tests ..., the truncation
  curve (...), and the simulated-confounder stress test, run when you call them, and ...") is a
  long stacked sentence with "namely"; split it when part (b) touches this paragraph again (nit).

### 2. S-3: the link points at an owner that does not list the two refusals (should-fix)

- Evidence: the committed text links `scope-and-refusals.md#eliminated-competing-events`. That
  table (`scope-and-refusals.md:811-821`) lists the constructor, data, E-value, simulated
  confounding, generated-outcome and SNM refusals, and has no row for `SurvivalCTMLE` or
  `SurvivalDRTMLE`. The C-TMLE refusal is at `:792` under "Collaborative TMLE of a risk curve";
  the DR-TMLE one is not in that file at all (its messages: "SurvivalDRTMLE does not take
  eliminate=. An eliminated cause adds a coarsening factor ...", probe `p6.py`; its scope is
  "one event type", `dr-tmle/theorem.md:724`).
- Change: link `scope-and-refusals.md#collaborative-tmle-of-a-risk-curve` for C-TMLE and
  `dr-tmle/theorem.md#time-to-event-outcomes` (the page already links it at `:772`) for DR-TMLE, or
  say "refuse it, X62" and link both. If the `#eliminated-competing-events` link stays, it should be
  for the learned plan and SNM clauses only.

### 3. S-3: `TimeToEvent(grid="continuous")` also refuses `eliminate=` (should-fix)

- Evidence: `TimeToEvent(..., grid="continuous", causes={...}, eliminate=["d"])` raises
  `CapabilityError`: "TimeToEvent(grid='continuous') cannot take ['eliminate']: the continuous-time
  TMLE has no source or study for clusters, weights, a dose, declared mechanisms or eliminated
  causes (roadmap X6)" (probe `p6.py`). The sentence "`eliminate=` works on `TimeToEvent`, ..."
  is therefore still false for the exact-time design taught 300 lines earlier.
- Change: "works on `TimeToEvent` with a grid of check times, ..." or add "not on exact times
  (`grid="continuous"`)". Also confirmed: `ParametricGFormulaMethod(hazard_learner=...)` runs with
  `eliminate=`, so "every longitudinal estimator except ..." is otherwise right.

## Part (b)

### 4. S-5 (1): `curve(curve)` cannot run, and the described figure is not what a `RegimeContrast` fit draws (blocking)

- Name collision: the page's first fit is bound to `curve` (`survival.md:41`), and the overlap fence
  (`:101`) calls `overlap(curve, censoring=True)`. Importing `from cleverly.plotting import curve`
  in that section rebinds the name, so `curve(curve)` passes the function to itself, and the
  overlap call in the same fence breaks too. The runtime test runs the page's fences in one
  namespace (`tests/unit/test_documentation_runtime.py:1017`), so this fails the fast tier.
- Wrong description: `plotting.curve` on the grid `RegimeContrast(..., horizons=(2, 4))` fit
  runs, but its notes say "The fit estimates only the differences between regimens, so no
  regimen's own curve is drawn" (probe `p2.py`). The plan's sentence "each plan's risk at the
  horizons with intervals, the difference below, the number still followed" is false for it.
- Change: draw the figure on the `RegimeMean(..., horizons=(1, 2, 3, 4))` fit `risks` at the end of
  "Ratios and the restricted mean survival time" (probe `p3.py`: a "Cumulative risk" panel of each
  plan, step ribbons, the count row; band notes say the band is experimental). Import under an
  alias (`from cleverly.plotting import curve as plot_curve`) or call `cleverly.plotting.curve`
  qualified, and keep the one sentence accurate: each plan's risk at every grid time with its
  interval, constant between grid times, the number still followed below, and the band (which reads
  `experimental`). If the figure must stay in the first section, say it draws only the difference.

### 5. S-5 (3): the refute example's cost, scope and printout need fixing (should-fix)

- Runtime: `refute(estimand=..., tests=("placebo",), n_replicates=4)` took 11.2 s here (fit 2.5 s;
  `p1.py`); the plan says about 9 s. It runs serially inside the single `survival.md` runtime test.
  Acceptable, but `n_replicates=2` (4.3 s in the plan's probe) halves it and the result is
  descriptive either way.
- Printout: `print(refutation)` shows only
  `RefutationResult(ate_regimen[treated vs control, relapse @ t=2], 1 test, no pass or fail)`.
  Print the frame or summary the result offers so the reader sees the mean placebo estimate.
- Cost sentence: "with the default 20 refits" reads as the total. `planned_refits(estimand=...)`
  on this fit returns 60 refits (three tests, 20 each; the owner, `continuous-time-survival.md:446`,
  says 60, or 40 on an arm risk). At 2.5 to 10 s a fit that is several minutes at n = 1,000. Say so.
- Scope wording: the verdict covers only the placebo `t` and the subset `rho`, only on a risk
  difference (`_interpretation.py:1365-1366`, `estimand_kinds={"continuous:ate_regimen"}`);
  random common cause and the `rr_regimen` placebo never get a verdict. The code's scope also has
  at least 17 events in every arm and cause by the target time (`min_event_count_min=17`), the
  default censoring library too, ten folds, the permutation placebo, and few covariates per row
  (`covariates_per_row_max=0.004`). Do not list all of them (borrowed-facts rule); write "on a risk
  difference, from a fit like the one the study ran: two causes, 1,000 or more people, default
  models and settings, the default 20 refits, and a target time holding 43% to 79% of the
  events", and link `method-evidence/refuter-calibration-continuous-survival.md` and the owner's
  Assessment section for the rest. Add the subset rule's measured false-alarm rate (0.080 to 0.095,
  "about one fit in eleven fails this check with nothing wrong", `_interpretation.py:1345`): a
  reader who sees a subset fail needs it.

### 6. X-3: the table's rows are incomplete or ambiguous against `result.py` (should-fix)

Checked against `continuous_survival_support` (`src/cleverly/survival/result.py:284-470`):

| plan row | finding |
| --- | --- |
| "40% ... 85% of the observed events of any cause" | ambiguous: reads as "for each cause". The code reads one pooled share, all causes together, censorings excluded (`event_share`, `MEASURED_EVENT_SHARE`). Write "of all observed events, counting every kind". |
| row 1 "influence curve is not sparse (relative SD ... about 0.25)" | the floor is 0.246 (`MEASURED_REL_SD = 0.2458`; owner says 0.246), and it applies to risks and differences only, not to ratios or restricted means (`floored` at `:405`). It bites on this page's own example: `cif_regimen[treated, death @ t=2]` and `ate_regimen[... death @ t=2]` read `experimental` at relative SD 0.300 while their share is in range (`p1.py`). Also "influence curve" and "relative SD of its variance" are jargon on a reader page: say "the estimate leans on few people (its `variance_rel_sd` is above 0.246)". |
| row 2 one or three causes | correct (`CAUSES_N = 1_000`), but only cross-fitted and without restricted means (`_causes_reasons`, functionals branch). Row 3 covers in-sample; add "no restricted means". |
| row 3 `cross_fit=False` | correct (`IN_SAMPLE_N`, `_in_sample_reasons`). |
| row 4 `restricted_horizons=` | missing: two causes only, cross-fitted only, exactly one cut-off (several read experimental, `:368-372`). The fit's risks and differences there still need the 40% to 85% share and the 0.246 floor. Ratio clause is right: a ratio reads `supported` only in such a fit (`RATIO_REASON`, `:365`), confirmed by probe (`rr_regimen[..., relapse @ t=2]` experimental in `exact_risks`, supported in `exact_fit`). |
| row 5 "your own hazard or treatment models" | also the censoring models (`default_nuisances` covers both libraries and the treatment learner; reason text "replaces a default library or the default treatment learner"). Any `penalty=` counts. Missing entirely: any of the ten `MEASURED_DEFAULTS` changed (`n_folds`, `learner_folds`, `alpha`, `g_bounds`, `variance`, `tol`, `max_iter`, `step_size`, `norm`, `tilt`). The page itself recommends `variance="influence_curve"` to save memory (`:251`), which makes every estimate `experimental`; the reader must be told in that paragraph or this table. Also missing: a smooth `contrast()`, an odds ratio, the survival view and the band always read experimental (owner `continuous-time-survival.md`, Evidence, third paragraph). |

### 7. X-3: a complete-looking table conflicts with the borrowed-facts rule; reconcile by narrowing it (should-fix)

- `writing-for-readers.md:85-89`: "State the case the page needs in plain words, and link the
  owning page ... do not copy a full list of cases, which is the part that drifts." The plan's
  five-row table with a "never" catch-all row presents itself as the full rule while missing at
  least six conditions (finding 6). That is the drift the rule exists to prevent, already present
  on day one. No test ties a reader table to `result.py`.
- Reconcile: keep one table (the scope asks for it) but make it the cases this page's examples
  meet, not the rule: rows for the two-cause default fit (500), one or three causes (1,000), in
  sample (two causes, 1,000), and one restricted cut-off (1,000, with the 67% to 85% share for
  `rmst` and `rmtl`). Then one sentence, not a row: "Anything else you change from the defaults,
  including the models, `n_folds=` or `variance=`, reads `experimental`." Then the pointer the
  code owns: "each estimate's `support.reason` says which condition it missed", which is the
  code's own text and cannot drift, and the link to `continuous-time-survival.md#evidence`. Keep
  the worked reading ("By time 0.5 about a fifth had ...") and add one clause for the death risk
  at time 2 (finding 6, row 1) so the reader is not surprised by the figure notes.

### 8. S-4: the table must say which new calls read experimental, and it repeats the grid table (should-fix)

- `contrast()` reads `experimental` always (`CONTRAST_SUPPORT`, docstring "No registered study
  measures such a function"; probe: sum of two causes' risks, psi 0.314, label experimental,
  0.01 s). The S-4 row presents it as the route to event-free survival with no label caveat.
- The `rr_regimen[...]` clause for the continuous keys must add that those ratios read
  `experimental` in a fit without `restricted_horizons=` (finding 6), or a reader takes the
  first fit's printed ratios as supported.
- The grid section already has a call table with `ratio`, `rmst`, `rmtl` (`survival.md:174-181`).
  Add only what is new for exact times (`curve()`, `contrast()`, `to_frame()`, `to_dict()`), or
  say the grid table's calls work the same way here and name the differences.
- The survival-view sentence is correct: `curve(scale="survival")` and
  `ratio(..., view="survival")` both raise `CapabilityError` naming `contrast()` (`p4.py`). Word
  the remedy as "one minus the `contrast` that sums every cause's risk", since the contrast gives
  the combined risk, not the survival. A three-line `contrast` example is cheap and worth
  including.
- Minor stale code text outside this row's scope: `ContinuousSurvivalResult.ratio`'s docstring
  (`result.py:1620-1622`) says "No registered study measures a continuous-time ratio, so it reads
  `experimental`", contradicted by the functionals study and the probe. Route to X124 (nit).

### 9. S-5 (2): the restricted-mean figure location and value (nit)

- `curve(exact_fit, measure="rmst")` runs; notes: "nothing is drawn at other times. No
  simultaneous band covers a restricted mean, so each has its pointwise interval only" and
  "2 experimental" (`p4.py`). The plan's sentence is accurate.
- `exact_fit` is defined in the restricted-means subsection (`:333-349`), so the call must go after
  that fence, not in the plotting block at `:290-297` as the plan's heading suggests. With one
  cut-off the figure is one point per arm; say so, or skip it in favour of the grid figure.

### 10. UG-P4: correct in the main; add the library rule and soften the warning trigger (should-fix)

- Verified: `estimate(..., hazard_library=(CoxHazard("main"), CoxHazard("interaction",
  penalty=1.0)), censoring_library=(StratifiedNelsonAalen(),))` runs on the study route in 3.4 s
  (`p5.py`); the summary names "Censoring model: Nelson-Aalen by treatment"; every estimate reads
  `experimental` with the reason "The fit replaces a default library or the default treatment
  learner". The default library description (three unstratified Cox models on the treatment, main
  terms, main terms with treatment interactions, chosen by cross-validated partial likelihood in
  the training folds) matches `continuous-time-survival.md:37-41` and
  `_interpretation.py:1324-1328`. Say it is the default for the censoring hazard too.
- Missing rule: a library of more than one member must be all `CoxHazard`. `censoring_library=
  (CoxHazard("main"), StratifiedNelsonAalen())` raises `CapabilityError` ("A hazard library of
  more than one member holds CoxHazard models only ... roadmap X6", `cox.py:648-655`, probe
  `p5.py`). A reader who adds `StratifiedNelsonAalen` to a Cox list hits it; one sentence.
- Separation warning: class `cleverly.exceptions.ConvergenceWarning` is right (`cox.py:332-340`).
  The trigger is a heuristic test (R's `coxph` infinite-coefficient test) that "usually detects"
  a monotone likelihood, and "a small separated sample can pass it" (`cox.py:199-205`). Say "may
  warn" or "usually warns", not "warns when". The message names two remedies: a ridge `penalty=`
  and `StratifiedNelsonAalen` on a separating discrete column; give both. Also note that a cause
  with no events at all in one arm makes the fit itself stop with a `DataError` at any target time
  (owner "What is refused", "a target time before the first event of some cause in some arm"), so
  in practice the warning comes from a covariate that orders the event times, or from a training
  fold (nit).
- Scope note: `scope.md` says "The study-route reach of `hazard_library=` is X123". The probe shows
  `estimate(hazard_library=...)` already works and `settings.md:55` and `methods-learners.md:298`
  document it; link those rather than re-describing the setting, and confirm with X123's plan that
  this subsection does not pre-empt it (nit).

### 11. Reader rules (should-fix)

- Jargon in planned reader text: "influence curve", "relative SD of its variance", "calibrated
  scope", "refits", "walk". Replace per `writing-for-readers.md` (findings 5 and 6 give wording).
- The plan's S-2 wording "holds at all the reported times at once" claims a guarantee for an
  unmeasured band; the committed text is right, keep it in any later rewrite.
- After both PRs, the X-3 rewrite plus S-4 table plus UG-P4 subsection is a large share of one
  section; run the reader review on the whole "Exact event times, without a grid" section as
  planned, and check the section's paragraph count against the six-sentence rule.

### 12. Checks and housekeeping (nit)

- Section 2 says `pytest ... -k "survival or longitudinal"` and section 3 `-k "survival.md or
  longitudinal.md"`. The first also selects the `longitudinal-tmle.md` page and the
  `longitudinal-survival` tutorial at documented size; use the second (or the exact parametrize
  ids `docs/user-guide/survival.md`).
- Part (b) line numbers shift by about +7 after `5b318bd28`; re-anchor them.
- The page says a continuous fit "takes about ten seconds at 1,000 people" (`:241`); here it took
  2.5 s wall (24 s CPU). Not false on a single core, but worth "a few seconds to ten" if the
  section is rewritten.
