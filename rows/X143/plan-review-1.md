# X143 part 1 plan review 1

Plan: `rows/X143/plan.md` at plans commit `a6114b13` (rev 1). Reviewed 2026-12-07.
Stage: plan review (design), under the
[scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Baseline code: cleverly-tmle `4e57880a`. I read the uncommitted draft in the cleverly-tmle working
tree to judge feasibility only. Checks run (scratch scripts, venv Python, scipy 1.18.1,
scikit-learn 1.9.1) are cited in the findings.

## Verdict: REVISE

| component | verdict |
| --- | --- |
| X175-F2 (a): row-generation Konis LP | REVISE (sound algorithm; the mutation control and tolerance text need fixing) |
| X175-F2 (b): hoisting | REVISE (the exactness claim and its witness) |
| X176-F2: dual quantile LP | REVISE (not equivalent on ill-conditioned designs; needs a certificate and a primal fallback) |
| Acceptance cells | REVISE (missing memory limit and fixed thresholds) |

The math is right. The relaxation argument, the closed-form objective `K S_j - T`, finite
termination and the threshold over all `n(K-1)` pairs all hold. On 25 laws, including separable,
three-class, quasi-separated and rare-class laws, laws near the p/n separation transition, and a
one-row overlap of width eps from 1e-3 to 1e-11, the draft gave the same verdict as the dense LP.
It took 1 to 6 rounds with at most 1,821 active pairs. On separable laws the objectives agreed to
3e-15 relative. Both solvers flip at the same eps, between 1e-7 and 3e-8.

The dual quantile LP matches `QuantileRegressor(highs)` to 1e-12 on well-conditioned designs,
with weights, zero weights, ties, an exactly collinear pair and a constant column. It fails on a
near-collinear pair. Constraint generation, and the dual-form QR with a certificate, are the right
exact approaches. Solving the Konis dual (`min_{mu >= 1} ||M' mu||_1`) moves the whole `M` into
HiGHS and does not save memory, so I propose nothing to replace them.

## Findings

1. **major: §1 "Equivalence witnesses", deliberate mutation.** The control cannot fail as
   written. The restricted LP is a relaxation, so its optimum is at least the full optimum.
   "Accept the first round" can therefore never turn a *separable* verdict wrong. It can only
   report separation on a *non-separable* law whose first subset happens to be separable.
   Measured: on a separable law n=8,000, p=50 with 3 flipped labels, the round objectives were
   3.5e4 then 5.5e-11, so the mutant answers True where the truth is False. On every separable law
   the mutant gives the right answer. **Fix:** restate the control. Use a non-separable law
   (separable except for a few labels or overlap rows placed outside the initial subset) on which
   the mutant returns True. Assert that the first restricted objective exceeds the threshold, so
   the control is shown to bite.

2. **major: §2 Change / Risks, near-collinear designs.** The dual solve is not equivalent on an
   ill-conditioned `Z`. In my check, a column equal to `x0 + 1e-9 * noise` (cond(Z) about 2e9,
   m=1,600, p=21) gave prediction differences of 0.16 against scikit-learn. The dual-side pinball
   loss was 6.8e-4 relative *higher*, so the dual returned a suboptimal fit. `highs-ipm`,
   `highs-ds` and `highs` all returned the same wrong point with status 0, so the plan's fallback
   never triggers. The cause is that `Z'd = 0` is accepted with a residual of 9e-9, against 2e-13
   on well-conditioned designs. At 1e-7 and above the results agree. The plan's near-collinear
   witness at 1e-8 would fail. **Fix:**
   - After every solve, add a certificate: `max|Z'd|` relative to `max_j ||Z_j||_1`, and the duality
     gap between `y'd` and the primal pinball loss at the returned coefficients. Fix both
     thresholds now; on these data, 1e-10 relative separates the two cases.
   - On failure, fall back to the baseline primal `QuantileRegressor(alpha=0, solver="highs")`, not
     to `highs-ds`.
   - Add a witness at cond(Z) of about 1e9 that asserts the fallback ran and that predictions match
     scikit-learn to 1e-8.
   - State in the plan that the fallback restores the baseline cost on such designs.

3. **major: §1(b) and the "Calibration table" witness, chunked prediction.** The "bitwise"
   claim is not what the code guarantees, and the witness as planned is circular. Predicting in
   row chunks changes the BLAS blocking. In my check (200,001 x 60, LogisticRegression C=inf),
   chunked decision functions differed from full-matrix ones by up to 8.9e-16 for three classes,
   and by 6.9e-18 for two classes with 4 BLAS threads. Predicted classes were equal on that law,
   but a row within about 1e-15 of a class tie can flip and move the strength by 1/n. The witness
   compares the hoisted path with the *new* `_binary_calibration`, which is now the same
   composition, so it cannot detect a difference from the baseline. **Fix:**
   - Compare against a frozen test-only copy of the baseline `_binary_calibration`, as the plan
     already does for `_classes_separate`.
   - State the contract: identical classes except rows whose baseline decision margin is within
     1e-12 of a tie.
   - Assert that the fixtures have no such rows, then assert strengths and method text equal.
   - Or keep a full-design prediction and drop the chunking. Either way, say which in the plan.

4. **major: §2 Affected study, scope of the SH replay.** SH has two draw streams that read the
   default learners: the primary 2,000 replicates and the property stream (6,800 per scenario,
   `marginal_bound_coverage_properties.py`), which carries the gated calibration verdicts. The plan
   replays only "the first 100 replicates". **Fix:**
   - Replay the first 100 replicates of SH1 in both streams.
   - Record per replicate the gap `|risk(linear) - risk(boosted)| / risk`, and require that its
     minimum is at least 1e6 times the observed estimate drift. That argues that no selection can
     flip in the unreplayed draws, which a count of 100 does not.
   - Keep the 1e-8 absolute limit, stated per estimate and per SE.
   - Also state for X175-F2 that no registered study calls `benchmark_covariates`. I checked:
     none in `tests/studies/`.

5. **minor: §1(a) last bullet, the tolerance.** "1e-9 ... HiGHS's primal feasibility tolerance"
   is wrong. The HiGHS and scipy default is 1e-7, and the draft uses 1e-7. **Fix:** fix `tol` at
   1e-7, give the reason in one line, and fix the batch size, which is unstated (the draft uses
   `max(1000, 2K(p+1))`).

   The verdict near the tolerance band is solver-dependent for the dense solve too: both flip
   between eps 1e-7 and 3e-8 in my overlap ladder. Add a witness that places one overlap pair
   outside the initial subset, at eps 1e-5 (must be False) and 1e-10 (must be True). Assert both
   paths agree away from the band, and say the band is not part of the contract.

6. **minor: §1(a) "a few thousand pairs by Carathéodory".** Carathéodory bounds the final
   basis, not the generated set. The worst case is `n(K-1)/batch` rounds and an active set as large
   as all pairs, which for K=2 has the dense matrix's nonzero count. **Fix:**
   - State that worst case.
   - Add a near-separated work guard. In my runs, p=150 and n=6,000 with one flipped label took
     5 rounds and 1,821 pairs, so a bound of 10 rounds and 5% of pairs is enough.
   - Optionally, add the exact early exit: a restricted optimum at or below the threshold already
     proves the verdict False.

7. **minor: §1(b), survival scope.** The plan says the survival path keeps its entry point. The
   draft also hoists the survival event-model separation test across covariates
   (`event_model_separates`), which is the right change. **Fix:** put it in the plan, and extend
   the calibration-table witness and the call-count guard to the survival (longitudinal survival)
   and continuous-time replays.

8. **minor: §1 "Calibration table" witness, missing configurations.** Add:
   - missing treatment (`treatment_recorded`);
   - a target that hits `NONCONVERGENCE_METHOD` (monkeypatch `max_iter`), and one that hits
     `SEPARATION_METHOD`, each with two or more covariates;
   - one target whose carried rows hold a single class, which raises in both versions;
   - the call-count guard on the longitudinal and continuous-treatment callers.

   Note that sklearn's `ConvergenceWarning` is now emitted once per target rather than once per
   covariate.

9. **minor: §3, acceptance thresholds not fixed or measurable.**
   - For `X175-R0-calibration-k1`, "wall at most 1.3x one refit plus the logistic fit's own time,
     reported" has no fixed number. Fix one before runs, for example a calibration-stage wall
     bound from a pilot, and define "peak above the fit's": the same call without calibration, in
     the same process kind.
   - The X176 cells have no memory limit. Add peak RSS no worse than the baseline at 10k, and a
     GB bound at 100k. The dense `(p+1) x m` `A_eq` plus HiGHS copies is the new memory term.
   - 30k has no criterion; label it a reading.
   - Add a small-data control for calibration (for example 10k x 100, k=3: not slower than the
     baseline plus 0.5 s).
   - Add a small-p QR control (p=20, the SH shape).
   - Declare alternating baseline/candidate order and the uncertainty summary the procedure
     requires.

10. **minor: §2 Change, the failure path.** The plan says a failure "raises the same
    `ConvergenceWarning` text scikit-learn uses and keeps the returned point". The draft emits
    `cleverly.exceptions.ConvergenceWarning` with its own text, and raises `ValueError` when no
    marginals come back, where scikit-learn would only warn. **Fix:** after finding 2, the failure
    route is the primal scikit-learn fit, which keeps its own warning. State that, and add a test
    of the category.

11. **minor: §4, notebooks.** `point-treatment-tmle`, `plots`, `twins-causal-inference`,
    `collaborative-tmle` and `discharge-to-readmission` call `benchmark_covariates` or
    `marginal_bounds`. **Fix:** list
    `pytest tests/unit/test_documentation_runtime.py -m slow -k <stem>` for them in the checks.

12. **nit: header, evidence link.** `audit-evidence-X175.md` is linked but is not in
    `rows/X143` at `a6114b13`, so the 449 s / 14.1 GB diagnosis has no record in the row. **Fix:**
    add the file or link the X175 records.

13. **nit: §1 witness, objective tolerance.** "Within 1e-7" is absolute on objectives of order
    1e4 to 1e5, which grow with n. **Fix:** use a relative 1e-9, or 1e-7 x max(1, |objective|).

## Remediation (plan rev 2)

| finding | adopted | plan section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | §1 witnesses, deliberate mutation | non-separable law separable on the first subset; asserts the first optimum exceeds the threshold, more than one round, and the mutant's `True` |
| 2 | adopted, extended | §2 Change (guards), witnesses, §5 | conditioning floor (column-normalized singular-value ratio 1e-6) before the dual solve, plus the residual and duality-gap certificate at 1e-10 after it; either failing takes scikit-learn's primal solve. The certificate alone did not catch the 1e-9 case in my check (the dual point's loss equals its objective there; the infeasibility hides in `beta' Z'd`), so the floor is the primary guard. Witnesses at noise 1e-9, 1e-8 and an exact copy |
| 3 | adopted | §1(b) exactness contract, witnesses | frozen baseline copy in `tests/unit/_simulated_confounding_support.py` asserts no fixture row within 1e-12 of a tie, then `==`; chunking kept (a full copy per covariate is 4 GB at 1M x 500) |
| 4 | adopted | §2 Affected study | both streams, first 100 SH1 draws each; risk-gap criterion at 1e6 x drift; per-estimate and per-SE 1e-8; no study calls `benchmark_covariates` stated in §1 |
| 5 | adopted | §1(a) | tol 1e-7 with reason, batch `max(1000, 2K(p+1))`, band witness at gap 1e-5 and 1e-10 |
| 6 | adopted | §1(a) | worst case stated; near-separated work guards; exact early exit added |
| 7 | adopted | §1(b), witnesses | `event_model_separates` in the plan; survival and continuous-time call-count guards |
| 8 | adopted in part | §1 witnesses | missing treatment, unconverged target, weighted categorical block and the single-class behaviour added; separation `nan` rows rest on the verdict witness and the existing separation tests, since the frozen copy's `nan` path is the same dense test |
| 9 | adopted | §3 | fixed numbers, memory limits, 30k as a reading, small-data and small-p controls, paired alternating order, medians and paired-ratio ranges |
| 10 | adopted | §2 Change | failure route is scikit-learn's primal fit with its own warnings; the draft's own warning and `ValueError` are gone |
| 11 | adopted | §4 | five notebook slow checks listed |
| 12 | adopted | §1 Diagnosis | X175's record and finding cited on its branch |
| 13 | adopted | §1 witnesses | relative 1e-9 on the final restricted optimum vs the dense optimum |
