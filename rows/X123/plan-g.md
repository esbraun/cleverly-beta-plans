# X123 part (g) plan: restricted means in CausalStudy (rev 1)

Planner: cloud thread, 2026-11-25. Code read in the worktree `/home/user/wt-x123-a` (branch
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
   `RegimeContrast.restricted_horizons`: a sequence of restriction times, default `()`. Each τ
   adds, for every regimen, `rmst_regimen[d @ t=τ]` and `rmtl_regimen[d, cause @ t=τ]` (one per
   cause; `rmtl_regimen[d @ t=τ]` on a one-event design) to a `RegimeMean`, and the differences
   against the reference (`rmst_regimen[d vs ref @ t=τ]`, `rmtl_regimen[d vs ref, cause @ t=τ]`)
   to a `RegimeContrast`, beside the risks or risk differences at `horizons=` that the estimand
   already reports. The names are the engines' own (`survival/result.py:860`,
   `estimator.py:2690-2693, 2842-2845`).
2. **Binned route** (`TimeToEvent` with a grid, a survival or competing-risk
   `LongitudinalTreatment` or `LongPanel`), methods `tmle` (LTMLE, both survival models), `sdr`
   and `collaborative_tmle` (`SurvivalCTMLE`). The engine gains `restricted_horizons=` (on
   `LTMLE` and `SDR`; `SurvivalCTMLE` inherits it from `LTMLE`) and reports the restricted means
   in `estimates`, read from the targeted risks by the existing `rmst`/`rmtl` arithmetic
   (`estimator.py:2601-2846`). The study requests every grid time below the largest τ. Section 2
   says why this reading is the TMLE of the restricted mean.
3. **Exact-time route** (`TimeToEvent(grid="continuous")`, method `tmle`): the study passes
   `restricted_horizons=` to `ContinuousSurvivalTMLE`, whose walk targets the RMTLs
   (`engine.py:423-428, 1385-1391`). The engine path, labels and limits are unchanged.
4. **Reads on the result.** `LongitudinalResult.rmst(d, τ)` and `rmtl(d, τ, cause)` return the
   stored estimate when τ is one of the result's `restricted_horizons` (the same arithmetic, so
   the same number), and compute from the risks otherwise, as today.
   `ContinuousSurvivalResult.rmst`/`rmtl` are unchanged.
5. **Support.** Two new support kinds, `"restricted_mean"` (a level) and
   `"restricted_mean_difference"` (a difference against another regimen). The rows whose cells
   measured an RMST license them (section 5 table). `G14.survival`'s RMST difference then reads
   `supported`, on the study and the engine route alike.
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
  condition "SurvivalDRTMLE reports no restricted mean. Its drift correction regresses residuals
  on scalar indices of the initial fits, horizon by horizon (Díaz 2019, Section 5), and no
  restricted mean of that fit has been derived or measured."; alternative "Fit method='tmle'.".
  The same condition replaces `RMST_REFUSAL`'s (`drift.py:1311-1317`), whose stated reason
  ("only the requested horizons are" targeted) is false when every horizon is requested; its
  engine-route alternative stays. `SurvivalDRTMLE(restricted_horizons=(τ,))` raises it at
  construction. Why refuse rather than extend by linearity: the drift engine fits reduced
  regressions on an estimated index (`drift.py:9-14`), the pattern of
  `guide/linear-remainder-audit.md`, and no registered cell for it is non-H1 with an estimated
  index; extending it adds a target to a path whose remainder this part cannot audit.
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
  mean.". The engine route never meets it (an engine result reports levels).
- **R-g9, a τ the result did not declare and cannot sum** (existing `ValueError`,
  `estimator.py:2592-2598`): the sentence gains "or declare restricted_horizons=(tau,) on the
  estimand" after "Refit with horizons=None or include ...".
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
  the `longitudinal` branch of `expression` (`:3367-3368`) appends ", with the restricted means up
  to {τ, ...}" when non-empty.
