# X343 probe results

Run on 2026-12-27 and 28 against cleverly-tmle `018cb821` (the head of PR 1333, X336), in sample unless a line says otherwise. Every script takes the number of draws first, then the laws. They run with `PYTHONPATH=<checkout>/src:<checkout>`.

- "Shown", "withheld" and "kept" are counts of intervals and the coverage of the nominal 95% interval. "Withheld" and "kept" split today's shown intervals by the rule of [plan](../plan.md) section 2.2, $s > .10$.
- A coverage from 150 draws has a Monte Carlo error up to .04, from 300 up to .03.
- "Count" is X327's event count, $e < 1/2$ or $s > .10$, which plan rev 1 used.
- `@k` is the size of the thin group or the number of high doses. It is 12 without it.

## 1. Longitudinal working models (`laws.py`, `sim.py`)

`LTMLE(msm=)`, 600 rows, two nodes, never and always, model 1, d, v. The coefficient of the modifier.

| law | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `plain`: cost, P(cost) .1 against .5, identity link | 266: .786 | 129: .636 | 137: .927 | 158: .703 |
| `plain@24` | 297: .785 | 94: .415 | 203: .956 | 111: .505 |
| `plain-cv`: five folds | 251: .813 | 121: .669 | 130: .946 | 147: .728 |
| `cont`: and a continuous modifier | 280: .804 | 143: .678 | 137: .934 | 171: .731 |
| `cont-cv` | 264: .818 | 134: .687 | 130: .954 | 160: .738 |
| `eff`: the regimen has an effect outside the group | 255: .753 | 122: .557 | 133: .932 | 148: .628 |
| `k40`: 40 rows, P(cost) .05 | 300: .890 | 117: .761 | 183: .973 | 118: .763 |
| `logmid`: log link, an interior value | 271: .871 | 120: .783 | 151: .940 | 135: .807 |
| `score4`: a score of 1 to 5, the group at 4 | 265: .917 | 142: .937 | 123: .894 | 168: .946 |
| `bin`: yes/no, 12 rows | 130: .885 | 0 | 130: .885 | 35: 1.000 |
| `dose02@24`: cost, high doses, the others under .02 | 300: .693 | 85: .129 | 215: .916 | 103: .252 |
| `dose1`: the others under .1 | 294: .867 | 149: .805 | 145: .931 | 166: .825 |
| `dose1c`: the same, events common elsewhere | 294: .864 | 138: .812 | 156: .910 | 139: .835 |
| `bdose`: yes/no, risk .3 to .1 | 274: .464 | 153: .118 | 121: .901 | 187: .278 |
| `bdose@24` | 299: .709 | 85: .012 | 214: .986 | 103: .194 |
| `bdose@40` | 300: .887 | 27: .000 | 273: .974 | 28: .036 |
| `low@24`: yes/no, risk .3 to .05 | 300: .650 | 152: .322 | 148: .986 | 171: .404 |
| `big@40`: yes/no, risk .3 to .03 | 300: .827 | 126: .603 | 174: .989 | 123: .626 |
| `big@60` | 300: .880 | 83: .602 | 217: .986 | 1: 1.000 |
| `big@120` | 300: .960 | 22: .909 | 278: .964 | 0 |
| `bdoselog`: logit link | 251: .888 | 129: .860 | 122: .918 | 161: .882 |
| `nomain`: V only through V times X | 164: .890 | 144: .882 | 20: .950 | 116: .888 |
| `heavyn`: a normal outcome, a lognormal modifier | 294: .901 | 0 | 294: .901 | 0 |
| `heavyb`: the same modifier, yes/no, risk .3 | 298: .889 | 1: 1.000 | 297: .889 | 17: .824 |
| `heavyb2`: log SD 1.5 | 294: .874 | 24: .708 | 270: .889 | 58: .793 |
| `heavyr`: risk .05 | 292: .853 | 92: .609 | 200: .965 | 181: .796 |
| `heavyr2`: log SD 1.5 | 271: .830 | 160: .725 | 111: .982 | 219: .795 |
| `slope`: a normal modifier, risk .02, 1,000 rows | 296: .949 | 36: .750 | 260: .977 | 4: 1.000 |

The interaction of 12 high doses with the regimen (`dint`): 274: .912 today, 242: .909 withheld, 32: .938 kept. The regimen coefficient reads no thin group. No law withholds it, and it covers .93 to .96.

## 2. Averages, and models with many terms

600 rows, risk .05 (`mods`) or .10 (`mods2`), three binary modifiers of prevalence .5, .3 and .1 and their products with the regimen.

| estimate | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `mods`, average effect | 300: .940 | 50: .820 | 250: .964 | 116: .905 |
| `mods`, average mean | 300: .897 | 49: .469 | 251: .980 | 99: .727 |
| `mods`, the rare modifier | 300: .697 | 152: .461 | 148: .939 | 171: .515 |
| `mods`, the rare modifier by regimen | 300: .950 | 212: .934 | 88: .989 | 231: .939 |
| `mods`, the regimen at 0 | 300: .947 | 31: .839 | 269: .959 | 58: .914 |
| `mods2`, average effect | 300: .947 | 4: .750 | 296: .949 | 11: .909 |
| `mods2`, average mean | 300: .930 | 12: .500 | 288: .948 | 32: .781 |
| `mods2`, the rare modifier | 300: .703 | 76: .066 | 224: .920 | 77: .078 |
| `mods2`, the rare modifier by regimen | 300: .957 | 124: .927 | 176: .977 | 124: .927 |
| `mods2`, the regimen at 0 | 300: .963 | 2: .500 | 298: .966 | 4: .750 |

