# X58b2 pre-queue design review: `ctmle-oat-per-arm-parametric-extensions`

Reviewed 2026-10-16. Code: `/home/claude/wt-x58b2`, branch `x58b2`, head `89d0f0f2`. Spec:
`X58-plan.md` sections 13.2 to 13.7 (rev 3.2). Precedent: `X58b1-design-review.md`. Implementation
review: `X58b2-impl-review.md`. Probes and logs:
`/tmp/claude-0/-home-claude/3b7e4fbf-b558-5455-ae0a-48b44435beab/scratchpad/dr2/`
(`ratios.py`/`.log`, `sizing.py`/`.log`, `window.py`/`.log`, `shipped.py`/`.log`). No code was
edited, and no pilot or declared study was run.

## Verdict

| grade | count |
| --- | --- |
| BLOCKER | 0 |
| MAJOR | 1 |
| MINOR | 6 |
| NIT | 6 |

**Declare after the pilot (M1) and m1, m2, m5, m6.** These change declared values, cells or the
design test, so they land before the declaration commit. m3 and m4 change a reported column and
test metadata. They can land with the results and need no regeneration (m4 needs the declared
rows anyway). The NITs are test, support-text or plan edits.

The laws, cells, truths, references, seeds, controls, RM39b2 wiring and support-row keys are
correct. Every negative control is red at its budget with probability 1.000 on the exact law, and
every gated group has at least one row that the shipped curve would fail. The shipped-band
construction is exact (probe: identical `psi` and shipped SE to 12 digits). The only design gap
is that nothing has been read on data yet. The budgets are the plan's expected values, and the
study-wise 0.95 claim of the module docstring is unverified until the pilot runs.

## Checks run

| check | how | result |
| --- | --- | --- |
| design unit test | `pytest tests/unit/test_ctmle_oat_per_arm_parametric_extensions_study_design.py` | 44 passed, 37 s |
| support rows | `pytest tests/unit/test_support_rows.py -k "C11 or evidence or exempt or cover"` | 24 passed |
| exact-law shipped/stacked SD ratio of every gated estimand, per law and reference | `ratios.py` (20 Hermite nodes; 26 for `three_arm_shared`; half-line 60x20 for the weighted laws) | table in "Can each control fail" |
| shipped-band control construction | `shipped.py`: replicates 0 and 1 of `three_arm` and `binary_population`, stacked fit against `ShippedOutcome` fit | `psi` identical (difference 0.0), shipped fit SE / stored `shipped_se` = 1.000000000000 for every band name, status `generated_design_plugin` |
| sizing | `sizing.py`, `window.py`: `calibration_pass_probability` (the X58 rule), exact Clopper-Pearson for bands, type I and primary | sections "Sizing" and "Pilot" |
| clause bindings | read against `property_failures.perturbed` and `property_verdicts.py:2245-2260` | m4 |

## Findings

### M1 (MAJOR). No pilot has run, so no budget and no unit probability is measured

The module docstring (`canonical_ctmle_oat_per_arm_parametric_extensions.py:63-70`) says each unit
is sized to pass with probability at least `0.95 ** (1/19) = 0.99730`. The budgets
(`:140-150`) are plan 13.6's rev 3.1 *expected* values. The design test says so itself
(`test_..._study_design.py:8-9`: "The declared-size pilot has not run"). Plan 13.6 requires steps
2 to 4 before any declaration, and X58b1's declaration rested on its step 4 pilot.

On the plan's predictive rule (each row's ratio normal about its pilot value), the declared
budgets are generous. With every row of a group at one common ratio, each group passes at the
target inside these windows (`window.log`):

| group | rows | R | ratio window at 0.99730 | smallest multiple of 400 at ratio 1.00 / 1.015 / 1.025 |
| --- | --- | --- | --- | --- |
| `three_arm` | 11 | 29,200 | 0.9545 to 1.0435 | 4,400 / 6,400 / 10,000 |
| `three_arm_shared` | 5 | 14,000 | 0.9645 to 1.0335 | 4,000 / 6,000 / 9,200 |
| `binary_population` | 2 | 9,600 | **0.9695 to 1.0280** | 3,600 / 5,600 / 8,400 |
| `three_arm_crossfit` | 5 | 17,600 | 0.9605 to 1.0370 | 4,000 / 6,000 / 9,200 |
| `three_arm_generated_design` | 4 | 11,600 | **0.9675 to 1.0300** | 4,000 / 6,000 / 9,200 |
| `weighted` | 7 | 17,600 | 0.9610 to 1.0365 | 4,000 / 6,400 / 9,600 |
| `weighted_crossfit` | 3 | 11,600 | **0.9670 to 1.0310** | 4,000 / 6,000 / 8,800 |
| `composition` | 5 | 17,600 | 0.9605 to 1.0370 | 4,000 / 6,000 / 9,200 |

