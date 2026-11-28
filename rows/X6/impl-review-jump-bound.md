# Implementation review: the jump bound (X6, option B)

Reviewer: independent agent, 2026-11-20. Subject: `x6-jump-bound` at 9c6bd6f6
(origin/claude/x6-jump-bound), diffed against main 8eafe154. Spec: `review-jump-bound.md` (this
directory) and `tests/canonical/continuous_survival_bootstrap/pilot-diagnosis.md`. Read only;
nothing in the worktree was changed. Line numbers are at 9c6bd6f6.

## Verdict

**Merge after fixes.** The bound is correct, sits in the one right place, keeps each cause's
share, and every accompaniment the design review required is present with real witnesses and
mutation controls. Nothing found is a correctness defect in a fit that runs today. Fix the should-fix items
first. S1 is a one-line decision that also settles how much regeneration the change costs. S2 is
a small ordering fix that makes the three to four fits that still refuse honest about why.

Checks run:

- ruff check, ruff format --check: clean. mypy on `_chunked.py`, `engine.py`, `result.py`: clean.
- `tests/unit/test_continuous_survival*.py`, `test_planned_fits*.py`, `test_support_rows.py`,
  `test_summary_coverage.py`, `test_documentation_prose.py`, `test_study_provenance.py`: 1,627
  passed (10.5 min).
- `test_method_evidence.py -k "continuous or bootstrap"`: 343 passed, 69 skipped.

My own replay spot check ran the implementer's `refit()` on 6 keys, both sides. Side A was an
export of 8eafe154 whose `src/` I confirmed byte-identical to the commit; side B was the branch.

| key | A | B |
| --- | --- | --- |
| variance `v3_half_n` 657 | combined-jump refusal | fits (12 rows) |
| variance `v3_half_n` 4272 | combined-jump refusal | underflow refusal |
| variance `v3_half_n` 1000, `v1_rare_cause2` 17; causes `l1_cf_1k` 5; functionals `functionals_cf_1k` 3 | fit | identical at rtol 0 |

Side A also reproduces the committed `replicates.parquet` rows of those four fits. The three
variance and causes fits match exactly, and functionals differs by at most 2.2e-16 in an estimate.
I also refitted
`refuter-calibration-continuous-survival` size trial 465 on the branch (107 s). It **still fails**,
now on survival underflow at subset refit 8 of 20 instead of the combined-jump refusal.

## 1. The bound and its placement

Correct.

- `bound_jumps` (`_chunked.py:1006-1044`) scales cell `(a, i, m)` by `(1 - δ)/s` where
  `s = Σ_j dΛ_j ≥ 1 - δ` and `s` is finite. A common factor keeps every share `dΛ_j / s`
  exactly up to rounding, and the cell then sums to `1 - δ` to 1 ulp. When no cell qualifies, `dlam` is not written
  to and `None` is returned, so the arrays are untouched (`over.any()` short-circuits before any
  arithmetic).
- Placement: `InitialHazards.jumps` → `bounded_jumps` → `raw_jumps` + `bound_jumps`
  (`_chunked.py:1216-1256`). Every reader goes through it: the engine's checks
  (`engine.py:1470`), the replay check (`engine.py:1482`, both sides bounded, so the
  determinism check still compares like with like), and the walk's block rebuilds
  (`engine.py:1923`, `_FitPlan.jumps`). The censoring jumps do not pass through it, which is right:
  they are clipped separately. `raw_jumps` is read only by the ties probe and the tests.
- `walk_grid`'s `jumping` mask reads the bounded `dlam`. Scaling by a positive factor keeps zero
  and nonzero cells as they were, so the reduced grid is unchanged.
- Infinite sums are left unscaled (`np.isfinite`), reach `combined` (`engine.py:1502`) and raise
  first, before the underflow check. That ordering is pinned by the `np.inf` case of
  `test_continuous_survival.py:931`.
- `tilt_jumps` on a bounded cell: the denominator is `Σ tilted + 1 - (1 - δ)`, which is about
  `Σ tilted + 1e-8`, so the multinomial path stays a probability. `1 - (1 - 1e-8)` loses about
  8 digits of the 1e-8, which is harmless.
