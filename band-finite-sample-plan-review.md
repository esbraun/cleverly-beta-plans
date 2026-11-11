# band-finite-sample: review of the plan

Status: plan review, 2026-11-11 (Opus, medium effort). Plan: `band-finite-sample-plan.md`.
Code: cleverly-tmle main `3fa0ff10`. Probes in this review were run on the committed artifacts and
on the diagnosis parquet files; nothing was written to either repository.

Verdict: **not ready to implement as written.** The direction is right: a range-respecting band
scale plus a small-sample critical value, validated on a fresh, re-declared cell and then
re-read everywhere. But the proposed default critical value fails on sparse influence curves
(B1). The calibration does not match the statistic the band inverts (M1). The regeneration list
and the support registry are incomplete (M3, M4). Several pre-run declarations are missing (M2,
M5, M6).

Counts: 1 BLOCKER, 6 MAJOR, 9 MINOR, 5 NIT.

## What I checked and confirmed

| plan claim | check | result |
| --- | --- | --- |
| candidate coverages (section 2 table) | recomputed from `diag/band_*`, `diag/b2_*` (16 scale x c combinations) | reproduced exactly (0.9250 ... 0.9430) |
| bootstrap-t c minus Rademacher-20k c | same data | mean +0.0149, SD 0.028 per replicate. Confirmed |
| `logit((1+d)/2) = 2 atanh(d)` and per-column invariance of c under a **fixed-slope** rescaling | algebra; `multiplier.py:396-411` computes c from `ic` and `se` only | correct for all two-point kinds and for the restudentized bootstrap (m*, s*, se all scale by abs(a_j), so lambda_j is unchanged). It holds only for the linearised statistic (see M1) |
| predictive sizing, R = 8,000 | re-ran `plan/size.py` logic | band pass 0.9513, family 0.950 (0.9486 at 7,600). Correct, but thin: centre 0.9375 gives 0.906 at 8,000 |
| selection allowance 0.003 | optimism bootstrap of best-of-16 over the 2,000 replicates (2,000 resamples) | mean optimism 0.0003 (SD 0.005). The declared 0.003 is conservative. Good; record this replay in the declaration |
| fresh stream is collision-safe | `seeds.py:58-80` (blake2b of the joined labels); gate `test_method_evidence.py:2385-2407` keys on (law name, seed) **across families** | distinct from the old stream; cells of one family may share draws. Safe |
| other SDR cells do not call the band | `longitudinal_sdr_properties.py:300-331` (`simultaneous=False` default), `canonical_longitudinal_sdr.py:372` | confirmed |
| band uses its own generator; no other row moves | `multiplier.py:402` `default_rng(random_state)`; `estimator.py:6611-6621` multiplier seed fixed before folds; no parquet in `tests/canonical/*/` has a band, critical or multiplier column | confirmed for estimates, SEs and non-band rows |

## BLOCKER

### B1. The bootstrap-t default breaks on sparse influence curves, and nothing guards it

**Evidence.** Probe: n = 2,000, five Gaussian columns plus one column carried by k units (the
rest exactly 0), 4,000 draws of the plan's section 3.5 statistic:

| k units carry the column | bootstrap-t c | Rademacher c |
| --- | --- | --- |
| 2 | 2.2e16 | 2.56 |
| 3 | 2.4e15 | 2.56 |
| 5 | 3.11 | 2.56 |
| 10 | 2.85 | 2.61 |
| 40 | 2.69 | 2.62 |

