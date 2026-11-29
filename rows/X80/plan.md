# X80 plan: ratio trimming on the hazard path

Rev 1, 2026-11-29

Roadmap X80 (cleverly-tmle `docs/roadmap.md:1524-1529`): `LTMLE` refuses `ratio_trim=` beside
`survival_model="hazard"` (R-d1). This row builds the trim there and removes R-d1. Code is cited
at cleverly-tmle `197a7f5` (main, 2026-11-28).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| `lmtp` 1.5.4 code (GitHub `nt-williams/lmtp` @ f04a2b4, DESCRIPTION `Version: 1.5.4`) | `R/utils.R:41-42` (`trim <- function(x, trim) pmin(x, quantile(x, trim, na.rm = TRUE))`), `R/density_ratios.R:21`, `R/lmtp_control.R:6-9` | the quantile trim of the `n x T` per-node density-ratio matrix, zeros included; the package's shipped `ratio_trim=` follows it (`src/cleverly/longitudinal/ratio_trim.py:1-35`). `lmtp` has no hazard model, so it defines nothing on the hazard path |
| `survtmle` code (GitHub `benkeser/survtmle` @ f973bca, 1.1.3.9000) | `R/censoring_estimate.R:243-246`, `R/treatment_estimate.R:176-182`, `R/survtmle.R:128` | `gtol`: a fixed lower bound on the treatment probability and, separately, on the cumulative censoring survival `G_dC` of the hazard clever covariate. A bound, not a quantile trim |
| `concrete` 1.1.0 code (GitHub `imbroglio-dc/concrete` @ c778933) | `R/formatArguments.R:49, 171-177` | `MinNuisance` (default `5/sqrt(n)/log(n)`): a lower bound on the g-related denominator of the clever covariate. A bound, not a quantile trim |
| package derivation, shipped | `docs/technical-reference/longitudinal-tmle.md:2282-2290` (Ratio trimming, last paragraphs); `tests/studies/_option_trim_law.py:1-17` | the shipped iterated-mean trim's limit remainder $\sum_t P_0[(\tilde R_t - R_t)(Q^*_{t+1} - Q^*_t)]$; the same argument is carried to the hazard EIF in section 2 |
| papers: Moore and van der Laan (2009); Benkeser, Carone and Gilbert (2018); Rytgaard, Gerds and van der Laan (2022); Rytgaard and van der Laan (2024); Cai and van der Laan (2020); Díaz, Williams, Hoffman and Schenck (2023); Petersen et al. (2012); Gruber et al. (2022) | **pending**: requested from the local research thread on 2026-11-29 (`rows/X80/sources.md` when it lands) | the question asked of each: does it define a trim or truncation of the hazard clever-covariate weight, where it is evaluated, and what it says on the estimand, remainder and inference after trimming. Section 2 cites none of them until read; section 9 Q1 says what changes if one does define a trim |

The code read answers the roadmap's audit for software: no package trims the hazard clever
covariates by a quantile. The two hazard packages bound them at a fixed level, which is what
`g_bounds=` already does here.

## 1. Scope

**Ships.** `LTMLE(survival_model="hazard", ratio_trim=q)` and `Targeting(ratio_trim=q)` on a
hazard `CausalStudy`, on every hazard engine the package ships, with the trim rule of the
iterated-mean path unchanged:

- the baseline-treatment engine (`hazard.py`, both `targeting="iterative"` (`per_horizon`) and
  `"one_step"`), single cause and competing risks, `node_bounds=`, `hazard_pooling="pooled"`,
  in sample and cross-fitted;
- the path engine of a treatment at several nodes (X70 (a), `is_multinode`);
- the weighted walk of a first-node modified treatment policy (`target_mtp`);
- the backward pass with covariates after baseline (`hazard_backward.py`, X70 (b1), (b2));
- the hazard working model `msm=` (`target_hazard_msm`, one-step only).

