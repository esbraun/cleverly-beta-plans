# Review: X92 PR-5 plan amendment (targeting curves), revision 1

Reviewer: Opus plan and study-design review, 2026-11-07. Read-only.
Object: `git -C cleverly-beta-plans show 1a993ce:X92-PR5-plan.md` (branch `claude/x92-pr5-plan`).
Read against: `AGENT-BRIEF.md`, `cleverly-tmle/CLAUDE.md`, `X92-plan.md` 5.1, `X92-sources.md`,
`X92-plan-review.md`, `X92-plan-review-2.md`. Code checked at cleverly-tmle `origin/main` =
fd2bfb5e (the plan's base; no commits since).

## Verdict: APPROVE WITH CHANGES

The derivations are standard steps, and none of them needs a new limit theorem. D1, D2 and D4
qualify under the brief's natural-extension rule. D3 qualifies for interior tied cuts, but its
argument for areas with ties needs rewriting (finding 5). The TMLE construction is right: the
score-equation identity holds as stated, and the linear-remainder reading is correct. I
recomputed the sizing numbers, the fixed-cut SD ratios and the cell D atom geometry, and they
match the plan.

Five changes are needed before implementation:

- the fluctuation is rank-deficient on any tied or discrete score, so cell D would raise a
  targeting failure (finding 1);
- the range claim and its test use the wrong bound (finding 2);
- no cell exercises the targeting step or D4 (finding 3);
- the supported label claims a configuration that no cell measures (finding 4);
- D3's argument for areas with ties adds a condition nobody can check (finding 5).

Each fix is local, and the minor findings are text or design-test fixes. A second review is
needed only if a fix changes the cell list beyond what findings 3 and 4 propose.

## Derivation verdicts (open question 1)

| item | verdict | note |
| --- | --- | --- |
| D1, fixed-q TOC | **accept** | Steps 1-6 are the textbook expansion of a mean above a sample quantile (an induced-order-statistic / expected-shortfall L-statistic) plus the paper's own Lemma 4 argument. Step 1: the rank weights depend on S only, so they are fixed given all W; the cross-fit bias term is bounded by (1/q)·P_n\|b\| and the variance term by (1/q²)·o(1)/n. Steps 2-4 use VC × L2 equicontinuity (vdV 19.24) and P_n m̂_q = q exactly. Step 6: θ̃ − θ̂ = (P_half − P_n)ψ + o_P(n^{-1/2}), and the half-sample's finite-population variance factor (1/m)(1 − m/n) = 1/n is why no rescaling is needed. I checked the IF: it has mean zero and equals Thm 3's ψ with the step weight. Conditions: "no atom at s_q" can be checked approximately in sample (the `tied_cut` flag). A unique quantile (no gap in supp S at s_q) and continuity of μ at s_q are law conditions; state them as such in the contract. Without them the limit is non-normal, as at an atom's edge. |
| D2, sup-t band at grid points | **accept** | A fixed-dimension stack plus Cramér-Wold (or, more directly, the multivariate finite-population CLT for the half-sample), studentization with σ_k > 0, and continuous mapping. The band holds at grid points only, as stated. |
| D3, ties | **accept for interior tied cuts as `experimental` (as planned); areas: accept only with the rewrite in finding 5** | Interior cut: with probability → 1 the cut stays in the atom, and the estimator is a smooth function of five sample means (four plus P_nΓ for the ATE), so the delta method applies. The edge case is non-normal and cannot be told apart from an interior cut. The `experimental` label is right. |
| D4, targeted scores in the draws | **accept**, with the inconsistent-Q sentence removed or restricted (finding 3) | Γ* = Γ(Q̂ + ε̂ᵀH) with fixed p. The draws' extra term is (P_half − P_n)[c ∂Γ/∂ε]·ε̂ = O_P(n^{-1/2})·o_P(1) when ε̂ → 0. The full-sample IF carries P[c ∂Γ/∂ε](ε̂ − ε̄), which vanishes because E[∂Γ/∂ε \| W] = 0 when g is correct. |

The estimator (item 2 of the brief) is checked as follows. Γ* = D*_t − D*_r gives
(1/n)Σ c_j Γ*_i = (1/n)Σ c_j (Q*_t − Q*_r) + P_n[c_j (1{A=t}/(gΠ) − 1{A=r}/(gΠ)) Δ (Y − Q*_A)].
The last term is the j-th score equation of `effect_modification_submodel`'s H_j
(`fluctuation/submodel.py:1212`). The scaler is affine, so the identity holds on the outcome scale,
and it holds with observation weights. The half-sample bootstrap is valid for the targeted version
when ranks, cuts and tie blocks are recomputed in each draw, as 5.1 specifies. Linear-remainder
audit (5.6): **agree**. The weights are functions of an external or training-fixed S. F̂_S enters
first order (re-cut per draw). The cross term between (ĉ − c) and the nuisance bias is
≤ (1/q)·P(S between ŝ, s_q)^{1/2}·‖b‖₂ = O(n^{-1/4})·‖b‖₂, which is second order under
Assumption C. No regression on an estimated index is fitted, because the bootstrap avoids μ(s_q).

Code citations: every locator I checked matches fd2bfb5e (`study.py:3751/3762/3772,
4639-4688`; `_nuisance.py:589-591`; `effect_curves.py:635-692`; `submodel.py:1212-1289, 1536`;
`targeting.py:544`; `tmle.py:5155`; `_ctmle_derivative.py:208`; `bootstrap.py:508-543`;
`_curve_assessment.py:356-392, 403`; `ep.py:472,479`; `_support_rows.py:4868`;
`_inference_status.py:81`; `effect_modification.py:80, 567`; `assessment.py:607-695`;
`_summary/_effect_curve.py:247`). Finding 13 lists two citations whose role is misread.

## Findings

### 1. MAJOR: the pooled fluctuation is rank-deficient on any tied or discrete score

Location: 4.2; cell D; 9 "TMLE identity".

Problem: on a score with few distinct values, every weight column is constant within a tie block,
because block averaging makes it so. The p columns then span at most (number of blocks)
dimensions. On cell D (5 atoms) the 9 TOC columns, the ATE, the AUTOC and the Qini (p = 12) lie in a
5-dimensional span. q = 0.1, 0.2 and 0.3, for example, all reduce to combinations of 1{atom 1} and
1{atom 2}. With a continuous score the AUTOC and Qini columns are also close to the span of the
decile steps. `solve_fluctuation`'s Newton step labels a singular or near-singular Hessian
`singular_hessian` (`fluctuation/iterative.py:79-108`, pinv fallback at `:1335-1339`). Section 4.2
says non-convergence raises the targeting failure, so cell D, and any user with a tree-based or
rounded score, would get an error.

Fix: fluctuate along an orthonormal basis of the column span, found by SVD or pivoted QR of the
n × p weight matrix with a declared relative tolerance. Solving the score equations on the basis
solves them for every column in the span, so the 4.2 identity holds for all p quantities. Then add:

- a unit test on a D-like law in which p exceeds the number of blocks;
- a mutation that skips the reduction and must raise;
- a test that with exact collinearity the reduced fluctuation solves all p equations (rtol 1e-8).

### 2. MAJOR: the range claim and its test use the wrong bound

Location: 4.2 ("TOC(0.1) > 1 on a binary outcome"); 9 "range".

Problem: on a binary outcome τ ∈ [−1, 1], so E[τ | top q] ∈ [−1, 1]. But
TOC(q) = (1 − q)(E[τ | top] − E[τ | rest]) ∈ [−2(1 − q), 2(1 − q)], which is [−1.8, 1.8] at q = 0.1.
A TOC(0.1) above 1 is in range. The test "TMLE TOC(0.1) stays in [−1, 1]" asserts a false invariant
for a correct estimator, and its witness ("the one-step leaves it") may not show a real departure.

Fix: state the range as Ĝ(q)/q = top-fraction mean of Q*_t − Q*_r ∈ [−1, 1] and
|TOC(q)| ≤ 2(1 − q). Test both, with the witness that the one-step top mean leaves [−1, 1].

### 3. MAJOR: no cell exercises the targeting step or D4; the inconsistent-Q sentence of D4 overclaims

Location: 5.5 last sentences; 10 laws ("correctly specified spline GLMs") and cells.

Problem: every cell uses correctly specified nuisances, so ε̂ = O_P(n^{-1/2}). The TMLE then
equals the one-step to o_P(n^{-1/2}), and the draws' Γ* equals Γ to the same order. A defect in the
targeted scores, such as a sign on ε, the wrong g in H, or Γ built from Q̂ instead of Q*, would be
invisible in every gated row. Separately, 5.5's "When Q̂ is inconsistent ... Γ* is still a valid
score with that limit" holds only when g is known. With an estimated g, Assumption C's product rate
fails and the IF gains a g-estimation term that the no-refit half-sample bootstrap does not carry.

Fix:

- Restrict that sentence to a known mechanism.
- Add cell K: a randomized law with `treatment_probabilities=` (known g), the initial Q̄
  deliberately misspecified (intercept-only or main terms on a law with W1·W3 structure), and
  ε̂ → ε̄ ≠ 0. Gate TOC at 0.5, AUTOC and Qini. This is Assumption C's "AIPW with known
  propensity" case.
- Add a control on cell K that draws from the untargeted Γ while reporting the TMLE; it is
  off-centre once ε̄ ≠ 0.
- With cell K in place, the known-mechanism composition can move from `experimental` to
  measured.

Sizing: the rows go into the family-wise count (finding 4 gives the total).

### 4. MAJOR: binary outcome with a continuous score and nonzero TOC is labelled supported but not measured

Location: 8 support label ("binary or continuous outcome"); 10 cells.

Problem: the binary-outcome cells are U, where TOC ≡ 0 and μ(s_q) = ATE so the quantile term
equals the fixed-threshold term (my check: the two IFs coincide), and D, which is tied and so
experimental for the points. No cell measures the D1 quantile term on a binary outcome. That is
where the logistic fluctuation and the bounded range matter.

Fix: add cell B, using the binary law with S = W1 + 0.5 W3 at n = 2,000. Gate TOC at 0.1, 0.5 and
0.9, AUTOC and Qini. Recomputed sizing:

| rows | pass probability at R = 3,600 |
| --- | --- |
| 26 + 5 (B) = 31 | 0.971 |
| 26 + 5 + 3 (K) = 34 | 0.968 |
| 34, at R = 4,000 | 0.990 |

R = 3,600 still meets both floors. Recompute this in the design test.

### 5. MAJOR: D3's argument for areas with ties rests on a uniform-integrability condition nobody can check

Location: 5.4 "Areas"; 5.7 row 1.

Problem: "The averaged estimator is E_U of an asymptotically linear one, which is linearity when
the remainder is uniformly integrable." The jittered estimator is covered by Thm 3 applied to the
augmented unit (W, U). Passing to its conditional mean, though, needs √n R_U uniformly
integrable. That is an extra moment condition, unverified for the AUTOC's unbounded top weights,
and it is not a standard step as written.

Fix: replace the step with the direct argument. For a score with finitely many values, both
block-averaged area weights are smooth functions of the empirical block masses:

- Qini: the block weight is (n + 1 − (k_first + k_last))/(2n).
- AUTOC: the block average of −log(k/n), up to O(log n / n).

Each area is then a smooth function of finitely many sample means, which is the delta method. That
is standard and is exactly what cell D measures. For a continuous score that also has atoms, the
claim rests on the paper's "extends immediately" (App A.2), which gives no proof. Keep areas with
ties `supported` on the finite-support argument plus the source's statement, record that basis in
`natural-extension-verdicts.md`, and drop the UI sentence. If you prefer not to lean on an
unproved source sentence, label the areas `experimental` when the score has both atoms and more
than, say, n/10 distinct values. Either choice is defensible; the current text is not.

### 6. MINOR: power cell P is sized on a knife edge

Location: 10 sizing ("P passes with probability 0.9989 at R = 400 at power 0.90").

Problem: I confirmed 0.9989. At a true power of 0.88 it falls to 0.958, at 0.87 to 0.867, and at
0.85 to 0.479. A sup-t band's finite-sample power at n = 1,000 with half-sample SEs (slightly
conservative in finite samples) can sit a few points below its Gaussian exact-law value.

