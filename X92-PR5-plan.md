# X92 PR-5 plan amendment: targeting curves (TOC, cumulative gain, AUTOC, Qini)

Revision 2, 2026-11-07. Amends `X92-plan.md` section 5.1 and fixes each of its open choices
against `X92-sources.md`. Base: cleverly-tmle main fd2bfb5e. Code locators below are on that
commit. Revision 1 (1a993ce) was reviewed (`X92-PR5-plan-review.md`, APPROVE WITH CHANGES: D1, D2
and D4 accepted, D3 accepted with a rewrite of its area argument, the linear-remainder reading
agreed). This revision applies the review; the "Remediation" section at the end maps each finding
to its change. The review asked for a second review only if the cell list changes beyond its
findings 3 and 4; it does not (cells B and K are the ones those findings propose). PR-5 starts
after PR-1 (the `cleverly.plotting` core) has merged.

## 1. Decisions at a glance

| question (5.1 draft) | decision | basis |
| --- | --- | --- |
| estimator | a TMLE: one pooled fluctuation of the ATE fit's cross-fitted outcome regression along a fixed-dimension clever covariate, one column per reported weighting of the CATE; reported values are substitution estimates | TMLE first (AGENT-BRIEF); the plug-in equals the paper's estimator with targeted scores (4.2) |
| auxiliary one-step | the AIPW score form of the same estimator (Yadlowsky et al. eq (2.8), (2.9)), used by the half-sample bootstrap and for comparator parity; never reported | grf and EconML use this form |
| estimand of the cut | the score's own quantile in the evaluation rows, ties broken at random (grf's averaging) | sources 1.2, App A.2 |
| grid | declared, finite, increasing, in (0, 1]; default q = 0.1, 0.2, ..., 1.0 (grf); q = 1 has no interval on the TOC view (TOC(1) ≡ 0), while G(1) = ATE carries the ATE's; a grid point with fewer than 50 rows in its top fraction reports its point with the interval withheld and a note, and a point with fewer than 100 rows (the smallest count a cell measures) is `experimental` | grf default; 50 is a declared guard of ours with no source (`TARGETING_MIN_TOP_ROWS`); 100 is the measured floor (review finding 7) |
| areas | AUTOC and the Qini RATE over all n ranks, not over the grid | eq (2.9), grf |
| routes | route 1: an external score column (the `assess_score` declaration). Route 2: a declared split of a curve the user fitted. Fold average: refused | sources, "Route 1", "Route 2", "Cross-fitted estimand" |
| inference | half-sample bootstrap SE, no rescaling, Wald interval θ̂ ± z σ*; default 2,000 draws | Lemma 4, Cor 5 |
| fixed-q points, band, ties, one-sided | the table in 5.7; the review accepted D1 and D2, so the fallback (points with no interval and no band) is not used | 5.2 to 5.5; review |
| known mechanism (`treatment_probabilities=`) | computed; `supported` in cell K's configuration | Assumption C's known-propensity case; cell K |
| weights, clusters, missing outcomes, multi-arm pair | computed, labelled `experimental`; fewer than 40 clusters (`TARGETING_MIN_CLUSTERS`) gives points only | grf code only; no study cell |
| a ratio-scale score | accepted as a ranking; every estimand stays on the difference scale | the TOC is defined on the difference scale (section 7) |
| repeats > 1, `target_weights=True`, a dose | refused with reasons (section 7) | no source; see 7 |
| paired comparison, V8 group effects | differences from one set of draws (section 6) | Sec 7, grf; linearity |

## 2. Estimands

Data are iid units (Y, A, W) with binary A, or the declared pair (t, r) of a multi-arm treatment.
τ(W) = E[Y^t − Y^r | W], ATE = E τ(W). S = s(W) is the priority score, a fixed function for the
analysis (section 3). All estimands are on the difference scale. Write u(W) for the rank position
of a unit in the population ranking by decreasing S, with ties broken by an independent uniform
draw. u is then Uniform(0, 1), and F_S⁻¹ is not needed.

| name | definition | reference line | source |
| --- | --- | --- | --- |
| TOC(q) | E[τ \| u ≤ q] − ATE, for q on the grid; TOC(1) = 0 | 0 | Def 2, eq (2.2); ties App A.2 eq (A.1) |
| cumulative gain G(q) | q · E[τ \| u ≤ q], so G(q) − q · ATE = q · TOC(q); G(1) = ATE | q · ATE | sources 1.1 convention check; Imai and Li PAPE_p (2.1) |
| AUTOC | ∫₀¹ TOC(q) dq | 0 | Ex 2 |
| Qini RATE | ∫₀¹ q · TOC(q) dq | 0 | Ex 3 |
| group effect g_k | E[τ \| q_{k−1} < u ≤ q_k] = (G(q_k) − G(q_{k−1})) / (q_k − q_{k−1}), with q_0 = 0, for declared group edges that lie on the grid; default quintiles | the ATE | linearity of G |

**Tie rule.** Under random tie-breaking a tied block that straddles the cut contributes the share
of it that falls inside the top fraction, at its mean effect. This is Yadlowsky et al. eq (A.1)
and grf's rule ("using the average DR.scores within each tied group"). Within a tied block every
estimator replaces the score Γ_i by the block's mean. The TOC is then linear in q across an atom.

**Estimators as weighted means.** In the evaluation sample of n rows, sort by decreasing S. Give
row i the fractional membership m_q(i) ∈ [0, 1] in the top fraction, with Σ_i m_q(i) = nq
exactly: 1 above the cut, 0 below, and the fractional share for the row or tied block at the cut
(grf's "fractional observation"; the paper's (2.8) takes ⌊nq⌋ rows, which differs by O(1/n)).
With ranks k = 1, ..., n and block averaging:

| quantity | weight c(i) on Γ_i in (1/n) Σ_i c(i) Γ_i |
| --- | --- |
| TOC(q) | m_q(i)/q − 1 |
| ATE | 1 |
| AUTOC | H_n − H_{k−1} − 1, H_j the harmonic numbers (from (2.9) with α ≡ 1; Prop 8 states it as H_n − H_{nt} − 1, so the implementation pins the index by an exact test against the double sum of (2.9)) |
| Qini | (n + 1 − 2k)/(2n) (from (2.9) with α(u) = u) |

