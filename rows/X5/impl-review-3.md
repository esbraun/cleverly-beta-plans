# X5 implementation review 3: per-block weighted static tilts (cleverly-tmle 5c94c6990)

Scope: `git diff 875a173..5c94c699`, against plan rev 8 2.3 steps 3-9, 2.4, 4.1, 4.2 and 5.3.
Known open items (calibration-route text, pilot, docs page, IPSI, fast suite) are not reviewed.

**Verdict: merge after fixes.** 0 blockers, 1 major, 1 minor, 0 nits.

## Verified (no finding)

1. **Plan conformance, engine.** Each block has its own tilts, in the order q, then b, then v.
   - **q tilt.** The column is `1{A=a'_k} sign(du_k)` and the weight is `w |H_Z^(k)|`, with the offset at the observed A.
   - **b tilt.** The column is `1{A=a'_k}` and the weight is `w H_Y^(k) >= 0`. The weight is read at the block's own q̃_k and the observed Z.
   - **v tilt.** The column is `1{A=a*_k}` and the weight is `w / g*`. The update is `expit(logit v + eps)`.
   - **Fold rule.** Step 6 applies block k's two coefficients to fold j's initial models.
   - **Zero columns.** A tilt whose weighted column is zero is skipped (coefficient 0, kept 0, converged).
   - **Scope.** Nothing outside the mediation engine, its tests and studies, and `property_verdicts` changed. The sweep, plot-matrix and harness files carry no new exemption.
2. **Not reachable from the public API.** `MediationTMLE.fit` (mediation.py:768) passes neither `submodel` nor `pinned`. `target_static` lives in a private module.
3. **Traced on a realistic input.** One draw each of law S cells `g2+b1`, `q3+h1` and `oracle_hr`, with the study learners at n = 2000:
   - max |mean IC| over blocks is at most 8.3e-13;
   - every tilt score and final score is at most 8.3e-13.
4. **Independent cross-check.** I ran the engine on the finite law's exact frame, with table learners that return the perturbed g and b, and compared it with `tmle_limit`. The two agree to every printed digit under both submodels:
   - weighted: (-8.4362e-4, 1.5959e-3, 1.1493e-3);
   - pooled: (1.8623e-3, 9.9812e-4, -2.4011e-4).

   So the pins are computed, not copied.
5. **The finite-law discrepancy is a different law, not an error.**
   - The g+b one-step limit does not depend on the submodel. It reads 5.16e-3 on the plan's `disc` law and 3.65e-3 (max |.|) on the repo's law.
   - The repo's pooled g+b pin (1.862e-3) predates this commit unchanged, against the plan's 6.19e-3.
   - The two laws are built by different generators: `disc.tables(20261129)` against `draw()`'s quarter grid.
6. **Mutations, run.**
   - M6, M20 (finite law and engine default), M5, M8 and M10 each fail their witness.
   - Ad-hoc mutations through a pytest plugin also fail their tests:
     - v weight without 1/g: the `p`, `rp`, `hp` and `bp` exactness tests fail;
     - zero-column skip removed: the skip test fails;
     - `pinned` ignored: the fold-dependency test fails;
     - per-block unweighted q tilt: the weighted-score, scaling and iie-null tests fail.
   - The b shift applied at every arm, not only a'_k, passes every test. That is correct: b̃ off a'_k is never read, because H_Y, Ỹ and D are all masked to a'_k.
7. **Mediation tests.** The targeting, exact, crossfit, remainder and static-design tests give 243 passed and 3 skipped (the skips are the pending pilots).
8. **Sweep coverage, plot matrix and study provenance.** 1418 passed, with no new exemption.
9. **Harness and project rules.** The new rule is module-local (`PROPERTY_RULES`, not `FAMILY_RULES`), so no other study is affected. The secondary arm's refusal follows the `q3+L1u` pattern. There is no compatibility code, and the numpydoc docstrings are complete.

## Findings

### major: the witness lacks the plan's directional condition

**Where:** `tests/studies/evidence/property_verdicts.py:1346` (the verdict) and `:1367` (the `not_inside` clause).

**What is wrong.** Plan 5.3 says the verdict passes when the shipped interval lies inside (0.92, 0.98) "and the mutation arm's does not, *with the mutation arm's coverage below the shipped arm's*". The code drops the second condition, so the control arm passes for the wrong reason whenever it over-covers.

**Failing input** (via `_witness` in the design test):

| shipped interval | pooled interval | verdict returned |
| --- | --- | --- |
| (0.940, 0.956) | (0.982, 0.990) | (True, True, True) |
| (0.940, 0.956) | (0.975, 0.985) | (True, True, True) |

The plan also lists a unit test, "a mutation arm above the shipped arm fails", which is missing from `tests/unit/test_mediation_static_design.py:747`.

**Smallest fix:**

- Change the control's pass to `not inside and coverage(control) < coverage(positive)`, reading each arm's `coverage`.
- Give `coverage_witness_rule` a matching conjunct, for example a second control clause that reads the positive row's coverage.
- Add the missing test case. Add a mutation control as well: drop the comparison and watch that case fail.

### minor: the docstring overclaims what the weighted submodel does

**Where:** `src/cleverly/estimators/mediation.py:27`.

**What is wrong.** The docstring says "so a few rows with large density ratios cannot absorb a tilt". The weighted submodel does not guarantee that. It moves a row's share of a tilt's information from H²/ΣH² to |H|/Σ|H| (plan 2.3 step 3), so a row with a large ratio still carries a larger share.

**Smallest fix:** write "so the rows with the largest density ratios carry less of a tilt's information".

## Remediation (cleverly-tmle 3dbe7311b)

| finding | fix | evidence |
| --- | --- | --- |
| major: the witness lacks the directional condition | `coverage_witness_verdicts` now passes the control only when its interval is not inside the band and its coverage is below the shipped arm's. `coverage_witness_rule` gains the S2 clause "mutation coverage below shipped coverage". It reads the shipped cell, and its candidates cover every split of the control's lost replicates. | Added `test_a_mutation_arm_above_the_shipped_arm_fails`: (0.982, 0.990) and (0.975, 0.985) now return (True, False, False). A mutation that drops the comparison makes (0.982, 0.990) pass the pair again. The rule test reads the new clause, its `reads` and its candidates. 444 tests passed in the design and property-failures files, with ruff, format and mypy clean. |
| minor: the docstring overclaims | `mediation.py:27` now says "so the rows with the largest density ratios carry less of a tilt's information". | Docstring text only. |
