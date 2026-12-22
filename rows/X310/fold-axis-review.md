# X310 fold axis: implementation review

**Verdict: merge after fixes.** No blocker. The key axis, the table and the comparisons are right. The majors are support labels outside the key that never got a fold count, shipped limits and docs that contradict the new rule, and two gaps in reasons and tests.

Counts: blocker 0, major 4, minor 4, nit 3. Reviewed: `4b1b2f40...b52d6e02` in `/home/user/wt-axis`.

## Verified, no finding
- **Comparisons.** Pooled single splits read at least, `evaluation_folds` and `outer_folds` exact, `repeats` at least and odd, `mean_repeats` at least. Traced on point stacked, fold-evaluated, fold-targeted, repeated, longitudinal, blip and structural fits.
- **Realized count.** Row, cluster and PSU caps, the two-phase cohort split, frozen refits, retargets of a frozen refit and a save/load round trip all key the split that ran. An `LTMLE` refit records no key, so it never reads supported. A `split_plan` fit matches no row.
- **Labels with their own functions.** Mediation (10) and dose-response (5) read `folds.n_folds`; both numbers match the study code. Both continuous-time survival labels already required the declared `n_folds=10`. Adaptive TMLE is always experimental.
- **Table.** More than 40 values checked against study code or manifests. 10: T02, T03, T10.fold_evaluated, T14, T24, T26, T37, T42, T46, D01, D13, T49, T51, T54, G47, G51, G66, RZ01, RZ04. 5: T05, T10.unweighted, T11, T32, T53, T55, T56, D02, D12, C03, C10, AI.points_three_arm, G02, G10, G23, G33, G44, G56, G61, G64, G66.pre_node_censoring.two_nodes, G68. 3: T-point-shift-learned-density. 2: T04, G42.repeated, G48, G49, G50, T59 (brr, fay, jkn, bootstrap; every cited cell passed in `properties.csv`). Repeats: T05, T38, AI repeated, G42.repeated, G44. No wrong value found.
- **Mixed rows.** T03, D11, D12, D13, G33, G42.two_nodes, G42.covariate_feature, G66 and T59 follow the plan's claim rule.
- **Shared-test edits.** Each raises a fit to its row's count or follows a signature. No assertion or threshold was weakened, and no allow-list grew. The removed T03.binary case named a fit the study never ran.
- **Tutorials.** The changed text matches the saved outputs that were compared.
- **Checks run.** Support, structural-support, docs-map and test-tier modules: 1,686 passed. Ruff check and format clean. `python -m tests.docs_impact --worktree`: PASS. `python -m tests.prose` exits 0. Not run: the fast suite, mypy, sphinx, the notebooks.

Seven mutations on a scratch copy, against the support, dose-response and mediation test modules:

| mutation | result |
| --- | --- |
| dose-response passes a constant 10 | **survives** (M4) |
| mediation passes a constant 10 | **survives** (M4) |
| blip call site passes a constant 10 | caught, by one support case |
| learned-rule mean keyed as a median | caught |
| `LTMLE` keys the requested count | caught |
| table value T49 set to 5 | caught, by three tests |
| tie rule removed | caught, by three tests |

## The seven decisions
1. **T02 at 10: right.** `canonical-cvtmle` and `default-simultaneous-bands` ran 10 folds only. The five tutorials give the true reason.
2. **No cross-fitted `rank_exposures` run reads supported: right under the rule, and documented.** The ranking wants exactly 5 folds and its rows want at least 10. It should get an owner row, because a claim that passed at its own configuration can no longer be reached.
3. **T03.binary = 10: right.** `fit_cleverly` in `fold_targeted_cvtmle.py` passes `targeting_scheme="fold"`, so its two-fold fits belong to T04. `fold-counts.md` and the plan are wrong here.
4. **T49/T50 = 10 except T49.weighted and T49/T50.intermediate: right.** Only `weighted_sl_2k` sets `folds=5` and only the controlled-direct-effect groups use `CDE_FOLDS`; the rest pass no count. `fold-counts.md` took the Super Learner's inner folds.
5. **C-TMLE per-arm exactly five: accept.** It is the narrower reading and the page says why.
6. **Tie rule: right idea, does not do what the report says.** See M3.
7. **`score_assessment_support`: yes, it is a hole, and it has two siblings.** See M1.

