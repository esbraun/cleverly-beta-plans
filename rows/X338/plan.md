# X338 plan for cumulative clipping in working-model and blip coefficients
Rev 12, 2026-12-31 (section 5 alone, one start rule of the pilot, changed [after its result](pilot-result.md)). Rev 11, 2026-12-30 (section 5 alone, after the [design review](design-review.md) of the study: quotas, pilot sizes, two claims. No null rate, error or law moved)

Changes since rev 9

- Put the owner's choice first. Quantify default-bound losses on two designs, define the 1% stop by same-draw comparisons and separate truncation from the few-event gate.
- Keep the joint rule and both cuts. Add five build probes, the cluster and zero-weight limits, contrast counts and the distinct roles of E1 and Mix.
- Screen registered draws by mechanism, cap the audit at 100 CPU-hours and order the shared changes before one X54 run. See the [review check](independent-plan-review-check.md).

## Owner decision

**Accepted** (Eric, 2026-12-30, decision card). The intervals in section 1 may be lost at the default bound, for consistency with the joint rule on the plans, and the method pages state the losses. Sections 1–9 apply. A large loss in another ordinary design goes back to the owner (section 5).

## 0. Sources read

- [Record](probes/record.md) items 1–10 and derivation, [screens](probes/table.md), [joint counts](probes/joint.md) from `probes/joint.py`. Historical experiments at `3447345d`. Counts below are exploratory unless explicitly attributed to a declared run.
- [X340 archive](../../archive/closed/2026-12-28-X340.md), its plan sections 2 and 5, final, pilot and run evidence READMEs. The declared run's B1 shown coverage .919 and added-only .917 concern a mean. They motivate a check for coefficients. [X385](../X385/plan.md) section 5 gives the status replay pattern.
- Library citations use `fcae02df915bfdb07c1e94d8c87d6d709453331f`.
  Bare Python filenames are under `src/cleverly/longitudinal` unless qualified relative to `src/cleverly`. `CLAUDE.md` on scientific changes and compatibility, `docs/roadmap.md:227,366` on extensions and checks, `docs/architecture-invariants.md:10,893,1083` on evidence, plans and weights, `docs/development/contributing.md:152`, `testing-strategy.md:140` and `method-benchmarking.md:633` in that directory on checks and reruns.
- No external papers opened. No paper-based coverage, paired-score theorem or new asymptotic claim. The calculation below is finite algebra on the fitted equations. The studies measure the decision.

## 1. Scope

Apply to every currently admitted `LTMLE(msm=)` and `SDR(msm=)` coefficient, each `BlipProjection` coefficient and every `node_fit(t)` coefficient, including reference terms. Keep points, reported curves, plug-in spreads, existing eligibility, support keys and intervals that survive.
Withholding removes inferential SE, CI, p-value and band membership. Keep `plugin_std_error` and `plugin_interval` as diagnostics. Use the existing `truncated_cumulative_plugin` refusal with the text in section 7.

At the default bound you can lose an interval even when the fit succeeds and the point stays the same. In the review screens, `loss_confounded` lost 31% of `d` intervals and 31% of `V`. With three visits, persistent treatment and eight plans, 21% of `W` slope intervals disappeared. Those withheld intervals covered about as well as the small bound's on the same draws (78/86 versus 79/86). A user can lose useful inference.
Deleting weight-0 rows can change the underlying fit and hence R and H (up to .015 and .044 in the 12-cluster example). Keep this known limit outside the repair.

No new refusal of a fit or learner. Specifically keep IPSI, SurvivalCTMLE and drift-corrected SurvivalDRTMLE off. Respect the existing unguarded hazard exception (`drift.py:2046`) where admitted.
Keep current capabilities, including exclusions of other engines, point-treatment fits and all restrictions on survival, folds and refits. Leave unprojected means, plan contrasts, their automatic trigger and F33 alone. No repair of a bound-dependent target or new interval.

## 2. Rule and derivation

### Common convention

Assume the original identification conditions throughout. Consistency, conditional exchangeability of assignments and censoring given their histories, support along the intervention, and the declared competing-event convention identify each plan regression by successive conditional expectations.
Use the weighted target population. For blips leave the past natural with censoring prevented, compare the two current levels under the same subsequent reference and project over at-risk histories.
Assume finite moments, fixed dimensions, nonsingular projection derivatives and independent sampling units (whole clusters when declared). All calculations condition on the fitted regressions, resolved policies, targeting and split. Use stitched held-out values and the actual pooled update, never a fold average of decisions.

Let $w$ be the panel's mean-one observation weights and $P$ its arithmetic row mean including zeros. $D$ is the stored first-order coefficient curve before leverage or design variance correction. $O$ is the change in that curve on restoring raw multipliers with residuals fixed. $E$ is a nonnegative diagnostic scale. Define

$$R=\sqrt{V(D)/(V(D+O)+(P O)^2)},\qquad H=E/\sqrt{V(D)}.$$

Use `inference/influence.py:5083,5135,5166`. No omitted curve or zero denominator gives 1 for R, nonfinite O gives 0. Zero E gives H=0, positive E at zero spread gives infinity. Without a defined reach set E and H infinite, so the ratio decides alone.
An unavailable unit variance stays under the existing no-variance refusal, with no numeric decision (skip before variance calls for fewer than two read units or unit mass one). Do not turn arithmetic overflow into a pass, mark an uncomputable raw restoration as nonfinite O with undefined reach.

`inference/cluster.py:429` gives V. Independent rows use sample variance divided by n. For m read clusters with sums $S_g$ and original mass shares $s_g$, use
$$V=(m-1)/(mn^2)\sum_g[(S_g-s_g\sum_h S_h)/(1-s_g)]^2.$$
Read clusters of positive mass or nonzero curve. Supply panel codes and w (None for unit masses), even for the restored curve. Never use projection weights for centring. No extra weight on D or on $P O$. No fold, t, leverage, replicate or bootstrap inflation in V.

**Withhold exactly when $R<.95$ and $H\ge .65$**, subject to existing statuses (section 3). Compare unrounded. The diagnostic is per coefficient per draw, including under `"auto"`. There is no T2 for coefficients.

### Cell calculation

For a cell c let $U_c$ be the sum of its bounded clever weights times successive targeted residuals on the outcome scale, without observation mass. Write $o_c$ for the same sum with each summand multiplied by $b_s/g_s-1$, bounded over raw cumulative probability minus one. Use scored masks, through the cell horizon.
Restore both lower and upper clipping. Use the stored $w o_c$ via `sequential.py:5461`, `msm.py:1471` or the horizon and cause specific hazard walk `hazard.py:3526,5687,5712,5991,6195`. Apply `unscale_influence` once. Keep any tuning contribution fixed.

For nonnegative masses a define $B_c(a;N)$ by `_omission.py:80,126,226` with weights a, no renormalisation, and denominator N in every mass. In detail, on histories at risk following to just before s, take the sum divided by N of a times the preceding bounded clever weight (start 1) times $(1-g_s/b_s)_+$.
Evaluate at the assigned arm even for nonfollowers. For policies take the density average over arms with retention predicted at each arm. Include the preceding cumulative numerator. Call this $m_s$.

Let $S_c(a,f)$ sum over steps the size of f times each outcome-scale residual. Each size is the **maximum** of four weighted RMS values on trained followers of positive $a h$, h the bounded clever weight.
Use $a h$ on all, $a h(b/g-1)$ on positive lower-clipped, and $a h b$ separately on zero-raw clipped and all lower-clipped followers. Empty readings give zero. For B use f=1 and sum $m_s$ times the suffix sum of these sizes starting at s. For a hazard risk use size 1 for the entire remaining risk at each s. No double scaling.

