# X123 part (a) plan review (plan rev 1)

**Verdict: amend then implement.** Blockers 0, majors 2, minors 9, nits 5.

Reviewer: adversarial statistician and code reviewer, 2026-11-25. Code read at cleverly-tmle `d30703e`
(`git rev-parse HEAD` = `d30703e68f980df2d99ab31f3a14281df3307c3e`). Probes are under
`/tmp/claude-0/x123/scratch-a/` (`probe.py`, `probe2.py`), run with `.venv/bin/python` from the
repo root. The outputs quoted below are copied from those runs.

The three defects the plan claims are real, its fixes are the right kind (refusals, not new
variances), and no fix moves a registered study. The no-study claim holds for every routed
option. The two majors are a subclass that skips the refusals the plan places in `__post_init__`,
and routing a new interval option onto the non-TMLE baselines against the 2026-11-14 decision.

## Verified plan claims

| claim (plan section) | check | result |
| --- | --- | --- |
| `IPSI(variance="policy_weighted")` reports SE 0.0621 with `variance_source="policy_weighted"`, against 0.0347 (s0, probe 2) | `probe.py`: `ipsi_ic ey_regimen[odds x2] 0.6496 0.0347 influence_curve`; `ipsi_pw ey_regimen[odds x2] 0.6496 0.0621 policy_weighted` | confirmed |
| the policy-weighted variance is not derived for IPSI (s2, R8) | `policy_variance.py:7-33` builds σ² from `D = b + Σ ω_t e_t`. IPSI's φ adds the mechanism term `Σ_tilt W_{t-1} δ/D_t (m_t − m̄_t)` (`ipsi.py:24-40`), which that recursion never reads | defect confirmed. The plan's stated reason is wrong (minor 2) |
| baselines silently ignore `variance=` (s0) | `probe2.py`: `gcomp variance attr policy_weighted [('ey_regimen[always]', 'influence_curve'), ...]`. The config records the declaration and the estimates ignore it | confirmed |
| `SurvivalCTMLE`/`SurvivalDRTMLE` accept `max_memory_bytes` and read nothing from it (s0) | `probe.py`: `SurvivalCTMLE accepts max_memory_bytes=1 -> 1`, same for DRTMLE. `_retention_guard=False` (`collaborative.py:1714`, `drift.py:1621`). The only other reader is `path_slots` (`estimator.py:6689, 7170, 7742`), gated on `is_multinode` = `not treatment_held and n_decisions > 1` (`hazard.py:2023`), and both engines refuse that design (`collaborative.py:391-392`, `drift.py:1363-1364`) | confirmed |
| SDR, IPSI and the baselines raise an untyped `TypeError` for `cluster_variance` (s0) | `probe.py`: `SDR ... RAISES TypeError SDR got an unexpected keyword argument 'cluster_variance'`, same for IPSI and SequentialGComputation | confirmed |
| no registered study fits IPSI or a baseline with `variance=` or `bootstrap_interval=`, or uses `max_memory_bytes` (s0, s5) | `grep -rln` over `tests/studies/*.py`: `policy_weighted` appears only in `canonical_mtp_policy_variance.py`, `mtp_policy_variance_properties.py` (both `LTMLE`, `SDR`), `evidence/`. `bootstrap_interval` appears only in the long-horizon and full-refit drivers (`long_horizon_common.py:508-510`, LTMLE/SDR). `max_memory_bytes`: no hit. The IPSI and baseline drivers have no `variance=` or `bootstrap_interval`. The validation grid names `policy_weighted` only on `LTMLE`/`SDR` rows | confirmed |
| `norm`, `hazard_library`, `censoring_library`, `tilt`, `restricted_horizons`, `"switched"` studies (s5) | `hazard_library`: `continuous_survival.py`, `continuous_survival_causes.py`; `tilt=`: `continuous_survival_causes*.py`; `restricted_horizons`: `continuous_survival_functionals*.py`; `"switched"`: `continuous_survival_variance.py`, `continuous_survival_causes.py`; `norm=`: no hit. All are engine-route drivers that this part does not change | no study moves |
| the point TMLE jackknife is refused for both point families (X54) | `cluster_jackknife.py:125-142` (`tmle_in_sample` F28, `tmle_stacked` X54), read at `tmle.py:1629-1632` | confirmed |
| `CTMLE`, `DRTMLE`, `AdaptiveIPTW` take `cluster_variance` and refuse the jackknife | `tmle.py:1588-1596` (`_JACKKNIFE_ENGINES`); CTMLE allow-list `ctmle.py:749-752`; DRTMLE forwards `**kwargs` (`drtmle.py:656-663`) | confirmed |
| `CollaborativeTMLEMethod` resolves `simultaneous=None` to `False` (s1) | `methods.py:1717-1718` | confirmed |
| `EPMethod` refuses any non-default `Inference`; ATMLE allow-list covers `runtime` | `methods.py:1468-1471`; `methods.py:2023-2037, 2201-2213` | confirmed |
| `_READ` and the allow-list refusal on the continuous route (R7) | `survival/data.py:189-210, 257-262`; the refusal is a `MethodConfigurationError` with no `reason=` | confirmed |
| engine signature and defaults of `ContinuousSurvivalTMLE` | `survival/engine.py:527-555`; an empty library is replaced by the default at `:613-616`; `_default_nuisances` at `:617-619` | confirmed |
| `MEASURED_DEFAULTS` at `result.py:121-132` | it is at `survival/result.py:91-102` | cite wrong (nit 1) |
| the sparse-warning site and the advice texts | `estimator.py:6394-6415`; `sparse.py:405-447` | confirmed |
| the study spellers and their sites | `study.py:7054-7130`; sites `:6665`, `:6668`, `:7051`, `:7180`; the `settings["variance"]` line is `:7144-7145` | confirmed (line drift, nit 4) |
| the memory texts (E5) | `hazard.py:2137-2138`, `_memory_guard.py:1390`, `survival/_memory.py:614-617`, `utils/memory.py:278-290` | confirmed |
| the policy-weighted band refusal at `longitudinal-tmle.md:2768-2771` | those lines are the coverage paragraph. The band refusal is `POLICY_VARIANCE_REFUSALS["simultaneous"]` (`estimator.py:562-565`) | cite wrong (nit 2) |
| the factual-tilt control bias 0.0458 to 0.0485, margin 0.0041 | `continuous-survival-causes.md:91` | confirmed |
| sweep kinds and plot families named (s6) | `KINDS` at `_capability_sweep_support.py:2581`; `ltmle_jackknife_cross_fitted` `:2745`; `continuous_survival+influence_curve` `:2840`; `PLOTS` at `test_plotting_result_matrix.py:78-89` matches the plan's list; family `ltmle_jackknife` uses `fit_ltmle_jackknife_cross_fitted` (`:477`) | confirmed |
| the protocol fingerprint is unaffected by new group fields | `protocol.py:178-183` hashes the protocol record only | confirmed |