- The record split (`engine.py:1470-1478`): `followed = T >= grid` counts a unit at risk at its own event time. That is
  the correct risk-set convention.

**No fit that runs today changes, with one exception the code admits** (S1). The bound acts from
`1 - δ`, while the old refusal acted from `1`. So a fit whose largest combined jump fell in
`[1 - 1e-8, 1)` ran before and is now moved: the survival factor at that cell rises from below
1e-8 to 1e-8, and the pair gets its own walk floor. `test_continuous_survival_jump_bound.py:221-240`
pins exactly this on purpose (case `(0.6, 0.4 - δ/2)` acts). The replay, 384 of 384 identical,
and my 4 of 4 show that no sampled fit fell in that window. The window is 1e-8 wide, so the
probability is negligible. But it cannot be shown from code or committed artifacts, and that
matters for regeneration (section 6).

## 2. The own floor

Correct, and it does what concern 2 asked.

- `_initial_rows` (`_chunked.py:832-858`) returns `lowest` over the unbounded pairs only, plus
  every pair's last survival when some pair is bounded. `for_blocks` commits in block order
  (`_chunked.py:75-89`), so `np.concatenate(..., axis=1)` (`_chunked.py:718`) lines up with
  `own_floor`'s columns. `_trial_rows` slices `floor[:, lo:hi]` (`_chunked.py:875-876`). Its
  `isinstance(floor, float)` test also accepts `np.float64`.
- With `own_floor=None` (no pair bounded) the code path is the old one, bit for bit:
  `survival_floor` is the same Python `min` of the same values.
- The score equation is unchanged: the path (`tilt_jumps`) and the score are the same functions.
  The freeze is sound and is not new behaviour. A bounded pair's floor is its own initial
  survival, so the walk holds it on any trial step that would lower its end survival further. In
  practice it can only move toward a lower hazard. The old code gave exactly this treatment to
  whichever pair set `lowest`; now each bounded pair gets it and nobody else's floor drops.
  Frozen pairs still enter `P_n D*` at their current values, and `frozen_share` records them.
- Tests: `test_continuous_survival_blocks.py:1341-1375` asserts the floor array (others at 1e-8,
  bounded pairs at their own survival). Its nonzero witness has bounded pairs below 1e-8 and
  others above, and its mutation control (`own_floor=None` gives a global floor at the bounded
  minimum) can fail. The dense reference (`tests/unit/_continuous_dense_reference.py:364-374`)
  mirrors the design, so the block-against-dense test at `:1312` checks the transcription, not the
  design. The floor test covers the design.

## 3. The fits that now fail on underflow

**Recommendation: keep the refusal. Do not hold a bounded pair at its floor.** Fix the message
(S2).

Four fits behave this way, not three. The implementer's three are variance `v3_half_n` 4272,
functionals `functionals_cf_1k` 10023 and continuous-time `positivity_4k` 292. The fourth is the
refuter-calibration trial 465 above. In each, one pair is bounded at many grid times (27 to
1,141), so its survival is about δ^k.

Holding such a pair after its first bounded cell would leave the estimand unchanged to O(δ). After
survival δ·S(u⁻), every later contribution to F_j(τ | a, x) is at most δ·S(u⁻), so ψ moves by at
most δ/n per pair. Restricted to bounded pairs, it would move no fit that runs today. It still
should not ship:

1. **It is a different modification.** The bound maps one cell into the parameter space. A hold
   rewrites the pair's whole hazard after that cell, for example by zeroing later jumps or
   rescaling them so that S stays at a floor. For a pair at risk at its own arm (the tied case),
   later events then fall where the hazard is zero. That is a degenerate likelihood term which the
   walk's tilt cannot move, because a tilt of zero is zero. It needs its own argument and its own
   witnesses, and the owner approved neither.