A fit whose trim moves a positive per-node ratio takes `"trimmed_ratio_plugin"` and reports the
point estimate with the plug-in diagnostic, exactly as on the iterated-mean path. F30 still owns
any interval.

**Refused, new text.** A `Separable(...)` regimen beside `ratio_trim=` on the hazard path.
The separable weight multiplies $1/(g\,G_k)$ by a ratio of survival and
cause-specific hazard factors under the two treatment components
(`src/cleverly/longitudinal/separable.py:25-36`, $H_D$ and $H_Y$), which is not a density ratio of an intervened node,
so the `lmtp` rule does not name it, and trimming only the treatment-and-censoring part would be
a rule of this package that no source states. Reason `INVALID_DECLARATION`, matching the IPSI
precedent (`IPSI_RATIO_TRIM_REFUSAL`, `src/cleverly/methods.py:228-233`):

> ratio_trim= trims the per-node density ratios of the treatment and censoring nodes, as lmtp's
> .trim does. A separable regimen's weight also holds a ratio of survival and hazard factors
> under the two treatment components, which is no such ratio, and no source defines its trim.
> Alternative: Fit the separable regimen without ratio_trim= and bound the treatment mechanism
> with g_bounds=, or trim a static, rule or policy regimen.

It is raised where the separable plans are resolved, before any learner, and pinned by its
text in `tests/unit/test_longitudinal_ratio_trim.py`. Verify at implementation that no
iterated-mean separable fit exists (separable regimens are hazard-only); if one does and it
accepts `ratio_trim=`, apply the same refusal there or explain the difference in the plan
remediation.

**Unchanged.** `SurvivalCTMLE` (`collaborative.py:270`) and `SurvivalDRTMLE`
(`drift.py:1275, 1783`) keep their refusals: those are other estimators, owned by X62 and X50.
`IPSI` keeps its refusal. The trim rule itself (entries, zero pattern, type-7 threshold over the
pooled out-of-fold matrix, product of per-node minima, composition with `g_bounds`) is not
changed.

**Out of scope.** An interval after trimming (F30). A data-tuned quantile (X75).

## 2. Theory

### 2.1 Estimand and identification

Unchanged: $\psi_{r,j}(t) = E \sum_a q_r(a \mid W) F_j(t \mid a, W)$ of
`hazard.py:1-20` (and its path and policy forms). The trim changes the estimator, not the
estimand, as on the iterated-mean path.

### 2.2 The trimmed weight

The shipped hazard EIF (`hazard.py:30-44`; Moore and van der Laan 2009, Section 4.1; read
first-hand for X91, `X91-sources.md`) has the clever covariate

$$h^{r,j,t}_l(k, a, W) = w_{r,k}(a, W)\,\kappa^{j,t}_l(k, a, W), \qquad
w_{r,k}(a, W) = \frac{q_r(a \mid W)}{g(a \mid W)\,G_k(a, W)},$$

with $\kappa$ the bracket $1\{l = j\} - (F_j(t) - F_j(k))/S(k)$. The code holds
$w_{r,k}(a) = q_r(a) \cdot$ `inverse[:, k, a]`, with `inverse` $= 1/\mathrm{bound}(g G_k)$ per
level (`hazard.py:1722`), the bounded level cumulative coming from
`mechanism.cumulative_with_unbounded(data, level, g_bounds)` (`estimator.py:4163`).

Write $w_{r,k}(a) = \prod_{s \le k} e_{r,s}(a)$ with the per-node factors

$$e_{r,1}(a) = \frac{q_r(a \mid W)}{g(a \mid W)\,c_1(a, W)}, \qquad
e_{r,s}(a) = \frac{1}{c_s(a, W)}, \ s \ge 2 \ \text{(held design)}.$$

