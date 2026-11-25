# X123 part (g) plan: restricted means in CausalStudy (rev 2)

Planner: cloud thread, 2026-11-25. Rev 2 answers `plan-g-review.md` (2 major, 9 minor, 7 nit);
the mapping is in "Changes in rev 2" at the end. Code read in the worktree `/home/user/wt-x123-a` (branch
`claude/x123-a` = main `6e5779da` plus part (a)). **Every `file:line` below is at that worktree**,
not at `d30703e`, because part (a) changes `methods.py` (`ENGINE_ONLY`, R10) and the test module
this part edits. Probes ran with `/home/user/cleverly-tmle/.venv/bin/python` and
`PYTHONPATH=/home/user/wt-x123-a/src`; the scripts are in `/tmp/claude-0/x123/scratch-g/`
(`p2.py` to `p5.py`).

Summary. `RegimeMean` and `RegimeContrast` gain `restricted_horizons=`, the restriction times
τ. On a binned `TimeToEvent` grid (and on a survival `LongitudinalTreatment` or `LongPanel`)
the targeted fit reads each regimen's restricted mean survival time (RMST) and restricted mean
time lost (RMTL) to each cause from its targeted risks at every grid time below τ, which by
linearity is the TMLE of the restricted mean; with exact times the continuous-time walk targets
them (`ContinuousSurvivalTMLE(restricted_horizons=)`, unchanged). No new study: the continuous
route reuses `continuous-survival-functionals`, and the binned route reuses the RMST cells of
`point-treatment-survival` and `full-refit-bootstrap-and-derived-contrasts` through a new support
kind; every other composition reads experimental or is refused.

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; `/tmp/claude-0/x123/preamble.md`; `rows/X123/scope.md` (Part (g));
  `rows/X123/plan-a.md` (R10, Q2, implementation notes); `plan-a-review.md` (Q2, finding 6);
  `impl-a-review.md` (finding 3, the `rmst(arm, tau)` signature); `guide/science.md`;
  `guide/studies.md` (Sizing); `guide/linear-remainder-audit.md`; `guide/decisions.md`
  (2026-11-14, 2026-11-07).
