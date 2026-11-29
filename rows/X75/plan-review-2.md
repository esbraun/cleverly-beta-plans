# X75 plan review 2 (rev 2)

**Verdict: amend then implement.**

Read at plans `8cb5c45c` (`rows/X75/plan.md` rev 2; diff `git diff 5e83bb71 8cb5c45c -- rows/X75/plan.md`), code at cleverly-tmle `197a7f5c`. Narrow repeat review: the remediation items of `plan-review.md` (rev 1) and the text they touched. Items accepted in review 1 were not re-raised.

Counts: blocker 1, major 3, minor 3, nit 2.

## Remediation items

| rev 1 finding | fix verified? | note |
| --- | --- | --- |
| 1 (blocker) R-b3 | verified, with new finding 1 (blocker) and minor 1 | Q2A works for a boundary. `resolve_tuned_policy` lowers a `LinearQuantileRegression` cap to two pieces, moved `(-inf, c(h) − δ]` (closed right) and held (`policy.py:1336-1356`). `_check_atom_images` evaluates `branch.assign` at each atom on every at-risk row (`policy.py:2557-2581`). With atoms 0 and 1 and `Shift(1.0)`, atom 0's image is 1 (declared) where `c ≥ 1` and 0 elsewhere, and atom 1's image is 1 while `c < 2`. `_check_ties` drops rows sent to atoms (3336-3340), and `_check_monotone` sees `a + 1`. So R-b3 holds on every row where `c_n(H_i) < 2`. `mixed_ratio` (1707-1774) then gives `(p_0 1{c ≥ 1} + p_1)/p_1` at atom 1. Term 2 is nonzero, and it can be computed from probes at doses 0 and 1, so M75-a3 can fail given T75-a3's size check. The plan's DoseQuantile half of term 2 is wrong (finding 1) |
| 2 (major) part (f) | verified, with minor 2 | `_fold_fluctuations` passes all `n` rows with `fitted_on & rows` (`sequential.py:5994-6007`). The caller builds `node_stop_context` as `StopContext(data.cluster, …)` over all units (4470-4490, 5917). So `rule_thresholds`' `1/n_u` (`_score.py:441-445`) on the all-rows mean is `|P_{n,v}S_v| ≤ 1/n_v`. The widening `|mean IC|` with `_finish_fold_average`'s IC (`sequential.py:4874-4880`) is `V⁻¹ Σ_v` of the fold means, as 2.6 states. M75-f1 as worded raises instead of loosening (minor 2) |
| 3 (major) S2 family | verified | 10 gated rows, R = 3,600, family `0.9971^10 = 0.9715`. The required R is 3,371, not "≈ 3,420" (nit 1; the error was rev 1's) |
| 4 (major) control power | not verified | the floor's bias model is wrong for fold-average cells, and P5 and Q6 cannot fail (finding 2) |
| 5 (major) FittedPolicy callers | not verified | the list is incomplete, and three "kept" decisions break R75-5 (finding 3) |
| 6 (major) component atoms | partly | the derivation reduces to the scalar case. The witnesses cannot see the new code, and one cite is wrong (finding 4) |
| 7 (major) assessment operations | verified, with minor 3 | rows are added. The cites hold: `marginal.py:420-425` `different_estimand`; `missingness.py:205-229` `implementation_gap`, X57; `positivity.py:1347-1356` `invalid_declaration`; `omitted_variable.py:536-544` reads `curve_terms`. `simulated_confounding` is left unanswered (minor 3) |
| minor 1 density normalisation | verified | 2.1 "Estimating `f_c`", M75-a1b |
| minor 2 M75-b2 | verified | `tuner_influence` divides by `share` (`tuning.py:579, 585, 591`), so the double division is a real mutation |
| minor 3 T75-a3 speed | verified | |
| minor 4 Hjort and Pollard conditions | verified | 2.1, lines 146-164 |
| minor 5 mis-cites | verified | `point-treatment-tmle.md:2869-2870` holds the quoted sentence |
| minor 6 shared tests | verified | 4.2 |
| minor 7 docs | verified | section 7 (`validation-methods.md:935` is the OVB "fold-tuned" row, also correct) |
| minor 8 CPU basis | verified | the arithmetic checks out (3 × 3,600 × 1.0 s ≈ 3 h; 3 × 3,600 × 2.2 s ≈ 6.6 h; and so on) |
| minor 9 R-e3 | verified (in part, reason accepted) | |
| minor 10 S2 red cells | verified | |
| nit 1, nit 2 | verified | |

## New findings

### 1. Blocker: term 2 for a `DoseQuantile` cap has a zero bandwidth, and T75-a4 checks it against itself

**Evidence.** 2.1 defines term 2's estimator as a normal kernel in `c_t(H_t) − b_k` at "Silverman's bandwidth of the at-risk `c_t(H_t) − b_k`" (plan lines 127-129). For `DoseQuantile` the boundary is constant (plan line 132), so that spread is zero. `kernel_bandwidth` then raises `DataError "the tuned cap's kernel bandwidth is zero"` (`tuning.py:343-350`). As written, every `DoseQuantile` fit on Q2A with `θ_n > b_0` fails. That covers T75-a4 and any user fit where an atom moves onto an atom.

The plan also claims "its kernel estimate vanishes" (line 134), which does not hold for any positive bandwidth `h` (the plan does not choose one). At `θ_n − b_0 = 2` tuner SEs, which is `O(n^{-1/2})`, and `h ~ n^{-1/5}`, the term `K_h(θ_n − b_0)/h` grows like `n^{1/5}`. The true derivative is exactly zero for `θ0 ≠ b_k`: `Φ` has a jump at `b_k` and is flat in the atom part elsewhere.

T75-a4 checks only that "the reported term 2 equals the longhand kernel sum". It would pass on a large nonzero term that should be zero. No pathwise check and no study cell covers `DoseQuantile` on a two-atom law.

**Remediation.**

- State that for a constant boundary, term 2 is identically zero under A4 and is not estimated (no kernel). Only a boundary with a density at `b_k` gets the kernel.
- Rewrite T75-a4 as two checks on Q2A with `DoseQuantile` at `θ0 = b_0 + 2` SE:
  - the pathwise identity of T75-a1;
  - a reported term 2 of exactly 0.
- Add a mutation control: a kernel term 2 at the tuner's dose bandwidth, which must break the identity.
- Keep the `TuningEdgeWarning` check.

### 2. Major: the truth-substitution floor ignores the correlation between the fold-average truth and the estimate. P5 and Q6 cannot fail

**Evidence.** Section 5 sets `b = SD(fold-average truth − population truth)/SE` and coverage `Φ(1.96 − b) − Φ(−1.96 − b)` (plan line 411). Fold `v`'s training rows are the other folds' estimation rows, so the two errors are not independent. To first order, `V⁻¹ Σ_v Φ(θ_{n,v}) − Φ(θ0) ≈ Φ' P_n IF_θ`, because each row lies in `V − 1` of the `V` training sets. Hence `ψ̂ − Ψ0 ≈ P_n(D_Φ + Φ' IF_θ) = P_n D_Ψ`. The coverage of the population truth is `2Φ(1.96 σ_Φ/σ_Ψ) − 1`, which can fall on either side of nominal, and is not a function of `b`.

For P5 and Q6 the fitter solves `Φ̂(δ) = τ`. Its population target `Φ(δ(P)) = τ` is constant in `P`, so `D_Ψ = 0`, and the estimate is within `o_P(SE)` of `τ`. A toy check: `Y = A + ε` with OLS `Q_v` and the shift estimator `mean_v(Y) + δ_v`. Then `δ_v = τ − mean_{−v}(Y)`, and with equal folds `ψ̂ = τ + mean(Y) − mean(Y) = τ` exactly. The population-truth control therefore over-covers, near 1. It never reads below 0.92. The design rule as written would measure `b` on pilots, find it of order 1, keep the control, and turn P5 and Q6 red.

P4 (A1, `DoseQuantile`) reads `σ_Φ/σ_Ψ`, which is the same quantity as P2's term ratio. It may be powered, but not by the stated formula.

**Remediation.**

- Compute each fold-average truth-substitution control's expected coverage as `2Φ(1.96 σ_Φ/σ_Ψ) − 1`, or empirically from pilot replicates scored at the population truth.
- Drop the population-truth control for P5 and Q6, giving the reason above, or use a fitter whose population target is not constant (an optimum with a unique interior maximiser).
- Keep the fixed-bias formula only for fixed-bias substitutions (Q2's pooled-tuner truth, Q3's respondent-tuner truth).

### 3. Major: the `declares_tuned` caller list is incomplete, and three "kept" decisions break R75-5

**Evidence.** `grep -rn "declares_tuned\|tuned_maps(" src/cleverly` at `197a7f5c` gives the sites below.

Decisions that are wrong:

- `_tuned_policies.py:272` (`_policy_target`) is marked "kept, because they count tuner fits". It reads the target that the fold-average bootstrap and `repeats` refusal (`_tuned_policies.py:216`) and R-e4 (`check_point_tunings`, 702) branch on. Kept as is, a point `FittedPolicy(target="fold_average")` has target `None`. R75-5's bootstrap, `repeats` and one-fold refusals then never fire.
- `regimen.py:1383` (`_regimen_target`, read at 1482 and 1533) has the same defect. A fitted node gives no target, so:
  - the plan is not built as fold-average;
  - a regimen that mixes a `FittedPolicy` node with a population-target tuned cap is not refused by the one-target rule.
- `_tuned_policies.py:729-731` (`expanded_branches`, used at `tmle.py:2474` and `2782`) counts the classifier route's branches. A fold-average fitted policy expands into one policy per fold. The returned policy's branch count is unknown before `fit` runs, so the preview needs a rule.
- `tmle.py:5674`: the same `tuned` flag feeds `in_sample_policies(...)` at 5687 and 5711. `refute.py:5246` calls `in_sample_policies` too. A `FittedPolicy` has no in-sample map, and the plan names none. Section 6 says the support check reads the fold policies.

Sites the list omits: `longitudinal/estimator.py:2017` and `estimators/tmle.py:2405` (the tuner labels).

**Remediation.**

- Re-decide 272, 1383 and 729-731 as data-dependent sites, giving `_policy_target` and `_regimen_target` a `FittedPolicy` branch.
- State the pre-fit checks of a `FittedPolicy`:
  - at 5687 and 5711, the fold policies checked after the per-fold `fit` calls, before any nuisance learner;
  - at `refute.py:5246`, the fold policies.
- Add the two label sites. T75-e3 should include a regimen mixing a fitted node with a population-target tuned node, and a classifier-route preview count.

### 4. Major: dose-component atoms ship term 2 without a witness, and the mutations do not touch the new code

**Evidence.** T75-a6 and T75-a7 each declare one atom at 0. Under A0 (plan lines 113-115) that atom is held, so term 2 at a component is never exercised, although 2.1 "Dose components" ships it. A component boundary with two atoms (for example a `LinearQuantileRegression` cap on component `A`) has no witness.

The mutation controls do not target the atom-specific code:

- M75-a6 sets the branch probability to one, which is shipped slot logic (`_tuned_policies.py:455-470`).
- M75-a7 ("the component's conditional sub-density read without the other component") names nothing that the tuned term reads. `cap_derivative` uses a dose kernel and no density (`tuning.py:680-686`). The tuner's `f_c` is the component's marginal, by 2.1's own statement.

The derivation's cite `regimen.py:1640-1662` is `_tuner_source` and its atom refusal. The longitudinal slot sum is at `sequential.py:4821-4830`.

**Remediation.**

- Give T75-a6 or T75-a7 a two-atom component law on which term 2 is nonzero (the Q2A pattern on the component), with the T75-a3 size check.
- Make the controls atom-specific:
  - atom rows kept in the component's continuous kernel;
  - `f̂_c` normalised by the non-atom weight at the component;
  - term 2 dropped at the component.
- Fix the cite.

### Minor

1. **Per-draw R-b3 in the studies and in T75-a8.**
   - P3 needs `max_i c_n(H_i) < 2` on every replicate. Q5 and P1, P2 and P4 need `θ_n < 1` (or each fold's `θ_{n,v} < 1`). The plan gives Q2A no numeric range for `c(H)` and no margin.
   - The design test should declare the population range, the per-draw refusal probability (below `1/(10 ×` total fits`)`), and that a refused replicate counts as a failure rather than being dropped (dropping it conditions on a selection).
   - T75-a8 should name its target and use a fixed seed. On the fold-average target the fold maps are checked "when the fit evaluates it" (`tmle.py:5671-5672`), not before every learner. Either test only the population target, or move the fold-map check into `resolve_point_policies`.
   - The refusal itself is sound: when `θ_n` crosses `b_0`, the map has no density ratio, so no estimator exists on that draw. The contract should say that coverage near A0's edge is conditional on not refusing.
2. **M75-f1's construction.**
   - A context built on the fold's rows only raises in `unit_influence`, because it has `n_v` codes for `n` rows (`_score.py:382-386`). Plan line 302 says so itself, so it errors rather than loosens. Build the mutation as `n` codes with the off-fold rows collapsed into one unit (`n_v + 1` units), or monkeypatch `rule_thresholds` to `1/n_v`. Assert that the ruled walk differs from the shipped one on the crafted node of `test_stopping_rule_longitudinal.py:497-516`.
   - State T75-f1's `scaled_var` longhand as the shipped form: the SD over all `n` units of the masked column, at `min(log n, 10)`. The per-fold `σ_v/(√n_v log n_v)` differs.
3. **`simulated_confounding` is not answered.** Its row reads "supported, or the shipped refusal it meets", which defers the answer to the sweep. Process step 2 asks for the answer before implementation. Read the replay's refusals for policy fits and state one outcome per new kind. Do the same for `balance`, `variable_importance` and `simultaneous_bands` if their "as with a declared cap" answer is not checked against a shipped test.

### Nits

1. Section 5: `0.95^{1/10}` needs `R ≥ 3,371`, not "≈ 3,420" (`brentq` on `P(R) = 0.99488`). R = 3,600 is unchanged.
2. Section 5 floor: "coverage at most 0.88" and "`b ≥ 1.0`" are different floors (0.88 corresponds to `b = 0.77`; `b = 1` gives 0.830). Declare one. This is moot for the cells finding 2 covers.

## Checks with no finding

- Q2A R-b3 and the reach of term 2 (table row 1).
- Part (f) all-rows context (row 2).
- S2 sizing at 10 rows and the below-band and above-band SE-ratio floors. At R = 3,600 the half-width is 0.0325, so 0.85 + 0.0325 < 0.93 and 1.15 − 0.0325 > 1.07.
- Section 6 refusal codes and roadmap ids (X57, X82 via `refute.py:1211`).
- The widening identity.

Commands:

```text
$ .venv/bin/python -c '...'   (P(R) = 2Φ(0.07√R/0.756 − 2.576) − 1)
per-row 0.99488  R 3370.6  P3600 0.99711  fam 0.97151
fixed bias b=1 cov 0.8299   b for 0.88: 0.769   random-offset b=1 cov 0.8342
$ grep -rn "declares_tuned\|tuned_maps(" src/cleverly   (sites as listed in finding 3)
```

## Remediation in rev 3

| finding | rev 3 change |
| --- | --- |
| 1 (blocker) DoseQuantile term 2 | 2.1: for a constant boundary term 2 is identically zero under A4 and is not estimated (no kernel, reported as exactly 0); only a boundary whose `c(H)` has a density at `b_k` gets the kernel, with Silverman's bandwidth of the at-risk `c(H)`. T75-a4 is now the pathwise identity on Q2A with `DoseQuantile` at `θ0 = b_0 + 2` SE, a reported term 2 of exactly 0 with no kernel formed, and the warning check; mutation M75-a4 adds a kernel term 2 at the dose bandwidth |
| 2 (major) fold-average truth substitution | section 5 floor table: fixed-bias formula only for Q2's pooled-tuner and Q3's respondent-tuner truths; P4's population-truth control reads `2Φ(1.96 σ_Φ/σ_Ψ) − 1` by quadrature, checked on pilots, kept only when `σ_Φ/σ_Ψ ≤ 0.79`. P5 and Q6 drop the population-truth control with the constant-target reason; a fold-map substitution control is kept only if its pilot reading meets the floor |
| 3 (major) callers | section 3: `_policy_target` and `_regimen_target` get a `FittedPolicy` branch inside the one-target rule; `expanded_branches` marks a fitted policy's preview `unpreviewed` and the fit counts branches after the per-fold `fit` calls; at `tmle.py:5687, 5711` a fitted policy defers the preflight to each fold's returned policy before the first nuisance learner; `refute.py:5246` reads the fold policies; label sites `longitudinal/estimator.py:2017` and `tmle.py:2405` added. T75-e3 adds the mixed regimen, the bootstrap and `repeats` refusals through `_policy_target`, and the preview count |
| 4 (major) component atoms | T75-a7 uses the Q2A pattern on the mixed node's dose component with the size check; mutations are atom-specific (M75-a6, a6b, a7, a7b: atom rows in the component kernel, non-atom normalisation, term 2 dropped); cite fixed to `sequential.py:4821-4830` |
| minor 1 per-draw R-b3 | 2.1 "Law Q2A": declared range requirement (`max c0 ≤ 1.5`), a trial-law reading of the boundary sup-error (scratch `q2a.py`), per-fit refusal probability below `1/(10 ×` fits`)` computed by the design test, `θ0` at least 8 SEs below 1 on the one-atom laws, a refused replicate counts as a failure; the contract states coverage near an A0 edge is conditional on not refusing. T75-a8 tests the population target only, with a fixed seed |
| minor 2 M75-f1 | M75-f1 monkeypatches `rule_thresholds` to the fold count and asserts the walk differs on the crafted node; T75-f1 states the shipped `scaled_var` threshold longhand |
| minor 3 operations | probes 3 to 5 at `197a7f5c`: `simulated_confounding` meets an unplanned error on the shipped tuned fit; rev 3 fixes the metadata check (new code row, T75-s1) and states the longitudinal answer; `covariate_balance` refuses a continuous treatment, unchanged; `variable_importance` is discrete-only and unreachable; simultaneous bands supported |
| nit 1 | R ≥ 3,371 |
| nit 2 | one declared floor, coverage at most 0.88 (`b ≥ 0.77`) |
