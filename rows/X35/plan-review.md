# X35 plan review (plan rev 1)

**Verdict: amend then implement.**

Counts: 0 blocker, 6 major, 9 minor, 4 nit.

Reviewed 2026-11-14 against cleverly-tmle `709e2207` (`git log --oneline -1` printed
`709e220 Merge pull request #645: heavy inverse-weight intervals (Fix-5)`). The scratch scripts
behind every number are in `/tmp/claude-0/x35-review/` (`laws.py`, `witness.py`, `gateaux.py`).
Each was run with `cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python <script>`.

Section 2 is correct on its own terms. The derivation holds without the pending Hahn reading. The
gaps are in the scope of readers and the study API, in the exact-law coverage of the claimed
compositions, in the acceptance witness as written, and in the sizing of the study.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| $D_{\text{KS}}$ is the Gateaux derivative of $\Psi_{g_0}$ with $g_0$ fixed (2.2) | **correct**. Numerically on `tests/discrete_law.py`: `max|gateaux - D_KS|` = 4.4e-16 (att) and 8.9e-16 (atc). The shipped `eif("att")` differs from it by 0.154 (`gateaux.py`) |
| $D_{\text{KS}}\perp T_g$, canonical in $\mathcal M_{g_0}$; $\Pi(D_{\text{AM}}\mid T_g)=(A-g_0)(\tau-\psi)/p_0$ (2.2) | correct. $E[D_{\text{KS}}\mid A,W]=g_0(\tau-\psi)/p_0$ is free of $A$, and the difference has conditional mean zero given $W$ |
| variance gain $E\{g_0(1-g_0)(\tau-\psi)^2\}/p_0^2$ (2.2) | correct. `VarAM-VarKS-gain` = -2.5e-17 on the discrete law (`witness.py`) and 0.0 on Law S (`laws.py`) |
| ATC and multi-arm forms (2.2) | correct. The conditioning arm is the reference for `atc[a vs r]` (`src/cleverly/inference/influence.py:3548`, `tests/discrete_law_multi.py:166-171`). The residual columns match `src/cleverly/fluctuation/submodel.py:1017-1063` and `1066-1102` |
| expansion with no second-order remainder; the shipped column with $1/P_n(A=a)$ suffices (2.3) | correct. A constant rescaling of the column leaves the solved equation unchanged, and $P_n g_0(\hat\tau-\hat\psi)=0$ holds by construction. This holds under weights (weighted score, weighted ratio), `target_weights=True` (same equation), stacked pooled and fold targeting, and `repeats` (median of draws). Under `cv_evaluation=True` fold plug-ins average to the pooled form up to $O_P(n^{-1})$. Strata are covered: `_stratified_submodel` (`tmle.py:5543-5600`) solves one block per stratum with that stratum's arm shares, and `_stratum_estimates` (`tmle.py:6395-6477`) reaches `_estimates_for` with `index=`, so slicing the declaration works. `cv_evaluation` with strata refuses att/atc (`_strata.py:436-442`) |
| missing outcomes: canonical gradient in the model with $g_0$ known and $\pi$ unknown; remainder is the shipped product (2.4) | correct. With $\hat\pi$ the column gives $P_0 g_0(\tau^*-\tau_0)+P_0[\text{residual}]=E[g_0(\pi_0/\hat\pi-1)(\bar Q_0-\bar Q^*)]$, a product. The residual has mean zero given $(A,W,\Delta)$, so the curve is orthogonal to the $\pi$ scores too |
| linear-remainder verdict: not of the pattern (2.3) | correct. No regression is fitted on an estimated index. It matches the audit rows "TMLE ATT and ATC" and "known mechanism" (`guide/linear-remainder-audit.md:65,67`) |
| refusal 1 is needed with an estimated $g$ (2.3) | correct. The weighting term then adds $P_0\{(g_n-g_0)(\tau-\psi)\}/p_0$ (but see finding 9 on its wording) |
| bounds refusal already checks the ATT pair (2.4) | correct (`tmle.py:2285-2323`; pair from `utils/bounds.py:123-150`: ATT pair `(0.025, 0.975)` under `"auto"`) |
| `KNOWN_CTMLE_REFUSAL` at `tmle.py:2278`; DRTMLE refuses att/atc (`drtmle.py:548`) | correct (548 is the docstring list; the subclasses take `**kwargs`, `drtmle.py:643`) |
| `outcome_by_arm` validation `tmle.py:1340-1345`; docstring `tmle.py:1073` | correct (validation at 1336-1341) |
| internal constructor copies at `tmle.py:4501`, `4648`, `4795` | **wrong for two of three**: see finding 10 |
| `TargetContext` `targets/base.py:409-500`; `_conditional` `builtin.py:864-888`; `att_estimate` / `_conditional_effects` `influence.py:3479-3559` | correct. `TargetContext(` is built at one site only (`tmle.py:6199`), so one new field reaches every built-in target |
| `TMLEConfig` `base.py:118-192` | correct. Its own comment says re-solvers (truncation curve, MNAR tilt) read the config |
| support key `_support.py:807`, defaults `_support_rows.py:85-95` | correct. `src/cleverly/estimators/_option_support.py:11-18` also lists every option and its rows, and it needs the new line (finding 15) |
| study API takes the estimator object (3.5) | **wrong**: see finding 2 |
| doc line refs `point-treatment-tmle.md:1178-1290`, `1212`, `606-623`, `73-81`, `1250-1265` | correct (the table row is at 1213) |
| a constant declared $g$ passes the known-mechanism preflight | correct. `known_mechanism.py:332-334` asks only for finite values in (0, 1) and rows that sum to one. A constant 0.49 lies inside both the ATT pair and the mean pair at n = 2,000 (5/(√n log n) = 0.0147) |
| Law S positivity against `g_bounds="auto"` for the ATT pair | correct. $g_0\in[0.116, 0.874]$ (`laws.py`: `g range 0.1159 0.8735`), inside `(0.025, 0.975)` |
| the wrong-mechanism control fails the bias margin | correct and well powered. ATT bias = ATE − ATT = 1.0 − 1.6631 = −0.663, which is −10.3 SD of the known-score estimate at n = 2,000. ATC: +0.637, 9.8 SD (`laws.py`). The margin is 0.25 SD (`tests/studies/evidence/registry.py:39`) |
| efficiency gate power | correct in order of magnitude. The exact SD ratios are 0.9014 (ATT) and 0.9081 (ATC) (`laws.py`). Since $\operatorname{Cov}(D_{\text{AM}},D_{\text{KS}})=\operatorname{Var}D_{\text{KS}}$, the paired correlation is the ratio itself (about 0.90), and the SE of the log SD ratio is $\sqrt{(1-0.90^2)/R}=0.014$ at R = 1,000. The 99% upper bound is then about 0.93, so power is near 1 |
| `tests/discrete_law.py` and `test_influence_gateaux.py` can host the functionals with `G` fixed | correct. `gateaux_eif(lambda p: att_known(p))` with the module's `G` as a constant works (`gateaux.py`) |
| nonzero witness of the changed term exceeds 1e-2 (4.2) | correct: max $\lvert(A-G)(\tau-\psi)/p\rvert$ = 0.154 |
| variance-witness identity exact at 1e-10 (4.3) | **wrong as written**: see finding 4 |

