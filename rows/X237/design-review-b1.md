# X237 Part B design review: `in-sample-design-width-longitudinal`

Reviewed at cleverly-tmle `edfb4590`, 2026-12-23, before the run. No repo file was edited.

**Verdict: queue after fixes.** 1 blocker, 3 should-fix, 6 nits. The blocker makes `names_width/hazard_held_quarter` red in
practically every run. The laws, truths, calibration cells and sizes are sound.

## Pass probabilities

From the committed pilot (4,000 draws a design). *Calibration* is each cell's own predictive chance: its pilot ratio with that ratio's own error,
nothing borrowed from other cells. *Labels* is the chance of `inside_limit`, or of `names_width` and `early_horizon` for the last eleven rows. *Smallest
size* is the fewest rows, people or clusters, and four times the fewest effective events, at the last visit and on the smaller plan, in one draw.
The ratios of `rare_hazard_wide` and `uneven_wide` are the .88 and .90 that the brief gives, taken as if from 4,000 draws; the committed CSV holds their old designs.
"About 1" for a control rests on more than its 4,000 pilot fits, which alone leave a chance of only .58 of no lost fit in 8,000. In my draws the largest logit of `ltmle_fifth`,
`ltmle_three_fifth` and `hazard_each_quarter` was 12 to 17, far from the refusal at 29.9. The other controls were not probed.
Bias passes with probability above .999 in every calibration cell. The largest pilot bias at the limit is .037 SD.

