# X151-F5 D5 result

D5 ran at `RUN=9daf50e223` (phase A, the selection grid and the SL residual cell) and at key
`45d84bab81_a8e33bfe54` (phase B, calibration). `d5_select.py` and `d5_calibrate.py` read the
committed units under `units/`. Their whole output is in `select-output.txt` and
`calibrate-output.txt`. This page reads those outputs under the declaration's rules. It changes no
threshold, seed or result. Nothing was rerun. The readings under `exploratory/` read the same
committed units. They are not rules and they gate nothing.

## Selection

| constant | selected | library name |
| --- | --- | --- |
| allowance b | 0 | `ARM_LEVERAGE_ALLOWANCE` |
| cross-fitted floor F | 20 | `ARM_SUPPORT_FLOOR` |
| in-sample floor F_is | 160 (rung 16F) | `ARM_SUPPORT_FLOOR_IN_SAMPLE` |

- **Rule 1'.** It passes at (b=0, F=20), with Holm at 0.01 over m = 570 tests and no rejection. The
  pass is marginal. The smallest p is 2.12e-05 against a first-step threshold of 1.75e-05, and it
  comes from L0.02_id EY1 in [F, 4F/3). At (b=1, F=20) the smallest p is 2.73e-04.
- **Failing neighbours.**
  - (b=0, F=15) fails rule 1' with 23 rejections, in L0.01 and ATT30_0.7/0.8.
  - (b=0, F=25) fails rule 3'(a), with an ATE share of 0.9898.
- **Rule 2'.** It rejects nothing. The near-floor bands pool to 0.9434 for the contrast (n 20690)
  and 0.9417 for the arm mean. Both are above the CP99 bar of 0.92.
- **Rule 3'.**
  - (a) Supported shares are 0.9966 for the ATE, 0.9956 for the ATT, 0.9980 for EY0 and 0.9986
    for EY1.
  - (b) The width multiplier is 1.0083 at the median and 1.0215 at p90.
  - (c) At ct_equal100 the multiplier medians are 1.05-1.10, and p90 reaches 1.337 for the ATT.
- **Rule 6'.** No condition holds. No replicate errored. Routing touches 17 of 173 cells, and the
  routing agrees with the units.
- **In-sample rungs.** F_is rungs 20, 40 and 80 fail. The failures are IS_L0.02_noid, W0.03, W and
  IS_L0.05_noid ATT. Rung 160 passes.

## Calibration (6b.6)

At lo = 0.02, b = 0 and F = 20, 542 of 600 replicates are supported.

| estimand | coverage | CP99 interval | SE ratio | upper bound |
| --- | --- | --- | --- | --- |
| ATE | 0.9428 | [0.9121, 0.9654] | 0.939 | 1.016 |
| EY1 | 0.9520 | [0.9232, 0.9725] | 0.953 | 1.031 |

The flag does not trigger, so b = 0 stands.

## Rule 1' and rule 4' read the same band differently, by design

At the selection, L0.02_id EY1 [F, 4F/3) passes rule 1', yet rule 4' files it with p = 3.86e-11.
I traced both rules through `d5_select.py`. They read the same band, the same count `c_lab` and the
same fits, but they test different nulls at different levels:

| rule | null | test | Holm level | family |
| --- | --- | --- | --- | --- |
| rule 1' | 0.935, the E4 per-cell tolerance | `binom.cdf(x, n, TAU)` | 0.01 | 570 coverage and SE-ratio tests |
| rule 4' | 0.95 | `p_file = binom.cdf(x, n, POOL_NULL)` | 0.05 | 285 coverage tests, point coverage below 0.92 |

The band covers 1054 of 1167 fits (0.9032). Under 0.935 the p is 2.117e-05. That misses the first
Holm step by a factor of 1.2. Under 0.95 the p is 3.857e-11.

This is the behaviour that plan §6b.5 and the declaration specify. It is not a code bug, and the
selection stands. Rule 4' exists to name the cells that the per-cell tolerance lets through.

## Rule 4' findings

At the selection, rule 4' lists 14 cell-estimands whose CP99 lower end is below 0.92, and 5 bands.
The column "b=4" is exploratory: the same fits, read at allowance 4, from `exploratory/explore-output.txt`.

