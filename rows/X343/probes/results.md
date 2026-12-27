# X343 probe results

Run on 2026-12-27 against cleverly-tmle `018cb821` (the head of PR 1333, X336), in sample unless a line says otherwise. Every script takes the number of draws first, then the laws. They run with `PYTHONPATH=<checkout>/src:<checkout>`.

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
| `dose02@24`: cost, high doses, the others under .02 | 300: .693 | 95: .211 | 205: .917 | 103: .252 |
| `dose1`: the others under .1 | 294: .867 | 149: .805 | 145: .931 | 166: .825 |
| `dose1c`: the same, events common elsewhere | 294: .864 | 138: .812 | 156: .910 | 139: .835 |
| `bdose`: yes/no, risk .3 to .1 | 274: .464 | 153: .118 | 121: .901 | 187: .278 |
| `bdose@24` | 299: .709 | 95: .116 | 204: .985 | 103: .194 |
| `bdose@40` | 300: .887 | 34: .206 | 266: .974 | 28: .036 |
| `big@40`: yes/no, risk .3 to .03 | 300: .827 | 135: .630 | 165: .988 | 123: .626 |
| `big@60` | 300: .880 | 95: .653 | 205: .985 | 1: 1.000 |
| `big@120` | 300: .960 | 30: .867 | 270: .970 | 0 |
| `bdoselog`: logit link | 251: .888 | 129: .860 | 122: .918 | 161: .882 |
| `nomain`: V only through V times X | 164: .890 | 145: .883 | 19: .947 | 116: .888 |
| `heavyn`: a normal outcome, a lognormal modifier | 294: .901 | 0 | 294: .901 | 0 |
| `heavyb`: the same modifier, yes/no, risk .3 | 298: .889 | 1: 1.000 | 297: .889 | 17: .824 |
| `heavyb2`: log SD 1.5 | 294: .874 | 27: .630 | 267: .899 | 58: .793 |
| `heavyr`: risk .05 | 292: .853 | 116: .655 | 176: .983 | 181: .796 |
| `heavyr2`: log SD 1.5 | 271: .830 | 173: .746 | 98: .980 | 219: .795 |
| `slope`: a normal modifier, risk .02, 1,000 rows | 296: .949 | 59: .797 | 237: .987 | 4: 1.000 |

The interaction of 12 high doses with the regimen (`dint`, 200 draws): 182: .940 today, 157: .936 withheld, 25: .960 kept. The regimen coefficient reads no thin group. No law withholds it, and it covers .93 to .96.

## 2. Averages, and models with many terms

600 rows, risk .05 (`mods`) or .10 (`mods2`), three binary modifiers of prevalence .5, .3 and .1 and their products with the regimen.

| estimate | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `mods`, average effect | 300: .940 | 51: .824 | 249: .964 | 116: .905 |
| `mods`, average mean | 300: .897 | 47: .447 | 253: .980 | 99: .727 |
| `mods`, the rare modifier | 300: .697 | 153: .464 | 147: .939 | 171: .515 |
| `mods`, the rare modifier by regimen | 300: .950 | 212: .934 | 88: .989 | 231: .939 |
| `mods`, the regimen at 0 | 300: .947 | 31: .839 | 269: .959 | 58: .914 |
| `mods2`, average effect | 300: .947 | 4: .750 | 296: .949 | 11: .909 |
| `mods2`, average mean | 300: .930 | 12: .500 | 288: .948 | 32: .781 |
| `mods2`, the rare modifier | 300: .703 | 77: .078 | 223: .919 | 77: .078 |
| `mods2`, the rare modifier by regimen | 300: .957 | 124: .927 | 176: .977 | 124: .927 |
| `mods2`, the regimen at 0 | 300: .963 | 2: .500 | 298: .966 | 4: .750 |

`constant_cells`' rule, any loading on a silent direction, would withhold 241: .938 and 175: .840 of the average effect and mean of `mods`. Main uses it for saturated models: it shows 43 of 299 average effects of `sat`, and the 256 withheld ones cover .953.

`many_<n>_<k>_<prevalence>_<risk>`: k binary modifiers, no effect of anything.

| law | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `many_1000_10_.2_.03`, d | 499: .946 | 18: .722 | 481: .954 | 235: .949 |
| `many_1000_10_.2_.03`, first modifier | 472: .962 | 34: .941 | 438: .963 | 199: .970 |
| `many_1000_10_.2_.05`, d | 500: .922 | 0 | 500: .922 | 38: .921 |
| `many_1000_10_.2_.05`, first modifier | 495: .943 | 2: .000 | 493: .947 | 29: .966 |
| `many_2000_20_.3_.02`, d | 300: .950 | 35: .857 | 265: .962 | 187: .941 |
| `many_2000_20_.3_.02`, first modifier | 300: .950 | 48: .917 | 252: .956 | 187: .957 |

## 3. Survival, hazard, competing causes and repeated outcomes (`survm.py`, `surv.py`, `othm.py`)

