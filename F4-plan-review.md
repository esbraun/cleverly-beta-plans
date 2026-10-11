# F4 plan review (multi-arm missing-outcome DR-TMLE, armwise)

Reviewer: plan reviewer, 2026-10-02. Plan: `F4-plan.md`. Worktree read at `6a55f038`
(read-only). Source: `_f4_diaz2017.txt` (arXiv 1704.01538v1), R `drtmle` 1.1.2 sources
`_x18_drtmle.R`, `_x18_estimate.R`, `_x18_fluctuate.R`. Orchestrator decision on R3 (L3's
W-stratified known probabilities) is taken as settled and is not re-opened.

Severity: **blocker** (plan cannot deliver as written), **major** (a listed check or claim is
wrong or missing and the implementer would discover it late), **minor** (wording, locator, or
a small omission), **info** (verified, no change).

---

## A. Theory

### 1. Step 3 "using all observations" is the armwise tilt. Verified. (info)

`_f4_diaz2017.txt` lines 604-621: $\epsilon_A$ is fit by "a logistic regression model of A on
Z_A with no intercept and an offset term equal to logit g_A(W) using all observations", with
$Z_A = \hat e / \hat g_A$ (line 599). For the one-indicator problem $(W, 1\{A=a\}, \Delta,
\Delta Y)$ that is one binary tilt of the column $P(A=a\mid W)$ on every row, which is exactly
what `solve_armwise_bounded_mechanism` does per column (`src/cleverly/fluctuation/mechanism.py`
lines 568-640: `(a == arm).astype(float)` against `g[:, column]` with `h[:, column]`). Rows from
other arms enter only through $1\{A=a\} - g_a$, as in the paper. No change.

### 2. Stacked covariance across arms is correct; state the one condition it rests on. (minor)

Each arm's Theorem 2 expansion is $\hat\psi_a - \psi_{0,a} = P_n D_{dr,a} + o_P(n^{-1/2})$ on
the same i.i.d. rows, so the joint limit is multivariate normal with covariance
$P_0[D_{dr,a} D_{dr,b}]$ by Cramér–Wold. "Tilts share rows" is what makes the off-diagonal
nonzero, not what threatens it. The only coupling that could break the per-arm expansion is a
shared parameter, and there is none: the outcome fluctuation is arm-separable
(`src/cleverly/fluctuation/reduced.py` lines 84-91 build a zero block for every other arm), the
observation tilt is per arm (`targeting.py` `_solve_missing_observation_mechanism`), the
reductions are per arm (`src/cleverly/estimators/reduced.py` lines 332-397), and the treatment
tilt will be per arm (this PR).

Required change: the contract text (plan 1.2 step 2 "Fixed-dimension stack") should state the
condition explicitly: the stacked expansion holds because *no fluctuation parameter is shared
across arms*, and name the three places above. The exception is K = 2, where the shipped route
does share one tilt across both arms (finding 4). Also say that the loop's global stopping rule
(max over arms) is stricter than Theorem 2's per-arm rule, so "applies per arm" in step 4 is
satisfied a fortiori.

### 3. Identification and positivity: no gap. (info)

