# X385: what the probes of plan rev 1 showed

Library at cleverly-tmle `3447345d`. Run each script from a checkout with `PYTHONPATH=<checkout>:<checkout>/src:<this folder>` and one thread for the linear algebra. No study was run and no artifact changed. A "flagged" draw has a constant level. Coverage is that of today's plug-in interval at 95%.

| script | question |
| --- | --- |
| `ceiling.py`, `price.py`, `registered.py` | the share of the variance that a level can hide at most, on laws and on registered draws |
| `proto.py`, `routes.py` | the rule on every route |
| `visits.py` | the last visit or every visit |
| `msm.py`, `point_rule.py`, `early.py` | working models, one-visit rules, earlier visits of an event curve |
| `widen.py` | a wider interval in place of none |

## 1. The price, and what a share of at most 1/4 per row gives back

`price.py`, `LTMLE`, a rule that treats the top share of W, P(A=1) = .4. "Kept" counts flagged draws with a share up to .05.

| law | n | draws, flagged | mean covers | contrast covers | mean kept | contrast kept |
| --- | --- | --- | --- | --- | --- | --- |
| yes/no, .10 treated, risk .05 against .2 | 400 | 1,200, 537 | .963 | .933 | 0 | 0 |
| yes/no, .02 treated, risk .1 against .2 | 1,000 | 1,200, 561 | .963 | .950 | 405 | 0 |
| yes/no, .02 treated, risk .1 against .4 | 1,000 | 1,200, 561 | .945 | .957 | 551 | 0 |
| yes/no, .05 treated, risk .05 against .3 | 1,000 | 1,200, 435 | .952 | .970 | 10 | 0 |
| yes/no, .30 treated, risk .03 against .2 | 1,000 | 1,200, 27 | .889 | .852 | 0 | 0 |
| events, .10 treated, hazard .03, visits 1, 3, 6, 9, 12 | 1,000 | 160, 37 to 65 | .892, .964, .923, .917, .969 | .892, .857, .981, .933, .954 | 0 | 0 |
| events, .02 treated, hazard .03, visits 1, 3, 6, 9, 12 | 2,000 | 120, 72 to 89 | .931, .945, .959, .940, .989 | .986, .945, .973, .952, .966 | 0, 8, 56, 81, 89 | 0 |
| events, two visits, .30 treated, hazard .03, `LTMLE` | 300 | 218 and 255 flagged | .739, .875 | .917, .894 | 0 | 0 |
| the same, hazard fit | 300 | the same draws | .757, .878 | .940, .906 | 0 | 0 |

The hazard fit has the defect too: its cells hold all people with a level, also those who do not follow the rule.

`registered.py`, registered draws with a constant level at visit 2 or 3:

| stream | draws, flagged | estimates | share up to .05 | up to .10 |
| --- | --- | --- | --- | --- |
| repeated SDR, both wrong | 1,000, 29 | 60 | 0 | 22 |
| repeated SDR, correction | 1,000, 26 | 52 | 0 | 11 |
| repeated SDR, small sample | 2,000, 56 | 112 | 0 | 21 |
| repeated `LTMLE`, outcome correct | 1,400, 40 | 82 | 0 | 37 |

That is 306 estimates, none up to .05, and all 91 up to .10 are contrasts whose own mean lies above it. A contrast takes the status of its means, so nothing is kept at .10 either.

## 2. Routes

`routes.py cost` and `routes.py yn`: with the prototype the rule's mean and its contrast are withheld and "never" is shown for `LTMLE` (one and five folds, three repeats, policy-weighted, clusters, cluster jackknife, linearized and refitted replicates, a stochastic regimen of 4%), `SDR`, both baselines, the Riesz fit, `contrast()` times 100, `ratio()`, the replay at other bounds, and an event curve under both survival models. A restricted mean that stops before the flagged horizon is shown. The prototype has no exception for the natural course, so there the factor 1 of `IPSI` is withheld too. The plan exempts it.

## 3. Visits

`visits.py early 2 400 150`: visit 1 treats 30%, visit 2 everybody, and a cost of 1,000 with probability .01 in the group treated at visit 1. 91 draws have one value in that group. All are shown today, 0 cover, and the last visit alone flags 0 of them. With a rule on a covariate at each of 2 or 3 visits and a yes/no outcome, reading every visit adds 1 draw in 1,000.

## 4. Working models, one-visit rules, earlier visits

| script | result |
| --- | --- |
| `msm.py huge .5 600`, cost | 364 coefficients of the rule, all shown today, 0 cover |
| `msm.py huge .1 600`, cost | 553: X343 withholds 515, 38 shown, 0 cover |
| `msm.py yn .3`, `.5`, 600 | 96 and 33, all withheld by X343 |
| `point_rule.py cost 150`, `TMLE` | 95 flagged, all shown, 0 cover |
| `point_rule.py yn 700`, `TMLE` | 34 flagged, all shown, .912 cover |
| `early.py ltmle .01 .01 3000`, a static regimen without an event at visit 1 | 342 draws, none flagged, standard error .007, covers .997. `SDR` the same. The hazard fit flags all: .012, 1.000 |

## 5. A wider interval

`widen.py`, saturated means, 400,000 draws a law. The columns give coverage on the flagged draws.

| law | chance of such a level | today | with $\hat h_U(1-\hat h_U)$ | with the bound for any risks | its standard error |
| --- | --- | --- | --- | --- | --- |
| a tenth treated | .440 | .948 | .973 | .973 | 1.11 times |
| half treated | .048 | .827 | .933 | .933 | 1.20 |
| four rows of risk .5, many of low risk | .062 | .091 | 1.000 | 1.000 | 2.65 |
| six rows with weight 30, risk .5 | .016 | .000 | .124 | .124 | 3.80 |
| one row of weight 40 and risk .5 among 400 | .336 | .000 | .000 | 1.000 | 11.44 |
