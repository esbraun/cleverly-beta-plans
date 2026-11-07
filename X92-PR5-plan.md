# X92 PR-5 plan amendment: targeting curves (TOC, cumulative gain, AUTOC, Qini)

Revision 1, 2026-11-07. Amends `X92-plan.md` section 5.1 and fixes each of its open choices
against `X92-sources.md`. Base: cleverly-tmle main fd2bfb5e. Code locators below are on that
commit. It needs its own Opus review before implementation. That review must check the four
derivation items D1 to D4 (section 5) and the linear-remainder reading (5.6). PR-5 starts after
PR-1 (the `cleverly.plotting` core) has merged.

## 1. Decisions at a glance

| question (5.1 draft) | decision | basis |
| --- | --- | --- |
| estimator | a TMLE: one pooled fluctuation of the ATE fit's cross-fitted outcome regression along a fixed-dimension clever covariate, one column per reported weighting of the CATE; reported values are substitution estimates | TMLE first (AGENT-BRIEF); the plug-in equals the paper's estimator with targeted scores (4.2) |
| auxiliary one-step | the AIPW score form of the same estimator (Yadlowsky et al. eq (2.8), (2.9)), used by the half-sample bootstrap and for comparator parity; never reported | grf and EconML use this form |
| estimand of the cut | the score's own quantile in the evaluation rows, ties broken at random (grf's averaging) | sources 1.2, App A.2 |
| grid | declared, finite, increasing, in (0, 1]; default q = 0.1, 0.2, ..., 1.0 (grf); q = 1 is the anchor with no interval; each q < 1 needs at least 50 rows in its top fraction | grf default; 50 is a guard of ours (open question 4) |
| areas | AUTOC and the Qini RATE over all n ranks, not over the grid | eq (2.9), grf |
| routes | route 1: an external score column (the `assess_score` declaration). Route 2: a declared split of a curve the user fitted. Fold average: refused | sources, "Route 1", "Route 2", "Cross-fitted estimand" |
| inference | half-sample bootstrap SE, no rescaling, Wald interval θ̂ ± z σ*; default 2,000 draws | Lemma 4, Cor 5 |
| fixed-q points, band, ties, one-sided | the table in 5.7; if the review rejects D1 or D2, the points ship with no interval and no band, with a note, and the areas still ship | 5.2 to 5.5 |
| weights, clusters, missing outcomes, multi-arm pair, known mechanism | computed, labelled `experimental`; fewer than 40 clusters gives points only | grf code only; no study cell |
| ratio scale, repeats > 1, `target_weights=True`, a dose | refused with reasons (section 7) | no source; see 7 |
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
| cumulative gain G(q) | q · E[τ \| u ≤ q], so G(q) − q · ATE = q · TOC(q) | q · ATE | sources 1.1 convention check; Imai and Li PAPE_p (2.1) |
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
depend on S and n only, never on Y or A. Stack them as the numerators c_a of shape (n, K_arms, p)
(c_t = c, c_r = −c, other arms 0) and pass them as `msm=` to `effect_modification_submodel`
(`fluctuation/submodel.py:1212-1289`), which forms H_j = c_j (1{A = t} − 1{A = r})/(g Π). Solve
with `solve_submodel` (`estimators/targeting.py:544-612`) from the initial fit, with the fit's
observation weights and observed mask. This is a pooled fluctuation, as the C-TMLE derivative
step does from a fitted nuisance (`estimators/_ctmle_derivative.py:208`). Read each quantity as a
substitution estimate, (1/n) Σ c_j(i) (Q*_t − Q*_r)(W_i) on the outcome scale (`scaler`).

