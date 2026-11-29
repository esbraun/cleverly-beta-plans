# X75 plan review (rev 1)

**Verdict: amend then implement.**

Read at plans `5e83bb71` (plan file identical to `5930d0c0`, checked with `git show 5e83bb71:rows/X75/plan.md | diff - rows/X75/plan.md`), code at cleverly-tmle `197a7f5c`.

Counts: blocker 1, major 6, minor 10, nit 2.

Scratch scripts (cited below): `/tmp/claude-0/x75/review1/rb3.py`, `p2.py`, `lp.py`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `refuse_tuned_compositions` at `_tuned_policies.py:130-233`; strata 179-186, missing 187-195, intermediate 196-203, atoms 214-215 and 260-267, fold-average repeats 226-233 | verified |
| `data.has_missing_treatment` is unreachable for a continuous or vector dose (`causal_data.py:2358-2366` raises first; `has_missing_treatment` at 1095-1097 needs a declared indicator) | verified |
| `tuner_influence` 539-593, `powell_jacobian` 595-630, `cap_derivative` 632-686, `tuned_cap_at_atoms` 804-838 in `tuning.py` | verified |
| Powell's `J` already reads atom rows (`tuning.py:617-620` uses every at-risk residual) | verified |
| atom refusals in `regimen.py` 1650-1654 and 1674-1676; `_resolve_tuned_plan` 1530-1600 | verified |
| longitudinal `repeats` refusal `estimator.py:7062-7071`; fold-average options refusal 9559-9575 | verified |
| `_fold_fluctuations` 5972-6035 passes no rule options to `_fluctuate_node` | verified |
| `_POLICY_DECLARATION.estimated` at `policy.py:215-238`, `implementation_gap`, X75 | verified |
| `stratum_mixture` `_strata.py:837`, `refuse_empty_stratum_folds` 710; stratum blocks `point-treatment-tmle.md:526-535` | verified |
| OVB "fold-tuned" refusal reads `component_rows` (`omitted_variable.py:536-544`), so a fold-average fitted policy is refused with no code change | verified |
| Hjort and Pollard Theorem 2.1 (p. 3), Section 2A averaging remark, 3A "we only need a distribution function with a positive derivative at µ", 3B `D(y) = I{y ≤ µp} − p`, `J = f(µp)` (`hp.txt` lines 140-183, 291-345) | verified |
| Hubbard et al. Section 2, 2.1, Theorem 1 | not re-verified: a fetch of the publisher HTML returned 0 bytes. Consistent with the X40 plan's read (`git show 669391b9e6:X40-plan.md`, line 31) |
| A1 influence function `−(1{A ≤ θ0} − q)1{r}/(π f_c(θ0))` | verified (implicit differentiation; atoms away from `θ0` do not enter `dF/dx`) |
| A2: `θ_ε = a_k`, influence zero; A3 not pathwise differentiable | verified |
| atom term sign (+), `b_k = a_k + δ` (Shift, held iff `a + δ > cap`, `policy.py:340-345`), `b_k = a_k f` (Scale, `f > 0`) | verified, but see finding 1: the term is only reachable when `d(a_k)` is itself a declared atom |
| `J` with atoms = `E[H̃H̃' f_c] + Σ_k E[H̃H̃' p_k | index = a_k] f_index(a_k)`; Powell's box average converges to it (atom rows contribute `p_k 1{|index − a_k| ≤ h}/(2h)`) | verified (see minor 4 for the neighbourhood condition) |
| stratum mixture curve `Σ_s P_n(S=s) D_s + Σ_s (I(S=s) − P_n(S=s)) ψ_s` | verified |
| marginal "stratum caps" = population target of `SupportBoundary(LinearQuantileRegression(stratum indicators))` | true at the parameter level (population cell quantiles are unique under a positive continuous density); in a sample the LP argmin is an interval when `n_s q` is an integer, so the two fits can differ by one order statistic. The plan's test compares by quadrature, so it is fine |
| repeat median on the population target, classifier route | verified: every repeat targets one `Ψ(P0)`; the split enters only through the fold classifiers' `θ^{(-k)}` |
| linear-remainder verdict "not the linear-remainder form" | verified: no reduced regression on a fitted index; the kernel terms (including the new one in `c_n(H) − b_k`) enter times `P_n IF_θ = O_P(n^{-1/2})`, so only consistency matters |
| sizing: `c = 0.756` from R = 2,400; S1 `R ≥ 3,226`, R = 3,600, 0.9971 per arm, family 0.980; S2 `R ≥ 3,163`, R = 3,200, 0.9922, family 0.954; half-width 0.034 at 3,200 | arithmetic verified (command below); see major 3 for the S2 family count |
| CPU budget "1.8 CPU-s per one-fold fit and about 3x per five-fold" | not what the record says (minor 8) |