Fix: R = 800 for P (pass 0.9966 at 0.87, under 0.1 CPU-hours), or fix β for exact-law power 0.95.
Have the pilot report P's rejection rate.

### 7. MINOR: the 50-row guard is unmeasured between 50 and 99 rows, and the docstring example breaks it (open question 4)

Location: 1 grid row; 9 docstring examples (n = 400); 10 cells.

Problem: the smallest top-fraction count in any cell is 100 (P at q = 0.1, n = 1,000). A
half-sample of a 50-row top holds 25 rows. With n = 400 and the default grid, q = 0.1 has 40 rows,
so the docstring example would refuse. Refusing the whole default call for one grid point is also
harsh on route 2, where n_eval = n/2.

Fix:

- Keep the guard as a declared, sourceless guard.
- Withhold the interval at a grid point below it, with a note, rather than refusing the call.
- Label a grid point with fewer than 100 rows (the measured floor) `experimental`.
- Use n ≥ 500 or `grid=(0.2, ..., 1.0)` in the docstring examples.

### 8. MINOR: a curve-level status contradicts the per-quantity table in 5.7

Location: 8 support label ("no point it reports carries a tied-cut reason"); `estimates` columns.

Problem: 5.7 keeps tied-score areas `supported`, but the curve-level rule makes the whole curve
`experimental` when any cut is tied.

