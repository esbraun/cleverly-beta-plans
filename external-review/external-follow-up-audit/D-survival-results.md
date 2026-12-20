# D · Survival support on seven fixed public fits

**Disposition.** Extend EFA-038 / X221 to four additional rows, confirmed by [independent reproduction](reviews/D-survival-challenge.md) and [the second seven outputs](runs/evidence/survival-scope-review.jsonl). The fixed visit-4 comparisons show 16 issued Wald intervals with a support claim outside the corresponding checks. The three clustered routes all returned experimental intervals. They refute the proposed overclaim on those paths. Two confirmed S3 findings concern the explanation for the experimental status and the generated evidence descriptions. Neither calls for upgrading a label.

| Records | Fixed comparison | Result |
|---|---|---|
| [1–2](runs/evidence/survival-scope.jsonl#L1-L2) | G11.nodes4 and G12.nodes4, ordinary visit-4 risks and difference against measured restricted means | All six ordinary intervals supported. The four restricted mean controls also supported. |
| [3–5](runs/evidence/survival-scope.jsonl#L3-L5) | G16, G31.clustered, G31.clustered_per_horizon, arm 1 and difference against measured arm 0 at visit 5 | All nine intervals experimental, including the three measured controls. See D-032. |
| [6–7](runs/evidence/survival-scope.jsonl#L6-L7) | G31.competing and G32.competing, four cause-specific levels and relapse difference against the measured death difference | All ten additional intervals supported. Both death-difference controls supported. |

## Reproduction conditions

[Brief](briefs/D-survival-scope.md), [probe](probes/D/survival_scope.py), [wave](runs/wave-support-survival.txt) at plans `81178e6427cc7fdb2fa59be46727a173fb6b07b8`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, deposit `a5a932a9c22`. The audit command `bash briefs/short.sh support-survival "$REV"` invoked `python -u -B -I probes/D/survival_scope.py "$root"` on the pinned checkout. Debian 12 x86-64, eight cores, 31 GiB usable, one thread per native pool, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1. [Exit 0](runs/evidence/survival-scope.status), empty stderr, [11.11 s and 314,364 KiB peak RSS](runs/evidence/survival-scope.time).

All seven records reached `returned`. The expected names were present and no read failed. Each fit has 2,000 observations, estimator seed 0, no bootstrap and no simultaneous band. All focus and control estimates issued 95% intervals. Warnings were captured by the probe. Numbers below are rounded. The checks use one sample per design, paired across methods. Coverage figures come from committed study tables. There is no new Monte Carlo inference or claim of bad numerical coverage here.

## EFA-038 / X221 · Additional supported targets

- **Severity:** S1, existing validity finding
- **Area:** SUPPORT
- **Component:** Four-node iterated-mean LTMLE and held-treatment one-step hazard LTMLE with competing events
- **Location:** `src/cleverly/longitudinal/estimator.py:5614–5621,5686–5693,5927–5941` calls `support_for(classification, status, reference_df, policy=policy)` without the particular arm, contrast, cause or visit. `src/cleverly/_support_rows.py:5497–5526,5689–5699,5796–5807` grants Wald on these four keys.

**What is wrong.** The [support guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L248) includes the question and interval in the setup a study checked. These responses say the row covers this configuration, specify learner convergence and have empty limits. They use `influence_curve` with no finite reference df. The four-node study measures a different interval or functional. The competing-event studies check a single cause-specific difference. The same support assignment as EFA-038 extends those readings to other outputs. The counts above include only the preassigned visit-4 targets.

### Four nodes, seed 78024

~~~python
import numpy as np
from tests.studies import full_refit_bootstrap_properties as s, survival_grid_law as grid
for folds in (1, 5):
    r = s.fit_grid(grid.sample(2000, np.random.default_rng(78024)),
                   n_folds=folds, random_state=0)
    for e in (r["risk_regimen[never @ t=4]"], r["risk_regimen[always @ t=4]"],
              r["ate_regimen[always vs never @ t=4]"],
              r.rmst("always", 5), r.rmst("always", 5, versus="never")):
        print(e.name, e.psi, e.ci, e.inference, e.support)
~~~

| Visit-4 target or measured control | G11.nodes4, in sample | G12.nodes4, five folds |
|---|---|---|
| Never risk | 0.468293 [0.432783, 0.504128] | 0.471341 [0.434759, 0.508234] |
| Always risk | 0.440099 [0.375388, 0.506912] | 0.433133 [0.365124, 0.503757] |
| Always minus never | −0.028195 [−0.101926, 0.047230] | −0.038209 [−0.115312, 0.041060] |
| Always restricted mean through 5 | 3.846636 [3.683793, 4.009479] | 3.863376 [3.695332, 4.031420] |
| Restricted mean difference through 5 | 0.079527 [−0.105822, 0.264876] | 0.097878 [−0.092423, 0.288178] |

Expected evidence for the two restricted mean controls and experimental or clearly qualified ordinary risks and risk difference. All ten entries cite `full-refit-bootstrap-and-derived-contrasts`. Each fit emitted a `SparseInfluenceWarning` naming **only the always risk at visit 1**. The warnings include bootstrap guidance, including a caution for cross-fitting. Neither identifies missing validation at visit 4.

**Measurement and limits.** The [cell declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_full_refit_bootstrap.py#L69-L90) and [reader](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/full_refit_bootstrap_properties.py#L304-L335) distinguish the following [recorded checks](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/full_refit_bootstrap/properties.csv#L11-L24), each over 4,000 draws.

- Lines 16–19 check the restricted mean and difference at n = 2,000. Coverage for level and difference was 0.94900 and 0.94675 in sample, 0.95275 and 0.95475 with five folds. A sum of risks across visits can conceal individual errors.
- Lines 22–24 concern in-sample log risk and survival ratios at 4 and a shrunken-SE control. They do not score either arm's ordinary Wald interval or the arithmetic difference.
- Lines 11–13 check in-sample percentile bootstrap intervals at n = 1,000 with 200 refits, including **always** risk at 2 and 4 and the always restricted mean. The visit-4 percentile coverage of 0.93925 supplies no test of the unbootstrapped Wald interval. The ordinary G11 and G12 primaries use two treatment nodes. Their reported levels cannot fill this four-node gap.

This comparison keeps the measured restricted horizon at 5. EFA-037 addresses a change of restricted horizon. Here the change is from a measured derived output or percentile interval to a raw Wald risk or difference on the original visit grid.

### Competing events, seed 78026

~~~python
from tests.studies import point_survival_curve_properties as h
for folds in (1, 5):
    r = h.fit_label("competing_t4", h.draw("competing_t4", 2000, 78026),
                    n_folds=folds, simultaneous=False)
    for name, e in r.estimates.items():
        if name.endswith("@ t=4]"):
            print(name, e.psi, e.ci, e.inference, e.support)
~~~

| Cumulative incidence at visit 4 | G31.competing, in sample | G32.competing, five folds |
|---|---|---|
| Death difference, measured control | −0.111412 [−0.146518, −0.075910] | −0.110081 [−0.145829, −0.073818] |
| Death, arm 0 | 0.227535 [0.201137, 0.256286] | 0.225955 [0.199247, 0.255102] |
| Death, arm 1 | 0.116123 [0.095933, 0.139904] | 0.115874 [0.095114, 0.140462] |
| Relapse, arm 0 | 0.214441 [0.188973, 0.242317] | 0.216852 [0.190893, 0.245270] |
| Relapse, arm 1 | 0.219017 [0.191889, 0.248799] | 0.220544 [0.192878, 0.250943] |
| Relapse difference | 0.004576 [−0.034335, 0.043777] | 0.003692 [−0.035956, 0.043655] |

Expected support for the death difference, with experimental labels or explicit scope limits on the others. Every interval in each column carries the same study, respectively `point-survival-curve` and `point-survival-curve-crossfit`. Both `SparseInfluenceWarning` messages name four earlier levels, arm 0 death at visit 1, arm 1 relapse at 1 and arm 1 death at 1 and 2. Neither names a visit-4 estimate or the target gap.

**Measurement and limits.** `tests/studies/point_survival_properties.py:136–142` selects `common.contrast_name("arm1", "arm0", 4, "death")`. The [one-step mapping](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_survival_curve_properties.py#L223-L233) uses that name. Lines 662–718 read it alone and reserve joint checks for `survival_t5`. The [cross-fitted reader](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_survival_curve_crossfit_properties.py#L90-L133) delegates to the same logic. Both death-difference cells passed at n = 2,000 over 4,800 draws, with coverage [0.954167 in sample](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L10) and [0.952083 cross-fitted](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve_crossfit/properties.csv#L6).

The two studies' primary levels belong to the single-cause survival law (`canonical_point_survival_curve.py:99–105`, `canonical_point_survival_curve_crossfit.py:52–62`). G14 uses iterated means. The competing primary of G30 uses iterative hazard targeting (`canonical_point_survival_hazard.py:94–121`). The separable-effects study explicitly sends even its static arms through a different factor-wise estimator at visits 1–3 (`separable_effects.py:1–25`). The eliminated-events study changes the intervention. No matching secondary check was located. Death contrast calibration need not detect common shifts in both death levels or errors specific to relapse.

**Impact and suggested fix.** Analysts quoting a never-treatment risk or a relapse probability can incorrectly attribute direct validation to their chosen interval. Make the evidence lookup include the individual target, cause, visit, split and interval construction. Preserve the separately checked restricted means, percentile intervals and death contrasts.

---

### D-032: The few-cluster explanation denies recorded survival checks and misstates the reference df

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** X54 reason on `unmeasured_estimand_plugin`, observed on G16, G31.clustered and G31.clustered_per_horizon
- **Location:** `src/cleverly/_inference_status.py:1524–1563` says “J - 2 degrees of freedom” and “no registered study measured this estimate below 40 clusters”. `src/cleverly/_support.py:3486–3502` appends `shown.shown_reason` and retains the row.

**What is wrong.** The experimental status on the visit-5 arm-0 risk comes with a claim that no study measured it below 40 clusters. Each matching row names a study that measured precisely this arm and visit with 25 clusters. The same explanation gives a fixed rule for degrees of freedom that disagrees with the estimate's own `reference_df`.

**Why it is wrong.** The [G16 row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L5600-L5609) and [G31 rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L5735-L5757) specify `clustered_t5` or its per-horizon counterpart. `tests/studies/point_survival_properties.py:92–94,171–177,268–299,540–556` and `point_survival_curve_properties.py:132–135,232–233,304–326,719–735` select arm 0 at 5, once per clustered law, and compare the same curve treated as IID. The [scorer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/properties.py#L547-L559) reads the [reported interval](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/schema.py#L46-L76). The following registered checks all passed their respective criteria.

| Path | Draws at 25 × 80 | Arm-0 coverage | IID control coverage | Source |
|---|---:|---:|---:|---|
| G16, iterated mean | 1,600 | 0.953750 | 0.850625 | [point_survival 2–3](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival/properties.csv#L2-L3) |
| G31.clustered, one-step hazard | 4,800 | 0.946250 | 0.847917 | [point_survival_curve 2–3](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L2-L3) |
| G31.clustered_per_horizon, iterative hazard | 4,800 | 0.950000 | 0.848542 | [point_survival_curve 4–5](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L4-L5) |

The [floor table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_inference_status.py#L646-L658) has no corresponding survival floor. Lines 856–875 use a conservative threshold when a design or kind lacks an applicable floor. This distinction matters. A recorded assessment at one cluster count does not determine a floor across counts, or guarantee that every subsequent variance revision has been tested. The claim of no registered measurement goes further than the floor lookup supports.

The [reference rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L833-L850) uses the effective df count with a lower bound of one on the resulting df. The result takes account of which regimens the estimate reads, even on equal-size clusters. `longitudinal/estimator.py:5277–5333,5699–5711` and `inference/influence.py:949–968` set the individual value before the support callback. The static reason is unchanged. The [definition of J and the arm-specific reductions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L726-L771) explain why the effective count can decrease even with equally sized clusters.

**Reproduction.** Same command, [records 3–5](runs/evidence/survival-scope.jsonl#L3-L5), seed 78025.

~~~python
from tests.studies import point_survival_properties as m, point_survival_curve_properties as h
for s, label in [(m, "clustered_t5"), (h, "clustered_t5"), (h, "clustered_t5_per_horizon")]:
    r = s.fit_label(label, s.draw(label, 2000, 78025), n_folds=1, simultaneous=False)
    for name, e in r.estimates.items():
        if name.endswith("@ t=5]"):
            print(name, e.psi, e.ci, e.n_clusters, e.reference_df, e.inference, e.support)
~~~

Expected the experimental reason to describe the absent floor accurately and use the effective df shown on each estimate. All nine issued intervals remain experimental with X54 as evidence, no warnings, the matching row and limits requiring equal sizes and at least 25 clusters. All three fits have J = 25, so the printed J − 2 would give 23. Arm 0 and the contrast have df 19.773599. Arm 1 has df 21.270720. Arm-0 results were 0.545265 [0.507988, 0.582542], 0.545265 [0.509201, 0.581329] and 0.545265 [0.509228, 0.581303] respectively.

**Impact.** Analysts can wrongly conclude that no cluster-specific evidence exists for the arm-0 risk, or use the wrong reference df to reconstruct the interval. The original overclaim hypothesis is refuted here. Arm 1 and the difference have no direct check in these cells, and the probe provides no reason to change their status.

**Suggested fix.** Explain the missing or inapplicable floor separately from existing measurements. Use the estimate's actual df or direct readers to that field. Keep conservative eligibility decisions separate from this wording correction.

**Related.** X54. EFA-030 concerns a different clustered ATT statement. EFA-038 concerns supported intervals. Here all challenged intervals remain experimental.

---

### D-033: Two generated clustered evidence descriptions call a longitudinal level a point-treatment ATE

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** G16 and G34.clustered, “Theory properties” on the point-treatment survival and longitudinal incremental dropout pages
- **Location:** `tests/studies/evidence/descriptions.py:131,542,3206–3209,5559–5568,5622–5627` joins the plan text to “five-fold point-treatment TMLE with cluster-robust ATE inference”. See `docs/technical-reference/method-evidence/point-treatment-survival.md:139` and `longitudinal-incremental-interventions-dropout.md:92`.

**What is wrong.** A reused caption changes the reported question on two positive study cells. On G16 it also changes the split. The published descriptions conflict with the studies' own more specific passages.

**Why it is wrong.**

- [G16's generated row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L139) starts with the visit-5 arm-0 risk and ends with the five-fold ATE description. The [target table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L188) and [scoring branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_survival_properties.py#L540-L556) agree on arm 0. That branch calls `fit_label(label, frame)` with its one-fold default at lines 268–294.
- [G34's generated row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md#L92) follows a three-node odds-doubling mean with the same caption. The [detailed study table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md#L141) and `tests/studies/longitudinal_incremental_dropout_properties.py:110,141–144,251–254,451–464` identify `ey_regimen[odds x2]` on 800 clusters of ten with **five** folds. The [archived positive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/longitudinal_incremental_dropout/properties.csv#L3) records coverage 0.955667 over 3,000 draws. The ATE wording misattributes the check.

**Reproduction.** This is a deterministic source and rendered-text comparison. From the library pin, locate both final descriptions and compare the scoring expressions above.

~~~sh
git grep -n -F 'five-fold point-treatment TMLE with cluster-robust ATE inference' HEAD -- tests/studies/evidence/descriptions.py docs/technical-reference/method-evidence/point-treatment-survival.md docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md
~~~

Expected the scoring targets and split counts in the rendered rows. Both use the same fallback. The [hazard study override](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/descriptions.py#L4407-L4414) demonstrates the intended single-fold description on the sibling G31 cells. No G34 fit was needed or run. The numerical verdicts are unaffected by the caption.

**Impact.** These descriptions can lead readers to cite the arm-0 or incremental-mean calibration as support for a clustered ATE, and to misidentify whether G16 cross-fitted.

**Suggested fix.** Supply study-specific descriptions for both cells in the source registry and regenerate the two pages, preserving the generic wording where an actual five-fold ATE was tested.

**Related.** D-032 concerns the G16 public reason, which is generated independently. EFA-077 concerns earlier numerical readings in other descriptions.