At the observed arm $a = A$ of a unit at risk and uncensored at node $s$, $e_{r,s}(A)$ is
exactly the `lmtp` entry $r_s$ of the shipped trim (`ratio_trim.py:139-193`): treatment and
censoring factor of the node together, with the policy density in the numerator. So the matrix
of observed entries, its zero pattern and the threshold $Q_{q,r}$ are those of `trim_ratios`
(`ratio_trim.py:196`), computed once per regimen over the pooled out-of-fold mechanism, as the
hazard block already does (`estimator.py:7960-7966`).

**The rule.** The trimmed weight is the same function with every per-node factor capped,

$$\tilde w_{r,k}(a, W) = \prod_{s \le k} \min\{e_{r,s}(a, W), Q_{q,r}\},$$

evaluated at every arm $a$ the hazard update moves, then composed with `g_bounds` exactly as the
shipped `_trimmed_cumulative` does (`sequential.py:498-516`): the implied cumulative
$q_r(a)/\tilde w_{r,k}(a)$ takes the bound pair, except that on a cell whose factors were
touched through $k$ a plan with a policy node takes the lower limit only. On a cell no factor
of which was capped, $\tilde w = w$ for every bound pair.

Why it is evaluated at every arm. The hazard TMLE's submodel is
$\eta_l(\epsilon) = \eta_l + \sum_m \epsilon_m h^m_l$ on the hazards at every arm
(`hazard.py:46-51`), so the clever covariate is one function of $(k, a, W)$, read at the
observed arm by the score and at the regimen's arms by the plug-in. The iterated-mean
fluctuation needs the weight at the observed history only, which is why `lmtp`'s rule names only
observed entries; the capped-factor function above agrees with those entries at every observed
arm and keeps the per-node structure of the rule, so it is the direct extension of the rule to
a function of the arm. Section 9 Q2
compares the alternative (an observed-arm loss weight).

Path engine: a path slot $u$ replaces $a$, with $e_{r,s}(u) = q_{r,s}(u_s \mid \cdot) /
(g_s(u_s \mid \bar u_{s-1}, W) c_s(\bar u_s, W))$. MTP walk and backward pass: both already read
the weight at the observed history from `mechanism.cumulative(_with_unbounded)(data, plan, ...)`
(`estimator.py:4197`, `hazard.py:1965-1971`; `hazard_backward.py:1307, 1627`), which applies the
attached trim, so their trimmed weight is the shipped iterated-mean one with no new rule.

### 2.3 Remainder and the limit

For any hazards $\lambda$ with the true mechanism, $\psi(\lambda) - \psi_0 = -P_0 D_{w_0}(\lambda)$
exactly (the hazard term of the EIF is unbiased for the plug-in error when $g$ and $G$ are
true; this is the double-robust identity the shipped untrimmed fit rests on). The trimmed fit
solves $P_n D_{\tilde w}(\lambda^*) = 0$. In the limit $\bar\lambda$,

$$\psi(\bar\lambda) - \psi_0 = P_0\big[D_{\tilde w}(\bar\lambda) - D_{w_0}(\bar\lambda)\big]
= \sum_{k \le t} P_0\Big[(\tilde w_{r,k} - w_{r,k})(A, W)\, R_k
\sum_l \bar\kappa_l(k)\,\big(\lambda_{0,l}(k) - \bar\lambda_l(k)\big)\Big],$$

the hazard analogue of the shipped iterated-mean remainder. It vanishes when the hazards are
correct and does not vanish on the trimmed share otherwise. So the trimmed hazard fit is
consistent when every hazard model is, double robustness is lost on the trimmed share, and with
a correct parametric hazard model the extra term is $O_P(n^{-1/2})$ and omitted from the plug-in
curve. This is the package's step (a direct extension of the shipped derivation), labelled so in
the docs until a source read supplies one.

**Linear-remainder check.** Not of that form: no regression is fitted on an estimated index.
The remainder above is first order in the hazard error, which is why no interval ships, the
same verdict as the iterated-mean trim.