At a tied block each weight is replaced by its mean over the block (App A.2, last sentence of
sources 1.2). With observation weights, positions are cumulative weight mass instead of k/n and
the sums are weighted (grf's `estimate_rate`). That configuration is experimental (section 7).

## 3. Where the score comes from

**Route 1, an external score.** `IdentifiedEffect.targeting_curve(column, computed_from=...,
score_kind="external")` takes a study column fitted on other rows. It reuses the three checks of
`assess_score` (`study.py:4639-4669`): `SCORE_KIND_REFUSAL` (`:3751`), `SCORE_INPUTS_REFUSAL`
(`:3762`) and `SCORE_IN_SAMPLE_REFUSAL` (`:3772`, the `effect_curve:` prefix and the registry of
in-sample curves). PR-5 moves them into one private helper that both methods call. This is the
setting of Yadlowsky et al. Sec 2 ("our n samples will only be used to evaluate S", results
"conditional on S") and Imai and Li Sec 3.

**Route 2, a declared split.** `curve.diagnostics.targeting_curve(split=0.5, random_state=...)`
on an `EffectCurveResult` (projection TMLE or EP). Units (whole clusters on a clustered fit, as
`CurveDiagnostics._folds`, `_curve_assessment.py:356-367`) go to the training part by
`random_state`. The producing estimator is refit there as in `_out_of_fold` (`:379-392`:
`estimator.refit(data.subset(train), ...)`, then `.effect_curve().predict(...)` on the evaluation
rows). The ATE fit that supplies Γ uses the evaluation rows only, with the producing fit's
learners, so the inference is route 1 on the evaluation part (Yadlowsky et al. Secs 5-7). The
summary and the V7 subtitle say "the curve fitted on a 50% training split, evaluated on the other
n_eval rows", which is not the curve fitted on all rows.

**Fold average, refused.** `split=` accepts a fraction in (0, 1) only. An integer or `"cross_fit"`
raises `CapabilityError` (`invalid_declaration`): "The average over folds of fold-specific
targeting curves is a property of the learning algorithm. Its only source (Imai and Li 2023,
Section 4) covers completely randomized experiments with difference-in-means scores, and no
result covers doubly robust scores from estimated nuisances." Alternative: `split=0.5`.

## 4. The estimator

### 4.1 Inputs

Both routes end in a private `targeting_fit(fit, data, scores, grid, groups, ...)` in a new
`src/cleverly/targeting_curves.py`. `fit` is the single ATE `TMLEResult` on the evaluation rows,
built as `assess_score` builds it (`study.py:4683-4688`, pair from `_resolve_pair`,
`effect_modification.py:567`). It reads:

- the initial cross-fitted outcome regression `fit.nuisance.outcome` (an `InitialFit` on the
  [0, 1] scale, `_nuisance.py:590`), its `scaler` (`:591`) and the propensity (`:589`);
- the truncation `fit.config.g_bounds` and `missingness_bound`, as `assess_score` passes them;
- the targeting settings `fit.estimator.targeting_spec()` (`estimators/tmle.py:5155`);
- the one-step scores from `_pseudo_outcomes` (`effect_curves.py:649-692`): Γ = D_t − D_r.

### 4.2 The targeting step

Build the p weight vectors of section 2 for each score (K grid points below 1, the ATE, AUTOC,
Qini; p = 12 for the default grid, 23 with a second score, which shares the ATE column). They
depend on S and n only, never on Y or A. Stack them as the n × p weight matrix C.

**Reduction to a basis of the column span.** The columns of C are often linearly dependent. On a
score with few distinct values every column is constant within a tie block (block averaging makes
it so), so the p columns span at most (number of blocks) dimensions: on cell D's five atoms the
twelve default columns lie in a five-dimensional span, and q = 0.1, 0.2 and 0.3 all reduce to
combinations of 1{atom 1} and 1{atom 2}. On a continuous score the AUTOC and Qini columns lie
close to the span of the decile steps. Passed as they are, these columns make the Newton Hessian
singular or near-singular, which `solve_fluctuation` reports as `singular_hessian`
(`fluctuation/iterative.py:79-108`; the pinv fallback at `:1335-1339`), so any tree-based or
rounded score would end in a targeting failure. The fluctuation therefore runs along an
orthonormal basis B (n × r) of the column span of C, from a thin SVD of C that keeps the singular
values above a declared relative tolerance, `TARGETING_SPAN_RTOL = 1e-10` times the largest.
Every retained direction has unit norm and is orthogonal to the others, so the Hessian's
conditioning no longer depends on how collinear the original columns were. Solving the r score
equations on B solves them for every column of C in the retained span, so the identity below
holds for all p quantities; a column's component outside the span is at most the tolerance times
the largest singular value, and the implementation reports its size.

Stack B as the numerators b_a of shape (n, K_arms, r) (b_t = B, b_r = −B, other arms 0) and pass
them as `msm=` to `effect_modification_submodel` (`fluctuation/submodel.py:1212-1289`), which
forms H_l = b_l (1{A = t} − 1{A = r})/(g Π). H uses the same truncated g (`fit.config.g_bounds`)
and the same Π bound (`missingness_bound`) as Γ, or the identity breaks. Solve with
`solve_submodel` (`estimators/targeting.py:544-612`) from the initial fit, with the fit's
observation weights and observed mask. This is a pooled fluctuation, as the C-TMLE derivative
step does from a fitted nuisance (`estimators/_ctmle_derivative.py:208`). Read each quantity as a
substitution estimate, (1/n) Σ c_j(i) (Q*_t − Q*_r)(W_i) on the outcome scale (`scaler`). The
reported `TargetingCurve.ate` is the fluctuation's own ATE column (c ≡ 1), not the input fit's
targeted ATE, which differs from it slightly; then TOC(q) = top-fraction mean − ATE holds exactly.

The score equation P_n[H_l Δ (Y − Q*)] = 0 for every basis column makes each plug-in equal
(1/n) Σ c_j(i) Γ*_i, with Γ* the AIPW score built from Q*: the TMLE is the paper's estimator (2.8),
(2.9) with Γ* for Γ, up to solver tolerance. The shipped stopping rule ends Newton at a score norm
well above 1e-8, so in production the plug-in and the Γ* form differ by at most that tolerance
(the docs say so); the exact unit test runs with a tight-tolerance targeting spec.

What targeting adds is range. On a binary outcome τ ∈ [−1, 1], so the plug-in top-fraction mean
Ĝ(q)/q, a mean of Q*_t − Q*_r over the top fraction, stays in [−1, 1], and the plug-in TOC(q),
which equals (1 − q)(top mean − rest mean), stays in [−2(1 − q), 2(1 − q)]. The one-step's top
mean can leave [−1, 1] with small propensities. A TOC(0.1) above 1 is in range and is no witness.

Non-convergence raises the pooled fluctuation's own failure (`Fluctuation.failure`,
`fluctuation/iterative.py:448`, with `describe_failure` at `:530`) as the shipped targeting
failure. (`dominant_failure`, `:216`, summarizes failures across folds for `_solve_by_fold` and is
not used here.) `target_weights=True` is refused, because every row loads several columns, which
`weighted_form` (`submodel.py:1536`) cannot carry.

## 5. Inference

### 5.1 The half-sample bootstrap

