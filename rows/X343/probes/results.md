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
| `plain`: cost, P(cost) .1 against .5, identity link | 176: .773 | 87: .632 | 89: .910 | 104: .692 |
| `plain@24` | 297: .785 | 94: .415 | 203: .956 | 111: .505 |
| `plain-cv`: five folds | 251: .813 | 121: .669 | 130: .946 | 147: .728 |
| `cont`: and a continuous modifier | 280: .804 | 143: .678 | 137: .934 | 171: .731 |
| `cont-cv` | 264: .818 | 134: .687 | 130: .954 | 160: .738 |
| `eff`: the regimen has an effect outside the group | 168: .750 | 82: .573 | 86: .919 | 97: .629 |
| `k40`: 40 rows, P(cost) .05 | 300: .890 | 117: .761 | 183: .973 | 118: .763 |
| `logmid`: log link, an interior value | 271: .871 | 120: .783 | 151: .940 | 135: .807 |
| `score4`: a score of 1 to 5, the group at 4 | 265: .917 | 142: .937 | 123: .894 | 168: .946 |
| `bin`: yes/no, 12 rows | 130: .885 | 0 | 130: .885 | 35: 1.000 |
| `dose02@24`: cost, high doses, the others under .02 | 300: .693 | 95: .211 | 205: .917 | 103: .252 |
| `dose1`: the others under .1 | 294: .867 | 149: .805 | 145: .931 | 166: .825 |
| `dose1c`: the same, events common elsewhere | 294: .864 | 138: .812 | 156: .910 | 139: .835 |
| `bdose`: yes/no, risk .3 to .1 | 274: .464 | 153: .118 | 121: .901 | 187: .278 |
| `bdose@24` | 199: .724 | 58: .103 | 141: .979 | 66: .227 |
| `bdose@40` | 300: .887 | 34: .206 | 266: .974 | 28: .036 |
| `big@40`: yes/no, risk .3 to .03 | 300: .827 | 135: .630 | 165: .988 | 123: .626 |
| `big@60` | 200: .860 | 69: .638 | 131: .977 | 1: 1.000 |
| `big@80` | 200: .910 | 35: .686 | 165: .958 | |
| `big@120` | 200: .965 | 20: .850 | 180: .978 | |
| `bdoselog`: logit link | 251: .888 | 129: .860 | 122: .918 | 161: .882 |
| `dint`, 12 doses, the slope of never | 176: .477 | 118: .331 | 58: .776 | |
| `dint`, the interaction | 182: .940 | 157: .936 | 25: .960 | |
| `nomain`: V only through V times X | 164: .890 | 146: .884 | 18: .944 | 116: .888 |

The regimen coefficient reads no thin group. No law withholds it, and it covers .93 to .97.

A normal outcome with a lognormal modifier (`heavyn`) is never withheld: .901 today and kept, and .838 with a log SD of 1.5. For yes/no outcomes on that modifier (risk .3 `heavyb`, .05 `heavyr`):

| law | shown today | withheld | kept |
| --- | --- | --- | --- |
| `heavyb` | 298: .889 | 1: 1.000 | 297: .889 |
| `heavyb2`, log SD 1.5 | 294: .874 | 27: .630 | 267: .899 |
| `heavyr` | 292: .853 | 116: .655 | 176: .983 |
| `heavyr2` | 271: .830 | 173: .746 | 98: .980 |
| `slope`: normal modifier, risk .02, 1,000 rows | 198: .944 | 40: .750 | 158: .994 |

## 2. Averages over many modifier cells

600 rows, risk .05 (`mods`) or .10 (`mods2`), three binary modifiers and their products with the regimen.

| estimate | today | any loading on a silent direction withholds | $s > .10$ withholds | kept |
| --- | --- | --- | --- | --- |
| `mods`, average effect | 300: .940 | 241: .938 | 116: .905 | 184: .962 |
| `mods`, average mean | 300: .897 | 175: .840 | 99: .727 | 201: .980 |
| `mods2`, average effect | 300: .947 | 126: .921 | 11: .909 | 289: .948 |
| `mods2`, average mean | 300: .930 | 77: .883 | 32: .781 | 268: .948 |
| `mods`, the rare modifier's coefficient | 300: .697 | | 172: .517 | 128: .938 |

