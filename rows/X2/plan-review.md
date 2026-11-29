# X2 plan review (rev 1)

**Verdict: amend then implement.**

Plans commit read: `3e0c4228` (`rows/X2/plan.md` rev 1, `sources.md`, `sources-local.md`, `size.py`).
Code read: cleverly-tmle `305c37ce3`. Raw sources: `/tmp/claude-0/x2src/{karim,kol}.txt`, `surveyrep.R`.
Scratch scripts cited below are in `rows/X2/checks/` and are run with
`/home/user/cleverly-tmle/.venv/bin/python <script>`.

Counts: **2 blockers, 6 majors, 8 minors, 1 nit.**

## Verified plan claims

| claim | verdict |
| --- | --- |
| The package curve is $\tilde w_i D_i$ with $\tilde w=nw/\sum w$, centred at the weighted plug-in (`weighting.py:39-79`, `influence.py:3348-3405` `counterfactual_means`: `w * (H*residual + prediction - psi)`) | holds for the point TMLE. The LTMLE docstring (`weighting.py:83-95`) says the same. The fold-evaluated curve is rescaled by $n/(Vn_v)$ and is not mean-zero within folds (`tmle.py:8876-8930`); see F14 |
| The linearized replicate equals Karim eq. (3) exactly for BRR (full balance), Fay at any $\rho$, JKn and JK1, under `mse=True` and `mse=False` | **holds** when $\sum_i \mathrm{IC}_i=0$. Check with `identity.py`: karim 0.0227415609857 = BRR = BRR_mean = Fay.5 = JKn = JKn_mean. The mutations separate it: Fay with BRR constants 0.00568539 (×1/4), JKn without rscales 0.04548 (×2) |
| JK1 equals `influence_variance(ic, psu)` for a curve with a nonzero sum (T3) | **holds**: JK1 0.18798357827 = clusterIC 0.18798357827 (`identity.py`). `cluster.py:135-165` centres the cluster sums |
| Bootstrap ($m_h=1$, all $2^L$ half-samples enumerated, `mse=True`) gives $R/(R-1)$ times eq. (3) (T4) | **holds**: boot_mse/karim = 1.0667 = 16/15 (`identity.py`). Under random draws the same factor is a bias of the default `mse=True` (F12) |
| svrVar constants and centring (`surveyrep.R` l. 733-763), JK1 $(R-1)/R$, Fay $1/(R(1-\rho)^2)$, bootstrap $K/(R-1)$, `degf` = QR rank − 1 (l. 2049-2056) | holds (read in `surveyrep.R`) |
| Uncalibrated df: BRR, Fay, JKn and the $m_h=1$ bootstrap give $L$; JK1 gives $J-1$; S3 gives 20 and U gives 30 | holds (algebra; `calib_rank.py` prints "uncal rows 4 / uncal psu 4" at $L=4$, $R=8$). BRR needs $R\ge L+1$, not $R\ge L$ (nit F17) |
| Karim (C1)-(C4), Theorems 1-2, the single fit only in the parametric case, t on PSUs minus strata | holds (`karim.txt` l. 255-360). (C2) requires balance within strata, "with $m_h=2$, leave-one-PSU-per-stratum" (l. 285-292); see F5 |
| Kolenikov Sec. 3.4, linear statistics coincide (l. 884-885); $R\ge n-L$ (l. 846-848) | holds. l. 846-848 also states first-hand that $n-L$ is the "design degrees of freedom", which the plan's 2.3 df row omits (nit F17) |
| sources-local: Krewski-Rao C1-C6 and Theorems 3.3-3.5 (smooth $g(\bar Y)$, with-replacement PSUs); Judkins p. 224/225; Fay p. 214 algebraic df; Rao 1994 Results 1-2, Sec. 3 and p. 36; Ash with no consistency result; Rust-Rao, Binder and Shao unread; RWY refused | the plan's use of each matches what `sources-local.md` records |
| The `data.cluster` audit counts 71 sites | holds (`grep -rn 'data.cluster is not None\|data.cluster is None' src/cleverly` gives 71). The out-of-builder `influence_variance`/`influence_covariance` calls number 20 in 9 files, not 22 |
| `ctmle.py:4238-4260` F22 clustered refusal; `drtmle.py:836-849` trigger; `_inference_status.py:86-108`, `:647-653`; `cluster_jackknife.py:1-43`, `:686-693`; `multiplier.py:248`, `:735`; `results.py:301`, `:405`, `:458`, `:667`; `_support.py:319`, `:553-555`; `study.py` design fields; `causal_data.py` builders, `:916`, `:1070-1074`, `:1610-1654` | each line checked says what the plan says. Exceptions are listed in F17 |
| `reference_df` set routes the interval to the identity scale (`_range_scale`, `_mover_arms`, `_skew_reference` return `None`) | holds (`influence.py:1401-1480`). The plan's other reason, that `_carrying_curve` returns `None` because `n_clusters < n`, is false for a Fay fit without `id=` (cluster `None`), but the `reference_df` short-circuit covers it (nit F17) |
| S1 sizing: G0 pass 0.985 / 0.995 / 0.998 / 0.9997 at df 15 / 20 / 30-31 / 63 at R = 5,200; family of nine 0.960 | reproduced (`size_check.py`): 0.9853, 0.995, 0.9985/0.9987, 0.9997; family9 0.96. The bootstrap Monte Carlo term (+1/(2·200)) gives 0.9849. Kurtosis 4 gives 0.9626 at df 15 |
| S2: G0 0.998 per arm at df 31 | reproduced (0.9987) |
| The linear-remainder verdict: the replicate variance adds no reduced regression on an estimated index; DR-TMLE with a guard and an estimated mechanism is withheld | passes the audit test. The operator is linear in a fixed curve, and the plan withholds the one exposed path |

