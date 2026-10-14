# RM39b2 plan rev 3 review

Read-only review of `RM39b2-plan-rev3.md`, a delta to `RM39b2-plan.md` rev 2. Code was read at
`59d75f9` (`rm39b2-props`) through `git archive`, so the line numbers are stable while commits
5-7 edit the worktree. Committed artifacts were read from the worktree's `tests/canonical`. The
numbers below come from scratch scripts run on those artifacts. No script is committed.

Abbreviations follow the plan: PF `property_failures.py`, PV `property_verdicts.py`, P
`properties.py`, FA `failures.py`, all under `tests/studies/evidence/`.

## Verdict

**Approve with changes.** No BLOCKER. 3 HIGH, 9 MEDIUM, 10 LOW.

The direction is right. Each family now gets a declared rule, the rule lives beside the code it
restates, and the bound is set on the merits before any run it governs. Most candidate sets are
correct: S1, S2, S3, S4 (G7), S7 (aligned), S11, S13, S14 and the S12 point all hold under the
stated model. Three defects must be fixed before 7a starts:

- H1: S15 is not sound. The extreme of `mean / sd` is interior at the committed effect sizes.
- H2: the `correction_necessity` closed-score leg is vacuous by the plan's own section 2 test.
- H3: `longitudinal_sdr` re-draws its noise control on the survivors, the F2 defect in a module
  the grep missed. Rev 3 makes that family accountable at a non-zero bound.

## Findings

| id | grade | finding | evidence | remediation |
| --- | --- | --- | --- | --- |
| H1 | HIGH | S15 vertex set misses the maximum of `abs(mean / sd)`, so the G leg is not sound | PV:1754-1797 (G = `s * (t_large - t_small)`); measured below | add an equal-fill 1-D search per rung; relabel; brute-force test |
| H2 | HIGH | `correction_necessity` S11 leg cannot fail at the bound on any committed study, and a lost fit is the most informative replicate for a "score closes" claim | `composite_drtmle_properties.py:270-295, 596-608`; `mar_drtmle_properties.py:143, 226-238` | closed-score cell not accountable; keep the initial S1f leg |
| H3 | HIGH | `longitudinal_sdr._derived_arms` draws noise sized by the surviving rows | `longitudinal_sdr_properties.py:1127-1143` (draw at :1139; still at worktree :1248) | index by replicate through the shared helper; `DERIVED_CELLS`; p16 case |
| M1 | MEDIUM | `--skip-properties` writes the module bound into a manifest whose property artifacts ran without it | `regenerate.py:1092-1100` (copy), `:1284-1295` (key from module) | carry the committed key forward on that path; write the key, 0 included, on every property run |
| M2 | MEDIUM | `treatment_score_necessity` and `mechanism_term_necessity` trees name the wrong statistic | `incremental_intervention_properties.py:347-366`; `longitudinal_incremental_properties.py:645-667` | S5 on `se_ratio` in `EFFICIENCY_RATIO_BAND`, per-cell seed |
| M3 | MEDIUM | the S9 hook target pairs with `concat(...).dropna()`, not `paired` | `stochastic_categorical_ltmle_properties.py:909-929` (`:922`) | route through `paired`; add the pattern to the inventory grep; p13 case |
| M4 | MEDIUM | the range assumption is stated as a model, not weighed as a cost; S10 concedes informative failure and the rest of the plan ignores it | rev 3 section 2, section 4 S10 note, section 6 "Why 0.01"; rev 2 section 7.1 "no witness column" | label assumption-dependent legs; property-phase informative-failure witness |
| M5 | MEDIUM | S6 product cost at 0.01 is unstated and large; the point slope is already exact with two candidates | PF:816-903, P:1218-1240 (independent per-rung streams at :1223) | exact dominance pruning; state the cost; build p6 on the interval |
| M6 | MEDIUM | 7b's byte-identity claim is checked only at `rtol 1e-9` | `tests/unit/test_method_evidence.py:582-597` | byte comparison of every recomputed `properties.csv` in 7b, logged |
| M7 | MEDIUM | testability gaps: no exactness test, and several new rules lack a control | rev 3 section 9 | brute-force exactness tests; controls listed below |
| M8 | MEDIUM | the all-study differential costs about 7x the fast tier's current summary recompute | measured 702 CPU-s per pass (below) | reduced-bootstrap summaries for the differential (R3-2) |
| M9 | MEDIUM | rev 3 reads a2 Q3 narrowly; the decision text forbids raising after a run | `RM39-plan.md:797-798`; rev 3 section 6 "raising" | record an explicit owner ruling on Q3's scope |
| L1 | LOW | "why not smaller" is factually wrong | no committed or registered cell requests fewer than 400 | restate the reason |
| L2 | LOW | contraction slope clause text is wrong | PV:547-555, 604-611 | `U < 0` for positives, `U >= 0` for the control |
| L3 | LOW | rule F is labelled S1f, but its threshold is the held `bias_margin` | PV:1739-1748 | S1 with a declared side |
| L4 | LOW | commit order: p25-p27 need 7b and 7c; 7c deletes `STUDY_LOCAL` that tests import until 7d | rev 3 section 10; `test_method_evidence.py:2886-2938` | synthetic rules in 7a; move the test removals into 7c |
| L5 | LOW | group vocabulary and pair membership are underspecified | rev 3 5.2 "row (joint)", "pair of sizes"; `clustered_unequal_properties.py:79`, `clustered_crossfit_ltmle_properties.py:87` | name the group of each; read pairs from the module's `PAIRS` |
| L6 | LOW | the m14 exactness argument skips a step | rev 3 section 2, last fact | add the mean-fill step (below) |
| L7 | LOW | S12 is exact under B2's held scale, not on the published statistic | P:566-606 (`spread` recomputed on the survivors) | say "exact under the held scale" in the tier column and the docs |
| L8 | LOW | primary-phase bounds stay 0 while property bounds go to 0.01 | `test_method_evidence.py:332-335`; no study declares `failure_bound` | state why, or open a row |
| L9 | LOW | the AST check cannot tell which family a dynamic mask writes | `full_refit_bootstrap_properties.py:370-384` loops over `summary.index` | require `PROPERTY_RULES` for any module write; the differential is the real check |
| L10 | LOW | clause binding cannot bind some clauses with the listed perturbations | committed `bootstrap_failed` is 0 in most cells; closed scores are 1e-8 | add shift perturbations, not only scaling |