Fix: add `status` and `status_reason` columns to `estimates`. Make the curve-level `status` the
worst of its rows, and have the summary print per-row reasons.

### 9. MINOR: G(1) has an interval, and the gain rows' interval is unspecified

Location: 1 grid row ("q = 1 is the anchor with no interval"); 2; 8 V7 `"gain"` view.

Problem: TOC(1) = 0 has no variance, but G(1) = ATE does. An interval on Ĝ(q), read against the
estimated line q·ATÊ, is not the inference for "beats random", which is q·TOC(q).

Fix: state that `gain` rows carry the interval of G(q) (IF qψ + q(Γ − ATE)), and that q = 1 is
interval-free on the TOC view only. On the V7 gain view, draw the uncertainty of the gap
q·TOC(q), the interval scaled by q and placed on Ĝ, or say plainly what the drawn interval covers.

### 10. MINOR: the `compare=` score needs its own declarations

Location: 6; 8 entry points.

Problem: `computed_from` is a single argument, but SCORE_INPUTS_REFUSAL and the in-sample check
apply per score.

Fix: `compare` takes `(column, computed_from)`, or a second `compare_computed_from=`. Run all
three checks on it, and add a refusal test for an in-sample compare column.

### 11. MINOR: solver tolerance against the "exact" identity; which ATE is reported; one g everywhere

