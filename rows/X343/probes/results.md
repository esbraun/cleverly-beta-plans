# X343 probe results

Run on 2026-12-27 against cleverly-tmle `018cb821` (the head of PR 1333, X336), in sample unless a line says otherwise. Every script takes the number of draws first. They run with `PYTHONPATH=<checkout>/src:<checkout>`.

- "Shown" and "withheld" are the counts of intervals and the coverage of the nominal 95% interval that main reports, or would report. A coverage from 150 draws has a Monte Carlo error up to .04, from 300 up to .03.
- "Constant" means that every observed outcome in the deciding group is the same.
- "New rule" is plan section 2.2: e < 1/2 or s > .10.

## 1. Longitudinal working models (`laws.py`, `sim.py`)

`LTMLE(msm=)`, 600 rows, two nodes, never and always. The coefficient of the modifier.

| law | shown today | of these, constant | not constant | withheld by the new rule | kept |
| --- | --- | --- | --- | --- | --- |
| `plain`: cost, 12 rows, P(cost) .1, identity link | 255: .753 | 122: .557 | 133: .932 | 142: .620 | 113: .920 |
| `cont`: the same and a continuous modifier | 280: .804 | 143: .678 | 137: .934 | 172: .733 | 108: .917 |
| `eff`: the regimen has an effect outside the group | 266: .786 | 129: .636 | 137: .927 | 158: .703 | 108: .907 |
| `plain@24`: 24 rows | 297: .785 | 94: .415 | 203: .956 | 111: .505 | 186: .952 |
| `k40`: 40 rows, P(cost) .05 | 300: .890 | 117: .761 | 183: .973 | 120: .767 | 180: .972 |
| `plain-cv`: five folds | 251: .813 | 121: .669 | 130: .946 | 148: .730 | 103: .932 |
| `cont-cv`: five folds | 264: .818 | 134: .687 | 130: .954 | 161: .739 | 103: .942 |
| `logmid`: log link, the group at an interior value | 271: .871 | 120: .783 | 151: .940 | 133: .805 | 138: .935 |
| `score4`: a score of 1 to 5, the group at 4 | 265: .917 | 142: .937 | 123: .894 | 170: .947 | 95: .863 |
| `bin`: binary, 12 rows | 130: .885 | 0 | 130: .885 | 35: 1.000 | 95: .842 |
| `dose02`: cost, 12 doses near 1, the others under .02 | 279: .624 | no exact cell | | 165: .442 | 114: .886 |
| `dose02@24` | 300: .693 | | | 106: .274 | 194: .923 |
| `dose1`: the others under .1 | 294: .867 | | | 161: .820 | 133: .925 |
| `dose1c`: the same, events common elsewhere | 294: .864 | | | 137: .832 | 157: .892 |
| `bdose`: binary, as `dose02` | 274: .464 | | | 188: .282 | 86: .860 |
| `bdose@24` | 299: .709 | | | 105: .210 | 194: .979 |
| `bdose@40` | 300: .887 | | | 28: .036 | 272: .974 |
| `bdoselog`: logit link | 251: .888 | | | 163: .883 | 88: .898 |

The regimen coefficient reads no thin group. No law withholds it, and it covers .93 to .96.

**The scope's table, read again.** Its line "not zero" (.88) counts all 12 outcomes. The fit sees only the rows that follow a regimen, about 6. When those are all 0 the fit is silent although an unobserved outcome is not. Split by what the fit sees, the fits that vary cover .93.

## 2. Averages over many modifier cells

600 rows, risk .05, three binary modifiers and their products with the regimen (`mods`), or two and saturated (`sat`, `bsat`).

| estimate | today | any loading on a silent direction withholds | s > .10 withholds |
| --- | --- | --- | --- |
| `mods`, average effect | 300: .940 | withholds 241 that cover .938 | withholds 112, keeps 188: .941 |
| `mods`, average mean | 300: .897 | withholds 175: .840 | withholds 113: .761, keeps 187: .979 |
| `mods2` (risk .10), average effect | 300: .947 | withholds 126: .921 | withholds 17, keeps 283: .947 |
| `mods2`, average mean | 300: .930 | withholds 77: .883 | withholds 38: .895, keeps 262: .935 |

Main uses "any loading" for saturated models. It then shows 43 of 299 average effects of `sat`, and the 256 withheld ones cover .953.