Sizing command and output:

```text
$ .venv/bin/python -c '...'   (P(R) = 2Φ(0.07√R/0.756 − 2.576) − 1)
800 0.0342 | 1600 0.7406 | 2400 0.95 | 3200 0.9922 | 3600 0.9971
k=7: per-arm 0.9927, R >= 3225.7 ; k=6: per-arm 0.9915, R >= 3162.5
fam7@3600 0.97997 ; fam6@3200 0.95427 ; fam10@3200 = 0.9922^10 = 0.925
c from guide points: R=800 -> 0.713, R=1600 -> 0.726, R=2400 -> 0.756 (so 0.756 is the conservative fit)
```

## Findings

### 1. Blocker: the atom-image refusal R-b3 makes the atom term unreachable on the plan's laws

**Evidence.** Every declared map at a node with atoms passes `_check_atom_images` (`policy.py:2557-2581`, R-b3, `different_estimand`): each declared atom must be sent to a declared atom on every row at risk, because a mass moved onto a dose with no recorded mass gives the assigned law an atom the observed law lacks, and the mean then contains a static-dose evaluation that is not pathwise differentiable. Plan 2.1 "Mixed-law ratio" says that given `θ_n` the map is a declared numeric cap, so this check applies to every tuned fit. Probe (`rb3.py`, point TMLE, atom at 0, 25% mass):

```text
cap 0.5  -> passes R-b3 (stops later at the q_bounds refusal)
cap 2.0  -> CapabilityError "policy 's' at the treatment moves the declared atom 0 to 1 (Shift(delta=1.0, cap=2.0)) ..."
```

So with one atom `a_k` and `Shift(δ)`, a fit is refused whenever `c(H) ≥ b_k = a_k + δ` on any at-risk row. Consequences:

- Term 2 of 2.1 is nonzero only when the boundary crosses `b_k`. With one declared atom that crossing is refused, so the term is either never reached or exactly zero.
- T75-a3 and S1 P3 (`LinearQuantileRegression(["W", "L2"])` with `b_k` inside the index range, atom at 0, `Shift(1.0)`) are refused on every draw. Their "atom-term-dropped" control cannot run, and if the boundary stays below `b_k` the term is zero, so the control cannot fail.
- T75-a4 ("`θ0 − b_k` equal to two bandwidths") is refused whenever `θ_n ≥ b_k`.
- A4 is moot for a single atom: `θ0 > b_k` is refused, and near `b_k` the fit refuses on some draws and not others.
- The plan never mentions R-b3.

P1, P2 and T75-a1 and a2 survive: on law Q with the atom, `F(0) = 0.555` and `F(1) ≈ 0.82`, so `θ0(0.6) < 1` and the atom is held (`p2.py` output: `F(0-)=0.305 F(0)=0.555`).

**Remediation.** State R-b3 in 2.1 as a condition of the parameter, and drop A4 to the case it covers. Rebuild every term-2 witness on a law where the image is an atom: for example atoms at 0 and 1 with `Shift(1.0)`, a boundary whose range crosses 1 and stays below 2 (or a third atom at 2), and bounded features. Derive the term there, where the mass `p_0` moves from atom 0 to atom 1 and `mixed_ratio` (`policy.py:1707-1774`) carries it. Redo T75-a3, T75-a4 and P3 on that law, and recompute the term's size and the control's expected ratio in the design test. Say that a tuned fit whose `θ_n` crosses `b_k` raises R-b3 on that draw, and pin that in a refusal test. Check that the S2 Q5 law keeps `θ0 < b_k`.

### 2. Major: the part (f) threshold premise is wrong; T75-f2, M75-f1 and M75-f2 test the wrong construction

