# Fix-15 plan review (rev 1)

Reviewed 2026-11-14 against cleverly-tmle `709e2207` (`git show HEAD:`), at medium depth.

**Verdict: amend then implement.**

Defects A, B and C are real on `709e2207`. Part A uses the right degrees-of-freedom rule and
moves no registered cell. Part B has one hole: a fit that reports no parameter the bounds take
makes `assess()` raise, and the hole shows up on two existing sweep kinds. Part B also misses a
contract test and three doc tables. Part D's scope rests on a map that does not exist yet.

**Working-tree warning.** The shared checkout `/home/user/cleverly-tmle` is on branch
`claude/project-thread-abqnh4` with uncommitted edits to `assessment.py`,
`longitudinal/estimator.py`, `sensitivity/marginal.py` and `sensitivity/_summaries.py`. Those
edits are an implementation of parts A to C, written while this review ran. Probes A and B ran
before they landed, probe C after. All anchors below are to `HEAD`. Finding 1 was reproduced on
that work-in-progress tree, so it is a live defect and not a hypothetical one.

## Defects re-probed

| part | probe | result |
| --- | --- | --- |
| A | `make_clustered(360, cluster_size=30, seed=7)`, `TMLE(**linear_in_sample())`, `id="cluster"` | fit: `reference_df=10`, se 0.6313. Bound at Γ=1: half-width / se = 1.95996 (normal), where t₁₀ gives 2.228. Real |
| B | `make_binary_outcome(400, 17)` with `estimands=("att",)`, `("atc",)`, `("rr",)`, `("or",)`, `("att","atc")`, `("ey","rr")` | free function and facade both bound `ate`, and the row reads `passed`. Real |
| C | `HEAD:longitudinal/estimator.py:9832-9839` raises the selection and drift refusals. `HEAD:assessment.py:978-994` applies only the gcomp/gformula refusals to the row | Real on HEAD. The WIP tree fixes it: `SurvivalDRTMLE` row reads `unavailable`, and the sweep finds no problems on it (0.3 s) |

## Findings

### 1. high: Part B has no rule for a fit that reports no parameter the bounds take, and `assess()` then raises

Evidence. On `HEAD` two existing sweep kinds have an available `marginal_bounds` row, report no
`ate`, and report no name in `_named_targets`: `par+missing` (`['par', 'paf']`) and
`natural_course_study` (`['ey_obs']`). Today they bound the ATE. Plan B says "else `ValueError`
naming the eligible reported names", and the facade gate in the plan uses
`_default_estimand_candidates`, which with zero candidates leaves the row available
(`assessment.py:2412`). On the WIP tree that implements the plan:

```
par+missing row True passed ()
  call ValueError marginal_sensitivity_bounds answers for one estimand, and this fit reports none it can take ...
  run_all raised ValueError ...
natural_course_study row True passed ()
  run_all raised ValueError ...
```

So `test_capability_row_sweep.py` fails on both kinds. `problems()` catches only
`CapabilityError` from direct calls, so a `ValueError` from `assess` fails the sweep as
"assess raised". The architecture-invariants rule "a fit that reports no eligible parameter
stays `unavailable`" (`docs/architecture-invariants.md:581-584`) does not fit here either. The
bounds do take unreported parameters, so an explicit `estimand=` makes the call run. By the
deferral rule (`architecture-invariants.md:571-573`) that makes the row `deferred`.

Recommended change. Put one helper in `marginal.py`, for example
`default_estimand_candidates(result) -> tuple[str, ...]`, and have both `_resolve_target` and the
facade read it:

- `("ate",)` when the fit reports `ate`;
- otherwise the reported names in `_named_targets`, when there is at least one;
- otherwise every name in `_named_targets`, so the facade defers and lists the choices.