Draw B half-samples of ⌊n/2⌋ rows without replacement (⌊G/2⌋ whole clusters on a clustered fit,
grf's `boot_grf`) from a `random_state` stream. The nuisances are not refit (grf, sources 1.6).
Each draw recomputes ranks, cuts, tie blocks and weights on its rows and evaluates every reported
quantity from Γ* (D4). σ* is the SD of the draws, with no rescaling (Lemma 4), and the interval is
θ̂ ± z_{1−α/2} σ* (Cor 5). Default B = 2,000 (grf 200, the paper's applications 10,000); the Monte
Carlo CV of σ* is then about 1.6%. Areas report the two-sided p-value 2Φ(−|θ̂|/σ*), as the paper's
tables do. AUTOC and the Qini RATE are published results (Theorem 3, Lemma 4, Corollary 5;
Corollary 7 for the Qini, Proposition 8 for the AUTOC).

**Which interval each row carries.** A `toc` row carries the interval of TOC(q); q = 1 has none,
because TOC(1) ≡ 0. A `gain` row carries the interval of G(q) itself, with influence function
q ψ_q + q(Γ − ATE) (ψ_q the TOC's from D1), and G(1) = ATE carries the ATE's interval. An interval
on Ĝ(q) read against the estimated line q · ATÊ is not the inference for "beats random", which is
q · TOC(q). The V7 gain view therefore draws the TOC interval scaled by q and placed on Ĝ(q) (the
uncertainty of the gap to the line), and its caption says so; the G(q) interval is in the frame.

### 5.2 D1: the TOC at a fixed q, a continuous score at the cut

Claim: θ̂(q) − TOC(q) = P_n ψ + o_P(n^{−1/2}), with ψ as in sources 1.4,
ψ = 1{S ≥ s_q} Γ/q − E[τ | S ≥ s_q] − μ(s_q)(1{S ≥ s_q} − q)/q − (Γ − ATE), μ(s) = E[τ | S = s].
Conditions: F_S has no atom at s_q and is strictly increasing through 1 − q there (a unique
quantile, no gap in the support of S at s_q); μ is continuous at s_q on the support of S;
Var(Γ | W) bounded; Theorem 3's Assumption C for the scores. "No atom at s_q" can be checked
approximately in sample (the `tied_cut` flag). The unique quantile and the continuity of μ at s_q
are law conditions that no data check can confirm, and the contract states them as such: without
them the limit is not normal, as at an atom's edge (5.4). Steps:

1. **Scores.** Replace Γ* by the oracle score. The weight m̂_q/q is bounded by 1/q, so the
   cross-fitted product-rate argument of Assumption C applies unchanged; the targeting update is
   D4. This is the base result's own argument.
2. **Indicator class.** {1{S ≥ s} Γ : s ∈ ℝ} is a VC class times one square-integrable function,
   so it is Donsker. With ŝ_q → s_q (unique quantile) and no atom, P[(1{S ≥ ŝ_q} − 1{S ≥ s_q})² Γ²]
   → 0, and asymptotic equicontinuity (van der Vaart 1998, Lemma 19.24) gives
   (P_n − P)[1{S ≥ ŝ_q} Γ] = (P_n − P)[1{S ≥ s_q} Γ] + o_P(n^{−1/2}). The fractional row adds O(1/n).
3. **Mean term.** P[1{S ≥ ŝ_q} Γ] = q E[τ | S ≥ s_q] + μ(s_q)(P(S ≥ ŝ_q) − q) + r, with
   |r| ≤ |P(S ≥ ŝ_q) − q| · sup over s between ŝ_q and s_q of |μ(s) − μ(s_q)| = o_P(n^{−1/2}) by
   continuity of μ at s_q.
4. **Quantile.** P_n m̂_q = q exactly, so P(S ≥ ŝ_q) − q = −(P_n − P) 1{S ≥ s_q} + o_P(n^{−1/2}) by
   the class of step 2. No density of S is needed, because only P(S ≥ ŝ_q) enters, never ŝ_q.
5. **Collect** (linearity): the three linear terms give ψ. The ATE term is the shipped one.
6. **Bootstrap.** Lemma 4 needs only this expansion: a half-sample is an iid sample of size n/2
   with the same expansion, and the finite-population CLT of the binomialized draw (App B.3, the
   paper's own argument) gives the conditional limit.

Judgment: steps 2 to 4 are the textbook expansion of a mean above a sample quantile (the
expected-shortfall argument), standard empirical-process and quantile steps; none needs a new
limit theorem. No source records an objection: the paper asserts the result (Ex 1; Sec 8), and its
proof's gap is only that Assumption E needs a smooth weight. It qualifies. **Recommendation: ship,
`supported` in the configurations the study measures**, with the four conditions in the contract.
Bhattacharya (1974), *Ann. Statist.* 2(5):1034-1039, on induced order statistics, may publish this
result, as may Yang (1981), *JASA* 76:658-662, on linear functions of concomitants; neither is
**read**, and nothing cites either until someone reads it. Neither bears on eligibility: D1
qualifies as a natural extension on its own (review, open question 3).

### 5.3 D2: the sup-t band over the grid

Claim: with grid points q_1 < ... < q_K < 1, each meeting D1, the band θ̂_k ± c* σ*_k, where c* is
the ⌈(1 − α)(B + 1)⌉-th order statistic of max_k |θ̃_bk − θ̂_k|/σ*_k, has asymptotic simultaneous
coverage 1 − α at the grid points. Steps:

1. **Stack.** The K-vector is jointly asymptotically linear (fixed-dimension stack of D1).
2. **Cramér-Wold.** Each linear combination aᵀθ̂ is asymptotically linear, so Lemma 4 gives the
   conditional limit N(0, aᵀΣa) of √n aᵀ(θ̃ − θ̂). For conditional laws, convergence of the
   characteristic function in probability for every a gives the conditional limit N(0, Σ) of the
   vector.
3. **Studentization.** σ*_k → σ_k > 0. This excludes q = 1 (TOC ≡ 0) and any grid point whose
   limiting variance is zero; the implementation withholds the band when any σ*_k is 0.
4. **Continuous mapping.** max_k |Z_k|/σ_k of a non-degenerate Gaussian has a continuous
   distribution function, so the empirical quantile of the draws is consistent for its quantile.

Judgment: a fixed-dimension stack, Cramér-Wold and continuous mapping, all standard; it qualifies.
It licenses a band at the grid points only, not over continuous q. **Recommendation: ship, with
the points' status: `supported` when every grid point is, `experimental` when any is (a tied cut,
or fewer than 100 top rows), and withheld when any point's interval is.** The
critical value reuses `studentized_critical_value` (`inference/bootstrap.py:508-543`) with each
column's σ* broadcast over the draws. V7 draws the band as bracket marks at the grid points. The
band is drawn on the TOC view only, where it answers "does targeting beat random at every budget".

### 5.4 D3: ties

Rank by (S, U) with U an independent uniform. The jittered position u is Uniform(0, 1), so the
quantile is unique, and averaging over orderings within a block (App A.2) is exactly E_U of the
jittered estimator. The jittered μ is constant on an atom and jumps at its edges.

- **Cut strictly inside an atom.** With probability → 1 the sample cut stays in that atom, and the
  estimator is a smooth function of five sample means (mass and Γ-sum above the atom and in it,
  plus P_n Γ for the ATE): the delta method, standard.
- **Cut at an atom's edge.** The estimator switches between two linear forms whose influence
  functions differ by the jump in μ; the limit is not normal. Data cannot tell this from an
  interior cut.
- **Areas, score with finitely many values.** Both block-averaged area weights are smooth
  functions of the empirical block masses. For the Qini the weight of a block occupying ranks
  k_first to k_last is (n + 1 − (k_first + k_last))/(2n). For the AUTOC it is the block average of
  −log(k/n) − 1, up to O(log n / n) (the harmonic numbers' O(1/k) departures from the logarithm,
  averaged over a block of order n rows). Each area is then a smooth function of finitely many sample means (block masses and block
  Γ-sums), which is the delta method. That is standard, and it is what cell D measures.
- **Areas, continuous score with atoms.** A score that has atoms and also many distinct values is
  covered only by the paper's statement that random tie-breaking "extends immediately" (App A.2),
  which comes with no proof. Theorem 3 applies to the jittered estimator on the augmented unit
  (W, U), but passing to its average over U needs √n times the remainder to be uniformly
  integrable, an extra moment condition that nobody can check for the AUTOC's unbounded top
  weights. This plan does not lean on it.

**Recommendations.** Areas on a score with finitely many values keep the untied status, on the
finite-support argument above (cell D measures them); `natural-extension-verdicts.md` records that
basis. Areas on a score that has atoms and more than n/10 distinct values in the evaluation rows
are `experimental`, with the reason "the tie rule for a continuous score with atoms rests on the
source's unproved statement"; a score has atoms here when some tie block holds at least 1% of the
evaluation rows (a declared guard, `TARGETING_ATOM_SHARE`, with no source). Of the two choices the
review allowed (supported on the source's statement, or experimental), this plan takes the
conservative one, because missing theory blocks the claim it affects. A grid point whose cut falls
inside a tied block ships its interval `experimental`: "valid when the population cut falls
strictly inside the mass of one score value, not at its edge; the data cannot tell the two
apart". The summary lists per grid point whether the cut is tied and the block share above it. The
interior-cut derivation is this plan's own (sources 1.4 left ties open).

### 5.5 D4: bootstrapping the targeted scores

The draws use Γ* held fixed, and the full-sample TMLE equals the Γ*-form exactly (4.2), so the
draws are centered at the reported value. Γ* = Γ(Q̂ + ε̂ᵀH) differs from a cross-fitted AIPW score
only through the fixed-dimension ε̂. Its contribution to θ̃ − θ̂ is (P*_half − P_n)[c ∂Γ/∂ε] (ε̂ − ε̄)
= O_P(n^{−1/2}) · o_P(1), a finite-dimensional nuisance and continuous mapping step. The
full-sample influence function carries P[c ∂Γ/∂ε](ε̂ − ε̄), which vanishes because
E[∂Γ/∂ε | W] = 0 when g is correct. It is standard.

**When Q̂ is inconsistent, only with a known mechanism.** With g known
(`treatment_probabilities=`), ε̂ has a nonzero limit ε̄, the TMLE's influence function is
c Γ(Q̄_∞ + ε̄ᵀH) − θ, and the draws of Γ* carry exactly that score. The TMLE and the one-step then
differ at first order (both are consistent, but their influence functions differ), so the half-sample
SE must be built from Γ*, not Γ. With an estimated g this does not hold: Assumption C's product
rate fails, and the influence function gains a g-estimation term that the no-refit half-sample
bootstrap does not carry. That case is not claimed. Cell K measures the known-mechanism case and
is the cell in which a defect in the targeted scores (a sign on ε, the wrong g in H, Γ built from
Q̂ instead of Q*) is visible; with correctly specified nuisances ε̂ = O_P(n^{−1/2}) and such a
defect hides at o_P(n^{−1/2}). **Recommendation: adopt.**

### 5.6 Linear-remainder audit

The remainder does **not** have the linear-remainder form. The estimator conditions on S, which
is external (route 1) or fixed given the training part (route 2), never an index estimated from
the evaluation rows' g_n or Q̄_n. The cut's term μ(s_q)(1{S ≥ s_q} − q)/q is first order, part of
ψ, and captured by re-cutting in each draw. The nuisance remainder, (1/n) Σ c(S_i) times a product
of the g and Q̄ errors, is second order under Assumption C because c is a fixed function of S. The
pattern **would** appear for a score fitted on the evaluation rows, which is refused
(`SCORE_IN_SAMPLE_REFUSAL`, route 2's split). Cell S is the estimated-index cell, and its
in-sample control makes the term visible (section 10).

### 5.7 What ships

| quantity | theory | status in measured configurations | otherwise |
| --- | --- | --- | --- |
| AUTOC, Qini (untied, or a score with finitely many values) | published (Thm 3, Lemma 4, Cor 5, 7, Prop 8); finite-support ties D3 | supported | experimental |
| AUTOC, Qini, continuous score with atoms | the source's unproved statement (App A.2) | experimental | |
| TOC(q), G(q) at an untied cut with at least 100 top rows | D1 + D4 (accepted) | supported | experimental |
| TOC(q), G(q) with 50 to 99 top rows | D1 + D4 | experimental | |
| TOC(q), G(q) with fewer than 50 top rows | | point only, interval withheld with a note | |
| TOC(q), G(q) at a tied cut | D3 | experimental | |
| band over the grid | D2 | supported when every grid point is supported | experimental when any point is; withheld when a σ* is 0 or any point's interval is withheld |
| paired area differences | published (Sec 7; grf) | supported | experimental |
| paired point differences, group effects | D1 + linearity | as the points | as the points |
| one-sided test or band | none | not shipped | |

## 6. Paired comparison and group effects

`compare=` takes a second external column, evaluated on the same rows (both routes), with its
own declaration `compare_computed_from=`. All three checks of section 3 (`SCORE_KIND_REFUSAL`,
whose `score_kind="external"` declaration covers both scores, `SCORE_INPUTS_REFUSAL` and
`SCORE_IN_SAMPLE_REFUSAL`) run on the compare column as on the primary one. Both scores get
weight columns in one fluctuation, sharing the ATE column, and the basis reduction of 4.2 runs on
the joint matrix. Each draw computes both, and the SD
of the per-draw differences is the SE of TOC_A(q) − TOC_B(q), AUTOC_A − AUTOC_B and Qini_A − Qini_B
(grf, `rank_average_treatment.R:237`, `251`). V7 draws the difference as a second panel with
pointwise intervals, a 0 line and no band. Group effects g_k are differences of G at grid points
from the same draws. V8 plots them against the mean score in each group (a descriptive x), with
the 45-degree line when S predicts the effect on the same scale. `CurveCalibration`
(`_curve_assessment.py:403-455`), whose bins rank out-of-fold refits, stays descriptive.

## 7. Compositions

| composition | handling | reason |
| --- | --- | --- |
| sampling weights | computed with mass positions (section 2); `experimental` | grf code only; the steps are standard (weights as data of iid units), but no cell measures it |
| clusters | half-samples of clusters, folds by cluster; `experimental`; fewer than `TARGETING_MIN_CLUSTERS` = 40 clusters: points only | grf `boot_grf`; cluster as the unit; no cell. `TARGETING_MIN_CLUSTERS` is a named guard of its own with no source; it borrows the number 40 from `FEW_CLUSTER_THRESHOLD` (`_inference_status.py:81`), which is the Student-t reference threshold and keeps that one meaning |
| missing outcomes | Γ and H carry Δ/Π, as `_pseudo_outcomes` does; `experimental` | no cell |
| multi-arm | the declared pair (t, r) of the `ConditionalContrast`, via `_resolve_pair`; one curve per call; `experimental` | indicator reduction; no cell (EconML draws every arm against the lowest) |
| known mechanism (`treatment_probabilities=`) | computed; `supported` in cell K's configuration (binary treatment, continuous outcome, iid unweighted complete rows), `experimental` otherwise | the paper's RCT case and Assumption C's known-propensity case; cell K (5.5) |
| a ratio-scale score | accepted: a route 2 log-ratio curve, or any column on any scale, is a valid ranking score; Γ and every estimand stay on the difference scale, and the docs say so | a ranking needs only the order of S; no refusal, because no input could trigger one (the methods take no `scale=`) |
| repeats > 1 | refused: "the curve ranks one set of scores from one cross-fitting split; a median over repeated splits of a whole curve has no reviewed joint law, and no study measures it" | as `COMPOSITION_GAPS["repeats above 1"]` (`effect_modification.py:80`) for the projection |
| a continuous or vector treatment | refused with `COMPOSITION_GAPS["a continuous or vector treatment"]` | no pair of arms |
| `target_weights=True` | refused (4.2) | |
| fold average (`split` not a fraction) | refused (section 3) | |

## 8. Public API and the method checklist

**Entry points.** `IdentifiedEffect.targeting_curve(column, *, computed_from, score_kind=None,
compare=None, compare_computed_from=None, grid=None, groups=5, n_half_samples=2000, alpha=0.05,
random_state=None, **overrides)` (route 1, beside `assess_score`).
`CurveDiagnostics.targeting_curve(*, split=0.5, compare=None, compare_computed_from=None,
grid=None, groups=5, n_half_samples=2000, alpha=0.05, random_state=None)` (route 2,
`curve.diagnostics.targeting_curve(...)`); its `compare` column is read from the producing study
through `identified_effect`, as `assess_score` reads it, and an engine fit refuses it. `groups` is
an integer (equal groups with edges on the grid) or edges on the grid. Both return
`TargetingCurve`.

**`TargetingCurve`** (frozen dataclass in `targeting_curves.py`, fields documented under
`Parameters`): `score`, `compare`, `route` (`"external"` or `"split"`), `n_train`, `n_eval`,
`grid`, `estimates` (a long dataframe: `score` (the name, or `"A - B"`), `quantity` (`toc`, `gain`,
`group_effect`, `autoc`, `qini`), `q`, `estimate`, `std_error`, `lower`, `upper`, `band_lower`,
`band_upper`, `rows_in_top`, `tied_cut`, `tie_share`, `status`, `status_reason`), `ate` (the
fluctuation's own ATE column, 4.2), `critical_value`, `n_half_samples`, `alpha`, `status`,
`status_reason`, `backend`, `fit` (repr and compare off). The curve-level `status` is the worst
of its rows' statuses, and its `status_reason` lists every row reason that applies. Methods:

- `to_frame()`: `estimates` in the study's backend, one row per estimate, as
  `ScoreAssessment.to_frame` (`effect_curves.py:635-646`).
- `summary(detail="short")`: `targeting_curve_summary` in a new `_summary/_targeting.py`, built
  like `score_assessment_summary` (`_summary/_effect_curve.py:247-300`). Header: the question
  ("how much treating by <score> first gains over treating at random"), the estimand, the score's
  source with sizes, the method ("half-sample bootstrap, 2,000 draws"). Tables: the areas, then
  the TOC per grid point with interval and band; `"full"` adds gain, group effects, differences
  and p-values. Notes: support label and the per-row reasons (tied cuts, top fractions under 100
  rows, withheld intervals under 50 rows), route 2's reading, "the band holds at the grid points
  only", and on the gain view what its drawn interval covers (5.1). New words go into `cleverly._summary.vocabulary`.
- `plot(view="toc")`: calls `cleverly.plotting.targeting(self, view=...)` (V7; views `"toc"`,
  `"gain"`, `"difference"`). V8's interval version is `cleverly.plotting.calibration(curve)`.

**Support label.** `TARGETING_MEASURED` and `targeting_status(...)` in `targeting_curves.py`, after
`EP_MEASURED` and `ep_status` (`estimators/ep.py:472`, `479`). A curve is `supported` when its
configuration is a measured one (route 1 or 2; binary or continuous outcome, the binary one with
a continuous score measured by cell B; binary treatment; iid, unweighted, complete outcomes; an
estimated propensity or a known mechanism (cell K); repeats 1; cross-fitted with the default
folds) and every row it reports is `supported`. A row is `experimental` at a tied cut, with fewer
than 100 rows in its top fraction, or, for an area, on a continuous score with atoms (5.4). The
curve is otherwise `experimental`, with every reason that applies. `EXEMPT_STUDIES` (`_support_rows.py:4868`) gains `"targeting-curves"`: "A targeting
curve is no fit of a point row; `TARGETING_MEASURED` records what the study licenses."

**Capability row.** `_capability("targeting_curve", "effect_modification", execution="refit",
cost="expensive", accepts_random_state=True, deterministic=True, ...)` in the curve block of
`assessment.py` (`:607-695`); `CURVE_OPERATIONS` (`:695`) gains `"targeting_curve"`. The PR checks
that this also wires the `curve.assess(...)` dispatch with `split=` and `compare=`, and that
`deterministic=True` holds because the draws are seeded by `random_state` (a test fits twice with
one seed and compares the frames). `EXAMPLE_TARGETS` changes only if the method joins the task
spine, which this PR does not propose.

**Validation grid row** (`docs/technical-reference/method-evidence/validation-grid.md`):
"targeting curves (TOC, cumulative gain, AUTOC, Qini)". Canonical-implementation cell: "R `grf`
`rank_average_treatment_effect` (pending)". Paired cell "0/0", with the label "Python property
evidence, with comparator runs pending" until grf runs. Limits cell: binary treatment, two
outcome families, iid unweighted complete-outcome rows, GLM learners, an estimated or a known
propensity, no weights, clusters, missing outcomes or multi-arm pairs measured, band at the grid
points only.

**Documentation.** A "Targeting curves" section in `docs/technical-reference/conditional-effects.md`
(estimands, the 4.2 identity, the inference with D1 to D4 and the D1 conditions, refusals, status),
the study page `method-evidence/targeting-curves.md`, rows for D1 to D4 in
`natural-extension-verdicts.md` (D3's row records the finite-support basis for areas with ties
and the `experimental` label for continuous scores with atoms), and Yadlowsky et al. and Imai and
Li in `docs/references.md`. Until someone reads the JASA texts, `references.md` cites
arXiv:2111.07966v2 and arXiv:1905.05389v6 with the locators used here and a note that the journal
numbering was not checked; the local thread confirms the JASA locators before the docs land, and
this does not block implementation. The docs state that every estimand is on the difference scale
whatever the score's scale. A short user-guide subsection after `assess_score` in
`docs/user-guide/conditional-effects.md`, with the reader review.

**Checklist rows.** A row in `docs/technical-reference/evidence.md` (instrument × estimand), a row
in `docs/technical-reference/index.md` (what the method was validated against), a row in
`docs/technical-reference/method-evidence/index.md`, the API page and the public export of
`TargetingCurve`, the `tests/prose-report.md` ledger refreshed with `python -m tests.prose
--update` and each retained finding judged, and the `descriptions.py` entry (section 10).

**Eligibility statement** (for the roadmap row): AUTOC and Qini by the established-method route
(Yadlowsky et al. Thm 3, Cor 5, 7, Prop 8). The fixed-q points, the grid band, the tie rule at an
interior cut, the paired point differences and the group effects by the natural-extension route
(D1 to D4, linearity). The TMLE form is the paper's estimator with targeted scores (4.2, D4).
grf is the acceptance comparator for the score form, and it is pending.

## 9. Tests (fast tier, `tests/unit/test_targeting_curves.py`)

| test | check | witness or mutation that must fail |
| --- | --- | --- |
| exact finite-support law | W1 ∈ {0, ..., 4}, W2 ∈ {0, 1}, known g and Q̄, S with atoms; a frame whose empirical law is the law, true nuisances injected; TOC, G, AUTOC, Qini and group effects equal hand-computed truths (rtol 1e-12) | witnesses: μ(s_q) ≠ ATE at two grid points, a tied block straddling q = 0.3, nonzero areas. Mutations beyond a floor of 1e-6: ascending ranks, the "S ≥ cut" tie rule, H_k for H_{k−1} in the AUTOC weight, an uncentred Qini weight |
| weight identities | AUTOC and Qini weights equal the double sums of (2.9) (rtol 1e-12); tie-averaged weights equal the average over all 720 orderings of a 6-row example | |
| TMLE identity | with a tight-tolerance targeting spec, each plug-in equals its Γ* form (rtol 1e-8); `TargetingCurve.ate` is the fluctuation's ATE and TOC = top mean − ATE exactly | witness: a misspecified initial Q̄ (ε̂ ≠ 0, one-step and TMLE differ by more than 1e-4); mutations: the AUTOC column dropped from the submodel; untruncated g in H only (Γ keeps `g_bounds`) |
| basis reduction | on a D-like law with p larger than the number of tie blocks, the reduced fluctuation converges, and with exact collinearity it solves all p score equations (rtol 1e-8); the reported out-of-span component is below `TARGETING_SPAN_RTOL` | mutation: skip the reduction, which must raise the targeting failure (`singular_hessian`) |
| range | on a binary outcome with propensities near the bound, the TMLE top-fraction mean Ĝ(0.1)/0.1 stays in [−1, 1] and |TOC(0.1)| ≤ 2(1 − 0.1) | witness: the one-step top-fraction mean leaves [−1, 1] on the same frame |
| weights as duplication | integer observation weights give exactly the estimates of the frame with each row duplicated that many times (rtol 1e-12); the duplicates create tie blocks, so block averaging is exercised | mutation: positions by row count instead of weight mass |
| half-sample, exact | n = 8, all 70 half-samples: the SD of the half-sample ATE equals the finite-population closed form; clustered draws hold ⌊G/2⌋ whole clusters; seeded draws reproduce | a fixed full-sample cut changes σ* of TOC(0.5) on a law with μ(s_q) far from the mean above the cut |
| band | c* equals `studentized_critical_value` on the stored draws; q = 1 excluded; band ⊇ pointwise; withheld when a σ* is 0 | |
| paired | the difference SE is the SD of per-draw differences | independent draws for the second score change it on two correlated scores |
| refusals and labels | each refusal of sections 3 and 7 with its reason, including an in-sample `compare=` column (`SCORE_IN_SAMPLE_REFUSAL`) and a compare column without `compare_computed_from=` (`SCORE_INPUTS_REFUSAL`); grid rules (outside (0, 1], unsorted, group edges off the grid); a grid point with fewer than 50 top rows keeps its point and withholds its interval and the band, with a note, and the call does not refuse; a point with 50 to 99 top rows, a tied cut, and an area on a continuous score with atoms are `experimental` with their row reasons; each departure of section 7 sets `experimental`; the curve status is the worst row status; a known-mechanism fit in cell K's configuration is `supported`; a log-ratio route 2 curve is accepted as a score | |
| summary and frame | header facts, columns (with the per-row `status` and `status_reason`), decimals, notes; `to_frame` in pandas and polars; two fits with one `random_state` give equal frames (`deterministic=True`) | |
| docstring examples | the three public objects, n = 500 on route 1 and n = 1,000 with `split=0.5` on route 2 (so q = 0.1 holds 50 rows and no interval is withheld), explicit learners, `n_half_samples=200`, rounded output | |

The plotting tests of V7 and V8 (reference at 0 on the TOC view and at q · ATE on the gain view,
with the wrong-convention mutation; band marks only at grid points; on the gain view the drawn
interval is the TOC interval scaled by q and placed on Ĝ(q), with a mutation that draws the G(q)
interval instead) live in PR-1's test module.

## 10. The registered study `targeting-curves`

Files: `tests/studies/targeting_curves.py` (laws, exact truths by quadrature, groups,
`design_numbers()`, `StudyRecord`), `tests/studies/targeting_curves_properties.py`,
`tests/studies/targeting_curves_pilot.py` with its CSV, `tests/canonical/targeting_curves/
regenerate.py` (the red-cell reading in its docstring), the design test
`tests/unit/test_targeting_curves_design.py`, registry and `descriptions.py` entries. Format,
helpers and rules follow `tests/studies/conditional_projection.py` (`Group`, `calibration_row_pass`,
`type_i_pass_probability`, `power_cell_pass_probability`, the pilot and pooled ratios,
`design_numbers`), with `publication_policy="gated"`.

**Laws.** W ~ U(−1, 1)³, g(W) = expit(0.5 W1 − 0.5 W2 + 0.25 W3). Continuous laws:
Y = 0.5 W1 − 0.5 W2 + W3 + A τ(W) + σ ε, ε ~ N(0, 1). Binary laws: Q̄(a, W) = expit(−0.2 + 0.4 W2
+ a(0.3 + 1.2 W1)). Learners: correctly specified spline GLMs per arm, as the conditional-
projection `spline` learner, and a logistic treatment model, with 5-fold cross-fitting, in every
cell except K. Cell K passes g as `treatment_probabilities=` (a known mechanism) and fits the
outcome by a deliberately misspecified main-terms GLM per arm, so that ε̂ → ε̄ ≠ 0 (5.5); the
design test computes ε̄ and requires it to be far enough from 0 that K's control is detected with
probability ≥ 0.90. All fits use B = 2,000 half-samples. `StudyRecord.truth_varies_by_replicate`
is set on the study's one record (`tests/studies/evidence/performance.py:174`): constant-truth
cells read estimate − truth, whose spread is the estimates' spread exactly, so their verdicts do
not change, and cell S reads the error spread, the conditional-on-training variance the
half-sample SE estimates.

| cell | law | n | R | gated rows (calibration: 99% SE-ratio interval in [0.93, 1.07] and 99% coverage interval in [0.92, 0.98]) | fails when |
| --- | --- | --- | --- | --- | --- |
| H (primary) | continuous, τ = 1 + W1, σ = 0.25, S = W1 + 0.5 W3 | 2,000 | 3,600 | TOC at q = 0.1, 0.5, 0.9; AUTOC; Qini; top and bottom quintile group effects; band joint coverage (99% interval in [0.92, 0.98]) | the cut or the ranks are not recomputed; the band is not simultaneous |
| C | H's draws, second score S_B = W1 + 1.5 W3 | 2,000 | 3,600 (shared) | TOC_A − TOC_B at 0.1 and 0.5; AUTOC and Qini differences | the pairing is lost |
| B | binary, S = W1 + 0.5 W3 (τ depends on W1, so TOC ≠ 0) | 2,000 | 3,600 | TOC at q = 0.1, 0.5, 0.9; AUTOC; Qini | the D1 quantile term, the logistic fluctuation or the bounded range is wrong on a binary outcome |
| K | continuous, known g (H's g passed as `treatment_probabilities=`), τ = 1 + W1 + W1 W3, σ = 0.25, S = W1 + 0.5 W3; initial outcome fit main terms per arm (misspecified) | 2,000 | 3,600 | TOC at 0.5; AUTOC; Qini | the targeted scores are wrong (a sign on ε, the wrong g in H, Γ from Q̂ instead of Q*) |
| P | continuous, τ = 1 + β W1, σ = 1, S as H, β fixed by the design test so that the band's exact-law power is 0.90 | 1,000 | 800 | power: the band excludes 0 at some grid point, 99% lower end ≥ 0.80 | the band has no power |
| U | binary, S = W3 (τ does not depend on W3, so TOC ≡ 0) | 2,000 | 3,600 | TOC at 0.1, 0.5; AUTOC; Qini; band type-I (99% upper end ≤ 0.10) | noise reads as targeting gain |
| N | continuous, τ ≡ 1, σ = 0.5, S as H | 2,000 | 3,600 | AUTOC; Qini; band type-I | the band over-rejects where every term vanishes |
| D | binary, S = round(2 W1)/2 (atoms at shares 1/8, 1/4, 1/4, 1/4, 1/8; every grid cut strictly inside an atom) | 2,000 | 3,600 | TOC at 0.2, 0.5; AUTOC; Qini | the tie rule is wrong |
| S | H's law, n = 4,000 split 0.5; the curve is a 24-term spline projection TMLE fitted on the training half; truth per replicate by quadrature over that fitted function | 2,000 eval | 3,600 | TOC at 0.1, 0.5, 0.9; AUTOC; Qini | the split leaks |

**Controls** (each must fail; each shares its cell's fits except the in-sample control, which
needs its own fit of the curve on the evaluation rows, budgeted below; the design test declares
detection probability ≥ 0.90 for every control, and the pilot measures each displacement):

| control | cell, rows | mutation | what it can show |
| --- | --- | --- | --- |
| fixed cut | H, TOC at 0.5 and 0.9 | each draw reuses the full-sample cut and divides by its own count above it (the fixed-threshold variance) | the quantile term matters: the population SD ratio of the fixed-threshold to the quantile influence function on H is 1.24 at q = 0.5, 1.71 at 0.9 and 1.01 at 0.1, which carries no control row |
| fixed ranks | H, AUTOC | each draw keeps the full-sample rank weights | the ∫ w dτ term of Theorem 3 matters (displacement from the design test) |
| pointwise joint | H, the grid | the pointwise intervals read jointly | the band's widening is needed (p0 from the exact covariance) |
| unpaired | C, AUTOC difference and TOC difference at 0.1 | independent draws per score | pairing matters (positive correlation of the two scores' draws) |
| whole tied block | D, TOC at 0.2 | the rule S ≥ cut | the tie rule (q = 0.2 then reads the top 0.375) |
| in-sample score | S, TOC at 0.1 and AUTOC | the curve fitted on the evaluation rows themselves | the estimated-index term of 5.6 |
| untargeted draws | K, TOC at 0.5 and AUTOC | the draws use the one-step Γ while the TMLE is reported | D4 matters: with ε̄ ≠ 0 the one-step and TMLE influence functions differ, so the SE of the draws is that of the wrong estimator (displacement is the SD ratio of the two, computed by the design test) |

The fixed-cut ratios come from a 4-million-draw Monte Carlo in this session, which the review
reproduced (1.011 / 1.242 / 1.714 at q = 0.1 / 0.5 / 0.9); the design test recomputes them by
quadrature. The review's rough estimate for the whole-tied-block control on D at q = 0.2 is a
shift of about 0.5 to 0.6 SD, coverage about 0.91 and detection close to 1; the design test
computes it. If the in-sample control's pilot detection is below 0.90, the S curve gets a richer
basis before the declaration, which records why; the positive S rows then move with it, and the
declaration records that too.

**Cell S truth accuracy.** The per-replicate truth needs the population quantile of the fitted
24-term spline under W's law, and the TOC above it, for each of 3,600 replicates. It is computed
on a fixed 2^20-point scrambled Sobol set over U(−1, 1)³ shared by all replicates. The design test
bounds its error by recomputing 20 replicates on 2^22 points and requires the largest difference
to be at most 1% of the row's pilot SE. Cost: about 0.1 s per replicate, 0.1 CPU-hours.

**Sizing.** 34 gated calibration rows (H 7, C 4, B 5, K 3, U 4, N 2, D 4, S 5), one
joint-coverage row, two type-I rows, one power row and eleven control rows. Under perfect
calibration (`calibration_row_pass`, se_cv 0.1, kurtosis 3) a row passes with probability 0.997
at R = 3,200 and 0.9991 at 3,600; the family-wise rate over the 34 positive rows is 0.903 and
0.968 (0.990 at R = 4,000). R = 3,600 is still the smallest multiple of 400 meeting both floors;
the design test recomputes these numbers. P runs at R = 800: it passes with probability about 1
at a true power of 0.90 and 0.9966 at 0.87 (at R = 400 it would pass with 0.9989 at 0.90 but 0.867
at 0.87, too narrow a margin for a sup-t band whose finite-sample power can sit a few points below
its exact-law value). At an SE ratio of 0.97 a row passes with 0.81 at 3,600 (0.92 at 4,800).
Before the declaration, never after a verdict: if any pilot ratio has |ratio − 1| > 0.02, on
either side, the design moves to R = 4,800; if any pilot kurtosis exceeds 4 (at kurtosis 5 a row
passes with only 0.891 at R = 3,600, and the AUTOC rows with their log n top weights are the
likely heavy-tailed ones), the design test recomputes `calibration_row_pass` at the pilot's
kurtosis and moves to the smallest multiple of 400 meeting both floors.

**Pilot.** 800 replicates per group on its own stream: SE ratio, its SE, SE CV and kurtosis per
calibration row, each control's displacement and detection probability, cell P's rejection rate,
cell K's ε̂, seconds per fit. The design test reads it.

**Comparators.** Neither blocks the merge (Theory and comparators).

- **grf (R, the study's pending reference).** `rank_average_treatment_effect.fit` with
  `DR.scores` = cleverly's one-step Γ, `priorities` = S, `q` = the grid, both targets, R = 2,000,
  on committed subject rows of H, D and C, plus one weighted subject, so that the follow-up PR
  gets a matching-implementation row for the weighted convention (the weighted configuration
  stays `experimental`). Point rows (grid TOC, AUTOC, QINI, paired differences) are a matching
  implementation on identical scores (rtol 1e-10). If grf's AUTOC index or tie handling differs
  from the (2.9) double sum by O(log n / n), the row records it as a closed-form convention
  difference, computed exactly; rtol 1e-10 is not loosened. SE rows compare two half-sample
  bootstraps within the Monte Carlo tolerance of B = 2,000 per side. TMLE against grf is a
  different-estimator row on the 0.15 SD paired-difference margin. It runs in the local R queue,
  and a follow-up PR registers it (`pending_reference`).
- **EconML 0.17.0 (Python parity fixture)** in `tests/canonical/econml_drtester/`, built like
  `econml_dynamic_dml/` (hash-pinned requirements, committed fixture, unit test
  `test_targeting_econml_parity.py`). In the cloud it is built without Docker by the venv route
  that `econml_dynamic_dml/generate_parity_fixture.py` already supports: a fresh Python 3.13
  venv, the hash-pinned `requirements.txt` installed with `--require-hashes` (cp313 wheel), and
  `PARITY_ENVIRONMENT` set to a sentence describing how the environment was built (the parity
  test forbids only "unrecorded", `test_structural_econml_parity.py:126`). The Dockerfile stays
  for the local route. EconML is not installed in the project venv, and no library or test
  imports it. `validate.utils.calc_uplift` runs with metric `qini` and
  training predictions set to S, so its thresholds are evaluation percentiles. Its Qini curve
  matches cleverly's one-step q · TOC at those percentiles up to `np.percentile` interpolation
  (an O(1/n) tolerance). Its SE is a related target, the fixed-threshold variance; the design
  test derives the predicted SE ratio from `utils.py`'s actual formula and prints it (revision 1's
  "1.59 at q = 0.1" is dropped: the review could not reproduce it, and a naive fixed-threshold
  Qini influence function gives 3.2). Its TOC (influence function off away from
  TOC = 0, sources 5) and its 5%-95% Riemann area are reported only.

**Budget** (seconds to be measured by the pilot). An ATE fit at n = 2,000 with spline GLMs takes
about 0.3 s (the conditional-projection measurement), the fluctuation and 2,000 draws about 0.2 s,
and S's training refit about 0.5 s more. CPU time: H with C 0.6 h, U, N, D and B 2.0 h, K 0.5 h,
S 1.2 h, the in-sample control's own evaluation-row fits 0.5 h, S truths 0.1 h, P (R = 800) under
0.1 h, the primary phase 0.6 h, control re-draws 0.3 h, pilot 1.0 h; about 7 CPU-hours, or 1.8
hours of wall time on the cloud VM's 4 vCPUs, in the background. Memory stays below 1 GB.

**Red-cell reading** (declared in `regenerate.py` before the run, per AGENT-BRIEF). A red
calibration row is finite-sample only when its SE-ratio interval contains 1, its coverage is
consistent with 0.95 and the diagnosis finds no defect. Every other red is a defect suspect, and
D1 to D4 come first in the diagnosis.

## 11. Questions resolved by the review

1. D1 to D4: D1, D2 and D4 accepted as standard steps; D3 accepted for interior tied cuts as
   `experimental` and for areas with the finite-support rewrite of 5.4; D4 with the inconsistent-Q
   sentence restricted to a known mechanism (5.5). The section 1 fallback is not triggered, so the
   points and the band ship.
2. The JASA texts: `references.md` cites the arXiv versions with their locators and a caveat
   (section 8); the local thread confirms the JASA locators before the docs land.
3. Bhattacharya (1974), and Yang (1981): irrelevant to eligibility; not cited until read (5.2).
4. The 50-row guard: a declared sourceless guard that withholds the interval rather than refusing
   the call; points under the measured floor of 100 rows are `experimental` (sections 1, 5.7, 9).
5. Weights: an exact integer-weight = duplication test now (section 9), a weighted grf subject in
   the R queue (section 10); weights stay `experimental`.
6. Cell S's per-replicate truth: `truth_varies_by_replicate` set on the one record (section 10).
7. EconML without Docker: the recorded venv route (section 10).

## Remediation

Revision 2 against `X92-PR5-plan-review.md` (revision 1 = 1a993ce). "Accepted" means the
reviewer's fix as written.

| finding | change |
| --- | --- |
| 1 (major) rank-deficient fluctuation | Accepted. 4.2 fluctuates along an orthonormal SVD basis of the weight-matrix span (`TARGETING_SPAN_RTOL = 1e-10`); section 9 adds the D-like basis test, the skip-the-reduction mutation and the rtol 1e-8 all-p-equations check. |
| 2 (major) range bound | Accepted. 4.2 states Ĝ(q)/q ∈ [−1, 1] and \|TOC(q)\| ≤ 2(1 − q); the range test checks both, with the one-step top mean leaving [−1, 1] as witness. |
| 3 (major) no cell exercises targeting; D4 overclaims | Accepted with one deviation. 5.5 restricts the inconsistent-Q sentence to a known mechanism and adds the E[∂Γ/∂ε \| W] = 0 step; cell K (known g, misspecified main-terms Q̄, τ with W1 W3, rows TOC 0.5, AUTOC, Qini) and its untargeted-draws control are added; the known mechanism moves to `supported` in K's configuration (sections 1, 7, 8). Deviation: the review says the control is "off-centre". The interval is Wald, θ̂ ± z σ*, with σ* the SD of the draws, so the draws' centre never enters it. The control is detected through the SE instead: with ε̄ ≠ 0 the one-step and TMLE influence functions differ, so the draws carry the wrong variance. The design test computes that SD ratio and requires detection ≥ 0.90, choosing K's law for it. |
| 4 (major) binary outcome with continuous score unmeasured | Accepted. Cell B added (binary, S = W1 + 0.5 W3, n = 2,000, five rows); sizing now 34 rows, family-wise 0.968 at R = 3,600 (0.990 at 4,000), R unchanged; the support label names B. |
| 5 (major) D3 areas argument | Accepted, taking the review's second option. 5.4 replaces the uniform-integrability step with the finite-support delta-method argument (the Qini and AUTOC block weights). Areas on a score with finitely many values stay `supported`. Areas on a continuous score with atoms (some block ≥ 1% of rows, `TARGETING_ATOM_SHARE`, and more than n/10 distinct values) are `experimental`, because the only basis is the source's unproved sentence. D3's interior-cut count is corrected to five sample means. |
| 6 (minor) P on a knife edge | Accepted. P runs at R = 800; the pilot reports P's rejection rate. |
| 7 (minor) 50-row guard | Accepted. Declared sourceless guard `TARGETING_MIN_TOP_ROWS`; below 50 rows the interval and band are withheld with a note (no refusal); 50 to 99 rows are `experimental`; docstring examples use n = 500 (route 1) and n = 1,000 with `split=0.5` (route 2). |
| 8 (minor) curve vs row status | Accepted. `estimates` gains `status` and `status_reason`; the curve status is the worst row; the summary prints per-row reasons. |
| 9 (minor) G(1) and gain intervals | Accepted. 5.1 says what each row's interval covers (G(q) with IF q ψ_q + q(Γ − ATE); q = 1 interval-free on the TOC view only); the V7 gain view draws the TOC interval scaled by q on Ĝ(q), with a plotting mutation. |
| 10 (minor) compare declarations | Accepted, as a second keyword `compare_computed_from=` (not the tuple form); all three checks run on the compare column, with refusal tests. |
| 11 (minor) solver tolerance, ATE, one g | Accepted. Tight-tolerance identity test and the production bound documented; `TargetingCurve.ate` is the fluctuation's ATE column; H and Γ share `g_bounds` and the Π bound, with the untruncated-g-in-H mutation. |
| 12 (minor) design-test details | Accepted. Detection ≥ 0.90 declared for every control; the in-sample control's own fit budgeted, and a basis change moves the positive S rows on record; pilot rule \|ratio − 1\| > 0.02 either side plus a kurtosis rule; S truth by a shared 2^20-point Sobol set with a ≤ 1%-of-SE bound (0.1 CPU-h); the review's ratio check recorded; EconML's "1.59" dropped and derived from `utils.py` in the design test. |
| 13 (minor) misread citations | Accepted. The pooled fluctuation raises from `Fluctuation.failure` (`iterative.py:448`); a named guard `TARGETING_MIN_CLUSTERS` borrows 40 from `FEW_CLUSTER_THRESHOLD`, which keeps its one meaning. |
| 14 (minor) log-ratio refusal | Accepted. The refusal is dropped; a ratio-scale score, including a route 2 log-ratio curve, is accepted as a ranking, and the docs state the difference scale. |
| 15 (minor) checklist gaps | Accepted. Section 8 lists the `evidence.md`, `technical-reference/index.md` and `method-evidence/index.md` rows, the API page and export, the prose ledger and `descriptions.py`; the capability row adds `deterministic=True` with a seeded-reproduction test and the `curve.assess(...)` dispatch check; `CURVE_OPERATIONS` locator corrected to `:695`. |
| 16 (minor) comparator and weight conventions | Accepted. grf AUTOC/tie differences are recorded as closed-form convention differences at rtol 1e-10; an exact integer-weight = duplication unit test; one weighted subject in the grf fixture. |
| open questions 2 to 7 | Resolved as the review answered (section 11). Cell count: B and K added, as findings 3 and 4 propose, so no second review is required. |
