# X347 registered draw screen

## Section 5 ruling

**Zero of 5,600 L31 draws could change.** Count a draw only if a fit, refit or training complement loses every positive-weight follower at a required node, or a policy requests a level on a positive-weight row at risk that no positive-weight follower received there. Zero weights alongside weighted followers leave support unchanged. All study counts pass. No recorded-before row is due.

## Literal count before the ruling

The literal zero-weight screen flags all 5,600 L31 property draws of `replicate_weight_ltmle`. The original survey weights are positive. Each of the 32 BRR and 62 JKn refits keeps all rows and assigns exact zeros to some followers. The design gives every unit a first decision matching always or never. Counting by PSU on the actual seeds also finds a zero-weight follower through the second decision in **every** column of every draw.

| L31 refit | Columns checked | Draws with zeros | Fewest positive followers of either full plan | Unsupported columns | Recorded G1 lower end | G1 if every flagged draw misses |
|---|---:|---:|---:|---:|---:|---:|
| BRR | 179,200 | 5,600 | 125 | 0 | 0.917927 | 0 |
| JKn | 347,200 | 5,600 | 293 | 0 | 0.934204 | 0 |

The two arms use the same outer draws. G1 requires the exact 99% lower coverage endpoint to reach 0.90. Both arms fail that test under the whole-draw stress test. This hypothetical loss treats supported refits as failures. No loss of support was observed. If only draws that can actually change under item 7 count, the same calculation gives **zero** such draws. Both plans are static, both use one fold, and a second-decision follower also follows at the first decision. There is no policy-level demand check on these fits. The 1,000 primary draws use linearized variance, with no refit.

The numbers come from `tests/studies/replicate_weight_ltmle.py`, `replicate_weight_designs.py`, `replicate_weight_ltmle_properties.py` and `tests/canonical/replicate_weight_ltmle/properties.csv`. See also `LongitudinalData.with_replicate_weights` at data.py 2839 and `_replicate_refit` at estimator.py 8035. The latter already checks for a loss of all positive followers before refitting.

## Hazard draws

Counts are sample keys, once per shared sample within a fit set. Primary and property samples are added. Multiple horizons, causes, comparisons or algorithms on one key count once. A zero counts unless every cell read for that cause was already held at zero. Full nodes count even in static arms. All these samples have positive observation weights.

| Registered study | Draws checked | Limit draws after held-zero exception | Draws with a zero-weight follower |
|---|---:|---:|---:|
| survival_node_bounds | 14,400 | 0 | 0 |
| hazard_multinode | 27,000 | 0 | 0 |
| hazard_time_varying_multinode | 45,600 | 0 | 0 |
| hazard_mtp | 52,000 | 0 | 0 |
| hazard_time_varying | 38,800 | 0 | 0 |
| point_survival_hazard | 26,800 | 0 | 0 |
| point_survival_curve | 49,200 | 0 | 0 |
| point_survival_curve_crossfit | 25,600 | 0 | 0 |
| option_ratio_trim_hazard | 20,400 | 0 | 0 |
| option_stopping_ltmle, L4 | 9,600 | 0 | 0 |
| survival_ctmle, hazard comparators | 15,200 | 0 | 0 |
| survival_dr_tmle, hazard comparator | 36,000 | 0 | 0 |
| boundary_node_ltmle, held designs | 8,000 | 0 | 0 |
| eliminated_competing_events, held hazard | 9,600 | 0 | 0 |
| cumulative_bound_omission, c6 and k3 | 15,000 | 0 | 0 |
| longitudinal_calibration | 11,500 | 0 | 0 |
| continuous_time_longitudinal, paired panel | 400 | 0 | 0 |
| outcome_floor_targeting, hazard walks | 25,400 | 0 | 0 |
| in_sample_design_width_longitudinal, hazard arms | 296,000 | 0 | 0 |

The screen reads events at risk by treatment prefix and cause. It checks even earlier horizons for the main studies. For a stochastic policy with full support all observed paths count. The stay policy needs a constant path. For the dose shifts the positive-density region is the shifted support, with the unchanged upper tail included for the capped shift. The three-arm rule uses W1. The multiple-treatment rule uses W2 or W1 followed by the signs of the later covariates, according to the law. Competing events removed by design count as censoring in the elimination study. The weighted point-survival curve uses 1 + W1/2. The other hazard samples use unit weights.

The early static arms of `outcome_floor_targeting` had 9 empty draws in tree_early and 8 in tree_onestep. Each such arm reads only its own held cell. The width study checks its reported last horizon and counts full nodes throughout. No working-model coefficient is a target under this rule. The search also found `hazard_msm`, the MSM block of `hazard_multinode`, the hazard projection in `projection_thin_cells`, and `separable_effects`. Those walks are outside section 1. The isotonic control of point_survival_curve uses the iterated mean. The only bounded primary arm counted in survival_node_bounds is the hazard arm. No study was fitted or regenerated.

## Bootstrap bands

The S2 simultaneous-coverage family of `long_horizon_categorical_ltmle` has 2,000 samples of 64,000 units and 199 refits per sample. Of **398,000** resamples, **0** had a zero standard error and **0** had a zero observation weight among sampled followers. The draw indices use exactly the bootstrap stream spawned from random state 0. For each deterministic plan, every draw contains a pair with identical history through the last treatment, uncensored and with opposite outcomes. Their curve values differ by the positive final clever weight because their other terms agree. The low path also has positive probability under both stochastic plans. This proves nonzero variance without computing a regression.

The binary long-horizon band uses the multiplier, S3 has no band cell, and the continuous survival bootstrap studies set simultaneous=False. No registered hazard bootstrap band was found. A zero frequency for an unsampled unit is distinct from a retained row with a zero observation weight.

## Reproduction

Run the Python files in `evidence` from the library root with its absolute src and root on PYTHONPATH. `counts.py` reads primary and property keys, `other.py` adds comparison and calibration arms, `width.py` checks static designs, `bands.py` checks the resampled histories, and `replicate.py` checks both survey designs. The search started with `git grep -l hazard -- 'tests/studies/*.py'` and followed the calls through the law and property modules. No study data were fetched.
