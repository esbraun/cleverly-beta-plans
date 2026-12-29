# X345 study count at 3447345d

## Open questions

- Which binary score rows does rev 8 intend to change? `studies.md` §2 includes them. In `questions.py`, setting the controls to zero in `paired_2k` already gives `constant_arm_cell_plugin` on all seven estimates. I screened both outcomes and left this classification open.
- Should the return list in `studies.md` be corrected? `questions.py` finds 1,000 distinct outcomes in 1,000 rows of both logistic examples of `omitted_variable_bound_plugin`. The actual three-arm binary candidate is `known_score_att`, property `accuracy_b3`, with four ATT/ATC comparisons against 0 in 1,400 draws. `known_mechanism` reports no such comparison in `three_arm`. I screened both candidate studies.
- Does “registered” include `sparse_arm_support.py` outside `registered()`? `questions.py` finds zero constant observed arms in 2,000 standalone `A3_ATT` draws. There is no matching registry phase or replicate comparison in this count.
- Which attempt defines the baseline when a historical fit differs from main? For `working_model_few_events`, `ltmle_group__V__kept` replicate 1, `historical.py` reproduces −0.45447573417455767 on attempt index 3 with fixed alpha .9995. Main gives −0.45435237124709776 there. See `tests/canonical/recorded-before.md` under X337. I screened the recorded attempts and left current availability unresolved.

## Answer for the checked draws

**Hits** — 0 mask flags in 2,198,157 attempts across 71 studies.  
**Gains and losses** — 0 gains and 0 losses identified. The interval freeze is incomplete.  
**Gates lost** — 0 identified. No flagged cell required a lost-row calculation. The registry-wide answer remains open.

## Study counts

P and G count primary and property draw keys checked. G includes controls and diagnostics sharing the study loops. A zero means no keys counted in that phase. The 310,600 P and 1,771,650 G keys include 40,000 few-event keys with 155,907 attempts. Shared CDE levels, omitted-bound targets and replicate-weight parts use one sample where indicated in `streams.csv`. Different keys can reuse a seed.

F means the full interval, inference and support freeze remains unresolved. R adds missing replicate tables in this checkout and no committed estimate comparison. P in the last column marks specific gaps in the draw or mask checks below. D marks a refit discrepancy. All counts concern only the listed checks.

