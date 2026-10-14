# RM39b2 plan, rev 3 delta: every family accounted, and a declared bound

This file is a delta to `RM39b2-plan.md` rev 2. It replaces decisions D3, OQ-3 and OQ-6, and the
parts of sections 6, 7.1, 7.2, 7.3, 8.2, 12, 13 and 15 that depend on them. Everything else in
rev 2 holds. The trigger is the owner's planning rule: choose the best theoretical option, and do
not make a choice to limit study time or to defer work when that choice gives poorer statistical
results. Rev 2 narrowed the rules to shared families to avoid trees "no run can exercise"
(review D3). That is a cost argument, so rev 3 decides each family on its statistics alone.

This text folds in `RM39b2-plan-rev3-review.md` (H1-H3, M1-M9, L1-L10). Section 13 maps each
finding to the place that handles it.

Line references are at the branch head `59d75f9` (`rm39b2-props`), read with `git show HEAD:`.
Commits 5-7 are editing the study modules, so a module line can drift. Each reference also names
its function. Abbreviations:

| short | file |
| --- | --- |
| PV | `tests/studies/evidence/property_verdicts.py` |
| PF | `tests/studies/evidence/property_failures.py` |
| P | `tests/studies/evidence/properties.py` |
| FA | `tests/studies/evidence/failures.py` |
| TME | `tests/unit/test_method_evidence.py` |
| `m:` | `tests/studies/m_properties.py` (for example `composite:` is `composite_drtmle_properties.py`) |
| `R`, `k`, `j`, `b` | a cell's requested replicates, its lost count, a split index `0..k`, and the bound |

## 0. What changes, in one paragraph

Every verdict family gets a declared clause tree. Three clauses have a stated reason to have
none: the two exact-identity families and the closed-score clause of `correction_necessity`
(section 2). New statistic types S12-S15 and extensions of S1, S6, S7, S9 and S10 cover the
clauses that rev 2 left without a rule. S8 and S11 have no consumer and go. A module declares
its own rules beside its verdict code, and the `STUDY_LOCAL` table goes. Every property module
declares `FAILURE_BOUND = 0.01` for its next run, as a working default that awaits the owner's
ruling on a2 Q3. No committed property run lost a replicate, so the bound moves no committed
result and forces no regeneration. Each leg is labelled by whether it rests on the range
assumption, and each lost replicate gets a draw-level informative-failure witness. Each new rule
has a leg control and a paired mutation, and each "exact" claim has a brute-force test. The
fast-tier differential runs over every committed study, not a sample of nine.

## 1. Decisions (replace D3, OQ-3 and OQ-6)

| id | question | decision | reason |
| --- | --- | --- | --- |
| D3' | rules for every family, or only the shared ones | every verdict family declares a rule. A clause is accountable when a sound, non-vacuous candidate set exists (section 2). Not accountable: `natural_course_identity`, `static_reduction`, and the closed-score clause of `correction_necessity` | rev 2's reason was the cost of trees no run exercises. Under rev 3 the legs are reachable (OQ-3') and each rule has a control (section 9) |
| D3'a | where a module rule lives | the module declares `PROPERTY_RULES: tuple[FamilyRule, ...]` next to `summarize_properties`. A module rule takes precedence over a shared `FAMILY_RULES` entry. `STUDY_LOCAL` (PF:303-310) is deleted. `correct_properties` (PF:1468, 1484) and `red_cells` use the same resolution | the module that adds a conjunct is the one place that can declare it. A table of exceptions in PF already missed `full_refit_bootstrap` (G1) |
| D3'b | grouping | `FamilyRule` gains `group`, which replaces `joint` (PF:423-455). Section 5.0 defines the four values | `_paired_cell_verdicts` writes `property_passed` for one pair only (PV:1258-1351). Per-label joints exist in `ctmle_oat_per_arm` and `mar_arm_indexed_cvtmle` |
| D3'c | clause statistics | a clause calls the verdict's own statistic function. Where a module computes a statistic inline, commit 7c extracts it into a function, and every committed `properties.csv` recomputes byte-identical (M6) | one definition of each statistic. The differential then compares like with like |
| D3'd | rule parameters | thresholds and bands are explicit `FamilyRule` arguments. The `getattr(module, "EFFICIENCY_RATIO_BAND")` read (PF:1400) goes | an absent attribute silently dropped a conjunct (G8) |
| D3'e | leg labels | each leg carries `support` (bounded variable, full support, no assumption) or `range` (B2's survivor-range assumption) in the accounting's `imputation` column | the reader sees which greens rest on the assumption (M4) |
| D3'f | informative-failure witness | each property module declares `PROPERTY_WITNESS`, a draw-level statistic computed without a fit. The accounting reports each lost replicate's witness and its quantile among the cell's survivors. Reported, not a gate | a raised fit is plausibly an extreme draw. RM39-plan 4.4 has this witness for the primary phase (M4). No validated threshold exists for a gate |
| OQ-3' | `FAILURE_BOUND` value | `0.01` in every property module, declared for each study's next run. **Owner confirmation requested** on a2 Q3's scope (M9). 0.01 is the working default until the ruling | section 6. The bound is declared before any run it governs, and no committed run lost a replicate |
| OQ-6' | rules for the displacement, correction and selector families | the 16 displacement families take S12. `correction_necessity`: the initial-score clause takes S1f, and the closed-score clause is not accountable (H2). `selector_necessity` takes S1 and S13 | each accountable clause has a sound, non-vacuous candidate set (section 4) |
| OQ-6'a | contraction slope rows | accountable through S6 with the `bias` statistic: positive `U < 0`, control `U >= 0` (L2) | the slope is a regression over rungs with known weights. The `rate_` exclusion in PF goes |
| OQ-6'b | `one_wrong_inference` | C, V, F and G all accountable. G takes S15 with the equal-fill search (H1) | S15 is sound after H1 |
| R3-1 | an identity or numerical-success claim with a lost replicate | any lost replicate turns the cell red (`failures not accountable`). It applies to the two identity families and the closed-score clause | the claim is universal over the planned draws. A lost draw is an unobserved instance, and a range fill assumes the conclusion |
| R3-2 | where the all-study differential runs | the fast tier, with reduced-bootstrap summaries. Never a sample. Fallback if the measured time exceeds the tier's budget: a required CI job on every pull request that touches `tests/studies/` (section 8) | the rule and the module read the same summary columns, so agreement does not depend on the bootstrap count |
| L8 | primary-phase bounds | unchanged in b2. Commit 9 opens a roadmap row to declare primary bounds on the same merits | the primary bound enters the published claims (`claims.py:576-577`) and the primary manifest (`manifest.py:163`). A change there moves claim artifacts, which b2 does not regenerate |