## Findings

### 1. major: `ParametricGFormulaMethod` skips every refusal the plan puts in `_BaselineMethod.__post_init__`

Evidence: `ParametricGFormulaMethod.__post_init__` (`methods.py:2660-2662`) validates its two
learners and does not call `super().__post_init__()`. `probe2.py` patches
`TMLEMethod.__post_init__` with a spy:

```text
GComputationMethod TMLEMethod.__post_init__ ran: True
IPWMethod TMLEMethod.__post_init__ ran: True
ParametricGFormulaMethod TMLEMethod.__post_init__ ran: False
```

The plan puts R3, R6 (baselines) and R9 in `_BaselineMethod.__post_init__`, and
`_BaselineMethod.estimator_kwargs` then "deletes `cluster_variance`, `max_memory_bytes`,
`variance` after those guarantees" (s3). For `ParametricGFormulaMethod` the guarantee never runs.
`ParametricGFormulaMethod(inference=Inference(variance="policy_weighted"))` would have
`variance` deleted from its kwargs and reach the engine without it. That rebuilds the silent
ignore E2 fixes, on the method route, and E2's engine refusal would never see the keyword. The
same holds for `max_memory_bytes` (silently dropped) and the jackknife (dropped, where the plan
promises an `inference_gap`). The same skip already bypasses the cross-fit policy refusal of
`TMLEMethod.__post_init__` today.

Remediation: make `ParametricGFormulaMethod.__post_init__` call `super().__post_init__()` first.
Do not delete a refused key from the kwargs on the strength of a check made elsewhere. Either
raise R3/R6/R9 in `_BaselineMethod.estimator_kwargs`, the path every route runs, or leave
`variance` in the kwargs so the engine's E2 refusal acts as a backstop. Parametrize test 3 and
test 4 over all three baseline methods, and add a mutation control: with the `super()` call
removed, the `ParametricGFormulaMethod` refusal test must fail.

### 2. major: routing `bootstrap_interval` to the baselines extends non-TMLE estimators against the 2026-11-14 decision

