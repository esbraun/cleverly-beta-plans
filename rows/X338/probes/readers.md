# Registered reader inventory

From summary.csv (distinct cleverly scenarios) and properties.csv (each property and cell, including controls). P and Q count primary scenario and property rows respectively. The distribution is rows × recorded replicates. IDs may overlap, include constructed statistics or require several fits and retries. Use actual requested IDs upstream of a summary, including failures. Seconds are planning allowances per reader ID for one build, not measured timings. Budget columns price 20 IDs per row and all recorded slots, one build, before reuse.

|Directory|P|Primary|Q|Property|s|20 CPU h|All CPU h|
|---|---:|---|---:|---|---:|---:|---:|
|blip_projection|1|1 × 4400|98|6 × 1000, 3 × 2000, 89 × 4400|5|2.75|566.7|
|blip_projection_ladder|1|1 × 1000|5|5 × 1000|5|0.17|8.3|
|projection_thin_cells|7|7 × 2000|104|30 × 10000, 10 × 20000, 8 × 40000, 40 × 60000, 12 × 160000, 4 × 200000|1|0.62|1653.9|
|replicate_thin_projections|1|1 × 2000|6|6 × 160000|1|0.04|267.2|
|working_model_few_events|2|2 × 2000|62|12 × 2000, 4 × 4500, 26 × 10000, 2 × 16000, 18 × 60000|2|0.71|787.8|
|hazard_msm|2|2 × 2400|68|26 × 800, 11 × 1200, 8 × 2400, 23 × 5200|4|1.56|197.3|
|hazard_multinode|1|1 × 2400|4|2 × 1200, 2 × 5200|4|0.11|16.9|
|ltmle_msm|1|1 × 800|30|6 × 700, 2 × 800, 12 × 1000, 4 × 2100, 6 × 4000|1|0.17|14.2|
|lmtp_ltmle_msm|1|1 × 800|39|8 × 700, 2 × 800, 12 × 1000, 4 × 2100, 11 × 4000, 2 × 8000|2|0.44|49.1|
|longitudinal_sdr|0|—|6|6 × 4000|2|0.07|13.3|
|longitudinal_mtp|0|—|3|3 × 2000|2|0.03|3.3|
|stochastic_categorical_ltmle|0|—|3|3 × 4000|2|0.03|6.7|
|longitudinal_repeated_crossfit|1|1 × 1600|6|2 × 2400, 4 × 24000|6|0.23|170.7|
|long_horizon_ltmle|1|1 × 3000|3|3 × 6000|90|2.00|525.0|
|in_sample_design_width_longitudinal|0|—|3|3 × 20000|2|0.03|33.3|
|default_bands|0|—|2|2 × 4000|1|0.01|2.2|

First 9,220 slots, 8.98 CPU h. Full ledger 9,313,600 slots, 4315.9 CPU h. These are workload scenarios, not bounds.

If the three known-design exclusions in the plan are verified, 1,306,600 slots remain, 1710.4 CPU h on one build, 3420.8 on two before reuse. These counts still include multiple readings per fit.

## X54

|Phase|Mechanism|Configurations|Timed draws|CPU h|10 IDs per configuration, CPU h|
|---|---|---:|---:|---:|---:|
|registered|known|2813|11,814,000|335.5|0.76|
|registered|estimated|3237|12,599,000|450.9|1.07|
|l3-rerun|known|860|344,000|10.6|0.27|
|l3-rerun|estimated|982|392,800|16.5|0.41|
|l3-rerun2|known|1301|520,400|16.1|0.40|
|l3-rerun2|estimated|1595|638,000|23.3|0.58|

Only registered uses property-run timings. Follow-up rows are positive allocations with pilot times. Never use those timed draws as completed reruns.
