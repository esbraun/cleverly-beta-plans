# X2 PR 1 implementation review 2

**Verdict: needs another review.** One major: the rejection of minor 6 rests on a false premise. A shipped target gives an estimate on df 3 while the support tier reads `replicate`. All previous blockers and majors are fixed.

Counts: blocker 0, major 1, minor 3, nit 4.

Reviewed: `git diff 65fd7a8dc..30e6cdeca` (6 commits), against `impl-review.md` and its remediation table, plan rev 6 (3.4, T9, T19), `progress.md` (2026-11-29 entry), `pr-body.md`, `sources.md` and `sources-local.md`. Scratch scripts are in `/tmp/claude-0/x2implrev2/`. Every mutation was copied out with its sha256, restored, and its hash checked (`mutate.sh`). The tree is clean at 30e6cdeca. `python -m tests.docs_impact --worktree --body-file rows/X2/pr-body.md` gives PASS.

## Previous findings

| finding | status | check |
| --- | --- | --- |
| B1 JKn rscales guessed | fixed | `replicates.py:326` refuses `type="JKn"` declared with neither `strata=` nor `rscales=` (`invalid_declaration`). `jkn_rscales` now requires strata. T7 witness: the declaration without strata refuses; with `strata=`, and with declared rscales 0.5, the variance equals Karim (3) to 1e-12. The docstring and the inference.md row are fixed. No other site derives constants without strata. |
| B2 T13 never fits | fixed | The guarded DR-TMLE is fitted end to end on `_brr_frame(L=16)`. With the mechanism estimated it withholds; with the mechanism declared it shows an interval on df 16. A constant-arm control is added. Re-running the `_own_status` mutation (return `"influence_curve"` for every status) now fails 2 tests: the DR-TMLE test and the constant-arm test. |
| M1 readers unwitnessed | fixed (one sub-reader open, minor 1) | A source mutation of each reader to the cluster variance fails a T11b test: marginal bound (`marginal.py:1492`), omitted-variable SE (`omitted_variable.py:3711`), tilt (`_tilt_targeting.py:620`), score assessment (`effect_curves.py:2056`), retarget (`tmle.py:6904`). The heterogeneity test checks β²/v_rep on t(16). The `_apart` guards make each equality non-vacuous. |
| M2 bands | fixed | `ProjectionCurve.band` draws N(0, φCφ') and puts it on t(`reference_df`). `median_bands` takes each split's critical value from that split's replicate covariance. Removing the t step fails the band test. The `replicate=False` control differs by more than 0.08. The targeting curve refuses at `_targeting_ate`, `targeting_fit` and `IdentifiedEffect.targeting_curve`. T14 covers the first two. The third runs before `targeting_fit`, which refuses anyway, so it needs no test of its own. The audit table is now in `pr-body.md`. EP has no band. |
| M3 missing tests | fixed | Disabling each check fails a test: the baseline-stratum preflight (`tmle.py:1910`) fails T19 [JK1] and [other-degf40]; the stratum df of the support tier (`_support.py:597`) fails T20; the split-plan balance (`_support.py:644`) fails T9. The subset case, the floor-boundary run (16 PSUs, df 15) and the DR-TMLE, EP and continuous-treatment texts are present. |
| M4 docs | fixed (citation details: minor 3, nits) | `replicate-weights.md`, verdict row (av), references (the six added; unread Rust & Rao removed), validation-methods, both evidence pages, and data-design.md now backs settings.md. No source the sources files mark unread (Rust & Rao, Binder, Shao, Rao-Wu-Yue) is cited. The page's Karim statements on (C2) and the t reference come from the plan's first-hand source table (plan l. 72), not from `sources.md`. |
| minor 1 | fixed | covered by B2 |
| minor 2 Fay rounding | fixed | medians 500, 5000 (2 dp), 5 and 2, with group identity asserted. An m > 1 classifier lets an adjusted file pass, and the mutation test pins that. |
| minor 3 | fixed | |
| minor 4 | fixed | The scope row now matches the reachable path. |
| minor 5 | fixed | `psu_balanced_folds` raises `CapabilityError` (`invalid_declaration`) naming the stratum, and a T9 case covers it. **The `BUILTIN_ALLOWED` entry for `influence.py:2937` is legitimate.** The `ValueError` fires only when `replicates=` is given with a rule other than `"centered"` or with a `predictable_variance`. `"switched"` and `predictable_variance` come only from `survival/result.py`, and nothing under `survival/` or `longitudinal/` passes `replicates=` to `make_estimate`. Their designs refuse at construction (`study.py:1526`, `:1929`, `:2179`; `methods.py:1706`). `"second_moment"` and `"policy_weighted"` hit coded refusals first. `TargetContext.covariance_rule` is set only by `tmle.py:8266`. The jackknife sibling at `influence.py:2944` has the same `_INTERNAL` entry. The test is not gamed. |
| minor 6 support tier df | **rejection not sound** | see M1 below |
| nits 1-3 | fixed | |

## Majors

**M1. The support tier reads `replicate` for an estimate on df 3. A shipped target produces it.**

- **Where.** `src/cleverly/_support.py:578-598` (`replicate_design_df`) reads the design and the baseline strata only. `support_for` reads `reference_df` only to choose the interval kind.
- **The input that fails.**
  - `_brr_frame(L=32, per=10)` with `reg = (st < 3)`. Fit TMLE with `EffectModification(Indicators("reg", levels=(0, 1), intercept=False), Modifiers(["reg"], levels={"reg": (0, 1)}), "difference")` (`probe_m6.py`).
  - `replicate_design_df` = 32, so the key's `dependence` is `"replicate"`.
  - `cate_projection[reg[1]]` has `reference_df=3`, its curve is non-zero on 60 of 640 rows, and it supplies inference.
  - The JK1 version (6 of 32 PSUs, `probe_m6b.py`) gives df 5 under the default linearized route. The refit route refuses projections, so the refit backstop never applies.
- **Why it matters.**
  - Plan 3.4 defines the tier as the smallest `estimate_df` over the estimates that supply inference. It names exactly this case, "a curve zero on whole PSUs outside any declared stratum", as the one the stamping rule covers.
  - The recorded reason, "they agree on every shipped target", is false for indicator and group projections.
  - Today every replicate row reads experimental, so no label is wrong yet. Once S1 registers at df ≥ 15, this df-3 estimate would read supported. That is a gate that passes for the wrong reason.
- **Smallest fix.**
  - In the per-estimate support path (`support_of` → `support_for`, reached from `with_linearized`), map `dependence` to `"replicate_below_floor"` when the estimate's `reference_df` < `REPLICATE_DF_FLOOR`.
  - Add a T20 case: the probe above, where `reg[1]` reads `replicate_below_floor` and `reg[0]` reads `replicate`.
  - Correct the progress.md entry.

## Minors

1. **One omitted-variable sub-reader has no witness.** At `sensitivity/omitted_variable.py:2099`, the variance of the ν² correction (`correction_refusal`) can be mutated to `influence_variance(psi_nu2, data.cluster)` and all T11b tests pass. The `brr_point` fixture never builds a mechanism term. Fix: add a T11b case with a fit that has the mechanism term (for example, a declared treatment mechanism) and assert that the correction variance equals `replicate_variance(psi_nu2)`.
2. **The split-plan balance check reads the first repeat only.** At `_support.py:634`, `assignment = plan.assignments[0]`. `SplitPlan([balanced, piled])` reads as balanced and `SplitPlan([piled, balanced])` as unbalanced (`probe_split.py`). Fix: loop over `plan.assignments`.
3. **The refit row cites theorems that do not cover every type it claims, and does not state their conditions.**
   - `replicate-weights.md:93` reads "refit: in-sample GLM-nuisance `TMLE`, every type" and cites Krewski and Rao (1981), Theorems 3.3 to 3.5.
   - Those theorems cover the jackknife and BRR for a smooth g of means. Their conditions are with-replacement PSUs, bounded n_h and a number of strata L → ∞.
   - JK1 on one stratum with growing n, Fay and the bootstrap lie outside them, and the "Conditions" list states none of these.
   - The row's "natural extension" label is honest, but the reader cannot see where the theorem ends.
   - Fix: state K-R's conditions in the row, and say that Fay, the bootstrap and one-stratum JK1 extend beyond them. references.md already states the conditions.

## Nits

1. **`replicate-weights.md:70`, "Karim (2026, Section 3.3, condition (C2))".** The plan's source table places (C2) in Section 4 (karim.txt l. 285-292). Write "Section 4".
2. **`replicate-weights.md:91`, "Kolenikov 2010, Section 3.4, eq. 13".** Eq. (13), the Rao-Wu weights, is in Section 3.3. Section 3.4 is the statement that the forms coincide in the linear case. The 2/R Monte Carlo term is a derivation, so mark it as one.
3. **`replicate-weights.md:42-44`.** JK1 gives the one-stratum (unstratified) with-replacement variance, not "the stratified" one.
4. **`replicate-weights.md:59-60` and references.md (Ash).**
   - The jackknife refusal is given "because ... refits withheld the interval on about one draw in ten". The measured verdict is non-inferiority failing: the lower end is −0.07 against a margin of −0.03 (`cluster_jackknife.py:159-165`). State it.
   - "Ash (2014) ... with no consistency result" rests on a read of Sections 1 and 2.1 only. Write "Sections 1 and 2.1 give no consistency result".

## Remediation (2026-11-29)

| finding | fixed or rejected | commit | reason |
| --- | --- | --- | --- |
| M1 support tier reads `replicate` for a df-3 estimate | fixed | 1555ed665 | `support_for` names the floor (`replicate_below_floor`, `_support.py`) when a `"replicate"` key's estimate has `reference_df` < `REPLICATE_DF_FLOOR`; bands inherit it, since a band is supported only when every estimate is. T20 fits the probe: `reg[1]` (df < 15) names the floor, `reg[0]` does not; reverting to the key-only rule fails it. inference.md states the rule. progress.md corrected |
| minor 1 plug-in nu^2 correction variance unwitnessed | fixed | 1555ed665 | T11b fit with `g_bounds=(1e-6, 1-1e-6)` reaches the mechanism term; the variance passed to `correction_refusal` must be the replicate variance of a curve the operator read; the `influence_variance(psi_nu2, data.cluster)` mutation fails it |
| minor 2 split-plan balance reads the first repeat | fixed | 1555ed665 | loops over `plan.assignments`; T9 adds `[balanced, balanced]`, `[balanced, piled]`, `[piled, balanced]` |
| minor 3 refit row's theorem reach | fixed | ef42973a6 | row and Conditions state with-replacement PSUs, bounded stratum sizes, growing strata, and that Fay, the bootstrap and one-stratum JK1 lie outside |
| nit 1 (C2) section | fixed | ef42973a6 | Section 4 |
| nit 2 Kolenikov eq. 13 | fixed | ef42973a6 | Section 3.3 for the weights, 3.4 for the linear case; the 2/R term marked as derived |
| nit 3 JK1 stratified | fixed | ef42973a6 | JK1 gives the unstratified variance |
| nit 4 jackknife reason and Ash | fixed | ef42973a6 | non-inferiority reading (-0.07 against -0.03) stated; Ash limited to the sections read, on the page and in references.md |