An all-zero loading mass contributes zero. An unknown factor on a history with no positive observation mass contributes no scored term.
Otherwise use the exact undefined cases of `_omission.py:103–112,162–207` (including upper clipping at risk, missing plan, separable factors, fold-average plan, trim, MTP, tilt or unavailable policy arms). A needed undefined B gives infinite E. Preserve the cell-level upper guard even where only a subset carries loading.
No follower is needed for the mass. For any undefined B with nonzero loading set H infinite even if no scored follower clipped. A raw zero on a scored row with nonzero multiplier gives unsigned infinity in O even with zero residual. Mask zero weights and zero loadings before multiplication.
Combine unknowns by OR, never subtract infinities.

### Working model

For plan/horizon c, $X_c$ the design, $A_c=h_c X_c$ its projection-weighted design, solve $P w\sum_c A_c(Q_c-m_c(\beta))=0$ for the fitted baseline regressions Q. The negative derivative $J=P w\sum_c A_c m'_c X_c^T$ uses the fitted inverse-link derivative. Set $L_c=[J^{-1}A_c]_j$.
For structural zeros clear absolute loadings strictly below $10^{-9}$ times the maximum absolute loading over rows and cells for that term. Use this convention for diagnostic loadings only, after solves, including blip and inner loadings below.

For iterated means the score curve adds $U_c$ inside the bracket and any already weighted tuner outside w (`msm.py:1138–1181,1584`, `hazard.py:6227`). For SDR the first transform already contains the residual sum, so add no second U (`msm.py:1543,1570`). For hazards use the walk's score terms and its own risk projection. Solving the linearized score therefore gives
$$O_j=\sum_c L_c(w o_c),\qquad E_j=\sum_c B_c(w|L_c|;n).$$
Absolute loadings follow by the triangle inequality on signed score errors. For a saturated difference these are +1 and −1, so the two errors add. The two public fits may target differently.

### Blip at t

Take each slot and nonreference level separately (`blip.py:573,619,657–785`). Use full n, w and cluster codes. On the rows T at risk at t use feature vector $\phi$, projection weight u, $l=[G^{-1}u\phi]_j$ and $\Delta$ for active minus reference.
The moments are $b=E_T[u\phi\Delta Q]$, $G=E_T[u\phi\phi^T]$, with the at-risk indicator inside the full weighted expectation under prevention of censoring. Differentiating $G\beta=b$ gives $F(v)=[G^{-1}(v_b-v_G\beta)]_j$ with the same unpacking of symmetric entries as the fit.

Use `_prefix.py:191–245,352–380,594–655`. For every $s<t$, $p_s$ is the cumulative product of factors (including the eliminated competing factor), $b_s$ its stored lower-bounded product, $k_s=1/b_s$, $r_s=b_s/p_s$, start all at 1. $I_s$ means observed after s, including an event at s.
Let $e_s=F(Q_{s+1}^*-Q_s^*)$ for the prefix stack, last successor the targeted moment vector, zero successor at death. Zero constant components **before** F. Use only $I_s$ rows. Put $k=k_{t-1},r=r_{t-1}$. Then
$$D=w[F(\text{stage.curve})+1_T k l\Delta U],$$
$$O=w[\sum_{s<t} I_s k_s(r_s-1)e_s+1_T k l\{(r-1)\Delta U+r\Delta o\}].$$
This is direct subtraction of restored and bounded scores. An earlier survivor lost later still contributes. Without a prefix the first part of D is $w1_T l(\Delta Q-\phi^T\beta)$, k=r=1, prefix sum empty. Use unweighted cell omissions (`sequential.py:5461` with factor ones), never subpanel masses.
If the prefix step is absent skip every prefix mass and size. A scored zero prefix probability with positive w marks O unknown if F has any nonzero coefficient on an active component at that step or the terminal loading reads it, even if the realised error cancels.
Apply the same relative zero convention within each row of the linear map F, to what an entry adds: its size times the range of its moment. A moment without range adds nothing. So the unit of a feature decides nothing. The first-order curve that D and O are compared with keeps every value before this rounding.

At a terminal zero evaluate the earlier and downstream masks separately. Skip the undefined products after marking the row. A zero on an unobserved incoming row can add mass but never a scored residual.

For the reach take $M_s=P[w1_{\text{at risk before }s}k_{s-1}(1-p_s/b_s)]$. Let $d_s$ be the four-way size above of $e_s$ with $a=w,h=k_s$, raw $p_s$, trained mask $I_s$. Then
$$E=\sum_{s<t} M_s\left(\sum_{v=s}^{t-1}d_v+\sum_{c=a,ref}S_c(wk,l)\right)+\sum_{c=a,ref}B_c(wk|l|;n).$$
Downstream sums use T only. Keep l **inside** the RMS in S because the missing histories have no observed features. For one prefix and one downstream step on positive probabilities with unit weights this gives `probes/retention.py`, including the conversion from the subpanel denominator to n.

To see the propagation, for correct fitted factors $f_s$ the expected successor coefficient from the previous weighted recursion minus the coefficient subtracted after observation is $k_{s-1}-f_s/b_s$ on incoming histories. Since $b_s=\max(p_s,b_{\min})$ here, $b_s\ge f_s b_{s-1}$ and $b_{s-1}\ge p_{s-1}$.
Thus the difference lies between zero and $k_{s-1}(1-p_s/b_s)$. The same subtraction conditional on a plan arm gives the cell mass, averaging over the intervention. At t the recursion starts a fresh product with outer weight k.
Iterating conditional expectations expands the remaining regression discrepancy into the sum of all later local discrepancies, including both loaded downstream arms. Linearity of F commutes with those expectations. Death ends the sum, censoring removes the outgoing score only.
Weighting incoming histories and summing proves the mass accounting for any length. Cluster dependence within units does not change that marginal identity. Use the stored products on incoming histories (`sequential.py:2545,2609–2640`). Treat a missing or nonfinite factor there or any upper clip as undefined E.
Check the lower-product construction, not a floating subtraction at equality. No extrapolation from retained rows.

### Inner coefficient

Use its own normalized subpanel weights w, N rows and codes. Here A already includes k, the link is identity and there is no prefix regression. At fixed beta let $Z_c=Q_c-X_c^T\beta$. Set
$$J_r=P w r\sum_c A_cX_c^T,\quad L'_c=[J_r^{-1}r A_c]_j,\quad \delta_c=L'_c-L_c.$$
The restored score solves with $J_r$ since r changes the measure. Hence
$$D+O=w\sum_c L'_c(Z_c+U_c+o_c)=\left[J_r^{-1}Jr\left(D_{\rm vector}+\sum_c J^{-1}A_c w o_c\right)\right]_j.$$
Use the first expression and subtract D. If r is finite and constant on all rows with positive observation and design mass, use the original working-model calculation exactly, since the constant cancels in $J_r^{-1}r$. Check raw zeros before this shortcut. With $a_c=w|\delta_c|$ take
$$E=\sum_c [B_c(w|L_c|;N)+P a_c|Z_c|+(P a_c) S_c(a_c,1)].$$
Indeed the change splits into $L_c o_c+\delta_c(Z_c+U_c+o_c)$ times w. The observed baseline discrepancy is known. For the raw downstream bracket use the full sequence of residual sizes under the changed loading.
For a finite solve keep unrounded loadings for the identity, then use the stated zero convention for reporting O and E. Clear rounding in delta below $10^{-9}$ of the larger term maximum. If every $\delta$ of a coefficient clears, r counts as constant for it, and the original loadings are used. With M the larger maximum and $\Sigma=w\sum_c|Z_c+U_c+o_c|$, this skips at most $2\cdot10^{-9}M\Sigma$ of a row's score. The denominator of R is a norm of $D+O$, so $1/R$ moves by at most $2\cdot10^{-9}M\,\mathrm{rms}(\Sigma)/SE$, and H by at most $10^{-9}M\{P w\sum_c|Z_c|+P w\sum_c S_c\}/SE$. [Numbers](repairs-answers.md#the-rounding-shortcut). Positive finite r preserves rank by positive reweighting. At a zero raw prefix product use r=1 there for the finite solve only.
If any such positive-mass row has a nonzero restored loading, set O unknown there and E infinite for that term. Otherwise its inverse row annihilates every affected design vector, hence also every corresponding rank-one change of J, so its finite solution is invariant to their weights.
If $L'_c=0$ but $L_c$ reads a zero-raw downstream cell, use the restored loading for the unknown mask on O and still charge the original B. Mark unknown rows before doing arithmetic. A failed raw solve gives unknown O and infinite E for the block. Never abort a successful fit for this auxiliary solve.