`constant_cells`' rule, any loading on a silent direction, would withhold 241: .938 and 175: .840 of the average effect and mean of `mods`. Main uses it for saturated models: it shows 43 of 299 average effects of `sat`, and the 256 withheld ones cover .953.

`many_<n>_<k>_<prevalence>_<risk>`: k binary modifiers, no effect of anything.

| law | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `many_1000_10_.2_.03`, d | 499: .946 | 18: .722 | 481: .954 | 235: .949 |
| `many_1000_10_.2_.03`, first modifier | 472: .962 | 26: 1.000 | 446: .960 | 199: .970 |
| `many_1000_10_.2_.05`, d | 500: .922 | 0 | 500: .922 | 38: .921 |
| `many_1000_10_.2_.05`, first modifier | 495: .943 | 0 | 495: .943 | 29: .966 |
| `many_2000_20_.3_.02`, d | 300: .950 | 35: .857 | 265: .962 | 187: .941 |
| `many_2000_20_.3_.02`, first modifier | 300: .950 | 48: .917 | 252: .956 | 187: .957 |

## 3. Survival, hazard, competing causes and repeated outcomes (`survm.py`, `surv.py`, `othm.py`)

1,000 rows, two event nodes, the coefficient of the modifier. `dose` has node risk .25 to .05, `late` .15, falling to .05 at node 2 only.

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `LTMLE`, `dose24` | 300: .840 | 167: .719 | 133: .992 | 36: .167 |
| `LTMLE`, `dose40` | 300: .850 | 105: .629 | 195: .969 | 0 |
| `LTMLE`, `late24` | 296: .912 | 162: .852 | 134: .985 | 3: .000 |
| `LTMLE`, `late40` | 298: .943 | 122: .885 | 176: .983 | 0 |
| `LTMLE`, `group` | 256: .980 | 154: .968 | 102: 1.000 | 4: 1.000 |
| hazard, `dose24` | 150: .860 | 91: .780 | 59: .983 | 23: .130 |
| hazard, `dose40` | 150: .880 | 55: .709 | 95: .979 | 6: .000 |
| hazard, `late24` | 149: .913 | 91: .868 | 58: .983 | 2: .000 |
| hazard, `late40` | 149: .946 | 68: .897 | 81: .988 | 0 |
| hazard, `group` | 126: 1.000 | 79: 1.000 | 47: 1.000 | 3: 1.000 |

The hazard entries and residuals come from `walk_piece`, the silent parts from its linear map (`hz.py`). More nodes, 100 draws unless noted:

| fit | shown today | withheld | kept |
| --- | --- | --- | --- |
| hazard, 20 nodes of risk .5%, a group of 30% of 1,000 rows, v, 300 draws | 300: .993 | 16: .938 | 284: .996 |
| the same, d, 300 draws | 300: .980 | 0 | 300: .980 |
| hazard, 20 nodes, 20% of 2,000 rows, v | 100: 1.000 | 8: 1.000 | 92: 1.000 |
| hazard, 12 nodes of risk 1%, 50% of 500 rows, v | 100: .980 | 0 | 100: .980 |
| `LTMLE`, 10 nodes of risk 1%, 30% of 1,000 rows, v | 96: .958 | 2: .000 | 94: .979 |
| `LTMLE`, 4 nodes of risk .15, a tenth of it in the group from node 3, 24 rows, 200 draws | 200: .910 | 130: .892 | 70: .943 |
| the same, 80 rows, 200 draws | 200: .935 | 102: .971 | 98: .898 |
| `LTMLE`, 2 nodes, `early60`, 300 draws | 300: .950 | 17: .647 | 283: .968 |
| `LTMLE`, 2 nodes, `early40`, 300 draws | 300: .910 | 32: .562 | 268: .951 |
| hazard, 8 nodes, the same with 24 rows | 100: .960 | 93: .989 | 7: .571 |
| hazard, two causes, 2 nodes, 24 rows, risk .15, the group's risk of the cause at .3 of it | 82: 1.000 | 58: 1.000 | 24: 1.000 |
| the same, 40 rows, risk .2, both causes at .2 of it | 92: .957 | 59: .932 | 33: 1.000 |
| hazard, two causes, 300 of 1,000 rows, equal risks: 2 nodes at .05; 10 nodes at .01 | 100: .990; 100: .990 | 0; 1: 1.000 | 100: .990; 99: .990 |
| `LTMLE`, repeated yes/no outcome, 2 horizons, 24 of 600 rows, risk .1 against .3 | 99: .939 | 35: .857 | 64: .984 |
| the same, 300 of 1,000 rows, equal risks: 4 horizons at .02; 8 horizons at .01 | 100: .940; 86: .977 | 1: .000; 3: .667 | 99: .949; 83: .988 |