The free function uses the name when the helper returns exactly one, and otherwise raises naming
the tuple. With this helper the existing `_estimand_gated` count rule (substitute one, defer two
or more) gives the right answer in every case, and the zero case needs no new gate. Add
`par+missing` and `natural_course_study` to test B2 as the zero-candidate witness: deferred row,
the call refuses, and an explicit `estimand="ate"` runs.

### 2. medium: Part B's predicate change breaks a contract test and leaves three doc tables stale

Evidence. Plan §3 extends `_defaults_to_ambiguous_estimand` with a module constant. The WIP tree
uses a frozenset of qualified names, `_REPORTED_ESTIMAND_DEFAULTS`. Either way,
`tests/unit/test_assessment_contract.py:752-785`
(`test_the_ambiguous_default_is_read_from_every_routed_signature`) asserts the exact set of seven
sensitivity operations and a total of eight. Its docstring ties that count to three documents:

- the table in `docs/user-guide/results-assessment.md:462-475`;
- the table and the count table in `docs/technical-reference/validation-methods.md:725-750`;
- `docs/architecture-invariants.md:581-588`.

The docstring of `_default_estimand_candidates` (`assessment.py:2078`) also says "Eight
operations". Plan §6 lists none of these, and its "only if it states the ATE default (check)"
undersells the user-guide change.

Recommended change. A simpler design than a name registry: leave
`_defaults_to_ambiguous_estimand` purely signature-based. In
`SensitivityFacade._estimand_candidates` (`assessment.py:5349-5397`), branch on
`operation == "marginal_bounds"` before the predicate's early return, returning finding 1's
helper. `tipping_gamma` and `simulated_confounding` already use per-operation branches there.
That keeps the predicate test's set unchanged and the change local. Either way:

- add `marginal_bounds()` with default `None` ("the fit's reported parameter") to the user-guide
  and technical-reference tables;
- add the zero-eligible case of finding 1 to the count table and the invariants paragraph;
- fix the docstring count;
- name `test_assessment_contract.py` among the tests to run.

### 3. medium: Plan B must name the existing test it deletes, and the sweep snapshot leaves `marginal_bounds` out

Evidence.
`tests/unit/test_marginal_sensitivity_compositions.py:112-115`
(`test_a_multi_arm_default_is_the_first_reported_contrast`) pins the behaviour plan B removes.
It must become the B2 deferral or refusal test. Separately, `marginal_bounds` runs on every
point kind that admits it: probe `ran()` on `ordinary`, `binary` and `multi_arm` includes it.
Yet no kind in `KINDS` (`_capability_sweep_support.py:984-1100`) lists it in `must_run`. The
`Kind` docstring says each kind "names every row it answered when the snapshot was measured", so
the snapshot is incomplete. A row that starts refusing by mistake passes today.

Recommended change. In part B, replace the multi-arm test. In part D, add `"marginal_bounds"` to
the `must_run` of every kind where it answers after B, including the new ATT, ATC, RR and OR
kinds. That snapshot is the sweep-level nonzero witness for B: an ATT kind must run it, with the
estimand filled in.

### 4. medium: Part A, do not read the fit's `ClusterReference`, and state why J − 2 holds on a CV-TMLE fit

Evidence. `ClusterReference` is a local in `TMLE._retarget_detailed`
(`estimators/tmle.py:5296-5313`) and in `iptw.py:1622`. No result field stores it. On a
`cv_evaluation=True` fit the headline record is `with_fold_evaluated(...)`, which gives J − V
(`inference/influence.py:621-660`, `inference/cluster.py:754+`). The bound's endpoint variance is
`influence_variance(curve, cluster)` (`marginal.py:1211-1212`), the pooled cluster variance with
no centring inside folds. So `cluster_reference_df` (J − 2) is the right rule even on a CV-TMLE
fit. Reading the fit's per-name record, or `estimate.reference_df`, would hand the bound J − V.
Plan §3 says "if the fit carries a `ClusterReference` record, read it instead", and that
sentence invites this bug if a later row stores the record.

