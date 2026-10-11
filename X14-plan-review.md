# X14 plan review (rev 1 of the plan)

Reviewer: opus (high effort), 2026-10-06. Read: `AGENT-BRIEF.md`, `X14-plan.md` (incl. Orchestrator
decisions), `_x14_src/` (Moore and van der Laan 2009 math text; Cai and van der Laan arXiv v3 Sections
4.3-5; Rytgaard and van der Laan arXiv v2 Sections 3.1-3.4 and Remarks 1-3; Westling et al. arXiv v2
Section 2.2-2.3), MOSS `R/eic.R`, `R/moss.R`, `R/survival_curve.R`; `survtmle` 1.1.1 `survtmle.R`,
`tmle_hazard.R`, `updateVariables.R`, `hazards_fluctuate.R`, `censoring_estimate.R`; `tmle3`
`Param_survival.R`, `tmle3_Update_survival.R` (X13 copies) and the tmle3/sl3 `DESCRIPTION` files at
the pinned commits (GitHub); `lmtp` 1.5.4 `lmtp_survival.R`, `utils.R`; code at d7727727
(`fluctuation/one_step.py`, `fluctuation/_score.py`, `methods.py`, `longitudinal/estimator.py`
`__init__`) and X13 head 60a978bd (`data.py` `from_time_to_event`, `survival_point.py`,
`point_survival_common.py`, `tests/canonical/point_survival_runner.R`, `survtmle/Dockerfile`);
`tests/canonical/tmle3/Dockerfile`; `docs/roadmap.md` (X14, X6, X22, Eligibility, owners).

## Verified (no change needed)

| claim | verdict | evidence |
| --- | --- | --- |
| EIF and clever covariate of 1.3 | correct | Rytgaard 3.1 bracket $1-\frac{F_l(t_k)-F_l(t)}{S(t)}$ / $-\frac{F_j(t_k)-F_j(t)}{S(t)}$ equals the plan's $1\{l=j\}-\frac{F_j(t)-F_j(k)}{S(k)}$; at $J=1$ it is $S(t)/S(k)$, Moore (11)-(12) up to the risk/survival sign; Moore (15) residual form |
| censoring index | consistent | X13 `from_time_to_event`: event first at a tied grid time, censored at $g_j$ means observed through node $j$, so $G_k=\prod_{s\le k}c_s=P(C\ge g_k)=$ Moore's $\bar G(t_-)$. `survtmle` `censoring_estimate.R` lags `t` by one before `cumprod`, the same quantity |
| multinomial submodel | correct | at $J=1$, $\lambda(\epsilon)=\operatorname{expit}(\operatorname{logit}\lambda+\epsilon h)$ is Moore (10); the score in $\epsilon_m$ at 0 is $\sum_l h^m_l(dN_l-\lambda_l)$ per at-risk row |
| `tmle3` `Param_survival` | matches Cai (2)-(3) | `hk = -(cf_pA*Ikt)/(pA*SA_c(k-1)) * S(t)/S(k)`, `SN = cumprod(1-pN)` is $P(T>t)$ |
| MOSS not paired (Q2) | confirmed | `survival[,t]` is $P(T\ge t)$ (`hazard_to_survival` shifts by one), `psi_n = colMeans(survival)` is $P(T\ge k)$, and `one_t(k)` uses `S[,k]/S[,t]` for `t in 1:k`: the correct covariate for $P(T\ge k)$ is `S[,k]/S[,t+1]` for $t\le k-1$. MOSS is off by the factor $1-\lambda_t$ and adds a nonzero $t=k$ term. M2 is the right mutation |
| Rytgaard (4)-(7), Remark 2 | read correctly | direction $\Sigma^{-1}P_nD/\lVert P_nD\rVert_\Sigma$; Remark 2 takes $\hat\sigma^2$ at the **initial** estimator (see F5) |
| Westling Theorem 2 on a fixed finite grid | applies | with $T=T_n$ finite, (A) and the mesh condition are trivial and (B)-(C) reduce to strict increase; under strict increase the projection is the identity with probability tending to one |
| seeds 20261070-72 | unused | grep over all beta worktrees' `src`/`tests` and plan files: only `X14-plan.md` |
| RM36 `band-finite-sample` not closed by X14 (Q10) | agree | its red cell's law has treatment at two nodes and `L2`; (c) changes no SE or critical value |

## Findings

### F1. HIGH. The S-mono window is infeasible under the plan's own variance, and contradicts R2

