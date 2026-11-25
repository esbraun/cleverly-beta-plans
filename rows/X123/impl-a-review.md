# X123 part (a): implementation review

Branch `claude/x123-a` (one commit, `006a24f`, base `origin/main` `95b494c`), against
`rows/X123/plan-a.md` rev 2 and `plan-a-review.md`. Reviewed 2026-11-25. `file:line` is at
`006a24f` unless stated.

**Verdict: merge after fixes.** 1 blocker, 2 majors, 9 minors, 4 nits.

## Verified

- **Routing reaches the planned engines with unchanged arguments.** `TMLEMethod` longitudinal
  translation adds `bootstrap_interval`, `cluster_variance`, `max_memory_bytes` and `variance`
  (`None` maps to `"influence_curve"`), `methods.py:1644-1658`. `SDRMethod` and `IPSIMethod`
  drop `cluster_variance` only after their construction refusal guarantees the default.
  `_BaselineMethod` drops `cluster_variance` and `max_memory_bytes` and keeps `variance` and
  `bootstrap_interval` as the engine backstop. The survival methods drop `max_memory_bytes` after
  R3. The continuous translation passes `variance` and `norm` only when set, so a study that
  leaves them unset still builds the default engine and keeps `_default_nuisances` and the
  support label (`survival/engine.py:612-620`, `survival/data.py:299-336`). The point branch
  adds `cluster_variance` only, and every point engine on that path (`TMLE`, `CTMLE`, `DRTMLE`,
  `AdaptiveIPTW`, `EPEstimator` through `TMLE`) accepts it. Parity tests compare `psi`,
  `std_error`, `variance_source`, `support.label`, `support.row` and the bootstrap interval
  between the study fit and the direct engine fit, with a nonzero witness each (BCa differs from
  percentile, policy-weighted lifts at least one estimate, jackknife moves every SE, `norm` and
  `hazard_library` move psi, the influence-curve variance lowers an SE the switched variance
  raised). So the label and registered evidence carry for each option tested.
- **Refusals.** R1, R2, R3, R4, R5 (both texts), R6 (SDR and IPSI reuse the engine constants,
  `cluster_jackknife.py:96-101`), R7 (now `invalid_declaration`), R8, R9, R11, R12 and R14 match
  the planned text and code. The construction-time refusals are where the plan puts them:
  `SDRMethod.__post_init__` (R6), `IPSIMethod.__post_init__` (R6, R8), `_BaselineMethod.__post_init__`
  (R6, R9, R13, R3), `Inference`/`Runtime`/`ModelSpec`/`Targeting.__post_init__` (R12), and the
  engines (`IPSI` R8, `_Baseline` R9/R13, `SurvivalCTMLE`/`SurvivalDRTMLE` R3). R1-R5 and R14
  fire in the translation, as planned, before any engine or learner. R13's and R10's texts are
  findings 2 and 3.
- **`ParametricGFormulaMethod` fix.** `methods.py:3043` calls `super().__post_init__()` first.
  Mutation run: deleting that line makes all 4 `ParametricGFormulaMethod` cases of
  `test_each_baseline_refuses_at_construction` fail; restored tree passes. No other subclass
  skips `super().__post_init__()` (searched all 11 in `methods.py`).
- **Witness mutation.** Mapping the longitudinal `variance` to a constant `"influence_curve"`
  fails `test_a_longitudinal_option_reaches_ltmle[variance-...]` and the policy-weighted parity
  test (SE 0.0225 against the engine's). Both mutations ran in a scratch copy; the worktree was
  not touched.
- **Shared-test edits do not game a gate.** `test_atmle_refusals._OTHER` gains a valid value per
  new field, so each meets ATMLE's allow-list refusal (finding 10 covers the one special case).
  The M3 `fails_on` additions (`ltmle_bca`, `study_ltmle_bca`, `study_ltmle_jackknife`,
  `ltmle_policy_weighted`, `study_continuous_survival_settings`) are required by a two-sided check
  (every other kind must report none), and `study_ltmle_policy_weighted` is correctly left out
  because the study reports the contrast first. `test_sweep_coverage.py` gains no exemption. The
  `continuous_survival_settings_study` plot cells equal the `continuous_survival` twin's cell for
  cell. `test_causal_study.py` and the memory tests change only the deleted spelled-call text and
  replace it with stronger assertions (the budget is bit-identical, the refusal names
  `max_memory_bytes=1`).
- **E5.** Both study spellers and `settings["variance"]` are gone; the three memory texts read
  route-neutral; `planned_fits` raises the same refusal (memory-guard test).
- ruff check, ruff format and mypy (`methods.py`, `study.py`, `survival/data.py`) are clean.

Tests run (`-n 2`, loaded machine): `test_method_engine_options.py` 70 passed;
`test_atmle_refusals.py` 75; `test_policy_variance.py` 85; `test_continuous_survival_memory.py`
32; `test_longitudinal_memory_guard.py` 115; `test_sweep_coverage.py`, `test_causal_study.py`,
`test_sparse_influence.py`, `test_documentation_prose.py`, `test_targeting_curves.py` 273 passed
together (so the prose ledger has no unjudged or stale row); `test_plotting_result_matrix.py -k
study` 58; `test_capability_row_sweep.py` for the seven new kinds, M3 on every new kind and the
`ltmle_jackknife*` kinds, and the mutation-seam checks, 31 passed. Not run: the full M3 matrix
over every kind (timed out at 40 minutes under load, no failure before it) and `nox -s docs`.

## Findings

### 1. blocker: the SDR choices table states that its BCa interval is always experimental

`docs/technical-reference/longitudinal-tmle.md:2820` (the `SDR` "Choices that differ from LTMLE"
table) now reads "runs, and reports the percentile interval, or the BCa interval with
`bootstrap_interval="bca"`, under the `experimental` label | no registered study measures it".
For SDR that is false: `G46.sdr.sdr_binary_k3`, `_k4`, `_k5` (`_support_rows.py:5931-5965`,
study `long-horizon-sdr`) license `bootstrap_bca`, and the user guide two pages over says BCa is
`supported` for a single-fold fit that matches a long-horizon row (`longitudinal.md:442, 449-451`).
The plan asked for "the percentile interval with the fit's label and BCa where
`Inference.bootstrap_interval` reaches it"; the row copied the IPSI wording (`:3186`, correct for
IPSI, which no row lists). A reader who fits a matching SDR model is told the interval has no
evidence when it does.