| cell | estimand | n | coverage | CP99 lower | b=4 | group |
| --- | --- | --- | --- | --- | --- | --- |
| L0.02_id | ey1 | 1641 | 0.9141 | 0.8947 | 0.9433 | A |
| L0.02_id | ate | 1641 | 0.9250 | 0.9067 | 0.9458 | A |
| ATT30_0.8_id | ate | 1732 | 0.9365 | 0.9199 | 0.9538 | B |
| ATT30_0.8_id | ey1 | 1732 | 0.9307 | 0.9135 | 0.9457 | B |
| L0.02_noid | ey1 | 1635 | 0.9339 | 0.9165 | 0.9541 | B |
| S0.01_4 | ate | 1195 | 0.9314 | 0.9103 | 0.9498 | C |
| S0.01_4 | ey1 | 1195 | 0.9238 | 0.9019 | 0.9423 | C |
| SATT0.01_3 | att | 2000 | 0.9240 | 0.9075 | 0.9345 | C |
| ATT6_0.9_noid | att | 331 | 0.9335 | 0.8901 | 0.9637 | D |
| mix6_noid | att | 343 | 0.9329 | 0.8903 | 0.9650 | D |
| L0.01_id | ate, ey1 | 33 | 0.9091 | 0.7053 | 0.9394 | E |
| L0.01_noid | ate | 46 | 0.9565 | 0.8137 | 0.9783 | E |
| L0.01_noid | ey1 | 46 | 0.9348 | 0.7812 | 0.9565 | E |

All 5 bands are L0.02_id bands:

| estimand | band | n | coverage | p against 0.95 |
| --- | --- | --- | --- | --- |
| EY1 | [F, 4F/3) | 1167 | 0.9032 | 3.86e-11 |
| EY1 | [F, 2F) | 1639 | 0.9140 | 6.54e-10 |
| EY1 | c_fac < F | 1095 | 0.9059 | 1.28e-09 |
| ATE | [F, 4F/3) | 1167 | 0.9160 | 6.63e-07 |
| ATE | c_fac < F | 1105 | 0.9176 | 3.51e-06 |

In sample at F_is = 160, rule 4' files W, W0.03, W0.08 and W0.16 EY0. Each has 1 to 3 supported
fits, which is a vacuous reading (group F).

**What the cell bar means at these counts.** Suppose a cell's true coverage is exactly the E4
tolerance of 0.935. Then the CP99 bar of 0.92 files it with these probabilities:

| supported fits | filing probability |
| --- | --- |
| 331 | 0.95 |
| 1195 | 0.76 |
| 1635 | 0.64 |
| 2000 | 0.51 |

At a true 0.95 the probability is 0.06 at 1195 fits, and at most 0.011 from 1635 fits up. A cell
filing at 1200 to 2000 fits therefore says that coverage is below 0.95. It does not say that
coverage is below the tolerance.

## Diagnosis by group

- **A. L0.02_id, a clustered shortfall near the floor.** This is the one finding that reads as a
  defect, not as tolerance.
  - The shortfall sits in c_fac < F. The c_fac < F stratum covers 0.906 for EY1 and 0.918 for the
    ATE. The unclustered twin L0.02_noid covers 0.934 and 0.942 over all its supported fits.
  - Per law, the matched twin difference is d = -0.029 (z -2.66) for EY1 and -0.027 (z -2.70) for
    the ATE. L0.03_id shows the same sign: d = -0.036 (z -2.34) for EY1 and -0.027 (z -1.92) for
    the ATE.
  - The ATT30_id cells come from the same mix(30, ., .) family, yet show d of about 0 (z from -0.8
    to +1.4). So the declared twin test pools 12 cells and dilutes the effect. Its pooled d is
    -0.0063 with an upper bound of +0.0007, so it does not trigger.
  - There is no constant-cluster artefact: const_cl is 0 everywhere, the median number of clusters
    is 100 and c_fac / c_lab is about 0.75.
  - A cluster-count degrees-of-freedom alone does not close the gap. Putting the t quantile at
    max(c_fac - 1, 1) moves EY1 from 0.906 to 0.913 and the ATE from 0.918 to 0.925.
  - The allowance does close it. At b=4, L0.02_id covers 0.943 for EY1 and 0.946 for the ATE.
    That suggests the clustered factor count understates leverage in the L-ladder laws. The
    allowance is global, though, and b = 0 is selected.
- **B. Point coverage at the tolerance.** ATT30_0.8_id and L0.02_noid EY1 have point coverage of
  0.931-0.937 at 1600-1700 fits, consistent with 0.935. Rule 1' p-values are 0.24-0.60.