## 3. Survival, hazard, SDR and blip (`surv.py`, `oth.py`)

| fit | shown today | withheld by the new rule | kept |
| --- | --- | --- | --- |
| `LTMLE`, survival panel, 16 high doses of 800, identity | 150: .760 | 42: .262 | 108: .954 |
| the same, logit link | 150: .893 | 44: .773 | 106: .943 |
| the same, a group in place of the dose, identity | 98: .969 | 6: 1.000 | 92: .967 |
| the same, logit | 98: .969 | 10: 1.000 | 88: .966 |
| hazard `LTMLE`, dose, identity | 300: .793 | 79: .241 | 221: .991 |
| hazard, dose, logit | 300: .880 | 86: .628 | 214: .981 |
| hazard, group, identity | 199: .995 | 22: 1.000 | 177: .994 |
| `SDR`, cost group, 12 rows | 184: .625 | 118: .525 | 66: .803 |
| `SDR`, binary group, 12 rows | 90: .867 | 24: 1.000 | 66: .818 |
| `SDR`, cost dose | 200: .520 | 123: .301 | 77: .870 |
| `SDR`, binary dose | 200: .490 | 123: .228 | 77: .909 |
| `BlipProjection`, node 2, V and X, cost, an effect in the group | 295: .895 | 167: .856 | 128: .945 |
| the same, binary | 123: 1.000 | 0 | 123: 1.000 |
| the same, dose, no effect of treatment, cost | 300: .990 | 99: .980 | 201: .995 |

**One count for all nodes fails on a survival panel.** An event at node 1 carries a smaller inverse weight than a row without an event at node 2. A count that puts both in one sum withheld 25 of 38 good group intervals (60 draws). The count by node of plan section 2.2 withholds 6 of 98 (150 draws).

## 4. Point fits (`pt.py`)

600 rows, in sample. The coefficient of the modifier in `TMLE(msm=)` on the treatment, V and X, 150 draws, and `cate_projection[V]` on V and X, 400 draws.

| fit | shown today | withheld by the new rule | kept |
| --- | --- | --- | --- |
| `msm`, cost group | 150: .700 | 45: .178 | 105: .924 |
| `msm`, binary group | 150: .740 | 45: .133 | 105: 1.000 |
| `msm`, cost dose | 150: .633 | 57: .175 | 93: .914 |
| `msm`, binary dose | 150: .687 | 57: .175 | 93: 1.000 |
| projection, cost group, risk .5 and .1 by arm | 400: .912 | 233: .901 | 167: .928 |
| projection, binary group | 399: .935 | 240: .892 | 159: 1.000 |
| projection, cost dose | 400: .920 | 5: .400 | 395: .927 |
| projection, binary dose | 399: .917 | 5: .200 | 394: .926 |

With no effect at all the projection's intervals cover .97 to .99, also those that the rule withholds: both arms then predict 0.

## 5. The cut of e

Shown fits of section 1, all laws together, by e. Varying groups are those whose s is at most .10.

| e | varying group | dose laws |
| --- | --- | --- |
| under .1 | 7: .86 | 486: .49 |
| .1 to .2 | 33: .94 | 302: .40 |
| .2 to .3 | 57: 1.00 | 105: .85 |
| .3 to .5 | 162: 1.00 | 160: .75 |
| .5 to .8 | 195: .96 | 174: .95 |
| .8 and more | 1,428: .92 | 1,064: .93 |

Between .3 and .5 the 25 fits of `bdose@40` cover 0. Those of a varying group cover 1 because one event in 6 rows puts the estimate on the other side of the truth. No cut separates the two; 1/2 is the one X327 uses.

## 6. The form that the plan specifies

Sections 1 to 3 took s from the working variances of the fluctuation pieces. The plan takes it from the reported variance, with the rows read from the cells' nodes, so that one function serves every longitudinal estimator (`final` in `sim.py`). On 200 draws of 8 laws the decision differs in at most 5% of the draws for a coefficient of a thin group (9 of 168 on `eff`, 9 of 200 on `dose02@24`, at most 4 on the others), and in at most 13% for an average of `mods`, whose s lies near the cut. The kept intervals cover the same or up to .02 more: `eff` .915 against .908, `k40` .983 and .983, the average effect of `mods` .944 against .935. The `SDR` lines above use this form.