Fix: SDR row: "runs. The percentile interval reads `experimental`; the BCa interval
(`bootstrap_interval="bca"`) is `supported` on a single-fold fit that matches a `G46.sdr` row of
the long-horizon study and `experimental` otherwise" | "no row lists the percentile interval;
the long-horizon SDR study gates BCa". Link the long-horizon evidence page rather than restating
its sizes.

### 2. major: R13 says the baselines report a bootstrap standard deviation only; they report a percentile interval

`methods.py:1279-1286` (`BASELINE_BCA_REFUSAL`), repeated in `scope-and-refusals.md:745` and in
the test match strings (`test_method_engine_options.py:520, 570`). Probe on this branch:
`SequentialGComputation({"always": 1, "never": 0}, n_bootstrap=5, ...)` on
`make_longitudinal(200, seed=0, censoring=False)` gives `BootstrapSummary(sd=0.043, percentile
[0.676, 0.785], replicates=5, experimental)`; `SequentialIPW` gives `percentile [0.702, 0.833]`.
Roadmap X124 (a) records the same (`roadmap.md:643-645`). The refusal itself is the coordinator's
decision and stands; its stated reason misdescribes the code, and the plan's "stays true" note on
`sequential-baselines.md:124` rests on the same misreading.

Fix: condition "bootstrap_interval='bca' asks for the bias-corrected and accelerated bootstrap
interval. The sequential g-computation, IPW and parametric g-formula baselines report the
percentile bootstrap interval only, under the experimental label." Update the scope row and the
two test strings. Tell X124 that (a) now has the BCa half refused on the baselines.

### 3. major: R10's alternative spells a call that raises

`methods.py:1330-1334`: "read result.rmst(tau) or result.rmtl(tau)". The result methods are
`ContinuousSurvivalResult.rmst(arm, tau, *, versus=None)` and `rmtl(arm, tau, cause=None, ...)`
(`survival/result.py:1792, 1850`), so `result.rmst(tau)` is a `TypeError`. Plan-review minor 6
asked for a test that the spelled call runs; `test_the_restricted_mean_redirect_runs`
(`test_method_engine_options.py:615-627`) calls `direct.rmst(reference, 1.0)` and never reads the
refusal text, so the test passes while the advice is wrong. The scope-and-refusals row
(`:747`) inherits it.

Fix: "read result.rmst(arm, tau) or result.rmtl(arm, tau)". In the test, take the alternative
from `ENGINE_ONLY["restricted_horizons"]` and assert it contains `rmst(arm, tau)`, so the text and
the call are tied.

### 4. minor: the continuous BCa and memory settings have no parity witness, kind or plot family

Plan test 2 (continuous item) and section 6 put `n_bootstrap=20, bootstrap_interval="bca"` and
`max_memory_bytes` in the continuous study, with twin `continuous_survival+bootstrap`.
`fit_study_continuous_survival_settings` (`_capability_sweep_support.py:2654-2676`) and the parity
test's `settings` (`test_method_engine_options.py:388-407`) drop both, so continuous BCa on the
study route is covered only by the engine-attribute check (`:221-242`), and the
`continuous_survival_settings_study` family pins `bootstrap` as "holds no bootstrap". Fix: add
`n_bootstrap=20, bootstrap_interval="bca"` to the settings study and to the parity `settings`
(`_same` then compares `bootstrap.interval` and `bootstrap.ci`), re-pin the family's `bootstrap`
cell from the `continuous_survival_bootstrap` twin.

### 5. minor: no test compares a study kind with its engine twin