**Contrasts of a hazard fit** (`contrasts.py`), 300 draws. `two_<k>_<r>_<f>_<g>`: two causes of node risk r, two nodes, 1,000 rows, k thin rows whose risks are f and g of it. `hor_<k>_<r>_<f>`: one cause, horizons 1 and 2 and their product with the group. `avg_<r>_<s>`: two causes of risks r and s, 600 rows, three modifiers and their products with the regimen. Silent: at some node and for some cause the thin rows that follow a regimen have one value, also for the estimate of one cause, which does not read the other cause alone.

| law and estimate | shown today | withheld | kept | silent, withheld | varies, withheld |
| --- | --- | --- | --- | --- | --- |
| `two_24_.15_.3_1.`, one cause | 238: .996 | 161: .994 | 77: 1.000 | 160 of 193 | 1 of 45 |
| `two_24_.15_.3_1.`, difference | 238: .950 | 172: .936 | 66: .985 | 172 of 193 | 0 of 45 |
| `two_24_.15_.3_1.`, sum | 238: .945 | 177: .932 | 61: .984 | 177 of 193 | 0 of 45 |
| `two_40_.2_.2_.2`, one cause | 271: .970 | 150: .953 | 121: .992 | 150 of 224 | 0 of 47 |
| `two_40_.2_.2_.2`, difference | 249: .996 | 200: .995 | 49: 1.000 | 200 of 202 | 0 of 47 |
| `two_40_.2_.2_.2`, sum | 249: .960 | 199: .950 | 50: 1.000 | 199 of 202 | 0 of 47 |
| `two_40_.25_.1_.1`, one cause | 236: 1.000 | 164: 1.000 | 72: 1.000 | 164 of 222 | 0 of 14 |
| `two_40_.25_.1_.1`, difference | 180: 1.000 | 166: 1.000 | 14: 1.000 | 166 of 166 | 0 of 14 |
| `two_40_.25_.1_.1`, sum | 180: .983 | 166: .988 | 14: .929 | 166 of 166 | 0 of 14 |
| `hor_24_.15_.2`, group by horizon | 166: .759 | 127: .685 | 39: 1.000 | 127 of 127 | 0 of 39 |
| `hor_24_.15_.2`, group at horizon 2 | 193: 1.000 | 145: 1.000 | 48: 1.000 | 145 of 153 | 0 of 40 |
| `hor_40_.25_.2`, group by horizon | 269: .755 | 116: .431 | 153: 1.000 | 116 of 116 | 0 of 153 |
| `hor_40_.25_.2`, group at horizon 2 | 284: .958 | 130: .923 | 154: .987 | 130 of 131 | 0 of 153 |
| `avg_.05_.10`, average effect | 244: .980 | 0 | 244: .980 |  | |
| `avg_.05_.10`, average mean | 271: .956 | 0 | 271: .956 |  | |
| `avg_.03_.20`, average effect | 144: .979 | 4: .750 | 140: .986 |  | |
| `avg_.03_.20`, average mean | 201: .940 | 5: .400 | 196: .954 |  | |
| `two_40_.25_.2_1.`, one cause | 283: .965 | 151: .940 | 132: .992 | 151 of 160 | 0 of 123 |
| `two_40_.25_.2_1.`, difference | 283: .954 | 159: .943 | 124: .968 | 159 of 160 | 0 of 123 |
| `two_40_.25_.2_1.`, sum | 283: .958 | 150: .947 | 133: .970 | 150 of 160 | 0 of 123 |
| `two_24_.3_.2_1.`, one cause | 264: .981 | 183: .978 | 81: .988 | 183 of 196 | 0 of 68 |
| `two_24_.3_.2_1.`, difference | 264: .936 | 188: .920 | 76: .974 | 188 of 196 | 0 of 68 |
| `two_24_.3_.2_1.`, sum | 264: .932 | 187: .914 | 77: .974 | 187 of 196 | 0 of 68 |
| `two_60_.25_.1_1.`, one cause | 264: .992 | 161: .988 | 103: 1.000 | 161 of 161 | 0 of 103 |
| `two_60_.25_.1_1.`, difference | 264: .970 | 152: .961 | 112: .982 | 152 of 161 | 0 of 103 |
| `two_60_.25_.1_1.`, sum | 264: .970 | 142: .965 | 122: .975 | 142 of 161 | 0 of 103 |
| `two_40_.35_.1_1.`, one cause | 257: .992 | 173: .988 | 84: 1.000 | 173 of 175 | 0 of 82 |
| `two_40_.35_.1_1.`, difference | 257: .961 | 174: .954 | 83: .976 | 174 of 175 | 0 of 82 |
| `two_40_.35_.1_1.`, sum | 257: .953 | 161: .957 | 96: .948 | 161 of 175 | 0 of 82 |

With $\ell$ from the plan's weight, which cancels, none of the differences is withheld ([check](../evidence-review/contrasts.py)). The walk's map gives the solved loading to a relative $10^{-15}$.