## What holds

| claim | check |
| --- | --- |
| S1 vertex splits are exact | Student upper endpoint convex, lower concave in the fills (FA:278-282; `inference.py:168-194`); symmetric, so splits suffice |
| S4 point is exact (G7) | min SD at equal fills at the survivor mean (global minimizer of a convex function, inside the box); max SD at a vertex; SE and estimate fills are separate box coordinates |
| S7 aligned fill is exact | `mean_difference_interval` is a percentile bootstrap of means (P:418-449). Under the verdict's seed each draw is linear and monotone in each fill, so each percentile is too |
| S11 is exact | `U_closed` and `L_initial` read separate cells; each extreme sits at a split |
| S13 is sound | numerator at the farther end is exact. The denominator at truth is 4.5's reference best case and needs no range assumption (`RM39-plan.md:535`). Keep it |
| S14 is exact | `B = abs(bias) + 2 * bias_se` (`longitudinal_incremental_properties.py:670-692`; `simulation.py:338-341`) is convex and symmetric |
| G1 is real | the cap (`full_refit_bootstrap_properties.py:370-384`, cap 0.01 at `canonical_full_refit_bootstrap.py:61`) is absent from `_calibration_rule` (PV:1960-2038), and the study is not in `DIFFERENTIAL_SAMPLE` (`test_method_evidence.py:2809-2819`) |
| G2 is real | `ctmle_oat_properties.py:262-309` publishes the deficit and reads it in no verdict |
| G6 is real | `projection_sd_ratio` draws `rng.integers` and takes `np.quantile` at `PROJECTION_LEVEL` (`stochastic_categorical_ltmle_properties.py:924-929`) |
| no committed property failure | every committed `property-replicates.csv.gz` has `failed_replicates == 0`; no study has `property-failures.csv`; no manifest has `property_failure_bound` |
| allowances | smallest `requested_replicates` in any committed cell is 400 (allowance 4); multi-arm contraction rungs are 73,000 / 600 / 73,000 (730 / 6 / 730); per-cell `exceeded` (PF:1304-1305) is right for multi-cell records and multi-cell rows |
| identity objection does not spread to max over paths or min over labels | both reduce over fixed declared sets, not over replicates |
| spot-checked trees | `full_refit_bootstrap`, `ctmle_oat`, `multi_arm_ctmle_oat`, `ctmle_oat_per_arm`, `randomizer_projection`, `one_wrong_inference` C, V, F, G, the contraction ladder, `necessity_verdicts` and `shift_policies` displacement, both selector studies, three `correction_necessity` studies, `estimand_weighting`, `known_mechanism`, `repeat_stability`, `single_robustness`, `sequential_double_robustness`. Defects are M2, L2, L3 only |