### Limits of the derivation

In detail, write the fitted regression error as $q_s=Q_s^*-Q_s^0$, the conditional successor operator as $K_s$, and $z_s=Q_s^*-K_s Q_{s+1}^*$. Then $q_s=z_s+K_s q_{s+1}$, ending with zero future error at an observed outcome. Thus $q_s$ sums $K_s\cdots K_{v-1}z_v$ for every remaining v, including the identity for v=s.
At the blip handoff the remaining term is $1_T l(q_a-q_{ref})$ with the two downstream recursions, since features and the Gram target are fixed on a reached history. Taking absolute values gives the two suffix contributions in section 2. This argument is conditional on fixed functions evaluated under the law.
It does not assert that empirical targeting makes fitted errors independent.

For the three-step witness of T4 the per-history gaps before at-risk averaging are 0, .25 and 1.25. The diagnostic multipliers are 0, .25 and 1.5. Thus replacing the last mass by the exact gap would change the diagnostic.

The mass inequality is about multipliers. Replacing unknown local errors by empirical RMS values is a diagnostic convention throughout, **no bound on bias or conditional coverage**. A binding bound can leave a term linear in outcome error even at a known mechanism.
This is not the reduced estimated-index remainder of the science rule. No new interval ships. Existing regularity and nuisance conditions still apply where clipping is absent. Do not interpret passing as eliminating a remainder. Thin cells, wrong mechanisms, cancellation, leverage and selection can defeat the screen.
Restoring a point by adding the omitted mean has no justification here and can be undefined.

## 2a. Early challenge

1. **Can it work?** Record item 4 did the feasibility check before the screens. F at 16,000, same saturated cells, safeguards and .08 bound, truth .210736. The residual scores vanish at either bound. With the law known the unchanged point needs SE .0333613, versus .0254375, R .76249.
   From .865 normal coverage the gain needed for .925 is .060, available .085. Even .25 times .18170 exceeds .65 bounded SE. All first six caught. This checks room to discriminate, not an interval construction.
2. **Routes.** In-sample, folds, SDR, repeat splits, weights and clusters T1–T3, T8. Survival, policies and trims T3. Prefix, inner and boundary cases T4–T6. Refits, saved copies, bands and functions T7–T10. Existing empty-cell and rank refusals stand. Successful constant, separated or unconverged returns keep their original checks before combination T7. Unsupported engines untouched T10.
3. **Hard inputs.**
   - E1 dose draw 26, R .947731, H .647501. Truth .109130 outside [.109964,.151344], inside [.108817,.152491] at $10^{-6}$. The one additional draw missed. Shown 49/54 versus 50/54.
   - C8, only retention clipping matters for the severe miss. W covers 19/100 versus 94/100, median R/H .263/5.017. Inner W covers 53/100 versus 92/100 against the blip truth, .502/15.684. All caught. C7 inner W also loses 100/100 despite 95 hits. The rule can hide good intervals.
   - Rare plan, automatic bound. Catches 118/120 `always`, leaves draws 64 and 112. Shown 1/2 at both bounds, 112 misses both. An equal plan contrast can lose inference to T2 or a withheld level. Conversely T2 would remove 44/600 ordinary intervals, all covering, including 17 always and 27 W, across 27/120 fits. This is a thin-cell signal already addressed by floor and sparse labels. Do not import it.
   - Default bound, 4,000 rows. In `loss_confounded` the joint rule hides 219/700 for `d` and 220/700 for `V` (31% each). Hidden coverage .913 versus .973 and .991 versus .995 respectively. Three visits and eight plans lose 86/410 (21%) of `W` slopes and 12/410 dose slopes. The hidden W group gains only one hit at the small bound.
4. **Stop** for an algebra failure, a needed new theorem, a confirmed selection or discrimination failure on a gated law, a broken registered verdict or unresolved gated input, or breach of the 1% ordinary stop defined in section 5. Return counts and ship nothing pending resolution. Do not tune either cut.

[All terms ever below .95](probes/joint.md), reselected without T2. Of 1,135 shown, 1,072 hit. On matched draws 808/853 (.947) versus 812/853 (.952). Restrict **draws** to R below .95 and H below .65 and it is 72/77 overall, 61/66 (.924) versus 64/66 (.970) paired. Withheld 3,101/3,759 (.825) versus 3,546/3,759 (.943) paired.
These are plug-in readings before other restrictions, including B's empirical centre. No reference imputed, no independence across terms. N W shows 4/5 at both bounds, folds first 11/14 without reference. No universal .90 floor. On the single O law the screen gives 0/600 losses, 23/600 by ratio alone (15 fits).
Its plans have defined mass, so fallback costs 0. The earlier ordinary fit that would lose inference to T2 at draw 2 reported .180207 [.120854,.239560], with minimum scored probability .009532 and relative SD .147268. All 600 already had experimental labels. This checks interval loss only.
The supported-label denominator there is zero. No ordinary-user prevalence inferred.

## 3. Code and status order

Change map against `3447345d` from the source diff. **Same** means both function meaning and relevant order survived. Where a caller gained a separate branch the table names it. X345 changed the constant checks. X389/X390 and their follow-up changed contrast levels and replay. The registry order did not move. All new helpers below are private.

Give the diagnostic helper in `_omission.py` the fitted cell sequence and weighted design and Jacobian arrays. Call it from the projection helper in `msm.py` and from the blip reader. Keep the public API and existing private callers with the rule off unchanged.