|Study|P|G|Hits|Expected flags|Unresolved|
|---|---:|---:|---:|---:|---|
|adaptive-iptw|4400|43400|0|0.00549|F|
|adaptive-iptw-pairing|24000|0|0|0.00125|F|
|adaptive-iptw-regime-missing-crossfit|1000|1600|0|0m|F|
|adaptive-iptw-repeats|1000|8000|0|0m|F|
|adaptive-tmle-selective|4800|0|0|0m|FD|
|adaptive-tmle-trial|47600|0|0|0m|F|
|asymmetric-wald|0|32000|0|0m|F|
|band-t-reference|0|16800|0|6.06e-29|FR|
|canonical-cvtmle|1600|11200|0|0m|FR|
|canonical-stratified-msm-identity|1000|2000|0|0m|F|
|canonical-tmle|1600|10400|0|0m|F|
|categorical-incremental|4000|30000|0|0m|FP|
|cde-tmle|3200|29200|0|2.47e-05|F|
|conditional-projection|0|4800|0|0m|FR|
|cumulative-bound-omission|0|36000|0|0m|FR|
|default-simultaneous-bands|0|9600|0|2.6e-29|F|
|ep-outcome-types|2400|2400|0|0m|F|
|fold-evaluated-cvtmle|1600|11200|0|0m|FR|
|fold-evaluated-strata|4000|20400|0|0m|FR|
|fold-targeted-cvtmle|0|11200|0|0m|FR|
|in-sample-design-width-longitudinal|0|28000|0|0m|F|
|inverse-weight-calibration-families|1000|22800|0|0m|FR|
|inverse-weight-calibration-longitudinal|1000|119400|0|0m|F|
|known-score-att|2400|18600|0|1.25e-99|F|
|learned-rule-fold-covariance|0|8000|0|0m|FR|
|learned-rule-intermediate|1200|31200|0|0m|F|
|learned-rule-optimal-compositions|4400|10000|0|0m|FR|
|learned-rule-optimal-regret|0|4000|0|0m|FR|
|learned-rule-ovb-limits|4000|8000|0|0m|FR|
|learned-rule-strata|4000|33200|0|0m|FR|
|learned-weighted-tmle|800|7600|0|0m|FR|
|learner-assessment-families|1000|0|0|0m|FRP|
|learner-assessment-longitudinal|1000|34000|0|0m|FP|
|learner-assessment-point|1000|5350|0|0m|FRP|
|learner-assessment-reassignment|1000|0|0|0m|FRP|
|longitudinal-incremental|2000|25000|0|0m|F|
|longitudinal-incremental-dropout|2000|3000|0|0m|FP|
|longitudinal-repeated-crossfit|0|28400|0|0m|FP|
|longitudinal-repeated-ipsi|0|8800|0|0m|F|
|longitudinal-repeated-outcome|0|10000|0|0m|F|
|longitudinal-repeated-sdr|0|40000|0|0m|F|
|mar-attributable-tmle|800|0|0|0m|FR|
|mar-natural-course-tmle|800|0|0|0m|FR|
|marginal-bound-limit-coverage|2000|6800|0|0m|FR|
|mediation-incremental|2400|182800|0|0m|F|
|mediation-incremental-slow-g|400|6000|0|0m|F|
|mediation-static|2400|145000|0|0m|F|
|omitted-variable-bound-plugin-se|80000|80000|0|0m|F|
|omitted-variable-bound-se|10000|10000|0|0m|FR|
|option-stopping-point|3200|500|0|0m|FRP|
|outcome-floor-targeting|2000|20800|0|0m|F|
|ovb-limit-coverage|1600|4000|0|0m|FR|
|ovb-limit-default-level|8000|60000|0|0m|FR|
|ovb-limit-plain|16000|0|0|0m|FRP|
|parametric-gformula|3000|28600|0|0m|F|
|point-msm|800|0|0|0m|F|
|projection-evidence|2400|25000|0|0m|FR|
|projection-thin-cells|14000|120000|0|0.00253|FRP|
|refuter-calibration-longitudinal|1000|1000|0|0m|F|
|refuter-calibration-point|1000|200|0|0m|FR|
|refuter-sampled|1000|8100|0|0m|FR|
|repeated-crossfit-tmle|800|10400|0|0m|F|
|replicate-thin-projections|12000|0|0|1.84e-07|FRP|
|replicate-weight-tmle|1000|82000|0|0m|F|
|score-assessment|2000|96200|0|0m|F|
|score-assessment-compositions|2400|30000|0|0m|F|
|sequential-baselines|3000|20700|0|0m|FP|
|small-sample-wald|0|10000|0|0m|F|
|stacked-mar-arm-indexed-cvtmle|1600|15200|0|0m|FR|
|targeting-curves|6000|42800|0|4.93e-07|F|
|working-model-few-events|0|40000|0|0m|FD|
|mtp-pricing|0|0|?|?|FP|
|mtp-tuning|0|0|?|?|FP|
|mtp-tuning-extensions|0|0|?|?|FP|

## Evidence and checks

Files below are in `rows/X345/evidence/count/` in the plans repository at `20515ff4`. Library paths are relative to `tmle`. I read the 248 declarations through `tests.studies.evidence.registry.registered()`, recorded their modules, primary sizes and policies in `registry/`, and inspected draw loops for 82 candidates. `streams.csv` gives phase, group, requested count, example key, columns and declared cells where supplied. `blocks.csv` records completed work and minima. `hits.json` is empty, so there are no replicate, estimate, support or gate entries to list.

The scripts reuse the study generators and seed keys. They check observed outcomes, positive weights where identified, treatment, fixed intermediate levels, trial rows, strata and score sets. The spread threshold is eight machine epsilons times the outcome scale. Some screens use a wider scale or test extra arms and sets. For longitudinal outcomes I checked pooled or following rows at the relevant horizons, with first-draw preflight comparisons where available. A constant level inside varying followers belongs to X385.