## Details

### H1. S15 is not sound

S15 fills each lost error at the vertex splits only. The G statistic is
`s * (t_large - t_small)` with `t = mean / sd` per rung (PV:1754-1797). The worst case needs the
maximum of `abs(t_small)` and the minimum of `abs(t_large)`.

`abs(t)` is quasi-concave on a region where the mean keeps its sign: `{-mean >= c * sd}` is
convex because `sd` is convex. So its minimum sits at a vertex, but its maximum can be interior.
For one fill the stationary point is about `mean + sd^2 / mean`, inside the range when
`abs(t) >= 0.5`. The committed `first_order` rungs have `t` between -0.65 and -1.35
(`tests/canonical/drtmle_one_wrong/properties.csv`).

Measured on simulated rungs with R = 1,000 and k = 10, the allowance at 0.01:

| true t | complete case | most extreme vertex | most extreme equal fill |
| --- | --- | --- | --- |
| -0.65 | -0.6120 | -0.6149 | -0.6232 at c = -2.24 |
| -0.88 | -0.8729 | -0.8704 | -0.8830 at c = -1.99 |
| -1.35 | -1.3202 | -1.3052 | -1.3307 at c = -2.13 |

At t = -0.88 every vertex is less extreme than the complete case, so S15 reads no worsening at
all. The committed growth intervals have wide slack today, so no committed verdict moves. The
soundness claim is still false, and rev 3 makes soundness the condition for accountability.

Remediation:

- Per rung, for the side that raises `abs(t)`, add the equal-fill candidate from a 1-D search
  over `c` in the survivor range. Quasi-concavity and symmetry put a maximizer at equal fills.
- Add the fill nearest a zero mean when the attainable mean interval contains 0.
- Keep every split for the side that lowers `abs(t)`.
- Tier: the point becomes exact; the bootstrap stays enumerated.
- p23 gains a case where only the equal fill breaks `L > 0`. Add the brute-force test of M7.

### H2. The `correction_necessity` closed-score leg is vacuous

Each replicate's value is the largest absolute score column of one fit
(`composite_drtmle_properties.py:270-295`, `mar_drtmle_properties.py:143`). The closed cell's
claim is that the score closes. The verdict is `U_closed <= 0.01 * L_initial`.

At k = 12 of 1,200, with every closed fill at the survivor maximum and every initial fill at
the survivor minimum (99% Student):

| study | worst `U_closed` | `0.01 * L_initial` |
| --- | --- | --- |
| `drtmle_mar` | 9.4e-7 | 3.3e-5 |
| `drtmle_mar_multi_arm` | 2.7e-7 | 1.0e-4 |
| `drtmle_composite` | 4.5e-11 | 2.4e-5 |

No completion the model allows can fail the clause. Section 2 defines that as vacuous. The
reason matches the identity families: the claim is about the fit's own numerical success. A
recorded fit failure in the reduction cycle is the direct counterexample, and the range fill
assumes it away. The S10 note gives the same argument for `bootstrap_failed`.

Remediation: make the closed-score clause not accountable (a lost fit is red), as for the two
identity families. The closed score has support `[0, inf)`, so a support fill gives the same
result. Keep the initial-score S1f leg, which is an ordinary floor. Add a section 2 rule: a
clause is not accountable when its claim is that the fit itself succeeds numerically. Add the
family to p11.