## 4. SDR, IPSI and blips (`othm.py`)

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `SDR`, cost group, 12 rows | 185: .578 | 91: .352 | 94: .798 | 112: .429 |
| `SDR`, cost dose, 24 | 200: .670 | 50: .120 | 150: .853 | 62: .242 |
| `SDR`, yes/no dose, 24 | 200: .755 | 50: .060 | 150: .987 | 62: .242 |
| `SDR`, yes/no dose, 40 | 200: .890 | 16: .000 | 184: .967 | 17: .000 |
| `IPSI` at .5 and 2, yes/no dose, 24 | 200: .860 | 29: .138 | 171: .982 | 31: .161 |
| `IPSI`, yes/no group, 24 | 188: .947 | 15: .467 | 173: .988 | 13: .462 |
| `IPSI`, cost dose, 24 | 200: .795 | 29: .069 | 171: .918 | 31: .097 |
| `IPSI`, cost group, 12 | 147: .918 | 17: .706 | 130: .946 | 54: .833 |
| `IPSI`, interaction with the yes/no dose, 24 | 200: .975 | 153: .967 | 47: 1.000 | 49: .980 |
| blip, node 2, V and X, cost, an effect in the group, 12 rows | 195: .913 | 99: .869 | 96: .958 | 5: .400 |
| the same, 20 | 200: .930 | 65: .923 | 135: .933 | 0 |
| the same, 40 | 200: .925 | 26: .846 | 174: .937 | 0 |

Main withholds the constant yes/no groups already (`constant_cells`), so a yes/no blip cannot show the defect: 79: 1.000 shown, none withheld.

## 5. Point fits (`ptm.py`)

600 rows. The coefficient of the modifier in `TMLE(msm=)` on the treatment, V and X, and `cate_projection[V]` on V and X.

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `msm`, yes/no group, 12 | 300: .707 | 88: .000 | 212: 1.000 | 106: .170 |
| `msm`, yes/no group, 24 | 300: .913 | 20: .000 | 280: .979 | 21: .048 |
| `msm`, yes/no dose, 24 | 300: .890 | 20: .000 | 280: .954 | 21: .048 |
| `msm`, yes/no dose, 40 | 300: .923 | 1: .000 | 299: .926 | 0 |
| `msm`, cost group, 12 | 300: .677 | 88: .068 | 212: .929 | 106: .198 |
| projection, yes/no, risk .5 and .1 by arm, 24 | 300: .937 | 92: .880 | 208: .962 | 92: .880 |
| projection, cost, the same, 12 | 300: .923 | 180: .911 | 120: .942 | 180: .911 |
| projection, yes/no group without an effect, 24 | 300: .987 | 148: .973 | 152: 1.000 | 148: .973 |
| projection, yes/no dose without an effect, 24 | 300: .953 | 140: .900 | 160: 1.000 | 21: .905 |
| projection, the same, 40 | 300: .953 | 47: .809 | 253: .980 | 0 |

**A continuous dose, and the slope of a score** (`routes.py`). `dose_<k>_<r>_<s>`: 600 rows, a dose uniform on 0 to 1, `MSM.linear` in the dose and the group over the doses .1 to .9, k thin rows of risk r against s, 500 draws. `score_<k>_<n>_.02_.12_.4`: n rows, k scores of .9 to 1 with risks .02 and .12 by arm, the others 0 to .02 with risk .4, 500 draws at 600 rows and 300 at 2,000; `cv` has five folds. The slope is that of `assess_score()` on the difference scale. "One arm silent" means that the high scores of one arm have no event.

| law | shown today | withheld | kept | no event: withheld | one arm silent: withheld | varies: withheld |
| --- | --- | --- | --- | --- | --- | --- |
| `dose_24_.05_.35` | 500: .792 | 181: .431 | 319: .997 | 181 of 181, .431 | | 0 of 319 |
| `dose_40_.05_.35` | 500: .864 | 102: .363 | 398: .992 | 102 of 102, .363 | | 0 of 398 |
| `score_24_600` | 500: .842 | 431: .817 | 69: 1.000 | 96 of 96, .32 | 335 of 335, .96 | 0 of 69 |
| `score_24_600`, `cv` | 500: .854 | 431: .831 | 69: 1.000 | 96 of 96, .33 | 335 of 335, .97 | 0 of 69 |
| `score_24_2000`, `cv` | 300: .807 | 250: .768 | 50: 1.000 | 50 of 50, .000 | 200 of 200, .960 | 0 of 50 |
| `score_48_2000`, `cv` | 300: .940 | 184: .913 | 116: .983 | 9 of 9, .000 | 175 of 175, .960 | 0 of 116 |
| low scores to .13 with risk .05, 24 of 2,000, `cv`, 500 draws | 500: .858 | 403: .824 | 97: 1.000 | 75 of 75, .27 | 328 of 339, .951 | 0 of 86 |
| low scores to .15 with risk .4, the same | 500: .960 | 414: .957 | 86: .977 | 75 of 75, .88 | 339 of 339, .973 | 0 of 86 |
| low scores to .25 with risk .4, the same | 500: .960 | 392: .964 | 108: .944 | 75 of 75, .96 | 317 of 339, .965 | 0 of 86 |