## Findings

### 1. major: readers that recompute the ATT are not enumerated, and several compute the arm-mean form

Evidence. Section 2.4 says each reader "reads the option from `TMLEConfig`", and "implementation
lists them". Several readers never reach `_estimates_for`. Each rebuilds the ATT/ATC from the arm
indicator.

- MNAR tilt: `src/cleverly/sensitivity/missingness.py:983-991` computes
  `np.average(contrast, weights=weights * indicator)`. At γ = 0 the row is overwritten by the
  fit's psi (`missingness.py:719-723`). A known-score fit would get a curve whose origin uses the
  g-weighted form and whose other rows use the arm-mean form: a step at the origin, and a
  different estimator off it. The targeted tilt reads the same indicator
  (`sensitivity/_tilt_targeting.py:579`), and so does the target classifier
  (`missingness.py:597`).
- Omitted-variable bound: the DR estimator of $\nu^2$ uses $m(O,\alpha)$ with the conditioning
  indicator over the share (`sensitivity/omitted_variable.py:1623-1652`, `2018-2024`). For
  $\Psi_{g_0}$ the functional is $m(O,\alpha)=g_0\{\alpha(1,W)-\alpha(0,W)\}/p$. The Riesz
  representer is the same for both forms, $(A-(1-A)g_0/(1-g_0))/p$, but $m$ differs, so $\nu^2$
  and the bound are computed for the other parameter. OVB admits a declared mechanism
  (`omitted_variable.py:3155`).