Location: 4.2; 9 "TMLE identity (rtol 1e-8)".

Problem:

- The shipped stopping rule ends Newton at a score norm well above 1e-8. The plug-in and the Γ*
  form then differ by up to the tolerance, so the unit test fails unless it sets a tight `tol`.
- The fluctuation's own ATE column differs slightly from the input fit's targeted ATE.
- H and Γ must use the same truncated g (`g_bounds`) and the same Π bound, or the identity breaks.

Fix:

- Run the identity test with a tight-tolerance spec, and document that in production the two
  differ by at most the solver tolerance.
- Report the fluctuation's ATE in `TargetingCurve.ate`, so that TOC = top mean − ATE holds
  exactly.
- Add a mutation that uses untruncated g in H only; it must break the identity.

### 12. MINOR: design-test details

Location: 10.

- **Every control's detection.** Declare detection ≥ 0.90 for every control in the design test,
  not only the in-sample one. The pilot measures displacement. My rough estimate for "whole tied
  block" on D at q = 0.2 is a shift of about 0.5-0.6 SD, coverage about 0.91, and detection close
  to 1, but it must be computed.
- **The in-sample control has its own fit.** It needs a fit on the evaluation rows, which
  contradicts "each shares its cell's fits". Budget for it. If its basis is enriched before the
  declaration, the positive S rows move with it; record that.
- **Pilot rule.** "If the pilot ratios sit below 0.98" should read |ratio − 1| > 0.02, either side.
  Kurtosis matters as much as the ratio: at kurtosis 5 a row passes with 0.891 at R = 3,600 (I
  recomputed this), and AUTOC rows with log n top weights are the likely heavy-tailed ones. The
  declaration should state the R move for an inflated pilot kurtosis too.
- **Cell S truth accuracy.** State a quadrature or Monte Carlo error bound for the per-replicate
  truth (for example ≤ 1% of the row SE) and its cost. Truth needs the population quantile of a
  24-term spline in 3-D for each of 3,600 replicates.
- **Ratios I checked.** By a 4-million-draw Monte Carlo of law H, the fixed-cut / quantile IF SD
  ratios are 1.011 / 1.242 / 1.714 at q = 0.1 / 0.5 / 0.9, which confirms the plan. I could not
  reproduce EconML's "1.59 at q = 0.1": a naive fixed-threshold Qini IF gives 3.2. The design test
  must derive it from `utils.py`'s actual formula, or the plan must drop the number.