Of the 251 fits without any event on the first four score laws, 224 read `supported` today.

**A few high doses while the others are spread out** (`wide.py`), 400 draws. `lt_2000_48_<c>_<r>_<b>`: a yes/no outcome at the end of two nodes, 2,000 rows, 48 doses of .9 to 1 and the others uniform on 0 to c, risk r + b v. `sv` is a survival outcome with that node risk, horizons 1 and 2 and a term for the horizon. `wt`: survey weights of log SD .5. `cl`: pairs as clusters. `o2`: two of the high doses are 2. Silent: at some node the high doses that follow a regimen have one value.

| law | shown today | silent and shown without the top group of plan 2.2 | withheld | kept | silent, withheld | varies, withheld |
| --- | --- | --- | --- | --- | --- | --- |
| `sv_2000_48_.3_.03_.06` | 400: .922 | 58: .776 | 4: .000 | 396: .932 | 4 of 58 | 0 of 342 |
| `sv_2000_48_.3_.05_0` | 400: .925 | 153: .869 | 62: .710 | 338: .964 | 62 of 153 | 0 of 247 |
| `sv_2000_48_.3_.15_-.12` | 400: .943 | 220: .927 | 222: .928 | 178: .961 | 222 of 223 | 0 of 177 |
| `lt_2000_48_.3_.03_.06_wt` | 400: .858 | 50: .240 | 49: .224 | 351: .946 | 49 of 50 | 0 of 350 |
| `lt_2000_48_.3_.03_.06_cl` | 400: .865 | 60: .233 | 60: .233 | 340: .976 | 60 of 60 | 0 of 340 |
| `lt_2000_48_.3_.03_.06` | 400: .863 | 60: .217 | 60: .217 | 340: .976 | 60 of 60 | 0 of 340 |
| `lt_2000_48_.3_.05_0` | 400: .880 | 136: .684 | 136: .684 | 264: .981 | 136 of 136 | 0 of 264 |
| `lt_2000_48_.3_.3_-.25` | 400: .930 | 103: .835 | 103: .835 | 297: .963 | 103 of 103 | 0 of 297 |
| `lt_2000_48_.3_.03_.06_o2` | 400: .850 | 56: .179 | 59: .169 | 341: .968 | 59 of 59 | 0 of 341 |
| `lt_2000_48_.3_.05_0_o2` | 400: .865 | 122: .631 | 136: .640 | 264: .981 | 136 of 136 | 0 of 264 |
| `lt_2000_48_.3_.03_.06_o2cl` | 400: .860 | 56: .232 | 59: .220 | 341: .971 | 59 of 59 | 0 of 341 |
| `lt_2000_48_.3_.05_0_o2cl` | 400: .870 | 122: .639 | 136: .654 | 264: .981 | 136 of 136 | 0 of 264 |

On the laws of sections 1 to 6 the top group moves few decisions. Taking the first gap whose group qualifies, in place of the first gap, moves none of them in these runs. It adds 3 withheld fits on `heavyb2`, 1 on `heavyr2`, 1 to 4 on each `IPSI` average law, 20 to 21 on `IPSI` interactions, and 3 on the projection of a dose with 40 high ones. All others stay the same.

## 6. Confounded treatment, weights, clusters and large groups (`laws.py`)

`conf_b_p_n`: X normal; L = .5X + noise; logit P(A1) = bX; logit P(A2) = bL + b(A1 - .5); risk p exp(.5L), no effect; a modifier of prevalence .5. Logistic treatment models. `-wt`: survey weights of log SD .5. `-cl`: pairs as clusters. `zero_n_q_p`: a cost, a share q of the rows with risk p and the others with .3.

| law | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `conf_1_.02_4000`, d | 500: .956 | 0 | 500: .956 | 88: .977 |
| `conf_1_.02_4000`, v | 500: .966 | 0 | 500: .966 | 88: .966 |
| `conf_1.5_.02_4000`, d | 200: .940 | 0 | 200: .940 | 126: .905 |
| `conf_1.5_.02_4000`, v | 200: .970 | 0 | 200: .970 | 126: .960 |
| `conf_1.5_.05_1000`, d | 198: .929 | 0 | 198: .929 | 103: .874 |
| `conf_1.5_.05_1000`, v | 198: .970 | 0 | 198: .970 | 104: .962 |
| `conf_1_.02_1000`, d | 196: .964 | 1: 1.000 | 195: .964 | 89: .966 |
| `conf_1_.02_1000`, v | 196: .980 | 1: 1.000 | 195: .979 | 90: .978 |
| `conf_1_.01_1000`, d | 182: .962 | 8: .875 | 174: .966 | 130: .954 |
| `conf_1_.01_1000`, v | 178: .978 | 9: .889 | 169: .982 | 127: .984 |
| `conf_1_.02_1000-wt`, d | 195: .949 | 0 | 195: .949 | 117: .923 |
| `conf_1_.02_1000-wt`, v | 194: .990 | 0 | 194: .990 | 115: 1.000 |
| `bdose@24-wt`, v | 190: .716 | 52: .038 | 138: .971 | 104: .500 |
| `bdose@24-cl`, v | 198: .722 | 52: .000 | 146: .979 | 66: .227 |
| `k40-wt`, v | 200: .945 | 79: .873 | 121: .992 | 104: .904 |
| `zero_1000_.2_.005`, v | 200: .935 | 119: .950 | 81: .914 | 119: .950 |
| `zero_1000_.5_.002`, v | 200: .955 | 0 | 200: .955 | 129: .938 |
| `zero_2000_.5_.0005`, v | 200: .925 | 0 | 200: .925 | 144: .917 |