- `ParameterKey` (`:3504-3540`): add `measure: Literal["rmst", "rmtl"] | None = None`; a restricted
  key carries `horizon=τ` (the field's annotation widens to `float | int | None`).
- `_identify_point` (`:5027-5033`): R-g1 when the estimand carries a non-empty field.
- `_identify_longitudinal` (`:5112-5190`): read the field from `RegimeMean`/`RegimeContrast`
  (`:5131-5133`), raise R-g2 when the held data report no curve, and R-g3 for each τ against the
  held grid; pass `restricted_horizons=` into the functional.
- `_identify_continuous` (`:4855-4898`): accept the field, run R-g4, pass it into the functional.
  `horizons=` stays required (`:4874-4878`): the walk needs target times.
- `available_methods` (`:5979-6143`): when `functional.restricted_horizons`, set `drtmle` to R-g5
  and `gcomp`, `ipw`, `parametric_gformula` to R-g6, after the existing blockers (an existing
  refusal keeps precedence, as the separable block does at `:6084-6100`).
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
  from `restricted_index` (regimen, reference, cause, τ, measure), so the keys still equal the
  estimates (the check at `:7253-7256`).

### 3.2 The binned engines (`longitudinal/estimator.py`)

- `LTMLE.__init__` and `SDR.__init__` (`:9202`, `:9656` classes): add
  `restricted_horizons: Sequence[float] = ()`, documented ("Each τ adds every regimen's RMST and
  RMTL to each cause, and their differences against the reference, read from the targeted risks
  at the grid times below τ; it changes no risk. The fit refuses a τ whose lower grid times are
  not in `horizons=`."). `SurvivalCTMLE` inherits it. `SurvivalDRTMLE` raises R-g5 for a non-empty
  value. `IPSI` and `_Baseline` take no such parameter.
- `_SequentialEstimator.fit`, after `_attach_bootstrap` and before `record_fit`
  (`:6375-6418`): when `restricted_horizons`, build each restricted estimate with the existing
  `rmst`/`rmtl` code on the built result (so `_linear` gives the repeat rule and the derived
  bootstrap), add each to `estimates`, to each `LongitudinalRepeat.estimates` (per-draw, by the
  single-draw functional), and to `bootstrap.draws` (by `linear_function`), and record
  `restricted_index: Mapping[str, tuple[str, str | None, str | None, float, str]]`
  (regimen, versus, cause, τ, measure). The names never enter `parameter_index`, because
  `_levels()` reads every level-scale name of that index as a risk (`:2339-2349`).
- `_refit_template` keeps `restricted_horizons`, so `refit` (`:8337-8370`), and through it
  `refute`, `truncation_curve` and the bootstrap replicates, report the same names.
- `LongitudinalResult` (`:1852`): fields `restricted_horizons: tuple[float, ...] = ()` and
  `restricted_index`; `rmst`/`rmtl` (`:2601`, `:2741`) return the stored estimate when the
  requested `(regimen, versus, cause, τ)` is in `restricted_index` (looked up by key, never by
  parsing a name), otherwise compute as today; R-g8 in `_risk_names` (`:2579-2599`); R-g9's added
  clause. `to_frame`, `summary` and `to_dict` list the restricted estimates as any estimate.
- `_restriction` (`:2544-2577`) becomes a module function used by the identify step (R-g3).

### 3.3 Support (`_support.py`, `_support_rows.py`, `inference/results.py`)

- `Kind` (`_support.py:108-118`): add `"restricted_mean"` and `"restricted_mean_difference"`;
  `_KIND_NAMES` (`:1670-1680`): "restricted mean", "restricted mean difference".
- `smooth_contrast` (`inference/results.py:457`), `linear_functional` (`:1422`) and
  `median_derived` (`:704`): a keyword `support_kind: Kind = "derived"` passed to
  `combine_support`. `rmst`/`rmtl` pass `"restricted_mean"` for a level and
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

- `sensitivity/evalue.py`: on a `LongitudinalResult`, a name in `restricted_index` raises the
  refusal the continuous route raises (probe 4), worded for the binned fit: "an E-value reads a
  risk ratio, and {name!r} is a restricted mean in units of time." alternative: "Pass the two
  regimens' risks at one grid time, evalue(result, ('risk_regimen[a @ t=g]',
  'risk_regimen[b @ t=g]')).", code `different_estimand`. Without it the branch
  selection could read an RMST difference as a Gaussian mean difference (`evalue.py:768`), the
  standardized-difference approximation of a different outcome.