### 13. MINOR: two citations whose role is misread

Location: 4.2; 7 clusters.

- `dominant_failure` (`iterative.py:216`) summarizes failures across folds for `_solve_by_fold`. A
  pooled fluctuation should raise from its own `Fluctuation.failure`.
- `FEW_CLUSTER_THRESHOLD` (`_inference_status.py:81`) is the Student-t reference threshold. Reusing
  it as the "points only" threshold gives it a second meaning. Declare a named guard, or cite it as
  a borrowed number.

### 14. MINOR: the log-ratio refusal has no trigger

Location: 7.

Problem: a TOC is always on the difference scale, and a log-ratio curve is a valid ranking score.
Say what input raises the refusal. A route 2 log-ratio curve should be accepted as a score, with Γ
on the difference scale. If the refusal exists only for a hypothetical `scale="log_ratio"`
argument, CLAUDE.md says not to keep a refusal that only names an absent keyword. Drop it, and
state the scale in the docs.

### 15. MINOR: method checklist gaps

Location: 8.

Add:

- a row in `docs/technical-reference/evidence.md` (instrument × estimand);
- a row in `docs/technical-reference/index.md` (what the method was validated against);
- a row in `method-evidence/index.md`;
- the API page and export for `TargetingCurve`;
- the `tests/prose-report.md` ledger;
- the `descriptions.py` entry (listed).

Check that adding `"targeting_curve"` to `CURVE_OPERATIONS` (`assessment.py:695`) also wires the
`curve.assess(...)` dispatch with `split=` and `compare=`, and that `deterministic=True` holds
because the draws are seeded by `random_state`. `EXAMPLE_TARGETS` needs it only if the method
joins the task spine.

### 16. MINOR: convention checks for the comparators and weights (open question 5)

Location: 10 comparators; 7 weights.

- **grf's AUTOC and ties.** If grf's AUTOC index or tie handling differs from the (2.9) double sum
  by O(log n / n), record it as a closed-form convention difference. Do not loosen rtol 1e-10.
- **Weights, before grf runs.** Add an exact unit test that integer weights equal row
  duplication. Duplicates create ties, so this also exercises block averaging. This pins the
  weighted convention independently of grf.
- **grf R fixture.** Put one weighted subject in it, so the follow-up PR gets a
  matching-implementation row. The weighted configuration stays `experimental`.

## Open questions

| # | answer |
| --- | --- |
| 1 | D1 accept; D2 accept; D3 accept for interior points (experimental) and for areas only with finding 5's rewrite; D4 accept with finding 3's correction. The section 1 fallback is not triggered. |
| 2 | Per the brief, cite only what was read. Until someone reads the JASA text, `references.md` cites arXiv:2111.07966v2 and arXiv:1905.05389v6 with their locators and a note that the journal numbering was not checked. The local thread should confirm the JASA locators before the docs land. This does not block implementation. |
| 3 | Irrelevant to eligibility: D1 qualifies as a natural extension on its own. Do not cite Bhattacharya (1974), or Yang (1981, *JASA* 76:658-662, linear functions of concomitants, another likely source), until someone reads them. |
| 4 | See finding 7: keep it as a declared guard that withholds the interval rather than refusing the call; points below the measured floor of 100 are experimental. |
| 5 | See finding 16: an integer-weight = duplication exact test now, and a weighted grf subject in the R queue. Weights stay experimental. |
| 6 | `truth_varies_by_replicate` is a record-level flag (`tests/studies/evidence/performance.py:174`, `properties.py:589`, `failures.py:424`). Set it on the one record. Constant-truth cells read estimate − truth, whose spread is the estimates' spread exactly, so their verdicts do not change. Cell S then reads the error spread, which is the conditional-on-training variance the half-sample SE estimates. A separate record is not needed. |
| 7 | Yes. `econml_dynamic_dml/generate_parity_fixture.py` already supports a venv route: `PARITY_ENVIRONMENT` set to a sentence describing how the environment was built, and `test_structural_econml_parity.py:126` only forbids "unrecorded". Install the hash-pinned `requirements.txt` with `--require-hashes` under Python 3.13 (cp313 wheel) in a fresh venv. Record the route, and keep the Dockerfile for the local route. EconML is not installed in the project venv, and no library or test may import it. |