**Evidence.** `score_columns` (`fluctuation/_score.py:123-144`) takes the mean over all `n` rows. A point fold column is zero off its fold, because `finish` multiplies the ratio by `rows` (`_tuned_policies.py:454-456`). So `P_n S_k = (n_k/n) P_{n,k} S_k`. Under `sample_size` the threshold is `1/n_u` (`_score.py:441-442`), so the pooled test `(n_k/n)|P_{n,k}S_k| ≤ 1/n` is exactly `|P_{n,k}S_k| ≤ 1/n_k`, the per-fold rule. Under `scaled_var` the two forms differ only by `log n` against `log n_k`. The longitudinal ruled solver also sums over "all the rows the solver receives" (`sequential.py:4369-4374`), and a fold solve receives all `n` rows with a fold mask (`sequential.py:5997-6011`).

So, on the shipped score scale:

- Giving a fold column the fold unit count, as 2.6 and T75-f2 propose, loosens the rule by a factor of `V`.
- In LTMLE, the "fold `StopContext` whose units are the fold's held-out rows" either fails `unit_influence`'s length check (`_score.py:382-386`) or is scaled the same wrong way.
- M75-f1 ("the pooled-unit threshold in each fold") is the correct construction, and M75-f2 ("the pooled `1/n`") is the shipped, correct point code.

The widening `V⁻¹ Σ_v |P_{n,v} S_v|` is not what `ParameterEstimate` adds: it adds `|score|`, the mean of the fold-average influence curve (`inference/influence.py:1144-1153`), which is `|V⁻¹ Σ_v P_{n,v} S_v|`, the exact remaining error.

**Remediation.**

- Drop the point change and open question 4. The point rule already reads per fold. That is result-neutral and needs no study.
- In LTMLE, pass the shipped `node_stop_context` (all `n` units) to each fold's `_fluctuate_node`.
- Rewrite T75-f1 as: each fold's statistic `|P_{n,v} S_v|` is at most `1/n_v` longhand. Make its mutation a fold-row context paired with full-`n` scores, which should fail.
- Keep the shipped widening `|mean IC|`, and test that it equals `|V⁻¹ Σ_v P_{n,v}S_v|`.

### 3. Major: S2 family size omits the multi-row cells

**Evidence.** Q2 reports three stratum rows and the marginal mixture, and Q4 reports both levels. If each reported row is a gated calibration row, S2 has 1 + 4 + 1 + 2 + 1 + 1 = 10 positives, not 6. At R = 3,200 the family pass probability is then 0.9922^10 = 0.925 < 0.95 (command above). With 10 positives the per-row target is 0.95^(1/10) = 0.99488, which needs R ≈ 3,420, so the smallest multiple of 400 is 3,600. Stratum rows at n = 2,000 rest on about 667 rows each, and their influence-curve kurtosis can differ, so `c` should not be assumed equal across rows.

**Remediation.** Declare which rows of Q2 and Q4 are gated. Count every gated row in the family. Size per row (pilot `c` per row) in the design test.

### 4. Major: P4 and P5 population-truth controls cannot fail, and the truth-substitution controls have no power rule

**Evidence.** P4 is an A2 law, so `θ_{n,v} = a_k` with probability tending to one, and every fold's map equals the population map. The fold-average truth then equals the population truth, and scoring at the population truth changes nothing. P5's fitter picks `δ` from {0.5, 1.0} with a 0.05 value gap on 1,600 training rows. The choice is the best `δ` on nearly every fold (the plug-in difference has an SD well below the gap), so again the two truths coincide. Q6 inherits P5's design. The control-power rule in section 5 covers only SE-ratio controls below the band ("expected ratio below 0.85"). It gives no rule for coverage controls (P4, P5, Q6 population truth; Q2 pooled-tuner truth, where T75-b1 states the gap is only "more than 0.01"; Q3 respondent-tuner truth). It also gives no rule for the above-band control of P2. That control is probably powered: a rough one-node calculation on law Q with the atom gives SE ratio 1.14 to 1.45 (`p2.py`: `deriv=0.0747 sd(term)=0.1616 sd(Dproxy)=0.2987`), but the plan does not compute it.