The score equation P_n[H_j Δ (Y − Q*)] = 0 makes each plug-in equal (1/n) Σ c_j(i) Γ*_i, with Γ*
the AIPW score built from Q*: the TMLE is the paper's estimator (2.8), (2.9) with Γ* for Γ, exactly
up to solver tolerance (an exact test). What targeting adds: every reported value is a contrast of
fitted means, so it stays in the range such a contrast can take; the one-step can leave it
(TOC(0.1) > 1 on a binary outcome with small propensities). Non-convergence raises the shipped
targeting failure (`dominant_failure`, `fluctuation/iterative.py:216`). `target_weights=True` is
refused, because every row loads several columns, which `weighted_form` (`submodel.py:1536`)
cannot carry.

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

### 5.2 D1: the TOC at a fixed q, a continuous score at the cut

Claim: θ̂(q) − TOC(q) = P_n ψ + o_P(n^{−1/2}), with ψ as in sources 1.4,
ψ = 1{S ≥ s_q} Γ/q − E[τ | S ≥ s_q] − μ(s_q)(1{S ≥ s_q} − q)/q − (Γ − ATE), μ(s) = E[τ | S = s].
Conditions: F_S has no atom at s_q and is strictly increasing through 1 − q there (a unique
quantile); μ is continuous at s_q on the support of S; Var(Γ | W) bounded; Theorem 3's Assumption C
for the scores. Steps:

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
result; it is **not read**, and nothing cites it until someone reads it.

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
the points' status: `supported` where measured, `experimental` when any grid cut is tied.** The
critical value reuses `studentized_critical_value` (`inference/bootstrap.py:508-543`) with each
column's σ* broadcast over the draws. V7 draws the band as bracket marks at the grid points. The
band is drawn on the TOC view only, where it answers "does targeting beat random at every budget".

### 5.4 D3: ties

Rank by (S, U) with U an independent uniform. The jittered position u is Uniform(0, 1), so the
quantile is unique, and averaging over orderings within a block (App A.2) is exactly E_U of the
jittered estimator. The jittered μ is constant on an atom and jumps at its edges.

- **Cut strictly inside an atom.** With probability → 1 the sample cut stays in that atom, and the
  estimator is a smooth function of four sample means (mass and Γ-sum above the atom and in it):
  the delta method, standard.
- **Cut at an atom's edge.** The estimator switches between two linear forms whose influence
  functions differ by the jump in μ; the limit is not normal. Data cannot tell this from an
  interior cut.
- **Areas.** Theorem 3 needs μ of bounded variation only (Assumption B). The paper removes the
  no-ties assumption by random tie-breaking without proof. The averaged estimator is E_U of an
  asymptotically linear one, which is linearity when the remainder is uniformly integrable.

**Recommendations.** Areas with ties keep the untied status (cell D measures them). A grid point
whose cut falls inside a tied block ships its interval `experimental`: "valid when the population
cut falls strictly inside the mass of one score value, not at its edge; the data cannot tell the
two apart". The summary lists per grid point whether the cut is tied and the block share above
it. The interior-cut derivation is this plan's own (sources 1.4 left ties open).

### 5.5 D4: bootstrapping the targeted scores

The draws use Γ* held fixed, and the full-sample TMLE equals the Γ*-form exactly (4.2), so the
draws are centered at the reported value. Γ* = Γ(Q̂ + ε̂ᵀH) differs from a cross-fitted AIPW score
only through the fixed-dimension ε̂. Its contribution to θ̃ − θ̂ is (P*_half − P_n)[c ∂Γ/∂ε] (ε̂ − ε̄)
= O_P(n^{−1/2}) · o_P(1), a finite-dimensional nuisance and continuous mapping step. It is standard.
When Q̂ is inconsistent, ε̂ has a nonzero limit, and Γ* is still a valid score with that limit.
**Recommendation: adopt.**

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
| AUTOC, Qini (and with ties) | published (Thm 3, Lemma 4, Cor 5, 7, Prop 8); ties D3 | supported | experimental |
| TOC(q), G(q) at an untied cut | D1 + D4 | supported if the review accepts D1 | points only if rejected |
| TOC(q), G(q) at a tied cut | D3 | experimental | |
| band over the grid | D2 | supported if no tied cut | experimental; withheld when a σ* is 0 |
| paired area differences | published (Sec 7; grf) | supported | experimental |
| paired point differences, group effects | D1 + linearity | as the points | as the points |
| one-sided test or band | none | not shipped | |