| gated design | SE ratio | calibration | labels | `label_supported` | control power | smallest size |
| --- | --- | --- | --- | --- | --- | --- |
| `ltmle_4k` | 1.003 | >.999 | >.999 |  | n/a | rows: 1014, events: 1664 |
| `ltmle_16k` | 0.987 | >.999 | >.999 |  | n/a | rows: 4016, events: 6580 |
| `confounded_4k` | 0.994 | >.999 | >.999 |  | n/a | rows: 1001, events: 1304 |
| `confounded_16k` | 0.992 | >.999 | >.999 |  | n/a | rows: 1980, events: 2328 |
| `censored_4k` | 0.967 | .982 | >.999 | >.999 | n/a | rows: 800, events: 1100 |
| `bounded_4k` | 1.006 | >.999 | >.999 |  | n/a | rows: 1001 |
| `sdr_4k` | 0.983 | >.999 | >.999 |  | n/a | rows: 1001, events: 1304 |
| `sdr_16k` | 0.998 | >.999 | >.999 |  | n/a | rows: 1980, events: 2328 |
| `ipsi_2k` | 0.989 | >.999 | >.999 |  | n/a | rows: 2000, events: 3840 |
| `policies_2k` | 0.984 | >.999 | >.999 |  | n/a | rows: 2000, events: 3840 |
| `means_held_4k` | 0.998 | >.999 | >.999 | >.999 | n/a | rows: 627, events: 536 |
| `means_each_8k` | 0.995 | >.999 | >.999 |  | n/a | rows: 442, events: 352 |
| `hazard_held_2k` | 0.983 | >.999 | >.999 |  | n/a | rows: 693, events: 500 |
| `one_step_held_2k` | 0.977 | .998 | >.999 |  | n/a | rows: 693, events: 500 |
| `hazard_each_4k` | 0.989 | >.999 | .999 | .999 | n/a | rows: 1978, events: 1772 |
| `continuation_8k` | 0.997 | >.999 | >.999 | >.999 | n/a | rows: 3864, events: 3424 |
| `pooled_2k` | 0.982 | >.999 | >.999 |  | n/a | persons: 1535, events: 4660 |
| `weighted_5k` | 0.993 | >.999 | >.999 |  | n/a | rows: 992, events: 1518 |
| `by_row_100` | 0.980 | .999 | .998 |  | n/a | clusters: 93, rows: 970, events: 1568 |
| `whole_1900` | 0.994 | >.999 | >.999 |  | n/a | clusters: 466, rows: 2330, events: 3956 |
| `msm_4k` | 0.981 | .999 | >.999 |  | n/a | rows: 943, events: 1664 |
| `gcomp_2k` | 0.983 | >.999 | >.999 |  | n/a | rows: 484, events: 804 |
| `gformula_2k` | 0.985 | >.999 | >.999 |  | n/a | rows: 2000, events: 3840 |
| `narrow_2k` | 1.006 | >.999 | >.999 |  | n/a | rows: 470, events: 808 |
| `rare_hazard_10k` | 1.008 | >.999 | >.999 |  | n/a | rows: 7887, events: 404 |
| `uneven_8k` | 0.981 | >.999 | >.999 |  | n/a | rows: 2047, events: 468 |
| `products_8k` | 1.005 | >.999 | >.999 |  | n/a | rows: 8000, events: 15680, level_rows: 1968 |
| `shift_2k` | 0.999 | >.999 | >.999 |  | n/a | rows: 2000, events: 3872 |
| `competing_4k` | 0.996 | >.999 | >.999 |  | n/a | rows: 1223, events: 752 |
| `closing_240` | 0.976 | .998 | >.999 |  | n/a | clusters: 111, rows: 1204, events: 1920 |
| `steep_2k` | 0.982 | >.999 | >.999 |  | n/a | rows: 484, events: 864 |
| `stratum_16k` | 0.984 | >.999 | >.999 |  | n/a | rows: 2574, events: 581 |
| `early_node_9k` | 0.988 | >.999 | >.999 |  | n/a | rows: 2178, events: 376 |
| `gformula_marker_8k` | 0.996 | >.999 | >.999 |  | n/a | rows: 8000, events: 15440 |
| `ltmle_fifth` | 0.849 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | rows: 501, events: 844 |
| `ltmle_three_fifth` | 0.819 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | rows: 472, events: 716 |
| `ltmle_audit` | 0.572 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | rows: 494 |
| `sdr_fifth` | 0.869 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | rows: 501, events: 844 |
| `hazard_each_quarter` | 0.795 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | rows: 489, events: 456 |
| `hazard_held_quarter` | 0.850 | n/a | < .001 |  | >.999 | rows: 380, events: 268 |
| `whole_200` | 0.862 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | clusters: 44, rows: 880, events: 1568 |
| `closing_200` | 0.862 | n/a | about 1 (no lost fit in 4,000) |  | >.999 | clusters: 93, rows: 1007, events: 1468 |
| `rare_hazard_wide` | 0.880 | n/a | open: pilot running |  | >.999 | rows: 2771, events: 120 |
| `uneven_wide` | 0.900 | n/a | open: pilot running |  | .995 | rows: 1980, events: 412 |
| `early_horizon_4k` | 0.992 | n/a | about 1 (no lost fit in 4,000) |  | n/a | rows: 620, events: 524 |

The primary passes with probability .997 (coverage .93, bias .1 SD).

**All gated cells together**

| reading | probability |
| --- | --- |
| as declared | **below .001**, from `names_width/hazard_held_quarter` alone (B1) |
| the design test's own rule (cells pooled), with the ratios .88 and .90 | .987, but it leaves out `names_width` and `early_horizon` |
| each cell's own reading, sum of misses, same exclusion | about .96 |

So the .90 target holds once B1 is fixed and the new pilot confirms the two controls. A normal approximation is fair here: excess kurtosis of the
pilot errors is between -.21 and .17, and the bootstrap error of every ratio is within about 9% of `ratio / sqrt(2R)`.

| true ratio of a 4,000-draw pilot | .88 | .90 | .91 | .92 | .93 |
| --- | --- | --- | --- | --- | --- |
| chance that the control passes | 1.000 | .995 | .958 | .814 | .533 |

A control whose new pilot reads above about .91 should be widened again. The probes of `uneven_wide` were at 7,000 people (.909) and 9,000 (.925), 200 draws each, not at the
declared 8,000, so its .90 rests on the scaling with size until the pilot ends.

## Blocker