**Inference.** `"trimmed_ratio_plugin"` when any regimen's trimmed share is positive
(`estimator.py:4827-4846`, which reads `mechanism.ratio_trims` and so needs no hazard branch;
verify it is reached from the hazard result assembly). The one-step walk's
$\Sigma = \mathrm{diag}(P_n D_m^2)$ reads the trimmed $D$, since that is the score it solves.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/hazard.py:327-340, 4506-4508` | delete `HAZARD_RATIO_TRIM_ROADMAP`, `HAZARD_RATIO_TRIM_REFUSAL` and the R-d1 raise; drop `ratio_trim` from `refuse_hazard_settings` (and its call at `estimator.py:5817-5825`) |
| `src/cleverly/longitudinal/ratio_trim.py` | new `trimmed_level_weights(data, plan, levels_or_slots, mechanism, trim, g_bounds)`: the per-node factors $e_{r,s}$ at each level or path slot from the unbounded mechanism (the same per-node arrays `_cumulative_with_unbounded` multiplies, `sequential.py:518+`), capped at `trim.threshold`, multiplied, and composed with the bounds through one shared helper factored out of `Mechanism._trimmed_cumulative`, so the two paths cannot drift. Returns `(n, T, n_levels)` per regimen and the touched mask |
| `src/cleverly/longitudinal/hazard.py:1686-1789` (`hazard_inputs`, `_path_inputs`), `HazardInputs` | an optional per-regimen weight array that replaces `q * inverse` in the clever covariate, score, influence, direction and walk terms where it is set; `None` keeps the shipped arithmetic byte for byte |
| `src/cleverly/longitudinal/estimator.py:4084-4300` (`_run_hazard`) | when `mechanism.ratio_trims` is non-empty, build the trimmed weights for the shared walk, `target_regimens` and `target_hazard_msm`; the MTP branch needs no change (its cumulative already reads the trim) beyond a test |
| `src/cleverly/longitudinal/estimator.py:7960-7966` | already attaches the trims in the hazard block; keep, and check the cross-fitted hazard block and the replay path attach the same pooled trims |
| `src/cleverly/longitudinal/separable.py` (plan resolution) | the separable refusal of section 1 |
| `src/cleverly/longitudinal/estimator.py:12520-12780` (truncation replay, `_ratio_trim_curve`) | a hazard replay of a trimmed fit rebuilds the trimmed weights from the draw's mechanism; the replay at the fitted bounds must reproduce the fit (the shipped check). The H25 and H31 replay refusals stay |
| `src/cleverly/_support_rows.py` | point-only rows for the hazard trim (next free `G` id at implementation, `G65` at `197a7f5`), learners pinned to the study's correct parametric hazard learner; every other hazard composition with `ratio_trim=` reads experimental |
| docstrings | `LTMLE`/`Targeting` `ratio_trim` parameter text, `hazard.py` module docstring (one paragraph on the trimmed weight), `ratio_trim.py` module docstring |

## 4. Tests (fast tier)

Exact-law and hand-construction witnesses, in `tests/unit/test_longitudinal_ratio_trim.py`
(hand construction) and a new `tests/unit/test_option_ratio_trim_hazard_witness.py`
(quadrature limits of the study law):

1. **Threshold identity.** On the same panel and mechanism, the hazard fit's `trim_threshold`,
   `trimmed_share` and trimmed cells equal the iterated-mean fit's exactly (same `trim_ratios`).
2. **Observed-arm identity.** For a static regimen, $\tilde w_{r,k}(A)$ of followers equals
   $1/$`cumulative_with_unbounded(data, plan, g_bounds)[1]` of the trimmed iterated-mean fit at
   $10^{-15}$, for bound pairs `(1e-8, 1)`, `(0.01, 1)` and `(0.01, 0.9)`.
3. **Hand construction** on a three-node binary-arm law with declared mechanisms: every factor,
   the capped product at a non-follower's counterfactual arm, and every clever covariate.
   Nonzero witness: the law is built so that at least one non-follower's counterfactual factor
   exceeds $Q_q$ (a check that only reads followers could not see the counterfactual cap).
4. **No-op.** A quantile at which nothing is moved returns the untrimmed fit's estimates and
   influence curves bit for bit, on both algorithms.
5. **Limit.** Quadrature form of the study law: with correct hazards the trimmed fit returns the
   truth at $10^{-8}$; with the W-blind hazard learner the trimmed limit equals the remainder of
   section 2.3 at $10^{-8}$ and exceeds the 0.45 SD floor; untrimmed, the W-blind limit returns
   the truth (double robustness). Both algorithms, single cause and two causes.
6. **Mutation controls**, each must fail check 3 or 5: trim the cumulative product instead of
   the factors; cap only at the observed arm (counterfactual weight untrimmed); threshold from
   followers only or without zeros; drop the censoring factor from $e_{r,1}$; split $e_{r,1}$
   into separate treatment and censoring caps; trim not carried from node 1 to later nodes; the
   full bound pair applied on a touched cell of a policy plan.
7. **Engines.** One fit each through the path engine, the MTP walk, the backward pass and
   `msm=` that moves the estimate under a binding trim, with a mutation that drops the trim
   from that engine's weight failing it; status `"trimmed_ratio_plugin"` on each.
8. **Refusals.** The separable refusal text; R-d1's absence (the old test that pinned it is
   rewritten to fit). `SurvivalCTMLE` and `SurvivalDRTMLE` refusals unchanged.
9. **Sweeps.** `tests/unit/_capability_sweep_support.py` and the plot result matrix: section 6.

## 5. Studies

One new registered study, **`option-ratio-trim-hazard`**, own files (no edit to the registered
`option-ratio-trim`), point-only like its sibling, read against the exact truth (no comparator:
no package trims hazard weights, section 0).

- **Law LH.** $W \sim U(0,1)$; $A \sim \mathrm{Bern}(\mathrm{expit}(-3 + 4W))$ (weak support at
  low $W$); three nodes; retention $c_k = \mathrm{expit}(2.5 + 0.5 W)$; one cause with
  $\lambda(k \mid a, W) = \mathrm{expit}(\alpha_k + \beta W + \gamma a)$. A node-wise logistic
  hazard learner in $(W, A)$ contains the truth. Regimen always-treat, estimand
  $F(3)$, truth by quadrature. A second regimen, never-treat, is reported. $\alpha, \beta,
  \gamma$ are set in the design so the W-blind control's trimmed limit reaches at least 1.5 SD
  at $n = 2{,}000$ (the sibling's controls read 1.90 and 2.43).
- **Cells** (n = 2,000, $q = 0.95$ gated, $q = 0.99$ reported): per-horizon in sample,
  one-step in sample, one-step cross-fitted (5 folds); each with the correct learner (gated:
  bias-equivalent, standardized bias within the sibling's margin) and the W-blind learner
  (control: exact limit at or above 0.45 SD, from check 5).
- **Replicates.** 1,600 per cell as the sibling, confirmed by the sizing helper
  (`repeated_sizing.bias_equivalent_probability`) from a 200-replicate pilot; pass probability
  at least 0.90 per gated cell and computed for the family.
- **Red-cell reading.** A red correct-learner cell with the witness green is diagnosed as a
  finite-sample bias of the trimmed one-step walk before any rerun (decision 2026-10-23).
- **Budget.** Pilot-measured; estimate 3 to 8 CPU-h on 4 cloud cores (hazard fits at n = 2,000,
  T = 3, two learners, three cells). Placement per `guide/studies.md` ("Where a study runs"),
  likely cloud.
- **Not studied, experimental.** Competing risks, `node_bounds=`, pooled hazards, the path
  engine, the MTP walk, the backward pass and `msm=` with a trim: exact-law and engine
  witnesses only (checks 5, 7). The support rows say so.

Design review (Opus medium) before the pilot, per the project instructions.

## 6. Plots and assessment

The option adds no result class, target family, estimand or engine; it adds support-key value
`ratio_trim=True` on hazard rows. Per operation on a trimmed hazard fit:

| operation | verdict |
| --- | --- |
| survival curve plots, forest, estimate tables (`cleverly.plotting`) | supported, point only, as on the iterated-mean trim; the plot result matrix gains a hazard-trim fixture (`tests/unit/test_plotting_result_matrix.py`) |
| plots that need an interval or band | refuse by the status's shipped reason (`"trimmed_ratio_plugin"` raises `CapabilityError`, `docs/technical-reference/inference.md:318`) |
| `longitudinal_truncation_curve()` | supported where the hazard replay is (static and rule regimens on a baseline design): sweeps `g_bounds` at the fitted trim, or `ratio_trim` under the shipped condition; H25 and H31 refusals unchanged |
| support diagnostics (`share_trimmed` column) | supported, same column |
| refutations and sensitivity operations that refit | unchanged: they refit with the fit's own settings, the trim included; the capability sweep adds the kind |
| `SurvivalCTMLE`, `SurvivalDRTMLE`, separable | refused as in section 1 |

KINDS in `tests/unit/_capability_sweep_support.py`: add the hazard-with-trim kind next to the
existing trim kind. The sweep's refusal row for R-d1 is removed.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md` "Ratio trimming" (2195-2290): a hazard
  subsection with the rule of 2.2, the remainder of 2.3 labelled as the package's step, and the
  evidence; delete the R-d1 sentence (2230-2232).