## 6. Paired comparison and group effects

`compare=` takes a second external column, evaluated on the same rows (both routes). Both scores
get weight columns in one fluctuation, sharing the ATE column. Each draw computes both, and the SD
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
| clusters | half-samples of clusters, folds by cluster; `experimental`; fewer than `FEW_CLUSTER_THRESHOLD` (40, `_inference_status.py:81`) clusters: points only | grf `boot_grf`; cluster as the unit; no cell |
| missing outcomes | Γ and H carry Δ/Π, as `_pseudo_outcomes` does; `experimental` | no cell |
| multi-arm | the declared pair (t, r) of the `ConditionalContrast`, via `_resolve_pair`; one curve per call; `experimental` | indicator reduction; no cell (EconML draws every arm against the lowest) |
| known mechanism (`treatment_probabilities=`) | computed; `experimental` | the paper's RCT case, not measured here |
| log-ratio scale | refused, `invalid_declaration`: "a targeting curve is defined on the difference scale; no source defines the TOC, RATE or group effects on a ratio scale or gives their influence functions" | sources "Ratio scale" |
| repeats > 1 | refused: "the curve ranks one set of scores from one cross-fitting split; a median over repeated splits of a whole curve has no reviewed joint law, and no study measures it" | as `COMPOSITION_GAPS["repeats above 1"]` (`effect_modification.py:80`) for the projection |
| a continuous or vector treatment | refused with `COMPOSITION_GAPS["a continuous or vector treatment"]` | no pair of arms |
| `target_weights=True` | refused (4.2) | |
| fold average (`split` not a fraction) | refused (section 3) | |

## 8. Public API and the method checklist

**Entry points.** `IdentifiedEffect.targeting_curve(column, *, computed_from, score_kind=None,
compare=None, grid=None, groups=5, n_half_samples=2000, alpha=0.05, random_state=None,
**overrides)` (route 1, beside `assess_score`). `CurveDiagnostics.targeting_curve(*, split=0.5,
compare=None, grid=None, groups=5, n_half_samples=2000, alpha=0.05, random_state=None)` (route 2,
`curve.diagnostics.targeting_curve(...)`); its `compare` column is read from the producing study
through `identified_effect`, as `assess_score` reads it, and an engine fit refuses it. `groups` is
an integer (equal groups with edges on the grid) or edges on the grid. Both return
`TargetingCurve`.

**`TargetingCurve`** (frozen dataclass in `targeting_curves.py`, fields documented under
`Parameters`): `score`, `compare`, `route` (`"external"` or `"split"`), `n_train`, `n_eval`,
`grid`, `estimates` (a long dataframe: `score` (the name, or `"A - B"`), `quantity` (`toc`, `gain`,
`group_effect`, `autoc`, `qini`), `q`, `estimate`, `std_error`, `lower`, `upper`, `band_lower`,
`band_upper`, `rows_in_top`, `tied_cut`, `tie_share`), `ate`, `critical_value`, `n_half_samples`,
`alpha`, `status`, `status_reason`, `backend`, `fit` (repr and compare off). Methods:

- `to_frame()`: `estimates` in the study's backend, one row per estimate, as
  `ScoreAssessment.to_frame` (`effect_curves.py:635-646`).
- `summary(detail="short")`: `targeting_curve_summary` in a new `_summary/_targeting.py`, built
  like `score_assessment_summary` (`_summary/_effect_curve.py:247-300`). Header: the question
  ("how much treating by <score> first gains over treating at random"), the estimand, the score's
  source with sizes, the method ("half-sample bootstrap, 2,000 draws"). Tables: the areas, then
  the TOC per grid point with interval and band; `"full"` adds gain, group effects, differences
  and p-values. Notes: support label and reason, tied cuts, route 2's reading, "the band holds at
  the grid points only". New words go into `cleverly._summary.vocabulary`.
