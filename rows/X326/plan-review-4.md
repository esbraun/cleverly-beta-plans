# X326 plan review 4, rev 4

**Verdict: implement.** Read at plans `31ed5cd8`, code at cleverly-tmle `856bc1a3`, 2026-12-24.

Counts: 0 blockers, 0 majors, 0 minors, 2 nits.

All six fixes hold. The two nits are one sentence each. They can go in with the implementation and need no further review.

## Findings 26 to 31

| finding | does the fix hold? |
| --- | --- |
| 26, adaptive cell keeps its gate | yes. The text matches "Sizing" in `guide/studies.md`: the cell stays gated, the design review approves diagnosis and owner, both joint probabilities are declared, and the one without must reach .90. A red cell with a green diagnosis now has an owner. A red diagnosis is a defect and never ends as an owner row, as "Red cells" asks. No other section still says "no gate". One older sentence needs an exception: finding 33 |
| 27, threshold of the shortfall | yes. The same interval is read in the pilot and in its diagnosis. At a true coverage of .965 and 4,000 draws, even the raw 99% interval is about .0075 wide on each side, so it lies wholly below .958 only when the draws read about .950 or less. That is about five standard errors away. The diagnosis of a red cell after the study still reads the study's gates, which is right at that size |
| 28, caps that follow the cells | yes. 5^2/2,000 = 10^2/8,000 = .0125 and 7^2/2,000 = 14^2/8,000 = .0245. Each cap is the largest value of its cells, so the containment test of section 4 accepts it. All these fits keep the four covariates that the law uses. What must be piloted again is not said: finding 32 |
| 29, reason for the probe | yes. Over the parametric fits of `pilot.csv` the largest difference at .274 is .0136 at .95 and .0150 at .975. The code of both studies gates coverage at (.3, .2) or below; (.5, .5) serves only the necessity reading of the learned-rule study |
| 30, margin on the inner side | yes. Both sides now add m outside the root, which agrees with the one `margin` argument of section 3, item 1, and with the margin test of section 4 |
| 31, probe with every draw | yes. The study's own gate then reads the repaired coverage, and a cell that fails it is rerun |

## New findings

### Nits

**32. A cut does not say that the changed fits are piloted again.** The remedies of section 5 change the covariates of a fit to 5, 7, 10 or 14. "If that is not enough" can be read only from a pilot of the new
fits, and the joint probability must come from one too. The two remedies can also both apply to one row, with caps of .0125 and .0245.
*Fix.* Add after the list: "Every fit that a cut changes gets its own 4,000-draw pilot, and the design test computes the joint probability again. If two cuts apply to one row, the smaller cap and its covariates hold."

**33. The general .90 rule has no exception for the approved shortfall.** Section 5 first says that the joint probability of every gate "must be at least .90". The new text asks this only of the probability without
the approved adaptive cells. The later, more specific text and the guide agree, so the meaning is clear, but the design test could be written from the first sentence. More draws also lower the pass probability of a cell whose true coverage lies outside its band.
*Fix.* Write: "It must be at least .90, without the adaptive cells whose shortfall the design review approved (below)." Add that such a cell gets no extra draws for the joint probability.

## Runs

I read the largest differences at each strength from `pilot.csv` and checked the caps by hand. I fitted no estimator draws and ran no test suite.

## Remediation (rev 5, 2026-12-24)

| finding | what changed | where |
| --- | --- | --- |
| 32 | adopted: a changed fit is piloted again, and the smaller cap holds | section 5, size |
| 33 | adopted: the exception is in the first sentence, and such a cell gets no extra draws | section 5, size |

Rev 5 also records that study D passed (cleverly-tmle PR 1307), so the reading for a red cell of it is gone. Neither change calls for another review.