- `plotting/_curves.py:_restricted` (`:1432-1467`): on a result with `restricted_horizons`, draw
  the stored estimates at those times (as `_continuous_curve.py:121-132` does), so
  `curve(result, measure="rmst")` works on a study result that holds only the declared risks;
  otherwise unchanged.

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
   truths. The law has a nonzero treatment effect on the RMST, so a sign error in `versus` cannot
   vanish at the truth. **Mutation control:** reverse the sign of the `versus` weights; the
   difference test must fail by more than 10 × the tolerance.
3. **Causes (nonzero witness for the cause index).** A competing-risk `TimeToEvent` with two
   causes whose incidences differ by construction: $\sum_j \mathrm{RMTL}_{d,j} + \mathrm{RMST}_d
   = \tau$ to 1e-12 on both routes; each RMTL equals its own cause's weighted sum. **Mutation
   control:** swap the cause labels in `restricted_index`; the per-cause check must fail.
4. **Elimination.** With `eliminate=("2",)` the RMST reads the remaining cause only and differs
   from the RMST without elimination (nonzero witness that the eliminated mask reaches the sum).
5. **Contrast equals difference of levels.** Same seed: `RegimeContrast` stored RMST difference
   equals `RegimeMean`'s level difference, value and curve, to 1e-12.
6. **Stored equals computed.** On an engine `LTMLE(..., restricted_horizons=(τ,))` fit, the stored
   estimate equals the from-risks computation (the private path) exactly, in a single fit, in a
   `repeats=2` fit (median rule) and with `n_bootstrap=5` (the derived percentile interval).
7. **Requested horizons.** `RegimeMean(horizons=(g_2,), restricted_horizons=(g_4,))`: the engine
   is built with horizons $\{g_1, g_2, g_3\}$, the report holds `risk_regimen[d @ t=g_2]` and the
   restricted means only, and its parameter keys equal its estimates.
8. **Refits carry the names.** `refute(result, estimand="rmst_regimen[one vs zero @ t=τ]",
   tests=("subset",), n_replicates=2, random_state=0)` and `truncation_curve` run on the binned
   study result. **Mutation control:** drop `restricted_horizons` from `_refit_template`; the
   refute call must raise `KeyError`.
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
11. **Refusals.** One test per R-g1 to R-g9 and R10: type, reason code, condition and alternative
    text; the identify-time ones with a learner whose `fit` raises, to show they fire before any
    learner. R-g7: `available_methods()` with the field lists the same unavailable methods as
    without it, plus R-g5 and R-g6. Update `test_an_engine_only_setting_raises_its_own_refusal`
    (`test_method_engine_options.py:627-640`) for the new text, and add `restricted_horizons` to
    `_STUDY_SET` (`:763-777`) with LTMLE and SDR in the reach test (`:780-806`).
12. **Band.** A `RegimeMean(horizons=None, restricted_horizons=(τ,), simultaneous=True)` study fit
    keeps the engine's band and its support; the restricted means are not members. **Mutation
    control:** let the restricted names into the narrowing family; the band's support must turn
    experimental and the test fail.
13. **Typed contrast read (probe 1).** On a `RegimeContrast` study result without the field,
    `result.rmst("one", 5)` raises R-g8 (not `KeyError`).
14. **Serialization.** `result.save()`/`cleverly.load()` round trip keeps `restricted_horizons`,
    `restricted_index`, the estimates and the parameter keys (no old-format test).
15. **E-value.** `evalue(result, "rmst_regimen[...]")` on a binned result raises the section 3.5
    refusal.

## 5. Studies

**No new study, no regeneration, 0 CPU-h.** The restricted means add no estimator path: the
exact-time route builds the same engine call as the study measured, and the binned route sums the
same targeted risks with the same arithmetic the registered RMST cells measured
(`point_survival_properties.py:297-298`, `full_refit_bootstrap_properties.py:315-318` call
`result.rmst`). Moving the sum into `fit` (3.2) changes where it runs, not what it returns
(test 6). Support labels are recomputed by the fast suite from the committed artifacts.

