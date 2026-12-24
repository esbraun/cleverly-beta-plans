# X319 remediation of implementation reviews 1a and 1b

Reviewed at cleverly-tmle `f59f8347`. Every finding was accepted.

| finding | fix |
| --- | --- |
| 1a-1, a cluster across strata | `correct` takes a cluster's part in each block (stratum) as its correction unit; the df still counts whole clusters. Tested against the exact matrix in `test_projection_leverage.py` |
| 1a-2, pull factors without a witness | new `test_projection_pull_factors.py` (point fluctuation, projection, calibration, each against the shipped solver) and a log-link and hazard slope in `test_longitudinal_projection_pieces.py`. The six mutations of the finding now fail |
| 1a-3, red tests | goldens of the two working models are compared before the correction; the covariance memo is dropped on pickling |
| 1a-4, rank cut depends on units | the metric is scaled to a unit diagonal first; tested by rescaling a term |
| 1a-5, a block with no scored row | the block is skipped; tested |
| 1b-B1, `curve_no_band` | code added; `summary()` of a curve with a thin grid point is tested |
| 1b-B2, withheld coefficient reads supported | `effect_curve` takes the experimental support of a withheld coefficient; its row prints `-` as std err and a note gives the reason |
| 1b-B3, renamed anchor | restored, and the comment in `support_cases.py` |
| 1b-M1, plot without a reason | `_few_units_notes` names where few units decide and where no interval is drawn; the band's reason is a note |
| 1b-M2, longitudinal warning | every status except the constant node gives its own reason and alternative; tested |
| 1b-M3, wrong reason for a thin coefficient | the note `curve_few_units` names the coefficients; the configuration's reason shows only when the dense ones are experimental |
| 1b-M4, documented limits | `inference.md`: closed-form df up to 7% high, joint test under unequal weights, draw time of 4.5 minutes |
| 1b-m1, m2 | `band_refusal` advises on leaving points out only when a dense one remains; the joint refusal names the withheld coefficients |
| 1b-m3 | `experimental_reason_lines` names the rows of each reason, in both the blip and the structural summary |
| 1b-m4 | the text says that F44 holds the open question |
| 1b-m5 | the difference (under 0.001 SE) is stated and bounded by a test |
| 1b-m6 | `restamped` reads `stamped_df` and labels sparse rows again; tested |
| 1b-m7 | `inference.md` states the precedence |
| 1b-m8 | the short note on unclustered rows is `DECIDING_ROWS_NOTE` |
| 1b-m9 | `references.md` cites the article for the name of the approach, says it was not read, and calls the root, the df and the coding check the package's own derivations |
| 1b nits | done |

Outside the row, not changed: with fold targeting, a modifier level that is absent from one fold ends in a bare `LinAlgError`. Main does the same.
