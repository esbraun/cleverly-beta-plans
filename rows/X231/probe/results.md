# X231 paired probes, 2026-12-22

cleverly-tmle branch `claude/project-thread-6hjp2d`, on committed study draws except `binary.py`.
These draws are excluded from the registered study.

| probe | reading |
| --- | --- |
| `sn1.py`: the 200 base fits of `refuter_calibration_longitudinal` cell SN1 | SE ratio corrected over first-order 1.0007 to 1.0009. The subset rule rejects 14 of 200 before and after (limit 17). Stands |
| `few_folds.py spline_k2_r11 25`: 600 committed draws of `snmm_few_folds` (rows in `spline_k2_r11.csv`) | the first-order interval of every refit equals the committed bounds (gap 0). Mean width ratio 1.070 in [5, 10) and 1.028 in [10, 20), largest 1.100. Projected on all 30,852 committed rows, coverage goes from 0.953 to 0.963 and from 0.962 to 0.966. The highest cells project to 0.989 (`balanced`, n = 500, [5, 10)) and 0.981 (`balanced`, n = 2,000, [10, 20)); the width ratio is under 1.10, so both read `conservative` under the study's declared rule. Stands |
| `check_model` against main `4940e26b`: in sample, five folds, 5 x 3 splits | statistic and p-value equal bit for bit |
| `binary.py 4000`: binary outcome, A2 = 0 rare at A1 = 1, at least 6 rare rows, 3,998 returned | first blip and modifier cover 0.904 and 0.902 first-order, 0.912 and 0.913 corrected with the normal reference, 0.932 and 0.933 with the t at the curve's df. SE ratios 0.92 before and 1.00 after. The rule of plan section 9 item 1 therefore sets `curve_t_reference` |

`binary.py` and `few_folds.py` were written against the branch before `curve_t_reference` was set. On the
shipped code the second and third arms of `binary.py` coincide.