### H3. `longitudinal_sdr` re-draws its noise control

`_derived_arms` adds `rng.normal(..., size=len(noisy))` to the surviving base rows
(`longitudinal_sdr_properties.py:1136-1139`). One lost base replicate shifts every later noise
value. This is rev 2's F2 in a module-local helper. Rev 2 section 5.4 says the grep "found no
other site". The worktree copy still has it at `:1248`.

Rev 3 makes `clustered_calibration` and `weighted_calibration` accountable (S5) and sets the bound
to 0.01. The complete-case `noise_control` verdict then reads a new noise draw after a loss. A
re-draw can move a verdict in either direction, so this breaks "the accounting never rescues".

Remediation: use the shared indexing (`_noise_size`, PV:925) or `calibration_controls` itself.
Declare the derived cells in `DERIVED_CELLS`. Add this module to p16, and to the identity
script's `--fail R` mode in its budget form, because it has no committed artifact. Repeat the
grep for `size=len(` in every module. At `59d75f9` the other hits draw covariates per sample
(`mar_arm_indexed_cvtmle_properties.py:81`, `mar_natural_course_cvtmle_properties.py:60`).

### M1. `--skip-properties` and the manifest key

`_property_artifacts` copies the committed property files on `--skip-properties`
(`regenerate.py:1092-1100`). `write_manifest` then takes the key from the module
(`:1284-1295`). After 7e, every primary-only regeneration states `property_failure_bound: 0.01`
for property artifacts that ran with no bound. Rev 3 section 6 forbids exactly that state.

Two further gaps:

- The key is omitted at bound 0. A study with committed failures that lowers its bound to 0
  ("lowering is free") cannot satisfy "failures require the key".
- Lowering also changes the committed accounting's `bound` and `allowed` columns, so the
  recompute test (`test_method_evidence.py:2855-2873`) fails until the property phase reruns.
  "Free" means "allowed", not "no regeneration". Say so.

Remediation:

- On `--skip-properties`, copy the committed manifest's `property_failure_bound` (or its absence).
- On a property run, always write the key, 0.0 included.
- Fast tier: if the key is present it equals the module bound; if committed failure files exist
  the key is present.
- Add both cases to the section 9 tests.

### M2. Two module trees name the wrong statistic

Both modules read `ratio_intervals(...)["se_ratio"]`, not an efficiency interval. The positive
(`__full_eif`) needs that SE-ratio interval inside `EFFICIENCY_RATIO_BAND`. The control needs
`U < calibration_se_ratio[0]`. The seed is `stream_seed(STUDY, family, cell)`
(`incremental_intervention_properties.py:347-366`,
`longitudinal_incremental_properties.py:645-667`). Rev 3 5.2 says "S5 efficiency". The
differential would catch this, but the table is the specification. Correct both rows and name
the seed.

### M3. `projection_sd_ratio` pairs silently

`pd.concat([integrated, recorded], axis=1).dropna()`
(`stochastic_categorical_ltmle_properties.py:922`) drops any unmatched replicate with no check.
A misalignment that the stamps do not explain then passes. Rev 2's F3 grep (`"not paired"`,
`array_equal`, `column_stack`) cannot find this form. Rev 3 adds an S9 hook on this function, so
the pairing is in scope. Route it through `paired`, add `concat(..., axis=1)` with `dropna` to the
inventory grep, and add a p13 case.

### M4. The range assumption needs an honest cost line

RM39-plan 4.5 binds the range model and calls it an assumption (`RM39-plan.md:542-545`). Rev 3
section 2 states it as a model and defines "sound" relative to it. That is correct, but the
"Why 0.01" table lists only benefits. The cost is real: a property fit that raises is plausibly an
extreme draw, so its estimate is least likely to lie in the survivor range. The S10 note uses this
argument for `bootstrap_failed`, and the plan applies it to no other column.

Accountability at 0.01 is still the better choice on the merits:

- Bounded statistics (S2, S3, S7, S10) use full support and need no assumption.
- For unbounded statistics, the worst-case shift of a mean grows as `b * sqrt(R) * range / sd`
  standard errors. At b = 0.01 that is about 1 SE for R = 400 and about 3 SE for R = 2,400.
  Large cells therefore turn red through their legs well before the allowance. The bound mostly
  sets the label, and the legs carry the judgment.

Remediation:

- Add a "cost" row to the "Why 0.01" table.
- Mark each leg in `property-failure-accounting.csv` as `support` (no assumption) or `range`
  (assumed). The `imputation` column can carry it. The red-cell ledger and docs then show which
  greens rest on the assumption.
- Restore an informative-failure witness for the property phase. Rev 2 7.1 dropped it because
  no lost fit has an estimate. The draw is deterministic and drawn outside the fit (F5), so a
  cheap draw-level statistic of each lost replicate can be compared with the survivors. Examples
  are the minimum true propensity or the unadjusted contrast. RM39-plan 4.4 has this witness for
  the primary phase. Under the owner's rule, effort is not a reason to omit it.

### M5. S6 cost, and what G3 really changes

The point slope is linear in the per-rung log statistics, so two candidates per rung give the
exact point extremes. Rev 2's `_widest` and mean fill (PF:518-521, 873-885) already do that. G3's
extra candidates matter only for the percentile bootstrap. So p6 cannot be built on the point
slope. It must use the interval.

The product size at 0.01 on `multi_arm_drtmle`'s contraction ladder is about
732 x 8 x 732 = 4.3e6 combinations per direction per scenario. It also needs 1,464 bootstraps of
73,000 x 10,000 per scenario. The current summary of that study takes 29-31 s for 9 such rung
bootstraps and everything else. An estimate is about 3-4 CPU-hours of rung bootstraps plus about
1 CPU-hour of combination for the three scenarios. That is feasible but unstated.

Remediation:

- The rung streams are independent (P:1223), and the slope draw is `sum_r w_r X_rb`. Under the
  verdict's seed, a candidate whose draw vector is elementwise dominated in the adverse direction
  can never be the worst. Pruning such candidates is exact and costs nothing statistically. It
  typically leaves one to three candidates per rung.
- State the worst-case cost per study in the plan, not only in the PR body.
- Build p6 on the interval.

### M6. 7b byte identity is not checked

`test_paper_property_verdicts_are_recomputed_from_the_replication_rows` compares at `rtol 1e-9`
(`test_method_evidence.py:582-597`). The identity script (commit 8) compares rows, not summaries.
An extraction that reorders a floating-point expression passes both and changes bytes at the next
regeneration. Add a 7b script that writes each recomputed summary through `write_csv` and
compares bytes with every committed `properties.csv`. Log it to the plans repo.

### M7. Testability

Per CLAUDE.md "Scientific changes", each new rule needs a nonzero witness or a mutation control.

| gap | control to add |
| --- | --- |
| every type labelled exact (S1, S2, S3, S4, S7, S11, S12, S13 in range, S14, the S6 and S9 points, the S15 point after H1) | seeded brute force: R about 30, k = 1-3, grid or 10,000 random completions in the box; assert no completion is more adverse than the worst candidate. This test would have caught H1 |
| `group = label` (`ctmle_oat_per_arm`, `mar_arm_indexed_cvtmle`) | a loss in one label turns only that label's `property_passed` red |
| S1 margin multiplier (SDR `CONTROL_FLOOR`) | a control clears `3 * scale` at the complete case and fails at a split |
| S10 for a non-share column (survivor max or min) | a floor clause broken by min fills |
| AST check | a synthetic module that writes `passed` with no `PROPERTY_RULES` fails the test |
| clause binding | a rule with a clause no perturbation moves is reported as unbound |
| section 6 manifest rule | key present and unequal fails; failure files without the key fail |
| p29 | also assert the manifest key and the accounting `bound` column read 0.01 |

### M8. Fast-tier cost

One `summarize_properties` pass over the 65 studies with rows took 702 CPU-s at B = 10,000 on
this 4-core container. The largest are `clustered-few-cluster-tmle` 82.5 s,
`canonical-stratified-incremental-msm` 49.5 s and `canonical-stratified-tmle` 39.4 s. The
differential needs one pass per perturbation. With the seven listed perturbations, that is about
82 CPU-min, or about 20 min wall at `-n 4`. See R3-2 for the fix.

