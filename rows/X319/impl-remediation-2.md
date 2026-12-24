# X319 remediation of implementation review 2

Reviewed at cleverly-tmle `f419db36`. Every finding was accepted.

| finding | fix |
| --- | --- |
| 1, one range for both ends | `_runs` in `plotting/_curves.py` names each run of grid points; tested on a modifier with t(1.5) tails, for the thin and the withheld note |
| 2, no interval drawn | the plot reads the status of the curve, not of the fit; tested on such a fit |
| 3, restamp and its test | `restamped` labels each estimate and component with the new classification, so the reason is the few rows. The test uses row G01. Three mutations of the restamp now fail |
| 4, contrast and curve point | the page gives the measured gap for normal and lognormal noise. The two summaries of split curves are older than this row |
| 5, one matrix per cluster | the page states the unit under `strata=` |
| 6, reason hidden | the curve keeps "No validation study covers this kind of fit" when all of its terms are thin; "although the fit holds more" is removed from both texts |
| 7, 8, nits | a test for the text of the t note; line wrapped |
