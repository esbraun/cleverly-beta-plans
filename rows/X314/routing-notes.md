# X314 routing notes

Planning aid at cleverly-tmle 93376101877. The hold remains in effect. No runs.

## Entry and replay

* Resolve inside DRTMLE._nuisances (estimators/drtmle.py:1091–1208), after the primary fit and any inner designs, before the first complete-data _fit_reduced. Require missing_data_route == "complete", discrete treatment and Q in the guard. Read self.g_bounds for provenance, config.g_bounds for the resolved pair. Preserve all other routes, including the composite that also calls _fit_reduced. No global change to TMLE._config or its positivity warnings.
* Keep raw NuisanceEstimates. Build working copies per draw for production, each inner slab and each companion fold. Share a private immutable policy and entry audit via ReducedSet, ReducedFit, ReductionSpec and ReductionFluctuation. Use one initialization helper for first reduction and the solver entry, always from raw arrays, never project a moving array. Apply the carrier, projection and validation rules in targeting-repair.md. Freeze the groups at working entry. DRTMLE._reduction (1443–1490) closes over the original reduced bounds. Feed refits current working arrays and maintain the fitted reduction vintage. Split treatment and gr1 readers in reduced, fluctuation and influence code.
* TMLE._fit_single passes a resolved pair to _retarget_detailed even for auto (tmle.py:5014ff). _bootstrap_point_estimates omits that override (11421ff). Never infer auto by pair equality or presence. Audit variance_auto at 9212 and reconstruction at 10039 for this route specifically, since both use pair equality. Carry explicit override provenance from public retarget / sensitivity through the reduction branch (9343,10423ff). A held retarget rebuilds working entry from raw, keeps the fitted reduction policy and records the active policy separately. A full refit resolves anew.

## Failure contract

* Raise a dedicated CleverlyError subtype carrying a Refusal and a frozen diagnostic record for failed production or required training. Follow exceptions.py:49–146 for worker serialization and the extra attributes pattern in estimators/_memory.py:133. Use the failed sample/design condition (INVALID_DECLARATION) for the no-fit refusal, with the exact treatment or outcome message from targeting-repair.md and drtmle_targeting_unsafe on the record. Preserve all reasons, stage, draw, group, proposal and last safe diagnostic state. A refusal string alone loses the record. Use the existing withheld StatusRecord and precedent_status machinery for affected inference on surviving results. A status alone cannot suppress a point.
* Let the error escape before estimate construction, including direct retarget. Add draw index and seed at both _nuisances and _targeted_draw in _fit_single and both corresponding calls in _bootstrap_point_estimates. All nuisances are fitted before targeting and only draw zero supplies extra. Never combine surviving draws, create placeholder RepeatFit or ParameterEstimate objects, or pass a failed fit to save/load. Persist the error record with failed attempts and test its worker round trip. Save/load successful fits with any evaluation or resampling failure records intact.
* At inference/bootstrap.py:_run_draws the generic catch drops failures. Distinguish safety failures before it, retain indexed records and disable the affected bootstrap distribution and every derived interval, including direct access. Preserve the safe parent fit. TMLE._replicate_refit (5855) truncates errors to 80 characters. Keep the indexed record beside the existing failed-replicate path through inference/replicate.py, withhold affected variance and retain the safe full-sample point. Audit other catch-and-continue consumers, including sensitivity grids, for the same loss.

## Evaluation is a separate dependency

Primary cross_fit_companion already calls companion_at separately (_nuisance.py:1553ff). Isolate evaluation prediction failures there for this route and split reduced prediction batches from production and slabs (estimators/reduced.py:775–810). Keep declaration refusals. Validate production and required slabs independently before applying the accepted coefficients to evaluation. Discard a failed companion even at initialization or closing. In targeting.py:3618, passing companion=None alone leaves the original nuisance.companion attached. Explicitly clear it on the working refit inputs and disable all subsequent companion carries. Store the failure per draw on the reduction record, with evaluation=None and unchanged production status. ReducedFit.evaluation (drtmle.py:346) reads only repeats[0]. Check all required draws before exposing a dependent companion output, preserving existing successful semantics. Verify failure in a later draw, no stale companion after refit or replay, and production equality to evaluation absent.


## Agreed integration interfaces

The numerical modules on `codex/x314-treatment` @ 18f5153dacd are private.
The nine new and modified solver surfaces remain subject to caller review.

- `fluctuation/_treatment_fit.py` solves one production system by separate
  blocks. `solve_treatment` returns the ordinary fluctuation and the tuple
  of block diagnostics. `apply_treatment` uses the same coefficient on the
  carried array's own offsets and design. Gate before consumption. The caller
  restricts to required rows. A `TreatmentFailure` has a detail dictionary.
  Preserve the dictionary when translating or serializing the failure.
- `fluctuation/_treatment_path.py` checks one population against its frozen
  entry. Provide fitted stratum count including empty codes. Preserve
  unevaluable groups. Use no reference slice where reference bounds are
  unavailable. A missing group cannot establish safety.
- `estimators/_treatment_policy.py` at 9e0f3fc4c76 separates treatment_bounds
  (None on free) from reduced_bounds for gr1 and reference_bounds for
  diagnostics. working_bounds is the treatment pair for legacy arithmetic,
  (0, 1) on validated free arrays. Explicit settings remain explicit even
  when numerically equal to an automatic rule. Keep raw arrays for replay.
- Preserve fit-time treatment_policy on ReducedSet and ReducedFit. Pass any
  active held override through ReductionSpec.treatment_policy. Keep both
  original and active on the returned reduction and its fluctuation. The
  dispatch constructor receives the active policy. Never infer it by pair
  equality. Use the original fitted bounds for the gr1 terms.
- ReductionFluctuation carries entry_audit, treatment_audit and any
  evaluation_failure detail. Drop evaluation carries on failure before
  splitting them, keeping production and required slabs. Preserve failure
  equation, step, component and last safe diagnostics through translation.
  No failed auxiliary output may remove a valid production estimate.
