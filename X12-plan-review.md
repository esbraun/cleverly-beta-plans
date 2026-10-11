# X12 plan review (revision 1 + addendum + orchestrator decisions)

Reviewer: opus, 2026-10-03. Read-only. Base `cleverly-tmle-beta-x12` at f71548ce; in-flight
`cleverly-tmle-beta-x25` (b8cc5244). Sources read first-hand: `_x12_diaz2023_arxiv.txt`
(Sections 2-5.4), `_x12_hoffman2024_arxiv.txt` (Tables 3-4, Examples 7-8, Technical
Requirements), `_x12_lmtp_src/R/{tmle,density_ratios,shift,eif,utils,make_folds,lmtp_control,estimators}.R`,
`man/{lmtp_tmle,ipsi}.Rd`; code `interventions/shift.py`, `learners/density.py`,
`estimators/tmle.py`, `longitudinal/{estimator,sequential}.py`, `tests/discrete_law_shift.py`,
`tests/canonical/lmtp_shift/*`, `tests/diagnostics/rm18_comparator_density/README.md`,
`docs/roadmap.md` X12/X19/X22/F17; `F1-plan.md` 2.11 and amendment; `X27-plan.md` 2.9.

## Verified correct (no change)

| claim | evidence |
| --- | --- |
| Threshold policy on a continuous node is not pathwise differentiable; refusal R3 is right | arXiv text lines 447-461 (journal p. 850): "all possible gradients ... would necessarily involve a Dirac delta"; Hoffman Technical Requirements: "a threshold d is not piecewise smooth invertible"; on a discrete node it meets the requirements (same paragraph) |
| Assumption 4 and Equation (3) transcription; discrete formula; "d does not depend on P" | arXiv lines 470-536 |
| Theorem 2 at tau = 1 reduces to Díaz and van der Laan (2012) | arXiv lines 536-545 |
| Step 3 fluctuation is pooled ("using all the data points in the sample") | arXiv lines 730-745. X25's `_pooled_targeting` matches |
| Classifier route must split the index set, not the 2n stacked rows | arXiv lines 1040-1060 (Section 5.4) |
| Randomizer conditions (independent across units and of U; law free of P) | arXiv lines 320-330 |
| lmtp defaults `.trim = 0.999`, `k = Inf`, `mtp = TRUE`; `trim()` pooled quantile | `lmtp_control.R:26-27`, `estimators.R:93-101`, `utils.R` `trim` |
| lmtp fits epsilon **per fold on training rows** and carries in-sample targeted training predictions as the next pseudo-outcome | `tmle.R:79-84` (`fluc(natural$train[i, Y], pred_natural_train, ratio * weights)`; `natural$train[ip, Y] <- update(fit, pred_shifted_train)`) |
| At `folds = 1` training = validation = all rows, so the n_folds = 1 pairing can be exact | `make_folds.R` `if (V == 1)` branch |
| `lmtp_crossfit_adapter.R` must not be edited; a new MTP adapter is needed | hash-gated; `provenance-revisions.md` rows |
| Two doc defects are real | `point-treatment-tmle.md:707` claims "inverse-map and Jacobian terms" the code lacks; `tmle.py:3542-3545` `_fold_strata` says bins come from each fold's training rows, but `density.py:432` builds `bin_edges(a, n_bins)` once on the whole sample |

## Findings

### 1. HIGH: the piece convention breaks `Shift` and the T1c bit-identity claim

Evidence. Plan 2.1 defines pieces $I_j=[l_j,u_j)$ and says `Shift` is $(-\infty,u-\delta)$ shifted plus
$[u-\delta,\infty)$ identity. Shipped `Shift.apply` moves a row when `a + delta <= cap`
(`shift.py:160-163`), so the moved piece is **closed** at $u-\delta$. On `discrete_law_shift`
(`CAP = 3`, `DELTA = 1`) dose 2 moves to 3; under the plan's convention it stays. R4's grid check
would then fire on the shipped class, and T1c fails. Two further bit-identity traps:
(i) `_ratio` tests membership with `a <= cap` and `a > cap - delta` (`shift.py:415-416`), while
`apply` tests `a + delta > cap`; a generic "b_j(a) in I_j" test (`a - delta <= cap - delta`) can
differ from both by one rounding at edge floats; (ii) `_ratio` adds the identity indicator
**after** the zero-denominator guard, so a row with $\hat g(a)=0$ gets covariate 1, not 0. A generic
$g^d/g$ with a safe division returns 0 there.

