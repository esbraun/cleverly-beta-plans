# F4 plan: multi-arm missing-outcome DR-TMLE (armwise)

Revision 2 adopts all 27 findings of `F4-plan-review.md` and the orchestrator's R3 decision (accept
L3's covariate-dependent known probabilities). Section 7 records the disposition of each finding.

Row: F4, `docs/roadmap.md#f4-multi-arm-missing-outcome-dr-tmle`. Today it is a future-investigation
row. X18 (part (d), verdict "qualifies, high") moves it into the main grid at priority 1.3 with a
contract. This PR delivers it and deletes the row.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f4` (branch `agent/beta-f4`, at
origin/main `6a55f038`). Venv: `<worktree>/.venv/Scripts/python.exe` (checked: `cleverly.__file__`
is under the worktree).

Merge first, in this order: RM36, X20, X18. Start with `git merge origin/main` after all three
land. Then re-read every file listed in Section 2 for drift. X18 rewrites the refusal texts in the
same `_check_drtmle` block that this PR edits (Section 6, R1).

Local source copies made by the planning pass (plans dir, never commit):
`_f4_diaz2017.pdf` (arXiv 1704.01538v1, the author manuscript that `docs/references.md` cites) and
`_f4_diaz2017.txt` (`pdftotext -layout`). They were read first-hand. Page numbers below are the
manuscript's printed page numbers. R `drtmle` 1.1.2 sources: `_x18_drtmle.R`, `_x18_estimate.R`,
`_x18_fluctuate.R`.

---

## 1. Scope and contract

### 1.1 What ships

`DRTMLE(guard=("Q", "g"), cross_fit=False)` with `delta=` at **K >= 3 arms**, when the treatment
is randomized: `randomized=True`, or known `treatment_probabilities=`. It reports every arm mean
`ey[a]` and every reference contrast `ate[a vs ref]`. On a binary outcome it also reports `rr[...]`
and `or[...]`: both are registered with `group="mean"` (`targets/builtin.py`, the `rr` and `or`
entries), so `MEAN_GROUP_ESTIMANDS` admits them (verified, finding 20; re-check after the merge).
It reports the joint covariance and the default simultaneous band. At **K = 2** the shipped binary
estimator runs unchanged and is pinned (Section 3.2).

### 1.2 Contract (five-part order, as X18 finding 16 requires)

1. **Base result.** Díaz and van der Laan (2017), *Statistics in Medicine* 36:3807-3819, arXiv
   v1 author manuscript. Theorem 2, page 20, assumes Condition 2 (Donsker, page 13) and
   Condition 3 (strengthened doubly robust consistency, page 15) for the targeted collection.
   It concludes `n^(1/2)(psi_dtmle - psi_0) -> N(0, Var D_dr)` with
   `D_dr = D_{eta1,psi0} - D_Y - D_M - D_A` (Theorem 1, page 16). The result is **scalar**: one
   arm indicator `A` and the target `E(Y_1)`. Section 2.1, page 6, says: "let A denote a binary
   treatment arm indicator (e.g., in our application we have four such indicators)". The
   application (Section 2.3, Figure 1, pages 8-10) estimates four arm means one indicator at a
   time. The algorithm is Steps 1-5, pages 18-20. Step 3 (page 19) fits `epsilon_A` by "a
   logistic regression model of A on Z_A with no intercept and an offset term equal to logit
   g_A(W) using all observations", with `Z_A = e/g_A` (Step 2). It tilts `g_M` "among
   observations with A = 1", and `m` "among observations with (A, M) = (1, 1)".
2. **Steps, each with its argument.**
   - *Indicator reduction (per arm).* For arm `a`, set `A_a = 1{A = a}` and apply Theorem 2 to
     `(W, A_a, Delta, Delta Y)`. The mechanisms are that arm's own `g_A(a | W) = P(A = a | W)` and
     `g_Delta(a, W) = P(Delta = 1 | A = a, W)`. The five reductions are those of equation (6),
     page 15, at arm `a`.
     - **K >= 3.** Step 3 for the indicator is one binary logistic tilt of the column
       `P(A = a | W)`, with covariate `+e_a / g_a`, on all rows. The shipped complete-data
       multi-arm path uses the same one-vs-rest tilt (`src/cleverly/fluctuation/mechanism.py:563`,
       `solve_armwise_bounded_mechanism`), and so does R `drtmle` (`R/fluctuate.R`). No arm's
       tilt reads another arm's column, so no single multinomial must stay compatible with every
       tilt. The tilted columns are not renormalized. They are nuisance denominators, not an
       intervention (`mechanism.py:275-279`).
     - **K = 2.** The shipped route solves both arms' equation (13) through **one shared
       two-parameter tilt** of `g_1`. Its covariates are `[-e_0/g_0, +e_1/g_1]`
       (`targeting.py:2133-2140`), and it reads `g_0 = 1 - g_1`. So arm 0's tilt carries arm 1's
       covariate. This is a different path to the same two solved score equations
       `P_n[e_a/g_a (1{A=a} - g_a)] = 0`. Theorem 2's proof uses only the solved equations and
       Conditions 2-3, so the result stands (X18 decision 4).
     - *Identification* for each indicator follows from Assumptions 1-4, pages 6-7. They are
       consistency; `A independent of Y_1 given W` (holds by randomization, including
       W-stratified randomization); MAR `Delta independent of Y_a given (A, W)`; and positivity
       `g_A(a | W) g_Delta(a, W) > 0`. Assumption 1 is printed for two arms
       ("Y = M{A Y1 + (1 - A) Y0}"). The arm mean uses only the `A = a` branch, as
       `docs/references.md` (stacked arm-indexed audit) already records.
   - *Fixed-dimension stack.* The K per-arm estimators are asymptotically linear on the same rows.
     Stack them by Cramér-Wold. The joint covariance is `P_0[D_a D_b]`, estimated by
     `P_n[D_a D_b]` of the stacked rowwise corrected curves. Shared rows make the off-diagonal
     nonzero. They do not threaten the expansion. **At K >= 3 the stacked expansion holds because
     no fluctuation parameter is shared across arms.** Four places carry that:
     - the outcome fluctuation builds a zero block for every other arm
       (`src/cleverly/fluctuation/reduced.py:84-91`);
     - the observation tilt is per arm (`targeting.py` `_solve_missing_observation_mechanism`);
     - the reductions are per arm (`src/cleverly/estimators/reduced.py:332-397`);
     - the treatment tilt is per arm (this PR).

     Theorem 2's proof uses only the solved score equations and Conditions 2-3 for the arm's own
     collection. So each arm's expansion holds inside the joint loop. K = 2 shares one tilt
     (above), and both arms' equations are still solved.
   - *Linearity* for `ate[a vs ref]`. *Delta method* for `rr` and `or` on the log scale, with the
     shipped `targets/builtin.py` forms.
   - *Simultaneous band.* The shipped Rademacher multiplier band over the centered stacked curves.
     The step is the same standard consequence of the joint expansion that the stacked arm-indexed
     audit records (`docs/references.md`, the paragraph after the K-arm locator table).
3. **Objection search.**
   - Page 26 says that removing Condition 2 by cross-validation "would follow from trivial
     extensions of the work of Zheng and van der Laan (2011)". That is about cross-fitting, not
     arms, and the cross-fit refusal stays.
   - Page 25 rejects a referee's composite `T = AM` reduction as "unsatisfactory because it
     ignores intrinsic properties of the variables A and M". The armwise form keeps `g_A` and
     `g_Delta` separate, so the objection does not apply to the shipped construction. **The R
     comparator is that composite construction** (finding 5). `fluctuateG` uses
     `thisA <- as.numeric(A == a & DeltaA == 1 & DeltaY == 1)` (`_x18_fluctuate.R` line 98).
     `estimateQrn` regresses `Y - Qn` on the joint `gn` among `Aeqa & DeltaY == 1`
     (`_x18_estimate.R` lines 1117-1126). Section 3.3 states what the pairing can show.
   - No source records the per-arm indicator reduction or the stack as open or defective.

   **Verdict: qualifies** (X18 (d)).
4. **Inherited conditions** (each stated in the contract text):
   - Assumptions 1-4 for every arm, with positivity `g_A(a|W) g_Delta(a,W) > 0` for every `a`;
   - randomization by design: `randomized=True` or known `treatment_probabilities=`. Known
     probabilities may depend on `W` (stratified randomization), because Assumption 2 is
     conditional on `W` (orchestrator decision on R3);
   - Condition 2 (Donsker) for each arm's primary and reduced nuisances, hence `cross_fit=False`;
   - Condition 3 for each arm: `||m_a - m_a1||` and `||g_a - g_a1||` (with `g = g_A g_Delta`) are
     `o_P(n^-1/4)`, and either the outcome limit or the mechanism limit is correct for that arm;
   - the solved score equations of every arm (`D*`, `D_Y`, `D_Delta`, `D_A`) are `o_P(n^-1/2)`.
     The loop's stopping rule and final dual bar take the maximum over arms. That is stricter
     than Theorem 2's per-arm requirement, so the per-arm condition holds a fortiori;
   - both guards, pooled reductions, no weights, no evaluation companion, `repeats=1`.
5. **Acceptance.** The exact-law checks, nonzero witnesses and mutation controls of Section 3.1,
   the K = 2 pin of Section 3.2, and the registered study of Section 3.4 with its comparator
   pairing against R `drtmle` 1.1.2 at the both-correct limit.

### 1.3 Definition of done

| DoD item (`docs/roadmap.md` "Definition of done") | applies? | how this PR meets it |
| --- | --- | --- |
| estimand registered and covered both ways by the oracle and evidence gates in `tests/unit/test_registry.py`, with an evidence row | partly | No new `Target`. `ey`, `ate`, `rr` and `or` are registered. The evidence half applies: `docs/technical-reference/evidence.md` lines 177-189 (the randomized missing-outcome DR-TMLE paragraph) gain the K-arm instruments and what none can see (Section 4, docs) |
| every well-posed composition still refused has a pre-fit test pinning the refusal and message | yes | Section 2.5 lists each one. Every existing missing-outcome DR-TMLE refusal test is parametrized over two and three arms |
| signs, masks, guards and counterfactual blocks that can vanish at truth have a nonzero witness or mutation control | yes | Section 3.1, W1-W11. All three correction blocks vanish at correct nuisances, so each gets a witness at a drift law and a monkeypatch mutation |
| cross-module changes satisfy `docs/architecture-invariants.md` | yes | The change stays inside the estimator, targeting, reduced and influence modules that already own the binary path. No new result algebra. Check the invariants file after the merge |
| reader-facing behavior, methodology, references and evidence updated | yes | Section 4, docs block |
| every relevant check run locally; CI green | yes | Section 4, checks block |

---

## 2. Design

### 2.1 Code inventory (line numbers at `6a55f038`; re-read after the merge)

The armwise machinery is mostly in place. `fit_missing_outcome_reduced`,
`missing_outcome_outcome_submodel`, `_solve_missing_observation_mechanism`,
`_missing_observation_score`, `MissingOutcomeReducedSet` and `_propensity_from` already loop over
`nuisance.arms`. The review's grep (finding 7) confirms that the list below is complete for the
missing-outcome path. The other `len(arms) == 2` hits are complete-data or generic code that
already branches on K.

**Branch rule (finding 13).** Every edited function branches on `len(arms) == 2` **first** and
leaves the existing body untouched inside that branch. Do not refactor shared arithmetic out of
the K = 2 body, because a changed operation order changes the floats.

| file | lines | today | change |
| --- | --- | --- | --- |
| `src/cleverly/estimators/drtmle.py` | 1160-1165 | `n_arms != 2` refusal | delete. The randomized check that follows now applies at every K |
| `src/cleverly/estimators/drtmle.py` | 840-880 `_known_treatment_probabilities` | accepts `(n,)`, `(n, 2)` and a mapping; the `ndim == 1` branch stacks `[1 - v, v]` before the shape check (862-866) | accept `(n, K)` in level order and a K-key mapping. In the `ndim == 1` branch, raise the `(n,)` message of 2.5 when `len(levels) != 2`, **before** stacking (finding 9). The K = 2 float operations stay byte-identical. The row-sum check stays |
| `src/cleverly/estimators/reduced.py` | 318-319 | `len(nuisance.arms) != 2` raises | delete the guard. The loop is already armwise |
| `src/cleverly/estimators/targeting.py` | 1907-1908 | `len(arms) != 2` raises | delete |
| `src/cleverly/estimators/targeting.py` | 1912 | `targeted_g = nuisance.propensity.arm(arms[1])` | K = 2: unchanged. K >= 3: `np.asarray(nuisance.propensity.values)` `(n, K)` |
| `src/cleverly/estimators/targeting.py` | 1959-1968, 1996-1997 | `solve_bounded_mechanism` and `mechanism_score` with the binary response | K = 2: unchanged. K >= 3: `solve_armwise_bounded_mechanism(data.treatment, targeted_g, z_a, weights, arms, bounds=..., tol=...)` and `armwise_mechanism_score(...)`. Mirror the complete-data helpers at 1175-1210. Put the branch in one helper, so that the loop and the closing re-evaluation take the same route |
| `src/cleverly/estimators/targeting.py` | 2133-2140 `_missing_treatment_covariate` | `[-e0/g0, e1/g1]` (the complement orientation of one tilt of `g_1`) | K = 2: unchanged. K >= 3: column `j` is `+e_j / g_j`. The docstring states why the signs differ: at K = 2 one tilt of `g_1` carries both arms, and arm 0's score is `-(e0/g0)(A - g1) = (e0/g0)(1{A=0} - g0)` |
| `src/cleverly/estimators/targeting.py` | 2119-2130 `_missing_outcome_state`, 2538-2544 `_propensity_from` | `(n, K)` passes to `Propensity(..., simplex=True)` | no code change. Add a comment at `_missing_outcome_state`: the K >= 3 state is off the simplex by design. That is harmless, because `Propensity.__post_init__` (`_nuisance.py:169-190`) checks row sums at two arms only, and `truncate` (`_nuisance.py:218-262`) clips column by column at K >= 3. Add a test that `Propensity` accepts an off-simplex `(n, 3)` armwise state (finding 7). If a later `__post_init__` tightens the K-arm check, that test names the break |
| `src/cleverly/inference/influence.py` | 1222-1270 `missing_outcome_correction_parts` | `raw_g.reshape(-1)` and a two-column complement | K = 2: unchanged. K >= 3: `(n, K)` input, columns bounded separately, and `clipped` reduced over arms (`any(axis=1)`), as `reduced_correction_parts` does at 1185-1193 |
| `src/cleverly/estimators/tmle.py` | 4190-4195 `reported_mechanism` | a guarded fit returns `fluctuation.mechanism.propensity` first | none; verified K-safe (finding 7) |
| `src/cleverly/validation/drtmle.py` | 708-770 | missing-outcome rows per arm and equation | none; verified (finding 7). `stored["D*_A"]` indexed by `column` works at K >= 3, because `solve_armwise_bounded_mechanism` concatenates one score per arm (`mechanism.py:626-629`). It works at K = 2, because the binary tilt has one score per covariate in arm order. `_margin` flattens `(n, K)` |
| docstrings | `drtmle.py` 117-127, 412-416, `fit` 516-545 and the `randomized` parameter; `reduced.py` 42-44; `targeting.py` 1897 | "binary randomized" wording | "randomized, any number of arms; armwise above two arms" |

`fit_nuisances`, `build_submodel` and the stacked result algebra need no change. Missing-outcome
TMLE already fits a K-arm `missingness` `(n, K)` and K-arm outcome submodels.

### 2.2 API

No new keyword. The surface widens:

| call | K = 2 | K >= 3 |
| --- | --- | --- |
| `DRTMLE(randomized=True).fit(..., delta=)` | unchanged | the treatment learner fits the categorical mechanism, and each column is tilted alone |
| `fit(..., treatment_probabilities={level: column, ...})` | unchanged | every level named; the columns sum to one per row |
| `fit(..., treatment_probabilities=array (n, K))` | `(n, 2)` unchanged | new, in level order |
| `fit(..., treatment_probabilities=array (n,))` | unchanged | refused, `ValueError` (2.5), before any stacking |
| `guard=()` with K-arm known probabilities | plain TMLE, unchanged | now accepted, because the shape check widens. It is the ordinary TMLE at the design mechanism, bit for bit. Add a test |
| `DRTMLEMethod(randomized=..., treatment_probabilities=...)` through `CausalStudy` | unchanged | flows through `study.py:2818` unchanged; no study-level `n_arms` check exists (finding 11). Add one study-route test |

Estimand names follow the multi-arm convention: `ey[low]`, `ate[low vs high]`, `rr[...]` and
`or[...]`. Codes are sorted, so `high` is code 0 and the reference.

### 2.3 Influence curves

Per arm `a` (unchanged formulas, `influence.py:1259-1264`, `theorem.md` lines 96-120):

```text
D_A[a]     = e_a/g_a · (1{A=a} - g_a)
D_Delta[a] = 1{A=a} e_a/(g_a g_Delta,a) · (Delta - g_Delta,a)
D_Y[a]     = 1{A=a} Delta · (r_A,a/(gamma_A,a gamma_Delta,a) + r_Delta,a/gamma_Delta,a) · (Y - Qbar*_a)
D_dr[a]    = D*[a] - D_A[a] - D_Delta[a] - D_Y[a]
```

At K >= 3, `g_a` is the a-th column of the armwise-tilted, separately bounded mechanism. Contrast
curves come from the shared result algebra: `D_ate = D_dr[a] - D_dr[ref]` rowwise, and the log
`rr` and `or` forms. The reported covariance reads the stacked rowwise curves.

### 2.4 Joint covariance and bands

No new code. The default `simultaneous=True` band (`tmle.py:1514-1526`,
`inference/multiplier.py:396`) runs over every reported estimate. On a binary outcome at K = 3 that
is nine names. The `rr` and `or` band columns read the log-scale curves (verify after X20 reworks
`delta.py`, finding 19). The inference status is `influence_curve`, and no new status is needed. A
test pins the status, and that `ci`, `pvalue`, `std_error` and `result.simultaneous` exist on a
K-arm fit. RM36's `default-simultaneous-bands` study measures only the binary
`missing_outcome_drtmle` band. This PR's `simultaneous_coverage` cells are the only evidence for
the K-arm band, and the method-evidence page says so (finding 27).

### 2.5 What stays refused (pre-fit, by name)

Take the exact texts from main after X18 merges, because X18 rewrites some of them. Pin each one at
K = 2 and at K = 3.

| composition | type | message (current text; X18 may reword the first) |
| --- | --- | --- |
| K-arm `delta=` with observational treatment (no `randomized`, no probabilities) | `CapabilityError` | "DRTMLE with delta= is supported only for a randomized trial. Pass randomized=True ..." (X18 points it at X23) |
| partial guard | `CapabilityError` | "missing-outcome DRTMLE requires guard=('Q', 'g'): ..." |
| `reduction="bivariate"` | `CapabilityError` | "reduction='bivariate' is the complete-outcome construction. ..." |
| `cross_fit=True`, at every guard | `CapabilityError` | "the published missing-outcome DR-TMLE theorem uses Donsker conditions ..." |
| `weights=` | `CapabilityError` | "missing-outcome DRTMLE is not certified for a weight-tilted target law; ..." |
| `evaluation=`, nested reductions | `CapabilityError` | "missing-outcome DRTMLE supports the published pooled construction only; ..." |
| `treatment_probabilities=` with `n_bootstrap=` | `CapabilityError` | unchanged |
| `treatment_probabilities=` without `delta=` | `CapabilityError` | unchanged |
| missing treatment value | `DataError` | unchanged (X23 owns it) |
| simulated confounding on a missing-outcome fit | unavailable | unchanged (`_MISSING_OUTCOME_REFUSAL`) |

New `ValueError` texts in `_known_treatment_probabilities` at K >= 3:

- `(n,)` vector, raised before the stack:
  `f"treatment_probabilities as an (n,) vector is P({name} = {levels[1]!r} | W) and describes two arms only; {name} has {K} levels {levels}. Pass an (n, {K}) array in that level order, or a mapping keyed by every level."`
- wrong shape:
  `f"treatment_probabilities must be (n, {K}) in the level order {levels}, or a mapping keyed by those levels; got {shape}"`.
  At K = 2 the current text stays word for word, so the binary tests stay unchanged.

The refusal row `"DRTMLE missing outcomes, three arms"` in
`tests/unit/test_refusals_before_the_nuisance_fit.py:521-524` is deleted. Add
`"DRTMLE missing outcomes, three arms, observational"`. It pins the randomized message on
`_three_arms()` without `randomized=True`.

---

## 3. Evidence

### 3.1 Exact-law checks, nonzero witnesses, mutation controls

**The exact law (finding 14).** The new module `tests/discrete_law_mar_multi.py` is the three-arm
sibling of `tests/discrete_law_mar.py`. It has **three `W` levels**, three arms and a binary `Y`.
A binary `W` would saturate the per-arm outcome tilt. That tilt has two parameters
(`epsilon_Y,1` on `1{A=a}Delta/(g_a pi_a)` and `epsilon_Y,2` on `W_2`). With two `W` cells per arm
its maximum-likelihood solution is the cell mean of `Y` in each `(a, w)` cell. On an exact frame
that is the true `Q`, so every reduction vanishes and the both-wrong control cannot fail. The test
module docstring records this reason. The binary sibling uses three `W` levels for the same reason
(`P_W = [0.5, 0.3, 0.2]`, line 56).

Tables: quarters and eighths. Every column pair is distinct on every row, and every arm takes three
distinct `Q` and `PI` values across `W`, so a column swap is visible.

```text
P_W = [1/2, 1/4, 1/4]
G   = [[4/8, 3/8, 1/8], [2/8, 1/8, 5/8], [1/8, 4/8, 3/8]]      # known W-stratified randomization
PI  = [[2/4, 3/4, 1/4], [1/4, 2/4, 3/4], [3/4, 1/4, 2/4]]      # P(Delta=1 | A, W)
Q   = [[1/4, 2/4, 3/4], [3/4, 1/4, 2/4], [2/4, 3/4, 1/4]]      # P(Y=1 | A, Delta=1, W)
WRONG_PI = [[3/4, 1/4, 2/4], [2/4, 3/4, 1/4], [1/4, 2/4, 3/4]] # observation drift
WRONG_Q  = 1 - Q                                               # outcome drift
smallest cell = (1/4)(1/8)(1/4)(1/4) = 1/512, so N = 1024 (each cell count >= 2)
```

The module asserts at import that every `N * P(w, a, delta, y)` cell is an integer. It also
asserts the precondition of W4: under both-wrong, the fitted tilt coefficients are nonzero.
`min g*pi = 1/32` sits above `g_bounds[0] * nuisance_bound`, so no bound binds.

The module provides `functional`, a complex-step `gateaux` and `eif`, and `frame()`, which realizes
the law exactly. **Oracle learners (finding 16).** `tests/conftest.py`'s `OracleOutcome`,
`OracleMissingness` and `OracleTreatment` are two-arm. The module therefore exposes the law as a
`tests.studies.mar_arm_indexed_laws.Law` instance (`key="x3"`, labels `THREE_ARM_LABELS`,
`continuous=False`). It reuses `LawOutcome`, `LawTreatment` and `LawResponse`
(`mar_arm_indexed_laws.py:398-470`), which read only the `Law` tables, not `key`. Misspecified
tables go in through their `mu=` and `pi=` arguments. Known probabilities pass by mapping.
Reductions use `LinearRegression` and `LogisticRegression(C=1e6)`, as in the binary study.

The new test module `tests/unit/test_drtmle_missing_multi_arm.py`:

| id | check | kind |
| --- | --- | --- |
| W1 | Oracle nuisances on the exact frame. Each `ey[a]` equals the law's truth to `1e-12`. Each reported per-arm and contrast curve equals the law's EIF rowwise (Gateaux). The five reductions vanish | exact law (blind to the corrections, so W2-W10 follow) |
| W2 | **Outcome drift** (`Q -> 1 - Q`, oracle `g` and `pi`). Each `ey[a]` equals the truth to the score tolerance. `max|D_A[a]|` and `max|D_Delta[a]|` exceed 0.05 for every arm. `correction_check` holds stored == reported for every arm and equation. Docstring argument (finding 15): with `g pi` correct, the solved equation `P_n[1{A=a}Delta/(g_a pi_a)(Y - Q*_a)] = 0` reduces on the exact frame to `sum_w P_W(w)(Q_a(w) - Q*_a(w)) = 0`, so the plug-in equals the truth whatever the shape of `Q*` | nonzero witness for `D_A` and `D_Delta` |
| W3 | **Observation drift** (oracle `Q`, `WRONG_PI`). `max|D_Y[a]|` exceeds 0.05 for every arm, the identity holds, and the estimate equals the truth. Docstring argument: with `Q` correct, every residual has mean zero in each `(a, w, Delta=1)` cell, so `epsilon = 0` solves every outcome equation | nonzero witness for `D_Y` |
| W4 | **Both wrong.** At least one `ey[a]` misses the truth by more than 0.01, and the tilt coefficients are nonzero (the three-`W` law makes this possible) | control: W2 and W3 can fail |
| W5 | **Arm-mechanism swap.** Under W2, monkeypatch `_missing_treatment_covariate` to read `np.roll(g, 1, axis=1)` and `np.roll(e, 1, axis=1)`. `correction_check` must fail (stored `D*_A` differs from reported by more than 1e-4) on at least two arms | mutation control |
| W5b | **Response swap** (finding 18). Under W2, monkeypatch `solve_armwise_bounded_mechanism` so that column `j` uses the response `(a == arms[(j + 1) % K])`. The covariate and mechanism columns still match each other, so the per-column checks cannot see this. The `D*_A` identity must fail on at least two arms | mutation control |
| W6 | **Sign mutation.** Negate one column of the K-arm covariate. That arm's identity fails | mutation control |
| W7 | **Observation and outcome-drift column swaps.** Roll the arm columns of `g_Delta` in `missing_outcome_correction_parts`, and of `r_Delta` in `missing_outcome_outcome_submodel`. W3's identity and estimate fail | mutation control |
| W8 | **Formula witness** at K = 3 on synthetic `(4, 3)` arrays (extend `test_treatment_correction_has_a_nonzero_independent_witness`). `d_a`, `d_m` and `d_y` per arm equal an independent numpy computation, and `d_g == d_a + d_m` | exact algebra |
| W9 | **Independent one-indicator reference, K >= 3 only** (findings 4, 17). For each arm `a`, a test-local implementation of Steps 1-5 (pages 18-20) on `(W, 1{A=a}, Delta, Delta Y)`, with the same reduction learners and a tight tolerance, gives `ey[a]` and its curve. Run it under W2's outcome drift and under W3's observation drift, never at the oracle. Assert as preconditions that the treatment, observation and `W_2` tilt coefficients are nonzero. Then the K-arm fit agrees with the reference within a tolerance measured in this live setting and pinned, with the measured gap in a comment. This is the evidence that the K-arm stack is the stack of per-arm Theorem 2 estimators. It makes no claim at K = 2 | independent oracle for the stack |
| W10 | Covariance. `cov(ey[a], ey[b])` equals `P_n[D_a D_b]/n` of the returned curves. The `ate` variance reads the covariance: a mutation that zeroes the off-diagonal moves its SE by more than 1%. `result.simultaneous` covers exactly the nine names on a binary outcome (finding 19) | witness for the joint stack |
| W11 | A K = 3 fit on a random trial (Gaussian `W`, `randomized=True`, logistic learners). All four score blocks per arm pass `score_check`. Serialization round trip. The truncation curve at the fitted bounds reproduces the fit. Positivity report rows per arm, including the derived `P(A=a, Delta=1 | W)` row. `missingness_tilt` at `gamma = 0` reproduces each `ey[a]` and `ate[...]` | integration |
| W12 | `Propensity` accepts the off-simplex armwise `(n, 3)` state (2.1, `_missing_outcome_state` row) | guard on an assumption |

All mutations are monkeypatches. No source file is edited, so the hash-verified backup rule does
not arise. Run the mutation tests one process at a time (memory rule
`never-parallelize-mutation-probing-agents`).

**Capability rows (finding 10).** Add two kinds to `tests/unit/_capability_sweep_support.py:KINDS`:
`drtmle+missing` (binary) and `drtmle+missing+multi_arm` (K = 3). Both use `randomized=True`, so a
refit re-estimates the mechanism on its own rows. Expected rows: `(*_LIVE, *_TILT, "corrections")`,
the same as the `missing` kind plus `corrections`. Missing-outcome fits answer no bound row.

*Decision on the `_TILT` rows.* `missingness_tilt` is a plug-in re-mix
(`sensitivity/missingness.py:428-475`). It reads the draw's targeted `Qbar*` and the initial
bounded observation mechanism, and it reports the fit's own `plugin_std_error` beside the tilted
point. It has no DR-TMLE-specific rule, so on a DR-TMLE fit it re-mixes the DR-targeted `Qbar*`.
That is the same documented semantics it has for every TMLE fit. It is also the shipped behavior
of binary missing-outcome DR-TMLE today, and it is not new with K. At `gamma = 0` it returns the
reported estimate, because the plug-in of `Qbar*` is the estimate. **Decision:** the rows stay
available at both K. W11 pins the `gamma = 0` identity at K = 3, and the existing binary test
covers K = 2. The tilt's interval is the MAR curve's SE centred on the tilted point. That is the
module's documented convention for all fits, and this PR does not change it. If the orchestrator
wants a DR-specific tilt, that is a new row and not part of F4.

*Per-mutation membership* (`Mutation.fails_on`, lines 844-930):

| mutation | `drtmle+missing` | `drtmle+missing+multi_arm` | reason |
| --- | --- | --- | --- |
| M0 | no | no | passthrough |
| M1 (tilt rows ignore post-RM23 rules) | no | no | no tilt rule refuses these fits, so the pre-RM23 rule set gives the same rows (like `missing`) |
| M2 (truncation predicate) | no | no | the truncation predicate admits these fits (like `drtmle`) |
| M3 (refute predicate) | no | no | arm means and ATEs; the fixed-null rule admits them (like `missing`, `drtmle`) |
| M4 (CTMLE refit) | no | no | not CTMLE |
| M5 (DRTMLE companion) | no | no | no `evaluation=` (missing-outcome fits refuse it) |
| M6 (refit preflight) | no | no | in-sample, no reconfiguration |
| M8 (benchmark) | no | no | no benchmark row |
| M9 (simulated confounding) | no | no | refused by the fit-wide missing-outcome rule, which M9 does not bypass (like `missing`) |
| M10 (omitted-variable rows) | no | no | no bound rows |

The first sweep run under each mutation confirms this table. If a mutation detects a new kind,
the gate is real. Then add the kind to `fails_on`, extend the signature to match, and record the
row here. A row that reads available and then raises is a defect to fix in this PR (R7).

**Status.** `tests/unit/test_inference_status_registry.py`: the K-arm fit reads `influence_curve`.

### 3.2 K = 2 pin with the shipped binary path (finding 12)

Measured during planning on this Windows machine: refitting `tests/studies/canonical_mar_drtmle.py`
replicates 0 and 1 (n = 2,000, about 2.3 s each) reproduces the committed
`tests/canonical/drtmle_mar/replicates.csv.gz` `estimate` and `std_error` exactly, read with
`float_precision="round_trip"`. CI runs Linux and three Python versions, and BLAS, libm and solver
paths can differ in the last ulp. So the CI pin is split in two:

- **CI-safe literal pin.** On the unmodified tree, before any edit, refit replicates 0 and 1 and
  write their `psi` and `std_error` for `ey0`, `ey1` and `ate` into
  `test_two_arm_missing_drtmle_matches_the_pre_f4_fit` as `float.hex` literals. Assert with a
  relative tolerance of `1e-12`. A comment gives the measured gap to the artifact (0 on Windows).
  If 4.6 s is too slow for the fast tier, use one replicate.
- **CI-safe structural pin.** At K = 2 the reported targeted treatment mechanism is the `(n,)`
  upper-arm vector, and `fluctuation.mechanism.epsilon` has length 2 from one tilt. The armwise
  route would return `(n, 2)`.
- **CI-safe suite.** `tests/unit/test_drtmle_missing.py` passes unedited, apart from the tests that
  move to a parametrization over K.
- **Local-only exact replay.** Assert `==` against the committed artifact, recorded as a local
  pre-commit check in `F4-progress.md` and run before the PR. It is not a CI test.

Consequence: `mar-drtmle` is **not regenerated**. The registered binary study still covers K = 2.

### 3.3 Comparator pairing with R `drtmle` 1.1.2

Feasible from the source (finding 21). With `gn` supplied, `estimateG` is skipped
(`_x18_drtmle.R` line 364, `if (is.null(gn))`). `fluctuateQ1`, `fluctuateG`, `fluctuateQ2` and
`fluctuateQ` map over `a_0` with `A == a & DeltaY == 1` masks (`_x18_fluctuate.R` lines 64, 129,
227, 341). `estimateQrn` and `estimategrn` loop over `a_0` (`_x18_estimate.R` lines 1106-1178,
1296-1320). The `trainDeltaY == 1 & trainDeltaY == 1` typo at lines 1177-1178 has no effect,
because no treatment is missing.

The new runner `tests/canonical/drtmle_mar_multi_arm/run_study.R` uses the binary MAR runner's
form with these settings:
- `a_0 = 0:2`, `DeltaY = Delta`;
- `Qn` = three oracle columns, `gn` = three joint oracle columns `g_a(W) * pi_a(W)`;
- `glm_Qr = "gn"`, `glm_gr = "Qn"`, `guard = c("Q","g")`;
- `cvFolds = 1`, `maxIter = 100`, `tolIC = 1e-8`, `tolg = 0.01`.

Do **not** copy the complete-data runner's `install_folds` patch, which is unneeded at
`cvFolds = 1`. The runner reuses `multi_arm_rows_from_moments` from
`tests/canonical/multi_arm_helpers.R` for `ey`, `ate`, `rr` and `or`. That helper takes
`labels[[1]]` as the reference (`multi_arm_helpers.R` line 8), so pass the labels in **code**
order, `c("high", "low", "mid")` (`THREE_ARM_CODES`). The image is the existing
`cleverly-drtmle-reference:538a3a2`, so no new container is needed. The new runner adds one gated
R-runner hash.

**Boundary**, stated on the page with the page-25 locator (finding 5). R `drtmle` fluctuates one
joint treatment-response mechanism with the composite response `A == a & DeltaY == 1`. That is the
Benkeser composite construction which Díaz and van der Laan's page 25 rejects for this problem.
Both estimators are consistent and efficient in the both-correct limit, and that limit is all the
pairing tests. The pairing is evidence of the shared limit, not of `cleverly`'s five-reduction
construction. The property cells test that construction. Copy the binary page's wording and add
the locator.

**Declared fallback:** if the smoke run shows that `drtmle` 1.1.2 errors at three arms with
`DeltaY`, the study becomes unpaired (`reference=None`), and the page records the error text.
Decide this before the declaration commit.

### 3.4 Registered study

| field | value |
| --- | --- |
| slug | `multi-arm-mar-drtmle` |
| name | "randomized multi-arm missing-outcome DR-TMLE" |
| modules | `tests/studies/canonical_multi_arm_mar_drtmle.py` (record, primary), `tests/studies/multi_arm_mar_drtmle_properties.py`, `tests/studies/mar_arm_indexed_laws.py`, `tests/discrete_law_multi.py`, `tests/discrete_law_mar.py`, `tests/studies/evidence/simultaneous.py` (RM36), and the `tests/studies/evidence/*` modules imported, as in `canonical_mar_drtmle.py`'s list. The record does **not** import `tests/studies/missing_outcome_study_helpers.py` (its helpers are two-arm), so that module is not listed (finding 23). `tests/unit/test_study_provenance.py` checks completeness, so run it after writing the list. Add a `"multi-arm-mar-drtmle"` row with `tests/conftest.py` only if that file is imported |
| artifacts | `tests/canonical/drtmle_mar_multi_arm/` (`regenerate.py`, `run_study.R`, README, CSVs, manifest). `regenerate.py` mirrors `drtmle_mar/regenerate.py` with `extra_files=("study_harness.R", "multi_arm_helpers.R")` |
| document | `docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md`, added to the `method-evidence/index.md` toctree and to `validation-grid.md` |
| implementation / reference | `cleverly-multi-arm-mar-drtmle` / `drtmle-r-multi-arm-mar` (`descriptions.py` entries) |
| seed / resampling seed | 20261010 / 20261011 (check that both are unused with `git grep`) |
| policy | `reporting`, declared now (Section 3.5) |
| configuration | `cross_fit=False`, `guard=("Q","g")`, `reduction="univariate"` (`fitted_reduction="missing_outcome"`), `g_bounds=(0.01, 0.99)`, `nuisance_bound=0.01`, `max_outer=100`, `max_iter=100`, `tol=1e-10`, `random_state=0`, known probabilities by mapping, default band (`n_multiplier=1000`, rademacher) |

**DGP and truth.** Law L3 of `tests/studies/mar_arm_indexed_laws.py`, reused unchanged:
- `multi.P_W` and `multi.G`, the W-stratified randomization read as known design probabilities
  (minimum 0.2; orchestrator decision on R3);
- `PI_THREE`, `multi.Q` and a binary `Y`;
- labels `low/mid/high`, with codes in the order `high`, `low`, `mid`, and reference `high`.

Use `dataclasses.replace(LAWS["l3"], scenario="three_arm_mar_randomized")`. The key stays `"l3"`,
so `ESTIMANDS["l3"]`, `truths`, `influence_covariance`, `efficiency_sd`,
`pointwise_joint_coverage`, `sample`, `LawOutcome`, `LawTreatment`, `LawResponse` and
`wrong_tables` serve unchanged. The minimum of `g * pi` is 0.1125.

Truths (computed during planning):

| estimand | truth | estimand | truth |
| --- | ---: | --- | ---: |
| `ey[high]` | 0.685 | `rr[low vs high]` | 0.5547 |
| `ey[low]` | 0.38 | `rr[mid vs high]` | 0.7883 |
| `ey[mid]` | 0.54 | `or[low vs high]` | 0.2819 |
| `ate[low vs high]` | -0.305 | `or[mid vs high]` | 0.5398 |
| `ate[mid vs high]` | -0.145 | | |

The EIF SD is 1.08 to 1.20 for the means and 1.62 to 1.69 for the ATEs. The asymptotic pointwise
joint coverage of the nine 95% intervals is `p0 = 0.822`.

Null law for size: L3 with `mu[:, mid] := mu[:, high]`. This is a sharp null for
`ate[mid vs high]` (truth 0; `rr` is 1).

**Cells.** n = 2,000 unless stated. The `cleverly` fits use oracle primaries and the GLM
reductions.

| family / cell | nuisances | target | R | role and pass rule |
| --- | --- | --- | ---: | --- |
| primary `three_arm_mar_randomized` | both correct | the 9 estimands | 800 | pointwise truth gates (shared); paired equivalence with R `drtmle` (shared `Margins()`) |
| `corrected_mar_inference/{both_correct, outcome_drift, observation_drift}` | drift: L3 `wrong_tables`, `mu -> 1 - mu` or `PI -> WRONG_PI_THREE` | `ate[low vs high]` and `ate[mid vs high]` (cells suffixed `__ate_low`, `__ate_mid`) | 800 | positive: `robustness_verdicts`, 99% coverage lower bound >= 0.90, `se_ratio` in (0.80, 1.20) |
| `corrected_mar_inference/both_wrong__ate_low`, `__ate_mid` | both drifts | same | 800 | control: the bias must be resolved away from zero, and the 99% interval of `|bias|` must clear a **declared floor**. Measure the both-wrong bias in the smoke run and declare the floor as half of it in the declaration commit, so that control power is stated, not inferred (finding 22) |
| `root_n_and_efficiency/n_500, n_2000, n_8000` | both correct | `ate[low vs high]` | 1,200 | shared ladder; `n_500` is the control rung; efficiency band (0.90, 1.10) of the EIF SD |
| `root_n_rate/empirical_sd, reported_se` | | | | shared rate rows |
| `interval_calibration/ate__correctly_specified`, `__shrunken_se_control`, `__noise_control` | both correct | `ate[low vs high]` | 2,400 | `calibration_verdicts` and `calibration_controls` (shrunken factor 0.70) |
| `simultaneous_coverage/arms__simultaneous_band` | both correct; **the same fits as calibration**, which request all 9 estimands with the default band | all 9 | 2,400 | RM36 rule: the 99% joint-coverage interval lies inside [0.92, 0.98] |
| `simultaneous_coverage/arms__pointwise_joint_control` | the same fits | all 9 | 2,400 | control: the 99% upper endpoint of joint pointwise coverage is below 0.95 (p0 = 0.822, so control power is about 1) |
| `type_i_error/sharp_null` | null law, both correct | `ate[mid vs high]` | 1,200 | shared: rejection 99% upper bound <= 0.10, and coverage lower bound >= 0.90 |
| `power/ate_mid` | L3, both correct | `ate[mid vs high]` (z = 4.0 at n = 2,000, so power is about 0.98) | 1,200 | shared: rejection 99% lower bound >= 0.80 |
| `correction_necessity/five_reduction_cycle__closed_score`, `__initial_score_control` | outcome drift | **the maximum absolute value over all K extra-score columns** of `reduction.score` and of `reduction.score_initial` (pinned, finding 22; the binary record takes the same max over its columns) | 1,200 | as in `mar_drtmle_properties.py`: closed upper bound <= 0.01 x initial lower bound; initial lower bound >= 1e-3 |

Seeds come from `stream_seed(STUDY, "property_sample", family, cell, r)`. The band cells use
RM36's `joint_coverage_rows` helper and its `declared_cells()` convention. Commit the design
numbers (p0, the oracle band critical value and the control power) in RM36's design test, computed
from the exact `influence_covariance(law)`.

**Monte Carlo error.**

| R | SE at 0.95 | 99% half-width | consequence |
| ---: | ---: | ---: | --- |
| 800 | 0.0077 | 0.020 | lowest true coverage expected to pass is about 0.92 (floor 0.90) |
| 1,200 | 0.0063 | 0.016 | a size test with a rejection rate up to about 0.08 passes 0.10 |
| 2,400 | 0.0044 | 0.011 | the calibration band passes for true coverage of about 0.933 to 0.967 |

**Budget (declare before the run).** Measured during planning: a binary MAR DR-TMLE fit at
n = 2,000 takes about 2.3 s on one thread. It runs to the 100-round cap and passes the final dual
bar. Planning estimate at K = 3: 3.5 s at n = 2,000, 1 s at n = 500, and 13 s at n = 8,000.

| block | fits | CPU-h |
| --- | ---: | ---: |
| primary | 800 | 0.8 |
| corrected inference | 3,200 | 3.1 |
| rate ladder | 3,600 | 5.8 |
| calibration and band | 2,400 | 2.4 |
| size and power | 2,400 | 2.3 |
| correction necessity | 1,200 | 1.2 |
| R `drtmle` | 800 | under 0.2 |
| **total** | | **about 16 CPU-h; about 1.2 h wall on 16 cores** |

Re-measure the per-fit cost in the smoke run (`--replicates 8 --n 2000`). Then fix R in the
declaration commit. Accept up to about 2x the estimate. That is a cost tolerance, not a margin.
Do not change R, n, margins or laws after any verdict is seen.

### 3.5 Pre-declared red-cell policy

Declared in the study record and on the page before the run: `publication_policy="reporting"`.
The precedent is the complete-data multi-arm DR-TMLE study, whose base theorem is also binary.

- Every red verdict stays red at its registered budget and margin. Three remedies are refused:
  raising R, moving a margin, and re-declaring a law, learner or n after a verdict.
- A red **positive** cell in `corrected_mar_inference`, `interval_calibration`,
  `simultaneous_coverage` or `type_i_error` is treated first as a possible defect. Its binary
  sibling in `mar-drtmle` is green, so diagnose it against the K-arm code (W5-W9). A defect is
  fixed in this PR, and this study is regenerated once, last (memory rule
  `fix-study-moving-defects-dont-defer`).
- If the diagnosis finds no defect, for example a finite-sample reading on the rate ladder, add a
  red-cells ledger row and an owner row `F4-<cell>` in "Red-cell owners", with an acceptance
  sentence. Report it to the orchestrator before the merge. If the shipped K-arm interval then
  needs a plug-in status, the orchestrator decides.
- A red **control** cell (both-wrong bias floor, shrunken SE, noise, pointwise joint, initial score)
  means that the instrument cannot discriminate. Report it and do not re-declare.

---

## 4. Ordered checklist

Setup
- [ ] Wait for RM36, X20 and X18 to merge. Run `git fetch && git merge origin/main` in the
      worktree. Re-verify that `cleverly.__file__` is under the worktree.
- [ ] Re-read the post-merge `docs/roadmap.md` F4 contract (X18's text) and reconcile this plan
      with it. Record any difference in `F4-progress.md`.
- [ ] Re-read the `drtmle.py` refusal block, the `scope-and-refusals.md` and
      `supported-estimands.md` rows, the `natural-extension-verdicts.md` page, RM36's
      `tests/studies/evidence/simultaneous.py` API and X20's `delta.py`. Confirm again that `rr` and
      `or` are in `MEAN_GROUP_ESTIMANDS` and that `resolve_estimands` returns the nine K = 3 names
      on a binary outcome for `DRTMLE`.
- [ ] Baseline on the unmodified tree:
  - [ ] run `tests/unit/test_drtmle_missing.py`;
  - [ ] refit `mar-drtmle` replicates 0 and 1 and write the `float.hex` literals for the K = 2
        pin (3.2);
  - [ ] run the local-only `==` replay against the artifact, and record the result in
        `F4-progress.md`.

Code (Section 2.1, under the branch rule)
- [ ] `_known_treatment_probabilities`: the `(n, K)` array and the K-key mapping; the `(n,)`
      refusal before the stack; the messages of 2.5.
- [ ] Remove the `n_arms != 2` refusal and the two internal guards.
- [ ] `targeting.py`: the K-arm initial `targeted_g`, the armwise solve-and-score helper, the
      `_missing_treatment_covariate` K branch, and the off-simplex comment at
      `_missing_outcome_state`.
- [ ] `influence.py`: the `missing_outcome_correction_parts` K branch.
- [ ] Confirm that the positivity report and the truncation curve read `(n, K)`.
- [ ] Docstrings (the last row of 2.1), in the numpydoc `name : type` form.

Tests
- [ ] `tests/discrete_law_mar_multi.py`: the three-`W` exact law, the integer-cell assertion, the
      `Law` instance and its oracle checks.
- [ ] `tests/unit/test_drtmle_missing_multi_arm.py`: W1-W12. Run the mutation tests serially.
- [ ] The K = 2 literal pin and the structural pin (3.2).
- [ ] Parametrize the binary refusal tests in `test_drtmle_missing.py` over K = 2 and K = 3.
      Replace the three-arm row in `test_refusals_before_the_nuisance_fit.py` (2.5). Add the `(n,)`
      and shape refusals at K = 3.
- [ ] The capability sweep kinds and their mutation-membership table (3.1). Run the sweep under
      M0-M10 and reconcile the table with the result.
- [ ] The inference-status registry test, and the study-route test (`CausalStudy` with
      `DRTMLEMethod(randomized=True)` on three arms).
- [ ] After X18 merges, grep `#f4-` in `tests/`. `tests/unit/test_documentation_links.py` holds no
      `#f4-` literal today (finding 25).

Study (Section 3.4)
- [ ] Write the record, the properties module, the R runner (code-order labels, no
      `install_folds`), `regenerate.py` and the README. Add the `registry.py` entry and the
      `descriptions.py` entries (scenario, implementation, reference, cells). Add the provenance
      row in `test_study_provenance.py` if one is needed. Put the design numbers in RM36's design
      test.
- [ ] Smoke run to scratch (`--replicates 8 --n 2000 --skip-properties --allow-failures`), then a
      property smoke with a tiny R. Measure the cost and the both-wrong bias. Confirm that the R
      runner works at K = 3, or take the fallback.
- [ ] **Declaration commit**: R, n, seeds, the policy, the budget and the both-wrong floor, with no
      verdict seen.
- [ ] After every code and test edit settles, make one declared full run (`--jobs 16`, every
      thread variable = 1, a clean tree, nothing else running on the machine). Copy the artifacts
      in, written as LF.

Docs (STE; tables for parallel content)
- [ ] `dr-tmle/supported-estimands.md` line 85: "randomized trials at any number of arms". The
      "What `delta=` accepts" paragraph (lines 94-97) adds `(n, K)` and limits `(n,)` to two arms.
- [ ] `dr-tmle/theorem.md` "Randomized trials with missing outcomes": replace "updates the shared
      binary `g_A` path" with the K = 2 / K >= 3 rule (shared tilt; armwise tilts). Add the F4
      contract (base, steps, objection search, conditions, evidence), including the no-shared-parameter
      condition. Rewrite line 142 ("binary randomized treatment").
- [ ] The `dr-tmle/index.md` line 155 row; `dr-tmle/targeting.md` near line 269, if it says binary.
- [ ] `scope-and-refusals.md`: delete the "`DRTMLE` with `delta=` at more than two arms" row
      (line 403 today; X18 relabels it) and fix the paragraph after it (line 406).
- [ ] `evidence.md` lines 177-189: the K-arm instruments, the new study link, and what none can see.
      The comparator covers the both-correct limit only, and it is the page-25 composite.
- [ ] The new method-evidence page, with the boundary paragraph (3.3) and the sentence that this
      study alone measures the K-arm band (2.4). Add it to the index toctree. Add the
      `validation-grid.md` row, and update `technical-reference/index.md` if it lists the DR-TMLE
      scope.
- [ ] `docs/references.md`, Díaz and van der Laan entry: Section 2.1 p. 6 ("four such
      indicators"); Assumptions 1-4 pp. 6-7; Conditions 2-3 pp. 13 and 15; equation (6) p. 15;
      Theorem 1 p. 16; Steps 1-5 pp. 18-20 with the Step 3 quotation; Theorem 2 p. 20; the p. 25
      referee composite; p. 26 cross-fitting. `drtmle` entry: `R/fluctuate.R` line 98 and
      `R/estimate.R` lines 1117-1126 as the composite construction.
- [ ] `natural-extension-verdicts.md` (X18's page): set part (d)'s owning-row column to shipped,
      following the convention that X18 sets.
- [ ] Grep for stale wording and anchors:
      `grep -rn "binary randomized\|randomized binary\|multi-level assembly\|#f4-" docs src tests README.md`.
- [ ] Prose: run `python -m tests.prose` and review every finding. Run
      `python -m tests.prose --update`. Judge each retained finding in `tests/prose-report.md`.

Roadmap (last, on the merged version)
- [ ] Delete the F4 row of the main grid (priority 1.3 after X18) and the `### F4` section.
- [ ] Fix the cross-references. X23's dependency ("F4 (shares the multi-arm missing path and study
      helpers)") becomes "none; reuse the shipped multi-arm missing path and the F4 study helpers".
      Fix the scope-and-refusals and supported-estimands links, and any `#f4-` anchor (the grep
      above).
- [ ] Do not renumber the other rows unless the roadmap's practice after X20 and X18 does.

Checks
- [ ] `ruff format .` and `ruff check .` over the tree (Markdown examples included); mypy as
      configured.
- [ ] The fast suite: `pytest -q -n auto --dist loadgroup`.
- [ ] `nox -s docs` (`-W`).
- [ ] The local-only K = 2 artifact replay (3.2).
- [ ] Open the PR per `docs/development/pull-requests.md`. CI green.

---

## 5. Overlaps with in-flight branches

| branch | overlap | handling |
| --- | --- | --- |
| X18 | rewrites the `drtmle.py` refusal texts at 1162-1171; edits scope-and-refusals rows 403/406, the `supported-estimands.md` rows and the `references.md` drtmle entry; moves F4 into the main grid; adds the verdict page | merge it first; take its texts; this PR then deletes what X18 moved |
| RM36 | `tests/studies/evidence/simultaneous.py`, `joint_coverage_rows`, the simultaneous verdicts and the design test. Its `default-simultaneous-bands` study measures only the binary `missing_outcome_drtmle` band shape. `canonical_mar_drtmle.fit_cleverly` gains a `simultaneous` keyword | reuse its helpers and conventions; do not edit its study. The K-arm band is measured only here |
| X20 | `inference/results.py`, `delta.py` (ratio, Wald null, transforms) | K-arm results inherit them. W10 checks that the band reads the log-scale `rr`/`or` curves after X20 |

---

## 6. Risks and decisions (all resolved)

| id | risk | decision |
| --- | --- | --- |
| R1 | X18 edits the same lines of `_check_drtmle` | start only after X18 merges; keep X18's wording for the observational refusal |
| R2 | the K = 2 route is a shared two-parameter tilt, not Theorem 2's one-indicator Step 3 | keep it (X18 decision 4). The contract and `theorem.md` state both routes. The CI pin in 3.2 plus the local-only replay hold it. No switch |
| R3 | W-dependent known probabilities in the study | **accepted by the orchestrator.** Use L3's `multi.G` as a declared stratified design; Assumption 2 is conditional on `W` |
| R4 | Theorem 2 itself does not use randomization | observational K-arm `delta=` stays refused here and goes to X23 by X18's routing rule |
| R5 | R `drtmle` at three arms with `DeltaY` has not been run | the source read (3.3) says it should work. Smoke first; the declared fallback is an unpaired study with the error recorded |
| R6 | cost: binary fits run to the 100-round cap | measure in the smoke run, declare R before the run, and accept up to about 2x the estimate. Do not raise `max_outer` after seeing results. Report the `exit_reason` shares in the fit diagnostics |
| R7 | capability rows that differ at K arms | the sweep and the membership table (3.1) decide. A row that reads available and then raises is a defect to fix here. The `_TILT` rows stay available, with the documented plug-in semantics (3.1) |
| R8 | the W9 tolerance | measure it under live drift (W2, W3) with all tilts nonzero, never at the oracle. Pin it with the measured gap in a comment |
| R9 | red cells | Section 3.5 governs. Red positive cells go to diagnosis before any owner row |
| R10 | the exact law saturates the tilt | three `W` levels (3.1); a W4 precondition asserts nonzero tilts |

---

## 7. Review disposition

All 27 findings of `F4-plan-review.md` are adopted. None is rejected.

| # | severity | disposition | where |
| --- | --- | --- | --- |
| 1 | info | verified; no change | 1.2 step 2 |
| 2 | minor | adopted: the no-shared-parameter condition, the three places, and the a-fortiori stopping rule | 1.2 steps 2 and 4 |
| 3 | info | verified; no change | 1.2 step 2 |
| 4 | minor | adopted: the two routes (K = 2 shared tilt, K >= 3 armwise); W9 labelled K >= 3 | 1.2 step 2, 3.1 W9, R2, docs checklist |
| 5 | minor | adopted: the comparator is the page-25 composite; the pairing shows the shared limit only | 1.2 step 3, 3.3, docs checklist |
| 6 | info | verified; no change | 1.2 step 3 |
| 7 | info | adopted: the `_propensity_from` off-simplex comment and test (W12); `validation/drtmle.py` "none; verified" | 2.1 |
| 8 | info | verified; no change | 2.1 |
| 9 | minor | adopted: the `(n,)` refusal before the stack | 2.1, 2.5 |
| 10 | major | adopted: the per-mutation membership table; the `_TILT` decision (available, plug-in semantics, `gamma = 0` pin) | 3.1, R7 |
| 11 | info | verified; no change | 2.2 |
| 12 | major | adopted: a literal refit pin at 1e-12 relative plus the structural pin in CI; the exact artifact replay is local-only | 3.2, checklist |
| 13 | minor | adopted: the branch rule | 2.1 |
| 14 | blocker | adopted: three `W` levels, new tables, `N = 1024`, the integer-cell assertion, the saturation note, and a W4 precondition | 3.1, R10 |
| 15 | info | adopted: both exactness arguments go into the W2 and W3 docstrings | 3.1 |
| 16 | major | adopted: the exact law is exposed as a `Law`, and it reuses `LawOutcome`, `LawTreatment` and `LawResponse` | 3.1 |
| 17 | major | adopted: W9 runs under live drift, with nonzero-tilt preconditions | 3.1 W9, R8 |
| 18 | minor | adopted: W5b response-roll mutation | 3.1 |
| 19 | minor | adopted: the band covers all nine names and reads the log-scale curves | 2.4, W10 |
| 20 | minor | verified now (`rr` and `or` have `group="mean"`); re-check after the merge | 1.1, checklist |
| 21 | info | adopted: code-order labels and no `install_folds` | 3.3 |
| 22 | minor | adopted: a declared both-wrong floor from the smoke run; the necessity statistic is the max over K columns | 3.4 |
| 23 | minor | adopted: the module list excludes `missing_outcome_study_helpers.py`, which the record does not import | 3.4 |
| 24 | info | no change | 3.4, 3.5 |
| 25 | minor | adopted: the post-merge `#f4-` grep | checklist |
| 26 | info | no change | checklist |
| 27 | info | adopted: the page states that the K-arm band is measured only in this study | 2.4, 5, docs checklist |

## Orchestrator decision (2026-10-02)
- Drift cells use the coarsened tables (mu=0.5, pi=0.6) so the both-wrong control discriminates; accepted as a pre-run design choice.