Recommended change. Drop that sentence. In §2, say the rule follows the variance actually formed,
which is J − 2 over the target's positive-mass rows, and is not the headline estimate's rule.
Add test A4: on a cross-fitted `cv_evaluation=True` clustered fit, `bounds.reference_df == J - 2`
while `fit.estimates["ate"].reference_df == J - V`. Its mutation control reads the estimate's df
and fails. Weights match the fit: `data.weights` only when `is_weighted`, and zero-weight
clusters are excluded by `cluster_reference_df`.

### 5. low: Part A's theory statement claims more than it has

Evidence. Nugent et al.'s J − 2 rule is derived for the clustered TMLE estimate. The endpoint
limits reuse it by analogy, and no coverage evidence exists. The registry keeps every `+clustered`
cell descriptive (`validation-methods.md:2508-2518`). The "Interval" paragraph
(`validation-methods.md:2447-2452`) states `z = Φ⁻¹(1 − (1 − level)/2)` and its union-bound
coverage argument.

Recommended change. In §2 and in the doc, say: below 40 clusters the limits use the fit's own
small-cluster convention, t with J − 2 degrees of freedom, so the Γ = 1 interval matches the
fit's reference. The union bound holds asymptotically as before, and the clustered limits stay
descriptive. Rewrite the formula as the `level` two-sided quantile of the fit's reference.

### 6. low: Make A3 robust to library versions, and add a threshold witness

Evidence. A3 compares to "a stored value from main to 1e-12". CLAUDE.md asks tests to tolerate
rounding changes from library versions, and a stored literal from cross-fitted quantile learners
is fragile.

Recommended change. Assert the identity within the run instead:
`(lower - lower_limit) == reference_quantile(1 - level) * lower_std_error` and
`reference_df is None`. Add a J = 39 / J = 40 pair as the threshold witness: df 37, then `None`.
The existing `clustered` kind has exactly 40 clusters, so the sweep never reaches the t branch.

### 7. medium: Part D's scope rests on Fix-14's `UNSWEPT` map, which does not exist

Evidence. `grep -rn UNSWEPT` over the repository and the plans repo finds only this plan and
TRACKER.md, and TRACKER.md has no Fix-14 row. Plan D says "every gap in Fix-14's `UNSWEPT` map"
and "each `UNSWEPT` entry is deleted in the same commit". `rr+missing` already exists as a
risk-ratio kind (`_capability_sweep_support.py:422`, `KINDS["rr+missing"]`).

Recommended change. Name the kinds in this plan:

- `att`, `atc`, `rr` (complete outcome), `or`;
- `survival_drtmle`, `survival_ctmle`;
- an adaptive-trial kind (X90), whose rows all refuse, so its `must_run` is empty and it checks
  only that rows and calls agree;
- an EP kind, if the coverage review's "EP" means a shipped point estimator.

Leave continuous-time survival out. It has no facades (X101), so `Kind.build` and
`result.assess` cannot run on it. Make the `UNSWEPT` edits conditional: done only if Fix-14 has
merged first, otherwise Fix-14 starts from the swept list.

### 8. low: CI time is manageable, but measure it and keep new kinds cheap

Evidence. `TestEachMutationRestoresAMismatch.test_the_sweep_fails_on_exactly_the_named_kinds`
runs 10 mutations against every kind, so each new kind costs 11 sweeps. Measured per sweep after
warm-up: `ordinary` 4.2 s, `multi_arm` 3.7 s, `binary` 0.1 s, `SurvivalDRTMLE` (n = 600) 0.3 s.
The first cold `ran()` on `ordinary` took 44 s, mostly one-time imports and the default boosted
quantile and tail learners of `marginal_bounds`. Eight new kinds add about 8 × 11 × 4 s, roughly
6 CPU-minutes, about 1 minute of wall time under `-n auto`. The CI job is 90 minutes
(`.github/workflows/ci.yml:76`).