- Marginal sensitivity bound: `sensitivity/marginal.py:1017-1068` builds the ATT from
  $E[Y(0)\mid A=1]P(A=1)$.
- The mechanism stack: `sensitivity/_mechanism_stack.py:823`.
- Placebo refutation: the declared mechanism is dropped and the refit estimates $g$
  (`point-treatment-tmle.md`, "Readers" table). A copied estimator with
  `conditional_form="known_score"` then meets refusal 1, so the refutation breaks on every
  known-score fit.
- Readers that are fine: `retarget` (`tmle.py:4938`) and the truncation curve go through
  `_estimates_for`. Bootstrap and `refit` use `copy.copy(self)` (`tmle.py:1914-1927`), and
  `KnownMechanism.subset` (`data/known_mechanism.py:202`) carries the declaration. The score
  check (`validation/score.py:935-1000`) reads the score columns, which do not change.

Remediation. Put a reader table in the plan with one row per reader: MNAR tilt (plug-in and
targeted), OVB, marginal bound, mechanism stack, placebo, subset refutation, E-value, truncation
curve, retarget, bootstrap, refit, `variable_importance` and simulated confounding. For each row
state carry (with the arithmetic) or refuse (with the sentence). For placebo, either refit with
`"arm_mean"` and say so in the report, or refuse. Add one fast test per row: the γ = 0 MNAR
point equals the next row's limit, OVB carries or refuses, placebo runs or refuses with the named
reason.

### 2. major: the study API does not take the estimator object, so the option never reaches `CausalStudy`

Evidence. Plan 3.5: "`PointTreatment`/`CausalStudy` take the estimator object ... no
design-field change." `CausalStudy.estimate` takes `method: str | EstimationMethod`
(`src/cleverly/study.py:6210-6216`, `6410-6438`). Point options travel through `TMLEMethod`
specs. For `outcome_by_arm` that is the `ModelSpec` field (`methods.py:519`), `SHORTCUTS`
(`methods.py:956`), the longitudinal point-only list (`methods.py:1017`) and the translation to
`TMLE` kwargs (`methods.py:1326`). Without this plumbing, `study.estimate("tmle",
conditional_form="known_score")` is not a recognized override.

Remediation. Add the field to a spec (finding 19 suggests `Targeting`), to `SHORTCUTS`, to the
point translation and to `_LONGITUDINAL_POINT_ONLY`. Make the method subclasses that cannot
carry it (`DRTMLEMethod`, `CollaborativeTMLEMethod`, `AdaptiveIPTWMethod`, `EPMethod`, IPSI,
longitudinal) refuse it. Test the study path end to end, and the refusals.

### 3. major: claimed compositions without an exact-law check (missing outcomes, multi-arm)

Evidence. Section 1 covers `delta=` and multi-arm with intervals. Section 4 has no exact-law test
for `delta=`. The multi-arm check (4.4) compares the curve with "the formula with the shipped
column", which restates the code. The plan says "a three-arm discrete law if one exists in the
module". One exists in another module: `tests/discrete_law_multi.py` (K = 3, `G` of shape
(3, 3), longhand `att[`/`atc[` at `:166-171`). The missing-outcome law
`tests/discrete_law_mar.py` has a fixed `G` (`:59`), `PI` (`:64`) and a weighted variant
(`:392-447`). CLAUDE.md requires an independent check for each changed term.