- Code (worktree): `study.py` (designs, `RegimeMean`/`RegimeContrast`, `BackdoorMeanContrast`,
  the identify and estimate paths, method availability); `methods.py` (`ENGINE_ONLY`);
  `longitudinal/estimator.py` (`LongitudinalResult.rmst`, `rmtl`, `_restriction`,
  `_risk_names`, `_linear`, `_levels`, the fit's result construction, `refit`);
  `longitudinal/drift.py` (module docstring, `RMST_REFUSAL`); `survival/engine.py`
  (`restricted_horizons`), `survival/result.py` (`FUNCTIONALS_*`, `continuous_survival_support`,
  `_restricted`, `rmst`, `rmtl`); `survival/data.py` (`continuous_kwargs`, `static_arms`);
  `_support.py` (`Kind`, `combine_support`, `SupportRow`, `_KIND_NAMES`); `_support_rows.py`
  (G11 to G17 and every survival row, listed by probe); `inference/results.py`
  (`smooth_contrast`, `linear_functional`, `median_derived`); `plotting/_curves.py`
  (`_restricted`), `plotting/_continuous_curve.py`; `sensitivity/evalue.py`;
  `validation/refute.py` (the refit closure).
- Tests and artifacts: `tests/unit/test_method_engine_options.py` (R10 tests, `_STUDY_SET`);
  `tests/unit/_capability_sweep_support.py` (`KINDS`, `STUDY_TWINS`);
  `tests/unit/test_plotting_result_matrix.py`; `tests/studies/continuous_survival_functionals.py`
  (docstring, record); `tests/studies/point_survival_properties.py` (`rmst_5`);
  `tests/studies/full_refit_bootstrap_properties.py` (`rmst_*` cells);
  `tests/canonical/{point_survival,full_refit_bootstrap,continuous_survival_functionals}/
  properties.csv` and `continuous_survival_functionals/summary.csv`.
- Docs: `docs/user-guide/survival.md` (114-155, 291-337), `results-assessment.md:150-170`,
  `methods-learners.md:257-261`, `technical-reference/longitudinal-tmle.md` ("Functionals of a
  fitted result", 1960-2011), `continuous-time-survival.md` (338-392, 593-619),
  `scope-and-refusals.md:724-748`, `method-evidence/continuous-survival-functionals.md`,
  `evidence.md:529, 571`, `roadmap.md:692-718`.
- External sources: none newly read. The plan adds no claim that rests on a paper beyond what the
  code already cites (Rytgaard and van der Laan 2024 for the continuous walk; Royston and Parmar
  2013 and Andersen, Hansen and Klein 2004 for the definitions, as `longitudinal-tmle.md:1986`
  cites them; Díaz 2019, Section 5 for the drift engine). The binned argument is linearity of the
  pathwise derivative of a fixed finite linear combination, a standard step (science.md,
  "Natural extensions").

### Probe findings that shape the plan

1. **The RegimeContrast study result cannot give an RMST at all** (`p2.py`): a
   `TimeToEvent(grid=[1,2,3,4,5])` study, `RegimeContrast({"one":1,"zero":0}, reference="zero")`,
   `method="tmle"`: `res.rmst("one", 5, versus="zero")` raises
   `KeyError: "unknown regimen 'one'; this fit reports []"`. The study narrows the estimates to
   the `ate_regimen[` family (`study.py:7144-7153`), so `_levels()` (`estimator.py:2339-2349`)
   is empty and `_risk_names` raises an untyped `KeyError` (`estimator.py:2588-2590`). Part (a)'s
   R10 alternative ("On a binned grid, read result.rmst(regimen, horizon)") is therefore false
   for every `RegimeContrast` study. Fixed here (section 1, R-g8).
2. **A measured RMST reads experimental** (`p3.py`): the same study with `RegimeMean` matches row
   `G14.survival` for every risk, but `res.rmst("one", 5, versus="zero")` reads
   `experimental`: "Row G14.survival licenses no derived estimate for this estimate." The row's
   own cell `rmst_5`, the RMST difference at visit 5, passed (coverage 0.9489, SE ratio 1.0019,
   9,600 replicates, `point_survival/properties.csv`). The row cannot take `derived`, because
   `derived` would also license the risk ratios and contrasts that no `G14.survival` cell
   measures (`_support.py:184-249` checks one kind for every derived estimate). Fixed here with
   restricted-mean kinds (section 3.5).
3. **The continuous study route refuses the restricted mean outright** (`p4.py`):
   `estimate(restricted_horizons=(4.0,))` raises part (a)'s R10, and no estimand declares one.
4. **E-value on a continuous restricted mean is already refused** (`p5.py`):
   `evalue(r, "rmst_regimen[1 vs 0 @ t=1]")` raises "an E-value on a continuous-time survival fit
   reads the risk ratio of the two arms' risks at one cause and one time ...".

## 1. Scope

### What ships

1. **The estimand field.** `RegimeMean.restricted_horizons` and
   `RegimeContrast.restricted_horizons`: a sequence of restriction times τ, default `()`, given as
   grid times on a binned grid (node indices on the wide layout) and as times with exact times.
   Each τ adds, for every regimen, `rmst_regimen[d @ t=·]` and `rmtl_regimen[d, cause @ t=·]`
   (one per cause; `rmtl_regimen[d @ t=·]` on a one-event design) to a `RegimeMean`, and the
   differences against the reference (`rmst_regimen[d vs ref @ t=·]`,
   `rmtl_regimen[d vs ref, cause @ t=·]`) to a `RegimeContrast`, beside the risks or risk
   differences at `horizons=` that the estimand already reports. The names are the engines' own
   (`survival/result.py:860`, `estimator.py:2690-2693, 2842-2845`). **On a binned fit the name
   carries the node index m of τ = g_m, as every binned parameter name does**
   (`longitudinal-tmle.md:1003`): on grid `(1, 2.5, 4, 7)`, `rmst("one", 7.0)` is
   `rmst_regimen[one @ t=4]` (review probe `r2.py`), and `to_frame()` reports τ in its `time`
   column. With exact times the name carries τ itself, as the continuous engine names it.
2. **Binned route** (`TimeToEvent` with a grid, a survival or competing-risk
   `LongitudinalTreatment` or `LongPanel`), methods `tmle` (LTMLE, both survival models), `sdr`
   and `collaborative_tmle` (`SurvivalCTMLE`). The engine gains `restricted_horizons=` (on
   `LTMLE` and `SDR`; `SurvivalCTMLE`'s own `__init__`, `collaborative.py:1717`, passes it to
   `LTMLE.__init__` through `**refused`) and reports the restricted means
   in `estimates`, read from the targeted risks by the existing `rmst`/`rmtl` arithmetic
   (`estimator.py:2601-2846`). The study requests every grid time below the largest τ. Section 2
   says why this reading is the TMLE of the restricted mean.
3. **Exact-time route** (`TimeToEvent(grid="continuous")`, method `tmle`): the study passes
   `restricted_horizons=` to `ContinuousSurvivalTMLE`, whose walk targets the RMTLs
   (`engine.py:423-428, 1385-1391`). The engine path, labels and limits are unchanged.
4. **Reads on the result.** `LongitudinalResult.rmst(d, τ)` and `rmtl(d, τ, cause)` normalize
   τ to its node index through `_restriction` and return the stored estimate when that node is
   one of the result's restricted nodes (the same arithmetic, so the same number), and compute
   from the risks otherwise, as today. `ContinuousSurvivalResult.rmst`/`rmtl` keep their
   behaviour; their refusal of an undeclared τ gains the estimand route in its alternative
   (R-g10).
5. **Support.** Two new support kinds, `"restricted_mean"` (a level) and
   `"restricted_mean_difference"` (a difference against another regimen). The rows whose cells
   measured an RMST license them (section 5 table). `G14.survival`'s RMST difference (and its
   one-event RMTL difference) then reads `supported`, on the study and the engine route alike.
   The derived **bootstrap** interval keeps the `derived` kind (`derived_bootstrap`,
   `inference/results.py:1366`): the new kinds govern the Wald interval only, so no bootstrap
   label moves and `test_ltmle_bootstrap.py:501` stays as it is. The PR says so.
6. **R10 points at the estimand** (part (a)'s `ENGINE_ONLY["restricted_horizons"]`), and the
   untyped `KeyError` of probe 1 becomes a typed refusal.

### What is refused (exact text)

Each refusal fires before any learner fits, at `identify` unless stated otherwise.

- **R-g1, point-treatment design** (`CapabilityError`, `invalid_declaration`), in
  `_identify_point` beside the `horizons` refusal (`study.py:5027-5033`):
  condition "RegimeMean(restricted_horizons=...) asks for restricted means of a time to an event,
  and a point-treatment design has one outcome and no follow-up time; declare TimeToEvent to ask
  that question" (the class name is the estimand's, as at `:5029`).
- **R-g2, a longitudinal outcome that is not a risk curve** (`CapabilityError`,
  `different_estimand`), in `_identify_longitudinal`, reusing the texts of
  `_refuse_curve_functional` (`estimator.py:2351-2369`) through a shared function that reads the
  held data: end of study, "restricted_horizons= sums a survival curve, and this design reports
  one end-of-study mean of 'Y'." alternative "Declare an outcome sequence to estimate a curve.";
  repeated outcome, "restricted_horizons= sums a survival curve, and this design reports
  {REPEATED_NOT_A_RISK}" with `REPEATED_ALTERNATIVE`.
- **R-g3, a restriction time the grid cannot take** (`DataError`), in `_identify_longitudinal`,
  through `_restriction`'s checks (`estimator.py:2544-2577`) moved to a module function that both
  the identify step and the engine call. Texts unchanged: "horizon must be an integer from 2 to
  {K+1}; RMST up to t=1 is the constant 1" (wide or unit grid) and "horizon {τ!r} is not a
  reported grid time; this fit's grid is ...". The word "horizon" becomes "restricted horizon"
  in both, since the field is `restricted_horizons=`.
- **R-g4, continuous restriction times** (`DataError`), in `_identify_continuous`: the engine's
  construction checks (`engine.py:587-591`, "restricted_horizons are positive finite restriction
  times", "restricted_horizons are strictly increasing") run at identify through the same
  function. A τ past an arm's follow-up stays the engine's data error at fit
  (`engine.py:1366-1376`), since it reads the draw.
- **R-g5, `method="drtmle"`** (`MethodAvailability` false; `CapabilityError` from `estimate`;
  `inference_gap`, roadmap X62), in `available_methods` when `functional.restricted_horizons`:
  condition "SurvivalDRTMLE reports no restricted mean. Its drift correction regresses
  residuals on scalar indices of the initial fits (Díaz 2019, Section 5), a pattern whose
  remainder has not been audited for any new target."; alternative "Fit method='tmle'.".
  The same condition replaces `RMST_REFUSAL`'s (`drift.py:1311-1317`), whose stated reason
  ("only the requested horizons are" targeted) is false when every horizon is requested; its
  engine-route alternative stays. `SurvivalDRTMLE(restricted_horizons=(τ,))` raises it at
  construction. Why refuse rather than extend by linearity: the drift engine fits reduced
  regressions on an estimated index (`drift.py:9-14`), the pattern of
  `guide/linear-remainder-audit.md`, and that audit does not cover the drift engine (it
  postdates the audit); extending it adds a target to a path whose remainder this part cannot
  audit. By linearity the restricted mean of that fit is well defined, so the condition does not
  say otherwise. `test_survival_drtmle.py:766` (it matches "restricted mean survival time") and
  roadmap X62 (g) (`roadmap.md:1590`) change with the text. Recording the drift engine as an
  unaudited path goes to the tracker as a note, outside (g).
- **R-g6, the baselines** (`gcomp`, `ipw`, `parametric_gformula`; `api_redirection`):
  condition "restricted_horizons= adds restricted means to the targeted fits: LTMLE, SDR and the
  collaborative TMLE. The sequential g-computation, IPW and parametric g-formula baselines are
  comparators for those fits, and take no restricted means."; alternative "Fit method='tmle' or
  method='sdr'.". The baseline engines get no `restricted_horizons` parameter (decision
  2026-11-14: no new work extends a non-TMLE estimator). Their `result.rmst()` from the risks is
  unchanged.
- **R-g7, other methods.** `ipsi`, `adaptive_iptw`, `riesz_tmle`, `ep`, `atmle` already refuse
  `RegimeMean`/`RegimeContrast` on these designs, and the exact-time route refuses every method
  but `tmle` (`study.py:6145-6172`). Unchanged; a test pins that the field does not open any.
- **R-g8, a level read from a contrast result** (`CapabilityError`, `api_redirection`), in
  `LongitudinalResult._risk_names` when the regimen has no level but the result reports contrasts
  against the reference (probe 1): condition "this result reports contrasts against {ref!r}
  only, so it holds no risk curve of {regimen!r} to sum."; alternative "Read
  result.rmst(regimen, tau, versus={ref!r}) from RegimeContrast(..., restricted_horizons=(tau,)),
  or declare RegimeMean(..., restricted_horizons=(tau,)) for each regimen's own restricted
  mean.". The engine route never meets it (an engine result reports levels). A contrast result
  holds the risk differences, and the RMST difference is linear in them
  ($-\sum_k \Delta_k \mathrm{RD}(g_k)$), so R-g8 could compute it. It refuses so that every
  restricted mean goes through one code path (levels, then `versus`); the difference stays
  reachable as the stored estimate of `RegimeContrast(..., restricted_horizons=)`.
- **R-g9, a τ the result did not declare and cannot sum** (existing `ValueError`,
  `estimator.py:2592-2598`): the sentence gains "or declare restricted_horizons=(tau,) on the
  estimand" after "Refit with horizons=None or include ...".
- **R-g10, an undeclared τ on an exact-time result** (existing `CapabilityError`,
  `survival/result.py:1749-1762`): the alternative becomes "Refit ContinuousSurvivalTMLE with
  restricted_horizons=({τ},), or declare restricted_horizons=({τ},) on RegimeMean or
  RegimeContrast." A study on `TimeToEvent(grid="continuous")` returns this result
  (`study.py:7094-7098`), so the advice must name the study route too.
- **R10 (part (a), new text)**, `ENGINE_ONLY["restricted_horizons"]` (`methods.py:1339-1350`),
  `MethodConfigurationError`, `api_redirection`: condition "restricted_horizons= declares
  restricted means, which are targets of the estimand, not a method setting."; alternative
  "Declare them on the estimand: RegimeMean(regimens, horizons=..., restricted_horizons=(tau,))
  or RegimeContrast(..., restricted_horizons=(tau,)), then read result.rmst(arm, tau) or
  result.rmtl(arm, tau, cause).". The entry stays in `ENGINE_ONLY`, because a method object
  still must refuse the keyword; `restricted_horizons` also joins the test's `_STUDY_SET`
  (`test_method_engine_options.py:763-777`), since the study now sets it from the estimand.

### Out of scope

- A restricted mean under `IncrementalMean`/`IncrementalEffect` or `ModifiedTreatmentPolicy`
  estimands (Q4). A ratio of restricted means (reachable through `result.contrast()`, labelled
  by the existing derived rule).
- Narrowing the exact-time study result to the estimand's family. The continuous route returns
  the engine's whole result today for `RegimeMean` and `RegimeContrast` alike
  (`study.py:7094-7098`); this part keeps that convention (Q3).
- Lifting `SurvivalDRTMLE`'s refusal (X62) and the continuous configurations outside the
  functionals study (X6 (k)).

## 2. Theory

### Estimands

Binned route. Grid $0 = g_0 < g_1 < \dots < g_K$; the event time is binned to
$T^{\mathrm{bin}} = \min\{g_k : g_k \ge T\}$ (the grid rule of `TimeToEvent`, `study.py:1540-1548`).
Under regimen $d$, with $F_d(t)$ the risk (sum of the cause-specific incidences) and $F_{d,j}(t)$
cause $j$'s incidence, for $\tau = g_m$, $2 \le m \le K$ (or $\tau = K + 1$ on a unit or wide
grid):

$$\mathrm{RMST}_d(\tau) = E\min(T^{d,\mathrm{bin}}, \tau)
= \tau - \sum_{k=1}^{m-1} (g_{k+1} - g_k) F_d(g_k),\qquad
\mathrm{RMTL}_{d,j}(\tau) = \sum_{k=1}^{m-1} (g_{k+1} - g_k) F_{d,j}(g_k),$$

so $\mathrm{RMST}_d + \sum_j \mathrm{RMTL}_{d,j} = \tau$ (`estimator.py:2683-2693, 2831-2845`;
`longitudinal-tmle.md:1984-2005`). This is the restricted mean of the binned event time. Since
$0 \le T^{\mathrm{bin}} - T < \max_k (g_k - g_{k-1})$ and τ is a grid time,
$0 \le \mathrm{RMST}^{\mathrm{bin}}_d(\tau) - \mathrm{RMST}_d(\tau) < \max_k(g_k - g_{k-1})$:
the binned RMST is never below the exact-time one and exceeds it by less than the largest gap.
The docs say so; the gap is the price of the grid, not an error.

Exact-time route. $\mathrm{RMTL}_{a,j}(\tau) = E\int_0^\tau F_j(u \mid a, L)\,du$ and
$\mathrm{RMST}_a(\tau) = \tau - \sum_j \mathrm{RMTL}_{a,j}(\tau)$ for the two static arms
(`survival/result.py:1798-1806, 1853-1855`), computed exactly for the fitted step function on the
grid of observed times.

### Identification

Unchanged from the risks. Binned: the sequential g-formula under the design's conditions
(`_LONGITUDINAL_IDENTIFICATION`, `study.py:4583`), applied to the risks at $g_1, \dots, g_{m-1}$;
the restricted mean is a fixed linear combination of identified risks, so it is identified
whenever they are. Exact times: Rytgaard and van der Laan (2024) identification of
$F_j(u \mid a, L)$ for every $u \le \tau$, which needs positivity of
$\pi(a \mid L) S_c(u^- \mid a, L)$ on $[0, \tau]$ (the engine's `g_bounds` floor and its
follow-up check, `engine.py:1366-1376`).

### Influence curve

Binned: $D^*_{\mathrm{RMST}_d(\tau)} = -\sum_{k=1}^{m-1}(g_{k+1} - g_k) D^*_{F_d(g_k)}$ and
$D^*_{\mathrm{RMTL}_{d,j}(\tau)} = \sum_k (g_{k+1} - g_k) D^*_{F_{d,j}(g_k)}$; a difference takes
the difference of the curves. `linear_functional` forms exactly this weighted sum of the stored
curves of one fit on the same units (`inference/results.py:1422-1470`), so the variance includes
every covariance between horizons, causes and regimens, and a clustered fit takes the cluster sum.
Exact times: $\int_0^\tau D^*_{F_j(u)}\,du$ on the observed grid, through
`restricted_weights(grid, tau)` (`engine.py:1385-1391`); `rmst` takes $-\sum_j$ of the RMTL curves.

### Targeted or read? (the decision the task asks for)

**The binned route reads the restricted mean from the targeted risks, and that reading is the
TMLE of the restricted mean.** On a grid the restricted mean is a fixed linear combination of the
risks at the grid times $g_1, \dots, g_{m-1}$, a finite set. Each of those risks is a target of
the fit: the study requests every one of them (section 3.2), each risk's targeting solves its own
efficient score equation, $P_n D^*_{F(g_k)}(\hat P^*) = o_P(n^{-1/2})$ to the stopping tolerance,
and the restricted mean's efficient score is the same combination, so
$P_n D^*_{\mathrm{RMST}}(\hat P^*) = -\sum_k (g_{k+1} - g_k) P_n D^*_{F(g_k)}(\hat P^*)$, a sum
of $m - 1 \le K$ terms each $o_P(n^{-1/2})$. The plug-in of the targeted risks is the plug-in
restricted mean (`rmst` is that sum, `estimator.py:2683-2695`). A separate fluctuation along
$D^*_{\mathrm{RMST}}$ would solve an equation already solved. For SDR the same holds for its
estimating equation (the transform mean is linear in the target), and for the collaborative fit
the risks' withheld status passes to the sum (`smooth_contrast` takes the precedent status,
`inference/results.py:457-545`).