**Remediation.** For each truth-substitution control, compute in the design test the expected bias in SEs and the coverage power at the declared R, and keep it only above a declared floor. Move P4's control to an A1 fold-average cell, or drop it and say why. For P5 and Q6, use a fitter whose fold choice varies (a near tie or a continuous `δ`) for the control, or drop the control with a reason. Declare the mirror rule for above-band controls (expected ratio at least 1.15) and apply it to P2.

### 5. Major: `FittedPolicy` compositions are not all refused; the caller list for `declares_data_dependent` is incomplete

**Evidence.** `declares_tuned` has callers the plan does not list:

- `longitudinal/hazard.py:4853` (the hazard-path refusal: a fitted regimen would not be refused on the out-of-scope hazard path);
- `_support.py:1317-1320` (the `tuned_cap` support option);
- `estimators/tmle.py:2258, 2413, 2466, 2766, 2781, 2798` (planned-fit preview and classifier counts);
- `tmle.py:5674-5676`, which gates `refuse_tuned_compositions`.

That function holds the point refusals of `cv_evaluation=True`, `targeting_scheme="fold"`, the bootstrap and `repeats` on the fold-average target. A `FittedPolicy` must take each of these refusals, plus R-e4 (one fold) and `msm=`. The plan does not say so, and section 4.2 tests R75-1 to R75-4 only. Nor does the plan say what happens when `fit` returns a policy with a tuner cap, a `policy_kind="estimated"` policy or another `FittedPolicy`.

**Remediation.**

- List every caller (`grep -rn declares_tuned src/` gives about 30 sites) with its decision.
- Extend the hazard refusal, R-e4, `msm=`, bootstrap, `repeats`, `cv_evaluation` and `targeting_scheme` refusals to `FittedPolicy`, with pre-fit tests.
- Refuse a returned policy that is itself data-dependent.
- Give the support key a `fitted_policy` value through `_support.py`.

### 6. Major: atom refusals at vector components and mixed-node components are lifted without a derivation or a witness

**Evidence.** Section 3 deletes `tuned_cap_at_atoms` and drops `_tuned_policies.py:263-267` (atoms on a tuned component of a vector treatment) and `regimen.py:1650-1654` (atoms on a component of a mixed node). The theory (2.1) and the tests (T75-a1 to a5) cover a scalar dose only. A `JointPolicy` component adds branch-weighted slots (`_tuned_policies.py:466-481`). At a mixed node the density route reads a chain-rule joint density with its own atom-image rules (`joint_density.py:1178-1210`). The roadmap's acceptance asks for an exact-law check with a nonzero witness for each part that ships.

**Remediation.** Keep both component refusals (re-pointed at a roadmap id, or at X75 itself if the row keeps them open). Otherwise add the component derivation and a joint-policy witness with its mutation control.

### 7. Major: section 6 does not answer every sensitivity and assessment operation

**Evidence.** The table covers plots, refute, the support check, the omitted-variable bound, validation and `diagnostics.tuning()`. It gives no answer for:

- `evalue`;
- `marginal_sensitivity_bounds` (`sensitivity/marginal.py:420` refuses policies);
- simulated confounding;
- `missingness_tilt`, which part (c) makes newly reachable with `delta=` and which refuses a dose at `missingness.py:205-229`, X57;
- `positivity_report` and the truncation curves (`positivity.py:1347-1352`);
- balance;
- `variable_importance`;
- the full-refit bootstrap on the population target under strata, `delta=` and `intermediate=`;
- `simultaneous_bands`.

Process step 2 requires an answer per operation.

**Remediation.** Add a row per operation with its code path and test, or with its refusal code, text and roadmap id. Most are existing dose refusals, so this is cheap.

### Minor

