# X385: what the probes of plan rev 2 showed

Library at cleverly-tmle `3447345d`, unchanged. Run from a checkout with `PYTHONPATH=<checkout>:<checkout>/src:<this folder>:<../rev1>` and one thread for the linear algebra. No study was run. The numbers of [rev 1](../rev1/results.md) on routes, visits, working models and one-visit rules stand. **Its coverage of yes/no estimates does not**: it used 1.96 standard errors in place of the interval that a user sees.

## 1. The price, by the interval that is shown today

`price.py LAW ltmle N 0 DRAWS`. The interval is `ci`. The last columns are the draws whose hidden share is at most .05 when each row may have a variance of 1/4.

| law | n | draws, flagged | mean covers (1.96 SE) | contrast covers (1.96 SE) | mean at .05: draws, covers | contrast at .05 |
| --- | --- | --- | --- | --- | --- | --- |
| .10 treated, risk .05 against .2 | 400 | 1,200, 537 | .966 (.963) | .961 (.933) | 0 | 0 |
| .02 treated, risk .1 against .2 | 1,000 | 1,200, 561 | .971 (.963) | .984 (.950) | 405, 392 | 0 |
| .02 treated, risk .1 against .4 | 1,000 | 1,200, 561 | .941 (.945) | .961 (.957) | 551, 519 | 0 |
| .02 treated, risk .005 against .4 | 1,000 | 1,200, 1,156 | .947 (.946) | .962 (.958) | 1,119, 1,061 | 0 |
| .05 treated, risk .05 against .3 | 1,000 | 1,200, 435 | .956 (.952) | .982 (.970) | 10, 10 | 0 |
| .30 treated, risk .03 against .2 | 1,000 | 2,400, 74 | .946 (.905) | .919 (.919) | 0 | 0 |
| .50 treated, risk .03 against .2 | 400 | 2,500, 212 | .934 (.849) | .925 (.925) | 0 | 0 |
| .50 treated, risk .03 against .2 | 500 | 1,000, 50 | .860 (.760) | .860 (.860) | 0 | 0 |
| .50 treated, risk .02 against .02 | 400 | 1,200, 217 | 1.000 (.571) | .922 (.774) | 0 | 0 |
| .50 treated, risk .01 against .05 | 500 | 800, 304 | .944 (.859) | .964 (.941) | 0 | 0 |
| .02 treated, risk .5 against .01 | 400 | 1,500, 467 | .976 (.784) | 437 shown, all cover (.537) | 0 | 0 |
| events, .10 treated, hazard .03, visits 1 to 12 | 1,000 | 160, 37 to 72 | .904 to 1.000 | .857 to 1.000 | 0 | 0 |
| events, two visits, .30 treated, hazard .03 against .1 | 300 | 1,200, 402 and 432 | .975, .961 (.883, .940) | .958, .935 (.928, .928) | 0 | 0 |

`binary.py` is the script of X345's challenge with `ci` beside `plugin_interval`. Four treated followers of risk .5 among 18,000 and 2,400: 1,490 and 1,525 draws, all shown, .664 and .619 for both intervals and both engines. So the sparse group with a high risk is a real failure. Rare events with half treated are not: the .61 of [scope.md](../../scope.md) was 1.96 standard errors.

## 2. The failing draws of the challenge

`failing.py`, with the prototype `proto.py` of rev 2:

| case | today | rev 1 | rev 2 |
| --- | --- | --- | --- |
| a natural visit beside a fixed one, both orders, 47 draws | 47 shown | 47 shown | 0 shown |
| stacked regression, 124 draws | 124 shown | 124 shown | 0 shown, and no varying draw among the first 61 seeds is withheld |
| separable effects, relapse at visit 3 with no relapse in the arm that gives only death | shown | withheld | shown |
| the same, no relapse in the arm that gives relapse, or no death in the arm that gives death | withheld | withheld | withheld, by the builder's own check |
| a policy that returns the received treatment | shown | withheld | shown; one that swaps the levels is withheld |
| tilts of 1 and 2 on one constant arm | shown | both withheld | 1 shown, 2 withheld |
| no event at visit 1, a constant level at visit 2 | shown | shown | withheld |

In the 47 draws of the first row the plain sample mean of the outcome covers the same target in none, so the observed course has the same weakness as the sample mean.

`static_gcomp.py 0` and `.8`: sequential g-computation of "always treat" when the untreated all cost 0. Its last regression reads the followers only, so the untreated have no coefficient, nothing is withheld and it covers .912 and .919 of 68 and 62 draws. The new mask costs a static regimen nothing.

`routes.py` of rev 1 with this prototype gives the same answers on every route, and the tilt of 1 in `IPSI` is now shown.