With the survey weight left in $\ell$, `k40-wt` withholds 105: .905 and `bdose@24-wt` 77: .325.

## 7. The parts of the rule, and what it separates

**Each part alone** (`abl.py`), withheld fits. "Final" is the rule. $z$ is the number of standard deviations of noise.

| law | shown today | final | no .8 | no cap on the excess | $z=0$ | $z=2$ | no netting | no rule of three |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LTMLE`, `early60`: node risks .3 and .1 in the group, .05 and .1 elsewhere | 200: .945 | 10: .600 | 10: .600 | 1: .000 | 20: .750 | 2: .500 | 20: .750 | 10: .600 |
| `LTMLE`, `late24` | 198: .909 | 114: .851 | 114: .851 | 113: .850 | 123: .862 | 90: .811 | 123: .862 | 114: .851 |
| `LTMLE`, 4 nodes, 24 rows | 200: .910 | 130: .892 | 130: .892 | 130: .892 | 182: .912 | 76: .816 | 191: .906 | 130: .892 |
| the same, 80 rows | 200: .935 | 102: .971 | 102: .971 | 102: .971 | 140: .964 | 58: .948 | 144: .938 | 136: .963 |
| hazard, 12 nodes, 500 rows | 100: .980 | 0 | 0 | 0 | 2: 1.000 | 0 | 12: .917 | 0 |
| hazard, 20 nodes, 1,000 rows | 100: .990 | 7: .857 | 11: .909 | 7: .857 | 30: .967 | 2: 1.000 | 75: .987 | 7: .857 |
| hazard, 8 nodes, 24 rows | 100: .960 | 93: .989 | 92: .989 | 93: .989 | 96: .990 | 79: .987 | 100: .960 | 93: .989 |
| hazard, 20 nodes, 2,000 rows | 100: 1.000 | 8: 1.000 | 5: 1.000 | 8: 1.000 | 30: 1.000 | 0 | 65: 1.000 | 8: 1.000 |
| `big@40` | 200: .840 | 86: .628 | 91: .648 | 86: .628 | 86: .628 | 86: .628 | 86: .628 | 86: .628 |
| `mods`, average effect | 200: .930 | 29: .828 | 29: .828 | 29: .828 | 45: .889 | 17: .765 | 64: .906 | 29: .828 |
| `mods`, average mean | 200: .880 | 34: .412 | 31: .355 | 34: .412 | 57: .649 | 22: .227 | 66: .697 | 34: .412 |
| `slope` | 198: .944 | 25: .720 | 40: .750 | 25: .720 | 25: .720 | 25: .720 | 25: .720 | 25: .720 |
| `zero_1000_.5_.002` | 200: .955 | 0 | 0 | 0 | 0 | 0 | 0 | 129: .938 |

With whole rows in place of their silent part, d is withheld in 92 of 200 fits of `many_1000_10_.2_.03`, covering .978.

**The shares .9 and .8.** A thin group does not depend on .9. Before the .8 and the netting were added, `heavyr` withheld 167: .760 with a share of .8 in place of .9, 116: .655 with .9 and 75: .533 with .95. With .9 kept, the second factor gave on `heavyr`: 116: .655 without it, 108: .639 at .9, 92: .609 at .8 and 52: .442 at .5. On `slope`: 59: .797, 43: .767, 36: .750 and 19: .579. With the .9 alone, `gate.py` withheld 25 of 1,848 varying fits of `msm-low5@24`, all covering, and 20% of the dose fits whose only event sits in the lowest quarter of the high doses.

**Against the thin rows themselves** (`gate.py`), 500 draws a law, 1,000 for the point, projection and blip laws. The classes are those of plan section 2.3. `low`: yes/no, risk .3, falling to .05 with the dose. `low5`: a group at .05 against .5. `ipq`, `ips`: `IPSI` without and with the interaction. `beff9`: risks .9 and .1 by arm in the group. `effw`: the same for a cost and a blip. `early`: node risks in the group and elsewhere, node 1 and node 2.

| law | shown today | silent: withheld, coverage | varies: withheld, coverage |
| --- | --- | --- | --- |
| `blip-effw@24` | 1000: .915 | 288 of 288, .788 | 0 of 712, .966 |
| `cate-beff9@24` | 1000: .910 | 475 of 475, .821 | 0 of 525, .990 |
| `msm-low5@24` | 1000: .819 | 274 of 274, .343 | 0 of 726, .999 |
| `msm-low@24` | 1000: .776 | 251 of 251, .124 | 0 of 749, .995 |
| `bdose@24` | 498: .709 | 141 of 141, .007 | 0 of 357, .986 |
| `bdose@40` | 500: .888 | 45 of 45, .022 | 0 of 455, .974 |
| `big@60` | 500: .900 | 135 of 135, .681 | 0 of 365, .981 |
| `k40` | 500: .904 | 187 of 187, .781 | 0 of 313, .978 |
| `low@40` | 500: .800 | 148 of 148, .338 | 0 of 352, .994 |
| `ipq-low@24` | 500: .828 | 107 of 107, .196 | 0 of 225, 1.000 |
| `ips-low@24` | 500: .820 | 107 of 107, .271 | 0 of 225, 1.000 |
| `low@24-cl` | 494: .666 | 249 of 249, .345 | 0 of 245, .992 |
| `low@24-wt` | 490: .720 | 249 of 249, .462 | 0 of 241, .988 |
| `sdr-low@40` | 500: .806 | 141 of 141, .376 | 0 of 359, .975 |
| `haz-dose40-identity` | 500: .904 | 183 of 186, .758 | 0 of 314, .990 |
| `lt-dose40-identity` | 500: .854 | 184 of 186, .640 | 0 of 314, .981 |
| `lt-early40_.2_.05_.1_.1-identity` | 500: .922 | 61 of 88, .727 | 0 of 412, .964 |
| `lt-early60_.3_.05_.1_.1-identity` | 500: .938 | 37 of 58, .810 | 0 of 442, .955 |
| `lt-late24-identity` | 491: .908 | 278 of 300, .857 | 0 of 191, .990 |

`ipq-low@24`: 0 of 168 either-way fits withheld, 1.000.  
`ips-low@24`: 56 of 168 either-way fits withheld, .929.  

## 8. The parametric g-formula (`gf.py`)

600 rows, two nodes, P(A) = sqrt(.1) or sqrt(.2) at each. The mean of "always", whose followers are few and may all be 0. 500 draws a law.

| outcome, followers, risk | followers vary | followers constant | constant: mean standard error against the spread |
| --- | --- | --- | --- |
| cost, additive, 10%, .05 | 479: .946 | 21: .905 | .0380, .0361 |
| cost, additive, 10%, .02 | 347: .945 | 153: .941 | .0361, .0366 |
| cost, additive, 20%, .02 | 451: .940 | 49: .898 | .0241, .0222 |
| yes/no, logit, 10%, .05 | 479: .931 | 21: .714 | .0106, .0124 |
| yes/no, logit, 10%, .02 | 347: .937 | 153: .817 | .0060, .0065 |

## 9. X327's count on structural nested means (`snmm.py`)

`StructuralNestedMean`, five folds, the coefficient of V in the blip of node 2, 200 draws. Dose laws: 1,000 rows, effect .25 at the high dose, untreated risk .05 there. "Silent" means that one arm of the high doses has no event.

| law | silent, shown | not silent, shown | withheld |
| --- | --- | --- | --- |
| 24 high doses | 86: .907 | 112: .973 | 1 |
| 40 | 65: .954 | 135: .919 | 0 |
| 60 | 35: .886 | 165: .964 | 0 |
| confounded, 1,000 rows, risk .02 | | 198: .939 | 2 |
| confounded, 1,000 rows, risk .05 | | 200: .945 | 0 |
| confounded, 4,000 rows, risk .01 | | 200: .980 | 0 |

## 10. The census, and other cuts (`census.py`, `diag4.py`, `parts.py`, `r9.py`, `size.py`)

Run on 2026-12-28 with the finished rule on the row's branch. The scripts read their helpers and saved draws from one scratch folder, so paths need a change to run them again.

**Census.** The first 400 fits that main shows, on the study's own seeds.

| cell | new withholdings | new labels |
| --- | --- | --- |
| `rows_binary`, `packed_ratio`, `dense_hazard` | 0 | 0 |
| `rows_hazard`: V, A V | 0, 39 | 0, 36 |
| `rows_competing`: V_1, V_2, a_V_1, a_V_2 | 3, 6, 40, 48 | 13, 8, 81, 65 |
| `score_assessment`: `paired_2k`, `paired_trial_2k`, `paired_crr_4k`, `paired_dr_4k`, `paired_crr_dr_4k`, `single_crr_4k` | 0 | 0 |
| `score_assessment_compositions`: all five groups | 0 | 0 |
| `replicate-thin-projections`: `score_brr` | 0 | 0 |

**Coverage by cut.** Each entry is count: coverage. "Lost" are the shown intervals of main with $s$ above the cut.

| law | all | lost at .1 | kept | lost at .2 | kept | lost at .3 | kept | lost at .5 | kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rows_hazard`, a_V | 3000: .951 | 243: .868 | .958 | 146: .795 | .959 | 84: .679 | .959 | 20: .200 | .956 |
| `rows_competing`, a_V_1 | 900: .948 | 79: .886 | .954 | 40: .775 | .956 | 19: .632 | .955 | 9: .667 | .951 |
| `rows_competing`, a_V_2 | 898: .939 | 119: .807 | .959 | 80: .762 | .956 | 52: .635 | .957 | 34: .471 | .957 |
| `rows_competing`, V_1 | 900: .962 | 4: .500 | .964 | 0 | .962 | 0 | .962 | 0 | .962 |
| `rows_competing`, V_2 | 900: .947 | 11: .455 | .953 | 7: .429 | .951 | 3: .000 | .950 | 1: .000 | .948 |
| `surv-early40` | 300: .910 | 32: .562 | .951 | 21: .429 | .946 | 11: .273 | .934 | 1: .000 | .913 |
| `surv-early60` | 300: .950 | 17: .647 | .968 | 10: .500 | .966 | 1: .000 | .953 | 0 | .950 |
| `surv-late24` | 296: .912 | 162: .852 | .985 | 155: .845 | .986 | 141: .830 | .987 | 96: .750 | .990 |
| `haz-late24` | 297: .923 | 167: .874 | .985 | 156: .865 | .986 | 141: .851 | .987 | 94: .777 | .990 |