Main uses "any loading" for saturated models. It then shows 43 of 299 average effects of `sat`, and the 256 withheld ones cover .953.

## 3. Survival and hazard (`survm.py`, `surv.py`, `othm.py`)

1,000 rows, two event nodes. `dose` has node risk .25 to .05, `late` .15 at both nodes and .15 to .05 at node 2.

| fit | shown today | withheld | kept | withheld by the count |
| --- | --- | --- | --- | --- |
| `LTMLE`, `dose24` | 100: .830 | 72: .764 | 28: 1.000 | 15: .200 |
| `dose40` | 300: .850 | 121: .678 | 179: .966 | 0 |
| `late24` | 296: .912 | 179: .866 | 117: .983 | 3: .000 |
| `late40` | 99: .899 | 45: .822 | 54: 1.000 | |
| `group`, 24 rows | 86: .977 | 55: .964 | 31: 1.000 | 2: 1.000 |
| hazard, `dose24`, identity | 150: .860 | 103: .806 | 47: .979 | 23: .130 |
| hazard, `dose24`, logit | 150: .880 | 103: .835 | 47: .979 | 24: .333 |
| hazard, `dose40` | 300: .913 | 121: .810 | 179: .983 | 9: .000 |
| hazard, `late24` | 149: .913 | 95: .874 | 54: .981 | 2: .000 |
| hazard, `late40` | 149: .946 | 68: .897 | 81: .988 | 0 |
| hazard, `group`, identity | 126: 1.000 | 80: 1.000 | 46: 1.000 | 3: 1.000 |
| hazard, `group`, logit | 126: .976 | 80: 1.000 | 46: .935 | 7: 1.000 |

The hazard entries and residuals come from `walk_piece`.

## 4. SDR, IPSI and blips (`othm.py`)

| fit | shown today | withheld | kept |
| --- | --- | --- | --- |
| `SDR`, cost group, 12 rows | 138: .645 | 65: .400 | 73: .863 |
| `SDR`, yes/no group, 24 rows | 140: .971 | 0 | 140: .971 |
| `SDR`, cost dose, 12 and 24 | 200: .520; 150: .733 | 106: .189; 50: .320 | 94: .894; 100: .940 |
| `SDR`, yes/no dose, 24 and 40 | 200: .705; 300: .867 | 63: .127; 42: .190 | 137: .971; 258: .977 |
| `IPSI` at .5 and 2, yes/no dose, 24 | 150: .867 | 21: .238 | 129: .969 |
| `IPSI`, yes/no group, 24 | 141: .950 | 15: .600 | 126: .992 |
| `IPSI`, cost dose, 24; cost group, 12 | 150: .813; 115: .922 | 21: .333; 21: .762 | 129: .891; 94: .957 |
| `IPSI`, interaction with the dose, 24 | 150: .973 | 101: .960 | 49: 1.000 |
| blip, node 2, V and X, cost, an effect in the group, 12 rows | 195: .892 | 112: .848 | 83: .952 |
| the same, 16, 20, 24 and 40 rows | .903, .923, .933, .955 | 140: .836; 107: .850; 85: .906; 26: .885 | 160: .963; 193: .964; 215: .944; 174: .966 |
| blip, yes/no group with an effect, 12 rows | 79: 1.000 | 0 | 79: 1.000 |

Main withholds the constant yes/no groups already (`constant_cells`), so a yes/no blip cannot show the defect.

## 5. Point fits (`ptm.py`)

600 rows. The coefficient of the modifier in `TMLE(msm=)` on the treatment, V and X, and `cate_projection[V]` on V and X.