## Findings

### M1 (major): three support labels read no fold count, so two-fold fits read supported
- `src/cleverly/effect_curves.py:1402` (`score_assessment_support`, called at `:2188`). Its studies ran 10 folds.
- `src/cleverly/targeting_curves.py:865` (`targeting_status`, called at `:1428`). Its study ran 10 folds.
- `src/cleverly/estimators/ep.py:840` (`ep_status`, called at `:2022`). Its studies ran 5 outer folds. The curve has no interval, so this one is a points-only claim, as G50 is.

Input: a binary outcome and treatment, n = 2,000, GLMs, `n_folds=2`. `assess_score(...)` and `targeting_curve(...)` both return `supported`, while the projection fit of the same effect at the same settings reads `experimental`. At 3 or 5 folds the first two are equally unmeasured. For EP, `tests/unit/test_ep_contract.py:900` asserts `supported` at `n_folds=2`.

This contradicts plan Q1 ("no estimator keeps a supported route at an unmeasured fold count"). It predates the branch, but closing it is the purpose of the axis.

Fix: pass the fit's realized fold count to the three functions, with a measured constant beside each table (10, 10, 5) and a reason code. Keep the in-sample score composition as it is. Update `conditional-effects.md:546` and `targeting-curves.md:220`, which document the gap. If this is deferred, open an owner row and say so in `cv-tmle.md`.

### M2 (major): shipped row limits and docs still say the key has no fold count
A row now carries two opposite limits. Input: `support.limits` of a T44.fold_evaluated fit. One entry says "The key holds neither n, the fold count nor the learner, so another n, V or learner reads supported"; the next says "a fit at any other fold count reads experimental".

Row limits in `src/cleverly/_support_rows.py`:
- `:960` (T38; also false for the repeat count: 3 repeats now read experimental)
- `:1030` (T40)
- `:1194` (T42)
- `:1353` (T44)
- `:1438` (T58)
- `:3598` (AI repeated; also the repeat count)
- `:7560` (G47)
- `:7605` (G47.three_node)

Pages:
- `docs/roadmap.md:1191` ("more folds ... reads supported")
- `docs/technical-reference/cv-tmle.md:143`, which contradicts the new section of the same page
- under `docs/technical-reference/method-evidence/`: `learned-rule-stacked.md:271`, `learned-rule-contrast.md:355`, `learned-rule-contrast-comparators.md:356`, `learned-rule-strata.md:382`, `fold-evaluated-strata.md:553`, `learned-regimen-ltmle.md:226`, `learned-regimen-ltmle-three-node.md:224`, `learned-regimen-ltmle-three-node-adaptive.md:185`, `adaptive-iptw-repeats.md:172`, `outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md:321` and `outcome-adaptive-per-arm-c-tmle-parametric-extensions.md:395` ("match any fold count")
- `learned-rule-arms.md:261` has the same sentence, but its row T45 was withdrawn; correct it with the others.

Comments: `tests/studies/learned_regimen_ltmle.py:137`, `tests/studies/learned_regimen_ltmle_three_node.py:121`.

Fix: drop the fold-count and repeat-count clauses, keep the ones about n and the learner, and add a test that no stamped row's limits deny a fold count.

### M3 (major): the nearest-row tie names the wrong row when both rows differ on options
`src/cleverly/_support.py:3630`. The clause needs `"options" not in nearest[1]` or a splitting difference, so a row that differs only in its folds loses to any earlier row that also differs on `options`.

Input: `TMLE(n_folds=2, outcome_by_arm=True)`, ATE, binary outcome. The reason names T02.binary, "differing on options (outcome_by_arm=True and single_split_folds) ... measured no fewer than 10". The fit is short only on folds against T53.stacked.binary, which needs 5. The user is told to drop a setting and double the folds.

Taking each single-split row's own key one fold short, 28 rows name another row: T-point-mtp-tuning.fitted, D11, D12, D13, AI.known_arms.one_step, AI.known_regimes.one_step, T49.pooled, T50.pooled, T53.stacked.binary, T53.stacked.bounded, T54.stacked, T59 fay, jkn, bootstrap and jk1, G32.survival, G32.survival_per_horizon, G42.covariate_feature, G41 classifier, atoms, fitted and stopping, G63.held, G56.ltmle, G56.sdr, G65.one_step, G66.pre_node_censoring.three_nodes, RZ05. The label itself is right.