**Larger cells** (`size.py`, seeds of their own). "Lost" is the share of returned fits without one of the gated intervals.

| law | fits | lost | coverage |
| --- | --- | --- | --- |
| `rows_hazard`, 100 thin rows | 800 | 1.00% | V .924, a_V .948 |
| 140 | 2,400 | .17% | V .953, a_V .948 |
| `rows_competing`, 140 | 240 | .83% | .938 to .971 |
| 200 | 1,200 | .08% | V_1 .941, a_V_1 .939, V_2 .947, a_V_2 .947 |

The [fifth review](../plan-review-5.md) added attempts 400 to 1,999 of `rows_binary` and 400 to 999 of `packed_ratio`: no new withholding.

**Is the standard error short?** (`v.py` for the first five lines; the others are those of the fifth review.) The coverage of the withheld fits with their own standard error, and with the standard deviation of the estimate over all draws in its place.

| law | withheld | SE, withheld over kept | own SE | true SD |
| --- | --- | --- | --- | --- |
| `rows_hazard`, a_V | 243 of 3,000 | 1.01 | .868 | .860 |
| `rows_competing`, a_V_1 | 79 of 900 | 1.07 | .886 | .835 |
| a_V_2 | 119 of 898 | 1.13 | .807 | .790 |
| V_1 | 4 of 900 | 1.15 | .500 | .500 |
| V_2 | 11 of 900 | 1.18 | .455 | .364 |
| `surv-early40` | 61 of 500 | .73 | .656 | .918 |
| `haz-late24` | 291 of 500 | .66 | .856 | .990 |
| `surv-dose40` | 142 | .60 | .648 | .993 |
| 30 thin rows, node risks .05 and .1 | 95 | .44 | .453 | 1.000 |

