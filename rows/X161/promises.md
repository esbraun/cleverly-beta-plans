# X161 promises (C1)

The promises of the learned and optimal treatment rules and point deterministic and dynamic
regimes, at cleverly-tmle main `7f92b9e2`. One line each, with the check that tests it. Sources:

- user guide [learned-rules.md](https://github.com/esbraun/cleverly-tmle/blob/7f92b9e2/docs/user-guide/learned-rules.md) (UG);
- technical reference [point-treatment-tmle.md, "Known regimes" and "Learned rules"](https://github.com/esbraun/cleverly-tmle/blob/7f92b9e2/docs/technical-reference/point-treatment-tmle.md#learned-rules) (TR), with its refusal table (rows 1 to 10);
- the implementation-matrix lines "Deterministic and dynamic regimes" and "Value of a learned treatment rule";
- docstrings of `interventions/learned.py`, `_rule_learners.py`, `base.py` (`Rule`, `RegimeSet`);
- support rows T19, T24, T37.*, T38.split_mean, T39.*, T41.*, T42.*, T43, T44.*, T46, T47, T51, T51.optimal, T57.*, T58.* (`_support_rows.py`);
- the tutorial `treatment-rules`.

Probe ids refer to `probes/`; scale cells to `scale/`.

## Targets and construction

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | `LearnedRuleValue` reports `ey_learned_rule[learned rule]`, the fold-average (fold-evaluated) or fold-mass-weighted (stacked) value of the rules learned on each fold's training rows. | UG, TR | p02, p08 |
| P2 | The plug-in rule of fold v is argmax_a Qbar_v(a, w) of the outcome regression fitted on fold v's training rows; a tie goes to the lowest arm code. | UG, TR | p02 (hand refit, 0 disagreements), p03 (exact tie -> control) |
| P3 | No fit that saw row i sets its rule: fold v's rule does not read fold v's validation outcomes, for every loss and both reports. | TR | p02 (outcome-flip witness) |
| P4 | `realized` rule at a row equals its own fold's column of the stored fold rules. | docstring `fold_rules` | p02 |
| P5 | The stacked report equals the fold-evaluated one at equal fold masses. | TR | p08 (fe and st agree at 10 equal folds) |
| P6 | `CrossFitting(enabled=False)` estimates the value of one rule learned on every row; adaptive learners warn `InSampleLearnerWarning` and read experimental. | UG, TR | p01 |
| P7 | `OptimalRuleValue` is the same fit as `LearnedRuleValue`, reported as `ey_optimal_rule`. | UG, TR | p01b, p08 |
| P8 | `LearnedRuleContrast(against=(Static(1),))` reports the learned value, the known value and their difference, bit for bit the engine `TMLE(learned_rule=..., interventions=[...])`. | UG, TR | p06 (exact) |
| P9 | A rule that always (never) treats gives the value of `Static(1)` (`Static(0)`): degenerate rules give the documented answer. | plan T6 | p03 (contrast exactly 0) |
| P10 | The always-treat value estimates the treated counterfactual mean. | plan T6 | p03 (covers the truth) |
| P11 | The record `extra["learned_rule"]` holds splits with fold sizes, fold estimates, `arm_shares` in the order of `record.arms`, `gap_quantiles`, `rule_disagreement`; `nuisance.regimes.values[:, 1, 0]` is the binary rule. | UG table | p02, p06 |
| P12 | `repeats=R` reports the mean over splits, never the median. | TR | p01 (label T38.split_mean); unit tests named in TR |
| P13 | Rule learners `blip`, `weighted_classification`, `ep` learn the rule from an inner cross-fit inside the training rows; each fold adds 5 inner outcome and treatment fits (and 25 more of each for the EP size step). | TR | p02, p09 and scale cells (planned = counted: 130, 620) |
| P14 | `Rule(..., rule_kind="known")` gets the covariate frame and returns levels; bad returns name the levels. | docstring | p07 |

## Refusals

| # | promise | source | check |
| --- | --- | --- | --- |
| P15 | Refusal rows 1 to 10 refuse before any learner, and `planned_fits` raises the same. | TR table | p04, p04b (0 fits each) |
| P16 | `LearnedRule` refuses a mismatched learner, a missing learner, a bad loss, EP without modifiers, when built. | TR | p04 |
| P17 | EP refuses modifiers outside the adjustment set, a row outside a declared domain, narrower modifiers for `OptimalRuleValue`. | TR | p04 |
| P18 | `Rule` without `rule_kind`, or `"estimated"`, raises `CapabilityError`; any other value `DataError`. | TR, docstring | p07 |
| P19 | The bootstrap refusal's remedy keeps the caller's scheme. | TR row 9 | p04b: X161-F4 |

## Support labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P20 | FE plug-in on rows: supported (T24); stacked: T42; in-sample Donsker: T43; blip and classification FE: T39.*; EP default FE: T51; optimal with known g: T46 / T51.optimal; contrast: T44.*; split mean: T38; known weights: T37/T42; fold targeting: T37; >= 40 equal clusters: T37.clustered; strata: T41; intermediate FE: T47. Every other composition experimental. | UG, TR | p01, p01b (all match the TR) |
| P21 | Three arms with `fold_evaluation=True` reads supported. | UG | p01: X161-F2 (code and TR say experimental; UG stale) |
| P22 | EP with a declared `sieve=` or `learner=` reads experimental. | UG | p01b: X161-F2 (code and TR say supported; UG stale) |
| P23 | Point deterministic and dynamic regimes read supported in sample (T19). | matrix | p07b |

## Inference and surface

| # | promise | source | check |
| --- | --- | --- | --- |
| P24 | Fold-evaluated interval: "the Wald interval at the 0.975 normal quantile". | TR step table | p06: X161-F3 (it is the range-logit interval) |
| P25 | The interval covers the data-adaptive target (asymptotic). | UG, TR studies | p08 smoke |
| P26 | `summary()` states the target; `to_frame()`, `save()`/`load()` round trip. | UG | p06 |
| P27 | `n_jobs`, `keep_learners` change no reported number; a fixed `random_state` repeats. | plan C2 | p06 (exact) |
| P28 | The tutorial reproduces its stored outputs. | tutorial | `scripts/execute_notebook.py --check`: pass |

## Added after findings review 1

| # | promise | source | check |
| --- | --- | --- | --- |
| P29 | `OptimalRuleValue` with known treatment probabilities reads supported with strata, in sample, with an intermediate and under target-law weights (T57.*); beside a known regime (T57.known_regimes). | TR, optimal-compositions study | p01b, p12 |
| P30 | The omitted-variable bound, `benchmark`, `refute` (subset, random common cause, bootstrap stability and measurement error, placebo) and `simulated_confounding` run on learned-rule fits with the rules frozen. | UG, TR | owned by the sensitivity and refutation rows (X172, X173, X176, X178); X161 checks only the frozen replay they read (p11: X161-F5) |
| P31 | A frozen-rule replay (`freeze_learned_rule`, `FrozenLearnedRule`) evaluates the fit's own rules. | TR | p11: X161-F5 |
| P32 | A learned rule beside a `Stochastic` regime, the natural course, or both reads T58.*; `ey_natural_course` is the outcome mean; the natural course refuses beside an intermediate and when declared twice. | UG, TR | p12 |