Evidence: `guide/decisions.md`, 2026-11-14: "No new work extends a non-TMLE estimator (sequential
g-computation, IPW, the parametric g-formula ...) unless a TMLE row needs it as an auxiliary". E3
adds `bootstrap_interval` to the baseline signatures and docstrings, and the routing table sends
`bootstrap_interval` to "the three baselines". That publishes a new interval option on all three.
The engines' own docstrings contradict it: "The draws report a bootstrap sd and no percentile
inference" (`estimator.py:10456-10457`), and `sequential-baselines.md:124` says the same. The plan
does not mention the decision.

Remediation: close the leak by refusing, not by naming. `_Baseline.__init__` and
`_BaselineMethod` refuse `bootstrap_interval != "percentile"` with a typed `api_redirection`
("... fit LTMLE or SDR for the BCa interval"), in line with the decision's "their refusals
redirect to LTMLE, SDR or IPSI". Drop the baselines from the `bootstrap_interval` row of the
table. Keep `IPSI`, which the decision names as a redirect target, but see minor 8. If the planner
wants the baselines to take BCa, that needs a decision from Eric before implementation.

### 3. minor: E4's survival-engine gate rests on a false premise

Evidence: E4 says an explicit `survival_model="iterated_mean"` fit of `SurvivalCTMLE` or
`SurvivalDRTMLE` "can reach `_IN_SAMPLE_ADVICE`". Neither engine can take that value:
`collaborative.py:1869-1870` and `drift.py:1750-1751` return `SURVIVAL_MODEL_REFUSAL` for any
`survival_model != "hazard"`. Their draws have `hazard = self.survival_model == "hazard"`
(`estimator.py:7732`), so `bootstrap_measured=not first.hazard ...` (`:6411`) is already `False`.
They get `_UNMEASURED_ADVICE`, as `test_sparse_influence.py:213-227` shows for hazard fits.

Remediation: drop `_draws_bootstrap`, its two overrides and the E4 gate test. They are dead code
with a wrong rationale.

### 4. minor: R8 and section 2 give the wrong reason for refusing the IPSI policy-weighted variance

Evidence: R8 says IPSI's influence function "sets no policy dose". At a categorical node the
recursion's change of measure is an exact sum that covers "a static, dynamic or stochastic plan"
(`policy_variance.py:35-39`). A stochastic tilt alone is therefore not the obstacle. The real
obstacle is that σ̂²_pw is the variance of `b + Σ ω_t e_t` (`policy_variance.py:7-33`), while
IPSI's φ adds the mechanism term (`ipsi.py:29-40`), which the recursion does not represent. On
two exact laws that term carries at least a tenth of the curve variance (`evidence.md:536`). The
refusal itself is right, and the plan correctly says the leak was conservative because of the
maximum.

Remediation: R8 condition: "variance='policy_weighted' computes the variance of an influence
curve made of node residuals weighted by the policy ratio. IPSI's influence function (Kennedy
2019, Theorem 2) adds a term for the estimated treatment mechanism, which that computation does
not read, so no policy-weighted variance is derived for it." Correct the matching sentence in
section 2.

### 5. minor: R6's baseline text misstates where the jackknife ships

Evidence: R6 condition: "cluster_variance='jackknife' ships for LTMLE and the point TMLE". The
point TMLE refuses it for both families (`cluster_jackknife.py:125-142`).

Remediation: write "ships for LTMLE (experimental)". The alternative "fit method='tmle'" can stay,
because on a longitudinal design that is LTMLE.

### 6. minor: R10's alternative does not reproduce the study's fit, and its condition ignores the binned grid

Evidence: R10's alternative `ContinuousSurvivalTMLE(horizons, restricted_horizons=(tau,)).fit_data(study.data)`
omits `arms`, `reference`, `causes` and every method setting, while `_continuous_engine` passes the
arms, the reference and `continuous_kwargs` (`study.py:7138-7143`). The speller that E5 deletes
spelled all of them. `with_overrides` does not know the grid, so R10 also fires on a binned
`TimeToEvent`, where `result.rmst(d, tau)` already works from `horizons` (`survival.md:114-146`).