| Current anchor | Drift and implementation |
|---|---|
| `msm.py:539,1090,1138`, `_omission.py:80,126,226` | Same. Add a helper beside `MSMRegimenFit` returning O and E per column from section 2, with explicit panel, scaler, plans keyed by regimen label, mechanism, bounds and optional prefix pair. Stream by term. Assemble `_Omission` in the caller (`estimator.py:6243`) to avoid a circular import. Store None for O when no scored multiplier read by this term changed, still compute E. With no available variance store the four fields as None and bypass the status call. Factor the three omission routines to accept effective masses, denominator and residual multiplier as above, defaulting to today's computation. Never replace the fit's actual sampling measure for prediction. |
| `estimator.py:12023,8692,11099,11408–11446` | Mode and mechanism meaning unchanged since investigation. Fit draw gained targeting settings on the learned-rule branch at line 11336, no coefficient order change. Remove only the MSM mode exclusion for eligible engines, enabling arm retentions at line 8740 (`sequential.py:1886,2088,2139,2164`, no extra learner). Guard ordinary `with_omission_errors` with `model is None`. Pass the above context directly to `_msm_estimates` in eligible draws. No dependence on a top-level copy of the cells. |
| `estimator.py:7522,7612–7672,7682–7728` | **Changed**. Now `constant_last_outcome` and `cells_read` can give a term `constant_node_plugin`. Keep this check, `_unsolved_terms`, measured kinds, follower counts and the existing >5% or sparse-weight exclusion from the measured floor, even at fixed bounds. That exclusion assigns no truncation status. After combining constant, floor and separated statuses, apply `_truncation_status` (`estimator.py:6147`, same) with the real omission, `truncation="fixed"` and no admits, even on auto. Set own support and df from the winning status. Keep correction selection based on original fit eligibility. |
| `estimator.py:15703,15826,15877,15902–15986,16059,16129` | **Changed** replay restores held contrast levels, their support and few-event reasons, and checks component copies. Preserve that order. At the MSM call supply the replayed cells, recipe plans, draw mechanism, scaler, trial bounds and original inner prefix pair. Use `_replay_truncation_mode` (`estimator.py:15682`, same) only for eligibility. No relaxed equality check. |
| `_prefix.py:92,293,352,478,638`, `blip.py:482,619,657` | Same. Compute raw products and step residuals from retained fields in a helper beside `target_prefix`. No second regression. Carry per-block omissions in `_NodePieces` in curve column order, using the slot's actual cell indices. |
| `blip.py:1231,1394–1428,1575,1647,2356` | Same. Give `_fit_node` the pair of raw and bounded prefix products restricted to T, unity without prefix. Store on inner estimator before fitting, and in its replay recipe (same, `estimator.py:1907,2026,2253`). Freeze as part of its evaluated design, including on retained templates (same, `estimator.py:11976`). Keep row indexing identical to design under every supported resample. See isolation below. |
| `blip.py:1784–1849` | Same. Preserve fit-level correction choice. Apply own joint status before `make_estimate` per feature and slot with own df, support and diagnostics. Preserve replicate or cluster restamp, then sparse labelling. `blip.py:1932,3034` refit the whole projection at each new bound including retention. Inner-only replay changes downstream bounds alone. |
| `inference/influence.py:2344,2758,5853,5992` | Same. Add optional `first_order_curve` and `omission_centring` arrays, noncomparing and hidden in repr. Extend `make_estimate` (same, `inference/influence.py:5214,5612`) with matching optional keywords and store D and weighted cluster w respectively (None for unit mass). Keep ordinary variance centring untouched. Average D over the same central draws and retain common diagnostic mass. |
| `inference/results.py:1084,1222,1316,1493,1585,2136,2258` | Same. In `_derived_omission` combine stored first orders using the signed inference-scale slopes already used for O, and their common omission mass. Return both new fields for further composition. `transform_estimate` scales first order like O and retains mass. Preserve the exact old path for noncoefficient inputs. |
| `estimator.py:9194,9436–9466,7360` | Fit completion and warning gained constant-outcome handling, no change to precedence. Keep those warnings. Use existing parameter warning for working terms (`estimator.py:6093`, same downward display rounding). During a blip fit defer inner truncation warnings to the outer call. Emit one `PositivityWarning` listing affected outer and inner groups separately, visit, count, first names and deciding R/H, saying when retention clipped. Keep generic >5% warning independent. |
| `_inference_status.py:1545,1979,2199,2705` | Constant text changed, registry order and truncation entry unchanged. Edit only truncation explanations (section 7). |

**Isolation.** For the internal stage-A call only, compute diagnostics but defer imposing the new decision until after its existing final labels.
Capture `_node_status` on that unmodified report (including its fallback through `design_status` for few deciding units), then impose the joint rule on every inner estimate and its stored draw before slimming.
Implement the inner status snapshot in `estimator.py:9194,9503,9557` before returning the result (`estimator.py:2507`, result container unchanged since investigation). Apply the same finalizer to the replay after its labels at `estimator.py:15984`. Pass the captured statuses into `blip.py:1428`.
No new decision from an inner fit enters this aggregate. The presence of the prefix pair identifies an inner fit, even for unity. Use a separate private flag for warning deferral, cleared on template copies.
Compute the incoming status at the end of inner labelling, immediately before the new decision, and pass it out via a private optional field on the inner result. Preserve the existing unclassified support on internal fits (`estimator.py:6897`). Stage A is single-draw, no bands or bootstrap.
In inner replay and standalone refit run the same deferred order. If unseen already wins, merge truncation into the status behind unseen. Clear obsolete deciding stamps on newly truncated terms. Keep existing refit restrictions for an evaluated design. Preserve the flags and prefix pair through `blip.py:2396,2439`.

**Order.** Use `precedent_status` (first withheld in registry order, otherwise first shown). Earlier working/estimated mechanism, generated design, estimated weight, unseen and trim restrictions win over truncation.
On a defined joint hit truncation wins over no-cluster, few deciding units, few-cluster, unmeasured or measured estimand floor, sparse, constant-node and separated-score statuses. Keep floor metadata. When variance is unavailable keep the original refusal.
Without a hit leave every existing status intact. `inference/influence.py:1294,1356` keeps the diagnostic restamp. `estimator.py:6587` and `inference/unseen_history.py:209` judge unseen last and retain the preceding status. Never stash a floor in `design_status` to bypass precedence.
A newly truncated term has no inferential or deciding df (clear any inherited deciding df on a truncated derived result after `inference/results.py:1034`, unchanged), and support reflects its own status. Preserve `reported_status` semantics (`inference/results.py:313`).

**Functions.** A smooth or ratio contrast takes precedence over all named inputs, including a named zero slope. Keep current reconsideration of few deciding units (`inference/results.py:1059`). A truncated input always bars inference, even after cancellation.
For the function's own test use slopes including `reported_slope` and outer scale derivative. Sum D and O signed, E with absolute slopes, skipping exact zero slopes before infinities. Apply joint trigger even if every input passes, before support and deciding units.
A pure transform scales D and O signed and E absolutely, retaining R/H and status. No new test where current inputs lack diagnostics.

**Repeats and designs.** Preserve draw records. Use precedent before median and compute functions per draw (`inference/results.py:1628,1668`). `inference/influence.py:5188,5992–6055` picks the smallest R among hits, otherwise smallest R, first tie, H from that draw, maximum E and central-draw mean O (missing as zero).
Never combine worst R with unrelated H. Keep `inference/replicate.py:930,1000` and `inference/cluster_jackknife.py:628,679` rules. A truncated refit is withheld, no resampling rescue. A bootstrap on a withheld point stays diagnostic.
Save and load new fields as fitted (`estimators/serialize.py:118,195`), with existing version warning only and no migration.

**Families.** `inference/multiplier.py:1498`, `estimator.py:12468` and `blip.py:1850` exclude truncated terms before building automatic bands, require at least two remaining members and retain existing reference guards. Recompute critical values on survivors. No claim for an original family missing a member.
Neither result adds a heterogeneity method. The shared heterogeneity helper refuses any tested withheld coefficient, without dropping terms or testing the excluded intercept (`effect_curves.py:312–320`). Explicit `simultaneous_bands` refuses a withheld requested member (`inference/multiplier.py:1578`).
Covariance stays available diagnostically (`inference/results.py:832`, `blip.py:2634`). The blip study's joint Wald reader (`tests/studies/blip_projection_properties.py:142`) forms its own quadratic from covariance. Audit that statistic separately from availability. Never count it as a public test on withheld inputs.
No new joint API.

