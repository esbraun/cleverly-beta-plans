# X138 p08: where the p04 misses come from (2026-12-09, cloud 4 cores, tmle claude/x138-cost 471a051d)

## Ledger: LTMLE 3k x 20, 3 nodes, serial, threads_per_fit=1 (`p08-ltmle-3000.json`)

Plan point 712 core-s, 2,160 priced fits. Measured CPU 2,624 s; 2,160 member fits logged
(= plan); member CPU 2,595 s (overhead 1%).

| member / task | fits | mean rows x width | CPU s | model s | CPU / model |
| --- | --- | --- | --- | --- | --- |
| boosting / classification | 480 | 1752 x 43.6 | 900.1 | 109.8 | 8.2 |
| boosting / regression | 240 | 869 x 35.0 | 350.4 | 29.5 | 11.9 |
| lasso / classification | 480 | 1752 x 43.6 | 205.0 | 116.4 | 1.8 |
| lasso / regression | 240 | 869 x 35.0 | 12.0 | 4.8 | 2.5 |
| forest / classification | 480 | 1752 x 43.6 | 690.0 | 252.2 | 2.7 |
| forest / regression | 240 | 869 x 35.0 | 437.8 | 165.1 | 2.7 |

## Micro test (`p08_micro.py`): one classification fit per member, random design (half binary)

CPU seconds, plain vs weighted (uniform [0.5, 3]), against the model.

| rows x width | member | plain | weighted | model |
| --- | --- | --- | --- | --- |
| 1752 x 44 | boosting | 0.46 | 1.10 | 0.25 |
| 1752 x 44 | forest | 1.40 | 1.17 | 0.52 |
| 1752 x 44 | lasso | 0.35 | 0.41 | 0.25 |
| 5000 x 44 | boosting | 0.54 | 1.63 | 0.48 |
| 5000 x 44 | forest | 3.21 | 3.35 | 1.86 |
| 5000 x 44 | lasso | 0.97 | 1.16 | 0.74 |
| 20000 x 30 | boosting | 0.65 | 2.34 | 0.82 |
| 20000 x 30 | forest | 17.48 | 14.84 | 8.78 |
| 20000 x 30 | lasso | 2.24 | 3.28 | 2.13 |

Reading: weights cost boosting 2.2x to 3.6x (sklearn's weighted binning); forest cost depends
on the design (the ATE witness's design matched its model; this one is 1.7x to 2.7x).

## Ledger: discrete survival 3k x 20, serial, threads unset (`p08-survival-3000.json`)

Plan point 611.9 core-s; whole-fit CPU 2217.3 s (point/CPU 0.28); 2,700 fits logged = 2,700
planned; member CPU 2183.8 s, so non-fit overhead is 1.5% (plan-a1 gate passes).

| member / task | fits | mean rows | mean width | CPU s | model s | CPU/model |
| --- | --- | --- | --- | --- | --- | --- |
| boosting / classification | 420 | 1728 | 20.6 | 348.3 | 58.3 | 6.0 |
| boosting / regression | 480 | 1043 | 20.0 | 359.4 | 45.6 | 7.9 |
| lasso / classification | 420 | 1728 | 20.6 | 115.3 | 46.2 | 2.5 |
| lasso / regression | 480 | 1043 | 20.0 | 22.0 | 8.8 | 2.5 |
| forest / classification | 420 | 1728 | 20.6 | 382.7 | 169.4 | 2.3 |
| forest / regression | 480 | 1043 | 20.0 | 956.2 | 278.7 | 3.4 |

Reading: same pattern as LTMLE. Counts right, overhead negligible, per-fit prices low; boosting
most (weights on continuous columns, small rows), forest by design shape (coded columns).