Evidence. For adjacent horizons, $\hat F(3)-\hat F(2)\approx\Delta+P_n(D_3-D_2)$. With the efficient
IC, $D_3-D_2$ is dominated by the node-3 event term $\frac{1\{A=1\}R_3}{gG_3}(dN_3-\lambda_3)$, so
$\sigma_\Delta^2\approx E[S(2)\lambda_3/(gG_3)]$ and $\Delta\sqrt n/\sigma_\Delta\approx\sqrt{nE[gG_3S(2)\lambda_3]}=\sqrt{\text{expected observed arm-1 events at node 3}}$.
The violation probability is $\Phi(-\sqrt{E_3})$, independent of $n$. The window $[0.20,0.35]$
forces $E_3\in[0.15,0.71]$ events. R2 asks for at least 15 events, which gives $\Phi(-3.9)\approx5\times10^{-5}$.
Worked example ($g=0.5$, $G_3=S(2)=0.8$, $n=2000$): $\lambda_3\approx5.6\times10^{-4}$, about 0.36
events, a hazard at the `alpha` edge $1-0.9995=5\times10^{-4}$ (R2's `bounds_pinned`). Every S-mono
cell (one step, part (a), isotonic, P1) would then read discreteness, not the property.

Required change.
1. Declare the S-mono learners first (misspecified outcome/hazard learner, correct $g$ and $G$), and
   compute $\sigma_\Delta$ from the IC at the **population limits of those learners** on the
   enumerated support (the same machinery the plan uses for control biases). Non-efficient
   per-horizon fits do not cancel across horizons, so the window can be met with many events.
2. Assert in the design test both the window and $E_3\ge15$ per arm.
3. The isotonic prediction: Monte Carlo of PAVA applied to $N(\psi,\hat\Sigma/n)$ over **all**
   reported horizons (PAVA can pool more than two levels), with $\hat\Sigma$ from the same
   limit ICs. The bivariate $(D_2,D_3)$ form is not enough.
4. Fix $\kappa$ by a deterministic rule (window midpoint 0.275). Do not move $\kappa$ to make the
   isotonic prediction pass. Publish the prediction as the cell's expected value. If the
   prediction lies outside the calibration band, declare the cell under `X14-finite-sample`
   before the run. Moving the law until a cell passes buys a pass with the law (brief rule).
5. Declare the expected coverage of the S-mono calibration cells under the misspecified learners
   (IC variance can be conservative with $g$ correct and $Q$ wrong). If the calibration family
   fails over-coverage, route it in the pre-declared policy.

### F2. HIGH. Theorem 1 (iv)-(v) cover the projected-limits band, not the band the plan builds

Evidence. Westling Theorem 1 (iv): if $\theta_0\in[\ell_n,u_n]$ on $T_n$, then
$\theta_0\in[\ell_n^*,u_n^*]$, where $\ell^*,u^*$ are the isotonic projections of the **limits**
(Section 2.1, "corrected bands project both limits"). Plan 2.6 builds "the shipped critical value,
centred at the projected values", i.e. $\theta^*\pm c\hat\sigma$. Plan 1.3 (vi) still claims (iv)
and (v) "without strict monotonicity". That claim does not hold for the centred band. Per
coordinate, a projected estimate can be farther from the truth than the original (truth $(0,1)$,
estimate $(0,-3)$, projection $(-1.5,-1.5)$).

Required change.
- Curve bands on an isotonic fit: per regimen and cause, report $[\operatorname{iso}(\ell),\operatorname{iso}(u)]$
  (both limits projected with the same unit-weight PAVA). Contrasts keep the shipped band. The
  `all_reported` band then covers whenever the unprojected one covers, for every $n$ (Theorem 1 (iv)
  per curve, contrasts unchanged). PAVA preserves order, so the projected estimate lies inside.
- Pointwise intervals: centred at the projected level with the unprojected SE (`lmtp` `ife(1-iso, eif)`
  parity), valid under (vi) strict increase (Theorem 2 and the sentence after Corollary 1).
- Rewrite 1.3 (vi): without strict increase, only (i) for the levels and (iv)-(v) for the
  projected-limits band hold. At a flat region the limit law of the projected level is not
  Gaussian, and "IC unchanged" is a reporting convention, not an asymptotic statement.
- Invariant 3: "the critical value and the SEs never move; curve band limits are projected; contrasts
  are re-derived from projected levels".
- E9 additions: a deterministic property test that the corrected band covers any vector the
  original band covers (random vectors), and that it contains the projected estimate. Add a study
  cell `curve_arm1__simultaneous_band` on the S-mono isotonic fit.

### F3. HIGH. The `tmle3` l2 updater silently returns $\epsilon=0$ in the planned container

Evidence. `tmle3_Update_survival$fit_submodel` (`fit_method="l2"`) calls `glmnet::glmnet` inside
`tryCatch(..., error = function(e) { print(e); rep(0, ncol(H)) })`. glmnet is in neither `tmle3`'s
Imports nor Suggests at `ed72f8a`, and is only in `sl3`'s Suggests at `0e8f2365`.
`tests/canonical/tmle3/Dockerfile` installs with `upgrade='never'` and default dependencies, so
glmnet is almost certainly absent (verify with `requireNamespace("glmnet")` in the image). Two more
silent-zero paths exist. First, `if (fit_lambda == 1)` tests a length-100 vector and errors under R 4.5.2
(the image's R). Second, the retry assigns `lambda_min_ratio` but calls glmnet with `lambda.min.ratio`, so a
retry repeats the same fit. A zero-step updater reports the initial plug-in, and only the
study-level displacement witness would notice.

Required change.
- A new image `tests/canonical/tmle3_survival/Dockerfile` with a pinned glmnet (and the same
  R/tmle3/sl3 pins). Do not edit `tests/canonical/tmle3/Dockerfile`: its hash is gated and
  belongs to a different study.
- The runner asserts `requireNamespace("glmnet")`, captures printed errors
  (`capture.output`/`withCallingHandlers`), and records per replicate: steps with a nonzero
  $\epsilon$, final $\max|P_nD|$ against $1/n$, and whether `maxit` bound. A replicate with zero
  nonzero steps and an unsolved score fails the run.
- Declare before the run how non-converged comparator replicates enter the paired rows. Check on
  the smoke that `maxit x delta_epsilon` exceeds the $\epsilon$ travel the misspecified designs
  need.
- Q5 list adds: k_grid is `1:max(T_tilde)` from the data, so the runner asserts it equals the
  declared grid. Use a learner stratified by `t` for `A_c`, because administrative censoring at
  $K$ contaminates a pooled censoring fit at earlier times.

### F4. MEDIUM-HIGH. `survtmle` hazard runner settings and silent fallbacks

Evidence. The exported `survtmle()` defaults are `tol = 1/sqrt(n)` and `maxIter = 10`
(`survtmle.R` line 193). The `1/n` and `100` defaults belong to the internal `hazard_tmle`, which the
wrapper overrides. Plan 3.4's fallback, "the default `1/n`", is therefore wrong. A `1/sqrt(n)` stop
does not solve the score at $o_P(n^{-1/2})$. `hazards_fluctuate.R` sets
`beta <- 0` with a warning when BFGS fails, and X13's runner wraps every call in `suppressWarnings`.
`Gcomp` is not passed to `hazard_tmle`, so X13's `Gcomp=TRUE` initial-estimate call does not
carry to `method="hazard"`. The plan's `tol = Inf` call is the right substitute. Its loop
`while(any(abs(meanIC) > tol) & ct <= maxIter)` never runs. `survtmle` returns no iteration count.

Required change. Pass `tol` and `maxIter` explicitly. The fallback is an explicit `tol = 1/n`.
Count "Fluctuation convergence failure" warnings per replicate with `withCallingHandlers`, not
`suppressWarnings`. Record convergence as `all(abs(meanIC) <= tol)`. State why the `tol = Inf`
call gives the initial plug-in. Add `gtol = 1e-3`, the `survtmle` bound on $g$, to the declared
unmatched settings beside the `(1-\lambda_{\neg j})` scaled submodel and the `l_j/u_j` bounds.

### F5. MEDIUM. The walk metric must be fixed; "best iterate" and E11 follow from that

Evidence. Rytgaard Remark 2 takes $\hat\sigma^2_{j,k}=P_n D^2$ at the initial estimator. The plan
re-estimates $\hat\sigma_m$ at every step. With a fixed $\Sigma$,
$\frac{d}{d\epsilon}\lVert s\rVert^2_\Sigma=-2s^\top\Sigma^{-1}I\Sigma^{-1}s/\lVert s\rVert_\Sigma\le0$,
so the shipped halving rule ("reject a step that raises the norm") is a valid line search. With a
step-varying $\Sigma$, the candidate and current norms use different metrics. The Euclidean norm of
$s$ has no such sign either, because $I\Sigma^{-1}$ is not symmetric.

Required change. Fix $\Sigma=\operatorname{diag}(\max(\hat\sigma^2_m,\text{floor}))$ at the initial
fit for the whole walk, and store it in `HazardFit`. With norm-monotone acceptance the last iterate
is the best, so drop "best iterate kept", or define "best" by the $\Sigma$-norm. Keep X22 (a) as
the owner of `use_best` for iterative loops. E11 then asserts that the $\Sigma$-norm trace is
non-increasing exactly. It asserts that the log-likelihood is non-decreasing only to a named
tolerance, because a finite Euler step carries an $O(dx^2)$ term and near the root the increments
fall below rounding at loglik $\sim10^3$.

### F6. MEDIUM. "Relative score" is redefined while the plan says "shipped"

Evidence. The shipped `_score.relative_score` divides by `score_scale` = mean $|w h|$ per column.
The plan's stop divides by $\hat\sigma_m$. `validation.score_check` and the diagnostics read the
shipped scale.

Required change. Use the shipped `score_scale`/`relative_score` per target column for the stop,
the reported score, and `converged`. Use $\Sigma$ only for the walk direction and norm. Keep
`tol = 1e-10`, and confirm on the smoke that (a) and (b) reach it on every scenario. The failure rule
of 3.5 already covers the case where they do not.

### F7. MEDIUM. Floating-point claims overreach

- Monotonicity in (b) is exact. Rounding is monotone, and the sums and products have non-negative
  terms and factors. This holds only if every horizon's plug-in mean comes from one vectorised
  reduction over an `(n, T)` array with one order. Say so in `hazard.py`, and keep any per-horizon
  Python loop of `np.average` out.
- "$\sum_j\psi_j(t)=1-\psi_S(t)$ exactly" (1.3), "to 1e-15" (E6) and "`incidence_total()` equals
  ... exactly" (2.7) are not exact. $F_j$ is a cumulative sum and $S$ a cumulative product. Use
  `rtol=1e-12` (the CI trap in the brief), or define the survival view as $1-\sum_j\psi_j$, which
  makes it exact by construction.
- The multinomial bound: clip in softmax-logit space, so that $\sum_l\lambda_l\le1$ survives.
  Clipping each $\lambda_l$ to $[1-\alpha,\alpha]$ and then renormalising breaks the shipped bound.
  State the rule.
- W1: assert that the decrease exceeds a named floor (for example $10^{-6}$), not only `< 0`. Use
  learners with no RNG, so that Linux CI reproduces the seed's witness.

### F8. MEDIUM. Refusals H1-H10: H1 is over-broad and its message is false; H2 is justified

- H1. With treatment at several nodes and **no** post-baseline covariate, a static arm or
  deterministic rule is the baseline construction with the composite indicator "uncensored and on
  regime through $k$". $G_k$ becomes $\prod_{s\le k}c_s\,g_s(d_s)$, the hazard is regressed on
  $(W,\bar A_k)$, and identification is sequential randomisation. This is the Eligibility table's
  "indicator reduction ... composite indicator such as $\Delta\cdot1\{A=a\}$". It qualifies. The
  message "a hazard given the baseline history does not identify its curve" is false for this case.
  Decision for the orchestrator: (i) implement it for static arms and rules without $L_t$, with one
  study cell; or (ii) refuse on the Q4 precedent, because no comparator has it and the estimand ships
  through the iterated-mean route plus `isotonic=True`. **Reviewer recommends (ii)**, with a message
  that says "not built", names the route, and records in `scope-and-refusals.md` that the extension
  qualifies. With post-baseline $L_t$, H1 merges into H2.
- H2. This is justified. It needs a model and a fluctuation of the $L_t$ factor, a different
  estimator: Stitelman, De Gruttola and van der Laan (2012) *IJB* 8(1) in discrete time, and
  Rytgaard, Gerds and van der Laan (2022) in continuous time, whom X6 cites. Neither is a standard
  step. Replace "which the read sources do not give" with "not built"; the route is unchanged.
- H4. Acceptable. Its message should say "not built". A universal walk inside each backward
  fluctuation is conceivable, so "no single object to walk" overstates the case.
- H5. MSM coefficients over a hazard curve are a smooth function of a fixed-dimension vector (the
  delta method), so they qualify. The refusal is acceptable as not built (no comparator). Keep the
  route in the message.
- Missing refusal H11. `survival_model="hazard"` with a continuous (dose) treatment needs
  densities. H7 covers MTPs only. Add an explicit pre-fit refusal, or state that H7's predicate
  covers every non-categorical treatment.
- H3, H6, H8-H10. These are fine. For H8, accept `step_size` silently under
  `targeting="iterative"`, as point `TMLE` does (`tmle.py` has no refusal).

### F9. MEDIUM. The inference-status license of `isotonic` covers almost none of its uses

Evidence. Q3 justifies (c) as "the only monotone route for a treatment at several nodes or
post-baseline covariates" and for X4 `SDR`. The only isotonic study cell is S-mono with
`hazard=False` on a held baseline design. RM36's rule is that each shipped inference output has a
registered study.

Required change. License the isotonic band as "inherits the unprojected kind's license", backed by
Theorem 1 (iv) and the deterministic property test of F2. Add pointwise isotonic cells: one on a
multi-node law with `L_t` (the `canonical-ltmle-survival` law, in study C or X), and one on `SDR`.
Each cell reports the share of replicates where the projection binds. `SDR` parity without a run:
if X4 commits `lmtp_survival`'s per-horizon pre-isotonic estimates, apply the transcribed `gpava`
to them in the fast tier and compare with `lmtp`'s post-isotonic output.

### F10. MEDIUM. Routing red band cells to `band-finite-sample`

Evidence. That owner's reading is specific: the oracle band at the design critical value is also
short, and the source study's pointwise calibration sits near the lower edge
(`tests/unit/test_band_shortfall_reading.py`). Routing new cells there without that diagnostic
mislabels them.

Required change. A red X14 band cell joins `band-finite-sample` only if the
shortfall-reading diagnostic reproduces for it. Otherwise it goes to `X14-finite-sample`. Declare
this in the red-cell policy. Q10 stands: RM36's owner stays open.

### F11. LOW. Plan text left over from before the decisions

- Step 9 still adds a Q4 roadmap row "unless the orchestrator ...". The orchestrator decided no row,
  so delete it. H7's message already names the supported route.
- Q9: Westling et al. (2020) is in the open-access *EJS*, so fetch the published version and
  re-map. Rytgaard and van der Laan (2024, *Biometrika*) may be open access as well; check it. Cai and
  van der Laan (2020) is not open access, so cite "arXiv:1802.09479v3, Section 5, Algorithm 2"
  explicitly. Check the Moore PMC manuscript's equation numbers against the journal version.
- The `hazard_scale` knob must also enter `point_survival_truth`, `efficiency_sd` and the discrete
  law. A test pins that the default `None` leaves X13's draws bit-identical.
- `lmtp` projects over every grid time, and `cleverly` projects over the reported horizons. Document
  the difference. E9's transcription test uses all grid times.
- Budget (about 34 CPU-h) is plausible by count: roughly 38k fits in C, 18k cross-fitted fits in X,
  and 3.2k `tmle3` specs. The smoke replacement rule covers it. Re-estimate it after the F1 and F9
  cell changes.

### F12. Q1 decision (the orchestrator delegated it to the reviewer)

| plan name | decision | reason |
| --- | --- | --- |
| `hazard: bool` | **`survival_model: Literal["iterated_mean", "hazard"] = "iterated_mean"`**, type alias `SurvivalModel` in `_typing.py`, field on `ModelSpec` (flat shortcut `survival_model`) | Algorithm choices in this codebase are `Literal` enums: `fluctuation`, `targeting`, `targeting_scheme`, `multiplier_kind`, `bootstrap_resampling`. A bare `hazard=True` reads as "report a hazard". The option chooses which regressions are fitted (H6: the hazard learner is `outcome_learner`), so it is a model choice. `method` stays the estimator family |
| `targeting` | keep `targeting: {"iterative","one_step"}` (`Targeting.algorithm`) | the same word and meaning as point `TMLE`: a universal-submodel walk over every target of the fit |
| `step_size` | keep, default `1e-3`, `Targeting.step_size` | shipped `solve_one_step` and point `TMLE` |
| `isotonic: bool` | keep, `Targeting.isotonic`, default `False` | a term of art; `bool` follows `simultaneous`/`target_weights` |
| `max_iter`, `tol` | keep | shipped |

Every refusal message, `describe()` line, summary string and doc text uses `survival_model="hazard"`.
H4 reads "targeting='one_step' requires survival_model='hazard'".