- `docs/technical-reference/scope-and-refusals.md:213, 237`: delete R-d1; add the separable
  refusal row.
- `docs/technical-reference/inference.md:318`: the status applies to hazard fits too.
- `docs/technical-reference/evidence.md:460`: the new study and witnesses.
- new `docs/technical-reference/method-evidence/option-ratio-trim-hazard.md`.
- `docs/roadmap.md`: X80 leaves the open table (98) and its section (1524-1529), joins the
  delivered page.
- `python -m tests.docs_impact --worktree` decides the rest.

## 8. Order of work

1. Local paper read lands (`rows/X80/sources.md`); fold it into sections 0 and 2 (rev 2 if it
   changes anything).
2. Plan review (Opus medium) and remediation.
3. Implementation on cleverly-tmle `claude/project-thread-0era73`, witnesses first.
4. Implementation review and remediation.
5. Study declaration, design review, pilot, declared run, registration.
6. Docs review, PR, merge.

No dependency on X81 or X75. Fix-18 touches the classifier ratio route, not the hazard path.

## 9. Open questions

1. **What if a source defines a hazard-weight trim?** Recommended: if a read source defines a
   different rule (for example a trim of the cumulative weight), keep the `lmtp` per-node rule
   for one meaning of `ratio_trim=` across `survival_model`, and cite the source's rule as an
   alternative in the docs; if a source supplies the remainder argument of 2.3, cite it in place
   of "the package's step".
2. **Clever-covariate form or observed-arm loss weight?** The alternative targets with the
   bracket as covariate and $\tilde w(A, W)$ as a loss weight at the observed arm (the form of
   the MTP walk), which reads the trimmed weight only where `lmtp` defines it. Recommended: the
   clever-covariate form of 2.2. It is the shipped engine's submodel, so a trim that moves
   nothing returns the untrimmed fit bit for bit (check 4), and the trimmed and untrimmed fits
   differ only where the trim binds; the weighted form would change the estimator even at a
   non-binding quantile.
3. **Separable regimens.** Recommended: refuse as in section 1, not build a partial trim.
4. **Support scope.** Recommended: point-only supported rows for the single-cause baseline
   design with the correct parametric hazard learner, in sample and cross-fitted, both
   algorithms; every other hazard composition experimental, as the sibling study pins its
   learners.