- `plot(view="toc")`: calls `cleverly.plotting.targeting(self, view=...)` (V7; views `"toc"`,
  `"gain"`, `"difference"`). V8's interval version is `cleverly.plotting.calibration(curve)`.

**Support label.** `TARGETING_MEASURED` and `targeting_status(...)` in `targeting_curves.py`, after
`EP_MEASURED` and `ep_status` (`estimators/ep.py:472`, `479`). A curve is `supported` when its
configuration is a measured one (route 1 or 2; binary or continuous outcome; binary treatment;
iid, unweighted, complete outcomes; repeats 1; cross-fitted with the default folds) and no point
it reports carries a tied-cut reason. Otherwise it is `experimental`, with every reason that
applies. `EXEMPT_STUDIES` (`_support_rows.py:4868`) gains `"targeting-curves"`: "A targeting
curve is no fit of a point row; `TARGETING_MEASURED` records what the study licenses."

**Capability row.** `_capability("targeting_curve", "effect_modification", execution="refit",
cost="expensive", accepts_random_state=True, ...)` in the curve block of `assessment.py`
(`:607-690`); `CURVE_OPERATIONS` (`:694`) gains it.

**Validation grid row** (`docs/technical-reference/method-evidence/validation-grid.md`):
"targeting curves (TOC, cumulative gain, AUTOC, Qini)". Canonical-implementation cell: "R `grf`
`rank_average_treatment_effect` (pending)". Paired cell "0/0", with the label "Python property
evidence, with comparator runs pending" until grf runs. Limits cell: binary treatment, two
outcome families, iid unweighted complete-outcome rows, GLM learners, no weights, clusters,
missing outcomes, multi-arm pairs or known mechanisms measured, band at the grid points only.

**Documentation.** A "Targeting curves" section in `docs/technical-reference/conditional-effects.md`
(estimands, the 4.2 identity, the inference with D1 to D4 and the D1 conditions, refusals, status),
the study page `method-evidence/targeting-curves.md`, rows for D1 to D4 in
`natural-extension-verdicts.md`, and Yadlowsky et al. and Imai and Li in `docs/references.md`
(open question 2). A short user-guide subsection after `assess_score` in
`docs/user-guide/conditional-effects.md`, with the reader review.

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
| TMLE identity | each plug-in equals its Γ* form (rtol 1e-8) | witness: a misspecified initial Q̄ (ε̂ ≠ 0, one-step and TMLE differ by more than 1e-4); mutation: the AUTOC column dropped from the submodel |
| range | on a binary outcome with propensities near the bound, the TMLE TOC(0.1) stays in [−1, 1] | the one-step leaves it |
| half-sample, exact | n = 8, all 70 half-samples: the SD of the half-sample ATE equals the finite-population closed form; clustered draws hold ⌊G/2⌋ whole clusters; seeded draws reproduce | a fixed full-sample cut changes σ* of TOC(0.5) on a law with μ(s_q) far from the mean above the cut |
| band | c* equals `studentized_critical_value` on the stored draws; q = 1 excluded; band ⊇ pointwise; withheld when a σ* is 0 | |
| paired | the difference SE is the SD of per-draw differences | independent draws for the second score change it on two correlated scores |
| refusals and labels | each refusal of sections 3 and 7 with its reason; grid rules (outside (0, 1], unsorted, fewer than 50 rows, group edges off the grid); each departure of section 7 and a tied cut set `experimental` with their reasons | |
| summary and frame | header facts, columns, decimals, notes; `to_frame` in pandas and polars | |
| docstring examples | the three public objects, n = 400, explicit learners, `n_half_samples=200`, rounded output | |