2. **It would be inconsistent with the refusal it leaves in place.** `positivity_4k` 283 has a
   largest raw jump of 0.977 and underflows with no bound acting. A hold for bounded pairs only
   would rescue a pair at 1.3 on 27 times while refusing one at 0.977 on many times. The honest
   general version is a survival floor for every pair in place of the underflow refusal. That
   change belongs to the underflow guard, not to this PR, and it would need its own replay.
3. **Honesty.** A pair the model sends past one at 27 to 1,141 grid times is a gross positivity
   failure. A refusal that says so is more useful than an experimental estimate. The four fits are
   4 of about 33,000 committed fits and are already recorded as failures, so no gated verdict
   needs them.

Today the message does not say so: see S2.

## 4. NaN jumps

**Do not refuse NaN in this PR.** The design review's "keep a hard refusal for NaN or infinite"
misstated the old behaviour: `total >= 1` is False for NaN, so a NaN jump was never refused. It
was walked. Refusing it now would:

- break `test_continuous_survival_blocks.py:1284`
  (`test_a_nan_initial_jump_is_kept_and_walked_as_the_dense_walk_walks_it`), which pins a NaN cell
  staying on the walk's grid and the block walk matching the dense walk on it;
- leave dead the NaN handling built for it: `undefined` in `run_walk` (`_chunked.py:708-714`),
  the NaN-on-overflow path in `_Walker.trial` (`_chunked.py:515-529`), and `engine.py:1505`;
- change the outcome of fits that run today, a user learner that returns NaN, which is outside
  the owner-approved scope.

`bound_jumps` treats NaN correctly: it neither scales nor reports it. Whether a NaN cumulative
hazard should be refused as a learner defect, like the replay check refuses a nondeterministic
learner, is worth deciding. That belongs in a separate roadmap item with its own test rewrite.

## 5. Texts, docs and tests

**Tests** cover every witness and mutation the design review listed:

| required | where | can it fail? |
| --- | --- | --- |
| two-cause nonzero witness, 0.9 and 0.6 at a counterfactual cell | `test_continuous_survival_jump_bound.py:155` | yes: the share check (0.6/0.4 to 1e-15), the sum check to `1 - δ`, "only that cell moved", the record `1/(2n)`, one warning, the label |
| bound only at the guard | same test, `initial_estimates` against a hand plug-in from hand-bounded jumps, to 1e-14 | yes: an unbounded walk reads `1.5` and gives a different plug-in |
| threshold | `:221` (three cases around `1 - δ`, bit-for-bit untouched below) | yes, a threshold of 0.5 trips the first case |
| δ = 0 | not a separate test; δ = 0 makes the cell sum 1 and the survival 0, which the underflow guard refuses, so the witness fails with a `DataError` | yes, implicitly |
| received arm while at risk | `:201` | yes |
| own floor | `test_continuous_survival_blocks.py:1341` with its mutation control | yes |
| repurposed refusal tests | `test_continuous_survival.py:931` (0.5 bounds then underflows; 0.45 underflows unbounded; inf refused, with a recorder asserting whether the bound acted); `test_continuous_survival_blocks.py:1378` | yes |
| bootstrap counting | `test_continuous_survival_bootstrap.py:620-641` (2 of 5 bounded, no warning, reason names the count) | yes |

The at-risk test spikes at `at < T` strictly, so the `>=` boundary of `followed` is not pinned.
That is minor.

**Texts and docs.** These are mostly accurate. The inaccuracies are listed under should-fix S3
to S6.

## 6. Regeneration

`tests/canonical/provenance-revisions.md` does not apply here. That table gates **reference
sources** (Dockerfiles, R runners). Python study-module hashes are recorded and not gated
(`docs/development/method-benchmarking.md:604-608`), and `test_study_provenance.py` checks only
that the module list is complete. It passes. There is nothing to declare there. Record a
non-regenerated study's reasoning on its page or in the pull request.

Which committed results the change moves:

| study | committed loss to the old refusal | under the bound | published artifacts that move | action |
| --- | --- | --- | --- | --- |
| `continuous-survival-variance` | 8 `v3_half_n` | 7 fit, 1 (4272) underflows | `replicates`, `summary`, `performance-tests`, `failures`, `failure-accounting`, probably `variance-rows`, `ship-rule` and `floors` | **regenerate.** `v3_half_n` goes from 5,988 to 5,995 fits. `floors.csv` feeds the support constants (`MEASURED_N` 500, `variance_rel_sd` 0.246, share 0.40), so check them and `result.py` after the run |
| `continuous-survival-functionals` | 1 (`functionals_cf_1k` 10023) | still fails, on underflow | only the message string in `failures.csv`; counts, estimates and verdicts are unchanged | **no regeneration.** Correct the page sentence (S5) |
| `continuous-time-survival` | `positivity_4k` 292 (reported) | still fails, on underflow | none: `reported-replicates.csv` records only the class `DataError`, so it is byte-identical | **no regeneration** |
| `continuous-survival-causes` | none | — | none | **no regeneration** |
| `refuter-calibration-continuous-survival` | size trial 465 (subset refit 8) | still fails, on underflow (refitted above) | only the message string in `property-failures.csv`; each size cell stays at 599 trials | **no regeneration, no further replay needed.** Correct the README and page attribution (S5) |
| `continuous-survival-bootstrap`, `-cross-fitted` (declared, not run) | pilot refits only | the bound acts in 7 and 3 refits of draws 38 and 45, 0 lost | the pilot is unregistered; its failure line is marked stale in `regenerate.py:50-60` and in the roadmap | the 400-draw extension runs under the bound as planned |

How to regenerate the variance study depends on S1:

- **With the threshold moved to `s >= 1` (recommended):** every fit that ran before provably
  computes the same arrays, because a cell at or above 1 used to raise. The affected keys are
  then exactly the 8 in `failures.csv`, identified from code before fitting. That meets the
  targeted-rerun conditions (`docs/development/testing-strategy.md:84-121`). Inherited rows get
  `jump_bound_share = 0` exactly. The replay shows the current stack reproduces committed
  variance rows at rtol 0, so the runtime condition holds. Cost: 8 fits plus the analysis, with
  the targeted record of `method-benchmarking.md#targeted-regeneration-record`.
- **With the threshold left at `1 - δ`:** the affected key set cannot be shown from code or
  artifacts, only argued as very improbable. Run a complete rerun of the study (about 40 CPU-h as
  reported) to be within the rules.

**The missing readings column in committed records is acceptable.** `jump_bound_share` (per-fit
`EXTRA_COLUMNS`), `mean_jump_bound_share` and the bootstrap's `mean_jump_bounded_refits` appear at
each study's next regeneration. Nothing reads them from committed artifacts: the 343
method-evidence tests pass. Under S1 their value for every committed fit is exactly 0, so
the absence hides nothing. The pilot diagnosis already says the columns arrive at the next
regeneration (`pilot-diagnosis.md:168-170`).

## Blocking

None.

## Should-fix

**S1. Bound from `s >= 1`, not `s >= 1 - δ`** (`_chunked.py:1037`; test `test_continuous_survival_jump_bound.py:221-240`;
docstrings at `_chunked.py:61-66`, `:1009-1012`; tech page "The jump bound"). As written, the
bound also moves fits that ran before, those with a combined jump in `[1 - 1e-8, 1)`. That
contradicts "it must leave every fit that ran before bit for bit"
(`continuous_survival_jump_bound_replay.py:5`) and keeps the variance regeneration from qualifying
as a targeted rerun. With `>= 1`, scaling to `1 - δ` makes the bound act exactly on the cells the
old code refused, provably. The cost is a jump in the survival factor at `s = 1`, from about 0 to
δ = 1e-8. The design review's continuity argument (its section 2) is about not jumping from 0 to
e⁻¹; a 1e-8 step below the walk's floor changes ψ by at most δ/n per pair, and the delta-method
argument (bound inactive with probability tending to one) is unaffected. The owner approved
option B as amended, and the amendment named `1 - δ`, so ask the owner in one line. If they keep
`1 - δ`, fix the replay docstring's "bit for bit" claim and plan a complete variance rerun.