Required change. Let each piece declare its closed end (`closed="left"|"right"`). Evaluate
Equation (3) per piece as $\{g(b_j(a))/g(a)\}|b_j'(a)|\,1\{\cdot\}$, with an identity piece
contributing the literal 1.0 independent of $g(a)$. `Shift` (and `Scale`, `Piecewise`) keep
closed-form membership with the exact shipped expressions. T1c adds a float-edge row
(values where `a + delta > cap` and `a > cap - delta` disagree) and a zero-density row.

### 2. HIGH: the Jacobian has no valid exact-law witness on unit-width bins

Evidence. The exact laws use unit-width bins (`discrete_law_shift.py:84`), so
$\hat g = p/w$ with $w=1$. For `Scale(2)` on doses {1, 2, 4, 8}, the density route returns
$p(a/2)/(2p(a))$, but the finite-sum truth in 3.1 uses the discrete formula $p(a/2)/p(a)$.
Either T1 fails, or someone fixes the law by dropping the Jacobian, and then M2 is blind. The
classifier route on the same law returns the discrete ratio, with no Jacobian.

Required change. Use `edges=` with bin widths in proportion to the dose, for example
[0.75, 1.5, 3, 6, 12]. On that grid $w(b(a))=|b'(a)|\,w(a)$, so Equation (3) equals the
discrete formula exactly. State this identity as the exactness condition in the law module.
Run M2 on this grid. Add a T4 cross-check that the density and classifier routes agree on it to
1e-12. Apply the same rule to any `Piecewise` piece with a non-unit slope.

### 3. HIGH: the S1/S2 "exact pairing" repeats the RM18 defect

Evidence. `tests/canonical/lmtp_shift/run_study.R:53-61` gives lmtp the analytic `dnorm` ratio.
`cleverly` reads a 320-bin oracle (`OracleShiftDensity`). That representation gap is the
subject of `RM18-comparator-density` (inconclusive paired row). Plan 3.4 says S1 uses the "oracle
density ..., so the pairing is exact", and S2 "exact ratio supplied to both sides". `LTMLE` has no
input for an analytic continuous ratio. Also, the point fit targets with the covariate submodel
(`mtp_submodel`), but lmtp uses the intercept fluctuation with ratio weights. The point estimators
differ even with identical inputs.