| composition | route | what covers it | label |
| --- | --- | --- | --- |
| RMTL each arm and cause, RMST each arm, and their differences: two causes, n ≥ 1,000, cross-fitted, default libraries and `MEASURED_DEFAULTS`, one τ at or before the last target time, 67% to 85% of events by τ | exact times | `continuous-survival-functionals` (25 gated rows, all `rmst`/`rmtl` levels and differences; `rmst_rd` calibration coverage 0.9446, SE ratio 0.9958, 3,200 draws), through `continuous_survival_support` (`survival/result.py:293-525`) | supported |
| the same outside any of those conditions: one or three causes, n < 1,000, in sample, other learners or settings, two or more τ, τ past the last target time, an event share outside the band, any bootstrap interval | exact times | engine reasons (`survival/result.py:205-233, 406-470`; "No bootstrap interval of this engine reads supported", `engine.py` docstring) | experimental (X6) |
| RMST difference, LTMLE iterated mean, one baseline treatment held over five nodes, in sample, one event, censoring | binned | `point-treatment-survival` cell `rmst_5` (coverage 0.9489, SE ratio 1.0019, 9,600 draws, both derived controls pass), row `G14.survival` + `restricted_mean_difference` | supported |
| RMST level on that configuration | binned | no cell measures a level there | experimental |
| RMST level and difference, LTMLE iterated mean, four treatment nodes, in sample | binned | `full-refit-bootstrap-and-derived-contrasts` cells `rmst_survival` (0.949, 0.9972) and `rmst_contrast_survival` (0.9467, 1.0047), 4,000 draws each, row `G11.nodes4` | supported |
| the same, cross-fitted | binned | cells `rmst_crossfit` (0.9527, 1.0374) and `rmst_contrast_crossfit` (0.9547, 1.0348), row `G12.nodes4` | supported |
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
| binned study, `RegimeMean(..., restricted_horizons=(τ,))`, `make_point_survival(n_times=4)` | `study_time_to_event_restricted` | the same study without the field (rows of `competing`'s shape: `*_READ, *_POINT`) |
| binned study, `RegimeContrast(..., restricted_horizons=(τ,))` | `study_time_to_event_restricted_contrast` | the same |
| exact-time study, `RegimeMean(..., horizons, restricted_horizons=(τ,))` | `study_continuous_survival_restricted` | `continuous_survival+restricted` (add to `STUDY_TWINS`, `:2807`) |

Plot families: `time_to_event_restricted_study`, `time_to_event_restricted_contrast_study`
(expectations as `time_to_event_ltmle`), `continuous_survival_restricted_study` (as
`continuous_survival_restricted`, `:863-874`).

| operation | binned restricted result | exact-time restricted result |
| --- | --- | --- |
| `forest` | supported: draws the risks and the restricted means (test: the restricted names appear among the drawn rows) | unchanged (engine result) |
| `curve` | supported: `measure="curve"` draws the declared risks; `measure="rmst"`/`"rmtl"` draws the stored restricted means at `restricted_horizons` (test on the contrast family too, which draws the differences) | unchanged: `measure="rmst"` already draws them (`_continuous_curve.py`) |
| `influence` | supported: a restricted mean carries its curve (test on the RMST name) | unchanged |
| `overlap`, `weights`, `balance`, `learners`, `calibration` | unchanged: read the nuisances, which the field does not change | unchanged (`calibration` refuses as its twin) |
| `repeats` | unchanged: "ValueError: this fit has one cross-fitting"; with `repeats=2` the stored draws hold the restricted names (test 6) | unchanged (refuses as twin) |
| `bootstrap` | unchanged: "holds no bootstrap" without `n_bootstrap`; with it, each restricted mean has its derived percentile interval (test 6) | unchanged |
| `refute` | supported for `subset`, `random_common_cause` and, on a difference, `placebo` (null 0); a level refuses `placebo` and `negative_control_outcome` by the existing no-fixed-null rule (test 8) | unchanged: "random_common_cause and subset on any estimate" (`refute.py` docstring); `placebo` refuses a restricted name as for any non-`ate`/`rr` name |
| `truncation_curve` | supported: the refits report the restricted names (test 8) | unchanged |
| `nuisance_models`, `support` | supported: read the fit | unchanged |
| `score_equations` | unchanged: lists the risks' equations; a restricted mean has no equation of its own, its score is their combination (section 2) | unchanged: the engine lists the RMTL targets' equations |
| `evalue` | refused, `different_estimand` (section 3.5; test 15) | refused already (probe 4) |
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
    less than the longest gap between check times. Keep `ratio` second. Link the support labels to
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
  study route" with R-g1 to R-g9.
- `docs/technical-reference/evidence.md:571` (RMST and RMTL row) and `index.md`: the study
  route and the three binned rows that license restricted means.
- Method-evidence pages: `point-treatment-survival` (the `rmst_5` cell now licenses `G14.survival`'s
  restricted-mean difference), `full-refit-bootstrap-and-derived-contrasts` (`G11.nodes4`,
  `G12.nodes4`), `continuous-survival-functionals.md` (one sentence: the study route reaches the
  same fit).
- API docstrings: `RegimeMean`, `RegimeContrast` (field, example), `ParameterKey`,
  `LTMLE`/`SDR` (`restricted_horizons`), `SurvivalDRTMLE` (refusal), `LongitudinalResult.rmst`/
  `rmtl` (stored read, Raises entries for R-g8), `Kind` and `combine_support` docs in
  `_support.py`, `linear_functional`'s new keyword. `RegimeMean` and `RegimeContrast` are on the
  task spine if `EXAMPLE_TARGETS` lists them; the new example runs in the fast tier with explicit
  learners.
- `docs/roadmap.md`: X123 gains "(g) Restricted means (RMST, RMTL by cause) on `RegimeMean` and
  `RegimeContrast` for time-to-event designs, binned and exact." No roadmap item opens: the
  experimental compositions are already X6 (k) (exact) and fall under the binned rows' own items.
- No notebook changes (examples show workflows; the survival notebooks may adopt the field later
  under X108/X120).

## 8. Order of work

Depends on part (a) merged (R10, `ENGINE_ONLY`, `test_method_engine_options.py`). Part (b) also
edits `study.py`; rebase on whichever lands first.

1. Support kinds and the `support_kind` keyword (3.3), with test 9's engine-route assertions.
2. The engine field on LTMLE/SDR, the fit hook, `restricted_index`, stored reads, R-g5 on
   `SurvivalDRTMLE`, R-g8, R-g9 (3.2), with tests 1 to 6, 8, 13, 14.
3. The estimand field, identify, availability, engine builders, narrowing and keys (3.1), R-g1 to
   R-g7, R10 (3.4), with tests 7, 10, 11, 12.
4. Evalue and the plotting change (3.5), sweep kinds and plot families (section 6), test 15.
5. Docs and docstrings; prose ledger; `nox -s docs`; fast suite
   (`pytest -q -n auto --dist loadgroup`).

## 9. Open questions

- **Q1. A field on `RegimeMean`/`RegimeContrast`, or new estimand classes
  (`RestrictedMean`/`RestrictedMeanContrast`)?** Recommend the field. An RMST is the mean outcome
  $E\min(T^d, \tau)$ under the regimen, which is `RegimeMean`'s definition; on the exact-time
  route the restricted means and the risks are targeted jointly, so one declaration of both is the
  honest shape (declaring τ visibly changes the walk, and the docs say so); and plan-a Q2 named
  "`RegimeMean`/`RegimeContrast` beside `horizons`" first. New classes would duplicate regimen,
  reference and horizon handling and would still return the risks on the exact-time route.
- **Q2. Refuse the baselines (R-g6)?** Recommend refuse: the field is new work on the study route,
  and the 2026-11-14 decision bars extending non-TMLE estimators. Their engine `result.rmst()`
  stays.
- **Q3. Narrow the exact-time study result?** Recommend no in this part: the continuous route has
  never narrowed (`study.py:7094-7098`), its result methods read the whole family, and narrowing
  belongs to a change of that convention for `RegimeMean`/`RegimeContrast` together, not to (g).
- **Q4. Restricted means under incremental or modified-policy estimands?** Recommend out of scope:
  the extension is linear and natural, but no reader page needs it and no cell measures it; add it
  when a page does.
- **Q5. `SurvivalDRTMLE`.** Recommend keep the refusal (R-g5, X62) with the corrected condition;
  the drift path's reduced regressions on estimated indices need the audit before any new target.
- **Q6. Label change on the engine route.** `G14.survival`'s RMST difference turns `supported` on
  `LTMLE(...).rmst()` too. Recommend accept and state it in the PR: the cell measured exactly that
  estimate, and the old label was an artefact of one kind covering every derived estimate.