| fit | shown today | withheld | kept |
| --- | --- | --- | --- |
| `msm`, yes/no group, 12 and 24 | 200: .725; 300: .913 | 63: .095; 24: .125 | 137: 1.000; 276: .982 |
| `msm`, yes/no dose, 12, 24 and 40 | 200: .715; 300: .890; 200: .930 | 66: .136; 28: .214; 1 | 134: 1.000; 272: .960; 199: .930 |
| `msm`, cost group and dose, 12 | 200: .680; 200: .660 | 63: .127; 66: .121 | 137: .934; 134: .925 |
| projection, yes/no, risk .5 and .1 by arm, 12 and 24 | 200: .935; 300: .937 | 122: .893; 92: .880 | 78: 1.000; 208: .962 |
| projection, cost, 12 | 200: .925 | 116: .922 | 84: .929 |
| projection, yes/no dose, 12 and 40 | 200: .905; 200: .955 | 125: .848; 20: .900 | 75: 1.000; 180: .961 |

## 6. Confounded treatment, weights and clusters (`laws.py`)

X normal; L = .5X + noise; logit P(A1) = bX; logit P(A2) = bL + b(A1 - .5); risk p exp(.5L), no effect; a modifier of prevalence .5. Logistic treatment models.

| b, p, n | coefficient | shown today | withheld | withheld by the count |
| --- | --- | --- | --- | --- |
| 1, 2%, 4,000 | d; v | 200: .955; 200: .950 | 0; 0 | 31: .968; 31: .968 |
| 1.5, 2%, 4,000 | d; v | 200: .940; 200: .970 | 0; 0 | 126: .905; 126: .960 |
| 1.5, 5%, 1,000 | d; v | 198: .929; 198: .970 | 0; 0 | 103: .874; 104: .962 |
| 1, 2%, 1,000 | d; v | 196: .964; 196: .980 | 1; 1 | 89: .966; 90: .978 |
| 1, 1%, 1,000 | d; v | 182: .962; 178: .978 | 13: .923; 9: .889 | 130: .954; 127: .984 |

| fit | shown today | withheld | kept | withheld with the survey weight left in $\ell$ |
| --- | --- | --- | --- | --- |
| `bdose@24`, no weights | 199: .724 | 58: .103 | 141: .979 | |
| weights of log SD .5 | 190: .716 | 58: .121 | 132: .977 | 77: .325 |
| pairs as clusters | 198: .722 | 58: .103 | 140: .979 | |
| `k40`, weights | 200: .945 | 79: .873 | 121: .992 | 105: .905 |
| 1, 2%, 1,000 of the table above, weights, d | 195: .949 | 0 | 195: .949 | 4: .250 |

## 7. The choice of .9, and what the rule separates

Shares .5, .7, .8, .9 and .95 were run on every law. The laws of a thin group do not depend on it. `heavyr` withholds 167: .760 at .8, 116: .655 at .9 and 75: .533 at .95. The fits that .8 adds cover 1.000 (51), and those that .95 drops .88 (41). On `bdose@40` .8 adds 14 fits that cover .93.

**Against the thin rows themselves** (`gate.py`), 200 draws a law. A fit is "one value" when at some node the thin followers all have one outcome, "either way" when that holds only without the lowest quarter of the doses.

| law | one value: withheld | either way: withheld | varies: withheld, coverage |
| --- | --- | --- | --- |
| `k40` | 79 of 79 | | 0 of 121, .983 |
| `bdose@24` | 52 of 52 | 6 of 18 | 0 of 129, .977 |
| `bdose@40` | 18 of 18 | 5 of 25 | 0 of 157, .987 |
| `big@40` | 86 of 86 | 5 of 29 | 0 of 85, 1.000 |
| `big@60` | 61 of 61 | 8 of 22 | 0 of 117, .974 |
| survival `dose40` | 70 of 70 | 9 of 32 | 0 of 98, .959 |
| survival `late24` | 123 of 123 | | 0 of 75, .987 |
| hazard `dose40` | 70 of 70 | 9 of 32 | 0 of 98, .980 |

**By the size of $s$** (`bins.py`), the shown fits of sections 1 to 3 and 6 together: up to .01, 7,066: .943; to .05, 230: .961; to .10, 207: .981; to .20, 149: .946; to .30, 122: .910; to .50, 319: .928; to .70, 469: .885; above, 2,946: .632. For the average mean of `mods` it is .81 between .2 and .3, and .69 between .3 and .5.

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