- **C. Steep-tail truncation.** S0.01_4 and SATT0.01_3 belong to the steep-tail family, which plan
  §6b.4 treats as a documented limit.
  - SATT0.01_3 barely moves with b (0.924 to 0.935), so its shortfall is not leverage-shaped.
  - The SL residual cell SL_S0.01_4 covers 0.945 for the ATE (CP99 lower end 0.910, SE ratio
    0.899), against 0.931 for the C = 1 learner. Part of the S0.01_4 shortfall is therefore
    learner-made.
- **D. ATT6_0.9_noid and mix6_noid.** Both are the same law, at about 337 supported fits each and
  point coverage of 0.933. At that count the bar files a true 0.935 cell with probability about
  0.95.
- **E. L0.01, about 40 supported fits.** These readings are uninformative.
- **F. In-sample W EY0, 1 to 3 supported fits.** Under F_is = 160, W's in-sample fits are almost
  all labelled.

## Rule 5

- **Routed readings.** None of the 17 is a finding: every CP99 lower end is at least 0.93.
- **Residual families at the selection.**

  | family | estimand | coverage | shipped | status |
  | --- | --- | --- | --- | --- |
  | S0.01_4 | ATE | 0.931 | 0.908 | persists, short (group C) |
  | S0.01_4 | EY1 | 0.924 | 0.894 | persists, short (group C) |
  | SATT0.01_3 | ATT | 0.924 | 0.910 | persists, short (group C) |
  | ATT30_0.8_id | EY1 | 0.931 | 0.914 | persists (group B) |
  | L0.01_id | ATE, EY1 | 0.909 on 33 fits | — | persists (group E) |
  | W | EY0 | 1.0 on 2 fits | — | persists (group F) |
  | W | ATE, EY1 | no supported fits | — | persists (group F) |
  | ATT30_0.7_id | EY1 | 0.941 | — | no longer short |
  | ATT30_0.85_id | EY1 | 0.950 | — | no longer short |
  | L0.1_id | EY0 | 0.947 | — | no longer short |

## Twin test

The test matched 10590 of 10614 pairs over 223 keys. The pooled d is -0.00632 with SE 0.00303, so
d + z0.99 SE = +0.00074. That is above 0, so the test does not trigger and the twin label is not
applied. The per-law reading under group A is exploratory. It cannot change this outcome inside D5.

## Recommended responses

The project rule is to fix within the row, and to accept a red cell only with a named owner. Any
change to the label rule or to the constants needs a declared fresh run. None is implemented here.

| group | recommendation | what it needs |
| --- | --- | --- |
| A | **Further fix within X151.** Declare a D6 fresh run on the clustered L-ladder and ATT30 cells (id and noid) that compares two candidates: the twin label (`clustered & c_lab >= F & c_fac < F & const_cl == 0`) and a clustered-only allowance on `vs_cl`. Either one fixes the twin test as a per-law reading, at the same Holm family size, in place of the pooled one. Until then, the filed blocker lets the registered study report these cells as reported, not gated (plan §7). Owner: X151. | A declared fresh run. It changes the label rule or a constant, so an Opus review alone does not suffice. |
| B | Owner X151. Read again in the registered study at its larger R. No fix: the readings are consistent with the E4 tolerance. | Owner acceptance |
| C | Documented limit, owner X151, cross-referenced to X182-F5 (the truncation remainder). The SL cell says the learner explains part of it. | Owner acceptance (Eric confirms the owner) |
| D | Size the registered study's ATT control by supported fits, so the CP99 bar is informative. Owner X151. | Registered-study design |
| E | The registered study's safety block below the floor. Closes on owner acceptance. | Owner acceptance |
| F | Close: W's in-sample fits are effectively all labelled at F_is = 160. | Owner acceptance |

**Statistical recommendation for A.** I would not raise b globally for one law family. b = 0 passes
everywhere else, and b = 1 or more widens every supported interval. A clustered-only correction
that targets the L-ladder near-floor stratum is the better fix. Of the two candidates, the
clustered allowance keeps fits estimable that the twin label would refuse. It should be preferred
if the fresh run shows both reach 0.935.

**Eric decides:**

1. Whether F5 registers and ships with group A as a documented limit and a filed blocker, or holds
   for the D6 fix.
2. The named owner and acceptance for groups B to F in the roadmap's Red-cell owners table.

## Carried forward

- The library constants are b = 0, F = 20 and F_is = 160, set on the tmle branch with a reference
  to this result (plans commit 83106aa1).
- The registered `sparse-arm-support` study pins them.
- Then come the joint F1+F5 regeneration brief and the fold-in.