Fix: replace the condition on `nearest[1]` with "the current nearest row does not itself differ only in its splits", and test it with the T53 input in both table orders.

### M4 (major): no test fails if dose-response or mediation ignores the realized fold count
`src/cleverly/estimators/dose_response.py:1751`, `src/cleverly/estimators/mediation.py:1432`. With `n_folds=10 if self.cross_fit else 1` at either call, the selected modules pass (1,647 tests), so a two-fold fit would read supported unnoticed. No unit test names either constant or the dose-response shortfall; only the `mediation_support` docstring example covers a threshold.

Fix: for each estimator, fit one fold short of the constant and assert `experimental` with both numbers in the reason, and assert the label at the constant.

### m1 (minor): a repeated point refit on copied or mixed frozen splits reads supported
`src/cleverly/estimators/tmle.py:7507` and `src/cleverly/_support.py:2502`. The point key counts `estimator.repeats` and the smallest frozen fold count.

Input: `TMLE(n_folds=5, repeats=3).refit(data, frozen_folds=(f, f, f))` reads `supported` from T05.binary, although one five-fold split reads `experimental`. `frozen_folds=(f5, f10, f10)` also reads T05, whose count is exact. The structural key guards the first case by counting distinct partitions, and the plan asks the point key to follow it. `LTMLE` refits are not affected.

Fix: count distinct frozen partitions, and key a mixed set so that it matches no exact row.

### m2 (minor): the blip label test does not test a blip row
`tests/unit/test_support_fold_axis.py:158`. `test_a_blip_projection` builds a blip key, then checks the range on point row T49. Fix: use G66.end_of_study.two_nodes (10) and G66.pre_node_censoring.two_nodes (5).

### m3 (minor): the T59 bootstrap limit misstates its cells
`src/cleverly/_support_folds.py:319` stamps "Measured with one split of 2 folds" on a row whose cells also ran 3 (S3) and 5 (U). Other mixed rows have the same form, such as G42.two_nodes at 5 and 10. Fix: "Measured from 2 folds up", or name the counts.

### m4 (minor): the plan and `fold-counts.md` keep values the branch disproved
`fold-counts.md` still gives T49/T50 as 5 and T03.binary as {2, 10}, and the plan still says T03.binary was measured at 2. The gated study reads both. Fix: correct them with a pointer to the report.

### n1 (nit)
`docs/user-guide/longitudinal-estimators.md:418`, `docs/user-guide/mediation.md:169` and `docs/technical-reference/blip-projections.md:378` leave very long lines inside wrapped paragraphs.

### n2 (nit)
`tests/unit/test_learned_rule_arms.py:830`, `tests/unit/test_learned_rule_split_mean.py:152`, `tests/unit/test_longitudinal_learned_regimen.py:733` and `tests/unit/test_projection_compositions.py:1162` have unwrapped comment or docstring lines.

### n3 (nit)
The report says a tie always goes to the row short only on folds. Correct it with M3.

## Repeat review

**Verdict: merge after fixes.** No blocker, no major. Every earlier finding is fixed in its main part. Three minors remain: one is a hole that m1 left open, one is a neighbour of m1, and one is two missed doc sentences.

Counts, new: blocker 0, major 0, minor 3, nit 0. Reviewed: `b52d6e02..0b95e1bd`.

### Earlier findings

| finding | state | what was checked |
| --- | --- | --- |
| M1 | fixed | The floors match the studies: score 10 and targeting 10 (no cross-fitted group sets `n_folds`, so each ran the default), EP 5 (`OUTER_FOLDS`). Each label reads `fit.nuisance.folds.n_folds`, the realized count. `repeats` above 1 is refused at each public entry (EP by its method, the other two by a check before any learner), so no floor needs a repeat count. The in-sample score composition is unchanged. No label function outside the key is left without a fold count: mediation and dose-response have floors, the two continuous-time labels want exactly 10 and their engine realizes the requested count or refuses, `rank_exposures` wants 5, and adaptive TMLE and the survival bootstrap are always experimental |
| M2 | fixed, two sentences missed (R3) | All eight row limits, the roadmap, `cv-tmle.md` and the listed pages are corrected. The new test reads every stamped row's limits |
| M3 | fixed | The rule names the right row for every cross-fitted row one step off its count, in both table orders. The same holds when the outcome axis differs too: the named row differs only in its splits on the options axis. The T53 input names T53 and only the fold option |
| M4 | fixed | See the mutations below |
| m1 | fixed for the two reported inputs, open for a third (R1) | Copies alone key one split and read experimental. Mixed counts match no row |
| m2 | fixed | The test reads two G66 rows at floors 10 and 5 |
| m3 | fixed | "at least N folds" |
| n1, n2, n3 | fixed | Rewrapped. Decision 5 of the report is corrected |