## Findings

### F1. blocker: the df rule under calibrated replicates is wrong, T7's mutation control cannot fail, and cell P cannot see calibration

Evidence.

- `calib_rank.py` builds BRR on $L=4$ strata with $R=8$, post-stratifies each replicate on a binary $x$, and takes the rank on PSU-group totals as plan 3.3 does. The output is `4 8 uncal rows 4 uncal psu 4 cal rows 7 cal psu 7`: aggregating to PSU groups does not stop the inflation. The plan's rule therefore reports df 7 for a design with 4, and T7's mutation ("rank on rows instead of PSU groups for a calibrated matrix (gives more than L)") gives the same 7 as the unmutated rule. The control cannot fail.
- At $L=15$ with $R=16$, and at $L=31$ with $R=32$ (cell P's shape), the bound $R-1$ hides the inflation: `15 16 ... cal psu 15`, `30 32 ... cal psu 31`. So S1 cannot detect the defect either.
- Cell P post-stratifies on $W_3$. In the S1 law, $W_3$ enters $Y$ additively and does not enter the effect. The curve $D=H(Y-\bar Q)+\tau(W)-\psi$ therefore has nearly the same mean in each $W_3$ cell, so recalibrating the replicates moves the variance by almost nothing. G0 on P passes whether the code recalibrates, ignores calibration, or reuses the full-sample calibrated weights times the BRR multipliers. The `"estimated"`-weighting support row (6.3) would be registered on a gate that cannot fail for the reason it claims to test.

Remediation.

- Compute the df from the design structure, which calibration does not change: Fay's algebraic df as the rank of the PSU-level deletion or sign pattern of the multipliers (indicator of $m_{ri}=0$, or of $m_{ri}<1$ for Fay).
- Or require `degf=` when `weights_estimated=True` and keep the rank rule for uncalibrated designs only.
- Rewrite T7's mutation on an $R>L+1$ calibrated design so that it fails.
- Post-stratify P on a variable the curve depends on (a coarsening of $W_1$, which drives $\tau$), and add a paired arm, `p_not_recalibrated` (full-sample calibrated weights times the uncalibrated BRR multipliers). Its SE ratio must leave the band, with power computed from the pilot.
- Answer Q2 accordingly.

### F2. blocker: PSU groups from zero patterns break on rows that are never zeroed, and derived JKn rscales halve the variance when a stratum's deletions are incomplete

Evidence. `jk2.py` uses JK2 columns declared as JKn, as the plan's own JK2 refusal advises (1.2): one replicate per stratum that zeroes one PSU and doubles the other. It prints:

- `JK2 rscale1/karim 1.0  JKn-derived rscale 1/2 /karim 0.5`
- `PSUs 12 zero-pattern groups 7 rows in all-nonzero group 30`

Consequences:

1. The rule in 1.1 derives rscales from `strata=` as $(n_h-1)/n_h$. That rule assumes all $n_h$ deletions are present, so here it silently halves the variance.
2. Every never-zeroed PSU, across all strata, falls into one group. That breaks the fold units, the rank df and `n_clusters`.
3. `check_groups` (1.2) would refuse a correct `id=`, because rows that are never zeroed share the empty zero set.

The same happens to certainty (self-representing) PSUs in agency JK files, and to rows whose full-sample weight is zero (all-zero pattern). T8 uses only designs that delete every PSU, so it cannot see any of this.

Remediation.

- Derive JKn rscales only when, for each stratum, the number of replicates that delete its PSU groups equals $n_h$. Otherwise refuse with `invalid_declaration` and ask for `rscales=`.
- Derive groups only for rows that carry at least one zero, and require `id=` to cross-fit when any positive-weight row is never zeroed.
- Make `check_groups` compare `id=` only within non-empty zero-pattern classes.
- Give zero-mass rows their own handling.
- For uncalibrated Fay, derive groups from the $(2-\rho)$ versus $\rho$ multiplier pattern, which identifies PSUs exactly as BRR's zero pattern does. This drops the Fay cross-fitting refusal.
- Add witnesses: JK2-shaped columns, a certainty stratum, and zero-weight rows, each with a mutation.

### F3. major: four PR-2 engines that the plan says "ship" refuse weights or clusters today

Evidence.

- `TimeToEvent(grid='continuous')` refuses `weights` and `cluster` with `implementation_gap`, roadmap X6 (`study.py:1876-1885`: "the continuous-time TMLE has no source or study for clusters, weights, ..."). `ContinuousSurvivalData` has no weight or cluster field (`survival/data.py:31-60`).
- The continuous-time longitudinal container takes weights only through a private test seam (`survival/_longitudinal_data.py:355-377`), and its `id=` is the unit key.
- `SurvivalDRTMLE` refuses observation weights (`scope-and-refusals.md:848`, `WEIGHTS_REFUSAL`, X62).
- `SurvivalCTMLE` refuses `id=` (`longitudinal/collaborative.py:215-218`).

Plan 1.3 and 3.6 say all four "ship", and the `"switched"` refusal row (1.2) has no fit to apply to.

Remediation.

- Mark these engines as inheriting their weight or cluster refusals: X6 for continuous time, X62 for SurvivalDRTMLE, F22-style for SurvivalCTMLE. Pin each refusal in T14.
- Delete the `"switched"` row, or keep it only as the refusal reached first.
- Or bring weighted, clustered continuous-time TMLE into scope with its own theory and study. That is X6's work, not a variance option.
- Correct 6.3, 5.3 and the PR-2 docs.

### F4. major: refusing route R contradicts the package's own X54 precedent

Evidence. `cluster_jackknife.py:22-34` ships the full-refit delete-one-cluster jackknife for GLM nuisances as a natural extension: "a TMLE with a fixed number of logistic fluctuation steps is an M-estimator over independent clusters. A one-step expansion of its stacked estimating equations gives ...". It cites no Binder (1983).

- JK1 and JKn refits with replicate weights are that construction, plus a stratum partition and the within-stratum rescaling. Both are standard steps in `guide/science.md` "Natural extensions" (stacked estimating equations, a cluster as the unit, a finite partition).
- BRR and Fay follow from the same expansion, on Krewski-Rao Theorem 3.5's argument for smooth functionals.
- The plan concedes R's gain is real for parametric fits with a misspecified nuisance (2.3), where the efficient-curve variance is not guaranteed in either direction.
- The 1.2 "refit" refusal text says the package "has read no result that extends theirs to estimating equations", which contradicts X54's shipped argument.
- The `cluster_variance="jackknife"` refusal says a JK1 design "already gives the delete-one-PSU jackknife of the linearized estimate". That is not X54's jackknife, which refits.

Remediation.

- Ship `replicate_variance="refit"` for GLM-only nuisances (X54's learner rule and refusal, and its `jackknife_refit_plugin` handling of failed replicates), at least for JK1 and JKn, and for BRR, Fay and bootstrap on the same expansion. Keep L as the default.
- Add refit arms to the config-A cells. A refit costs about 0.05 s × $(R+1)$, roughly 2 CPU-h per cell at R = 5,200.
- Or state, with a source, why X54's expansion does not transfer.
- Either way, correct both refusal texts and Q4.

### F5. major: config B's V = 5 at $n_h=2$ (and S3's at $n_h=3$) does not meet Karim's (C2), so "first-hand theorem" is overstated

Evidence. `karim.txt` l. 285-292: folds must be "balanced within every stratum (up to remainder PSUs whose total number across strata is o(√m) ...; with mh = 2, leave-one-PSU-per-stratum)". With $V=5>n_h$, every stratum is a remainder, so the remainder count is $m$, not $o(\sqrt m)$. T9 checks only that the two PSUs of a stratum land in different folds. Plan 2.3 row 1 and the `stacked` support rows of 6.3 claim the first-hand theorem for these cells.

Remediation.

- Use $V=n_h$ when $n_h\le$ the fold count: $V=2$ for $n_h=2$ (Karim's leave-one-PSU-per-stratum) and $V=3$ for S3.
- Or label the $V>n_h$ composition a natural extension and keep R0-style reporting.
- Have `unbalanced_psu_folds` also fire when $V>\min_h n_h$, not only when `strata=` is missing.
- Q6 changes with it.

### F6. major: repeated splits drop the replicate record, so derived estimates silently fall back to the cluster variance

Evidence. `median_estimates` rebuilds each estimate with `ParameterEstimate(...)` and carries only the variance, curve, statuses and `reference_df=minimum_reference_df(parts)` (`influence.py:3262-3283`). A new `replicate` field would be lost. The plan stamps "once per split before `_combine_repeats`" (3.4).

- `shared_replicates` would then see no record.
- `contrast()`, `covariance()` and bands on a `repeats>1` fit would read `influence_variance(ic, cluster)` on PSU groups, or raise the mix refusal.
- The jackknife avoids this only because it runs after the combine (`tmle.py:3793-3801`, not `:4059`, which is inside `_jackknife`).
- The `replicate_brr_repeats` sweep kind checks only the `*_READ` rows (6.2), so nothing would catch the loss.

Remediation.

- Carry `replicate` (the shared `ReplicateWeights`) through `median_estimates` and `restamp_parameter_statuses`, and audit the other direct constructors (`tmle.py:8916`, `_strata.py:910`, `atmle_result.py:1069`).
- Add T-rows: on a `repeats=2` replicate fit, `contrast` and `covariance` use the replicate operator. A mutation that drops the field must fail.
- Give the sweep kind the contrast and band rows.

### F7. major: S1's control targets cannot be met with the declared pilot levers, and the covariate set is unstated

Evidence. `law_check.py` and `law_grid.py` use oracle curves of the S1 law at $L=31$ (300 and 150 draws).

- At the starting values: `iid/str 0.826`, `cl/str 1.054`.
- Raising σ_c to reach the IID target collapses the cluster witness: `sc 1.2 → iid/str 0.69, cl/str 1.037`; `sc 1.5 → 0.62, 1.015`.
- Lowering it does the reverse: `sc 0.3, gam 0.3 → 0.913, 1.136`.
- Only α, which the pilot does not tune, moves the witness: `alpha 1.5, sc 1.0 → 0.787, 1.344`.
- κ is inert. With $Z_h$ in the outcome model it cancels from $D$.
- σ_b barely creates PSU dependence in the curve, because $b\sum H_i$ has mean near 0.

The targets IID/BRR ≤ 0.70 and cluster/BRR ≥ 1.15 are jointly unreachable with $(\sigma_b,\sigma_c,\kappa,\gamma)$. The law also never says that $Z_h$ is a learner covariate. Without it, $Z_h$ confounds A and Y, the "both correct" claim for config A fails, and so does G2.

Remediation.

- Declare $(\alpha,\sigma_c,\gamma)$ as the pilot levers. Add a PSU-level effect modifier if needed, since a stratum effect is the only thing the cluster witness reads.
- List the covariates $(W_1,W_2,W_3,Z_h)$.
- Recompute the three targets in the design test, as the plan already requires.

### F8. major: S2's GLM outcome regressions are misspecified by construction

Evidence. Plan 5.2 puts a PSU random effect on the logit of $Y$ and a PSU effect in $L_1$, and fits "GLM nuisances". The marginal regression of $Y$ on the observed history is then not logistic-linear. With correct treatment GLMs the point stays consistent, but the efficient-curve variance is then not the estimator's variance (`weighting.py:218-225` gives the classical direction). G0's band [0.93, 1.07] can fail for a reason unrelated to the replicate operator.

Remediation.

- Put the PSU effect where a GLM is correct (for example additive through an observed PSU-level covariate, or on $L_1$ only with $Y$ logistic in the observed history).
- Or use the B learner library.
- In the pilot, measure the paired cluster-IC SE ratio, so a red G0 can be read.

### F9. minor: the operator relies on $\sum_i\mathrm{IC}_i=0$, but Karim centres $D$ explicitly

Evidence. In Karim eq. (3), $\hat u_{hj}=\sum w_i(D_i-\bar D_{svy})$ (`karim.txt` l. 205-215). `identity.py` shows that shifting $D$ by 0.7 moves the BRR value from 0.0227416 to 0.0221074. Full-sample centring ($t_0$) does not remove it, because replicate masses differ. Targeting makes the shift negligible for solved fits. Fold-evaluated curves (`tmle.py:8876-8882`) and rule-widened fits are not mean-zero.

Remediation. Either centre in the operator, $\mathrm{IC}_i-\tilde w_i\,\overline{\mathrm{IC}}$, and give T2 a witness on a curve with a nonzero sum plus a mutation that drops the centring, or state the assumption and test it. If the operator centres, T3 must use a mean-zero curve or a matching reference.

### F10. minor: `TrialWithExternalData` and `AdaptiveTMLEMethod` refuse weights and clusters (F40)

Evidence. `scope-and-refusals.md:330`: "`weights=`, `cluster=` ... on `TrialWithExternalData` | `implementation_gap`, roadmap F40". Plan 1.1 adds `replicates=` there, and 1.3 says AdaptiveTMLE "ships where its clustered fit ships", but no such fit exists.

Remediation. `replicates=` on this design inherits F40's refusal. Say so and pin it.

### F11. minor: the X54 part (h) adaptive-nuisance qualifier and the other readers of the dependence tier are unaddressed

Evidence. `_support.py:844` (`_adaptive_qualifiers` reads `dependence == "t"`), `:1972` (`below_floor` adds the few-cluster reason), `:2029` and `:2291` (`dependence != "iid"`). The new values `"replicate"` and `"replicate_below_floor"` (3.4) reach all four.

Remediation. Say whether `adaptive_nuisance` applies under `"replicate"` at the floor (S1 measures one HGB library at 30 PSUs). Map `replicate_below_floor` to the shown reason, and list the four readers in the audit.

### F12. minor: the bootstrap under the default `mse=True`, and its df

Evidence. `identity.py` gives the factor $R/(R-1)$ (1.0667 at R = 16), a 0.25% SE bias at R = 200. Its Monte Carlo noise gives $\nu_{\rm eff}\approx(1/L+1/R)^{-1}$, which is 13.9 at $L=15$, below the rank df of 15. The sizing omits the Monte Carlo term (0.9849 against 0.9853, from `size_check.py`).

Remediation. Default `mse=False` for the bootstrap, as `survey` does, or document the bias. Include $1/(2R_{\rm boot})$ in the design-test SD, and centre G0's red-cell reading at $c_4(\nu_{\rm eff})$.

### F13. minor: the docs list is incomplete

Evidence. These pages are missing:

- `docs/user-guide/settings.md`, for the new `Inference.replicate_variance` field. It documents `cluster_variance`.
- `docs/technical-reference/point-treatment-tmle.md#weights-strata-and-clusters` and `longitudinal-tmle.md`.
- The API reference for `cleverly.ReplicateDesign`.
- `docs/references.md:2845-2848`: the Rust & Rao (1996) entry is "Cited by roadmap item X2", but the work is unread and cited nowhere else, so it is orphaned when X2 leaves.
- `docs/roadmap.md:76` (the priority line) and `:157`, beside `:720-724`.

Remediation. Add them. `docs_impact` lists the rest.

### F14. minor: no explicit answer for `cv_evaluation=True`

Evidence. The fold-evaluated variance is fold-wise and uncentred (`cluster.py:168-288`). Under replicates it is refused only through the unequal-mass cluster refusal (`scope-and-refusals.md:165`). With equal PSU masses it would be stamped with a variance of a different estimator's linearization.

Remediation. Refuse `cv_evaluation=True` with `replicates=` explicitly (`inference_gap`, no roadmap id), or derive its replicate form.

### F15. minor: the red-cell reading departs from the guide's rule

Evidence. `guide/studies.md` "Red cells" says the reading holds "when the 99% interval of its SE ratio contains 1". Plan 5.1 uses $c_4(\nu)$. The plan's form is the correct expectation (`properties.py`: the SE ratio is mean(SE)/SD), but it is a change to a declared rule.

Remediation. Record it as a decision in the row (or `guide/decisions.md`) before the declaration.

### F16. minor: gaps in the operations and band specification

Evidence.

- 6.1 omits the `future_treatment` refutation (`validation/refute.py:851-862`), `positivity_report`, `balance_time` and the learned-rule bound.
- 3.5 draws the band multiplier with "the configured `multiplier_kind`" over the $R$ rows of $B$. Rademacher signs over replicate rows are not Gaussian with covariance $\hat\Sigma_{\rm rep}$, so the sup-t quantile is not the one the basis states.

Remediation. Give each missing operation a status and a test. Fix the replicate band to Gaussian $\xi$, or justify the alternative.

### F17. nit: locators and wording

- `weighting.py:155-166` is "Which sample size". The Hájek centring is at `:142-148`.
- `make_estimate` is `influence.py:2752-2983`, not `:2880-2990`.
- The jackknife call is `tmle.py:3795`.
- "R ≥ L" should read "R ≥ L+1" for BRR.
- Cite Kolenikov l. 846-848 for $n-L$ as the design df.
- 20 calls, not 22.
- The `_carrying_curve` reason in 3.3.
- Spell out "successive-difference" rather than "SDR" (Q7), which collides with the package's SDR estimator.

## Open questions

1. **`mse` default.** Agree with `True` for BRR, Fay and JK; use `False` for the bootstrap (F12).
2. **df under calibration.** The recommended rule is wrong (F1). Use the structural df (deletion or sign pattern), or require `degf=` with `weights_estimated=True`.
3. **t at every df.** Agree.
4. **Route R.** Disagree: ship it for GLM nuisances on X54's argument, or show why that argument fails (F4).
5. **Derived PSU groups.** Agree only with F2's fixes (never-zeroed rows, incomplete JKn deletions, Fay multiplier pattern).
6. **Folds without strata.** Agree with the experimental label, and extend `unbalanced_psu_folds` to $V>\min_h n_h$ (F5).
7. **Successive-difference and ACS.** Agree with refusing them; drop the "SDR" abbreviation.
8. **Paired controls.** Agree, as the few-cluster precedent (`property_verdicts.py:2146-`) does. The bias control keeps its own stream.

## Checks with no finding

- Estimand and identification: unchanged $\Psi(P_w)$, with the super-population reading.
- The linear-remainder verdict.
- Natural extension of (L) to other targets: the leading term is a weighted total of a fixed curve, Karim's T1 and T2 argument is target-agnostic, and each target keeps its own product remainder.
- The domain and subset algebra (T12).
- The A/B replay of defaults (T15).
- The S1 super-population design and its estimand: fresh PSUs, a with-replacement first stage, bounded PSU size, truth $\tau_0$.
- The UW power: bias ≈ βγ = 0.8 against SD ≈ 0.16 (`law_check.py`).
- The S1 and S2 G0 and G1 sizing, recomputed.

## Remediation (plan rev 2, 2026-11-29)

| finding | outcome | sections changed | reason for any rejection |
| --- | --- | --- | --- |
| F1 | adopted | 1.1 (df rule, row-adjustment check), 1.2 (row-adjusted replicates without `degf=` refused), 3.3, T7 (calibrated R=16 mutation), 5.1 cell P (post-stratified on W1 tertiles, `degf=31`, control `p_not_recalibrated`) | none |
| F2 | adopted | 1.1 (groups from `id=`, from the zero pattern only for rows zeroed at least once, or from the Fay m>1 pattern; JKn rscales derived only when deletions are complete), 1.2 (never-zeroed rows without `id=`, incomplete JKn deletions refused), T8b (JK2), T8c (certainty stratum) | none |
| F3 | adopted | 1.2 (inherited refusals: continuous `TimeToEvent` and continuous longitudinal X6, `SurvivalDRTMLE` X62, `SurvivalCTMLE` X51, C-TMLE F22), 1.3 (engine table scoped to what the code admits), 3.6 | none |
| F4 | adopted | Summary, 1.1 (route R scope: GLM nuisances, in sample, TMLE and LTMLE), 1.2 (R refusals naming F28), 1.3 (R column), 2.3 (R theory on X54's one-step stacked estimating-equation expansion), 2.4, 3.4, T18 (JK1 refit equals X54), 5.2 (R arm), 6, 7, 9 | none |
| F5 | adopted | 1.1 (folds V = min(n_folds, min n_h); `unbalanced_psu_folds` qualifier otherwise), 2.4, 5.1 configs B and S3 | none |
| F6 | adopted | 3.4 (stamping after `_combine_repeats`, `tmle.py:3793-3801`; `median_estimates` and the constructors at `tmle.py:8916`, `_strata.py:910`, `atmle_result.py:1069` carry `replicate`), T17 | none |
| F7 | adopted | 5.1 law (covariates W1, W2, W3, Z_h; levers alpha=2.0, sigma_c=1.2, gamma=0.8; b and kappa dropped; oracle grid `rows/X2/checks/grid2.py` meets IID <= 0.72 and cluster >= 1.15) | none |
| F8 | adopted | 5.2 (all-binary saturated-GLM in-sample LTMLE, so the GLMs are correctly specified) | none |
| F9 | adopted (second remedy) | 2.2 (centring paragraph: stated assumption sum IC = 0, stamping check abs(t_0) <= 0.01 sqrt(v) with a fit warning), 1.2 (fold-evaluated estimate refused), T2b, T3 | The first remedy, re-centring in the operator at IC_i - w~_i mean(IC), is rejected: one marginal-mass centring is wrong for domain and ATT curves, whose Hajek denominators are the domain and treated masses. Every admitted curve sums to 0 to targeting tolerance, and the only curve that does not (the fold-evaluated average) is refused |
| F10 | adopted | 1.2 (`TrialWithExternalData` and `AdaptiveTMLEMethod` inherit the F40 refusal), 1.3 | none |
| F11 | adopted | 3.5 (the four `_support.py` readers at 838-850, 1965-1975, 2025-2032, 2288-2293 and the X54 part (h) qualifier), 3.4 (20 out-of-builder calls listed) | none |
| F12 | adopted | 1.1, 3.3 (bootstrap defaults to `mse=False`; nu_eff = 1/(1/df + 1/(R-1))), T4, 5.1 sizing, `size.py` | none |
| F13 | adopted | 7 (settings.md, point-treatment-tmle.md, longitudinal-tmle.md, API reference, removal of the Rust and Rao entry at references.md:2845-2848, roadmap :76, :157, :720-724) | none |
| F14 | adopted | 1.2 (`cv_evaluation=True` with `replicates=` refused as `inference_gap`, with an alternative) | none |
| F15 | adopted | Summary row decision and 5.1 (red-cell reading against the c4(nu) SE-ratio expectation); the coordinator copies the decision to decisions.md | none |
| F16 | adopted | 6.1 (operations table with L and R columns, new sweep kinds), 6.2 (plot families `point_tmle_replicate`, `point_tmle_replicate_refit`, `ltmle_replicate`), 3.5 (Gaussian band xi ~ N(0, I_R) over B_r = sqrt(scale rscale_r)(t_r - c)) | none |
| F17 | adopted | 0 and 3 (line anchors rechecked: `make_estimate` at `influence.py:2752-2983`, `median_estimates` at 3133-3283), wording throughout | none |

Sizing changed (bootstrap arms, ten-cell family, R = 5600): `rows/X2/size.py` updated in place. Family pass probability at kurtosis 3.5 is 0.965 (0.899 at kurtosis 4). S2 is 0.9993.
