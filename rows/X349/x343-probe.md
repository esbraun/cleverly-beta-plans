# Averages of a saturated working model under X343's rule

Copied from section 2 of X343's probe results when that row closed.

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
