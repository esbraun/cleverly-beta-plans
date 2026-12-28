# X343 check of independent plan review 4

The [review](independent-plan-review-4.md) read plan rev 9 (`b39c113eb`). This check reads its findings against rev 10 (`033ee81c5`), which the plan's own fifth review had asked for in the meantime. The check is a reading of both texts and of the documented rules for red cells. No fit was run again.

| finding | reported | checked | state in rev 10 |
| --- | --- | --- | --- |
| The report leaves out the fits that are lost whole, and the coverage of the kept sample looks better than that of single intervals | major | minor | mostly closed, two numbers to add |
| No table for the five larger noise bounds that section 2.4 cites | minor | minor | open |

**Finding 1.** It is right. In `rows_competing` 9.2% and 13.0% of the two interaction intervals are withheld, but 21.6% of the fits lose at least one interval, and the study then drops the fit. Rev 10 answers the main part. The two cells keep their laws and gates and are published red. The page says that a kept fit shows every interval, and gives the share of attempts lost and the coverage under the old rule. Two numbers are still missing. Give the withheld share of each coefficient beside the share of lost fits, because "about a tenth" is true of one and not of the other. Give the coverage of the withheld intervals split at .10 to .30 and above .30: 96.9% and 67.9% in `rows_hazard`. That split shows a reader where the rule costs and where it protects. This is text and a table from saved draws, so the severity is minor.

**Finding 2.** It is right. The fifth review recomputed all five bounds and found the plan's numbers equal, so only the record is missing. Add five rows to section 10 of the results: formula, fits, withheld, and coverage of the intervals that come back.

**Is it right to ship the rule?** The review answered this on rev 9, and its answer carries over because the rule is the same. It keeps the cut of .10 and separate signs. It built a law of its own in which the same silent data covers 95.3% or 84.3%, depending on a true risk that the data cannot show. No other cut or netting that it tried passes the 1% gate in `rows_competing`, even at .50, and netting brought back intervals that cover 85.6%.

**Is the red route declared fairly?** Yes. The review would have accepted even the move to 140 and 200 rows with a disclosure. Rev 10 is stricter. It keeps the failed cells under their names, declares the expected red before the run, and gives the larger laws new names and a pass rule for their pilot. That is the route that the library's own guide prescribes for a red cell without a defect. Two sentences of the review should reach the docs: the new sizes are not minimum safe sizes, and the final draws differ from every draw used to choose the sizes.

**Result:** 0 blockers, 0 majors, 2 minors. The plan may go on, and no further plan review is due. The two minors can be closed with the code and the study page.