### Mutations, on a scratch copy

| mutation at the call site | result |
| --- | --- |
| dose-response passes 10 | caught, 1 test (survived before) |
| mediation passes 10 | caught, 1 test (survived before) |
| EP passes 10 | caught, 1 test |
| score assessment passes 10 | caught, 7 tests |
| targeting curve passes 10 | caught, 1 test |

### Shared-test edits
Each is needed and none weakens a test. The EP fits that went from 2 to 5 folds assert a label that now needs 5. The rest follow a signature, pass settings through a helper, or change text. The departures that tested `cross_fitted=False` now pass `n_folds=1`, and cases below the floor were added beside them.

### Checks run
`test_support_fold_axis.py` and `test_targeting_curves_design.py`: 1,033 passed. The five label modules ran only under the mutations, where the failures were the ones counted above. Ruff check and format clean. Not run: the fast suite, mypy, sphinx, the notebooks.

### New findings

#### R1 (minor): copies beside other frozen splits still make an unmeasured fit read supported
`src/cleverly/estimators/tmle.py:7526` (`_realized_splits`), read at `src/cleverly/_support.py:2343`.

Input: `TMLE(n_folds=5, repeats=5).refit(data, frozen_folds=(a, a, a, b, c))`, binary outcome, n = 600. It reads `supported` from T05.binary. Its estimate and SE equal those of `frozen_folds=(a,)` to every digit printed, and that fit reads `experimental`. `(a, a, b, b, c)` also reads T05, although no study combined copies.

So the stated limit can make an unmeasured fit read supported. It is minor because only a hand-built `frozen_folds` reaches it: refuters pass a fit's own draws. The limit is in the report only. `docs/technical-reference/cv-tmle.md:817` says that copies read as one split and does not give this case.

Fix: a complete one is small. When there is more than one distinct partition and fewer than there are frozen splits, add a marker to `splitting` in `point_key`, such as `"copied_splits"`. No row holds it, so the fit reads experimental. Copies alone still key one split, and a refit on distinct splits is unchanged. Test it with `(a, a, a, b, c)`, and add a clause to the `cv-tmle.md` sentence.

#### R2 (minor): the per-arm C-TMLE fold condition reads the requested count
`src/cleverly/estimators/ctmle.py:1187`. The condition compares `estimator.n_folds` with 5, and not the realized count.

Input: `CTMLE(strategy="oat", n_folds=5, ...)` with the parametric learners of `test_oat_per_arm_crossfit_support.py`, refitted on one frozen ten-fold split. It reads `supported` from C11.stacked. The same fit drawn at `n_folds=10` reads `experimental`, "at n_folds=5 only". The line predates the branch, but the fold axis keeps this condition as the guard for exactly five folds, and the evidence page now says a fit at any count but 5 reads experimental.

Fix: compare the counts of `estimator._realized_splits(data)`, for the folds and for the repeats, and name them in the reason. Test it with this input.

#### R3 (minor): two evidence sentences still contradict the key
- `docs/technical-reference/method-evidence/learned-rule-contrast.md:357`: "Fold counts other than 10 ... read supported". T44.fold_evaluated covers 10 alone and T44.stacked covers 10 or more. The same sentence was corrected in `tests/canonical/learned_rule_contrast/README.md`.
- `docs/technical-reference/method-evidence/adaptive-iptw-repeats.md:193`: "other repeat counts match the same rows". Three repeats, or an even number, match no row, as the corrected sentence on the same page says.

Fix: drop the fold clause from the first, or say "more than 10 folds under the stacked report". Write "a larger odd number of repeats matches the same rows" in the second.