**B1. One lost fit turns a `names_width` cell red, and `hazard_held_quarter` loses about 20.** *Changes the declaration.*

- `EVERY_DRAW = .9993` at 8,000 replications allows no miss (`in_sample_design_width_longitudinal_properties.py:92`). The rule at the end of that module goes through
  `coverage_limit_rule`, whose accounting counts each lost replicate as a miss in the worst case (`property_failures.py`, `proportion_clause`).
- I ran the real accounting on synthetic rows in which every completed fit names the width. With one lost fit, and with 20, `names_width/hazard_held_quarter` reads
  "worst case fails" and its gate is red.
- The pilot lost 10 of 4,000 fits of `hazard_held_quarter`, all at separation ("a fitted probability is within 1e-13 of 0 or 1"). The chance of none in 8,000 is about 1e-5
  after that pilot, and 2e-9 at a rate of .0025.
- `rare_hazard_wide` lost 7 of 4,000 in its old design. In 1,952 draws of the new one, the last visit's regression lost none, but the largest fitted
  logit reached 28.8, and the fit is refused at about 29.9. `uneven_wide` reached 27.7 in 326 draws. Both may lose a few fits in 8,000.
- The design test cannot see it. `gated_probabilities` has no term for `names_width` or `early_horizon`, and `test_it_read_every_design` accepts up to .5% lost.
- The declared reading then calls the red cell "a defect of the width reader", which it is not.

*Fix, in two parts:*

1. Judge the two things apart: every **completed** fit must name the width (share exactly one), and the worst case over lost fits reads against `SHARE_FLOOR`
   (.99, at most 57 of 8,000). After 10 lost of 4,000 that passes with probability above .999, and after 20 with .92. `summarize_properties` and `PROPERTY_RULES` must both hold
   it. This does not loosen the claim: a completed fit that does not name the width is still red.
   Or remove the separation: `hazard_held_quarter` with 170 columns on 2,000 people keeps the ratio, and its largest logit was 18.6 in 443 draws. That needs a new pilot, and it does not cover the two event controls.
2. Add both families to `gated_probabilities`, with the pilot's lost fits, and correct the red reading.

## Should-fix

**S1. No control shows that the count of events is what fires.** *No change to the declaration with the first fix.*
`rare_hazard_wide` and `uneven_wide` are the controls for events, and both are also past the limit on rows: 65 columns on 2,738 to 2,771 rows at risk (1.2 times the limit)
and 80 on about 1,980 followers (2.0 times). If the reader dropped its count of events, both would still name a width, and every gate of the study would stay green. The interval
half is sound: rows alone explain a loss of at most .024 and .040, and the ratios are near .88 and .90, below the ceiling of .95.
The reason of one draw of each does name events today. `test_the_library_reads_the_declared_columns` checks only the columns of a control, not its unit.
*Fix:* assert `ratio.unit == design.unit` for the controls too. A stronger option is `rare_hazard_wide` at about 4,400 people: the rows at risk scale to about 3,440, which puts 65 columns
inside the row limit of 3,250, so only events are past. At 4,200 people the largest logit had already fallen to 18.3 in 1,076 draws. It changes the declaration and needs a pilot.

**S2. The record omits a study module that the runner imports.** *Changes the record, not the design.*
`tests/studies/fractional_glm.py` is imported through `canonical_ltmle.py:27` and is not in `STUDY.modules`. `test_study_provenance.py` requires it once the study is registered, and a hash
cannot be added to a manifest after the run. I ran that test's own `_required_from` on this study: it is the only missing test module. Add it before the run. Also add the library files of the engines that the study
validates and the record leaves out: `sdr.py`, `ipsi.py`, `gformula.py`, `pooled_hazards.py` and `hazard_backward.py` under `src/cleverly/longitudinal/`. No test asks for those.

**S3. The two widened controls have no pilot of their exact design yet.** *Changes the declaration only if one is widened again.*
Plan section 6 asks for 4,000 draws of each control's exact design before the declaration. They are running. Do not queue before the CSV holds them, `test_the_whole_study_passes` is
green, and their lost fits are read against B1. That test is the only failure among the 30 design tests I ran.

