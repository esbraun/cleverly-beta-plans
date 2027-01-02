# X440: independent review of 06d13280

Verdict: 0 blockers, 1 major, 0 minors. Back to the builder. Run the scripts in `review/` from the code checkout with it on the path.

## What is right

The stage report. The shares, prefix products, largest weights and effective sizes of tilt-only plans agree with hand sums and with `LTMLE`. `support()`, `run_all()`, `assess()`, summary, plot and influence run on a plan with three tilts.

## Major: the boundary keeps a wrong interval

At a tilted visit `Plan.values` holds the observed arm, not an assigned one. With `policy=()`, `_regimen_record` reads it as a rule that gives everyone the treatment they took. The bound for outcomes that few deciding rows show then counts rows that decide nothing. Main has this fault, and the boundary keeps it. The attachment alone repairs it, which is why the standard error fell.

The test panel, 720 rows ([bound.py](review/bound.py)). `q` doubles the odds at A and halves them at B:

| contrast | SE kept by the boundary | SE with the densities | SD of 60 bootstrap refits | `LTMLE`, known probabilities |
| --- | ---: | ---: | ---: | ---: |
| quarter policy vs `q` | 0.342 | 0.0125 | 0.0120 | 0.0103 |
| always treat vs `q` | 0.553 | 0.0276 | 0.0317 | 0.0363 |
| another tilt vs `q` | 0.0061 | 0.0061 | 0.0069 | 0.0064 |

- The first interval reads -0.79 to 0.56 for a difference of -0.11. With the densities it is -0.13 to -0.08.
- On the third contrast the support reason says that no row tells the two plans apart. That is false ([labels.py](review/labels.py)).
- The cluster count is right as it is on main, and the repair keeps it. An earlier version of this review said otherwise. At a tilted visit everyone matches the observed arm, so the count holds the clusters that follow the fixed visits. In a design with 24 clusters, 8 of them on the fixed first arm, the count of plan (1, tilt) must stay 8.
- `LTMLE` and `IPSI` attach the densities before inference and have none of this.

The new test `test_overlap_preserves_contrast_bound` asserts the fault.

**Repair.** Drop the boundary. Test that a tilt-only contrast holds the tilted densities and gets no added variance, and that two different tilts are told apart. Say in the docs and the release note that these contrasts get much narrower intervals. Estimates and the intervals of the plans' own means stay equal on the panel without clusters. The registered g-formula study reads the tilt's mean only and no contrast with it, so no registered cell should move. The builder confirms that.

The scope asked for unchanged intervals. That was an error of the scope, not of the build. The row is S2: an ordinary contrast shows an interval more than ten times too wide and a false reason.

## Reading of the repair, f488cb54

Clear. `bound.py` now gives 0.0125, 0.0276 and 0.0061 for the three contrasts without any patch. Two tilts are told apart. A contrast built by hand and a saved result agree. Plan (1, tilt) keeps 8 clusters. Feeding the variance record the old view, or the cluster count the new one, fails one test each.