1. **The density normalisation in the A1 influence function.** "The kernel density over the non-atom at-risk rows" must divide by the weight of all at-risk rows, so that it estimates `f_c`, the sub-density. Dividing by the non-atom rows gives `f_c/(1 − Σp)`, which on the plan's laws is 1.33 times too large in the tuner term. Silverman's scale for the density and for the continuous derivative kernel should also exclude atom rows. Specify all three, and add a mutation control M75-a1b that normalises by the non-atom count.
2. **M75-b2 may be vacuous.** At a point treatment every row is at risk, so the within-stratum share `π_s` and the pooled share `π` are both 1, and "the stratum `IF_θ` with the pooled share" changes nothing. Define the normalisation exactly: the prefactor `I(S=s)/P(S=s)` against `tuner_influence(at_risk=stratum rows)`, whose `share = P_n(S=s)` would divide twice. Make M75-b2 that double division, or the joint-density normalisation of `f_s`.
3. **T75-a3 cannot run in the fast tier at n = 200,000 through the fit.** `_linear_quantile` at n = 20,000 took 13.4 s, and at n = 200,000 it did not finish in 265 s (`lp.py`, exit 124). Evaluate Powell's `J` at the quadrature `β0` on a large sample without the LP, and set the 2% tolerance from its Monte Carlo SD. The atom block uses about `n p_k 2h f_index` rows, about 465 at n = 200,000, so its relative SD is about 5%.
4. **Hjort and Pollard conditions.** For (2.2) at `β0`, the index density and `E[H̃H̃' p_k | β'H̃ = a]` must be continuous in `(β, a)` near `(β0, a_k)`, not only at `β0`. Two refinements to R75-3:
   - "`A_i = β_n'H̃_i`" needs a stated numeric tolerance (HiGHS residuals of about 1e-9).
   - The signature misses an index atom whose continuous coefficient is zero at `P0`, which is a contract condition. The A3 and A4 diagnostic also has no boundary analogue: the index mass near `a_k` or `b_k`.
5. **Mis-cites.**
   - `longitudinal-tmle.md:753-873` holds no mixed-law or atom content. Cite `mixed_ratio` (`policy.py:1707-1774`) and R-b3 (`policy.py:2557-2620`).
   - `point-treatment-tmle.md:2895-2899` is a density-learner table, not the missing-outcome policy composition.
   - `probe_doses` is at `_tuned_policies.py:405-413`.
6. **Shared tests not listed.** `test_point_tuned_components.py:48, 463` and `test_mtp_tuned_components.py:669-673` import `tuned_cap_at_atoms`, which the plan deletes. `test_point_tuned_caps.py:648` and `test_mtp_tuned_caps.py:322` pin the options refusals. Add them to 4.2.
7. **Docs list.** Add:
   - the frozen-map tables of `validation-methods.md` at 3455 and 3723, which section 6 says extend to fitted policies;
   - `scope-and-refusals.md:171` (the OVB fold-tuned row);
   - `roadmap.md:74` and `:105` (priority line and index row);
   - `method-evidence/validation-grid.md` and `technical-reference/index.md` for the new rows;
   - the roadmap edit narrowing part (c).

   A grep of `docs/` and `tests/` for X75 finds only these sites and the ones the plan already names (the notebook hits are base64).
8. **CPU basis.** `mtp-tuning`'s 22 CPU-h is a brief estimate at smoke seconds for the primaries plus 6 arms × 7,200, about 45,200 fits, or 1.75 CPU-s per fit averaged over arms of which 4 of 6 are cross-fitted (`property-replicates.parquet` cell names). Applying "3x per five-fold" on top counts the folds twice. The budget errs high (about 25 to 30 CPU-h for S1), which is harmless, but restate how it was derived.
9. **R-e3 against `FittedPolicy`.** On the fold-average target an outcome-reading `SupportBoundary` stays refused (R-e3, X11), while a `FittedPolicy` may do the same thing. Point R-e3's alternative at `FittedPolicy(target='fold_average')`. In the contract, cite the shipped learned-rule precedent: the CV-TMLE boundary study covers 0.894 at a non-unique limit. P5's 0.05 gap tests only the regular case.
10. **S2 red-cell reading.** S2's red-cell reading is not declared. Section 5.1 declares S1's only.

### Nits

1. 2.1 term 2, middle expression: `E[W 1{A=a_k} Δm f_{c(H)}(b_k | ·) ∂c/∂θ]` should read `E[W 1{A=a_k} Δm ∂c/∂θ | c(H) = b_k] f_{c(H)}(b_k)`. The kernel estimator as written is right.
2. The header says "Plans at `2db0627b`". The reviewed state is `5e83bb71`.

## Open questions