The plotting tests of V7 and V8 (reference at 0 on the TOC view and at q · ATE on the gain view,
with the wrong-convention mutation; band marks only at grid points) live in PR-1's test module.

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
projection `spline` learner, and a logistic treatment model, with 5-fold cross-fitting. All fits
use B = 2,000 half-samples.

| cell | law | n | R | gated rows (calibration: 99% SE-ratio interval in [0.93, 1.07] and 99% coverage interval in [0.92, 0.98]) | fails when |
| --- | --- | --- | --- | --- | --- |
| H (primary) | continuous, τ = 1 + W1, σ = 0.25, S = W1 + 0.5 W3 | 2,000 | 3,600 | TOC at q = 0.1, 0.5, 0.9; AUTOC; Qini; top and bottom quintile group effects; band joint coverage (99% interval in [0.92, 0.98]) | the cut or the ranks are not recomputed; the band is not simultaneous |
| C | H's draws, second score S_B = W1 + 1.5 W3 | 2,000 | 3,600 (shared) | TOC_A − TOC_B at 0.1 and 0.5; AUTOC and Qini differences | the pairing is lost |
| P | continuous, τ = 1 + β W1, σ = 1, S as H, β fixed by the design test so that the band's exact-law power is 0.90 | 1,000 | 400 | power: the band excludes 0 at some grid point, 99% lower end ≥ 0.80 | the band has no power |
| U | binary, S = W3 (τ does not depend on W3, so TOC ≡ 0) | 2,000 | 3,600 | TOC at 0.1, 0.5; AUTOC; Qini; band type-I (99% upper end ≤ 0.10) | noise reads as targeting gain |
| N | continuous, τ ≡ 1, σ = 0.5, S as H | 2,000 | 3,600 | AUTOC; Qini; band type-I | the band over-rejects where every term vanishes |
| D | binary, S = round(2 W1)/2 (atoms at shares 1/8, 1/4, 1/4, 1/4, 1/8; every grid cut strictly inside an atom) | 2,000 | 3,600 | TOC at 0.2, 0.5; AUTOC; Qini | the tie rule is wrong |
| S | H's law, n = 4,000 split 0.5; the curve is a 24-term spline projection TMLE fitted on the training half; truth per replicate by quadrature over that fitted function | 2,000 eval | 3,600 | TOC at 0.1, 0.5, 0.9; AUTOC; Qini | the split leaks |