1,000 rows, two event nodes, the coefficient of the modifier. `dose` has node risk .25 to .05, `late` .15, falling to .05 at node 2 only.

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `LTMLE`, `dose24` | 300: .840 | 180: .739 | 120: .992 | 36: .167 |
| `LTMLE`, `dose40` | 300: .850 | 121: .678 | 179: .966 | 0 |
| `LTMLE`, `late24` | 296: .912 | 161: .851 | 135: .985 | 3: .000 |
| `LTMLE`, `late40` | 298: .943 | 120: .883 | 178: .983 | 0 |
| `LTMLE`, `group` | 256: .980 | 154: .968 | 102: 1.000 | 4: 1.000 |
| hazard, `dose24` | 150: .860 | 96: .792 | 54: .981 | 23: .130 |
| hazard, `dose40` | 150: .880 | 61: .738 | 89: .978 | 6: .000 |
| hazard, `late24` | 149: .913 | 91: .868 | 58: .983 | 2: .000 |
| hazard, `late40` | 149: .946 | 67: .896 | 82: .988 | 0 |
| hazard, `group` | 126: 1.000 | 79: 1.000 | 47: 1.000 | 3: 1.000 |

The hazard entries and residuals come from `walk_piece`. More nodes, 100 draws unless noted:

| fit | shown today | withheld | kept |
| --- | --- | --- | --- |
| hazard, 20 nodes of risk .5%, a group of 30% of 1,000 rows, v, 300 draws | 300: .993 | 16: .938 | 284: .996 |
| the same, d, 300 draws | 300: .980 | 0 | 300: .980 |
| hazard, 20 nodes, 20% of 2,000 rows, v | 100: 1.000 | 8: 1.000 | 92: 1.000 |
| hazard, 12 nodes of risk 1%, 50% of 500 rows, v | 100: .980 | 0 | 100: .980 |
| `LTMLE`, 10 nodes of risk 1%, 30% of 1,000 rows, v | 96: .958 | 2: .000 | 94: .979 |
| `LTMLE`, 4 nodes of risk .15, a tenth of it in the group from node 3, 24 rows | 100: .930 | 65: .908 | 35: .971 |
| the same, 80 rows | 100: .910 | 46: .935 | 54: .889 |
| hazard, 8 nodes, the same with 24 rows | 100: .960 | 93: .989 | 7: .571 |
| hazard, two causes, 2 nodes, 24 rows, risk .15, the group's risk of the cause at .3 of it | 82: 1.000 | 58: 1.000 | 24: 1.000 |
| the same, 40 rows, risk .2, both causes at .2 of it | 92: .957 | 59: .932 | 33: 1.000 |
| hazard, two causes, 300 of 1,000 rows, equal risks: 2 nodes at .05; 10 nodes at .01 | 100: .990; 100: .990 | 0; 1: 1.000 | 100: .990; 99: .990 |
| `LTMLE`, repeated yes/no outcome, 2 horizons, 24 of 600 rows, risk .1 against .3 | 99: .939 | 35: .857 | 64: .984 |
| the same, 300 of 1,000 rows, equal risks: 4 horizons at .02; 8 horizons at .01 | 100: .940; 86: .977 | 1: .000; 3: .667 | 99: .949; 83: .988 |

## 4. SDR, IPSI and blips (`othm.py`)

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `SDR`, cost group, 12 rows | 184: .625 | 94: .404 | 90: .856 | 118: .525 |
| `SDR`, cost dose, 24 | 200: .720 | 63: .270 | 137: .927 | 64: .281 |
| `SDR`, yes/no dose, 24 | 200: .705 | 63: .127 | 137: .971 | 64: .141 |
| `SDR`, yes/no dose, 40 | 200: .845 | 29: .103 | 171: .971 | 25: .040 |
| `IPSI` at .5 and 2, yes/no dose, 24 | 200: .845 | 31: .226 | 169: .959 | 30: .167 |
| `IPSI`, yes/no group, 24 | 190: .932 | 23: .565 | 167: .982 | 15: .467 |
| `IPSI`, cost dose, 24 | 200: .810 | 31: .290 | 169: .905 | 30: .233 |
| `IPSI`, cost group, 12 | 149: .919 | 28: .786 | 121: .950 | 59: .864 |
| `IPSI`, interaction with the yes/no dose, 24 | 200: .980 | 138: .971 | 62: 1.000 | 55: .927 |
| blip, node 2, V and X, cost, an effect in the group, 12 rows | 195: .892 | 112: .848 | 83: .952 | 4: .000 |
| the same, 20 | 200: .945 | 73: .877 | 127: .984 | 0 |
| the same, 40 | 200: .955 | 26: .885 | 174: .966 | 0 |

Main withholds the constant yes/no groups already (`constant_cells`), so a yes/no blip cannot show the defect: 79: 1.000 shown, none withheld.

## 5. Point fits (`ptm.py`)

