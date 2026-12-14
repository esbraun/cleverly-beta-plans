# X137 part 3 (X165-F11) evidence

Candidate cleverly-tmle `claude/x137-part3`; base `c68e26fb`. Brief `brief-part3.md`, addendum
`brief-part3-sep.md`. Results on plans `claude/x137-part3-results` (`ladder/`, `eq/`).

## Equivalence

- Design witness 4/4 bitwise; route cases 36/36 bitwise at 1 and 4 threads (candidate `e2f2e78c`).
- Study slices: 15/23 bitwise at `e2f2e78c`; the other 8 differed at <= 4e-14 because
  `covariate_rows` filled the stacked history in C order (the old history was F order, so GLM
  predict sums differed). Fixed in `ed08a3c1`; rerun 8/8 bitwise (`eq/compare-ed08.json`).
- Separable after the row-blocked walk (`1c0afbfb`): `separable_effects` (820 rows) and
  `separable_effects_properties` (30 rows) bitwise, regenerate false; the 5 separable route cases
  bitwise at 1 and 4 threads (`eq/compare-1c0a.json`, `eq/route-{t1,t4}-compare-1c0a.json`).

## Memory ladder (candidate, peak above data from harness tree RSS; designs = 8n(width+1))

| route | R0 n100k | p20 | 1M two-point | 1M LSQ | gap | 1M line | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| blip | 0.65 GB (1.97 d) | 5.13 d | 14.16 GB | 12.21 GB | 14% | 22.27 GB (8 + 2 d + records) | met |
| blip, censored | 1.48 GB (4.51 d) | 9.24 d | 14.72 GB | 14.68 GB | 0% | 24.52 GB | met |
| SNMM | 0.31 GB (0.93 d) | 1.01 d | 2.98 GB | 2.91 GB | 2% | 11.29 GB (8 + 1 d) | met |
| learned | 0.03 GB (0.08 d) | 0.75 d | 4.03 GB | 3.03 GB | 25% | 11.02 GB (8 + 1 d) | met |
| separable (e2f2e78c walk) | 2.53 GB | | 23.02 GB | 23.56 GB | 2% | 8.51 GB (8 + M_train) | missed, walk restructured |
| separable (1c0afbfb, row blocks) | 0.81 GB (14.1 u) | 65.7 u | 6.90 GB | 7.11 GB | 3% | 8.51 GB (8 + M_train) | met |

Base for comparison at n100k: blip 6.94 d, blip censored 8.46 d, SNMM 2.89 d, learned 1.07 d;
base blip and blip censored at 300k end `memory_guarded`. Every R0 cell is under 3 GB.

Called out: blip's two-point and LSQ extrapolations differ by 14% and learned's by 25% (the 10k-30k
rungs sit low); both stay well under their lines on either reading. Censored blip at p 20 reads
9.24 designs at the rung (records 7.55 of them), within the 8 designs + records line.

Separable on the row-blocked walk (`1c0afbfb`), this thread's probe (`ru_maxrss`, one fit, unit
8n(len(baseline)+2)): excess 0.88 GB (15.3 units) at 100k, 2.40 GB (13.9) at 300k; two-point 1M
about 7.7 GB against 8.51 GB. Traced peak at 100k 14.2 units (was 42.1), records 6.25. The
addendum's ladder cells (`ladder/cand-1c0a/`, the judged numbers) give 6.90 GB, met.

Wall time (candidate / base at n100k): blip 0.43, blip censored 0.52, SNMM 1.79 (stated cost:
gathers from the column-ordered baseline), learned 0.80, separable 1.29 at n100k and 0.67 at n300k (`ladder/cand-1c0a/`).

## Memory guard

`hazard_separable` constants refitted on the row-blocked walk: `guard-refit/README.md`.