`split.py` fitted all 6,000 split scores. The first matched the full targeting procedure with maximum difference zero. `cuts.py` includes tied blocks on both sides of a split, both scores for paired comparisons, top and lower sets, quintiles and the full sample.

Expected counts are checks on arm or set flags, which can overlap. **0m** means zero in fresh simulations, usually 20 or 40 per group, with little power for rare events. See `*.expected`. For binary cell masses u and v, `laws.py` uses (1−u)ⁿ + (1−v)ⁿ − 2(1−u−v)ⁿ for a nonempty constant cell. The nonzero entries cover the stratified, direct-effect or three-arm component, using quadrature for the latter, or conditional sums for targeting cuts and thin modifier singletons. They are partial expectations, without a conversion to public intervals or gate failures.

`freeze/` preserves available committed fields. `availability.csv` and `public.csv` separate finite endpoints, withholding, study roles and inferred public behavior. For example, all 687,200 outcome-floor property rows have finite limits and 15,116 record withholding. A finite plug-in interval cannot establish public availability. A question mark denotes missing evidence.

`verify/` compares three keys per study for 40 studies by replicate and scenario/estimand or property/cell. Captured estimates can include intermediate objects with different labels. See `totals.csv` for maximum absolute differences. Apart from D, all are below 4e−7. Selective ATMLE differs by up to 3.99e−5. The four historical few-event checks reproduce the recorded estimates to rounding with the settings in `historical.py`. These witnesses do not establish every phase or every public label.

## Commands and last lines

`commands.ps1` contains the environment, argument lists and resume commands. I ran batches separately with bytecode disabled and the two library paths first. Selected last lines follow. Timing fields vary on resume.

```text
inventory.py register                         248 declarations
questions.py                                  A3_ATT [2000, []]
freeze.py                                     sequential_baselines_study G 1311800
verify.py (longitudinal batch)                parametric_gformula_study P 1 3 3.552713678800501e-14 138
point.py (score batch)                        score_assessment_compositions G ('assess_insample_2k', 'property') 6000 1452
more.py replicate_weight_tmle                 replicate_weight_tmle G ('UW', 'unweighted', 'property') 2000 206
split.py                                      5999 2572.140625
cuts.py                                       G S S 6000 67 [] 8.734375 25 3.33624925093641e-39
long.py cumulative_bound_omission             cumulative_bound_omission G ('d1', 'x340-run') 6000 41
missing.py (resumed batch)                    ovb_limit_default_level G ('S5',) 20000 557
thin.count (two property groups)             projection_thin_cells G packed_msm 60000 60000 160
expect.py                                     zepid_cvtmle expected 112
public.py                                     3351 stored groups
tables.py                                     248 registrations 565 blocks 2082250 keys 2198157 draws 0 flags
```

## What I could not check

- The CPU budget ended before a full refit of rows missing status or label. Three selective ATMLE witnesses alone took about 497 CPU seconds. I could not certify every declaration, nested refit, modifier pattern, fitted score or gate mapping.
- R studies lack the relevant `replicates.parquet` or `property-replicates.parquet` under `tests/canonical/<study directory>/` in this lean checkout. `streams.csv` maps slugs to directories. Both thin studies lack split property tables and per-replicate retry histories. I checked first attempts for selected primary groups and only `rows_msm` and `packed_msm` properties. Their aggregate attempt counts equal the kept counts. No files were fetched.
- Unfinished work includes clustered `law_ck` and repeated-crossfit `law_c`, `calibration_c` and `band_c`, complete-case diagnostics, sequential `calibration_gm`, MTP revenue and fitted policy masks, and learner-assessment callbacks that generate data inside fits. The plain omitted-bound property groups C5, C10, LC10 and AC10 remain unchecked. Option stopping reached 500 continuous property draws and did not reach LN or L2.
- I made no library changes, ran no test sweep and did not evaluate a post-change build.