X58b1's pilot read every ratio between 0.999 and 1.014, with `tau80 = 0`. If X58b2 reads the same,
the rule gives 4,000 to 6,400 per group, so the declared budgets are 1.5 to 4.6 times the rule's
value. The three narrow windows are the groups whose budgets were not scaled for a ratio near
1.03. A finite-sample ratio there is plausible for `binary_population` (in-sample `par`/`paf`)
and the cross-fitted pair (three-arm mechanisms on about 400 training rows per arm).

Remedy:

1. Run pilot step 2 (5,000 replicates per group, pilot-only seed, about 1.75 CPU-h) and set each
   budget by the study-wise rule: the smallest multiple of 400 whose family pass probability,
   bands and derived controls included, is at least 0.99730. Pool `tau80` over the arms of each
   group (the arm-pooled form). A smaller budget than today's is then the declared value. If
   the builder keeps a larger budget for robustness, state the reason in `CONFIGURATION["budget_rule"]`.
2. Run step 4 at the chosen budgets on fresh pilot-only seeds (not step 2's seed; X58b1 m7).
   Report the study-wise figure with all 19 units.
3. Add a `PILOT` table to the design test (commit, seed, ratio, interval, coverage, rejection
   and failure rate per row) and pin the figures listed under "What the pilot must measure",
   as X58b1 m4 did.

### m1 (MINOR). The type I group misses the target inside its own failure bound

`BUDGETS["three_arm_null"] = 1_200` (`:149`). The clean pass probability is 0.99996 at a true
rate of 0.05. But `FAILURE_BOUND` lets the group lose `floor(0.01 x 1,200) = 12` replicates, and
the accounting then judges the rejection ceiling with each lost replicate counted as a rejection.
The design test admits it (`:318-329`): above nine lost replicates the group is below target.

The test computes the worst case as `binom.cdf(93 - L, 1200, p)`. The kept replicates are
`R - L`, so the correct form is `binom.cdf(93 - L, 1200 - L, p)` (`sizing.log`):

| R | ceiling count | L | clean, p = 0.05 | worst at L, p = 0.05 | clean, p = 0.055 | worst at L, p = 0.055 | most L at target, p = 0.05 / 0.055 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,200 | 93 | 12 | 0.99996 | **0.99506** | 0.99905 | **0.95525** | 10 / 2 |
| 1,600 | 129 | 16 | 1.00000 | 0.99982 | 0.99998 | 0.99490 | 16 / 13 |
| 2,000 | 165 | 20 | 1.00000 | 0.99999 | 1.00000 | 0.99945 | 20 / 20 |

The two rows share arm 1, so their rejections correlate positively. The squared probability is
therefore a lower bound.

"A failure count above nine voids the sizing claim" is a post-hoc reading that the declared
reading does not carry. A loss allowance cannot be set per cell (one `FAILURE_BOUND` per study),
so the size is the remedy.

Remedy: `BUDGETS["three_arm_null"] = 1_600`. The group then holds the target at every allowed
loss count at 0.05, and at 13 of 16 at 0.055. The cost is 400 x 0.047 s = 19 CPU-s. Update the
comment at `:136-139`, the design test (`PLAN`, the sums at `:151-152` become 130,400 and
133,600, `allowed(1600) == 129`, the worst case in the `R - L` form), the docstring and plan 13.6.

### m2 (MINOR). Three support rows license the `ey_obs` interval with no gated cell

`C11.binary` (`_support_rows.py:1125-1143`), `C11.k_arms` (`:1224-1265`) and `C11.weighted`
(`:1268-1281`) cover family `P4` with kind `wald`. `_support.py:432` maps `ey_obs` to `P4`, so a
fit with `ey_obs` reads its Wald interval as supported. No cell in any of these rows' `cells`
gates `ey_obs`. The study only reports `ey_obs_coverage` and `ey_obs_se_ratio` on the `par` rows.
The limits say this, but a limit does not change the label. Under RM42b, a supported claim needs a
measured cell. The claim is safe in substance, because the `ey_obs` curve is the (weighted)
sample-mean curve that no X58b change moves (plan Q7). The rule still applies.

Remedy (preferred): gate `ey_obs`. Add `three_arm__ey_obs__corrected`,
`binary_population__ey_obs__corrected` and `weighted__ey_obs__corrected` as positive calibration
cells read from the fits that already compute `ey_obs`. Then delete the `ey_obs` extra columns and
`_report_ey_obs`, and list the cells in the three rows. The ratio is about 1 by the CLT, so the
families of 11, 2 and 7 grow by one row with no visible change to their pass windows. Record the
Q7 reversal in 13.12. Alternative: keep the report, and in each row's limits cite a registered
study that gates `ey_obs` as the licensing evidence (for example `canonical-tmle`, which
transcribes `ey_obs`). Name that slug in `evidence` and add a `RowCase`.

### m3 (MINOR). `ey_obs_se_ratio` is inverted

`ctmle_oat_per_arm_parametric_extensions_properties.py:486` writes
`np.std(estimate, ddof=1) / np.mean(error)`, the empirical SD over the mean SE. Every other SE
ratio of the harness is mean SE over empirical SD (`performance.py:213`, `se_ratio_interval`). A
reader would take 0.97 as 3% under-reporting when it means 3% over-reporting. No verdict reads it.
Remedy: `np.mean(error) / np.std(estimate, ddof=1)`. This finding lapses if m2 gates `ey_obs`.

### m4 (MINOR). Two binding rows cannot decide their clause as written, and one more may not

`clause-bindings.csv:534` binds `simultaneous_coverage, joint coverage below nominal` to `se_low`.
That clause applies to controls only (`property_verdicts.py:2253-2257`). `se_low` multiplies every
SE by 0.7 (`property_failures.py:3058`). This lowers a red control's joint coverage further, so the
control stays red and the clause never flips. The precedent with this study's control shape,
`ctmle-oat-per-arm` (`:505`), uses `se_high`. But `se_high` also pushes the positive band above
0.98. Then two clauses flip together, and the search may need a role kind (`se_role/...`).
`:535` (`in calibration band`, `se_low`) is likely right. `:529`
(`interval_calibration, coverage in calibration band, bias`) did not bind on X58b1's pilot rows
(X58b1 m1). The design test pins the placeholder (`:908-909`).

Remedy: none before the run. After the declared run, run
`python -m tests.canonical.property_differential --bindings <dir> --subjects ctmle-oat-per-arm-parametric-extensions`,
and write `:529`, `:534` and `:535` from the search. Then drop the `se_low` pin and the TODO
(`canonical_...py:620-627`). This is test metadata. `test_each_binding_witness_decides_its_clause`
is red until then.

### m5 (MINOR). Two declared control expectations are `"pilot"` placeholders

`CONFIGURATION["negative_control_expected"]` gives `{"joint_coverage": "pilot"}` for both
`binary_population` joint controls (`:755-756`). The design test already computes them on the
declared six-estimate set (`:532-553`): 0.841 pointwise and 0.872 shipped, stacked 0.950. The
module docstring (`:44-48`) quotes only the three-arm figures. Remedy: write 0.841 and 0.872
into the configuration, and add the stacked exact coverage of each band set (0.9505, 0.9497,
0.950). Make the design test assert the configuration values, as it does for the SE controls
(`:474-479`), and name the binary set in the docstring.

### m6 (MINOR). The primary phase size is not tied to the rule, and nothing measures it before the run

`PRIMARY_REPLICATES = 1_600` (`:99`). The design test reads the coverage clause only, with 11
independent rows at a true coverage of 0.95 (`:332-350`). On that model the smallest multiple of
400 at the target is 1,200 (0.99981). 1,600 is the right size only when some row may sit below
0.95 (`sizing.log`):

| R | per-row need | 11 rows at 0.95 | at 0.945 | at 0.94 | at 0.935 |
| --- | --- | --- | --- | --- | --- |
| 1,200 | 1,107 | 0.99981 | 0.99478 | 0.93764 | 0.65632 |
| 1,600 | 1,471 | 1.00000 | 0.99990 | 0.99592 | 0.93570 |

The three-arm in-sample `rr` and `or` rows at `reference="0"` have no measured coverage under the
stacked curve before this run.

Remedy: keep 1,600, at a cost of 0.04 CPU-h. Write the reason ("holds the target down to a true
coverage of 0.94 on every row") into `CONFIGURATION["budget_rule"]`. Have the pilot read the
primary phase in full at 1,600 per law (160 CPU-s), and pin its joint pass probability in the
design test by a bootstrap of those rows. The pass rule covers the bias and SE-sanity clauses too
(`performance.py:185-221`). `binary_population`'s `par`/`paf` rows are the same configuration, so
they cross-check the binary half.

### NITs

| id | where | finding | remedy |
| --- | --- | --- | --- |
| n1 | `test_..._study_design.py:778-793` | The shipped-band control is exact: `shipped.py` shows identical `psi` and shipped SE to 12 digits for every band name. The test checks one `psi` with `approx` and two widths. If a later predicate admitted subclasses of `ParametricOutcome`, the control would go green and void the study at run time, not in the fast tier | For every name of each declared band set, assert `psi` equal exactly, `ShippedOutcome` SE equal to `repeats[0].inference[name].shipped_se` (`rtol=1e-12`), and status `generated_design_plugin` |
| n2 | `_support_rows.py:1138` | "A band over a ratio is experimental", but `paf` is a ratio and it sits in the measured band. `kind_families` excludes `P2` only | "A band over `rr` or `or` (family P2) is experimental" |
| n3 | `C11.binary`, `C11.k_arms`, `C11.stacked_k_arms` band kind | The band kind licenses any subset of the families, for example a binary band over `ey0, ey1, ate` only. The study measures one superset per row (6 estimates; 5 at `K = 3`). The theory (13.2) covers any fixed finite set, so the claim is sound. Only the measured set differs | One limit sentence per row: "The study measures the band over <set>; a band over another set of these families rests on the same multiplier argument (plan 13.2)" |
| n4 | plan 13.6 sizing table | The X58b2 rows say 7.2 CPU-h with provisional three-arm times. The smoke gives 5.5 CPU-h (below) | Update the table with a 13.12 row; also the `three_arm_null` and `PRIMARY` changes of m1 and m6 |
| n5 | `canonical_...py:840` (`exact_sds`) | `three_arm_shared` converges slowly in Hermite nodes (0.9203 at 20, 0.9210 at 30; design test `:608-610`). The `noise_control` bound then sits 0.08% low | Use 30 nodes for that law, or accept and say so in the evidence page |
| n6 | fast tier | `test_study_provenance[...extensions]` (no `manifest.json`) and the 11 binding rows in the `property-differential` job are red until the artifacts land (X58b1 n4) | Land the declaration and the artifacts in one PR |

## The builder's choices

| choice | judgement |
| --- | --- |
| `ey_obs` reported as extra columns on the `par` rows, not gated | **Accept as a plan Q7 reading, with m2 and m3.** The placement is clean: each carrier fit already computes `ey_obs`, so no fit is added. Two problems remain. The rows then license an ungated interval (m2), and the reported ratio is inverted (m3). Gating removes both |
| `three_arm` band as a separate 5-estimate fit | **Accept.** The production band covers every estimate that supplies inference, so a band over the 13 estimates of `main` would be a different set with `P2` and `P4` in it. That set is one `C11.k_arms` does not license (`kind_families` `P1`). The separate `("ey", "ate")` fit is exactly the licensed configuration, and its exact law gives stacked 0.9497, pointwise 0.826, shipped 0.861 (design test). The cost is about 0.04 s per replicate, under 0.35 CPU-h |
| shipped band control: `ShippedOutcome` refused by the predicate, then relabelled `influence_curve` for `simultaneous_bands` | **Accept.** It is the only way to get the shipped *curves* (only the shipped SE is stored per draw). The probe shows the refused fit has the stacked fit's estimates and the stored shipped SEs exactly. The relabel changes no curve or point. A future predicate that admitted the subclass would turn the control green, and the gated study would stop. That is safe, but pin it in the fast tier (n1) |
| `binary_population` band over all six estimates, `ey_obs` included (0.841 / 0.872) | **Accept.** It is the set a user gets for these estimands, because the production band covers every estimate that supplies inference. Its covariance has rank 3 (`ate` and `par` are linear in `ey0`, `ey1`, `ey_obs`), which the max-t band handles. Its exact stacked coverage is 0.950, and both controls are red with probability 1.000 at 9,600. This is the tightest band window (0.9345 to 0.9715 at the target), so the pilot must read it. Write the figures into the configuration (m5) |
| `three_arm_crossfit` declares the band only, no band controls | **Accept.** The positive band cell is its own witness. A band fed the shipped curves has exact joint coverage 0.867, outside [0.92, 0.98], so it fails the cell. The in-sample `three_arm` controls already show that a band cell resolves the term. Two more controls would add two units to `G` for no new information. The group keeps its `ey[1]` shipped control (exact 0.7805) |
| `binary_population` derived controls from the `par` row | **Accept.** The group has no gated `ate` row (X58a holds it). `par` is its main row, and the noise bound uses the exact `par` SD 0.6605 (`control_bounds`, design test `:617`) |
| primary phase 1,600 per law (3,200) | **Accept, with m6.** It is not the smallest size at a coverage of 0.95 (1,200 is). It is the smallest size that holds down to 0.94 on every row, and it costs 0.04 CPU-h |
| generated design as a 4-cell pair with one joint verdict | **Accept.** It is plan 13.6's "joint verdict on `ate[1 vs 0]` and `ate[2 vs 0]`", and it counts as one unit. The estimated arm sees the term: the shipped ratio is 0.882 on both contrasts at `reference="0"`. Four cells narrow the window to 0.9675 to 1.0300 at 11,600 (M1) |
| `simultaneous_coverage` bindings at `se_low` pending the search | **Accept as a placeholder.** `:534` cannot decide as written (m4). The search after the run fixes it, and no result moves |
| support rows | **Accept the keys and cells.** Every listed cell exists in `STUDY.property_cells` and measures that row's key: treatment `arms3`, `weighting="fixed"`, splitting `in_sample` or `stacked`. `C11.weighted_stacked` and `C11.stacked_k_arms_weighted` claim `P1` only (no `derived`), and `C11.stacked_k_arms` claims `P1` with the band. A four-arm fit (`arms4`), a weighted in-sample three-arm fit, repeats with weights and estimated weights match no row, so they are `experimental` (`test_oat_per_arm_k_arm_support.py:151`). Exceptions: `ey_obs` (m2) and the limit texts (n2, n3) |
| Type I at 1,200 with 12 lost allowed | **Change to 1,600** (m1) |

### Support rows against the measured cells (RM42b)

| row | key | kinds (families) | licensing cells | measured? |
| --- | --- | --- | --- | --- |
| `C11.binary` | in sample, binary, none | point, wald, derived (P1, P2, P4); band (P1, P4) | X58a `binary_active__ate`; `binary_population__{par,paf}__corrected`, `binary_population__simultaneous_band` | yes, except `ey_obs` (m2) |
| `C11.k_arms` | in sample, `arms3`, none | point, wald, derived (P1, P2, P4); band (P1) | `three_arm` 11 rows and band; `three_arm_shared` 5; `three_arm_null` 2 | yes, except `ey_obs` (m2) |
| `C11.weighted` | in sample, binary, fixed | point, wald, derived (P1, P2, P4) | `weighted` 7 rows | yes, except `ey_obs` (m2) |
| `C11.weighted_stacked` | stacked, binary, fixed | point, wald (P1) | `weighted_crossfit` 3 rows | yes |
| `C11.stacked_k_arms` | stacked, `arms3`, none | point, wald, band (P1) | `three_arm_crossfit` 5 rows and band; the pair's 2 estimated cells | yes |
| `C11.stacked_k_arms_weighted` | stacked, `arms3`, fixed | point, wald (P1) | `composition` 5 rows | yes |

## Can each control fail, and does each law separate the candidates?

The exact-law shipped/stacked SD ratios (`ratios.log`), and each control's red probability at its
budget (`sizing.log`):

| control | exact value | side, threshold | minimal R for red at 0.99730 | declared R | red probability |
| --- | --- | --- | --- | --- | --- |
| `three_arm__ey_1__shipped_curve__shrunken_se_control` | 0.7805 | SE ratio below 0.93 | 800 | 29,200 | 1.000 |
| `three_arm__pointwise_joint_control` | 0.826 | joint upper bound < 0.95 | 400 | 29,200 | 1.000 |
| `three_arm__shipped_curve_band_control` | 0.861 | joint upper bound < 0.95 | 400 | 29,200 | 1.000 |
| `three_arm_shared__ate_0_vs_1__cross_term_dropped__inflated_se_control` | 1.163 | SE ratio above 1.07 | 2,400 | 14,000 | 1.000 |
| `binary_population__par__shipped_curve__shrunken_se_control` | 0.766 | below 0.93 | 400 | 9,600 | 1.000 |
| `binary_population__pointwise_joint_control` | 0.841 | < 0.95 | 400 | 9,600 | 1.000 |
| `binary_population__shipped_curve_band_control` | 0.872 | < 0.95 | 400 | 9,600 | 1.000 |
| `three_arm_crossfit__ey_1__shipped_curve__shrunken_se_control` | 0.7805 | below 0.93 | 800 | 17,600 | 1.000 |
| `weighted__ey0__shipped_curve__shrunken_se_control` | 0.8194 | below 0.93 | 1,200 | 17,600 | 1.000 |

Each control reads a different curve than its positive partner. So each control fails (turns
green) exactly when the term it isolates is absent on that law. That is the reading the declared
reading gives a green control ("its cell cannot see its term").

The positive cells see the stack term. A fit that silently reported the shipped curve fails at
least one gated row in every group:

| group | most sensitive gated row (shipped/stacked) | rows near 1 (cannot see the term alone) |
| --- | --- | --- |
| `three_arm` (ref 1) | `paf[1]` 0.728, `par[1]` 0.730, `ey[1]`/`ey[2]` 0.78 | `ey[0]` 0.988 |
| `three_arm_shared` (ref 1) | `ate[2 vs 1]` 0.786, `ey[1]` 0.843 | `ey[0]` 0.999 |
| `binary_population` | `paf` 0.764, `par` 0.766 | none |
| `three_arm_crossfit` (ref 0) | `ey[1]`/`ey[2]` 0.78, `ate[x vs 0]` 0.882 | `ey[0]` 0.988 |
| `three_arm_generated_design`, estimated arm (ref 0) | `ate[1 vs 0]` 0.882, `ate[2 vs 0]` 0.882 | none |
| `weighted`, `weighted_crossfit` | `paf` 0.748, `par` 0.750, `ey0` 0.819, `ate` 0.844 | none |
| `composition` (ref 1) | `ey[2]` 0.753, `ate[2 vs 1]` 0.789, `ey[1]` 0.829 | `ey[0]` 0.953 |
| `three_arm_null` (ref 1) | `ate[2 vs 1]` 0.770 (shipped rejection rate about 0.131, fails the 0.10 ceiling at any budget); `ate[0 vs 1]` 0.8825 (about 0.084) | none |

`fit_cleverly` raises on any status other than `influence_curve`, so a silent fallback becomes a
lost replicate and counts against `FAILURE_BOUND`. The deliberate-mutation band test (`:808-824`)
pins the band-set rule. `three_arm_shared` makes the arm curves correlate (0.25 to 0.26), against
-0.04 to 0.00 on `three_arm_active`. That is what lets the cross-term control separate.

## Sizing summary

| unit | R | pass probability at R | comment |
| --- | --- | --- | --- |
| 8 calibration groups | declared budgets | at least 0.99730 for every common ratio in the windows of M1 | the pilot fixes the budgets |
| 3 band cells (inside their groups) | 29,200 / 9,600 / 17,600 | at least 0.99730 for a joint coverage in [0.9285, 0.975], [0.9345, 0.9715], [0.931, 0.9735] | the smallest R at 0.95 is 2,000 and at 0.94 is 4,800 |
| type I | 1,200, then 1,600 (m1) | 0.99506 at 12 lost, then 0.99982 at 16 lost (p = 0.05) | m1 |
| primary | 1,600 per law | 1.00000 at a coverage of 0.95; 0.99592 at 0.94 | m6 |
| 9 negative controls | as declared | 1.000 each | the minimal R is 400 to 2,400 |

**CPU cost** (smoke s/replicate at 1 job x budget):

| group | R | s/rep | CPU-h |
| --- | --- | --- | --- |
| `three_arm` | 29,200 | 0.135 | 1.095 |
| `three_arm_shared` | 14,000 | 0.066 | 0.257 |
| `binary_population` | 9,600 | 0.083 | 0.221 |
| `three_arm_crossfit` | 17,600 | 0.158 | 0.772 |
| `three_arm_generated_design` | 11,600 | 0.191 | 0.615 |
| `weighted` | 17,600 | 0.149 | 0.728 |
| `weighted_crossfit` | 11,600 | 0.196 | 0.632 |
| `composition` | 17,600 | 0.237 | 1.159 |
| `three_arm_null` | 1,200 (1,600 after m1) | 0.047 | 0.016 (0.021) |
| primary | 3,200 | 0.05 | 0.044 |
| **declared run** | 133,200 (133,600) | | **5.54** |

The pilot adds step 2 (5,000 x 1.262 s = 1.75 CPU-h) and step 4 at the final budgets (5.5 CPU-h,
or less if M1 lowers them). The total is about 12.8 CPU-h. At 2 processes the declared run takes
about 2.8 h wall, plus driver overhead (X58a measured 1.5x).

## What the pilot must measure before declaration

The rows whose pass probability at the declared size is uncertain. The windows are those of M1.

| # | quantity | why it is uncertain | pass window at the declared R |
| --- | --- | --- | --- |
| 1 | `binary_population__par` and `__paf` SE ratio and coverage | 2-row family, narrowest window; in-sample population targets have no stacked measurement yet | ratio 0.9695 to 1.028 |
| 2 | `binary_population__simultaneous_band` joint coverage | 6-estimate band with a ratio (`paf`) and a rank-3 covariance; tightest band window | 0.9345 to 0.9715 |
| 3 | the four generated-design cells (oracle and estimated, `ate[1 vs 0]`, `ate[2 vs 0]`), plus the paired deficit | cross-fitted three-arm mechanisms train on about 400 rows per arm; X58b1's binary pair was its closest row (1.014) | 0.9675 to 1.030 |
| 4 | `weighted_crossfit` 3 rows | weighted fold fits; no prior measurement | 0.967 to 1.031 |
| 5 | `three_arm_shared` 5 rows, and the Monte Carlo against the reported covariance | the strong shared index (3.5 W1) gives the steepest `Qbar` of the study's laws, and no group has measured it | 0.9645 to 1.0335 |
| 6 | `three_arm`, `three_arm_crossfit`, `weighted`, `composition` rows, and the `three_arm` and `three_arm_crossfit` band joint coverage | wide windows, but a single row near 0.96 or 1.04 would bind | about 0.955 to 0.96 up to 1.037 to 1.044; bands 0.9285 and 0.931 |
| 7 | `three_arm_null` rejection rate of both contrasts, and its lost-replicate count | sets m1's size; `n = 1,000` puts about 333 rows in each arm | clean up to a rate of about 0.06 at 1,600 |
| 8 | the failure rate per group (raised fits, separation `DataError`, `stack_failure_plugin`), split by fit within `three_arm` (`main`, `band`, `shipped_band`) and `binary_population` | one raised fit in a multi-fit key loses every cell of the key. `composition` and `three_arm_null` have the smallest arm samples | at most 1% per cell |
| 9 | the primary phase in full (11 rows, 1,600 per law), through the primary pass rule | the in-sample three-arm `rr` and `or` coverage under the stacked curve is unmeasured (m6) | coverage of at least 0.94 on every row |
| 10 | each control's measured ratio or joint coverage | confirms the exact values in the configuration (m5). The windows are wide, so this is a record, not a risk | see the control table |
| 11 | `ey_obs` SE ratio and coverage (gated if m2 is adopted) | a ratio near 1 is expected | as row 1 or 6 of its group |
| 12 | seconds per replicate at the declared job count | the cost table above | |

## The evidence page that must accompany the results

Path: `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-extensions.md`,
anchor `outcome-adaptive-per-arm-c-tmle-parametric-extensions` (`STUDY.document`). Build it from
the X58b1 page section by section. It names all nine controls by cell name with their exact
values (m5). It reports `ey_obs` (m2/m3), the covariance ratio and the paired deficit as
not gated. Its limits state three arms only, `n_folds=5`, one draw, a known weight, the
reference arm per group and the measured band sets (n3). The same PR updates
`validation-grid.md` (one row), the method-evidence `index.md` toctree, `evidence.md`,
`collaborative-tmle.md`, `inference.md:109` and `roadmap.md` X58. It also resolves the impl-review
docs findings (X58b2 impl review m1). Then run `python -m tests.prose --update` and
`nox -s docs`.