Remediation. Add `att_known` / `atc_known` with fixed `G` to `discrete_law_mar.py` and
`att_known[a vs r]` / `atc_known[a vs r]` to `discrete_law_multi.py`. Assert the reported curve
against `gateaux_eif` at 1e-12 on both. Keep 4.4 only as a plug-in witness on a sampled frame
(finding 12).

### 4. major: the variance witness (4.3) cannot pass as written, and its control is wrong

Evidence.

- The reported variance uses `np.var(ic, ddof=1) / n` (`src/cleverly/inference/cluster.py:155`).
  So $n(\mathrm{SE}_{\text{AM}}^2-\mathrm{SE}_{\text{KS}}^2)=\frac{N}{N-1}\times$gain.
  `witness.py` prints `n*(SE_AM^2-SE_KS^2) with ddof=1 = 0.0017260147346689107 differs from gain
  by 1.7260147346441317e-06`. That fails 1e-10.
- The control law "constant τ **or constant G** ... gives equal SEs" is false for constant G. The
  gain is $c(1-c)\operatorname{Var}(\tau)/c^2>0$. `witness.py` prints `constant G=0.4: gain
  0.0023999999999999946 SE ratio 0.9986568160492424`, and `constant tau=0.3: gain
  2.6e-33`. A randomized trial with a constant $g$ is exactly where the option gains, which the
  user-guide paragraph should also say.
- On the base law the gain is real but small: SE ratio KS/AM = 0.99909.

Remediation. Assert $(N-1)(\mathrm{SE}_{\text{AM}}^2-\mathrm{SE}_{\text{KS}}^2)$, or
$n\,\mathrm{SE}^2\cdot(N-1)/N$, against the longhand gain at 1e-10. Use only the constant-τ
variant as the equal-SE control (`cell_counts(q=[[.4,.7],[.2,.5],[.6,.9]])` realises exactly).
Add the constant-G variant as a positive case that must show a gain. Correct the zero-gain
condition in 2.2 and in the docs (finding 18).

### 5. major: the correct-Q̄ known-score cells are not calibration cells, and R = 1,000 is fixed before sizing

Evidence. The accuracy gate is "bias margin, coverage floor, SE-ratio band". With the shared
sanity band (0.80, 1.20) and the coverage floor 0.90 (`registry.py:41-45`), a known-score SE
that is 10% too small passes. A smaller, calibrated interval is the row's claim. The
two-sided `interval_calibration` rule (`property_verdicts.py:395-438`: SE ratio within
(0.93, 1.07) and coverage within (0.92, 0.98)) is the instrument for the cells where both
nuisances are right, and Law S with correct OLS and declared $g_0$ is one. Pass probability of a
perfectly calibrated cell under that rule, by normal approximation (one-off `python -c`; guide
values 0.16 at 800 and 0.80 at 1,600 agree):

```text
1000 P(se band)=0.421 P(cov band)=0.886 joint~0.373
1600 P(se band)=0.834 P(cov band)=0.989 joint~0.824
2000 P(se band)=0.936 P(cov band)=0.998 joint~0.934
2400 P(se band)=0.977 P(cov band)=1.000 joint~0.977
```

The plan fixes 1,000 per cell, then says the pass probabilities are "computed in the
declaration". `guide/studies.md` "Sizing" requires the reverse.

Remediation. Make the Law S correct-Q̄ ATT and ATC known-score cells (in sample and stacked)
`interval_calibration` cells. Set `efficiency_bounds` to the exact SD of $D_{\text{KS}}$ (2.8745
ATT, 2.8989 ATC per unit n, `laws.py`), so `efficiency_empirical_ratio` reads the attained
bound. Size R in the design test to a family-wise pass probability of at least 0.95 (about
2,400 per cell, or 2,800 for four cells). Recompute the budget; OLS fits keep it small.

### 6. major: the efficiency gate is not defined well enough to declare