**Controls** (each shares its cell's fits and must fail):

| control | cell, rows | mutation | what it can show |
| --- | --- | --- | --- |
| fixed cut | H, TOC at 0.5 and 0.9 | each draw reuses the full-sample cut and divides by its own count above it (the fixed-threshold variance) | the quantile term matters: the population SD ratio of the fixed-threshold to the quantile influence function on H is 1.24 at q = 0.5, 1.71 at 0.9 and 1.01 at 0.1, which carries no control row |
| fixed ranks | H, AUTOC | each draw keeps the full-sample rank weights | the ∫ w dτ term of Theorem 3 matters (displacement from the design test) |
| pointwise joint | H, the grid | the pointwise intervals read jointly | the band's widening is needed (p0 from the exact covariance) |
| unpaired | C, AUTOC difference and TOC difference at 0.1 | independent draws per score | pairing matters (positive correlation of the two scores' draws) |
| whole tied block | D, TOC at 0.2 | the rule S ≥ cut | the tie rule (q = 0.2 then reads the top 0.375) |
| in-sample score | S, TOC at 0.1 and AUTOC | the curve fitted on the evaluation rows themselves | the estimated-index term of 5.6 |

The fixed-cut ratios come from a 4-million-draw Monte Carlo in this session; the design test
recomputes them by quadrature. The in-sample control needs pilot detection probability ≥ 0.90;
otherwise the S curve gets a richer basis before the declaration, which records why.

**Sizing.** 26 gated calibration rows, one joint-coverage row, two type-I rows, one power row and
nine controls. Under perfect calibration (`calibration_row_pass`, se_cv 0.1, kurtosis 3) a row
passes with probability 0.997 at R = 3,200 and 0.9991 at 3,600; the family-wise rate over the
positive rows is 0.925 and 0.976. R = 3,600 is the smallest multiple of 400 meeting both floors.
P passes with probability 0.9989 at R = 400 at power 0.90. At an SE ratio of 0.97 a row passes with
0.81 at 3,600 (0.92 at 4,800); if the pilot ratios sit below 0.98, the design review moves to
4,800 before the declaration, never after a verdict.

**Pilot.** 800 replicates per group on its own stream: SE ratio, its SE, SE CV and kurtosis per
calibration row, each control's displacement, seconds per fit. The design test reads it.

**Comparators.** Neither blocks the merge (Theory and comparators).

- **grf (R, the study's pending reference).** `rank_average_treatment_effect.fit` with
  `DR.scores` = cleverly's one-step Γ, `priorities` = S, `q` = the grid, both targets, R = 2,000,
  on committed subject rows of H, D and C. Point rows (grid TOC, AUTOC, QINI, paired differences)
  are a matching implementation on identical scores (rtol 1e-10). SE rows compare two half-sample
  bootstraps within the Monte Carlo tolerance of B = 2,000 per side. TMLE against grf is a
  different-estimator row on the 0.15 SD paired-difference margin. It runs in the local R queue,
  and a follow-up PR registers it (`pending_reference`).
- **EconML 0.17.0 (Python parity fixture)** in `tests/canonical/econml_drtester/`, built like
  `econml_dynamic_dml/` (hash-pinned requirements, committed fixture, unit test
  `test_targeting_econml_parity.py`). `validate.utils.calc_uplift` runs with metric `qini` and
  training predictions set to S, so its thresholds are evaluation percentiles. Its Qini curve
  matches cleverly's one-step q · TOC at those percentiles up to `np.percentile` interpolation
  (an O(1/n) tolerance). Its SE is a related target, the fixed-threshold variance, with the
  predicted ratio printed (1.59 at q = 0.1 on H). Its TOC (influence function off away from
  TOC = 0, sources 5) and its 5%-95% Riemann area are reported only.

**Budget** (seconds to be measured by the pilot). An ATE fit at n = 2,000 with spline GLMs takes
about 0.3 s (the conditional-projection measurement), the fluctuation and 2,000 draws about 0.2 s,
and S's training refit about 0.5 s more. CPU time: H with C 0.6 h, U, N and D 1.5 h, S 1.2 h, P
under 0.1 h, the primary phase 0.6 h, control re-draws 0.3 h, pilot 0.8 h; about 5 CPU-hours, or
1.3 hours of wall time on the cloud VM's 4 vCPUs, in the background. Memory stays below 1 GB.

**Red-cell reading** (declared in `regenerate.py` before the run, per AGENT-BRIEF). A red
calibration row is finite-sample only when its SE-ratio interval contains 1, its coverage is
consistent with 0.95 and the diagnosis finds no defect. Every other red is a defect suspect, and
D1 to D4 come first in the diagnosis.

## 11. Open questions for the Opus review

1. D1 to D4 (5.2 to 5.5): accept each as standard steps or reject; a rejected D1 or D2 means the
   section 1 fallback.
2. The JASA texts were not read. Someone with access confirms the locators, or `references.md`
   cites the arXiv versions with that caveat.
3. Bhattacharya (1974) is unread; if it states D1, D1 is published.
4. The 50-row guard per grid point has no source.
5. Weighted areas must match grf's `estimate_rate` convention; no study cell checks weights.
6. Cell S carries a per-replicate truth while the primary (H) has one. Confirm the framework reads
   row truths without `truth_varies_by_replicate`, or give S its own record.
7. Whether the EconML fixture can be built in the cloud without Docker (a recorded venv route).