## 2. Accountability principle and exactness tiers

| term | definition |
| --- | --- |
| sound | the candidate set contains a value at least as adverse as every completion that the imputation model allows |
| non-vacuous | some completion the model allows can fail the clause, so the leg can turn a cell red |
| imputation model | B2 and RM39-plan 4.5: a lost value lies in the survivor range, and the margin's scale holds at its complete-case value. A bounded variable (an indicator, a share) takes its full support, as S2 and S3 already do |
| exact | the candidate set attains the supremum of adversity over the model's completions |
| exact under the held scale | exact for the statistic with B2's held scale, not for the published statistic, which recomputes the scale on the survivors |
| conservative | the set is sound and can be more adverse than any allowed completion |
| enumerated | the set is the 4.5 vertex set, plus the type's declared extra fills, evaluated through the verdict's own bootstrap. 4.5 accepts it. It is exact only where the per-draw statistic is monotone in each fill |

A statistic whose change from one lost value is of order `1/R` is accountable under the model.
The bound limits the range assumption to `k <= b R` values. Section 6 states its cost.

Two kinds of clause are not accountable:

| kind | clauses | reason |
| --- | --- | --- |
| sup-norm with a fixed tolerance | `natural_course_identity`, `static_reduction` | a supremum over replicates has order-one sensitivity to one lost value. A range fill leaves it unchanged, so the leg passes whenever the complete case passes. That leg is vacuous. Any wider fill for an unbounded difference fails every time |
| the fit's own numerical success | the closed-score clause of `correction_necessity` | the claim is that the fit's score closes. A recorded fit failure is a direct counterexample, and the range fill assumes it away. Measured at `k = 12` of 1,200, no range completion fails the clause (review H2), so the leg is vacuous. The support fill (`[0, inf)`) always fails |

A lost replicate in such a clause is red at any bound (R3-1).

Exactness facts the types use:

| fact | used by |
| --- | --- |
| a Student upper endpoint is convex in the fills and a lower endpoint is concave, so the extremes over the box sit at vertices, and symmetry reduces vertices to splits `j` | S1, S14 |
| an SD is convex in the fills; its minimum over the box sits at equal fills at the survivor mean; its maximum sits at a vertex split | S4, S6, S9, S14 |
| a convex symmetric function attains its minimum over a box at equal fills, a one-dimensional convex search | S14 |
| `t = mean / sd` is quasi-concave where `t >= 0` (`{mean - a sd >= 0}` is convex for `a >= 0`) and quasi-convex where `t <= 0`. With symmetry, the maximum of `t` on its non-negative part sits at equal fills, and the maximum on its negative part sits at a vertex split. The minimum mirrors this | S15 |
| a Clopper-Pearson endpoint is monotone in the success count | S2, S3, S7, S10 |
| with common random numbers (the verdict's own seed), a per-draw mean is monotone in each fill, so its bootstrap quantile is too | S7 |
| a per-draw weighted sum over independent rung streams is monotone in each rung's draw vector, so a candidate whose draw vector is dominated elementwise in the adverse direction is never the worst | S6, S15 pruning |
| `min over labels` of `min over fills` equals `min over fills` of `min over labels` | S12, S13 group clauses |
| m14 side fixing is exact (L6). The equal fill at the survivor mean narrows the Student interval around the same mean, so that completion clears the complete-case side. The completion box is connected. The two "clears" sets are open and disjoint, so they cannot cover it. If any completion clears the other side, some completion clears neither, and the clause fails there | S1 control, S1f |

## 3. Engine findings from the derivation

These are gaps in the engine as built at commit 3, found while deriving the trees.

| id | finding | where | effect | fix (commit) |
| --- | --- | --- | --- | --- |
| G1 | `full_refit_bootstrap` adds the cap `bootstrap_failed_fraction <= FAILED_REPLICATE_CAP` to positive `interval_calibration` rows. The study is not in `STUDY_LOCAL` and not in the differential sample | `full_refit_bootstrap:357-384` | the shared calibration rule misses a conjunct, so a lost replicate that breaks the cap reads green | module rule with S10 (7d) |
| G2 | S8 has no consumer. `generated_design` publishes the deficit and reads it in no verdict. Review F9's claim that it feeds `passed` is wrong | `ctmle_oat:262-309` | p8 tests a type no verdict uses | delete S8 and p8 (7a) |
| G3 | S6 uses `_widest` or the mean fill (PF:518-521, 873-885). 4.5 binds "every split plus the survivor mean". The two candidates are exact for the point slope, so the gap is in the percentile bootstrap only | PF:816-903 | the rate intervals read fewer candidates than the binding set | S6 per 4.5 with pruning (7a) |
| G4 | S6 has no `bias` statistic, but `contraction_rates` uses `bias` | PV:558-614 | the contraction slope rows had to be excluded | S6 `bias` (7a) |
| G5 | S7 fills lost differences at -1 and +1 (PF:919-978). Across keys a -1 is infeasible when the positive arm survived uncovered, or the control survived covered | PF:919-978 | conservative where an exact rule exists | S7 aligned fill (7a) |
| G6 | `randomizer_projection` uses its own `projection_sd_ratio`, with `rng.integers` draws and an `np.quantile` at `PROJECTION_LEVEL` | `stochastic_categorical_ltmle:909-930` | S9 would evaluate a different statistic | S9 statistic hook (7a) |
| G7 | S4 is labelled `enumerated`. Its point statistic is exact: numerator and denominator read disjoint fills, the mean SE is linear, and the SD extremes follow section 2 | PF:710-745 | label only | relabel (7a) |
| G8 | the efficiency band is read with `getattr` | PF:1400 | an absent attribute drops a conjunct with no error | explicit parameter (7a) |
| G9 | `longitudinal_sdr._derived_arms` adds `rng.normal(..., size=len(noisy))` to the surviving base rows. One lost base replicate shifts every later noise value. This is rev 2's F2 in a module the grep missed | `longitudinal_sdr:1127-1143` (draw at :1139) | a re-drawn control can move a verdict either way, which breaks "the accounting never rescues" | index the noise by replicate (7b, H3) |
| G10 | `projection_sd_ratio` pairs with `pd.concat(..., axis=1).dropna()`, which drops an unmatched replicate with no check. Rev 2's F3 grep cannot find this form | `stochastic_categorical_ltmle:922` | a misalignment the stamps do not explain passes | route through `paired` (7b, M3) |

## 4. Statistic types (replaces section 7.2's table)

Every bootstrap in a candidate uses the verdict's own seed, so the `k = 0` candidate reproduces
the complete case (F18). Types S1-S7, S9 and S10 keep their columns. The last column is the leg
label of D3'e.

| type | change in rev 3 | candidates | tier | label |
| --- | --- | --- | --- | --- |
| S1 bias interval | adds a declared side, a margin multiplier on the held scale, and a fixed threshold (S1f) | errors at every vertex split between the survivor min and max, scale held (`FA._bias_slack`, FA:278-282). A control, a sided clause or S1f clears on its declared or complete-case side at every candidate (m14, L6) | exact | range |
| S2 coverage rate | none | `covered = 1` for `j` of `k`, every `j` | exact | support |
| S3 rejection rate | none | `rejected = 1` for `j` of `k`, every `j` | exact | support |
| S4 SE ratio, point | relabel (G7) | the a2 set | exact | range |
| S5 SE and efficiency ratio intervals | none | the S4 set through `ratio_intervals` (P:882) with the verdict's seed | enumerated | range |
| S6 rate slope | 4.5 candidates (G3), a `bias` statistic (G4), exact pruning (M5) | per lost rung: every vertex split plus the survivor mean. For `bias`: every split plus the fill nearest a zero mean. Each candidate's rung draw vector is computed once. A candidate dominated elementwise in the adverse direction is pruned (section 2). The product runs over the survivors of the pruning | point exact; bootstrap enumerated | range |
| S7 coverage gain | aligned fill (G5) | a lost positive arm at `covered = 0`, a lost control arm at `covered = 1`, surviving arms at their real values (b1 M2) | exact (per-draw monotone) | support |
| S8 SE-ratio deficit | removed (G2) | none | none | none |
| S9 paired spread ratio | a statistic hook (G6) | upper-bound clause: numerator at each vertex split, denominator at the survivor mean. The reverse for a lower bound | point exact; bootstrap enumerated | range |
| S10 extra column mean | reads a derived per-row value; a bounded value fills at its support bound | the lost rows at the adverse support bound (share 1 for a cap), else at the survivor max for a ceiling or min for a floor | exact | support for a share, else range |
| S11 two-cell endpoint comparison | removed (H2) | its one consumer, the closed-score clause, is not accountable | none | none |
| S12 paired displacement | new | `D = abs(mean_right - mean_left) / sd_left`, `sd_left` held (B2). The attainable `mean_right - mean_left` is an interval: right fills at the survivor min or max, left at the opposite end, surviving arms real across keys. `D_min = 0` when the interval contains 0, else the nearer end over the held scale. A family clause takes the minimum over labels | exact under the held scale (L7) | range |
| S13 RMSE ratio, point | new | numerator arm: lost errors at the farther survivor end. Denominator arm: lost estimates at truth (FA:383 `paired_legs`; 4.5's reference best case). A group clause takes the maximum over paths | exact when truth lies in the denominator's survivor range, conservative otherwise | range (numerator), support (denominator) |
| S14 two-size absolute-bias bound | new | `B = abs(mean error) + 2 sd / sqrt(R)` per size. For "below a tolerance" and "large below small": the large size at its maximum (every vertex split), the small size at its minimum (equal fills, one-dimensional convex search) | exact | range |
| S15 standardized-bias growth | new; equal-fill search and zero-crossing fill (H1) | per lost rung: every vertex split; the equal fill `c` that maximizes `t` and the equal fill that minimizes `t`, each by a one-dimensional search over `c` in the survivor range; and the fill nearest a zero mean when the attainable mean interval contains 0. Pruned as S6. The product across the two rungs through the verdict's bootstrap, seed `(family, cell, size)` | point exact; bootstrap enumerated | range |

Soundness notes:

- S10 fills a share at 1. A share is bounded, so the full support needs no range assumption. A
  lost fit is the case most likely to have a failing bootstrap, so the survivor range is not
  credible for this column.
- S12 holds `sd_left` because B2 holds the margin's scale. `paired_displacement` recomputes the
  scale on the survivors (P:604-606), so the published statistic and the held statistic differ.
  The docs say "exact under the held scale".
- S13's denominator at truth needs no range assumption (`RM39-plan.md:535`). If truth is
  outside the survivor range, the fill is more favourable to the denominator than the model
  allows, so the leg is conservative.
- S14 is convex: `abs(mean)` is a convex function of a linear map, and the SD is a norm of a
  linear map. A search over splits alone, or the mean fill alone, can miss the minimum (p22).
- S15 before H1 was not sound. At `t = -0.88`, `R = 1,000`, `k = 10`, every vertex is less extreme
  than the complete case, and the equal fill at `c = -1.99` is more extreme (review H1). The
  committed `first_order` rungs have `t` between -0.65 and -1.35, where the extreme is interior.
- A disjunction across types is accountable conservatively: the cell is red when every
  disjunct fails at its own worst case. No current verdict has one.
- A record that writes several cells imputes each cell by its own candidates (4.5). A group
  clause reads the aligned construction across keys (b1 M2).

Cost (stated here, and per study in the PR body; cost selects no candidate set):

| type | worst case at `b = 0.01` | note |
| --- | --- | --- |
| S5 | `R = 2,400`, `k = 24`: 26 bootstraps of 10,000 per lost calibration cell | as rev 2, at the new bound |
| S6 | `multi_arm_drtmle` ladder 73,000 / 600 / 73,000, `k` = 730 / 6 / 730: 1,464 rung bootstraps of 73,000 x 10,000 per scenario. Before pruning, about `732 x 8 x 732 = 4.3e6` combinations per direction per scenario. Review M5 estimates 3-4 CPU-hours of rung bootstraps and about 1 CPU-hour of combination for three scenarios. Pruning typically leaves one to three candidates per rung | the rung bootstraps dominate. The cost arises only in a run with failures |
| S15 | two rungs; `(k + 4)` candidates each before pruning | small |

## 5. Family rules (replaces section 7.3's table)

### 5.0 Group vocabulary (L5)

| group | membership | reads |
| --- | --- | --- |
| `row` | one summary row. A clause may read another row of the same family by name (a cross-row read) | that row's clauses |
| `pair` | the cells the module's `PAIRS` (or `SDR_PATTERNS` size pair) declares. `Context` receives the declaration. Pairs are never inferred from cell names | the pair's clauses, written to both cells |
| `label` | the cells that share a label prefix declared by the module | the label's clauses |
| `family` | every cell of the family in the study | the family clause, written to `property_passed` |

"Target" is the column a clause feeds: `p` is `passed`, `pp` is `property_passed`. Every listed
clause is accountable unless the last column says otherwise.

### 5.1 Shared families

| family (committed studies) | verdict code | clauses: role, type, threshold, target | group | tier | accountable |
| --- | --- | --- | --- | --- | --- |
| `double_robustness` (36), `cde_robustness` (1), `mar_robustness` (3), `robustness_contract` (3) | `robustness_verdicts` PV:227-236 | positive: S1 equivalent, S4 in `UNION_MODEL_SE_BAND` (PV:141), p. control: S1 discriminated (m14), S4, p | row | exact | yes |
| `root_n_and_efficiency` (45) | `apply_shared_verdicts` PV:304-322 | positive: S2 `L >= coverage_floor`, S4 in `se_ratio_sanity`, S1 equivalent, p. control: S2 resolve `U < 1 - alpha or L >= floor`, every `j`, p | row | exact | yes |
| `root_n_rate` (45) | `fitted_rate_row` PV:415-502, `_rate_row` PV:764-794 | S6 `spread` or `reported` slope, `equivalent_to(-0.5, 0.125)` and `excludes(-0.25)` (PV:789-792), p of the rate row | row | point exact, bootstrap enumerated | yes |
| `type_i_error` (37) | PV:365-370 | S3 `U <= alpha + type_i_margin`, S2 `L >= floor`, p | row | exact | yes |
| `power` (39) | PV:372-373 | S3 `L >= MINIMUM_POWER`, p | row | exact | yes |
| `warning_rate` (1) | `warning_rate_verdicts` PV:396-412 | S3 per role, p | row | exact | yes |
| `interval_calibration` (55) with `shrunken_se_control`, `inflated_se_control`, `noise_control` | `calibration_verdicts` PV:984-1048 | positive: S5 SE ratio in band, S2 in band, S5 efficiency in band where the band is a parameter (D3'd), p. SE controls: S5 on `SE_CONTROL_SIDES` (PV:962-965), p. noise control: S5 efficiency `L > band[1]` with a band, else S5 SE ratio below, p | row | S2 exact, S5 enumerated | yes |
| `simultaneous_coverage` (18) | PV:797-815 | positive: S2 in band. control: S2 upper, p | row | exact | yes |
| `crossfit_overfitting` (14) | `_paired_cell_verdicts` PV:1258-1351, `_overfit_positive_rule` PV:1354-1362 | positive: S5 `L >= OVERFIT_SE_FLOOR`, `U <= sanity[1]`, p. control: S5 `U <= OVERFIT_SE_CONTROL_CEILING`, p. pair: S7 `L >= OVERFIT_COVERAGE_GAIN`, and both cells pass, pp | pair; label in `mar_arm_indexed_cvtmle:343` | S5 enumerated, S7 exact | yes |
| `clustered_inference` (4) | the same, `_clustered_positive_rule` PV:1365-1376 | as above with `CLUSTER_ROBUST_CONTROL_SE_CEILING` and `CLUSTERED_COVERAGE_GAIN`. Pairs from `PAIRS` (`clustered_unequal:79`, `clustered_crossfit_ltmle:87`) | pair | as above | yes |
| `few_cluster_reference` (2) | PV:1626-1662 | positive: S2 floor, S1 equivalent, p. control: S5 `U < 0.80`, p. diagnostic rows: none | row | S5 enumerated | yes |
| `double_robust_contraction` (2) | `contraction_verdicts` PV:505-544, `contraction_rates` PV:558-614, `_contracts` PV:547-555 | rungs: S2 at the verdict budget (positive `L >= floor`, control `U < floor`), p. slope rows: S6 `bias`, positive `U < 0`, control `U >= 0`. Each is a one-sided clause with no complete-case side (L2), p | row | rungs exact; slopes point exact, bootstrap enumerated | yes (OQ-6'a) |
| 16 displacement families: `targeting_necessity` (27), `categorical_probability_necessity`, `competing_risk_recursion_necessity`, `density_necessity`, `fold_locality`, `inverse_necessity`, `learner_weight_necessity`, `missingness_necessity`, `policy_necessity`, `projection_necessity`, `ratio_necessity`, `rule_necessity`, `stratum_targeting_necessity`, `survival_recursion_necessity`, `weight_necessity`, `cap_necessity` | `necessity_verdicts` PV:1051-1127 | positive: S1 equivalent, p. control: S1 discriminated (m14), p. family: S12 `min over labels >= threshold` (PV:1114-1123) and every cell passes, pp | family | exact under the held scale | yes (OQ-6') |
| `weight_necessity`, `learner_weight_necessity` (alternative target) | `alternative_target_necessity_verdicts` PV:1130-1255 | as above, plus control: S1 equivalent to the alternative truth, p and pp (PV:1230-1255) | family | as above | yes |
| `one_wrong_inference` (1) | `one_wrong_inference_verdicts` PV:1688-1797 | C: S5 `L > calibration_se_ratio[1]` (seed `(ONE_WRONG_FAMILY, cell)`), S2 floor, S1 equivalent, p. V: S2 floor, S1 equivalent, S4 in sanity, p. F: S1 with the side `predicted_signs[stem]`, beyond the held `bias_margin` (PV:1742, L3), S4 in `UNION_MODEL_SE_BAND`, p. G: S15 `L > 0`, p of the growth row | row | S5 and S15 bootstrap enumerated, others exact | yes (OQ-6'b) |

`truth_varies_by_replicate` (only `learned_rule_cvtmle` and its boundary study,
`learned_rule_cvtmle:286,296`): the candidates fill errors, and the lost row's truth is the
cell's mean truth, as rev 2 states.

### 5.2 Module families

| family | studies, verdict code | clauses: role, type, threshold, target | group | tier | accountable |
| --- | --- | --- | --- | --- | --- |
| `corrected_mar_inference` | `mar_drtmle:216-223`, `multi_arm_mar_drtmle:436-452`, `composite:566-582` | union rule, plus positive: S2 `L >= coverage_floor`, S4 in `se_ratio_sanity`, p. control (multi-arm, composite): S1f `max(low, -high) >= BOTH_WRONG_BIAS_FLOOR[prefix]` (`composite:581`), p | row | exact | yes |
| `correction_necessity` | `mar_drtmle:226-238`, `multi_arm_mar_drtmle:456-468`, `composite:596-608` | initial (`__initial_score_control`): S1f `L >= UNCORRECTED_SCORE_FLOOR` (`composite:607`), p. closed (`__closed_score`): `U_closed <= CORRECTION_SCORE_RATIO * L_initial` (`composite:603-605`), a cross-row read, p | row | initial exact | initial yes; closed no (H2, R3-1) |
| `ordinary_targeting` | `composite:584-589` | S1 equivalent, S2 `L >= ORDINARY_COVERAGE_FLOOR`, S4 in `ORDINARY_SE_BAND`, p | row | exact | yes |
| `treatment_complete_case` | `composite:590-591` | S1 discriminated (m14), p | row | exact | yes |
| `interval_calibration` with the cap | `full_refit_bootstrap:357-384` | the shared rule, plus positive: S10 share `<= FAILED_REPLICATE_CAP`, fill 1 (G1), p | row | as shared; S10 exact | yes |
| `interval_calibration` in `shift_policies` | `shift_policy:290-311` | the module's own calibration code, declared with the same clauses as the shared rule | row | as shared | yes |
| `natural_course_identity` | `shift_policy:341-347`, `incremental_intervention:368-374` | `max abs(ipsi - mean) < IDENTITY_TOLERANCE` | row | none | no (section 2, R3-1) |
| `static_reduction` | `regime_property_helpers:150-157` (`deterministic_regime:120-170`) | `max abs(diff) == 0` | row | none | no (section 2, R3-1) |
| `selector_necessity` | `ctmle_selector:173-198` (`SELECTOR_RMSE_RATIO` 0.50, ratio at :190), `multi_arm_ctmle_selector:141-190` (0.80, one ratio per path) | per arm: S1 as declared, p. group: S13 `rmse_ratio <= threshold`, maximum over paths, pp. The arms are cross-key with a shared seed, so the aligned construction applies | family | exact, or conservative (S13) | yes (OQ-6') |
| `generated_design` | `ctmle_oat:246-309` (calibrated :286, joint :300), `multi_arm_ctmle_oat:93-149`, `ctmle_oat_per_arm:501-558` (joint per label :554) | per cell: S5 SE ratio in the calibration band (seed `generated_design/[label]/cell`), S2 in band, p. group: every cell passes, pp. The deficit is published only (G2) | family; label in `ctmle_oat_per_arm` | S5 enumerated | yes |
| `mechanism_requirement` | `incremental_intervention:330-335` | S1 per role, p. group: every cell, pp | family | exact | yes |
| `treatment_score_necessity` | `incremental_intervention:347-366` | `__full_eif`: S5 on the `se_ratio` interval of `ratio_intervals`, inside `EFFICIENCY_RATIO_BAND`, p. control: S5 `se_ratio` `U < calibration_se_ratio[0]`, p. Seed `stream_seed(STUDY, "treatment_score_necessity", cell)` (M2). group: every cell, pp | family | enumerated | yes |
| `estimand_weighting` | `clustered_unequal:330-344` | positive: S2 floor. control: S2 `U < CONTROL_COVERAGE_CEILING`, p. group: every cell, pp | family | exact | yes |
| `known_mechanism_accuracy` | `known_mechanism:308-318`; `known_mechanism_drtmle:79-88`, `known_node_mechanisms:95-104` (positive rule on every row) | positive: S1 equivalent, S2 floor, S4 in sanity, p. control: S1 discriminated (m14), p | row | exact | yes |
| `bootstrap_coverage` | `known_mechanism:319-322` | S2 floor, p | row | exact | yes |
| `randomizer_projection` | `stochastic_categorical_ltmle:909-952` | per arm: S1 equivalent, p. group: S9 with the `projection_sd_ratio` hook, its one-sided quantile at `PROJECTION_LEVEL` `< 1`, pp. Pairing through `paired` (G10) | family | point exact, bootstrap enumerated | yes |
| `repeat_stability` | `repeated_crossfit:222-251` | S9 `U < MAX_REPEAT_SPREAD_RATIO`, p and pp. A replicate is a fold seed on one fixed sample, so the survivor range is the range over fold seeds | row | point exact, bootstrap enumerated | yes |
| `mechanism_term_necessity` (unregistered module) | `longitudinal_incremental:645-667` | as `treatment_score_necessity`: S5 on `se_ratio`, seed `stream_seed(STUDY, family, cell)` (M2) | family | enumerated | yes |
| `single_robustness` (unregistered module) | `longitudinal_incremental:670-692` | S14 `B_large < ABSOLUTE_BIAS_TOLERANCE` and `B_large < B_small` over `REQUIREMENT_SIZES`, p of both cells and pp. `mechanism_constant` is diagnostic | family | exact | yes |
| `sequential_double_robustness` (registered, no artifact) | `longitudinal_sdr:1174-1208` | `both_correct`, `P_C`: S1 equivalent, S4 in `UNION_MODEL_SE_BAND`, S2 floor, p (group `row`). `P_A`, `P_B`, `P_D`: S14 with `SDR_TOLERANCE` over `SDR_SIZES`, S4 in the union band at the larger size, p of both cells (group `pair`, keyed by pattern). controls: S1 discriminated on the complete-case side with margin `CONTROL_FLOOR` times the held `empirical_se`, S4, p (group `row`) | row; pair | exact | yes |
| `clustered_calibration`, `weighted_calibration` | `longitudinal_sdr:1211-1237` | positive: S5 in band, S2 in band. controls: S5 below the band, p. The noise control is derived by replicate index after G9 | row | enumerated | yes |

### 5.3 Rows with no verdict

`fold_policy`, `cluster_aggregation_rule`, `in_sample_agreement`, `variance_direction`,
`one_wrong_reported`, the `few_cluster_reference` diagnostic rows, `construction_diagnostic`,
`sdr_tmle_agreement`, `censoring_complete_case`, `in_sample_fit`, and `single_robustness`'s
`mechanism_constant`. Each writes `passed = True` or no verdict. They get no accounting row, and
the stamp is the record. `known_mechanism._direction_report` stacks two cells with
`np.column_stack`. Both come from one key, so a lost key removes both rows together.

## 6. `FAILURE_BOUND` (replaces section 6)

| item | rule |
| --- | --- |
| declaration | every property module defines `FAILURE_BOUND: float`, as rev 2 |
| value | `0.01` in every module, declared for each study's next run (OQ-3'). Working default; owner confirmation requested (M9) |
| range | `0 <= FAILURE_BOUND <= 0.05` (a2 Q3), as rev 2 |
| allowance | per cell `floor(b R + 1e-9)`, as rev 2. The smallest committed cell (`R = 400`) gets 4. A 73,000-replicate contraction rung gets 730 |
| manifest, property run | `regenerate.py:1284-1295` writes `configuration.property_failure_bound` on every property run, `0.0` included (M1) |
| manifest, `--skip-properties` | `_property_artifacts` copies the committed property files (`regenerate.py:1092-1100`). The manifest then copies the committed manifest's key, or its absence. It never takes the key from the module (M1) |
| fast tier | if the manifest states the key, it equals the module's bound. If committed `property-failures.csv` exists, the key is present. A manifest without the key and without failure records is consistent: that run lost nothing, and its accounting reads no bound |
| changing the bound | raising: allowed only while no committed run of the study shows a property failure (a2 Q3 as read here; M9). Lowering: allowed, but it changes the committed accounting's `bound` and `allowed` columns, so the property phase reruns in the same change. Either change needs that rerun once the manifest states a key |
| regeneration | none for this change. It moves no committed result. Each manifest gains the key at its study's next property run |
| provenance | Python module hashes in `manifest.json` are not gated. No entry in `tests/canonical/provenance-revisions.md` is needed, and no hash is rewritten. A manifest is never edited to add the key, because it would then describe a configuration the run did not use |

Why 0.01, with its cost:

| item | detail |
| --- | --- |
| verdicts rest on the legs | at bound 0, one failure gives `bound exceeded` (FA:733-746) before any leg runs. At 0.01 a few failures are judged by the worst case of the claim itself |
| robust claims stay checkable | seeds are deterministic. A pathological replicate fails again on every rerun, so at 0 the cell is red permanently. At 0.01 the worst case decides it |
| legs become reachable | every rule in section 5 can act in a real run, not only in synthetic controls |
| cost: the range assumption | a property fit that raises is plausibly an extreme draw, so its estimate is the least likely to lie in the survivor range. Bounded statistics (S2, S3, S7, S10 on a share) use full support and need no assumption. For an unbounded statistic, the worst-case shift of a mean is about `b sqrt(R) range / sd` standard errors: about 1 SE at `R = 400` and about 3 SE at `R = 2,400` for `b = 0.01`. Large cells therefore turn red through their legs well before the allowance, and the legs carry the judgment. The `range` label (D3'e) and the witness (D3'f) show the reader which greens rest on the assumption |
| why not smaller | at 0.005 every committed cell still gets at least 2, so the bound would remain usable. It would make fewer legs reachable: a cell with three failures at `R = 400` would read `bound exceeded` instead of its worst case (L1) |
| why not larger | the range assumption widens with the bound: at 0.02 the worst-case mean shift is about 2 SE at `R = 400` and about 7 SE at `R = 2,400`. 0.05 is a2's ceiling, not a default |
| precedent | a2 Q3 names 0.01 as the typical value. RM39-plan 4.4 advises 0.01 for new comparator studies |
| not post hoc | a2 Q3's text is "declared before the run and is never raised after it" (`RM39-plan.md:797-798`). The value applies only to runs not yet made, and no committed property run lost a replicate (rev 2 section 2), so the raise rescues nothing. The owner is asked to confirm that Q3 permits a raise for the next run while no committed run of the study shows a property failure |

## 7. Accounting engine changes (replace parts of section 7)

| item | change |
| --- | --- |
| 7.1 gate | unchanged. At 0.01 the gate reads the legs in real runs |
| 7.1 witness | rev 2's "no witness column" goes. Each lost replicate's draw is regenerated from its deterministic seed without a fit, and `PROPERTY_WITNESS(draw)` is reported with its quantile among the cell's survivors. Where the draw does not separate from the fit (rev 2 F5 declared deviations), the witness is `nan` with the reason `draw not separable` |
| 7.1 labels | the `imputation` column carries `support` or `range` per leg (D3'e) |
| 7.2 types | section 4 of this file |
| 7.3 rules | section 5 of this file. Resolution: a module's `PROPERTY_RULES` entry, else the shared `FAMILY_RULES` entry, else the family is undeclared and the declared-rules test fails (section 8). `correct_properties` and `red_cells` use the same resolution (L4) |
| `Context` | gains the group key, the module's pair and label declarations (L5), and the aligned arms for `pair`, `label` and `family` groups |
| `accountable` | the `rate_` exclusion of `_contraction_rule` and the `STUDY_LOCAL` branch go |
| ledger | the red-cell ledger names `failures not accountable` for the three not-accountable clauses, so the routing is diagnose, fix, rerun (R3-1) |

## 8. Fast tier (replaces section 8.2's sampled differential)

| check | content |
| --- | --- |
| differential | over every committed study, not `DIFFERENTIAL_SAMPLE` (TME:2809-2819). Perturbations: rev 2's `none`, `se_low`, `se_high`, `bias` (PF:1555); `contract` (a slope pushed across zero); `pair_collapse` (one arm of a pair set to the other); a seeded per-cell affine map of estimates; and, per extra column and per cell, both a scaling and an additive shift (L10). Each must give the same `passed` and `property_passed` from `summarize_properties` and from the declared rules |
| reduced bootstrap (R3-2) | each perturbed summary runs with the module's `STUDY` replaced by a copy whose `bootstrap_replicates` is reduced (200 as the starting value, `CONTROL_BOOTSTRAP` at most), by monkeypatch, as `_cheap` does for records (TME:234-236). One full pass at 10,000 costs 702 CPU-s on four cores (review M8). Commit 7e measures the reduced passes |
| fallback (R3-2) | if the measured time exceeds the fast tier's budget, the differential runs as a required CI job on every pull request that touches `tests/studies/`. A fast-tier check then asserts that its parametrization lists every committed study. It is never sampled |
| clause binding | each declared clause must be decisive under at least one perturbation of at least one study that uses it. A clause no perturbation can move is reported as unbound and fails the test |
| uncommitted modules | `longitudinal_sdr`, `longitudinal_incremental`, `longitudinal_incremental_dropout` run the same differential on synthetic rows built from their declared cells |
| AST check | a module that assigns `passed` or `property_passed` outside a shared PV function must declare `PROPERTY_RULES`. Limit (L9): the check cannot tell which family a dynamic mask writes (`full_refit_bootstrap:370-384` loops over `summary.index`). It requires only the declaration, and the differential checks the content |
| declared rules | every verdict family in every module resolves to a rule. Only the three clauses of section 2 may resolve to not accountable |
| bound and manifest | section 6's rule replaces "equal when declared, absent otherwise" (TME:336-340) |
| byte identity (M6) | commit 7c adds a script that writes each recomputed summary through `write_csv` and compares bytes with every committed `properties.csv`. It is not the `rtol 1e-9` recompute test (TME:582-597). The log goes to the plans repo |
| removed | the `STUDY_LOCAL` check (TME:2886, 2899, 2923, 2936), removed in 7d with the table |

## 9. Tests (changes to section 12)

The leg-control protocol is rev 2's. Each control runs at the synthetic bound `BOUNDED`
(`FAILURE_BOUND = 0.05`, `test_property_failures.py:443`) with `failed <= allowed`. The cell must
be green on the complete cases and read `worst case fails`. The paired mutation holds the leg at
its complete-case value (`_held`), and the cell must turn green. The `k = 0` reproduction test
extends to every new type.

| id | change | control |
| --- | --- | --- |
| p6 | revised (M5) | built on the interval: the slope interval leaves its band only under an interior split of one rung. The rev 2 two-candidate set misses it, and the point slope does not (G3) |
| p7 | revised | across keys, the positive arm survived uncovered. The aligned fill breaks the gain, and the old -1 fill is shown infeasible (G5) |
| p8 | removed | S8 is gone (G2) |
| p11 | retargeted | a `natural_course_identity` cell, a `static_reduction` cell and a `correction_necessity` closed-score cell read `failures not accountable` at the synthetic bound. The initial-score cell of the same study stays accountable |
| p13 | extended (M3) | `projection_sd_ratio` with an unmatched replicate and no stamp refuses through `paired` |
| p16 | extended (H3) | `longitudinal_sdr._derived_arms`: dropping base replicate `i` leaves every other `noise_control` row unchanged |
| p18 | new | S1f: a `corrected_mar_inference` control clears `BOTH_WRONG_BIAS_FLOOR` on the complete case and fails on its side at a vertex split |
| p19 | removed | S11 is gone (H2) |
| p20 | new | S12: the displacement falls below threshold. Three cases: same key, cross key, and an interval that straddles zero (`D_min = 0`) |
| p21 | new | S13: the RMSE ratio exceeds its threshold through the numerator fill. A second case has truth outside the denominator's range, and the leg is the conservative one |
| p22 | new | S14: the small size's minimum lies at an interior equal fill. A split-only search and a mean-only search both miss it, and the control shows each miss |
| p23 | new (H1) | S15: one case where only the product of both rungs' splits reaches `L <= 0`, and one where only the equal fill breaks `L > 0` and every vertex is less extreme than the complete case |
| p24 | new | S6 `bias`: a contraction slope that loses `U < 0` under the fill nearest a zero mean |
| p25 | new | `group = pair`: a lost replicate breaks one `crossfit_overfitting` pair. Only that pair's `property_passed` turns red |
| p26 | new | S10: the `full_refit_bootstrap` cap breaks with the share filled at 1. The shared rule alone stays green, which is G1 |
| p27 | new | S9 hook: `randomizer_projection` breaks through `projection_sd_ratio`. The default `paired_spread_ratio_interval` gives a different value |
| p28 | new | rule precedence: a module rule with an added conjunct turns a cell red. Resolving the same cell to the shared rule turns it green |
| p29 | new | driver end to end at bound 0.01: a toy study with one property failure inside the allowance reads `within bound` or `worst case fails`, never `bound exceeded`. The manifest key and the accounting's `bound` column read 0.01 |
| p30 | new (M7) | brute-force exactness: for every type labelled exact (S1, S2, S3, S4, S7, S12 under the held scale, S13 in range, S14, and the S6, S9 and S15 points), seeded cells with `R` about 30 and `k = 1..3`. A grid, or 10,000 random completions in the box, finds no completion more adverse than the worst candidate. A deliberate mutation that removes the S15 equal fill makes the test fail |
| p31 | new | `group = label`: a loss in one label of `ctmle_oat_per_arm` turns only that label's `property_passed` red |
| p32 | new | S1 margin multiplier: an SDR control clears `CONTROL_FLOOR` times the held scale on the complete case and fails at a split |
| p33 | new | S10 on a non-share column: a floor clause broken by survivor-min fills |
| p34 | new | AST check: a synthetic module that writes `passed` with no `PROPERTY_RULES` fails the test |
| p35 | new | clause binding: a synthetic rule with a clause no perturbation moves is reported as unbound |
| p36 | new (M1) | manifest rule: a key present and unequal fails; failure files without the key fail; a `--skip-properties` run carries the committed key, or its absence, forward |
| p37 | new (M4) | witness: a lost replicate's witness is reported with its survivor quantile, and a declared deviation reports `nan` with its reason |
| p38 | new | `support` and `range` labels: each type's legs carry the label of section 4 |

## 10. Order of work (changes to section 13)

Commits 1-4 are done. Commits 5-7 are unchanged. Commit 7 still writes `FAILURE_BOUND = 0.0`, so
the module migrations in progress do not change. The new work lands after commit 7.

| commit | content | check after it |
| --- | --- | --- |
| 1-4 | done | as rev 2 |
| 5-7 | unchanged | as rev 2 |
| 7a | engine: S1 extensions, S6 with pruning, S7, S9 hook, S10, S12-S15, the `group` key with `Context` declarations, rule resolution in `correct_properties` and `red_cells`, explicit parameters, `support` and `range` labels, the witness column, S8 and S11 removed. Tests p6, p7, p8 and p19 removed, p11, p18, p20-p24, p30, p32, p33, p37, p38, and p25-p27 and p31 on synthetic rules over the existing module functions (L4) | `test_property_failures.py` |
| 7b | module fixes that change no committed result: `longitudinal_sdr._derived_arms` indexes its noise by replicate through the shared helper (`_noise_size`, PV:925, or `calibration_controls`) and declares `DERIVED_CELLS` (G9, H3); `projection_sd_ratio` pairs through `paired` (G10, M3); the inventory grep adds `concat(` with `axis=1` and `dropna`, and `size=len(`. p13 and p16 cases. The identity script's `--fail R` mode in its budget form covers `longitudinal_sdr`, which has no committed artifact | `test_property_failures.py`, `test_evidence_framework.py` |
| 7c | verdict-function extraction (D3'c). The byte-identity script compares every recomputed `properties.csv` with the committed bytes and logs to the plans repo (M6) | byte script, TME recompute |
| 7d | rules: shared rules for the displacement families and the contraction slopes; `PROPERTY_RULES` and `PROPERTY_WITNESS` in each module of section 5; `STUDY_LOCAL` deleted with its tests (TME:2886, 2899, 2923, 2936); p25-p27 and p31 rerun against the module rules; p28 | `test_property_failures.py`, TME |
| 7e | fast tier: the all-study differential with reduced bootstraps and the shift perturbations, its timing measured, clause binding, the AST check, the declared-rules test, synthetic differentials for uncommitted modules; p34, p35 | TME |
| 7f | `FAILURE_BOUND = 0.01` in every module; the section 6 manifest rule in `regenerate.py` and the fast tier; p29, p36 | TME, the fast suite |
| 8 | identity script, as rev 2. 7b, 7c and 7f leave every committed study `identical` | every study `identical` |
| 9 | docs, as rev 2, plus the rule table, the bound and its cost, the leg labels and the witness; the roadmap row for primary bounds (L8) | `nox -s docs` |

If the owner's ruling on a2 Q3 (M9) does not permit the raise, 7f is dropped and section 6 reverts
to rev 2's bound of 0. Commits 7a-7e stand either way.

## 11. Differences from the parents (additions to section 15)

| parent | here | why |
| --- | --- | --- |
| RM39-plan 4.5: displacement, correction, selector and slope or growth rows have no rule | S12-S15 give them rules within B2's range model. Three clauses stay without one (section 2) | each new type is sound under the same model. The owner's rule rejects deferring them |
| RM39-plan 4.5: S6 extremes | every split plus the mean, product across rungs after exact pruning | rev 2's two candidates were exact for the point only (G3) |
| RM39-plan 4.4: informative-failure witness for the primary phase | a draw-level witness for the property phase, reported only | rev 2 7.1 dropped it because no lost fit has an estimate. The draw needs no fit (M4) |
| RM39-plan, a2 Q3: "never raised after it" | raised for the next run while no committed run shows a property failure, pending the owner's ruling | M9 |
| rev 2 D3: study-local families not accountable | every family accountable except three clauses; module rules | section 1 |
| rev 2 OQ-3: bound 0.0 | 0.01, declared before the next run | section 6 |
| rev 2 section 6: manifest key "absent when zero" | the key is written on every property run and carried on `--skip-properties`; it is required only with committed failure records | M1 |
| rev 2 section 5.4: F2 grep "found no other site" | `longitudinal_sdr` had one (G9) | H3 |
| rev 2 section 8.2: differential over nine studies | over every committed study, at reduced bootstraps | a sampled check missed G1 |
| review F9: `generated_design` reads S8 | it does not (G2) | `ctmle_oat:262-309` only publishes the deficit |

## 12. Open questions

| id | question | status |
| --- | --- | --- |
| M9 | does a2 Q3 permit raising the property bound for the next run while no committed run of the study shows a property failure | owner confirmation requested. Working default 0.01. If not, 7f drops (section 10) |

R3-1 and R3-2 are decided in section 1.

## 13. Rev 3 remediation changelog

| finding | grade | where it landed | status |
| --- | --- | --- | --- |
| H1 S15 not sound | HIGH | section 2 (quasi-concavity fact), section 4 S15 row and note, 5.1 `one_wrong_inference`, p23, p30 | adopted |
| H2 closed-score leg vacuous | HIGH | section 2 (numerical-success kind), D3', OQ-6', 5.2 `correction_necessity`, S11 removed, p11, p19 removed | adopted |
| H3 `longitudinal_sdr` noise re-draw | HIGH | G9, 5.2 calibration rows, commit 7b, p16, identity `--fail R` mode | adopted |
| M1 `--skip-properties` manifest | MEDIUM | section 6 manifest rows and "changing the bound", section 8, p36 | adopted |
| M2 wrong statistic in two trees | MEDIUM | 5.2 `treatment_score_necessity`, `mechanism_term_necessity` | adopted |
| M3 `projection_sd_ratio` pairing | MEDIUM | G10, commit 7b (route through `paired`, widened grep), p13 | adopted |
| M4 range assumption cost | MEDIUM | D3'e labels, D3'f witness, section 6 cost row, section 7, p37, p38 | adopted |
| M5 S6 cost and pruning | MEDIUM | section 2 pruning fact, section 4 S6 row and cost table, p6 on the interval | adopted |
| M6 7b byte identity | MEDIUM | D3'c, section 8 byte identity, commit 7c | adopted |
| M7 testability | MEDIUM | p30 brute force, p31-p35, p29 extended | adopted |
| M8 fast-tier cost | MEDIUM | R3-2, section 8 reduced bootstrap and fallback | adopted |
| M9 a2 Q3 scope | MEDIUM | OQ-3', section 6 "not post hoc", section 10 note, section 12 | adopted: owner confirmation requested, 0.01 working default |
| L1 "why not smaller" wrong | LOW | section 6 | adopted |
| L2 contraction slope text | LOW | OQ-6'a, 5.1 `double_robust_contraction`, `root_n_rate` row | adopted |
| L3 rule F type | LOW | 5.1 `one_wrong_inference` F | adopted |
| L4 commit order | LOW | section 10 (7a synthetic rules, 7d test removals), D3'a, section 7 | adopted |
| L5 group vocabulary | LOW | section 5.0, 5.2 `correction_necessity` and SDR rows | adopted |
| L6 m14 argument step | LOW | section 2 last fact | adopted |
| L7 S12 tier wording | LOW | section 2 term, section 4 S12 row and note | adopted |
| L8 primary bounds | LOW | section 1 L8, commit 9 roadmap row | adopted: stated reason, row opened |
| L9 AST limit | LOW | section 8 AST row | adopted |
| L10 binding perturbations | LOW | section 8 differential (additive shifts) | adopted |
| R3-1 | open question | section 1 | decided (a) |
| R3-2 | open question | section 1, section 8 | decided (a), fallback a required CI job |

No finding is rejected.