**No additional variance claim.** Keep all other variance choices fixed, including replicate weights and X380 when merged. Existing jackknife or replicate failure rules may remove inference if a required refit becomes unavailable. Compare plug-in values on like-for-like variance routes. Report such secondary losses separately and apply the section 5 ordinary stop to them.

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py:503` replace the blanket exclusion. Extend the blip, inference and result suites. Each named mutation must fail the corresponding independent comparison. Use nonzero fixtures away from rounding, absolute tolerance $10^{-11}$ and relative $10^{-9}$ for algebra, exact statuses and replay.
Keep the controls in tests. Extend the exact blip witnesses listed in `docs/technical-reference/blip-projections.md:426,433,442` to check nonzero residuals and the new diagnostic.

1. **T1.** Enumerate F and differentiate its projection equation by perturbing each cell score. Compare reconstructed D, O, E, R and H for saturated differences and partial loadings. Repeat seed 83 of `probes/attack.py` on LTMLE one/two folds and SDR two folds, expected R .881492/.792523/.793743 within $10^{-5}$.
   Mutate sign, inverse link derivative (log and logit), observation weights twice, missing projection weight, and outcome range twice on a shifted continuous outcome. Change training rows into held rows on a split with different predictions.
2. **T2 (test number only).** `attack.py` synthetic draw 137. R .894629 and H 10.63235. Omitting masses gives 1.127341, independent rows .972312. Both must reverse withholding. Check $PO\ne0$ by deleting the mean square, and a leverage-inflated case by substituting the reported curve.
   At R .949999/.95 crossed with H .649999/.65 only the first R and last H fire. Mutate each inequality, AND to OR, and introduce automatic T2 on ordinary draw 2 (.992752/.032608).
3. **T3.** Independently sum two-step masses on a clipped nonfollower and a plan with unequal policy arm retention. Mutate previous numerator, arm average to observed, drop later size, renormalize by loading, remove absolute value. Force each RMS to win separately with tiny, zero, mildly clipped and ordinary probabilities.
   Check upper-only, missing retention, continuous policy and trim fallback. Test signed zero times infinity, trained zero with zero residual, zero observation mass, $10^{-12}$ versus $10^{-6}$ relative loadings, zero SE. Reverse causes, omit a horizon or reuse final hazard omission on an earlier risk.
   Check tuned contribution unchanged.
4. **T4.** Enumerate three prefix steps with successive probabilities .8,.4,.5 and lower .4 (products .8,.32,.16), death in step two, later loss, unequal and zero masses, clustered folds and competing elimination. Hand-sum all observed increments on two features and two slots.
   Drop each early term, dead-row zero, active mask, $dG\beta$, inner reference subtraction, terminal r on o, k on U, later residual from the suffix, or full-panel denominator. Replace $S(wk,l)$ by $S(wk|l|,1)$. Vary r with a constant component and raw zero.
   Assert exact reduction with no prefix and verify C6 and C7 isolate opposite pieces.
5. **T5.** Rebuild the raw inner normal equations at fixed beta independently. Perturb $J_r$ to J, remove w there, scale only O, drop each of the three E terms, omit r from the loading. Check constant r cancels, unequal r rotates loadings, zero r denominator affects only coupled columns, and a failed auxiliary solve leaves the point. Include inner reference and multiple horizons.
6. **T6.** C8 and K together with a second unaffected visit. Mutate inner-to-outer status propagation, copy outer status inward, suppress retention warning or share one support record. Check `node_fit`, `blip` table missing fields and reference df on each term.
7. **T7.** Cross joint outcomes with real 39/40-cluster floors, sparse labels, <3 effective clusters, few deciding units, constant final outcomes including zero-mass exceptions, unseen histories, separated scores and failed targeting. Mutate precedence and remove the floor exclusion. Test mixed and all-withheld reports. Empty and singular inputs must retain the same exceptions.
8. **T8.** Three splits with pairs (.91,.2), (.94,.8), (1,1). Second decides. Mutate to min alone and trigger on pooled values. Test even central pairs, derived draws, transforms and log ratios. Use orthogonal centred vectors x,y of unit sample variance with four independent rows.
   Take first orders $x+.01y,x-.01y$, omissions $.01y,-.01y$ and E=.01 each. Both pass, their difference gives R=.5 and H=2. Remove a slope, substitute corrected D, cancel absolute errors, let a zero slope multiply infinity or restore a withheld parent by cancellation.
9. **T9.** Mixed fits through both band paths, joint tests, projection and forest plots, summary, export and assessment (section 6). Mutate membership, allow omitted joint member or expose plug-in limits. Check simultaneous family names and support, including a surviving pair.
10. **T10.** Fitted and changed bounds on direct, repeated, SDR, hazard and inner fits, full blip refit, frozen folds, saved objects and diagnostic bootstrap. Drop recipe pair or change the prefix on inner-only replay. Verify `_fitted_replay_matches` and round-trip arrays, labels and derived decisions.
   Include jackknife and replicate routes allowed today with one withheld refit. Pin no-clipping numerical output and excluded engines against base.

## 5. Studies

### New gated study `msm-cumulative-bound`

One Python study of **selection and coverage**, no new SE calibration claim, external comparator, learner certification or adaptive-rate claim. The control is the pre-rule interval on the same fit. Reconstruct base availability by running the old status path in the study on the same fitted objects, before applying omission.
Check against a separate pinned-base fit on IDs 0 to 19 of every stream, including the paired reference and term names. Freeze both sides at the same revision after section 8 step 2 with only X338 toggled. Pair every fit with the same data, split and learner seeds at $(10^{-6},1)$, recording residual clipping even there.
This is a small-bound reference, never called an oracle. Record truth, bias, empirical SD, RMS plug-in SE, their ratio, public limits, diagnostic limits, statuses, labels, R, H, signed omission mean, raw zeros, followers, warnings, convergence, empty histories and failures for both.
Use nominal two-sided 95% on the reported scale. Test real public availability. Preserve every draw.

**Laws.** Binary variables below use logistic probabilities unless specified. Independent rows. A and B denote the two treatments and L the intervening covariate. In all two-visit laws L has logit $-.2+.6W+.8A$. No censoring except as specified.
Use the exact calls of `probes/laws.py`, `retention.py`, `other.py`, `public.py` and `price.py` with separately seeded inputs. F and H use weighted history cell means (training mean on unseen cell) from `evidence/exact.py:15–36` and `blip_exact.py:15–36`.
Enumerate all states under each intervention, then solve the population projection. Other two-visit fits use GLMs. For normal laws integrate over independent standard normals by product Gaussian quadrature, comparing 80 and 160 nodes per axis to $10^{-8}$, summing discrete states exactly. Resolve a discrepancy before declaring.

- F has independent S Bernoulli .2 and W uniform on −1,0,1. Treatment logits $a+dS+.6W$ and that plus .6L. Outcome logit $-.5+.7W+.4A+.5B+.6L+.3S$. Stratified fit on never/always has stratum indicators and their interactions with always. Four-plan fits use one indicator each or intercept and A+B (`evidence/msmr.py:7–12`).
- H has the same W, fair A, retention after A with logit $c+W$, fair B or logit $b+.8W$. Outcome logit $-.5+.5W+.4A+.5B+.6L+.6BW$. Two-fold visit-two blip on 1,W. Truth (.09747,.10950).
- Q (`evidence/blipr.py:12–27`) replaces W with normal, retention logit $.3+1.2W$, fair B. Outcome logit $-.5+.7W+.4A+.5B+.6L+.8BW+.8(B-.5)W^2$, omitted nonlinear terms in the regressions. Gate W against the prevention truth .08953, including for the inner reading, and report the latter's own empirical centre separately.
- G (`evidence/smooth.py:14–26`) uses normal V,W, logits $.4+.8V+.4W$ and that plus .4L. Outcome logit $-.5+.5W+.4A+.5B+.6L+.3V$. Fit 1,V and their always interactions against never. O and Rare (`evidence/plans.py:17–29`) use normal W, treatment logits $a+.6W$ and that plus .6L, F outcome without S, four plans with never as baseline and common W slope.
- Mix (`tests/studies/_cumulative_bound_omission_law.py:75,201` relative to library root). One treatment, groups (.987,.001,.012), probabilities (.6,.396,.2), unit normal errors around (0,0,2). Two plan indicators, group treatment frequencies, deliberately constant outcome regression (`tests/studies/cumulative_bound_omission.py:297`). Always truth .024.

Each line specifies the only rung for each listed stream. LTMLE in sample unless stated. Numeric bounds have upper 1. A sibling control gets fresh data and reports its harmful neighbour on the same fit. The gated term is listed first. Report all others.

| Stream | Setting | Rows | Pilot / declared pairs **each** |
|---|---|---:|---:|
| C1,C2,C3 | F stratified S1, a −.15,d .8, .08. In sample, five folds, SDR five folds respectively. Also report always:S1 | 16000 | C1 12000, others 6000 / 16000 |
| C4,C5 | F four indicators never, then dose slope, a .4,d 0, .12 | 6000 | 6000 / 16000 |
| C6,C7 | H W, .35, (c,b)=(1.5,−1) for downstream, (−1,coin) for prefix | 12000 | C6 6000, C7 12000 / 16000 |
| C8,I8 | Q W, then inner W, .30 | 8000 | C8 6000, I8 12000 / 16000 |
| C9 | G always:b1, .07 | 4000 | 6000 / 16000 |
| S1–S3,S4 | C1–C3 always:S0, C4 second. Detect blanket withholding | as C | 6000 / 16000 |
| N1,N2 | C1 always:S1 and H W (1.5,−.5), auto | 16000,12000 | N1 16000, N2 6000 / 16000 |
| O | Ordinary always, a −.9, auto. Audit all five | 4000 | 16000 / 16000 |
| E1,E2 | C5 dose .055 and C7 intercept .125, selection near the ratio cut | 6000,12000 | E1 30000, E2 20000 / 30000 |
| Mix | Saturated always .4, selection near the reach cut | 5000 | 150000 / 80000 |
| Rare | O at −2.2, reported only, include separate plan contrast | 4000 | 0 / 4000 |

**Gates.** Freeze all before the pilot. C includes I8. For every draw independently reconstruct section 2 and compare status and numerical diagnostics as T1–T7. Any unexplained mismatch, unexpected exception, nonfinite point or missing required diagnostic is a defect stop. No retries or replacement draws.
A caught draw has a previously shown interval, joint hit and actual truncation refusal. Kept requires actual inference. On C compare the bounded plug-in interval that would have shown with the small-bound plug-in. On kept draws compare actual limits with the small-bound plug-in.
Never select by hit, truth, reference availability or reference status. Report public reference results and missingness separately.

Use fixed counts for conditional gates. Take the first K qualifying IDs in ascending stream order, failing if too few. Given enough selected, these hits have the conditional Bernoulli law since IDs are independent and selection uses each fit alone.
Publish the all-qualifying and complementary results too, including reference hits in exactly those sets, the paired four counts, and all low-R additions alone. Show both sides of the reach split even on E1 with few additions. A conflicting full-sample diagnosis blocks release for review.

- C caught and S/N/O kept each need at least 15,872/16,000. In first 15,000 caught per C require at least 13,958 reference hits and 1,673 bounded misses. This places the reference above .925 and bounded below .895, giving a gain over .03 on identical draws by two one-sided .005 errors. It tests whether the withheld group really undercovers.
- S/N/O first 15,000 kept need 13,958 hits. O also needs at least 14,813 without a lost reference hit (reference covers, bounded misses is a loss). Bounding this one discordance by .015 bounds net loss too. On S1–S4, N1 and N2 the bound does not touch the gated coefficient, so this count cannot fail there and is reported alone.
- E each require at least 12,000 shown and 4,500 withheld. On first 12,000 shown require 10,885 bounded hits and 11,175 reference hits. Mix requires at least 12,000 withheld, 29,000 shown **and** 27,000 shown with low R. Require 26,232 hits on the first 29,000 shown and 24,427 on the first 27,000 with low R. These are .90 lower-limit tests on selected intervals.
  The claim is **at least .90** and not the nominal level. Mix intervals shown with low R cover .912 and the reference .957 on the same draws. The page prints this loss beside the claim. No claim every hidden subset misses. Mix hides 99 hits in 104 in the screen.
- When all draws of a gated group fall on the wrong side of the null rate, the gate is red whatever its first draws say.
- **Ordinary stop throughout**, including pilots, registered ordinary designs at declared settings and X54. In each configuration divide chargeable interval losses by all previously public coefficient intervals. Separately divide chargeable supported-label losses by all previously supported coefficient labels. Stop above 1% on either. Report empty denominators as unassessed. Every label of these streams was experimental before the rule, so the study cannot test the loss of a supported label and claims nothing about it. Keep the separate availability quotas above.
  For either loss, including refit effects, charge it only if **no** mean or contrast of the plans read by that coefficient is withheld by the joint rule on that draw. Use nonzero section 2 loadings, matched horizons and the same data, weights, split, seeds and bounds. Read the corresponding unprojected means and pairwise plan differences on the base, including both arms at the relevant blip node. Require an actual joint hit, never T2 alone or an unrelated refusal. Resolve missing comparisons before clearance.
  A term that reads many plans is rarely chargeable. So a gross loss above 1% of any term's intervals in an ordinary design at the default bound, other than the two designs named in section 1, goes to the owner with its paired coverage before release.
  Publish eligible counts, gross losses, losses shared with the plans and chargeable losses by design and term. Separate rare, thin, raised-bound and misspecified stress cells. No automatic floor raise or label downgrade.
  Review screens at default settings give 31% lost for each of `d` and `V` in `loss_confounded`, 21% for the `W` slope with three visits and eight plans. Matched contrasts accounted for all 58 checked losses of `d` and all 20 of `W`. Check the full streams including V before drawing conclusions. Include the three-visit comparison on the 410 review IDs in the capped audit (`review/three.py`, persistence 2.5, 4,000 rows, seed root 4402).
- State on the evidence page that gated draws use independent unweighted rows. The opening 40-cluster case has no gated coverage stream here. T1–T2 check the calculations, T7 checks floors and X54 supplies separate clustered evidence.

**Sizing and risk.** [Calculation](probes/sizing.md), [script](probes/sizing.py). For a lower gate p use the smallest k with binomial upper tail at p at most .005 (exact two-sided 99% lower endpoint), complement for upper gates. Quotas are counts.
At the design alternatives in the table, sum failures over every gate, including nested subsets. For pilot h/m integrate the same binomial tail against Beta(h+.5,m−h+.5), using actual eligible counts, no independence assumption across gates.
The figures in the next two paragraphs are those of rev 10. The [design review](design-review.md) replaces them: the declared run passes with .996 and the pilot lets it start with .93. At .999 availability, .942 reference or ordinary shown, .86 harmful coverage, .93 edge shown, .945 edge reference and .915 Mix, whole pass at least .9999977 fixed and .96405 predictive at the assumed pilot counts, false red at most .03595 predictive. Each cell clears .90.
At .92 harmful coverage the control passes with probability below $10^{-41}$, at .88 edge coverage below $10^{-17}$ and at .89 Mix below $10^{-12}$. Conditional on valid fits and deterministic invariants. These are design scenarios, **not pilot results**.
With the small screens alone E1 shown predicts .4664 pass, its reference .3984, Mix additions .6472 and I8 reference .3236. They cannot authorize launch.

**During the build**, use the section 5 probe scripts for 2,000 fresh pairs each of C2, C3, C4, C9 (G1) and E2, phase 0 below. Record selected counts, both coverages, SE over spread and predictive pass per gate. Investigate C4 reference especially (review 1,090/1,160). Budget about 8 CPU h separately (6.54 before overhead at the rounded pair times). Keep these draws out of the pilot and declaration.
E1 tests selection near the ratio cut. Only 5/712 shown dose intervals in the review had R below .95. Mix alone tests coverage of the added group kept because reach is low.

Run a disjoint pilot, retain every version and recompute both plug-in and predictive risk from actual counts, using all qualifying pilot draws. Design test must verify each and whole ≥.90 and quantify all gate risks, including quota misses. Recheck ordinary stop and adverse alternatives.
Require independent design review before declaration. If insufficient, stop for diagnosis before declaring. Do not size away a real shortfall. Pilot shown coverage below .90 in a stream with a gate on shown draws (S, N, O, E, Mix), failed discrimination or a suspected failure on either side returns to the plan. For the controls the first condition was dropped in rev 12, after the pilot, for the reason in the [pilot's result](pilot-result.md). In its place the row's reader states and judges the number of shown draws of each control that miss, in the pilot and in the declared run, because the quota alone would let 60 misses in 60 shown draws pass. No law, size, threshold or seed substitution after seeing a red.
No SE-ratio calibration gate. Distinct equal-length `SeedSequence([338903,phase,cell,id,purpose])` with phase 0 build probes, 1 pilot, 2 declared, 3 diagnosis, cell 1-based in table order, purpose 1 data, 2 split, 3 learner. Use same seeds within pair. Verify disjoint registry roots.

**Red reading.** First reproduce and diagnose on paired fresh seeds, maximum 2 CPU h for triage. Reference failure questions the law or fit, quota failure the placement, missed harmful control the discrimination claim.
An ordinary stop or failed sibling quota, hidden good groups in C, selection failure or added-only failure reopen the rule. No red ships. Separate a reference miss on the same selected draws from excess loss at the bound. Check follower counts, censoring and raw zeros. Confirm any narrated undercoverage on ≥3,000 disjoint draws.
Repair confirmed defects here, review and redeclare with fresh seeds for all affected cells. Never buy extra draws on a red, weaken gates, drop cells or turn a defect into a reporting result.

**Budget.** Recorded pair costs give 118 pilot + 211.85 declared CPU h, 429 with 30% reserve. The pilot took 73.4, and at its times the declared run needs 131. O uses rare timing. The pilot runs in 8 shards of about 15 CPU-hours. Shard $i$ holds every eighth block of 50 IDs, so the shards cost the same and one needs 4 to 5 hours on four single-thread workers. The declared run splits the IDs of every stream into equal contiguous parts, one part a shard.
A pilot shard sends no block past 7 h, 21 CPU-hours, 12 GB for all workers or 5 failed draws. It resumes unseen blocks only. A block counts once its record names its code and row digests and each of its IDs is there once, as a pair or a failure. An interrupted block is fitted again from its first ID, and its lost CPU time is not counted. The declared run adds 400 fits of one stream for its sanity row, outside every gate. A declared shard stops within 20 CPU-hours (160 in all), 7 h and 12 GB for all its processes, or at its first failed draw. **Second allowance, set on 2026-12-31 during the run and before any result was read**: some machines need about 1.15 times the pilot's CPU time. A shard that a limit on hours stops may finish with at most 25 CPU-hours and 9 h in all, and the run with at most 200 CPU-hours. This is machine time only. Seeds fix the draws, so no draw depends on it. **Amendment of 2026-12-31, after the run began and before any result was read**: [rare-failures.md](rare-failures.md) states which fits may fail and how each counts. In a stream with a gate no failure is expected, a failed draw stops the shard, and the stream is red. In Rare, which has no gate, 21 draws can't be fitted. The list was made from their data during the run, after three of these failures had been seen. They are recorded and counted, and don't stop a shard. [run_shard.py](run_shard.py) enforces them, with its stops slightly below the limits. The pilot's 21 CPU-hours and 5 failed draws apply to the pilot only. Commit declared outputs through the study workflow.

### Registered studies and X54

[Reader ledger](probes/readers.md) and [counter](probes/readers.py) give primary scenarios, property rows, draws and budget per directory. The first screen's 167 jobs reached 1,104 term evaluations, no necessary flag. That sample cannot clear any family. The narrow committed rows lack curves. On both pinned base and completed change:

1. From all 248 registrations (`tests/studies/evidence/registry.py:610`, `registered()`), trace declarations through shared factories, fit sets, comparisons, support cases, band readers and summary-only readers. Search `msm=`, `MSM(`, dict keys, `BlipProjection`, `msm_fit` and imports of their builders.
   Reconcile each primary, property and control with the driver. Include synthetic rows through their parent seeds and the real requested failures. Exclude point and IPSI fits, pure structural controls such as `snm_p0` after tracing, and studies with no such call. Record an unexpected zero-call trace as unresolved.
   Never filter by primary label alone.
2. **Stands pending check** for all 16 ledger families. In particular include default simultaneous bands, the duration arm of repeated crossfit, `binary_k5_msm`, both hazard and iterated comparisons, every thin-cell kept-fit retry and few-event loss arms including `loss_nodes`.
   Readers `tests/studies/projection_thin_cells.py:51,261–321`, `working_model_few_events.py:212–286`, `longitudinal_repeated_crossfit_properties.py:324` and `default_bands.py:211` illustrate these. Other registrations unaffected after confirming no call or no consumption of inference, diagnostics, warnings or labels.
3. **Clear by proof.** Check the resolved lower and upper bounds, raw zeros, masks, follow-up and actual mechanism on every applicable route, including retries. A positive lower bound alone cannot exclude smaller positive products. For `ltmle_msm`, `lmtp_ltmle_msm` and longitudinal `default_bands` verify products against $10^{-8}$, including underflow. For `long_horizon_ltmle` verify the known-law $10^{-6}$ support floor (`tests/long_horizon_design.py:63,203`) covers each requested path.
   Check known halves in `replicate_thin_projections` (two visits give .25), .4/.6 throughout two or four uncensored visits (.16 or .0256) against the auto cap .01 (`estimator.py:13111`). Verify risk masks in `tests/studies/projection_thin_cells_law.py:215,367,402`, `replicate_thin_projections_law.py:273–294` and `working_model_few_events_law.py:313–350`. A pilot minimum clears at most those IDs.
4. **Screen everything left.** On every requested ID fit only the mechanism with original streams, learners, folds, repeats, weights and refits. Save ID, seed, raw minimum, zeros and any scored raw versus bounded difference by cell, horizon and prefix step. Include every blip node's own mechanism and observed prefix through handoff. Trace retries to both stopping points. Share identical jobs. Include `blip_censored`, estimated hazards, `loss_nodes` and `loss_confounded`.
   With no scored clip anywhere, O is absent and R=1 even if E is positive or undefined. E alone cannot withhold a coefficient or derived contrast. Confirm no reader consumes changed diagnostics directly. Flag incomplete masks, unresolved requests or a changed reader outside this proof for review.
5. **Pair only draws that clip.** Compare base and change at one frozen library revision with only X338 toggled and identical seeds, including all affected retries. Check statuses, warnings, support, terms, contrasts, bands, selection and study rows. For displaced samples follow both original drivers and log IDs separately. Preserve missing-interval penalties. Never silently shrink a band or discard a miss.
   Reproduce historical verdicts only by aggregating committed rows separately. Never compare new fits to old rows or splice them into a new run (X398 is tracing X337). Aggregate matched outputs with each study's rules, report denominators, lost and gained hits, margins and labels. If a verdict cannot be established from paired differences or common unchanged contributions, stop and report it unresolved.
6. **Cap the entire registered audit at 100 CPU-hours** including screening and pairs. Meter continuously. At the first 200 IDs of each family (or all if smaller), project total cost including remaining jobs, retries and all blip nodes. Stop and report IDs, costs and unresolved gates if projected over budget then or later, or before exceeding the cap. Estimate 30–60 CPU h screening plus about .3 for `loss_confounded` pairs. Reprice other hits from observed times.
   Keep X54's already pending regeneration separate. Apply `guide/studies.md` to fixes or invalidations, record mere movement in Recorded before. A lost or uncomputable gate blocks release. Report unresolved nongated cases separately.

**Few-event gate.** In `tests/studies/working_model_few_events.py:323`, have `before()` return None for `truncated_cumulative_plugin` before resetting inference. Count it as `withheld_before` and continue the original attempt stream. Test truncation alone, combined refusal and a few-event-only loss through `replicate_of` and `gate_table` (395,508).
Keep the upper limit at 1% on the first 2,000 eligible “today” fits per term (historical 0/2,000 each). Publish the truncation numerator, denominator and share beside the gate on originally public attempts before replacement. Also report first-attempt losses separately so retries cannot hide the cost. This gate measures the few-event rule independently of the ordinary stop.

**X54 already pending, fix 7.** `tests/canonical/reruns-pending.md:30`, [X54 progress](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X54/progress.md) lines 5–8, X380 scope (closed, cleverly-tmle #1371). Follow the order in section 8. Join actual W/V `key.csv` files as `https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X54/diag/l3-rerun2/probe.py:23–29` by design, sizes, J and fit.
Deduplicate the 4,680 reported rerun configurations and join the original table, including keys outside those batches. Positive allocations 1,842 + 2,896 = 4,738 (2,577 estimated, 2,161 known) are not that list. Cannot identify the 58 difference locally.

- Touch every estimated configuration, all three links, both fit families, all counts and size patterns including continuous shifts. Check the known categorical keys too. `tests/studies/few_cluster_longitudinal_msm.py:43–78,220,300` and `few_cluster_longitudinal_designs.py:69,233–251`.
  The original property timings give 3,237 estimated and 2,813 known, 12,599,000 and 11,814,000 timed draws respectively, 450.9 and 335.5 CPU h per build. Primary known identity J10 has 8,000 draws. No impact on S-l2's plan-only cells.
- On known designs regenerate rows cheaply first. At each visit multiply the minimum arm probability by retention if censored, using the law's W and L (`tests/studies/clustered_panel_laws.py:223,239,344,634`). A product strictly above $10^{-8}$ throughout at-risk rows clears the lower bound for all categorical paths there.
  Preserve upper and raw-zero checks. W is normal, so a universal clearance from the small bound alone is unjustified. Estimated auto needs actual fitted products. In 252 smallest-count probes, 129 fitted, only `k2_l2_none_end / unequal40 / J5 / cross-fitted estimated` clipped, all three links and no hit.
  No other draw cleared by this.
- Share X54's first ten IDs per key, budget 1.83 CPU h per build over all original keys. Include **all** deciding draws of unresolved entries from pilot through final looks, both positive and IID controls. Re-evaluate status, counts, floors, all affected label lookups and primary.
  Union X380 lost cross-fit and moved SE keys with X338 changed availability or verdict inputs before a single final regeneration per key. Use the original sequential driver, exclusions, seeds, `routes` and `add_rerun`. Attach exact touched IDs and price before queuing.
  Original full property replay is a 786.4 CPU h benchmark per build, not an additional independent X338 run. No automatic downgrade.

The checkout lacks large artifacts for blip-projection-ladder, replicate-thin-projections, working-model-few-events, hazard-msm, longitudinal-msm, cross-fitted-longitudinal-msm, long-horizon-ltmle, default-simultaneous-bands and few-cluster-longitudinal-msm. Ledger counts there use summaries only. Movement and exact follow-up membership remain unverified.

## 6. Plots and assessment

No new result class, fitted method, engine, target family, estimand, option, support value, `KINDS` entry or plot matrix row. Exercise existing kinds with mixed statuses in T9–T10.

- Forest and effect displays show the point alone (`plotting/_core.py:1835`). Projection display keeps the model-status guard (`plotting/_curves.py:2557`). Mechanism, overlap, weight and nuisance plots unchanged because predictions and weights stay fixed. Influence displays use diagnostic spread where allowed (`plotting/_diagnostics.py:1128,1307`) and preserve the interval-dependent refusal at line 2040.
- Summary, assessment, frames and `blip.py:2706` expose the status or missing inference, never substitute diagnostic limits. The longitudinal sweep remains point-only (`estimator.py:16648–16694`), the blip sweep carries status (`blip.py:3034`). Refits and validation simulations must distinguish diagnostic spread (`validation/simulation.py:559`).
- Working-term refutation where available keeps bias, withholds SE-ratio and coverage readings and negative-control inference on a withheld refit (`validation/refute.py:4791,4995,7701`). Blip refutation keeps `IMPLEMENTATION_GAP` X82, “no refutation reference is derived for a blip projection”, directing users to the node fit (`assessment.py:837`).
- Keep sensitivity eligibility unchanged. Simulated confounding uses point shifts on eligible panels and keeps the post-treatment covariate restriction (`sensitivity/_simulated_confounding_longitudinal.py:66,223`). Compare withheld and shown cases, including blip, E-values and omitted-variable refusals. No sensitivity reference gained by withholding.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:161,234,414`, `msm-projections.md:251,458,499`, `blip-projections.md:154,411` and `inference.md:1804,2622` in that directory.
  Give section 2, the status table, raw-zero convention, undefined reach, existing floor exclusion, cluster centring, separate inner number and reference, no T2 and no interval theorem. Explain that the ratio reads followers, the reach uses residual proxies and even a shown interval may cover about .90 or worse in a thin cell.
- In the method page's **limits** and new evidence page use this text. “At the default bound, the rule withheld 31% of intervals for each of `d` and `V` in `loss_confounded`. With three visits, persistent treatment and eight plans it withheld 21% of `W` slope intervals. These covered about as well as at the small bound (78 of 86 versus 79). You keep the point and diagnostic limits but lose the inferential interval, standard error, p-value and place in simultaneous bands.”
  “The rare-plan screen caught 118 of 120 always coefficients. In `loss_confounded`, 86 of 92 fits showing `d` lost the corresponding plan contrast, 84 to the automatic sparse-weight trigger alone. That trigger applies to plans. A withheld level can also block a contrast. Thin cells can still give poor coverage even when the bound leaves the score unchanged.”
  Mark these as exploratory. Include the 44/600 cost avoided on one law, E1's added miss, the C7 inner cost, the weight-0 limit and the cluster and selection limits in section 5. Keep any change to the plan trigger for another row.
- `docs/user-guide/longitudinal-estimators.md:497,626`. Show how to inspect the bound, support and node fit, try substantively justified smaller bounds and check sparse histories. A zero raw probability needs better overlap or prediction. Users select and validate their learners.
- `_inference_status.py:1545` keep the shared reason for plans, qualify the sparse-weight clause as plan-only and include this refusal text in the coefficient explanation. “The cumulative bound can leave too much out of this coefficient, including retention before a blip visit.
  A ratio below 0.95 together with reach at least 0.65 withholds inference. The point remains available. The plug-in spread and interval are diagnostics.” Mention inherited statuses and correct any implication that R=0 uniquely identifies a learner zero.
- Update docstrings `estimator.py:13123,13644`, `blip.py:1015`, `inference/influence.py:2596`. Coordinate historical limits in `docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:369,648` and `validation-grid.md:83` with X54. Keep the recorded run's limitations dated.
- Register `method-evidence/msm-cumulative-bound.md`, evidence manifest, validation grid, technical index, navigation and release notes. Add Recorded before notes for moved studies. No standalone X338 entry found in `docs/roadmap.md`. Retain F33. X54 removes fix 7 only on registration. Check `tests.docs_impact` and reconcile any additional affected pages.

## 8. Order and dependencies

1. Read the [review](independent-plan-review.md) and [check](independent-plan-review-check.md) before any code. Repeat the challenge on a rule change. An unresolved blocker after round two stops amendments.
2. X380 lands first unless it closes without a rule. Rebase X338 on the combined base including X353 and X385 if merged, waiting for neither. Recheck anchors, status precedence and reader inventory. Freeze that base, implement sections 2–4 and the study driver, run build probes and targeted unit, static, type, lint, docs and full fast checks in a complete checkout.
3. Independent review of the finished change before study launch, with the additional fresh review required by the early-challenge guide when applicable. Resolve defects, repeat review for changes to rule, evidence or public behaviour. Pilot, design review, declaration, run, registration and docs review in that order.
   Finish the registered audit before release. Land X338, then run X54's pending regeneration once on the combined code.

## 9. Open questions

Can the pilot support all conditional gates? Require measured predictive risk, especially C4, E1 and inner Q. Which registered verdicts move? Keep them provisional through the capped audit and decide X54 on the combined keys. Keep the cuts and hard cells fixed.