When a resample draws none of the k carriers, every resampled C_ij equals -mean_j. Then `s*` is
floating-point noise, not exactly 0, so the plan's rule "s* = 0 and m* != 0 gives infinity" never
fires and t* is about 1e16. That happens with probability about e^-k: at k <= 3 this exceeds alpha,
and c is astronomical. Where the band is not refused it becomes (-inf, inf), or (0, 1) after the
logit. Columns like this are ordinary: a rare stratum's mean, a rare arm, an early survival risk with
few events, a positivity-limited regimen. `SparseInfluenceWarning` (`exceptions.py:248`) exists
because of them. The band is on by default (`tmle.py:2295-2343`, "`simultaneous` defaults to
`True`"; `LTMLE._bands`, `estimator.py:6232`), so every default fit would carry this. Wave 2 cells
with small strata (`strata`, `crossfit_strata`, `strata-boundary-mean`) and the long-horizon
heavy-tail cells are the likely places it shows up. The risk table (section 9, row 2) mentions
"tiny s*" only as something to diagnose after the run.

**Remediation.**
1. Declare the rule before implementing it. Treat `s*_bj <= eps * s_j` (relative, for example
   1e-8) as zero. If the share of draws with an infinite or degenerate t* reaches alpha, or if any
   banded column's influence kurtosis crosses the `SparseInfluenceWarning` threshold
   (`inference/sparse.py`), `"bootstrap_t"` raises `CapabilityError` naming the column and the
   alternative `multiplier_kind="rademacher"`. A fit skips the band and `summary()` says why. Do
   not substitute another kind silently.
2. Add unit witnesses: the k = 3 column refuses, the k = 40 column does not, and a mutant without
   the relative floor gives a finite c of about 1e15 that the test catches.
3. Before Wave 2, list each band cell's minimum Kish count from a 20-replicate smoke, to find the
   cells that the refusal would empty.

## MAJOR

### M1. The critical value calibrates a different statistic from the one the band inverts

**Evidence.** The band on the logit scale inverts
`T_j = |g(psi_hat_j) - g(psi_j)| / (se_j |g'(psi_hat_j)|)`, and its slope is evaluated at the
random estimate. That random slope is exactly what removes the mean-variance coupling. Section 3.5
bootstraps the **linearised identity-scale** statistic `|m*_j| / (lambda_j s*_j)`. That is why c is
scale-invariant (section 3.1). It is also why the claim in section 3.3 is wrong: "the max-t
statistic is the band's exact inversion and the bootstrap calibrates that statistic" holds only
for a fixed slope. Two consequences follow.

- On a Bernoulli-like curve the restudentized identity bootstrap already carries the coupling
  asymmetry (s* falls when m* rises for p > 0.5). Applying its quantile to a band that has had the
  asymmetry removed partly corrects twice. On these draws that shows as a uniform +0.015 shift in c
  (section 2: "almost all a larger c", corr 0.016 with max-t). On heavy-skew curves it is the
  over-coverage risk of section 9.
- The Hall (1992) argument for a symmetric percentile-t (section 3.5) needs the bootstrap
  statistic to mimic the statistic actually used. Here it does not, so the higher-order motivation
  does not apply. Only first-order validity remains, which Rademacher already has.

**Remediation.** On the merits, the coherent construction is the bootstrap-t of the transformed
statistic: `T*_j = |g(psi_hat_j + m*_j) - g(psi_hat_j)| / (lambda_j s*_j |g'(psi_hat_j + m*_j)|)`,
with the boundary declared (a draw with `psi_hat + m*` outside the range is infinite, under the B1
rule). Section 10.3 defers exactly this. It costs the same per draw and needs no new plumbing. c then
depends on `band_scale`, so the "c independent of band_scale" test becomes a test that c differs
from the identity c on the witness data. Do one of the following before the declaration:
(a) adopt it as `"bootstrap_t"`;
(b) carry it as a declared reporting row in the fresh run and correct sections 3.1, 3.3 and 3.5 to
say the shipped c is a first-order calibration whose finite-sample effect is an empirical inflation.
Option (a) is the better statistical choice. No post-hoc number exists for it, so it adds no
selection.

### M2. The boundary refusal fires where the plan says it cannot, and the study harness turns it into a crash

**Evidence.**
- Section 3.4 says that in TMLE and SDR on a binary outcome the case "arises only for an arm
  estimated at exactly 0 or 1". SDR is a one-step estimator with an unclipped pseudo learner
  (`canonical_longitudinal_sdr.py` "LinearRegression (unclipped)"). The library already warns when
  its levels leave the outcome range (`estimator.py:652-683`, `_warn_parameter_space`,
  `ParameterSpaceWarning`, "reported as computed, with no truncation"). The same holds for IPW
  (`iptw.py:1659`, "A Horvitz-Thompson mean is not a substitution estimator") and the baselines.
  No committed artifact records how often band estimands left (0, 1).
- `joint_coverage_rows` raises `AssertionError` when `result.simultaneous is None`
  (`tests/studies/evidence/simultaneous.py`, start of the function body). A refused replicate
  therefore becomes a failed fit. That bears on `failure_bound` and "do not repair a failed fit by
  dropping its row" (`testing-strategy.md`, Targeted reruns). The plan declares none of this.
- The refusal also covers a column at a bound with SE 0. That column is already excluded from c
  (`multiplier.py:398`, `usable`), and its band is the point on either scale. Refusing the whole
  band over it removes the joint statement for every other estimand.

**Remediation.** Before Wave 1, declare how a refused band counts in a study row. Either it is a
failed replicate charged to `failure_bound`, or it is "not covered", which is conservative; pick
one and state it in the declaration. Correct the section 3.4 sentence and list the estimators whose
levels can leave the range. Keep a zero-SE column at a bound as a point band on both scales, outside
c, and refuse only when SE > 0 and the estimate is on or outside the range. Add a 20-replicate smoke
count of out-of-range levels per Wave 2 cell to the audit.

### M3. A registered study with band verdicts is missing from Wave 2

**Evidence.** The list is built from `grep -l simultaneous_band tests/canonical/*/properties.csv`.
`targeting_curves` publishes four band verdict cells under other names: `H_band__correctly_specified`
(simultaneous coverage), `N_band__null` and `U_band__null` (type I error), and `P_band__slope`
(power), with 18,800 replicates in all. They come from `effect_curve()` and `CurveBand.band()`
(`tests/studies/targeting_curves.py:874, 933`; `effect_curves.py:274-330`), whose default the plan
changes to `"bootstrap_t"`. A larger c lowers the power cell. The plan's generalised check
`covered == (estimate <= std_error)` also fails on these rows as committed (267 of 6,000, 254, 244,
and 699 of 800 mismatches), because their columns mean something else. The count is 84 positive
band cells in 34 studies (401,400 replicates), not about 80 in 33.

**Remediation.** Add `targeting_curves` to Wave 2 with its own reading (coverage, type I, power), or
keep `CurveBand` on its shipped kind and say why. Restrict the generalised artifact check to
`*__simultaneous_band` rows. Build the list from the cells that call a band (code audit), not from a
cell-name grep.

### M4. The support registry keys on `multiplier_kind="rademacher"`, and the plan does not touch it

**Evidence.** `_support.py:734` (point key `"multiplier_kind": estimator.multiplier_kind`),
`_support.py:921, 1006` (longitudinal keys), and `_support_rows.py:73, 3195, 4471, 4500` (rows
declared with `("multiplier_kind", "rademacher")`). With the default at `"bootstrap_t"`, a default
fit's key matches no row. The classification of the **whole fit** changes, not only the band's.
After Wave 2 the registered evidence is for bootstrap-t on the logit scale. The retained
`"rademacher"`, `"mammen"`, `"normal"` and `band_scale="identity"` options then have no study
behind them, although `point-treatment-tmle.md:387` says "the registered study measures only the
Rademacher default with 1,000 draws".

**Remediation.** Add `_support.py` and `_support_rows.py` to section 4. Change the row options to
the new default and add `band_scale` to the key. Declare the support status of each retained
option: experimental, with the reason "no registered study after band-finite-sample". Update the
support ledgers and `point-treatment-tmle.md` together.

### M5. The targeted-rerun replay as specified will not hold, and the SDR cell needs its own route

**Evidence.**
- Section 8 requires every non-band row to reproduce its committed `csv_text` **exactly**. The
  committed studies ran on different stacks: `default_bands` on Python 3.13.7 with numpy 2.5.3 and
  pandas 3.0.6; `longitudinal_sdr` on 3.13.18 with numpy 2.5.4 and pandas 3.1.1; the venv now has
  3.13.18, 2.5.4 and 3.1.1. They also ran at older commits. `testing-strategy.md` (Targeted reruns)
  asks for a match to the original runtime and a numerical replay tolerance declared before
  fitting. The precedent tool declares one: `seed_repair.py:30`, `REPLAY_TOLERANCE = 1e-9`, with
  exact agreement only on structural fields. Under an exact rule, last-bit drift sends most studies
  to the fallback, and the 200-500 CPU-h figure assumes they do not fall back.
- The SDR cell changes seed stream and R. That is a design change, so it does not meet the
  "fixed design" condition of a targeted rerun. Section 7.3 step 3 leaves the route open ("the
  study's regenerate (or the targeted band tool ...)").

**Remediation.** Declare the replay tolerance and the structural fields that must match exactly,
copying the `seed_repair.replay_check` split. Declare the runtime each study is replayed on (its
recorded `generated_with.subject`, or a documented difference under `declared_stack`). Say that a
replay miss means the inherited evidence is stale and the study takes a complete rerun. For the SDR
cell, name the route: a re-declared cell whose rows replace the old 2,000 in full, with every other
cell inherited under the targeted record. Show in the manifest that the old rows are not pooled.

### M6. The Wave 2 decision rule and the critical-value claim are not fixed before the runs

**Evidence.**
- Section 9 says a green cell that turns red is diagnosed and "the default does not merge until
  the cell is understood". Section 10.2 calls shipping "an owner decision at that point". Neither
  rule says what result leads to which action. Cells already near the ceiling are
  `long_horizon_categorical_ltmle` 0.960, `longitudinal_repeated_crossfit` 0.960, and
  `targeting_curves` 0.956 to 0.959. A +0.015 c shift together with B1 or M1 can push them past
  0.98.
- The bootstrap-t becomes the library default for every band, but its only reading in the fresh
  run is the verdict-free `fixed_se_band_reporting` row. A bootstrap-t that silently lost its
  restudentization (reading about 0.939) would still pass the band cell at R = 8,000 (CP lower
  about 0.932). Section 7.2 argues the c is "part of the fix" from the predictive, not from a gated
  cell.

**Remediation.** Pre-declare the Wave 2 rule. Any green-to-red flip, or any cell above the 0.98
ceiling, blocks the default flip. The options then ship opt-in (the plan's own "opt-in
alternative"), with each such cell's reading recorded. No re-diagnosis may change the rule. Either
gate the critical value with a paired cell (the coverage gain of the bootstrap-t band over the
logit fixed-SE band at the same scale, 99% lower bound above 0, sized like the gain clause), or
state that the bootstrap-t's benefit is a reporting reading and base its default on first-order
validity plus Wave 2 non-regression.

## MINOR

1. **Cost.** Bootstrap-t overhead is underestimated at 50-100 CPU-h. At the plan's bench
   (10.5 s per c at n = 100,000, k = 11), `longitudinal_repeated_crossfit` alone (n up to 80,000,
   `REPEATS = 3` at `longitudinal_repeated_crossfit.py:80`, 14,400 replicates) is about 100 CPU-h of
   c. Survival-curve bands also have larger k. Keep the step-0 timing, and budget the upper end.
2. **Formulas and edge cases in section 3.5.** Define `mbar*` for cluster rows: centre on
   `(1/G) sum_g M_g C_g`, with the 1/n scale only in m*. State the rule for `s_j = 0` with
   `se_j > 0`, where lambda is infinite. State the k = 1 behaviour: `multiplier.py:390-393` returns z
   for one estimand, which is discontinuous with a bootstrap-t c for k = 2 highly correlated
   columns. Pick one and test it.
3. **Bounds plumbing.** Besides the 19 `make_estimate` sites, estimates are built directly at
   `tmle.py:6490`, `_strata.py:737`, `atmle_result.py:888` and `influence.py:1639`
   (`median_estimates`), and in the longitudinal contrast paths. Discrete-time hazards, a
   probability in (0, 1), are missing from the section 3.4 table. Decision-table row 3 ("a parameter
   the fit knows lies in (a, b)") contradicts the exclusion of continuous outcomes with `q_bounds`.
   Reword it to "a mean or difference of means of a binomial outcome". `_level_range`
   (`estimator.py:612-643`) is the existing per-level range helper; reuse it or explain why not.
4. **Joint rows.** `joint_coverage_rows` writes one `estimate` (statistic) on both the band row and
   the control row. Once the statistic is on the band scale, the control row no longer satisfies
   `covered == (estimate <= 1.96)`. Compute a statistic per row. `test_simultaneous_cell_design.py`
   and `test_band_shortfall_reading.py` read `estimate <= c*` as an identity-scale oracle, so each
   needs a declared rewrite, not only the added pair.
5. **Identity control wiring.** A new cell with role `"control"` would be judged by the existing
   rule `coverage.high < 1 - alpha` (`property_verdicts.py:879-880`). It would pass by accident at
   about 0.93, not by the gain clause. Give it its own role and rule, and name the resampling seed
   stream for `coverage_gain_interval` (`properties.py:430`). Put the two reporting rows under
   `DIAGNOSTIC_ROLE` (`property_verdicts.py:1700`, 872-874).
6. **API, docs and notebook omissions.**
   - API defaults: `estimators/base.py:1531` (`effect_curve`, `kind="rademacher"`,
     `n_replicates=1000`).
   - Summary text that names the kind: `inference/_summaries.py`, `_point_summary.py`,
     `_summary/vocabulary.py`.
   - Technical reference: `point-treatment-tmle.md:387, 428`, `conditional-effects.md`,
     `method-evidence/learned-rule-contrast.md`.
   - User guide: `conditional-effects.md`, `methods-learners.md`, `workflow.md`.
   - Notebooks: `dose-response`, `separable-effects` and `sequential-pricing` also store band
     output.
   - Studies that pin `N_MULTIPLIER` (`canonical_composite_drtmle.py:196`,
     `canonical_multi_arm_mar_drtmle.py:147`): say whether they keep it (fixed design) or move.
   - Manifest description strings that name "2000 rademacher draws" (`canonical_ltmle.py:166`,
     `canonical_ltmle_survival.py:179`, `canonical_ltmle_competing.py:148`,
     `canonical_multi_arm_tmle.py:89`).
7. **Source and claim wording.** Borgan and Liestøl (1990) compare log-minus-log and arcsine-root
   transforms; they are evidence for arcsine, which lost here, not for the logit. Cite them as
   background only. `atanh` of a risk difference addresses the range, not the arm-level
   mean-variance coupling: Var(d_hat) depends on p1 and p0, not on d, so at d = 0 with p1 = p0 = 0.9
   it does nothing. Present its gain as empirical, 8 replicates, and say that the MOVER rejection
   rests on the rectangle argument; the plumbing cost is secondary.
8. **Isotonic and narrowed bands.** Name `_project_bands` (`estimator.py:3626-3664`; invariant at
   `architecture-invariants.md` "The isotonic projection ... moves ... the curve band limits"). The
   projection of logit-scale limits keeps the Westling Theorem 1(iv) property. Re-run the M10 and
   M13 mutations. A refused engine band makes `_narrow_bands` (`study.py:2937-2939`) return None even
   when the narrowed family excludes the offending estimate. State that this is intended.
9. **Runtime of the default.** Every default point and longitudinal fit pays the bootstrap-t
   (`simultaneous=True`): 2.2 s at n = 32,000 and 10.5 s at n = 100,000, times repeats. Measure the
   effect on the fast suite and the notebook gate, and put the numbers on the inference page.

## NIT

1. Section 3.2: at psi = 0.9, c = 2.69, the logit band's upper limit falls below the identity
   pointwise upper limit once se > **0.0267**, not 0.023.
2. The existing out-of-range level refusals use `RefusalReason.INVALID_DECLARATION`
   (`estimator.py:586-601`). The plan uses `INFERENCE_GAP`. Pick one deliberately.
3. `_seed(family, label, replicate)` takes three labels (`longitudinal_sdr_properties.py:752`).
   Spell the fresh stream as it will be passed, for example label
   `"six_regimens/band-finite-sample"`, so the declaration and code agree.
4. The family pass at R = 8,000 is 0.9503, just over 0.95. State the sensitivity: centre 0.9375
   gives 0.906, so the owner sees how much the selection allowance carries.
5. Section 4 lists `collaborative.py` 1649. Note that the refusal there compares against the
   literal defaults (`n_multiplier != 2000`, `multiplier_kind != "rademacher"`) and must also cover
   `band_scale`.

---

## Rev 2 re-review (plan commit 8c3ad61, 2026-11-11)

Scope: rev 2 of `band-finite-sample-plan.md` (change log in section 13), the source read
`band-finite-sample-sources.md`, and the owner's decision: the corrected band becomes the default,
delivered in two PRs. Probes re-ran `plan/r2/an.py` on the 2,000 refits and recomputed the
selected coverage and the sizing from `diag/`. Nothing was written to either repository.

Verdict: **ready for PR 1 once the two MAJOR findings below have a written rule.** Rev 2's
method change is statistically sound and its numbers reproduce. Every rev-1 BLOCKER and MAJOR is
resolved or reduced to a narrower point. The open issues sit in the PR 1 / PR 2 split.

Counts: 0 BLOCKER, 2 MAJOR, 5 MINOR, 4 NIT.

### Rev-1 findings: status

| rev-1 finding | status | evidence |
| --- | --- | --- |
| B1 bootstrap-t breaks on sparse curves | **resolved.** The bootstrap-t is dropped, and a fixed-SE multiplier keeps every unit in every draw with a fixed SE | probe, library `multiplier_critical_value`, 10,000 draws, n = 2,000: fixed-SE Mammen c against Rademacher c is 2.576 / 2.558 (1 carrier), 2.570 / 2.536 (2), 2.647 / 2.553 (3), 2.626 / 2.565 (5), 2.617 / 2.597 (10), 2.641 / 2.621 (40). All finite, within 0.1. The section 6 witness (within 0.2 at 3 carriers) is reachable and can fail on the restudentized mutant |
| M1 calibrated statistic is not the inverted one | **resolved.** c is now the max-t quantile of a fixed-SE linear statistic, and the band is B(c) in transformed coordinates (MOPM Lemma 1 for smooth h, read first-hand). Per-column invariance is exact for the two-point kinds | `an.py` reproduces the transformed bootstrap-t: c 2.638 (empirical) and 2.628 (Mammen), coverage 0.9315 and 0.9295, paired 0/15 and 0/19 against Rademacher 10k. Declining it is supported on the draws, and the 30-candidate optimism replay covers that choice |
| M2 out-of-range estimates and the refused band in the harness | **resolved**, apart from a schema detail (rev-2 MINOR 1) | 3.4 corrected (SDR, IPW, baselines); a zero-SE column at a bound is a point band; a refused band counts as not covered; smoke counts before Wave 2 |
| M3 `targeting_curves` | **resolved** by keeping `CurveBand` and `effect_curve()` on Rademacher 1,000. `effect_curves.py:279-280` already passes `kind` explicitly, so a flip of a library default cannot reach it (rev-2 NIT 1) | 80 cells in 33 studies after excluding 4 cells; matches my count of 84 in 34 |
| M4 support keyed on `multiplier_kind` | **design resolved.** The new mapping it needs is MAJOR R2-2 | `_support.py:734, 921, 1006`; `band_support` at `_support.py:1352` already takes a `kind`, so `band_options` fits the existing seam |
| M5 replay tolerance; SDR route | **resolved** | 1e-9 with exact structural fields, as `seed_repair.replay_check`; stack recorded or noted under `declared_stack`; a miss sends the study to a complete rerun; the SDR rows replace the old 2,000 and are not pooled |
| M6 Wave 2 rule; critical-value gate | **resolved** for the rule. Leaving the critical value ungated is acceptable as declared: Mammen and Rademacher tie, 2 replicates each way, and the default rests on first-order theory plus Wave 2 non-regression. Rev 2 makes no gain claim for it. The fallback branch has an evidence problem (MAJOR R2-1) | section 8 table |
| rev-1 MINOR 1-9, NIT 1-5 | addressed or declined with a reason. The `INFERENCE_GAP` reason is acceptable as argued | section 13 |

### Rev-2 numbers reproduce

| claim | recomputed |
| --- | --- |
| chosen band (logit means, `atanh` contrasts, Mammen 20k from the diagnosis `c_mam`) | 0.9390; identity band at the same c 0.9295; paired 21 gained, 2 lost |
| Rademacher 10k column, bootstrap-t columns (`an.py`) | 0.9285 / 0.9390; linear empirical 0.9325 / 0.9420; transformed rows as above; estimates equal the diagnosis to 0.0 |
| predictive band pass, centre 0.938, SD 0.0068 | 12,000: 0.947; 12,800: 0.951; **13,200: 0.953**; 8,000: 0.917; centre 0.936: 0.919; centre 0.939: 0.965 |
| gain clause at 13,200 (normal approximation to the paired interval) | 0.9965 with the floor at 1e-4 (plan: 0.998). See MINOR 2 for the floor |
| levels range on the draws | 0.353 to 0.792 (plan 0.358 to 0.792); no level or contrast outside its range |

Statistical soundness of the method. The logit and range-logit Wald bands are first-order valid by
the delta method and are B(c) in transformed coordinates. A fixed-SE multiplier critical value for
a maximum over a fixed k = 11 is covered by CCK 2013 Thm 3.2 (approximate means) and CCK 2017
Cor 4.2. Choosing Mammen over Rademacher is a default between first-order-equivalent kinds, so no
claim is blocked. The fresh run tests the finite-sample claim with a gated scale control that a
null transform fails. Section 2's account of the residual is honest: the curves do not carry the
node-regression variance, so no curve-based calibrator, bootstrap-t included, can recover it.

### MAJOR

#### R2-1. In both the PR 1 interim and a blocked PR 2, the shipped default band loses the cell that measured it

**Evidence.**
- PR 1 replaces the 2,000 rows of `six_regimens__simultaneous_band` in full with rows on explicit
  non-default options (logit, Mammen, 10,000), while `band_scale="identity"` and Rademacher stay
  the defaults. Between PR 1 and PR 2, the shipped SDR default band (identity, Rademacher, 2,000)
  is measured only by the verdict-free `shipped_band_reporting` row. Rev 2 does not say what
  support row `G23.in_sample` then gives the default band. Today it rests on a red shortfall cell
  (`_support_rows.py` 2479-2527).
- Section 8's blocked branch reads: "PR 2 ships the regenerated readings with the defaults
  unchanged". The regenerated band rows would measure Mammen, logit and 10,000 draws in about 80
  cells, while the shipped default stays Rademacher on the identity scale. Every band row in the
  33 studies would then describe an opt-in option, and the shipped default would lose all of its
  band evidence. The rows that keep `band_options = ("rademacher", "identity")` would license a
  band no committed row measures.

**Remediation.**
- **PR 1:** state that the SDR default band is labelled experimental, with the shipped-band
  reporting row's coverage as the shortfall sentence. That is the same disposition as now, read
  from fresh draws.
- **Blocked branch:** keep each study's committed band rows byte-identical. Publish the regenerated
  readings as a separate diagnostic family (`DIAGNOSTIC_PROPERTIES`, no verdict) or as a sidecar
  under the targeted record. Then the shipped default keeps its evidence and the option's
  readings are still on record. Write this into the section 8 table before Wave 2.

#### R2-2. PR 2's support move has no mapping for most band-licensing rows

**Evidence.** Section 4.2 says each row's `band_options` moves to `("mammen", "logit")` "when its
Wave 2 cell passes". A probe of `POINT_ROWS + LONGITUDINAL_ROWS` finds 65 rows that license `band`.
**50 of them list no band cell** among their `cells`. Examples:
- `G03`: evidence `weighted-ltmle`, cells `("interval_calibration",)`;
- `G12`: `canonical-ltmle-survival-crossfit`, `("interval_calibration",)`;
- `G14.survival`: `point-treatment-survival`, `("survival_t5", "rmst_5")`;
- `G23.in_sample`: `longitudinal-sdr`, `("static",)`.

`_support_rows.py:407-412` shows one inherited route: the point rows add `band` through
`default-simultaneous-bands`. For most rows, "its Wave 2 cell" is therefore undefined. Each such row
would either keep licensing the new default band with no measuring cell, or turn experimental for
an unstated reason.

**Remediation.** In PR 1, add an explicit table from each band-licensing row to the band cells that
license its `band` kind; it can be generated from `_support_rows.py` and checked by a fast test. A
row whose band is licensed by inheritance names the inherited cell, for example the
`default-simultaneous-bands` shape. A row with no band cell behind it stops licensing `band`. The
PR 2 rule then reads mechanically: a row moves when every mapped cell passes under the Wave 2
rule, and a row with no mapped cell keeps no band licence.

### MINOR

1. **The `refused` flag is a schema change for every study.** Property rows share one fixed schema,
   `REPLICATE_COLUMNS` (`tests/studies/evidence/properties.py:35-48`), which ten unit-test modules
   import. `method-benchmarking.md` lists "the published schema" as result-determining. A
   `refused` column on band rows (sections 4.1, 6, 7) would therefore stale every study. Carry the
   count without a schema change: a `DIAGNOSTIC_ROLE` cell `six_regimens__refused_band` whose
   `covered` is the refusal indicator, or a sidecar in the run record.
2. **The gain floor moved from 0.002 (rev 1) to 1e-4, and the floor is what holds R at 13,200.**
   With the floor at 0.002 the clause passes with about 0.976 at 13,200 (normal approximation),
   so the family is about 0.93 and the rule would ask for a larger R. Since 1e-4 x 13,200 is about
   1.3 replicates, the clause is effectively "the lower bound is positive". That still fails a null
   transform exactly, which is the control's job, so this loosens no registered gate. Say so in the
   declaration: the clause is a null-transform detector, the floor is "> 0" in practice, and it was
   set before the run.
3. **The Mammen moment test as worded cannot pass.** "Mean 0, variance 1, third moment 1 to 1e-9
   over 10^7 draws": the sample mean of 10^7 draws has Monte Carlo SD of about 3e-4. Test the exact
   moments implied by the integer threshold, `round(p * 2**32) / 2**32` in place of p, to 1e-9.
   Test the sample moments to a Monte Carlo tolerance, about 5 SE. Update the Mammen pins that the
   new stream moves in `tests/unit/test_inference.py`, `test_support_key.py` and
   `_longitudinal_repeats_support.py`, which all reference `mammen`.
4. **Wording of the Mammen preference (3.5).** CCKK 2022 Thm 2.2 puts Rademacher and Mammen on one
   bound and does not need the unit third moment. Deng and Zhang's Thm 2 versus Thm 3 distinction is
   for an unstudentized one-sided maximum. Their ranking evidence is a simulation on gamma data. So
   "better-founded" rests on DZ's simulations plus X39's heavy-tail reading, not on a theorem. Say
   that in one sentence. The choice still stands as a default between equivalent kinds.
5. **PR 1 also changes fit classification for non-default kinds.** Moving `multiplier_kind` out of
   the fit key makes a fit with `kind="normal"` or `"mammen"` supported for its pointwise intervals
   where today it is unclassified. That is correct, because pointwise inference does not read the
   multiplier, but it is a support change. List it in PR 1's ledger and support-disposition updates
   and in the test of section 6.

### NIT

1. Section 4.2 flips the defaults "in `inference/multiplier.py`". State that
   `multiplier_critical_value`'s own default either stays or flips, and confirm that every caller
   passes `kind` explicitly (`effect_curves.py:309-316` does), so `targeting_curves` stays
   byte-identical as 4.3 promises.
2. Section 3.4: on the 2,000 draws the contrasts range from -0.148 to 0.360, not -0.04 to 0.36.
   The levels' minimum is 0.353.
3. The decision rule's "previously green band cell" should be read from the committed
   `properties.csv` `passed` column at the baseline commit. Name that commit in the Wave 2 record.
4. `_level_range` returns (0, 1) for the binomial branch only. The (-1, 1) bound of differences
   comes from the target declaration. Say so, so nobody calls `_level_range` for a contrast.