600 rows. The coefficient of the modifier in `TMLE(msm=)` on the treatment, V and X, and `cate_projection[V]` on V and X.

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `msm`, yes/no group, 12 | 300: .707 | 96: .083 | 204: 1.000 | 106: .170 |
| `msm`, yes/no group, 24 | 300: .913 | 24: .125 | 276: .982 | 21: .048 |
| `msm`, yes/no dose, 24 | 300: .890 | 28: .214 | 272: .960 | 21: .048 |
| `msm`, yes/no dose, 40 | 300: .923 | 2: .500 | 298: .926 | 0 |
| `msm`, cost group, 12 | 300: .677 | 96: .135 | 204: .931 | 106: .198 |
| projection, yes/no, risk .5 and .1 by arm, 24 | 300: .937 | 92: .880 | 208: .962 | 92: .880 |
| projection, cost, the same, 12 | 300: .923 | 180: .911 | 120: .942 | 180: .911 |
| projection, yes/no group without an effect, 24 | 300: .987 | 149: .973 | 151: 1.000 | 148: .973 |
| projection, yes/no dose without an effect, 24 | 300: .953 | 140: .900 | 160: 1.000 | 21: .905 |
| projection, the same, 40 | 300: .953 | 45: .800 | 255: .980 | 0 |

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
| `conf_1_.02_1000-wt`, d | 195: .949 | 0 | 195: .949 | 117: .923 |
| `conf_1_.02_1000-wt`, v | 194: .990 | 0 | 194: .990 | 115: 1.000 |
| `bdose@24-wt`, v | 190: .716 | 58: .121 | 132: .977 | 104: .500 |
| `bdose@24-cl`, v | 198: .722 | 58: .103 | 140: .979 | 66: .227 |
| `k40-wt`, v | 200: .945 | 79: .873 | 121: .992 | 104: .904 |
| `zero_1000_.2_.005`, v | 200: .935 | 119: .950 | 81: .914 | 119: .950 |

`conf_1_.01_1000`: d 182: .962 today, 8: .875 withheld; v 178: .978, 9: .889. `zero_1000_.5_.002` and `zero_2000_.5_.0005`: none of 200 withheld. With the survey weight left in $\ell$, `k40-wt` withholds 105: .905 and `bdose@24-wt` 77: .325.

## 7. The parts of the rule, and what it separates

**Each part alone** (`abl.py`), withheld fits. "Final" is the rule. $z$ is the number of standard deviations of noise.

| law | shown today | final | $z=0$ | $z=2$ | no netting | no rule of three |
| --- | --- | --- | --- | --- | --- | --- |
| `LTMLE`, `late24` | 99: .909 | 60: .850 | 62: .855 | 53: .830 | 63: .857 | 60: .850 |
| `LTMLE`, 4 nodes, 24 rows | 100: .930 | 65: .908 | 91: .934 | 34: .824 | 98: .929 | 65: .908 |
| the same, 80 rows | 100: .910 | 46: .935 | 69: .957 | 24: .875 | 74: .905 | 67: .955 |
| hazard, 20 nodes, 1,000 rows | 100: .990 | 7: .857 | 30: .967 | 2: 1.000 | 75: .987 | 7: .857 |
| hazard, 20 nodes, 2,000 rows | 100: 1.000 | 8: 1.000 | 28: 1.000 | 0 | 65: 1.000 | 8: 1.000 |
| `mods`, average effect | 200: .930 | 29: .828 | 46: .891 | 17: .765 | 64: .906 | 29: .828 |
| `mods`, average mean | 200: .880 | 31: .355 | 58: .655 | 22: .227 | 66: .697 | 31: .355 |
| `zero_1000_.5_.002` | 200: .955 | 0 | 0 | 0 | 0 | 129: .938 |

With whole rows in place of their silent part, d is withheld in 92 of 200 fits of `many_1000_10_.2_.03`, covering .978.

**The share .9.** A thin group does not depend on it. `heavyr` withholds 167: .760 at .8, 116: .655 at .9 and 75: .533 at .95 (the last on the rule before netting, which does not touch one node). The fits that .8 adds all cover, and those that .95 drops cover .88. On `bdose@40` .8 adds 14 fits that cover .93.

**Against the thin rows themselves** (`gate.py`), 200 draws a law, 1,000 for the point fits. The three classes are those of plan section 2.3.

| law | silent: withheld | either way: withheld | varies: withheld, coverage |
| --- | --- | --- | --- |
| `bdose@24` | 52 of 52 | 6 of 18 | 0 of 129, .977 |
| `bdose@40` | 18 of 18 | 5 of 25 | 0 of 157, .987 |
| `big@40` | 86 of 86 | 5 of 29 | 0 of 85, 1.000 |
| `big@60` | 61 of 61 | 8 of 22 | 0 of 117, .974 |
| `blip-eff@20` | 73 of 73 | 0 of 20 | 0 of 107, .981 |
| `haz-dose40-identity` | 69 of 70 | 9 of 32 | 0 of 98, .980 |
| `k40` | 79 of 79 |  | 0 of 121, .983 |
| `lt-dose40-identity` | 70 of 70 | 9 of 32 | 0 of 98, .959 |
| `lt-late24-identity` | 113 of 123 |  | 0 of 75, .987 |
| `cate-beff@24` | 281 of 281 | 2 of 121 | 0 of 598, .955 |
| `msm-bdose@24` | 70 of 70 | 18 of 70 | 1 of 860, .973 |
| `msm-bplain@24` | 53 of 53 | 11 of 61 | 3 of 886, .981 |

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