Assumption 2 (line 182) is $A \perp Y_1 \mid W$; for the indicator $1\{A=a\}$ it follows from
$A \perp Y_a \mid W$, which holds under randomization with $W$-dependent known probabilities
(the orchestrator's R3 decision). Assumption 4 (line 186) is $g_A g_M > 0$; the plan's per-arm
statement is the right reduction. Assumption 1 (line 180) is printed for two arms; the plan's
note that only the $A=a$ branch is used is correct.

### 4. The K = 2 route is not Theorem 2's one-indicator Step 3; say so in the contract. (minor)

`targeting.py` lines 2133-2140 tilt $g_1$ with two covariates $[-e_0/g_0, +e_1/g_1]$ and read
$g_0 = 1 - g_1$. Then $\operatorname{logit} g_0^* = \operatorname{logit} g_0 + \epsilon_0 e_0/g_0
- \epsilon_1 e_1/g_1$: arm 0's tilt carries arm 1's covariate. Both score equations
$P_n[e_a/g_a(1\{A=a\} - g_a)] = 0$ are still solved, and Theorem 2's proof uses only the solved
equations and Conditions 2-3, so the result stands (X18 decision 4, plan R2). But plan 1.2 step 2
says "Step 3 for the indicator is then exactly one binary logistic tilt of the column", which is
true at K >= 3 only.

Required change: in 1.2 step 2 and in `theorem.md`, state the two routes as: K >= 3 solves each
arm's equation (13) with its own tilt; K = 2 solves both arms' equation (13) through one shared
two-parameter tilt of $g_1$ with $g_0 = 1 - g_1$, which is a different path to the same solved
equations. W9's "stack equals per-arm Theorem 2 fits" claim is a K >= 3 claim; label it so.

### 5. Page-25 composite objection: dismissed correctly for cleverly, but the comparator *is* the composite. (minor)

Lines 901-907: the referee's $T = AM$ reduction is "unsatisfactory because it ignores intrinsic
properties of the variables A and M". cleverly keeps $g_A$ and $g_\Delta$ separate, so the
objection does not apply to the shipped construction. However R `drtmle` 1.1.2 fluctuates the
*joint* `gn` with the composite response: `_x18_fluctuate.R` line 98
`thisA <- as.numeric(A == a & DeltaA == 1 & DeltaY == 1)` in `fluctuateG`, and `estimateQrn`
regresses `Y - Qn` on the joint `gn` among `Aeqa & DeltaY == 1` (`_x18_estimate.R` lines
1117-1126). The comparator is the page-25 construction.

Required change: plan 3.3 "Boundary" and the method-evidence page must say that the R
comparator is the Benkeser composite construction the paper's page 25 rejects, that both
estimators are consistent and efficient in the both-correct limit (which is what the pairing
tests), and that the pairing is therefore evidence of the shared limit and not of the
construction. The binary page may already say part of this; copy its wording and add the
page-25 locator.

### 6. Cross-fitting stays refused; page 26 reading verified. (info)

Lines 926-930 as the plan quotes. No change.

---

## B. Code-change list

### 7. The code inventory is complete for the estimator path. Verified, with two confirmations to record. (info)

Grep of `src/cleverly` for `n_arms != 2`, `len(arms) != 2`, `len(... arms) == 2`, `arms[1]`,
"binary randomized", "multi-level assembly" finds, on the missing-outcome path: `drtmle.py`
1160-1165 (refusal), 840-880 (`_known_treatment_probabilities`), `reduced.py` 318-319,
`targeting.py` 1907-1912, 1959-1968, 1996-1997, 2133-2140, `influence.py` 1222-1270, and
`tmle.py` 4193-4195 (`reported_mechanism`, already K-safe because a guarded fit returns
`fluctuation.mechanism.propensity` first). All are in plan 2.1. The other hits
(`targeting.py` 1032, 1182, 1209, 1408-1443, 2541; `fluctuation/reduced.py` 231;
`submodel.py` 1174; `_nuisance.py` 248) are complete-data or generic and already branch on K.

Two confirmations the plan should record rather than assume:
- `_propensity_from` (`targeting.py` 2538-2544) passes an `(n, K)` array straight to
  `Propensity(..., simplex=True)`. That is safe only because `Propensity.__post_init__`
  (`_nuisance.py` 169-190) checks row sums at two arms only, and `truncate` (lines 218-262)
  clips column by column at K >= 3 regardless of `simplex`. The armwise-tilted columns do not
  sum to one. Add a one-line comment at `_missing_outcome_state` saying the K >= 3 state is off
  the simplex by design and why that is harmless, and a test that `Propensity` does not refuse
  it. If a future `__post_init__` tightens the K-arm check, this is the line that breaks.
- `validation/drtmle.py` 708-770: `stored["D*_A"] = mechanism.score` indexed by `column` works
  at K >= 3 because `solve_armwise_bounded_mechanism` concatenates one score per arm
  (`mechanism.py` lines 626-629), and at K = 2 because the binary tilt has one score per
  covariate in arm order. `_margin` flattens `(n, K)`. Plan 2.1's "probably none" can become
  "none; verified".

### 8. `missing_outcome_outcome_submodel` and the five reductions are already armwise. (info)

`fluctuation/reduced.py` lines 69-91 and `estimators/reduced.py` lines 332-397 loop over
`reduced.arms` / `nuisance.arms`, each arm reading only its own `q_a`, `g_a[:, j]`,
`g_m[:, j]`. The plan's 2.1 statement holds.

### 9. `(n,)` at K >= 3 must be caught before the column-stack. (minor)

`drtmle.py` lines 862-866 stack `[1 - v, v]` for any 1-D input before the shape check, so at
K = 3 the caller would get the generic shape message, not the plan's new `(n,)` text. Plan 2.5
lists the right text; add to 2.1 that the `ndim == 1` branch must raise when `len(levels) != 2`
*before* stacking, and keep the K = 2 branch's float operations byte-identical (finding 15).

### 10. Capability sweep: new kinds must be placed in every `Mutation.fails_on`. (major)

`tests/unit/_capability_sweep_support.py` lines 810-900: each mutation lists the kinds whose
sweep must fail, and "every other kind must report none". Adding `drtmle+missing` and
`drtmle+missing+multi_arm` to `KINDS` without deciding M1-M10 membership makes the sweep test
fail on the first run. In particular M1 (`DECLINED_TILT_KINDS`): a missing-outcome DR-TMLE fit's
`missingness`/`tipping_gamma` rows may read available while the tilt call refuses or succeeds;
`sensitivity/missingness.py` has no DR-TMLE-specific rule (grep for `reduction|drtmle` finds
none), so the tilt likely *runs* on the targeted Qbar without the corrections. Decide, and
record, whether that is a correct answer for a DR-TMLE fit (the tilt re-mixes `Qbar*`, whose
corrected curve is not what the tilt reports) or a defect this PR fixes (plan R7 says a row that
reads available then raises is a defect; a row that reads available and silently returns the
uncorrected answer is worse).

Required change: add to plan 3.1 "Capability rows" a per-mutation decision table for the two new
kinds, and a decision on the `_TILT` rows for DR-TMLE missing-outcome fits at both K.

### 11. Study-route and `CausalStudy` pre-checks. (info)

`study.py` 2818-2819 passes `treatment_probabilities` through; no study-level `n_arms` check
exists for `DRTMLEMethod`. Plan 2.2's one study-route test is enough.

---

## C. K = 2 bit-identity

### 12. The claim is sound; the artifact-replay test is a cross-platform trap. (major)

Replaying registered replicates and asserting `==` against `replicates.csv.gz` was measured on
this Windows machine. CI runs Linux (and three Python versions, memory rule). BLAS, libm and
scikit-learn solver paths can differ in the last ulp across platforms, and the committed artifact
was written by one declared run on one platform. The fast suite's convention is to *recompute
verdicts* from artifacts, not to refit and compare bitwise (CLAUDE.md "Tests and tooling").

Required change: keep the replay test but assert on the *unmodified tree's own refit* rather
than on the artifact: fit replicates 0 and 1 on the tree before any edit, pin the resulting
`psi`/`std_error` in the test as literals **with a tolerance of 1e-12 relative** and a comment
giving the measured gap to the artifact (0 on Windows). Alternatively mark the exact-`==` form
as a local-only pre-commit check in `F4-progress.md`. The structural pin (one tilt, `epsilon`
of length 2, `(n,)` reported mechanism) and the unedited `test_drtmle_missing.py` suite are the
CI-safe half of the pin and should be named as such.

### 13. Keep the K = 2 branches byte-identical, listed by line. (minor)

The K = 2 route survives bit for bit only if `_missing_treatment_covariate`,
`missing_outcome_correction_parts`, `_known_treatment_probabilities` and the targeting loop
keep their K = 2 code paths identical in operation order. Plan 2.1 says "K = 2: unchanged" per
row; add the rule "branch on `len(arms) == 2` first and leave the existing body untouched
inside that branch" so a reformat of the shared arithmetic cannot change float order.

---

## D. Tests, witnesses, mutations

### 14. W4 (both-wrong control) fails by construction on a binary-W exact frame. (blocker for 3.1 as written)

Plan 3.1 uses binary `W`. Per arm, the outcome fluctuation has two parameters ($\epsilon_{Y,1}$
for $1\{A=a\}\Delta/(g_a\pi_a)$ and $\epsilon_{Y,2}$ for $W_2$) and arm $a$'s complete rows
have **two** distinct `W` values. Whenever the two covariates are not proportional across the
two `W` cells, the logistic tilt is saturated: its maximum-likelihood solution is the cell mean
of `Y` in each `(a, w)` cell, which on an exact frame *is* the true `Q`. The loop then finds
$e = 0$, every reduction vanishes, and `ey[a]` equals the truth exactly under *both wrong*. W4
("misses the truth by more than 0.01") cannot pass, and W2/W3 lose their control. Under both
wrong, $W_2 \ne 0$ (because $r_M \ne 0$ when $\pi$ is wrong) so the second parameter is live;
there is no escape through a vanishing covariate. The binary sibling `tests/discrete_law_mar.py`
uses **three** `W` levels (`P_W = [0.5, 0.3, 0.2]`, line 56), which is what keeps its
two-parameter tilt unsaturated.

Required change: give `tests/discrete_law_mar_multi.py` three `W` levels (or more), redo the
`N` arithmetic so every cell count is an integer, and keep the "every column pair distinct on
every row" property. Record in the test module why two levels would saturate. W1-W3 and W5-W8
are unaffected except for `N`.

### 15. W1-W3 exactness claims are right for the stated reasons; record the argument. (info)

On an exact frame with $g\pi$ correct, the single solved equation
$P_n[1\{A=a\}\Delta/(g_a\pi_a)(Y - Q^*_a)] = 0$ reduces to $\sum_w P_W(w)(Q_a(w) - Q^*_a(w)) = 0$,
so the plug-in equals the truth regardless of the shape of $Q^*$ (W2). With `Q` correct and any
$\pi$, every residual has mean zero in each `(a, w, \Delta=1)` cell, so $\epsilon = 0$ solves
every outcome equation and the estimate is the truth (W3). Put both sentences in the test
docstrings; they are what make W2/W3 exact rather than approximate.

### 16. The oracle learners named in 3.1 are two-arm. (major)

`tests/conftest.py` `OracleOutcome` (lines 409-437) and `OracleMissingness` (532-556) select
with `np.where(a == 1.0, one, zero)` and `OracleTreatment` declares `classes_ = [0, 1]`. None
serves three arms. The K-arm learners the study uses are `LawOutcome`, `LawTreatment`,
`LawResponse` in `tests/studies/mar_arm_indexed_laws.py` (lines 400-470), which read a `Law`.

Required change: either give `tests/discrete_law_mar_multi.py` its own K-arm oracle learners
(mirroring `LawOutcome`/`LawResponse`'s arm lookup) or expose the exact law as a `Law` instance
and reuse those three classes. State which in 3.1.

### 17. W9 must run under a drift law, not on the oracle exact frame. (major)

Plan R8 fixes the W9 tolerance "from a measured run on the exact frame". With oracle nuisances
every reduction is zero, every tilt is $\epsilon = 0$, and both implementations return the
plug-in: W9 would agree to machine precision and prove nothing about the treatment tilt,
observation tilt or $W_2$. The independent one-indicator reference is informative only when the
corrections are live.

Required change: run W9 under W2's outcome drift and W3's observation drift (and, if cheap, a
random-sample GLM fit), with all three tilts nonzero asserted as a precondition of the test.
Measure and pin the gap there.

### 18. W5-W7 mutation targets are the right ones; add the one the stack can hide. (minor)

Rolling `g`/`e` columns in `_missing_treatment_covariate` (W5), negating a column (W6), and
rolling `g_Delta`/`r_Delta` (W7) each break `correction_check`. Add W5b: roll the arm order of
the *response* indicator inside the armwise solve (monkeypatch
`solve_armwise_bounded_mechanism` to pass `(a == arms[(j+1) % K])`). This is the one defect
the per-column covariate checks cannot see, because the covariate and mechanism columns still
match each other while the response does not.

### 19. W10 and the band test: fine. One addition. (minor)

Add that `result.simultaneous` at K = 3 covers all nine names on a binary outcome, and that the
`rr`/`or` log-scale curves are what the band reads (X20 will have reworked `delta.py`; verify
post-merge).

### 20. `rr`/`or` at K arms on a DR-TMLE fit: verify the estimand filter. (minor)

`MEAN_GROUP_ESTIMANDS` is "every target whose `group == 'mean'`" (`estimators/base.py` 93-95).
Confirm post-merge that `rr` and `or` are in that group and that `resolve_estimands` returns the
multi-arm names on a binary outcome at K = 3 for DR-TMLE, before promising them in 1.1. If they
are not, the plan's estimand list shrinks to `ey` and `ate` and the study's nine names become
five.

---

## E. Registered study

### 21. Comparator pairing with R `drtmle` 1.1.2 at three arms with `DeltaY`: feasible from the source. (info)

With `gn` supplied, `estimateG` is skipped (`_x18_drtmle.R` line 364 `if (is.null(gn))`), so
the binary-only branches of `estimateG` (lines 179-210, which build K-1 one-vs-rest models) are
not reached. `fluctuateQ1`, `fluctuateG`, `fluctuateQ2`, `fluctuateQ` `mapply` over `a_0`
(`_x18_fluctuate.R` lines 64, 129, 227, 341) with `A == a & DeltaY == 1` masks, and
`estimateQrn`/`estimategrn` loop over `a_0` with `Aeqa` and `trainDeltaY == 1` masks
(`_x18_estimate.R` lines 1106-1178, 1296-1320). The `trainDeltaY == 1 & trainDeltaY == 1`
typo at lines 1177-1178 is a no-op as the plan says. The declared fallback (unpaired, error
recorded) is still right because nothing above has been *run* at K = 3 with `DeltaY`.

Two notes for the runner: (a) the three-arm complete-data runner's `install_folds` patch is
unnecessary at `cvFolds = 1`; do not copy it. (b) `multi_arm_rows_from_moments` takes
`labels[[1]]` as the reference (`multi_arm_helpers.R` line 8), so pass labels in *code* order
`c("high", "low", "mid")` for L3 (`THREE_ARM_CODES`), not the plan's "low/mid/high".

### 22. Truth, reps, MC error, pass rules: consistent with the binary record. Two declarations missing. (minor)

The L3 truths, EIF SDs, `p0 = 0.822` and the `z = 4.0` power computation check against
`mar_arm_indexed_laws.py` (`PI_THREE` min product 0.1125, line 56). R = 800/1,200/2,400 and
the MC table follow `mar-drtmle` and RM36. Missing:
- the expected both-wrong bias for the control cell (plan 3.4 says only "resolved away from
  zero"). The binary record declares `UNCORRECTED_SCORE_FLOOR` and a bias floor
  (`mar_drtmle_properties.py` lines 233-237). Measure the both-wrong bias in the smoke run and
  declare its floor in the declaration commit, so control power is stated and not inferred.
- the correction-necessity cell uses "max abs extra score over arms"; say whether the closed
  score is the max over the K extra columns or the norm, and pin the choice (the binary record
  has one column).

### 23. Study modules list. (minor)

The binary record lists `tests/studies/missing_outcome_study_helpers.py` (`canonical_mar_drtmle.py`
line 60). If the new record imports it, add it to plan 3.4's module list;
`test_study_provenance.py` will otherwise fail on completeness.

### 24. Budget and red-cell policy: acceptable as declared. (info)

16 CPU-h, one declared run, `reporting` policy with diagnosis-before-owner-row for positive
cells, and a refusal to move R/margins/laws after a verdict, all match the brief. R6's "accept
up to about 2x the estimate" is a cost tolerance, not a margin, and is fine.

---

## F. Docs and roadmap

### 25. Docs list is complete; two anchors to check post-merge. (minor)

`scope-and-refusals.md` line 403 (row) and 406 (paragraph), `supported-estimands.md` line 85
and the "What `delta=` accepts" paragraph (lines 94-97, which lists `(n,)` and `(n, 2)`),
`theorem.md` line 142, `evidence.md` 177-189, `references.md` (Díaz entry), roadmap lines 117
and 318 (X18 moves both). `tests/unit/test_documentation_links.py` has no `#f4-` literal today,
so no edit there unless X18 adds one. After X18 merges, re-grep `#f4-` across `docs/`, `src/`,
`tests/`, `README.md` (plan 4 already lists this).

### 26. Roadmap: delete the row and the section; X23's dependency sentence. (info)

Matches the brief ("delivered rows leave the roadmap"). X18 plan line 466 is the row text F4
replaces; its "Lift the `n_arms != 2` refusal for randomized or known probabilities" and the
study description agree with this plan.

---

## G. Merge order

### 27. Serial dependency on RM36, X20, X18; no file-level conflicts beyond those listed. (info)

TRACKER: RM36 implementing, X20 implementing (study run after RM36), X18 implementing roadmap
edits after RM36 + X20 merge. F4 therefore starts last. The plan's overlap table is right:
`_check_drtmle` (X18 rewrites the texts at 1162-1171), `simultaneous.py` and
`canonical_mar_drtmle.fit_cleverly` (RM36), `results.py`/`delta.py` (X20). One addition: RM36's
`default-simultaneous-bands` study measures the *binary* `missing_outcome_drtmle` band; the K-arm
band is not measured there and this plan's `simultaneous_coverage` cells are the only evidence
for it. Say so on the method-evidence page.

---

## Summary of required plan changes

| # | severity | change |
| --- | --- | --- |
| 14 | blocker (3.1) | three or more `W` levels in the exact law; redo `N` |
| 10 | major | per-mutation `fails_on` decisions for the two new sweep kinds; decide the `_TILT` rows for DR-TMLE missing fits |
| 12 | major | replace artifact `==` replay with a pinned-literal refit at 1e-12, or make the exact form local-only |
| 16 | major | K-arm oracle learners for the exact law (conftest's are two-arm) |
| 17 | major | run W9 under drift with live tilts, not on the oracle frame |
| 2, 4, 5 | minor | contract text: no shared parameter across arms; K = 2 shared-tilt route; comparator is the page-25 composite |
| 9, 13 | minor | `(n,)` refusal before the stack; K = 2 branches byte-identical by rule |
| 18, 19, 20 | minor | W5b response-roll mutation; band names; verify `rr`/`or` in the mean group |
| 21, 22, 23 | minor | R labels in code order, drop `install_folds`; declare both-wrong floor and the K-column score rule; module list |
| 25, 27 | minor | post-merge anchor grep; page says the K-arm band is measured only here |