## Nits

- **N1.** The plan's budget speaks of five shards, but the launcher takes only `--output`, `--jobs` and `--fresh`. The run is 1,408,000 property fits and 2,800 primary ones. My timing of two fits a design gives about 66 CPU hours, and the
  plan about 80, so one 4-core runner needs roughly 16 to 20 hours. That is under the 24-hour limit, with little room. Say so in the brief. *No change.*
- **N2.** The red reading of a control that does not fail says only that it is reported. Part A's declaration withholds the claim of the family until the control is repaired. Use the same words. *Changes the declaration's text.*
- **N3.** `levels` has no declared reading. Part A's says that a level whose interval lies wholly outside the band is published as such and its limit is not claimed. The pilot's lowest is .966 (`uneven_8k`). *Changes the text.*
- **N4.** The cells are named `correctly_specified`, but the visit-1 regression of a design with later covariates, and of iterated-mean survival, is only close to logit-linear. The part of the residual variance that the misfit adds is 2e-6 for `confounded_4k` and .001 for `means_held_4k`, so it cannot hide a loss. Say it on the page. *No change.*
- **N5.** `steep_2k`'s truth is .0728241 by the module's 80 nodes and .0728265 by adaptive quadrature, a gap of 1e-4 SD. Harmless, but not "exact at any width". *No change.*
- **N6.** The page must say that no cell fits `SurvivalCTMLE`, which plan section 1 covers. Its regressions are the hazards that `LTMLE` fits here. *No change.*

## What was checked and holds

- **Truths.** Thirteen recomputed with my own formulas: eleven by adaptive quadrature agree to 1e-9 or better, except N5, and `shift_2k` and `continuation_8k` agree with 4,000,000-draw simulations within one standard error.
- **At the limit.** In two draws of each design the governing ratio is .64 to 1.00 of its limit, in the declared unit. The event cells sit lowest because their counts vary most. `narrow_2k` is at .3 by design.
- **Something to measure.** Every contrast reads at least one regression, and no contrast is zero. The weights of `weighted_5k` and `stratum_16k` vary. `stratum_16k_twin` is saturated in its one binary covariate, but it only divides a reported ratio.
- **Isolation of the cluster controls.** `whole_200` and `closing_200` are past the limit on clusters alone.
- **Label cells.** `inside_limit` is false when the width could not be read, which was the blocker of Part A's design review.
- **Twins.** The joint reading has the power the plan states. The ten pilot ratios run from .973 to 1.015 with mean .992, a spread no larger than their error of about .016, so the pilot shows no loss that differs between families. Read alone, with a flat prior, `hazard_held_2k` (.973) would read past its tolerance with chance .28 and `policies_2k` (.977) with .22. No gate depends on it, but have the wording for that case ready.
- **Seeds and checkpoints.** The study's seeds are its own and differ from the pilot's. The launcher uses the shared declared run, which resumes from checkpoints.
- **Nuisances.** Mechanisms are correct in every arm. No cell gates or labels a learner.

## Remediation (2026-12-23, row thread)

| finding | fix |
| --- | --- |
| B1 | `names_width` and `early_horizon` hold two clauses: every completed fit has the event, and the share floor .99 counts each lost fit as a miss. Both the summary and the accounting rule read them, a test takes 10 and 60 lost fits, `gated_probabilities` covers both families, and the red reading separates the two causes. |
| S1 | The design test asserts the unit of every control. 4,400 people would put rows inside the limit but bring the expected ratio near .91, too close to the ceiling, so the size stays. |
| S2 | `fractional_glm.py` and the five library modules are in the record. |
| S3 | The run brief stays "not ready" until 4,000 draws of both controls are in the pilot CSV and `test_the_whole_study_passes` is green. |
| N1 | In the run brief: one runner, about 16 hours at the pilot's measured rate. |
| N2, N3 | Declared in `regenerate.py`. |
| N4, N5, N6 | For the study page. No change to the declaration. |