### M9. Scope of a2 Q3

The decision text is "declared before the run and is never raised after it"
(`RM39-plan.md:797-798`). Rev 3 reads it as "not raised after a run that showed a failure". With
no committed failure, the raise rescues nothing, so the merits support it. The text is still a
binding orchestrator decision. Record an explicit owner ruling: the bound governs the next run
only and may rise while no committed run of the study shows a property failure.

### L-findings

| id | note |
| --- | --- |
| L1 | at 0.005 every committed and registered cell gets at least 2. The real reason against 0.005 is fewer reachable legs, and against 0.02 a wider blind spot. Say that |
| L2 | contraction slope rows read `_contracts` only (PV:547-555, 604-611). The `equivalent_to(-0.5, 0.125)` text belongs to `root_n_rate` (PV:789-792). The control is `U >= 0`, a one-sided clause with no complete-case side |
| L3 | rule F's threshold is `row["bias_margin"]` (PV:1742), the held standardized margin. It is S1 with a declared side. Reserve S1f for fixed thresholds such as `BOTH_WRONG_BIAS_FLOOR` |
| L4 | p25-p27 in 7a: use synthetic rules and the existing module function. Re-run them against the module rules in 7c. 7c must also update the tests that import `STUDY_LOCAL` (`test_method_evidence.py:2886, 2899, 2923, 2936`). `correct_properties` (PF:1468, 1484) and `red_cells` must use the 7.3 resolution, not `FAMILY_RULES` alone |
| L5 | give `correction_necessity` group `row` with a cross-row read, and SDR `pair` keyed by pattern. The `pair` group reads membership from the module's `PAIRS`, which `Context` must receive |
| L6 | the full argument: the equal fill at the survivor mean narrows the Student interval around the same mean, so that completion clears the complete-case side. The box is connected and the two "clear" sets are disjoint and open, so a completion clears neither when any completion clears the other side |
| L7 | `paired_displacement` recomputes `spread` on the survivors (P:604-606). Holding it follows B2 and 4.5's "paired mean difference" row, so the tier is "exact under the held scale" |
| L8 | no `StudyRecord` declares `failure_bound`; the same merits apply to primary cells. State the reason for the difference, or open a roadmap row |
| L9 | `full_refit_bootstrap` writes `passed` inside a loop over every summary row. The AST check can require only "declares `PROPERTY_RULES`". State that limit |
| L10 | most `bootstrap_failed` rows are 0, so scaling moves nothing. Closed scores need an additive shift to bind `CORRECTION_SCORE_RATIO`. Add shift perturbations per extra column and per cell |

## Open questions

### R3-1: an identity claim with a lost replicate

**Recommend (a): any loss is red.** The claim is universal over the planned draws. The two sides
come from fits on one draw, so a failure on that draw is a case where the identity was not shown.
A failure on one side only is itself a divergence between the two sides. Option (b) assumes the
lost instance satisfied the identity. That is the vacuous leg of section 2. Extend the same
reading to the closed-score clause (H2). The red-cell ledger should name the reason
`failures not accountable`, so the routing is diagnose, fix, rerun.

### R3-2: where the all-study differential runs

**Recommend (a), the fast tier, with reduced-bootstrap summaries.** Measure in 7d, as rev 3 says.
Never sample.

- The differential compares a rule's verdict with the module's verdict on the same summary. The
  rule reads the summary's columns, so agreement does not depend on the bootstrap count.
- Run each perturbed summary with the module's `STUDY` replaced by a copy whose
  `bootstrap_replicates` is `CONTROL_BOOTSTRAP` (`test_method_evidence.py:57`, 2,000) or lower. A
  monkeypatch of the module global does this, as `_cheap` does for records (`:234-236`).
- Bootstrap work dominates the 702 CPU-s pass. At 200 draws the seven passes should fit the
  fast tier. Measure it.
- If the measurement still exceeds the budget, use (b) only as a required CI job on every pull
  request that touches `tests/studies/`. Add a fast-tier check that its parametrization lists
  every committed study.
