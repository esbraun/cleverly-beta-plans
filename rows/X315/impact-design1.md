# X315 advisory design review, nine ordinary, option and joint studies

Queue after fixes. One blocker and two should-fixes. Independent static
review at 01e82ac28be against plans f6d4955a2062. No draws or fits.
No change to laws, samples, thresholds or seeds.

| Registration | Streams × cap | Smallest n | Primary truth rows | Resolution and controls |
| --- | ---: | ---: | ---: | --- |
| tmle3 | 12 × 240 | 500 | 17 | D, null, power and ladder. K upper slack .03035 |
| tmle_weighted | 10 × 240 | 500 | 5 | D, necessity, efficiency. K upper slack .02491 |
| tmle_learned_weighted | 8 × 240 | 500 | 3 | Necessity, null and power. K upper slack .01941 |
| in_sample_design_width | 4 × 240 | 4,000 | carried | Label and width lower bounds near .9995–.9997 |
| option_outcome_by_arm | 4 × 240 | 2,000 | 3 | Paired pooled outcomes, D, K |
| option_treatment_adjustment | 4 × 240 | 2,000 | 3 | D, K, instrument bias at 16,000 |
| option_stopping_point | 5 × 240 | 2,000 | 4 | Eight K, witness lower ≥.846, plain upper .848 |
| omitted_variable_bound | 2 × 240 | 1,000 | 6 | ATT inflated-control lower slacks .00910 and .00318 |
| variable_importance | 10 × 200 | 4,000 | 60 | 37 properties, complete-null control lower ≥.2099, X4 control upper .00044 |

Independent checks give weighted ATE .33, efficiency SD 1.26192 and
learned weighted ATE 1 versus selected 1.5, efficiency SD 2.70241.
Registered laws, controls and comparator mappings otherwise match.

No certification probability applies to fixed-prefix advisory projections.
For switches with probability .01 the chances of observing at least one at
240/200/50/20 keys are .910/.866/.395/.182. Zero switches give 99% upper
limits .0218/.0261/.1005/.2327. No joint calibration certification at
these caps. After reserving 600 CPU seconds, full schedules need averages
below 27.5 seconds per round, 33 for variable importance, less setup and
archive charges. Measure first-round and sustained rates on the VM.

## Findings

- A1 blocker. property_reader.py:587,618,675–682 skips the independent
  loss bound with fewer than two survivors. One new loss in two variable
  importance keys projects 6,000 losses against 120 allowed. Preserve
  failed bounds and joint failures. Test common and asymmetric losses.
- A2 should-fix. primary_summary.py:241–253,309–317 discards finite
  decisions when one field is undefined. Bootstrap zero spread probability
  at two or four distinct survivors is .5 or .015625. Preserve identified failures.
- A3 should-fix. variable.py:68–99 omits the folded half of the registered
  joint failure unit. Escalate changed success sets or reconstruct losses.

## Remediation

| Finding | Resolution | Test |
| --- | --- | --- |
| A1 | a541dfef8f2 retains the failure bound even with too few survivors. | Common and asymmetric losses including 6,000 projected against 120 allowed. |
| A2 | bad6035c4df isolates undefined primary endpoints and keeps finite failures. | Sixteen primary checks passed. |
| A3 | e193409747d escalates changed joint loss sets, carrying the folded portion only on identical IDs. | Twenty-eight checks across A1 and A3 passed. |

All adopted. No change to laws, seeds or acceptance.
