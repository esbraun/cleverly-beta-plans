# R1 implementation review 4: review-3 majors, review-2 minors, merges (eca484fd)

**Verdict: merge after fixes.** One minor and two nits. None changes an estimate. No further review needed after the fix.

Counts: 0 blockers, 0 majors, 1 minor, 2 nits.

Method: I read `git diff 543ce66e 80c0b569`, `git diff e81051e1 228742c1`, the merges dd724d25 and eca484fd, and the code those diffs touch at eca484fd. Tests ran in a detached worktree at eca484fd. `cleverly` imported from the worktree's `src`.

- `test_riesz_longitudinal.py`: 29 passed.
- `test_riesz_direct.py`, `test_riesz_mar.py`, `test_riesz_nested.py` and `test_assessment_cache_budget.py`: 202 passed.
- Two source mutations ran. After each, the file was restored and its sha256 checked.
- I wrote an independent probe of `Boundedness` against the full p-column LP: 1,600 random cases.

## Verified, no finding

- **Review-3 M1 (closed).** I applied the review's mutation at `riesz/longitudinal.py:454`, `alpha_star = np.where(at_risk, member.alpha, 0.0)`. One test fails: `test_the_population_direct_solve_returns_each_true_node_factor`.
  - Removing `rows &= moment_rows` (line 309) fails 2 tests, the population solve among them. That solve is now the direct witness and no longer depends on the B1 refusal.
  - The test goes through the adapter's own `_stage_history`, `_fit_stage` and `_evaluate`. It matches every node's `alpha` and `alpha_star` against the longhand NESTED3 factor to 1e-12.
  - The 2-SE contrast check does not catch the M1 mutation, which shifts the contrast by 0.48 SE. The population test does, so this costs nothing.
- **Review-3 M2 (closed).** I printed `summary(detail="full")` of the `_direct()` fit. It shows:
  - the title "Longitudinal estimate (Riesz LTMLE)";
  - the method line "longitudinal Riesz-representer TMLE, weights learned directly, with no treatment or censoring model";
  - no treatment or censoring model row, no probability-limit row or setting, and no capped or truncation note.

  The "max weight" and "effective size" columns read `scored_nodes[-1].clever`, which is the learned product (longitudinal.py:657), not the NaN mechanism. The analytic fit keeps its model rows and limits, and both are real there. `method_key` returns "riesz_tmle" for analytic fits as well, so "(LTMLE)" is gone from both.
- **Review-2 m1 (closed).** The `Boundedness` math holds (min_distance.py:234-333).
  - **Range reduction.** `M - G u` runs over `M_N + range(G)`, and `Q` is an orthonormal range basis. So `min_y max_k |(M_N + Q y)_k|/r_k` equals the full program's `t`.
  - **Bounded certificate.** `|M_N|_k <= r_k(1+tol)` gives `t <= 1+tol`. This is the LP's own decision rule, so the certificate cannot disagree with the LP.
  - **Unbounded certificate.** Take `v = M_N`, which lies in `null(G)` because `G` is symmetric. Weak duality gives `t >= |M_N|^2 / sum r_k |M_N|_k`, so when the certificate fires, `t > 1+tol`.
  - **Uniform penalty.** `t(r) = t_1/r` is exact, and the cache is per instance, so per `(G, M)` and per training set (`_path`, line 678).
  - **Probe.** On every case with all penalties positive, the decision equals the full LP's. Positive penalties are the only shipped kind: `level > 0`, `APPENDIX_OFFSET = 0.2` and `c3 > 0` are all validated. A failed LP status raises instead of reporting unbounded.
- **Review-2 m2 (closed on the point path).** `DirectFit.converged` now reads only the chosen outer solve (min_distance.py:834). Inner-fold solves feed `selection_converged`. The unchosen outer grid values feed nothing.
  - `direct.fit_point` withholds the interval only on `converged` and warns separately when the cap was hit only during the search.
  - The status reason and the inference.md row match this.
  - The appendix tuning's `converged` still folds in every loading pass of the chosen `c1`. That is cautious and unchanged.
- **dd724d25 capabilities.md.** The resolution keeps both sides.
  - The R1 sentence now sits in its own paragraph, with the longitudinal scope, "with cross-fitting on" (true, R-L1), and the analytic multi-time-point experimental and parity conditions from review-3 m4.
  - The point parity sentence keeps "only when its targeting step solves".
  - The fix-2 paragraph on MTPs with a missing outcome (X53) is intact.
  - Every claim checked is true. The fix-2 clause "where `method="tmle"` fits the effect" was dropped, but the X53 paragraph that follows still says there are no `tmle` numbers there, so no false claim results. The nonzero code diff of the merge is r1-fix2's own.
- **eca484fd.**
  - The positional `DirectFit(...)` in `_unpenalized` matches the new field order: `converged` then `selection_converged`, both True.
  - The `_SAFE` entry for `riesz/longitudinal.py` `default_rng(` is correct: `rng=np.random.default_rng([seed, fold, stage.paper_index])` (longitudinal.py:318) is a list seed, as in `direct.py`.
  - Both test files pass.

## Findings

### m1 (minor): after the merge, a longitudinal direct fit says nothing when only the penalty search hits the sweep cap

`src/cleverly/riesz/longitudinal.py:335-345`. Before the merge, at 543ce66e, `fit.converged` included the inner-fold solves. A search-only cap then withheld the interval and warned.

After merging fix 2, `converged` covers only the chosen solve. `_fit_stage` never reads `selection_converged`, so the same input keeps the interval, which is right under m2, but now emits no warning. The point path warns in this case (direct.py:500-514), and the m2 remediation and inference.md describe that warning as the behaviour.

**Failing input.** A regimen `riesz_tmle` fit with `DirectRiesz()` in which an inner-fold solve reaches `MAX_SWEEPS` and the chosen solve converges. To reproduce cheaply, monkeypatch `riesz_longitudinal.fit_direct` to return its fit with `selection_converged=False`. No `ConvergenceWarning` is raised.

**Smallest fix.**

1. Copy the `searching` warning from `direct.py:500-514` into `_fit_stage` after the `unsolved` warning, and add "at the chosen penalty" to the `unsolved` text.
2. Add one test that uses the monkeypatched `fit_direct` and asserts the warning and an interval that is not withheld.

### n1 (nit): `Boundedness` with a zero penalty raises "did not finish"

`min_distance.py:313-332`. The docstrings allow `r_k >= 0`. When some `r_k = 0` and `M_N` has a nonzero component that `Q y` cannot cancel there, the reduced LP is infeasible (HiGHS status 2). The problem is then unbounded, but the method raises the "test did not finish" `CleverlyError`. The probe hit this in 123 cases.

No shipped caller passes a zero penalty, so this is not reachable today.

**Fix.** Return False on status 2, or document `r_k > 0`.

### n2 (nit): capabilities.md states the longitudinal parity condition twice

`docs/user-guide/capabilities.md:160-162` and `168-171`. The merge kept review-3's added clause and the C5 parity sentence. Both are true, so this is wording only.

**Fix.** Drop the "and even then ... solves" clause from the first paragraph, or fold the second paragraph's longitudinal sentence into it.