Recommended change. Every new kind fits in-sample with linear learners, as the plan says. If the
default `marginal_bounds` learners dominate, have `sweep_arguments` pass linear
`quantile_learner` and `pseudo_outcome_learner` for `marginal_bounds`, mirroring the one-replicate
refute. Record the `--durations` change of the sweep module in the PR.

### 9. low: Part C is feasible as planned, and the plan's anchor is off

Evidence. The WIP tree shows the shared helper working. It is
`longitudinal_truncation_refusal(result)` in `longitudinal/estimator.py`, and both the row
(`assessment.py` around 978) and the call read it. The plan's "the existing gcomp/gformula branch
at 974-994 folds into it" is the HEAD anchor `978-994`. The checks that run earlier in the call
(`refuse_learned_regimen_result`, `refuse_regimen_rules`, `refuse_evaluated_msm_functions`) stay
in the call. That is fine, provided those rules already reach the row elsewhere. Part D's
survival kinds would expose them if they did not.

Recommended change. Keep the scope as is. C1's "same `Refusal` object" holds because both sides
return the module constants. Assert `row.refusal is collaborative.TRUNCATION_REFUSAL` and
`drift.TRUNCATION_REFUSAL`.

### 10. low: Ratio defaults and a small docs gap

Evidence. On an RR or OR fit, finding 1's rule makes the default bound a ratio. The call can still
refuse a grid where an arm bound has no logarithm (`marginal.py:1196-1210`), and the row cannot
see that. On binary outcomes the binary arm bounds stay positive, so this should not happen, and
the `rr+missing` kind already runs it. TMLE refuses `rr` and `or` on a Gaussian outcome at fit
time (probe), so the nonnegative-outcome refusal cannot disagree with the row there.

Recommended change. Let the RR and OR sweep kinds act as the witness. Update the `estimand`
docstring at `marginal.py:1115-1121` and the user-guide sentence at `results-assessment.md:800`
("two-arm and multi-arm"): a multi-arm fit now needs `estimand=` in a direct call.

## Checks confirmed sound

- **No registered study cell moves.** The only study that calls the bounds is
  `tests/studies/marginal_bound_coverage.py:176`. Its fits are unclustered `TMLE`s with default
  estimands, which report `ate`, so rule 1 gives `ate` and df is `None`. Its primary row
  studentizes with `1.959964 · std_error` itself (`CONFIGURATION`, line 120). Result-neutral is
  correct.
- **The A1 numbers are right.** Γ = 1 endpoints are the cross-fitted AIPW mean, and the expected
  half-width ratio is t₁₀,₀.₉₇₅ / z₀.₉₇₅ = 1.137, which matches the probe's 1.406 / 1.238.
- **`cluster_reference_df` cannot raise on a bound that runs.** The bounds run only under
  `influence_curve` status (`marginal.py:452-464`). That status needs at least 10 positive-mass
  clusters in every stratum (`fewest_clusters`). C-TMLE, the one status exception, has no
  clustered result.
- **Open questions.** Q1: no change to the omitted-variable bound. Its `estimate.reference_df` is
  the right rule for the variance it uses. Q2: an unreported target counts all rows. Agree with
  both recommendations.

## Tests to add to §4

- B2 zero-candidate witness (finding 1).
- A4 on a CV-TMLE fit (finding 4).
- J = 39 / J = 40 threshold pair (finding 6).
- Replace `test_marginal_sensitivity_compositions.py:112`.
- `marginal_bounds` in the sweep's `must_run` snapshots.

Targeted runs: `test_marginal_sensitivity.py`, `test_marginal_sensitivity_compositions.py`,
`test_assessment_contract.py`, `test_post_fit_assessment_battery.py`,
`test_capability_row_sweep.py`, `test_survival_drtmle.py`, `test_refusal_round_trips.py`, the
summary-fixture tests, then the fast suite. Run `nox -s docs` and the prose ledger for the doc
edits.