**The exact-time route must target it, and does.** There the integral runs over every observed
time up to τ, and the walk solves the scores of the risks at the target times only; between them
the score equation held at only about `OFF_GRID_SHARE` of random times in the registered study,
which is why `ContinuousSurvivalResult` refuses an undeclared τ (`survival/result.py:1749-1762`)
and why `restricted_horizons=` adds the RMTLs to the walk's targets (`engine.py:423-428`). The
estimand field is that declaration.

**What the binned interval rests on.** A Wald interval from the variance of the summed curve,
identity scale, as `rmst` builds it today (`estimator.py:2697-2739`; repeated fits take the
per-draw rule of `median_derived`, `inference/results.py:704`; a bootstrap fit attaches the
derived percentile interval through `with_derived_bootstrap`, `:1370`). It needs what the risks'
intervals need: each risk asymptotically linear with the product remainders below, and a fixed
grid (a finite K, so the sum of K score terms stays $o_P(n^{-1/2})$).

### Remainder and linear-remainder verdict

Binned: $R_{\mathrm{RMST}} = -\sum_k (g_{k+1} - g_k) R_{F(g_k)}$, a fixed finite combination of
the risks' remainders. For LTMLE each is a sum over nodes of products of the outcome-regression
or hazard error and the treatment-and-censoring error, and every sequential regression regresses
a generated outcome on the observed history, never on a fitted index
(`guide/linear-remainder-audit.md`, rows "LTMLE ..." and "Longitudinal survival and competing
risks": **no** exposure). SDR: sum of products (Díaz et al. 2023, Theorem 4; audit row LTMLE/SDR
family: no). Exact times: the integral over $(0, \tau]$ of the risks' remainders, each a product
of the hazard error and the censoring-and-treatment error in the one-step TMLE of Rytgaard and
van der Laan (2024); no reduced regression on an estimated index is fitted (`engine.py`, the
walk's submodel reads the initial hazards and the floored $\pi S_c$).

**Verdict: no linear remainder on any route this part opens.** The one exposed path in reach,
the drift engine (`drift.py:9-14`: univariate regressions of residuals on scalar indices of the
initial fits), is refused (R-g5), so no detecting cell is needed.

## 3. Code

All anchors at the worktree.

### 3.1 The estimand and the functional (`study.py`)

- `RegimeMean` (`:2515-2537`) and `RegimeContrast` (`:2539-2576`): add
  `restricted_horizons: Sequence[float] = ()` after `horizons`, normalized in a new
  `__post_init__` to a tuple of floats, strictly increasing, finite and positive (DataError text
  of R-g4 for the exact-time check; the grid checks wait for the data). Docstrings: field under
  `Parameters` (frozen dataclass rule), one sentence each for the two routes, and a second example
  on `RegimeContrast`.
- `BackdoorMeanContrast` (`:3267-3335`): add `restricted_horizons: tuple[float, ...] = ()`, and
  the `longitudinal` branch of `expression` (`:3374`) appends ", with the restricted means up
  to {τ, ...}" when non-empty.
- `ParameterKey` (`:3504-3540`): add `measure: Literal["rmst", "rmtl"] | None = None`. A binned
  restricted key carries `horizon=m`, **the node index of τ = g_m from `_restriction`**, the
  convention of every risk key (`study.py:7221-7230`, from `parameter_index`); the annotation
  stays `int | None`. So on grid `(1, 2.5, 4, 7)` the RMST at τ = 7 and the risk at grid time 7
  both carry `horizon=4`. (The exact-time route builds no keys, `study.py:7094-7098`.)
- `_identify_point` (`:5027-5033`): R-g1 when the estimand carries a non-empty field.
- `_identify_longitudinal` (`:5112-5190`): read the field from `RegimeMean`/`RegimeContrast`
  (`:5131-5133`), raise R-g2 when the held data report no curve, and R-g3 for each τ against the
  held grid; pass `restricted_horizons=` into the functional.
- `_identify_continuous` (`:4855-4898`): accept the field, run R-g4, pass it into the functional.
  `horizons=` stays required (`:4874-4878`): the walk needs target times.
- `available_methods` (`:5979-6143`): when `functional.restricted_horizons`, set `drtmle` to R-g5
  and `gcomp`, `ipw`, `parametric_gformula` to R-g6. They apply after the existing blockers and
  do not override them: a method already unavailable keeps its own reason.
- `_continuous_engine` (`:7100-7108`): pass `restricted_horizons=functional.restricted_horizons`.
- `_longitudinal_engine` (`:7110-7136`): when the field is non-empty, pass
  `restricted_horizons=` and `horizons=` the union of the declared horizons and every grid time
  (node index on a wide or unit grid) below the largest τ, or `None` when the estimand declares
  none (every node). Pass nothing when the field is empty, so the baseline and IPSI engines never
  see the keyword.
- `_estimate_longitudinal` (`:7138-7181`): keep the restricted names by the engine's
  `restricted_index` (3.2), levels for `ey_regime`, differences for `ate_regime`; drop the risks at
  grid times the estimand did not declare (when it declared `horizons=`). The band narrowing
  (`_narrow_bands`, `:3176-3241`) takes the family without the restricted names, so a restricted
  mean never joins a band, as on the exact-time engine (its band covers "every risk and risk
  difference", `engine.py` docstring); an extra fitted horizon narrows the band as any narrowed
  family does today (experimental, `_NARROWED_BAND`, `:3243-3247`).
- `_longitudinal_parameter_keys` (`:7183-7257`): build a `ParameterKey` for each restricted name
  from `restricted_index` (regimen, reference, cause, node m, measure), so the keys still equal
  the estimates (the check at `:7253-7256`).

### 3.2 The binned engines (`longitudinal/estimator.py`)

- `LTMLE.__init__` and `SDR.__init__` (`:9202`, `:9656` classes): add
  `restricted_horizons: Sequence[float] = ()`, documented ("Each τ adds every regimen's RMST and
  RMTL to each cause, and their differences against the reference, read from the targeted risks
  at the grid times below τ. On the iterated mean, the iterative hazard walk and SDR the extra
  times change no declared risk; on the one-step hazard walk (`survival_model="hazard",
  targeting="one_step"`) they join the walk and move the declared risks slightly, as with exact
  times. The fit refuses a τ whose lower grid times are not in `horizons=`."). The review's
  `r1.py`/`r3.py` measured this: risk at t = 3 identical for `horizons=(3,)`, `(1, 2, 3)` and
  `None` on the first three, and 0.384158, 0.384155, 0.384153 on the one-step walk.
  `SurvivalCTMLE` reaches it through `**refused` (`collaborative.py:1717-1844`). `SurvivalDRTMLE` raises R-g5 for a non-empty
  value. `IPSI` and `_Baseline` take no such parameter.
- `_SequentialEstimator.fit`, after `_attach_bootstrap` and before `record_fit`
  (`:6375-6418`): when `restricted_horizons`, build each restricted estimate with the existing
  `rmst`/`rmtl` code on the built result (so `_linear` gives the repeat rule and the derived
  bootstrap), add each to `estimates`, to each `LongitudinalRepeat.estimates` (per-draw, by the
  single-draw functional), and to `bootstrap.draws` (by `linear_function`), and record
  `restricted_index: Mapping[str, tuple[str, str | None, str | None, int, str]]`
  (regimen, versus, cause, node m, measure); `restricted_horizons` keeps the declared τ as
  given. The names never enter `parameter_index`, because
  `_levels()` reads every level-scale name of that index as a risk (`:2339-2349`).
- `_refit_template` (`:8322-8335`, `copy.copy(self)`) carries `restricted_horizons`, so `refit`
  (`:8337-8370`), and through it `refute`, the full-refit bootstrap replicates and the
  simulated-confounding refits, report the same names.
- **The truncation replay.** `truncation_curve` and the ratio-trim curve do not refit: they call
  `_refit_bound(result, draw, bounds)` (`:11564`; callers `:12051, :12071, :12264, :12276`),
  which rebuilds the estimates through `_estimates` and raises `RuntimeError` for any reported
  name the replay omits (`:11712-11716`), and `_fitted_replay_matches` (`:11772-11805`) compares
  fitted and replayed estimates name by name. A restricted name added after the recursion would
  make every truncation curve raise. So `_refit_bound` rebuilds the restricted estimates from the
  replayed risks with the same single-draw function `fit` uses (one shared helper,
  `_restricted_estimates(estimates, data, restricted_nodes, reference, alpha)`), before the
  `missing` check, and `_fitted_replay_matches` compares them as it compares the risks. Each row
  of the curve then carries the RMST at that bound.
- **Other whole-estimate consumers**, audited in the same step: `validation/score.py:772` (every
  estimate gets a score row; see 3.6), `validation/nuisance.py:1140` (repeat spread through
  `repeat_spread()`, which reads the per-draw restricted names this hook writes), and
  `sensitivity/positivity.py:1574` (the point-treatment truncation registry, which a
  longitudinal result does not reach; the implementer confirms with the sweep).
- `LongitudinalResult` (`:1852`): fields `restricted_horizons: tuple[float, ...] = ()` and
  `restricted_index`; `rmst`/`rmtl` (`:2601`, `:2741`) first normalize τ through `_restriction`
  to its node m (so `7`, `7.0` and a unit grid's integer node all find the same entry), then
  return the stored estimate when `(regimen, versus, cause, m)` is in `restricted_index` (looked
  up by key, never by parsing a name), otherwise compute as today; R-g8 in `_risk_names`
  (`:2579-2599`); R-g9's added clause. `to_frame` (`:3479-3486`) fills the `time` column of a
  restricted row with its grid time (`_time_of(m)`) where it writes `None` today for a name
  outside `parameter_index`; `summary` and `to_dict` list the restricted estimates as any
  estimate.
- `_restriction` (`:2544-2577`) becomes a module function used by the identify step (R-g3).

### 3.3 Support (`_support.py`, `_support_rows.py`, `inference/results.py`)

- `Kind` (`_support.py:108-118`): add `"restricted_mean"` and `"restricted_mean_difference"`;
  `_KIND_NAMES` (`:1670-1680`): "restricted mean", "restricted mean difference".
- `smooth_contrast` (`inference/results.py:457`) and `linear_functional` (`:1422`): a keyword
  `support_kind: Kind = "derived"` passed to `combine_support`. `median_derived` (`:704`) needs
  none: its per-draw function, `linear_functional`, already stamps the support
  (`:704-781`). `derived_bootstrap` (`:1366`) keeps `kind="derived"` (section 1.5). `rmst`/`rmtl` pass `"restricted_mean"` for a level and
  `"restricted_mean_difference"` with `versus=`. Every other caller keeps `"derived"`.
- Rows (`_support_rows.py`):
  - `G14.survival` (`:4537-4545`): kinds `_LONG_BAND | {"restricted_mean_difference"}`; cells
    unchanged (`rmst_5` is the RMST difference).
  - `G11.nodes4` (`:4495-4502`): add both kinds; add cell `rmst_contrast_survival`.
  - `G12.nodes4` (`:4511-4519`): add both kinds; add cell `rmst_contrast_crossfit`.
  No other row gets them.
- The exact-time route is untouched: `continuous_survival_support` labels its restricted means
  (`survival/result.py:293-525`).

### 3.4 Method surface (`methods.py`)

`ENGINE_ONLY["restricted_horizons"]` (`:1339-1350`): R10's new text (section 1). The
`with_overrides` docstring that names `ENGINE_ONLY` (`:1550`) is unchanged.

### 3.5 Evalue and plotting

- `sensitivity/evalue.py`: no code change. A `LongitudinalResult` never reaches the Gaussian
  branch: `_select_evalue` (`evalue.py:600-640`) sends it to `_select_time_to_event`, which needs
  a pair of names in `parameter_index`, or to the F16 refusal, and restricted names stay out of
  `parameter_index`. The review's `r4.py` showed both refusals firing on RMST names ("an E-value
  on a TimeToEvent fit reads the risk ratio of two reported risks at one horizon ..." and
  "[...] are not risks this fit reports"). Test 15 pins those texts on a result with stored
  restricted means.
- `plotting/_curves.py:_restricted` (`:1432-1467`): at each grid time draw the stored estimate
  where the result holds one, and compute the rest from the risks where they are all present, as
  today; only where the risks are missing (a study result with declared `horizons=`) fall back to
  the stored restricted means alone. An engine result or a `horizons=None` study keeps every
  grid time.

### 3.6 Score equations (`validation/score.py`)

`score.py:772` gives every estimate a row with its own `estimate.score`, the mean of its curve.
For a restricted mean that mean is the combination $\sum_k w_k P_n D^*_k$ of the risks' solved
scores, but the relative rule's threshold (`tolerance × SE / √n` of the restricted mean) is not
implied by the risks' thresholds: the triangle inequality gives only
$\sum_k |w_k| \cdot \text{tolerance} \cdot SE_k / \sqrt n$, which can exceed it. So a restricted
row is judged against that sum of the risks' thresholds and labelled as the combination of the
risks' equations ("restricted mean: the combination of the risks' score equations, with their
summed tolerance"), never flagged as an unsolved equation of its own. The technical reference
says so; test 16 pins the row.

## 4. Tests

New module `tests/unit/test_restricted_mean_estimand.py`, fast tier, explicit learners
(`LinearRegression`, `LogisticRegression`, `CoxHazard("main")`), `cross_fit=False`. Small data
from `make_point_survival` and `make_longitudinal_survival`, and the finite laws of
`tests/studies/survival_grid_law.py` and `tests/discrete_law.py` for exact values.

1. **Linearity on an uneven grid (nonzero witness for the spacing).** `TimeToEvent(grid=(1, 2.5,
   4, 7))`, `RegimeMean(..., restricted_horizons=(7.0,))`: the stored RMST equals
   $7 - 1.5F(1) - 1.5F(2.5) - 3F(4)$ from the same fit's risks, and its curve equals the weighted
   sum of theirs, to 1e-12. On a unit grid the spacings are all one and would hide an off-by-one;
   the uneven grid does not. **Mutation control:** monkeypatch the spacings to
   $g_k - g_{k-1}$ for $k = 1..m-1$ (shifted by one); the test must fail.
2. **Exact-law value.** On the `survival_grid_law` law with every nuisance passed as its truth
   (the existing oracle-learner pattern of the exact-law LTMLE tests), the stored RMST of each
   regimen equals `grid.rmst_truth` to 1e-10, and the RMST difference equals the difference of
   truths. The RMTL difference of each cause equals the difference of `grid.rmtl_truth` (its
   sign is set separately, `estimator.py:2830-2834`). The law has a nonzero treatment effect on
   both, so a sign error in `versus` cannot vanish at the truth. **Mutation control:** reverse the
   sign of the `versus` weights in `rmst` and, separately, in `rmtl`; each difference test must
   fail by more than 10 × the tolerance.
3. **Causes (nonzero witness for the cause index).** A competing-risk `TimeToEvent` with two
   causes whose incidences differ by construction: $\sum_j \mathrm{RMTL}_{d,j} + \mathrm{RMST}_d
   = \tau$ to 1e-12 on both routes; each RMTL equals its own cause's weighted sum. **Mutation
   control:** swap the cause labels in `restricted_index`; the per-cause check must fail.
4. **Elimination.** With `eliminate=("2",)` the RMST reads the remaining cause only and differs
   from the RMST without elimination (nonzero witness that the eliminated mask reaches the sum).
5. **Contrast equals difference of levels.** Same seed: `RegimeContrast` stored RMST difference
   equals `RegimeMean`'s level difference, value and curve, to 1e-12.
6. **Stored equals computed, at two τ.** On an engine `LTMLE(..., restricted_horizons=(τ1, τ2))`
   fit on an uneven grid, each stored estimate equals its own from-risks computation (the private
   path) exactly, so a lookup that returns the wrong τ fails; in a single fit, in a `repeats=2`
   fit (median rule), and with `n_bootstrap=5`: the derived percentile interval matches, and
   `result.bootstrap.draws[rmst_name]` equals the weighted sum of the risks' draws column by
   column (a wrong weight in the stored draws would otherwise pass). Lookups by `7`, `7.0` and,
   on a unit grid, the integer node all return the same stored estimate.
7. **Requested horizons and keys.** On grid `(1, 2.5, 4, 7, 9)`,
   `RegimeMean(horizons=(2.5,), restricted_horizons=(7.0,))`: the engine is built with horizons
   $\{1, 2.5, 4\}$, the report holds the risk at 2.5 and the restricted means only, and its
   parameter keys equal its estimates. On the same grid with `horizons=None`, the restricted key's
   `horizon` equals the risk key's `horizon` at grid time 7 (both 4), and `to_frame()` shows 7.0 in
   the `time` column of both rows. **Mutation control:** store τ instead of m in the key; the
   equality fails. A one-step hazard fit (`survival_model="hazard", targeting="one_step"`) pins
   that the declared risk moves when the field adds times (the documented exception), and an
   iterated-mean fit pins that it does not.
8. **Refits and the replay carry the names.** On the binned study result,
   `refute(result, estimand="rmst_regimen[one vs zero @ t=m]", tests=("subset",),
   n_replicates=2, random_state=0)` runs, and `truncation_curve(result)` returns a row for the RMST
   name at each bound, whose value at the fitted bound equals the stored estimate
   (`_fitted_replay_matches` true). **Mutation controls:** (a) set
   `template.restricted_horizons = ()` in `_refit_template`; the refute call must raise
   `KeyError`. (b) Skip the restricted rebuild in `_refit_bound`; the truncation curve must raise
   the replay's `RuntimeError` ("omitted reported parameters").
9. **Support labels.**
   - The `G14.survival` configuration (held, five nodes, in sample, one event, the study's
     learners): the RMST difference reads `supported` with row `G14.survival`; the level RMST
     reads `experimental` with "Row G14.survival licenses no restricted mean for this estimate."
     **Mutation control:** remove `"restricted_mean_difference"` from the row; the first assertion
     must fail.
   - `G11.nodes4` and `G12.nodes4` configurations (`make_longitudinal_survival`, four nodes): level
     and difference read `supported`.
   - A four-node held fit (no row with the kinds), a competing-risk RMTL, a hazard-model fit and an
     SDR fit: `experimental`, each naming its row.
   - Engine route: `LTMLE(...).fit(...).rmst("arm1", 5, versus="arm0")` on the G14
     configuration now reads `supported` (the label change of section 1.5, stated in the PR).
   - A ratio on `G14.survival` still reads experimental (the new kinds license no ratio).
10. **Continuous parity.** `TimeToEvent(grid="continuous")` with
    `RegimeMean(arms, horizons=(0.5, 1.0), restricted_horizons=(1.0,))` equals
    `ContinuousSurvivalTMLE((0.5, 1.0), restricted_horizons=(1.0,), arms=..., reference=...,
    **continuous_kwargs(method)).fit_data(study.data)` estimate by estimate, value, standard
    error and support record (labels come from the engine). The test that replaced part (a)'s
    `test_the_restricted_mean_redirect_runs` takes its alternative from `ENGINE_ONLY` and asserts
    it contains `RegimeMean(regimens, horizons=..., restricted_horizons=(tau,))` and
    `result.rmst(arm, tau)`, then runs that study call (impl-a-review finding 3's rule: the text
    and the call are tied).
11. **Refusals.** One test per R-g1 to R-g10 and R10: type, reason code, condition and alternative
    text; the identify-time ones with a learner whose `fit` raises, to show they fire before any
    learner. R-g7: `available_methods()` with the field lists the same unavailable methods as
    without it, plus R-g5 and R-g6. Update `test_an_engine_only_setting_raises_its_own_refusal`
    (`test_method_engine_options.py:627-640`) for the new text, and add `restricted_horizons` to
    `_STUDY_SET` (`:763-777`); LTMLE and SDR are already in the reach test (`:780-806`). Update
    `test_survival_drtmle.py:766` for R-g5's text.
12. **Band.** A `RegimeMean(horizons=None, restricted_horizons=(τ,), simultaneous=True)` study fit
    keeps the engine's band and its support; the restricted means are not members. **Mutation
    control:** let the restricted names into the narrowing family; the band's support must turn
    experimental and the test fail.
13. **Typed contrast read (probe 1).** On a `RegimeContrast` study result without the field,
    `result.rmst("one", 5)` raises R-g8 (not `KeyError`).
14. **Serialization.** `result.save()`/`cleverly.load()` round trip keeps `restricted_horizons`,
    `restricted_index`, the estimates and the parameter keys (no old-format test).
15. **E-value.** On a binned result with stored restricted means, `evalue(result,
    "rmst_regimen[...]")` and `evalue(result, (rmst_a, rmst_b))` raise the existing refusals whose
    texts section 3.5 quotes (no code change; the test guards that the stored names stay out of
    `parameter_index`).
16. **Score rows.** `score_equations` on a binned restricted result has one row per restricted
    mean, labelled as the combination of the risks' equations, judged against the summed
    tolerance (3.6), and passing on a converged fit; the risks' rows are unchanged.
17. **Exact-time redirect.** On a study `ContinuousSurvivalResult`, `result.rmst(arm, τ')` for an
    undeclared τ' raises R-g10, whose alternative names `restricted_horizons=` on `RegimeMean` or
    `RegimeContrast` (asserted in test 10's module).

## 5. Studies

**No new study, no regeneration, 0 CPU-h.** The restricted means add no estimator path: the
exact-time route builds the same engine call as the study measured, and the binned route sums the
same targeted risks with the same arithmetic the registered RMST cells measured
(`point_survival_properties.py:297-298`, `full_refit_bootstrap_properties.py:315-318` call
`result.rmst`). Moving the sum into `fit` (3.2) changes where it runs, not what it returns
(test 6). One behaviour does move: on the one-step hazard walk the times the field adds join the
walk and move the declared risks slightly (3.2, test 7). That fit is still a TMLE of every risk
and restricted mean it reports, and no row licenses restricted means on the hazard model, so no
supported label rests on it. Support labels are recomputed by the fast suite from the committed artifacts.

| composition | route | what covers it | label |
| --- | --- | --- | --- |
| RMTL each arm and cause, RMST each arm, and their differences: two causes, n ≥ 1,000, cross-fitted, default libraries and `MEASURED_DEFAULTS`, one τ at or before the last target time, 67% to 85% of events by τ | exact times | `continuous-survival-functionals` (25 gated rows, 9 of them the `rmst`/`rmtl` levels and differences; `rmst_rd` calibration coverage 0.9446, SE ratio 0.9958, 3,200 draws), through `continuous_survival_support` (`survival/result.py:293-525`) | supported |
| the same outside any of those conditions: one or three causes, n < 1,000, in sample, other learners or settings, two or more τ, τ past the last target time, an event share outside the band, any bootstrap interval | exact times | engine reasons (`survival/result.py:205-233, 406-470`; "No bootstrap interval of this engine reads supported", `engine.py` docstring) | experimental (X6) |
| RMST difference, LTMLE iterated mean, one baseline treatment held over five nodes, in sample, one event, censoring | binned | `point-treatment-survival` cell `rmst_5` (coverage 0.9489, SE ratio 1.0019, 9,600 draws, both derived controls pass), row `G14.survival` + `restricted_mean_difference` | supported |
| RMST level on that configuration | binned | no cell measures a level there | experimental |
| RMST level and difference, LTMLE iterated mean, four treatment nodes, in sample | binned | `full-refit-bootstrap-and-derived-contrasts` cells `rmst_survival` (0.949, 0.9972) and `rmst_contrast_survival` (0.9467, 1.0047), 4,000 draws each, row `G11.nodes4` | supported |
| the same, cross-fitted | binned | cells `rmst_crossfit` (0.953, 1.037) and `rmst_contrast_crossfit` (0.955, 1.035), row `G12.nodes4` | supported |
| everything else on the binned route: other node counts, competing-risk RMST and RMTL, the hazard model, SDR, the collaborative TMLE (interval withheld already), weights, clusters, `eliminate=`, stochastic or modified policies, separable regimens, repeats | binned | the input risks' rows lack the kinds | experimental (or withheld, from the risks' status) |
| `SurvivalDRTMLE`, the baselines | binned | refused (R-g5, R-g6) | refused |

Why one-event RMTL needs no extra cell: on a one-event fit $\mathrm{RMTL}_d = \tau - \mathrm{RMST}_d$
with the negated curve, so its interval is the RMST's reflected; the same kinds license it. The
competing-risk RMTL has no measured cell anywhere on the binned route, so it reads experimental.

A level licensed by a difference cell (or the reverse) was rejected: a common bias of both arms
cancels in a difference, so `rmst_5` cannot certify a level, which is why the two kinds are
separate.

## 6. Plots and assessment

New sweep kinds (`tests/unit/_capability_sweep_support.py`, `KINDS` at `:2826`) and plot families
(`tests/unit/test_plotting_result_matrix.py`, `PLOTS` at `:79-90`, fits at `:432-442`). Each
expectation cell is pinned from a run, and each new kind's row snapshot must equal its twin's
except where the table says otherwise.

| new result | sweep kind | twin |
| --- | --- | --- |
| engine, `LTMLE(regimens, restricted_horizons=(τ,))` on `make_point_survival(n_times=4)` (rows `*_READ, *_POINT`, the shape of `competing`) | `ltmle_restricted` | new engine kind, itself the twin |
| binned study, `RegimeMean(..., restricted_horizons=(τ,))` on the same data | `study_time_to_event_restricted` | `ltmle_restricted` (add to `STUDY_TWINS`, `:2807`, which maps a study kind to an engine kind; this also checks study and engine parity of the field) |
| binned study, `RegimeContrast(..., restricted_horizons=(τ,))` | `study_time_to_event_restricted_contrast` | `ltmle_restricted` (add to `STUDY_TWINS`) |
| exact-time study, `RegimeMean(..., horizons, restricted_horizons=(τ,))` | `study_continuous_survival_restricted` | `continuous_survival+restricted` (add to `STUDY_TWINS`, `:2807`) |

Plot families: `ltmle_restricted`, `time_to_event_restricted_study`,
`time_to_event_restricted_contrast_study` (expectations as `time_to_event_ltmle`), `continuous_survival_restricted_study` (as
`continuous_survival_restricted`, `:863-874`).

| operation | binned restricted result | exact-time restricted result |
| --- | --- | --- |
| `forest` | supported: draws the risks and the restricted means. `forest` panels by scale only (`plotting/_forest.py:5, 22`), so a level RMST (time units) shares the "level" panel with the risks; this part records that as a stated limit in `docs/api/plotting.md` rather than splitting panels, since the exact-time engine result has the same mix today. Test: the restricted names appear among the drawn rows | unchanged (engine result; same limit) |
| `curve` | supported: `measure="curve"` draws the declared risks; `measure="rmst"`/`"rmtl"` draws the stored value where one exists and computes the other grid times where the risks are present; with declared `horizons=` it draws the stored restricted means alone (3.5; tests on an engine result, which keeps every grid time, and on the contrast family, which draws the differences) | unchanged: `measure="rmst"` already draws them (`_continuous_curve.py`) |
| `influence` | supported: a restricted mean carries its curve (test on the RMST name) | unchanged |
| `overlap`, `weights`, `balance`, `learners`, `calibration` | unchanged: read the nuisances, which the field does not change | unchanged (`calibration` refuses as its twin) |
| `repeats` | unchanged: "ValueError: this fit has one cross-fitting"; with `repeats=2` the stored draws hold the restricted names (test 6) | unchanged (refuses as twin) |
| `bootstrap` | unchanged: "holds no bootstrap" without `n_bootstrap`; with it, each restricted mean has its derived percentile interval (test 6) | unchanged |
| `refute` | supported for `subset`, `random_common_cause` and, on a difference, `placebo` (null 0); a level refuses `placebo` and `negative_control_outcome` by the existing no-fixed-null rule (test 8) | unchanged: "random_common_cause and subset on any estimate" (`refute.py` docstring); `placebo` refuses a restricted name as for any non-`ate`/`rr` name |
| `truncation_curve` | supported: `_refit_bound` rebuilds the restricted means from each replay's risks and `_fitted_replay_matches` compares them (3.2), so each row carries the RMST at its bound (test 8, with mutation (b)) | unchanged |
| `nuisance_models`, `support` | supported: read the fit | unchanged |
| `score_equations` | supported: one row per restricted mean, the combination of the risks' equations, judged against their summed tolerance (3.6, test 16); the risks' rows unchanged | unchanged: the engine lists the RMTL targets' equations |
| `evalue` | refused by the existing time-to-event refusals (section 3.5; test 15) | refused already (probe 4) |
| omitted-variable bounds (`contour`, `elements`, `omitted_confounding`, `robustness_value`, `benchmark`, `marginal_bounds`) | unchanged: refused on every longitudinal fit, as for the twin | unchanged |
| `simulated_confounding` | unchanged: not a longitudinal row | supported as its twin (`continuous_survival+restricted` lists it) |
| `missingness`, `tipping_gamma` | unchanged: point-treatment rows only | unchanged |
| `sensitivity`, `confounding`, `targeting`, `zipper` plots | unchanged: take other objects (`OTHER_INPUTS`) | unchanged |

No owned exemption is needed.

## 7. Docs

Follow `CLAUDE.md` "Documentation writing"; run `python -m tests.prose`, judge each finding,
`--update`, record reasons in `tests/prose-report.md`, and `nox -s docs`. Reader review for the
rewritten survival.md sections.

- `docs/user-guide/survival.md`
  - "Ratios and the restricted mean survival time" (`:114-155`): lead with
    `RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4), restricted_horizons=(4,))` and
    `RegimeContrast(..., restricted_horizons=(4,))`, then `result.rmst("arm1", 4, versus="arm0")`.
    Define the RMST in plain words once. State the grid condition in plain words: an event counts
    at the next check time, so this average is never below the exact-time one and is above it by
    less than the longest gap between check times. Say that the name keeps the time point's
    position on the grid while the `time` column of `to_frame()` gives τ, that the fit needs a
    risk at every grid time before τ, which costs $K(K+1)/2$ regressions per plan and cause on the
    default model (`longitudinal-tmle.md:1000-1001`; `planned_fits` counts it), and that on the
    one-step hazard model those extra times nudge the reported risks. Say the binned interval is a
    plain (symmetric) interval, unlike the exact-time one, which is bounded on (0, τ)
    (`inference.md:63`). Keep `ratio` second. Link the support labels to
    `results-assessment.md` and the evidence to the method-evidence pages; do not copy the row
    table.
  - "Restricted means and risk ratios with exact times" (`:291-337`): lead with the study call on
    `TimeToEvent(grid="continuous")` with `restricted_horizons=(2.0,)` on the estimand; keep the
    existing support paragraph (67% to 85%) by link to the functionals page; move the
    `ContinuousSurvivalTMLE` call to a Details dropdown.
- `docs/user-guide/methods-learners.md:257-261`: `restricted_horizons=` is declared on the
  estimand; the method refusal names the estimand.
- `docs/user-guide/results-assessment.md:158-161`: "a restricted mean is `supported` only when its
  row lists the restricted-mean kind of its scale (level or difference) and every input is
  `supported`; a ratio or contrast needs the `derived` kind".
- `docs/technical-reference/longitudinal-tmle.md` "Functionals of a fitted result"
  (`:1960-2011`): a subsection on the estimand field: the engine `restricted_horizons=`, the
  read-from-targeted-risks argument with its score identity, the binned versus exact RMST bound,
  the support table rows of section 5 (statistician page, table kept), and the refusals R-g2,
  R-g3, R-g5, R-g6, R-g8.
- `docs/technical-reference/continuous-time-survival.md` "Restricted means, ratios and the curve"
  (`:338-392`) and "What is refused" (`:593-619`): the study route, and that the estimand field is
  the declaration of the walk's extra targets.
- `docs/technical-reference/scope-and-refusals.md` "Engine settings on a method object"
  (`:724-748`): row `:747` takes R10's new text; a new short section "Restricted means on the
  study route" with R-g1 to R-g10.
- `docs/api/plotting.md:136-137`: `curve(result, measure="rmst")` on both routes (binned: every
  grid time where the risks are present, the stored values otherwise), and the forest's shared
  level panel as a limit.
- `docs/technical-reference/inference.md:295, 448, 452`: check only (a stored restricted mean
  follows the derived rules listed there); `:63` stays exact-time only.
- `docs/technical-reference/longitudinal-tmle.md`, same subsection: the score-equation row of a
  restricted mean (3.6).
- `docs/technical-reference/evidence.md:571` (RMST and RMTL row) and `index.md`: the study
  route and the three binned rows that license restricted means.
- Method-evidence pages: `point-treatment-survival` (the `rmst_5` cell now licenses `G14.survival`'s
  restricted-mean difference), `full-refit-bootstrap-and-derived-contrasts` (`G11.nodes4`,
  `G12.nodes4`), `continuous-survival-functionals.md` (one sentence: the study route reaches the
  same fit).
- API docstrings: `RegimeMean`, `RegimeContrast` (field, example), `ParameterKey`,
  `LTMLE`/`SDR` (`restricted_horizons`), `SurvivalDRTMLE` (refusal), `LongitudinalResult.rmst`/
  `rmtl` (stored read, node normalization, Raises entries for R-g8), `Kind` and
  `combine_support` docs in `_support.py`, `linear_functional`'s new keyword,
  `ContinuousSurvivalResult.rmst`/`rmtl` (R-g10). `EXAMPLE_TARGETS` lists
  `cleverly.RegimeContrast` (`test_documentation_api.py:55`) and not `RegimeMean`, so
  `RegimeContrast`'s new example is required and runs in the fast tier with explicit learners;
  `RegimeMean` gets the field documented without a required example.
- `docs/roadmap.md`: X123 gains "(g) Restricted means (RMST, RMTL by cause) on `RegimeMean` and
  `RegimeContrast` for time-to-event designs, binned and exact." No roadmap item opens: the
  experimental compositions are already X6 (k) (exact) and fall under the binned rows' own items.
  X62 (g) (`roadmap.md:1590`): the RMST under `SurvivalDRTMLE` takes R-g5's reason (the drift
  reductions' unaudited remainder) in place of "the joint curve of separately targeted horizons".
- Release notes for the next version: the `G14.survival` RMST and one-event RMTL differences turn
  `supported` on the engine route too (Q6).
- No notebook changes (examples show workflows; the survival notebooks may adopt the field later
  under X108/X120).

## 8. Order of work

Depends on part (a) merged (R10, `ENGINE_ONLY`, `test_method_engine_options.py`). Part (b) also
edits `study.py`; rebase on whichever lands first.

1. Support kinds and the `support_kind` keyword (3.3), with test 9's engine-route assertions.
2. The engine field on LTMLE/SDR, the fit hook, the node-indexed `restricted_index`, stored
   reads with `_restriction` normalization, the `to_frame` time column, the `_refit_bound`
   rebuild and `_fitted_replay_matches` comparison, R-g5 on `SurvivalDRTMLE`, R-g8, R-g9 (3.2),
   the score rows (3.6), with tests 1 to 6, 8, 13, 14, 16.
3. The estimand field, identify, availability, engine builders, narrowing and keys (3.1), R-g1 to
   R-g7, R-g10, R10 (3.4), with tests 7, 10, 11, 12, 17.
4. The plotting change (3.5), the `ltmle_restricted` engine kind, the study kinds and plot
   families (section 6), test 15.
5. Docs and docstrings; prose ledger; `nox -s docs`; fast suite
   (`pytest -q -n auto --dist loadgroup`).

## 9. Open questions (answered by the review; rev 2 adopts each answer)

- **Q1. A field on `RegimeMean`/`RegimeContrast`, or new estimand classes
  (`RestrictedMean`/`RestrictedMeanContrast`)?** Recommend the field. An RMST is the mean outcome
  $E\min(T^d, \tau)$ under the regimen, which is `RegimeMean`'s definition; on the exact-time
  route the restricted means and the risks are targeted jointly, so one declaration of both is the
  honest shape (declaring τ visibly changes the walk, and the docs say so); and plan-a Q2 named
  "`RegimeMean`/`RegimeContrast` beside `horizons`" first. New classes would duplicate regimen,
  reference and horizon handling and would still return the risks on the exact-time route.
  **Adopted** (review: field, with the `measure` key field and the node-index convention).
- **Q2. Refuse the baselines (R-g6)?** Recommend refuse: the field is new work on the study route,
  and the 2026-11-14 decision bars extending non-TMLE estimators. Their engine `result.rmst()`
  stays. **Adopted.**
- **Q3. Narrow the exact-time study result?** Recommend no in this part: the continuous route has
  never narrowed (`study.py:7094-7098`), its result methods read the whole family, and narrowing
  belongs to a change of that convention for `RegimeMean`/`RegimeContrast` together, not to (g).
  **Adopted.**
- **Q4. Restricted means under incremental or modified-policy estimands?** Recommend out of scope:
  the extension is linear and natural, but no reader page needs it and no cell measures it; add it
  when a page does. **Adopted**: those estimands carry no such field, so nothing needs refusing.
- **Q5. `SurvivalDRTMLE`.** Keep the refusal (R-g5, X62) with the review's condition: "Its drift
  correction regresses residuals on scalar indices of the initial fits (Díaz 2019, Section 5), a
  pattern whose remainder has not been audited for any new target." **Adopted**; the unaudited
  path goes to the tracker as a note.
- **Q6. Label change on the engine route.** `G14.survival`'s RMST difference turns `supported` on
  `LTMLE(...).rmst()` too. Recommend accept and state it in the PR: the cell measured exactly that
  estimate, and the old label was an artefact of one kind covering every derived estimate.
  **Adopted**: stated in the PR and the release notes, and it covers the one-event RMTL
  difference on `G14.survival` too.

## Changes in rev 2

| review finding | fix in rev 2 |
| --- | --- |
| major 1: the truncation curve replays through `_refit_bound`/`_fitted_replay_matches` and would raise | 3.2 "The truncation replay": `_refit_bound` rebuilds the restricted means from the replayed risks with the shared helper before its `missing` check, and `_fitted_replay_matches` compares them; the other whole-estimate consumers are audited (3.2, 3.6). Section 6 `truncation_curve` row rewritten. Test 8: refute mutation is now "`template.restricted_horizons = ()` in `_refit_template`", plus a second mutation "skip the rebuild in `_refit_bound`" that must raise the replay's `RuntimeError` |
| major 2: keys mixed grid time and node index | 1.1, 3.1, 3.2: names, `ParameterKey.horizon` (still `int | None`) and `restricted_index` carry the node index m from `_restriction`; every lookup normalizes τ through `_restriction`; `to_frame` gives the grid time in `time`. Test 7 asserts equal `horizon` for the RMST and risk keys at grid time 7 on an uneven grid, with a mutation control; test 6 checks `7`, `7.0` and the unit-grid node |
| minor 3: one-step hazard walk moves declared risks | LTMLE docstring (3.2), section 5 and survival.md say so; test 7 pins both the one-step change and the iterated-mean invariance; survival.md states the $K(K+1)/2$ cost |
| minor 4: E-value already refused; false rationale | 3.5: no code change, rationale removed, test 15 pins the existing texts |
| minor 5: derived bootstrap kind undecided | 1.5, 3.3: the bootstrap keeps `derived`; `test_ltmle_bootstrap.py:501` unchanged; the `median_derived` keyword dropped |
| minor 6: exact-time undeclared-τ advice | new R-g10 (alternative adds the estimand field); test 17 |
| minor 7: binned twins did not exist | new engine kind `ltmle_restricted` as twin of both study kinds in `STUDY_TWINS`, with its plot family |
| minor 8: missing pages | section 7 adds `docs/api/plotting.md:136-137`, `inference.md` (check), roadmap X62 (g), and the interval-form sentence in survival.md |
| minor 9: witnesses and `score_equations` | test 6 at two τ and the `bootstrap.draws` column; test 2 adds the RMTL difference and its `versus` mutation; new 3.6 and test 16 for the score rows (summed tolerance); forest mixed units recorded as a limit |
| minor 10: R-g5 wording | condition replaced by the review's; `test_survival_drtmle.py:766` and roadmap X62 (g) listed |
| minor 11: curve losing computable times | 3.5: stored where present, computed where the risks are present, stored alone only when risks are missing |
| nit 1 | 1.2 and 3.2 say `SurvivalCTMLE` passes the field through `**refused` |
| nit 2 | `expression` anchor `:3374` |
| nit 3 | `rmst_crossfit` 0.953 (and 0.955, 1.037, 1.035) |
| nit 4 | "25 gated rows, 9 of them restricted means" |
| nit 5 | section 7 states `EXAMPLE_TARGETS` lists `RegimeContrast` only |
| nit 6 | 3.1: R-g5/R-g6 apply after existing blockers and do not override them; separable precedent removed |
| nit 7 | R-g8 says why it refuses rather than computing from differences |