Remediation: alternative: "On a binned grid, read result.rmst(d, tau) from horizons. With exact
times, fit ContinuousSurvivalTMLE(horizons, restricted_horizons=(tau,), arms=..., reference=...,
plus the method's settings) on study.data." Add a test that the spelled call runs.

### 7. minor: on the study route, the policy-weighted fold refusal advises a call that the route refuses

Evidence: once `variance` routes, a default study fit (cross-fitted) meets
`POLICY_VARIANCE_REFUSALS["n_folds"]`: "Pass n_folds=1." (`estimator.py:547-550`). On the study
route that is refused:

```text
$ .venv/bin/python -c "from cleverly import TMLEMethod; TMLEMethod().with_overrides(n_folds=1)"
MethodConfigurationError enabled=True with n_folds=1 leaves one fold, ... fit in sample with CrossFitting(enabled=False) ...
```

That is the LS-S2 kind of message this part exists to fix. In the same way, the docs spelling
planned for `longitudinal.md:451-452`, `effect.estimate(method="tmle", n_bootstrap=...,
bootstrap_interval="bca")`, gives a cross-fitted BCa fit. That fit reads `experimental` and draws
the "diagnostic only (roadmap X20)" advice (`sparse.py:419-423`). The `supported` single-fold
rows (`longitudinal.md:441`) need `cross_fit=False`.

Remediation: either the longitudinal translation raises the n_folds refusal itself, with "Pass
cross_fit=False (n_folds=1 on the engine)" when `variance == "policy_weighted"` and cross-fitting
is on, or the engine text becomes route-neutral. Add `cross_fit=False` to the
`longitudinal.md` BCa example and to the `:426` sentence ("with `n_folds=1`"). Test: the study
route with the defaults plus `variance="policy_weighted"` names `cross_fit=False`.

### 8. minor: the docs and docstrings next to the routed BCa still say "no percentile inference"

Evidence: `SDRMethod` and `IPSIMethod` docstrings (`methods.py:2301-2302, 2718-2719`), the IPSI
engine docstring (`estimator.py:9950-9951`) and the SDR and IPSI choice tables
(`longitudinal-tmle.md:2811, 3177`) say the bootstrap "reports a bootstrap sd, with no percentile
inference". `_SequentialEstimator` publishes the percentile interval with the fit's label
(`estimator.py:9257-9260`), and SDR has supported BCa rows (`longitudinal-tmle.md:2008`). The plan
documents `Inference.bootstrap_interval` on these methods next to sentences that deny it. Also
absent from section 7: `sequential-baselines.md:124` (E2 and finding 2) and
`longitudinal.md:426`.

Remediation: add those files and lines to section 7. Correct the sentences to what the code does
(percentile interval with the fit's label, BCa experimental outside the G46 rows), or send them
to X124 and say so in the plan.

### 9. minor: one continuous parity witness can be blind

Evidence: test 2 requires `variance="influence_curve"` to move an SE against the default. The
default `"switched"` equals the IC variance except where the IC variance's relative SD exceeds
0.125, "with probability tending to one" (`survival/engine.py:482-492`). On a well-populated draw the two
are equal, and the witness either fails spuriously or gets dropped.

Remediation: pick a draw and horizon whose relative SD exceeds 0.125, where switched raises at
least one SE. Assert that the default fit has an estimate whose SE exceeds its IC SE, and that the
routed fit has none. Or assert on the recorded variance choice beside an SE witness on a sparse
horizon.

### 10. minor: two meanings of `max_memory_bytes` on point routes

Evidence: `IdentifiedEffect.targeting_curve(..., max_memory_bytes=None, **overrides)`
(`study.py:5780`) has its own draw budget (`study.py:5920-5928`, `conditional-effects.md:485-487`).
After this part, `Runtime(max_memory_bytes=...)` on a point method meets R3 ("runs no memory
guard"), while the curve's keyword of the same name is a real budget.

Remediation: R3 and the `Runtime` docstring say that the field is the fit's budget and that the
curve's `max_memory_bytes=` is a separate keyword. Add a test that `targeting_curve(...,
max_memory_bytes=X)` still binds the curve's argument and raises no R3.

### 11. minor: section 6 does not answer for IPSI BCa results

Evidence: the method route makes `IPSIMethod` with `bootstrap_interval="bca"` reachable, and
the baselines too unless finding 2 is adopted. Section 6 adds kinds and families only for LTMLE,
policy-weighted and continuous results.

Remediation: add a `study_ipsi_bca` sweep kind and an `ipsi_bca_study` plot family pinned from a
run (`bootstrap` draws, `repeats` refuses), or state which existing family covers it.

### Nits

1. `MEASURED_DEFAULTS` is at `survival/result.py:91-102`, not `:121-132`.
2. `longitudinal-tmle.md:2768-2771` is the coverage paragraph. Cite
   `POLICY_VARIANCE_REFUSALS["simultaneous"]` (`estimator.py:562-565`) for "no band".
3. Test 7 says to grep "fit the same estimator directly". The assertions to update are
   `test_continuous_survival_memory.py:692` and `test_longitudinal_memory_guard.py:1381, 1383`
   ("With this seed it returns ...", "max_memory_bytes=...).fit(study.data)").
4. `study.py` lines: `settings["variance"]` is `:7144-7145`, and the longitudinal speller site is
   `:7180`.
5. Section 5 omits `few-cluster-floor-ltmle`, which measures the LTMLE jackknife and leaves it
   `experimental` (`_support_rows.py:7030`). The study-continuous-settings kind runs a bootstrap,
   so its twin is `continuous_survival+bootstrap`, not `+influence_curve`.

## Checks with no finding

- **Theory (2).** No new estimand, identification, influence curve or interval. The linear-remainder
  verdict passes `guide/linear-remainder-audit.md`. No routed option fits a regression on an
  estimated index. The exposed engines (`DRTMLE`, `SurvivalDRTMLE`, `AdaptiveIPTW`) refuse the
  jackknife (`tmle.py:1588-1596`), `SurvivalDRTMLE` refuses every bootstrap and the
  policy-weighted variance, and point BCa is refused (R2). The percentile bootstrap of point
  `DRTMLE` was reachable before this part, so the audit's "inherited" row is unchanged.
- **Sources (3).** The plan relies only on the cited locators the code already uses (Kennedy 2019
  for IPSI, Rytgaard and van der Laan 2024 for the walk, BCa in `bootstrap.py:308-360`). No new
  claim rests on unread material. The R8 locator should be Kennedy 2019, Theorem 2, the influence
  function, not Algorithm 1 (finding 4).
- **Scope (4).** Every route either builds the same engine with the same arguments or refuses
  explicitly. No choice trades quality for study time.
- **Tests (5).** Nonzero witnesses and mutation controls are planned for each routed key, apart
  from findings 1 and 9.
- **Studies (6).** "No study" holds for every routed option. `bootstrap_interval`: LTMLE/SDR
  long-horizon rows, IPSI experimental, continuous never supported (`survival/engine.py:518`).
  `variance="policy_weighted"`: `mtp-policy-variance`, same engines. `cluster_variance`: LTMLE
  experimental, point refused. `max_memory_bytes`: changes no output. `hazard_library`,
  `censoring_library`, `norm`, `variance="influence_curve"` on the continuous route: read
  experimental through `_default_nuisances` and `MEASURED_DEFAULTS`. E1, E2 and R3 turn outputs
  into refusals on paths no study fits. The labels come from the engine, and test 2 checks label
  parity.

## Open questions

- **Q1 (`tilt`).** Agree. Keep it public as a documented mutation control, and refuse it on the
  method route (R11). Demoting it is a cleanup with no reader impact.
- **Q2 (restricted means on the study route).** The typed refusal is the right answer **for part
  (a)**, and the estimand belongs **in this row**. A restricted mean is a target the walk solves:
  it joins the targeting equations and moves every risk (`engine.py`, `FUNCTIONALS_LIMITS`). A
  field on `Inference` or `ModelSpec` would let a method setting change the estimand outside the
  estimand's declaration, so no method-object route is correct. The scope expressly allows "a
  typed refusal that names the engine route" in (a). The row's purpose, though, is that a reader
  who follows the guide can use what the engine ships. With exact times, a study user gets no
  restricted mean at all today (`survival.md:285-288` sends them to the engine). science.md says
  "fix issues within the row rather than opening new rows". The extension is natural: the same
  engine, and the registered `continuous-survival-functionals` study already licenses it through
  `continuous_survival_support`. It needs no new theory and no new study, only the estimand
  field, its fingerprint, labels and assessment surface. So: ship R10 in (a), with the text of
  finding 6, and open part (g) in X123 now, as a decision card to Eric because it changes scope.
  Do not leave it as an open option or a roadmap item. When (g) lands, R10's condition changes to
  point at the estimand.
- **Q3 (BCa on point TMLE).** Agree. Refuse it (R2) and redirect to the one-node longitudinal form.
- **Q4 (notebook).** Agree, with one condition: commit re-executed output only when the diff is
  limited to the warning text, and run
  `pytest -q tests/unit/test_documentation_runtime.py -k longitudinal-survival -m slow`.
  Otherwise hand the cell to X120 LS-P2.
- **Q5 (one `variance` field).** Agree. R5 refuses a value the selected engine does not take, and
  the `Inference` docstring lists the values per route. `"influence_curve"` means the same on both
  routes.