Evidence. The gate requires "its point value lies within a declared band around the exact
ratio". The band is not given, and its pass probability is not computed. A point-in-band test is
not equivalence-shaped as the registry's other rules are (`registry.py:28-32`, `53-58`). No
verdict function exists for a paired SD-ratio gate; the existing efficiency reading is
`efficiency_empirical_ratio` against a bound (`property_verdicts.py:405-429`).

Remediation. State the gate as: the 99% paired-bootstrap interval of the SD ratio lies inside
[0.901 − δ, 0.901 + δ] for the ATT, and the same around 0.908 for the ATC, and its upper end is
below 1. Fix δ, for example 0.04. Compute the pass probability from SE(log ratio) ≈
0.0138·√(1000/R) (finding 5 numbers). Name the verdict function and its design test.
Alternatively, read efficiency through the two `efficiency_bounds` cells (AM against 3.1889,
KS against 2.8745) and add only the one-sided paired "ratio < 1" gate.

### 7. minor: CDE (`intermediate=`): the shipped ATT supports it, and refusal 4's reason does not hold

Evidence. The CDE ATT and ATC ship: `tests/unit/test_influence_gateaux_cde.py:53` lists
`"att", "atc"`, and `ControlledDirectEffect(intermediate=0.0, contrast=ATT())` appears at
`tests/unit/test_causal_study.py:1650`. Refusal 4 gives "conditions on a second, estimated
mechanism" as its reason. `delta=` does the same and is supported.

Remediation. See 8.3 below: support it with a fixed-`G` functional on
`tests/discrete_law_cde.py` (`G` at `:74`, longhand att at `:213-216`). Otherwise refuse with the
true reason: no exact-law test has been written for that composition yet
(`IMPLEMENTATION_GAP`).

### 8. minor: the weighted exact-law test must declare the tilted mechanism

Evidence. `WEIGHT_FUNCTIONS["treatment_and_outcome"]` moves `G` (`tests/discrete_law.py:676-684`).
By the shipped convention the declaration is the tilted law's mechanism
(`point-treatment-tmle.md`, "Weights"). Holding the module's `G` fixed under that tilt states a
different parameter.

Remediation. Use `baseline` weights with `G` fixed, or declare the tilted $g$ (`DiscreteLaw(tilt(...)).g`)
and hold that constant in the functional. Say which in the plan.

### 9. minor: refusal 1 overclaims, and its reason code does not exist

Evidence. "the estimate is not root-n consistent". With a parametric MLE $g_n$ the g-weighted
plug-in is root-n consistent, and only its curve lacks the $g$ term. No
`UNSUPPORTED_COMPOSITION` exists in `RefusalReason` (`src/cleverly/_refusal.py:49-53`).

Remediation. Use: "the weighting term then carries the first-order error of g_n, which the
reported curve omits, so no interval holds". Use `INFERENCE_GAP`.

### 10. minor: two of the three "constructor copies" are nuisance-fit calls

Evidence. `tmle.py:4501` and `tmle.py:4648` pass `outcome_by_arm` to `fit_nuisances(` (the
second inside `_inner_rule_nuisances`). Only `4795` is the `TMLEConfig` build.

Remediation. Pass the option to the config and the estimate context only. Copies made with
`copy.copy(self)` (`tmle.py:1914-1927`) carry it automatically.

### 11. minor: the stacked Law S cell needs a declared `q_bounds`

Evidence. A cross-fitted continuous outcome refuses `q_bounds=None`
(`tmle.py:2950-2958`), and the fit "raises on an outcome outside them" (`utils/bounds.py:60-61`).
Law S has Gaussian noise.

Remediation. Declare `q_bounds` with a computed per-study exceedance probability (for example
±15, where |mean| ≤ 5.8), or use bounded noise.

### 12. minor: the plug-in change vanishes on the exact law

Evidence. On the exact law the treated mean of τ equals $E[g\tau]/E[g]$. So check 1's estimate
assertion cannot tell the two forms apart, and the change in the plug-in vanishes at the truth.
Check 4.4 computes the plug-in on a sampled frame, but only at three arms. It also never asserts
that the result differs from the arm-mean value.