At least one of the four intervals of `rows_competing` is lost in 198 of 900 fits. With a log odds of -.8 for V in the hazard law (60 thin rows, 1,300 fits, the review's draws) the rule withholds 536 intervals of a_V and 113 of V; all of a_V cover .955 today, the withheld ones .933.

**Five larger noise bounds** (`parts.py`; section 2.4 of the plan). Let $N=\sum\eta^4(Y-\bar Y)^4$ over the sets that vary, so $D=\sqrt N$ in the rule, and $Q$ the same noise of the silent sets at their assumed rate. The same saved draws, 3,000, 900, 898, 300, 300 and 296 fits. Each entry is the count withheld, and in brackets how many intervals come back and their coverage.

| bound $D$ | `rows_hazard` a_V | `rows_competing` a_V_1 | a_V_2 | `surv-early40` | `surv-early60` | `surv-late24` |
| --- | --- | --- | --- | --- | --- | --- |
| $\sqrt N$, the rule | 243 | 79 | 119 | 32 | 17 | 162 |
| $\sqrt{N+\min(Q,N)}$ | 227 (16: 1.00) | 69 (10: 1.00) | 112 (7: 1.00) | 16 (16: .75) | 9 (8: .63) | 153 (9: 1.00) |
| $\sqrt{N+\min(Q,2N)}$ | 226 (17: 1.00) | 69 (10: 1.00) | 110 (9: 1.00) | 10 (22: .73) | 1 (16: .69) | 144 (18: 1.00) |
| $\sqrt{N+\min(Q,3N)}$ | 223 (20: 1.00) | 69 (10: 1.00) | 109 (10: 1.00) | 9 (23: .74) | 1 (16: .69) | 132 (30: 1.00) |
| $\sqrt{N+\min(Q,8N)}$ | 218 (25: .96) | 67 (12: 1.00) | 107 (12: 1.00) | 1 (31: .58) | 0 (17: .65) | 99 (63: 1.00) |
| $\sqrt{N+Q}$ where $N>0$ | 218 (25: .96) | 66 (13: 1.00) | 107 (12: 1.00) | 0 (32: .56) | 0 (17: .65) | 71 (91: .99) |

**The withheld intervals of `rows_hazard` a_V by share.** 159 with $s$ from .10 to .30 cover .969, and 84 above .30 cover .679.