Required change. For every paired row, give both sides the **same ratio array**. Either export
`cleverly`'s Equation (3) ratio built on the binned oracle to the R runner, or add a test-only
analytic-density learner for `cleverly` (RM18's "Ca" arm pattern). Say that S1 paired rows are
read under margins, not as an exactness check. Apply the S2 1e-6 smoke gate at `n_folds = 1`
only. Use identical outcome bounds there: lmtp clips predictions at 1e-5 (`predict(..., 1e-05)`,
`bound()`). Record the chosen representation in S1/S2 and in the RM18 re-read note.

### 4. HIGH: the Q1 rename moves committed artifacts, but the plan says "no regeneration"

Evidence. `ey_shift`/`ate_shift` appear in `tests/canonical/lmtp_shift/manifest.json`
(scenario estimand list), `equivalence.csv`, `summary.csv`, `performance-tests.csv` (and the gz
replicates). They also appear in `tests/diagnostics/rm18_comparator_density/cd-reading.csv`,
`method-evidence/red-cells.md`, the roadmap red-cell table, and the executed notebook
`docs/examples/interventions.ipynb`. `shifts=` appears in refusals in `drtmle.py:768`,
`ctmle.py`, `_nuisance.py`, `study.py`, sensitivity modules. Plan 3.4/T14/H4 claims no study moves.

Required change. Add a rename-scope table listing every public and test name: `TMLE.shifts`,
`ShiftSet`, `ShiftSupport`, `check_shift_support`, `study.ModifiedTreatmentPolicy`/`...Effect`,
`_SHIFT_ID`, refusal keywords, the notebook, and the red-cell owner text. Decide how the
`shift-policies` artifacts follow. Recommended: regenerate `shift-policies` (Python and R) once,
last, with an assertion that every numeric column equals the committed row after the label
mapping. Re-run the RM18 CD reading from its `run.py`. Re-execute the notebook. Budget the work.
Do not hand-edit hashed artifacts.

### 5. HIGH (decision Q7): implement longitudinal `msm=` over MTP cells in X12

Feasibility. After F1 (2.11 plus the X27 amendment), a policy cell is passed to the stacked
`solve_fluctuation` as a `carry=` item `(InitialFit(initial_k, {code: array}), Submodel(design_k, ...))`.
That item already carries per-row arrays moved along the cell's own direction. An MTP cell is the
same object with one carried array, the prediction at $d(A_t,H_t)$. For a randomized MTP it has
one array per randomizer value, combined with the known weights, as F1 does. The loss weight is
$w\,\prod r_s/\text{bound}(\prod c_s)$. The masks have every row following. X27's
`_pooled_msm_targeting` and the fold recursions carry it the same way. Every step is on the
Eligibility list: fixed-dimension stack, projection, linearity. **Cheap: implement it.**

Required change. Delete R8 for `LTMLE` and do not open an F-row. `TMLE(msm=, policies=)` keeps
the existing F17 refusal (`tmle.py:978-993`), which also refuses MSM over regimes. Its text
names the one-node `LTMLE` route. Evidence:
- an MSM Gateaux test over at least three MTP cells (for example additive $\delta\in\{0,0.5,1\}$, an identity-link MSM linear in $\delta$, not saturated);
- a saturated reduction to the per-policy fits to 1e-12 at `n_folds` 1 and 5;
- mutations: the MSM carry at the observed dose, and the initial carry instead of the targeted one;
- an S2 property cell `msm_mtp__interval_calibration`.

Fallback, only if F1's merged `carry=` cannot take a per-row array: a main-grid beta row, not
an F-row.

### 6. HIGH: X12 delivers X19(b) (lmtp `ipsi()`) whole

Evidence. `R/shift.R` `ipsi_up`/`ipsi_down` are `ifelse(runif(n) < delta, a, 1|0)`. That is a
randomized MTP whose randomizer law, Bernoulli($\delta$), does not depend on P. Hoffman et al.
(2024), Example 8 and Technical Requirements: the risk-ratio IPSI "does not depend on the data
distribution, can be estimated with the proposed estimators", and is doubly robust. Plan 1.5
calls it "a named special case" but leaves X19(b) open.

Required change. Ship a named constructor, for example `RiskRatioTilt(delta)`. Give it its own
estimand name, as X19(b) requires, and do not alias it to `Incremental`. Support the point binary
treatment (finding 7) and the longitudinal binary node. Pair it with lmtp `ipsi(0.5)` through F1's
proportional replication (two rows per unit per node), and report it unpaired otherwise. Delete
X19(b) from the roadmap. X19 keeps part (a), Kennedy's odds tilt, which reads $g$ and depends
on P. The R9 message should state that `runif() < delta` is a two-point randomizer.

### 7. MEDIUM: the point categorical/binary MTP route is not specified

Evidence. Plan 2.3 generalizes `ShiftSet` over a `ConditionalDensity` only. The point refusal
"`shifts=` on a non-continuous treatment" (`tmle.py` `_check_shifts`) is not addressed. Yet 3.1
adds a point categorical MTP and a randomized MTP, and parity needs lmtp `mtp=TRUE` on a factor
at tau = 1.

Required change. State the route: `PolicySet` on a categorical point treatment reads the arm
mechanism `(n, K)` and uses the discrete formula for `ratio` and `ratio_at`. Name the refusal
that is deleted. Add T1 cells for binary and three-level point MTPs.

### 8. MEDIUM: R11 blocks lmtp's flagship example

Evidence. `man/lmtp_tmle.Rd` Examples 2.1 and 2.3 use `(a - 1) * (a - 1 >= 1) + a * (a - 1 < 1)`
on the integer nodes 0..5 of `sim_t4`, with `mtp = TRUE`. Example 2.3 is gated on `L_t`.
`cleverly` reads such a node as categorical (10 or fewer values). R11 refuses `Shift`/`Scale`
there.

Required change. On a categorical node whose levels are all numeric, run arithmetic policies
through the discrete formula. Refuse only for non-numeric levels, or when a mapped value is not
a level. That refusal reports the count and the first value; it is a positivity failure. Add an
e2e parity cell shaped like Examples 2.1 and 2.3.

### 9. MEDIUM: Assumption 4 is not enforced on the classifier route or on continuous vectors

Evidence. Plan 2.2: the classifier route "needs `apply` only". R2-R4 read the declared pieces. So
a threshold policy on a continuous node, fit with `ratio="classifier"`, runs and reports a root-n
interval for a parameter that is not pathwise differentiable. Q5 sends continuous vectors to the
classifier route, which has no check at all. lmtp also has no check, but parity does not require
copying an unchecked defect.

Required change. Make R3 independent of the route. Require declared pieces on every continuous
scalar node; the classifier ignores them for estimation. Add an empirical atom backstop: refuse
when the policy doses tie at one value more often than the observed doses do. For continuous
vector components, require declared per-component pieces and inverses, and state the
multivariate change of variables (Jacobian determinant) as the Eligibility step. If that is not
declared, refuse with an owner row.

### 10. MEDIUM: the API sketch is not implementable as written

Evidence. 2.1 has `pieces=[(-inf, 250.0, "shift"), (250.0, 300.0, "identity?")]  # see below` and
a single `inverse`/`inverse_derivative` described as "per piece". It has no h-dependent bounds,
although the contract allows $I_j(h)$. It has no per-randomizer-value inverses for the density
route, and no declaration of a vector node in `LongitudinalData.from_frame`.

Required change. Specify:
- `Piece(lower, upper, map, inverse, derivative, closed=...)`, with bounds allowed to be callables of the policy frame;
- the randomized policy's pieces per randomizer value, or the classifier route only;
- the vector node syntax, for example `treatment=[["A1a", "A1b"], ...]`, and its encoding. A discrete vector is a categorical node over the product levels (finite partition), under the existing level limits.

### 11. MEDIUM: history semantics and the S2 truth

Evidence. In the Theorem 1 recursion, the earlier treatment columns in node $t$'s policy frame
stand for the **intervened** values $\bar A^d_{t-1}$ (Definition 1, $H_t(\bar A^d_{t-1})$). The S2
truth "nested quadrature or 10^7 Monte Carlo" must draw $L_2$ and the natural $A_2$ given $A^d_1$,
then apply node 2's policy to $(A_2, H_2(A^d_1))$. A simulator that feeds the natural $A_1$ gives a
different number that is still plausible. Plan 1.6/R7 says R7 refuses "natural treatment values
before t". The R7 trigger (same or later node columns) does not detect that, and the frame cannot
express it.

Required change. Write the truth algorithm in S2. Add a fast test that the truth simulator
reproduces `functional_mtp` on a discretized copy of the S2 law, including the history-reading
node-2 policy. Change 1.6 so that it describes this as documentation of the frame semantics, not
as a refusal.

### 12. MEDIUM: missing nonzero witnesses and mutations (CLAUDE.md "signs, masks, guards")

Add these witnesses:
- a **decreasing** piece, for example $d(a)=c-a$ on one piece, with the mutation "drop abs on $b'$";
- an **h-dependent boundary** $u(h)$, with the mutation "boundary evaluated at a fixed h";
- `Piecewise` with pieces of different slopes, so the per-piece Jacobian is visible;
- a randomizer with unequal probabilities on the density route;
- the classifier route with clusters, with the mutation "folds split a cluster".

### 13. MEDIUM: trim and Markov `k` are owned by roadmap X22(d)/(e)

Evidence. The roadmap X22 (d) is "trim the cumulative density ratio at a declared quantile,
beside the shipped bound `g_bounds`" (lmtp `.trim`), and (e) is "Markov order" (lmtp `k`). Plan
1.5/Q6 says "not offered" and argues that trimming has no inference, which contradicts an open
row. Invariant 2.10 says the MTP ratio is "never bounded". The X12 roadmap text says `g_bounds`
"must bound the product".

Required change. Point the parity table at X22(d)/(e). Store the raw per-node $r_t$ so X22(d)
can trim the MTP cumulative ratio. Reword 2.10 to "not bounded by `g_bounds`". State in the PR
body the deliberate deviation from the X12 roadmap sentence, with its reason: a density has no
unit-free floor, and Theorem 3's $P\{\hat r<c\}=1$ is not enforced. That condition goes on the
evidence pages.

### 14. MEDIUM: R1 is a removed-keyword refusal (CLAUDE.md)

Evidence. `_REFUSED["shifts"]` (`longitudinal/estimator.py:179+`) exists because `TMLE` takes
`shifts=`. After Q1, no estimator takes `shifts`. Keeping it is "a refusal that exists only to
name a removed keyword".

Required change. Key the entry on `policies` (the point keyword `LTMLE` does not take), with the
plan-node redirect. Delete the `shifts` key. Rewrite
`test_refusals.py::test_the_shift_refusal_names_the_nodes_ltmle_takes_and_x12`.

### 15. MEDIUM: cross-fitted paired rows need a pre-declared reading; the R budget is wrong

Evidence. The constructions differ above one fold (finding "verified" row: `tmle.R:79-84`). The
plan's red-cell rule is "a red primary or paired row blocks the merge". `lmtp_point_adapter.R:47`
calls `cf_density_ratios` (an lmtp classifier fit) before it overwrites the ratios, so "no
classifier fits" in the S2 budget is false unless the new adapter skips that call.

Required change. In the declaration commit, before any run, state that the cross-fitted paired
rows compare a pooled with a per-fold construction (upstream 9996b04). Say how a red paired
cross-fitted row is read and routed. Have the MTP adapter build the task without calling
`cf_density_ratios`, or budget the fit.

### 16. LOW: the categorical-MTP bound wording (Q9) does not match the code

`g_bounds` bounds the running product (`sequential.py` `cumulative_with_unbounded`), not
per-node probabilities. Specify the factor as the unbounded numerator $g^d_t$ times
1/bound(running denominators), following F1's $q/g$. Fix the multiplication order so that T14
stays bit-identical.

### 17. LOW: open items and wording

- The `max_weight` threshold **[verify A3]** is still unresolved by the addendum.
- The S1 budget (1-2 CPU-h with n = 8000 root-n cells and 320 bins) is unmeasured. Keep the smoke-then-declare step.
- Fix the `_fold_strata` docstring defect in phase B. It is code, not F2.
- K6 and the competing-risk reliance on the indicator reduction are fine.
- Q8 wording (both identification readings) is correct per Theorem 1 (i)/(ii).
- Cite lmtp `ipsi` (risk-ratio) separately from Kennedy (odds) in `references.md`.

## Decision on Q7

Feasible and cheap on F1 2.11 plus the X27 amendment. Implement `LTMLE(msm=...)` over MTP cells
(in-sample and cross-fitted) in X12, as finding 5 describes. The point `TMLE(msm=, policies=)`
stays under the existing F17 refusal. Do not add an F-row. Use a main-grid row only under the
stated fallback.