Remediation. On a sampled binary and a sampled three-arm frame, assert that the estimate equals
the longhand $\sum w g_c\tau^*/\sum w g_c$, and that it differs from the `"arm_mean"` estimate
by more than a named floor.

### 13. minor: Law B three-arm ATT and ATC truths do not exist

Evidence. `tests/studies/known_mechanism_law.py:115-140` `truth(arms)` returns att/atc only when
`arms == 2`.

Remediation. Add the three-arm conditional truths by quadrature (weights $g(c\mid W)$) in the
declaration, with a design test.

### 14. minor: the linear-remainder verdict sentence ignores `delta=`

Evidence. 2.3 says "the remainder is identically zero at g = g0". With `delta=` it is the
product with $\hat\pi$ (2.4).

Remediation. Write: "zero on complete data; the shipped product of the observation-mechanism
and outcome errors under `delta=`".

### 15. minor: the page list is incomplete

Evidence. The `grep -rn "X35\|does not ship it\|known-score\|known score\|Hahn" docs/ tests/ src/`
hits outside the plan's list are:

- `tests/studies/known_mechanism_law.py:152` ("Hahn 1998, Theorems 1 and 2 compared"), an
  unread-source citation in code;
- `docs/technical-reference/method-evidence/known-treatment-mechanism.md:26-29` (ATT/ATC versus
  R `tmle`);
- `docs/references.md:847` (in the plan).

Not hit by the grep but owning the option: `docs/user-guide/conditional-effects.md` (the
ATT/ATC reader page), `ModelSpec`/`Targeting` docstrings and
`docs/user-guide/methods-learners.md` once finding 2 lands, and the option table in
`src/cleverly/estimators/_option_support.py:11-18`.

Remediation. Add them to section 6. Check the Hahn citation in `known_mechanism_law.py` against
the sources file when it lands.

### 16. nit: Law S range

$g_0\in[0.116, 0.874]$, not [0.13, 0.89].

### 17. nit: planning values

`/tmp/claude-0/law2.py` draws $W_1\sim N(0,1)$ (Hermite), not the uniform of Law S. The exact
Law S values are 0.9014 and 0.9081.

### 18. nit: zero-gain condition

The gain is zero when "τ0 = ψ0 on {0 < g0 < 1}". "Constant τ" says the same under the ATT
positivity condition, but finding 4 shows how it was misread as "constant G".

### 19. nit: control constant

Declare the control constant as a fixed number (0.49, the population $P(A=1)$) rather than a
per-draw $\hat p$, so the population bias is one quadrature value.

## Open questions

- **8.1 Default.** Keep `"arm_mean"`. This is the roadmap contract and is accepted. The wrong-Q̄
  argument in 2.3 is right: away from a consistent $\bar Q$ neither curve dominates.
- **8.2 Name.** `conditional_form` is fine. In the study API (finding 2) put it on `Targeting`
  (it is a plug-in choice after the fluctuation) with the same name. Do not reuse `form`, which
  is AdaptiveIPTW's support-key option (`_support.py:822`).
- **8.3 CDE.** The shipped CDE ATT exists (finding 7). Support it: `tests/discrete_law_cde.py`
  has a constant `G`, so the fixed-`G` functional is a few lines. That law also carries `PI`, so
  it additionally covers `delta=` beside `intermediate=`. The support key keeps such fits
  experimental without a cell. Refuse only if that test is not written, and then with the
  corrected reason.
- **8.4 Sample versus population ATT.** Agree, with one more sentence. The known-score interval
  is calibrated for the population ATT. As an estimator of the sample-treated ATT,
  $\hat\psi_{\text{KS}}-\text{SATT}$ carries the extra term $-(A-g)(\tau-\psi)/p$, while
  $\hat\psi_{\text{AM}}-\text{SATT}$ does not. So for a question about the treated units in the
  sample, use `"arm_mean"`. This has no code consequence.