1. **Marginal row under strata.** Agree: the mixture under its own label. It is a well-defined policy, and its curve is right (verified above).
2. **May a fitted policy read the outcome?** Agree on the fold-average target. Hubbard et al. Theorem 1 allows arbitrary dependence on the training rows, and each fold's TMLE uses nuisances and a policy fixed given those rows. For a discrete choice, condition (ii) holds whenever the best value is unique, because the choice is then eventually constant. It fails at a tie, and the plan says so. Add minor 9.
3. **Warn, not refuse, at A3.** Agree. A3 is a condition on `P0`, like positivity, and not a composition, so guide/science.md's refusal rule does not apply. A sample-edge refusal would be a data-driven selection. A4 shrinks under finding 1.
4. **Point fold threshold.** Disagree (major 2): the shipped point rule is already the per-fold rule. Change nothing at the point; give LTMLE the all-rows context.
5. **Non-parametric `SupportBoundary` at atoms, fold-average target.** Agree. R-b3 applies per fold map. With no study cell it reads experimental; say so.

## Remediation (plan rev 2)

| finding | adopted or rejected | section changed | reason for a rejection, or note |
| --- | --- | --- | --- |
| 1 (blocker) R-b3 | adopted | 1.1 (kept R-b3 row), 2.1 (atom-image rule, condition A0, term 2 for an atom moving onto an atom, A4 restricted), 4.1 (T75-a3, a4 on law Q2A with atoms at 0 and 1; T75-a8 per-draw R-b3), 5.1 (P3 on Q2A), 5.2 (Q5 keeps the atom held) | |
| 2 (major) part (f) premise | adopted | 1 (scope row), 2.6 rewritten, 3 (`tmle.py` unchanged, `sequential.py` passes the all-rows context), 4.1 (T75-f1 rewritten, T75-f2 and M75-f2 dropped), 9 (old question 4 removed) | |
| 3 (major) S2 family | adopted | 5 (S2 gates 10 rows, R = 3,600, per-row `c` from pilots), 5.2 (gated-rows column) | |
| 4 (major) control power | adopted | 5 (control-power table with floors for below-band, above-band and truth-substitution controls), 5.1 (P4 moved to an A1 law; P5 and Q6 use a root-finding fitter whose fold policies differ at first order) | |
| 5 (major) FittedPolicy compositions | adopted | 1.1 (R75-5, R75-6), 2.5, 3 (every `declares_tuned` caller with its decision), 4.1 (T75-e3) | |
| 6 (major) component atoms | adopted, by shipping them | 1 (scope row), 2.1 ("Dose components"), 3, 4.1 (T75-a6, T75-a7), 4.2 | shipping with a derivation and witnesses is the better option on the merits (Eric's best-option rule), and keeps no X75 refusal open |
| 7 (major) assessment operations | adopted | 6 (rows for `evalue`, marginal bounds, simulated confounding, `missingness_tilt`, positivity and truncation, balance, `variable_importance`, the bootstrap, `simultaneous_bands`) | |
| minor 1 density normalisation | adopted | 2.1 ("Estimating `f_c`"), 3, 4.1 (M75-a1b) | |
| minor 2 M75-b2 | adopted | 2.2, 4.1 | |
| minor 3 T75-a3 speed | adopted | 4.1 (Powell's `J` at the quadrature `β0` without the LP, tolerance from its Monte Carlo SD) | |
| minor 4 Hjort and Pollard conditions, R75-3 | adopted | 2.1 (continuity in `(β, a)`, numeric tolerance, the zero-coefficient case as a contract condition, boundary diagnostics) | |
| minor 5 mis-cites | adopted | 0, 2.1, 2.3, 3 | |
| minor 6 shared tests | adopted | 3, 4.2 | |
| minor 7 docs list | adopted | 7 | |
| minor 8 CPU basis | adopted | 5.1 (restated from 1.75 CPU-s per fit over the mix; S1 about 21 CPU-h) | |
| minor 9 R-e3 against FittedPolicy | adopted in part | 1.1 (R-e3's alternative names `FittedPolicy`), 2.5 (the tie failure of condition (ii)) | the learned-rule boundary-study precedent is not cited: this plan has not read that study's record, and the contract states the condition directly |
| minor 10 S2 red-cell reading | adopted | 5.2 | |
| nit 1 term-2 expression | adopted | 2.1 | |
| nit 2 plans commit | adopted | header | |