**S2. Warn before the refusals, or name the bound in the underflow refusal** (`engine.py:1528-1548`).
The `PositivityWarning` is emitted *after* `if low_survival: raise`. So in the four fits where the
bound acted and the survival then underflowed, the user gets only "The initial survival falls
below 1e-250 … Choose an earlier last target time …". Nothing says that a pair's hazard was
extrapolated past one at k times, which is the real cause and a positivity signal. Either emit
the warning before both raises, or append to the underflow message, when `bounded_pairs.any()`,
how many pairs the bound acted on and that their survival compounded to about δ^k. Add one assert to
`test_continuous_survival_blocks.py:1378`.

**S3. "moves no other pair's walk" is false** (`_chunked.py:716-717`;
`docs/technical-reference/continuous-time-survival.md:83-85`; `pilot-diagnosis.md:161-163` says
it correctly). A bounded pair still enters the score, the direction and the step-size search, so
every pair's path depends on it. What the own floor preserves is every other pair's **floor**.
Say "so the bound lowers no other pair's floor".

**S4. The warning overstates "only where the model extrapolates"** (`engine.py:150-154`). The
sentence "so it reaches one only where the model extrapolates" holds for distinct event times.
The at-risk branch then admits ties. Write "with distinct event times it reaches one only where
…". The same applies to the label reason's "the hazard model extrapolates there"
(`result.py:244-247`), which "usually" already hedges. Also, `{JUMP_BOUND:g}` prints `1e-08`; `.0e`
or a literal `1e-8` reads better.

**S5. Stale failure attributions in published text.** Each sentence describes the committed run
correctly but now implies the current engine refuses:
- `docs/technical-reference/method-evidence/continuous-survival-functionals.md:76-78`: add that
  under the bound this draw still fails, on survival underflow (A/B replay).
- `docs/technical-reference/method-evidence/refuter-calibration-continuous-survival.md:93-95` and
  `tests/canonical/refuter_calibration_continuous_survival/README.md:62-65`: the same for trial
  465 (my refit: underflow at subset refit 8).
- `docs/technical-reference/method-evidence/continuous-survival-variance.md:126-131` changes at
  regeneration anyway; until then, one clause that the bound now fits 7 of the 8.

**S6. The user guide omits the condition under which the fit still stops**
(`docs/user-guide/survival.md:272-279`). "caps that chance just below one … and goes on" needs
its condition: when this happens at many times for one person, the fit can still stop with a
`DataError`. That is one sentence. Rerun the prose ledger.

**S7. Record the at-risk split in the study readings** (design review, "Record"). The record
has `jump_bound_at_risk_share`, but the studies write only `jump_bound_share`
(`tests/studies/continuous_survival.py:279,308,375`, and the same in variance, functionals and
causes). Add `jump_bound_at_risk_share` and its mean column while the schema is changing anyway.

## Notes

- **N1.** The replay compares estimate and SE only (`continuous_survival_jump_bound_replay.py:164-170`).
  The record fields (`frozen_share`, steps) are not compared. Under S1 this does not matter; with
  `1 - δ` it is a weaker witness than "bit for bit".
- **N2.** `bound_jumps` adds a `(c, M)` sum and two boolean temporaries per arm to every block
  rebuild, and `_memory.py` was not updated. That is about 10/(16J) of a block's jump array. The memory tests pass. Account for it the next time the memory model is touched.
- **N3.** The four still-failing fits are refused both before and after the change, so no study
  count moves from them. The pilot diagnosis's sentence "the bound keeps the refusal for a pair
  the model extrapolates at many times" (`pilot-diagnosis.md:193-195`) is accurate.
  Add refuter trial 465 to its list.
- **N4.** `_drawn_replicate` returns a 3-tuple and `attach_bootstrap` strips it
  (`engine.py:1036-1046`). A failed refit reports `bounded=False` even if the bound acted before
  the failure. That is fine for a count of fitted refits, and the docstring
  (`result.py:1151-1156`) says "refits that fitted".
- **N5.** I checked that the shared scratchpad export used as side A was the base commit:
  `engine.py` and `_chunked.py` are byte-identical to 8eafe154.