Plan section 6: "each a study-route fit whose row snapshot must equal its engine twin's". The new
kinds are swept on their own, and nothing compares `study_ltmle_bca` with `ltmle_bca` or
`study_ltmle_policy_weighted` with `ltmle_policy_weighted`; `study_ltmle_jackknife` is in sample
while its named twin `ltmle_jackknife_cross_fitted` is cross-fitted. The parity tests cover the
results, so this is an evidence gap, not a wrong answer. Fix: one parametrized test that asserts
the resolved row set of each study kind equals its twin's (same `KINDS` rows, same availability),
or record in the kind comment that parity lives in `TestParity`.

### 6. minor: the test module claims sentinel learners it does not use

`test_method_engine_options.py:6-7`: "The refusal tests use a learner whose `fit` raises, so each
refusal is shown to fire before any learner." No test does (they pass `LinearRegression()`);
plan test 3 asked for it. Fix: a `_Raising` learner in `test_the_point_route_refuses_what_its_engine_lacks`
and the R14 test, or drop the sentence.

### 7. minor: two tests named as mutation controls control nothing

`test_control_mapping_switched_to_the_default_would_be_caught` (`:470-475`) mutates nothing and
repeats the R5 assertion. `test_control_the_g_formula_runs_the_shared_construction_check`
(`:538-553`) replaces `__post_init__` with a no-op and checks the translation backstop, which is
useful, but it is not the planned control (the real mutation is verified above). Fix: rename both
for what they check, or make the first monkeypatch the translation to map `"switched"` and assert
`test_the_variance_values_belong_to_their_route` fails.

### 8. minor: the methods guide says both engine-only refusals name a call

`docs/user-guide/methods-learners.md:257-259`: "A study refuses both and names the call that
runs." `ENGINE_ONLY["tilt"]` has no alternative (`methods.py:1336-1342`). The paragraph also
states refusal behaviour without linking its owner page
([scope and refusals](../technical-reference/scope-and-refusals.md), "Engine settings on a method
object"), which writing-for-readers.md asks of a reader page. Fix: "A study refuses both;
for `restricted_horizons=` the error names the estimator call that computes it", and link the
scope section.

### 9. minor: the stale notebook warning was not decided

`docs/examples/longitudinal-survival.ipynb` still stores the old `_IN_SAMPLE_ADVICE` text (two
matches of "bootstrap_interval='bca' for an interval"). Plan Q4 decided to run
`scripts/execute_notebook.py ... --check` in this PR and either re-execute (warning-only diff) or
hand the cell to X120 LS-P2. Neither is recorded. No gate fails. Fix: do one of the two and note
it in `progress.md`.

### 10. minor: the ATMLE allow-list case for `bootstrap_interval` asserts only the group's own check

`test_atmle_refusals.py:296-298` asserts "n_bootstrap=0 runs none", which is `Inference`'s R12, so
ATMLE's allow-list refusal of the field is never reached. It is unreachable in practice (a BCa
declaration needs `n_bootstrap`, which ATMLE refuses), so this is not gaming, but the step_search
precedent two lines up shows the stronger form. Fix: `changes["n_bootstrap"] = 5` for this field
and assert the ATMLE refusal ("does not apply") names an inference field.

### 11. minor: the memory row's "where" misses method construction

`scope-and-refusals.md:739`: "translation, or engine construction". On a baseline method R3 is
raised by `_BaselineMethod.__post_init__`, at method construction. Fix: "method construction
(baselines), translation, or engine construction".

### Nits

1. `scope-and-refusals.md:745` gives codes but no type; the method raises
   `MethodConfigurationError`, the engines `CapabilityError`.
2. `Inference` docstring (`methods.py:869, 876`): "a point-treatment fit, IPSI and the baselines
   take none". IPSI and the baselines accept `"influence_curve"` and refuse `"policy_weighted"`;
   only the point fit refuses every value. The `cluster_variance` entry says the point engines
   refuse "with the reason of the registered measurement"; `CTMLE` refuses with its stack reason
   (`ctmle.py:749-752`) and `DRTMLE`/`AdaptiveIPTW` with the estimated-index reason.
3. R3 on the baselines reads "... parametric g-formula baselines each runs no memory guard"
   (`methods.py:1385`); "baselines run no memory guard" reads better.
4. `IPSIMethod.estimator_kwargs` keeps `variance` (plan: delete it). Harmless now that `IPSI`
   names the parameter and R8 refuses at both layers; record it as a deliberate deviation.

## Checks with no finding

- Theory: no new estimand, influence curve or interval; each route builds the same engine.
  Linear-remainder verdict unchanged (no routed option fits on an estimated index).
- Compatibility: no migration, alias or backfill code; the deleted spellers leave no shim.
- Python 3.11-3.13: nothing version-specific (no `match`, no new typing syntax at runtime).
- Pattern search: no other subclass skips `super().__post_init__()`; no other text spells
  `LTMLE(max_memory_bytes=...)` as a study remedy (`longitudinal-tmle.md:1646` and `roadmap.md`
  describe the engine and stay true); "bootstrap standard deviation only" appears only in R13's
  three places (finding 2).
- rtol pins: the parity tests compare exact equality of two fits with one seed and one engine,
  which is the right pin; no tolerance hides a mismatch.
