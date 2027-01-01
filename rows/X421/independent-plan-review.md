# X421: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 2 majors, 4 minors. Read at plans `06ffcfd1a`, code at cleverly-tmle `ab7b9df6`.

The rule is right: in every *decision* of the density and its support report, a row of weight 0 must act as if it were absent. The means are wrong. The plan deletes the
rows from the fit, and a change of a few masks gives the same numbers, warnings and refusals.

Scripts are in [independent-review/](independent-review/).

## Majors

**1. Deleting the rows breaks a documented contract and loses something main gives.** `src/cleverly/data/weighting.py:151` says: "Rows with w = 0 are kept, contribute nothing to
the estimate, and still count towards n. Under the i.i.d.-weights model that is correct." The plan stores compact rows throughout, forbids padding the influence curve, and does not name this contract
or its page. What follows:

- **Curves no longer line up with the data.** `influence_curve` is public, one value per row. Two domains of one sample, each fitted with weight 0 outside it, can be compared today because both curves have all rows.
  On clustered data the covariance matters: over 25 draws the difference had an sd of .147; the aligned curves gave an SE of .124, and treating the fits as independent gave .187 (`domain.py`, a point `Shift`).
  With compact curves of different lengths only the last is left unless the user rebuilds the rows.
- **The same policy would return n rows on the classifier route and fewer on the density route**, because only fits that resolve to a binned density are compacted.
- **Folds are redrawn** for every cross-fitted fit with a row of weight 0 on those routes. The plan itself sends the same effect elsewhere ("Shared splitting and tuning") to a separate row.
- **Its size does not fit an S3 fault.** It touches construction, study, planning, bootstrap, jackknife, replicates, two-phase data and serialization, and each is a place for a new error.

**2. A mask does as well, and was not tried.** The report's argument against the smaller form is that *edges alone* lose the support warning. That is so, but the support report can take the same mask. [mask.patch](independent-review/mask.patch)
adds 11 lines in two files: the density's fit mask, the edges, the bin count, the range and distinct-dose checks, and the window rows and node reading behind Kish. Against physical deletion (`mask_check.py`):

| | as shipped | mask |
| --- | --- | --- |
| 12 samples (500 + 60 and 980 + 60), points | off by .014 to .23 SE | 1.3e-5 SE or less |
| standard errors, after the factor for n | 1.0% to 17% | 1e-5 relative or less |
| node Kish | off by 12 to 24 | off by 3e-3 or less |
| window rows; status; warnings in order | differ on 12; 2; 2 of 12 | all equal on 12 of 12 |
| zero weight on the smallest dose, 3 samples | fits | the same `DataError` as deletion, with the same range |
| length of the influence curve | every row | every row |

The leftover 1e-5 is the learner. On the unpenalized, nearly collinear hazard table the solver stops at coefficients that differ by 6e-5 when the weights are rescaled; the outcome fit agrees to 1e-17.

*Fix.* Replace "run the fit on the selection I" by: rows stay, and each grid, count, occupancy, range, risk set and support reading uses the rows with positive weight. Section 3 B, C and D keep most of their
list, as masks at those places. Drop A, the restricted plans and compact curves of E, and F. The reference in the tests becomes deletion up to the n factor, with the folds held to the same people, as in X415's cell Z.

## Does main lose a sound answer?

**The range refusal: no, keep it.** With weight 0 on the smallest dose, main answers [1, 4] although no person who counts has a dose below 1.07 to 1.15. Main already refuses that interval when the rows are absent, and the user can
declare the range the message names. It concerns only samples whose extreme doses have weight 0. It does take a curve from those users, so the row must name who decided it: if "the owner" in the plan is not Eric, he should hear of it.

**The influence curves: yes**, under the plan as written (finding 1). The mask keeps them.

**Policies and MSMs:** no refusal is added beyond those deletion already gives. I did not run these routes.

## Does the rule fit X423?

Yes as a mask, no as a deletion. DR-TMLE's stop should read the number of rows with positive weight, the Riesz ranks the training rows with positive weight, and the Riesz penalty level their count: three local changes. Deleting
rows there would compact every DR-TMLE and Riesz fit. Write the rule once, in `weighting.py` beside the contract: rows of weight 0 stay and count towards n in the variance; nothing the fit tunes or checks reads them.

## Minors

3. **The refusal text must say whose range it is.** The plan keeps the template "the observed dose range [1.15, 4]". A user whose data start at 1 will read it as a bug. Add "among rows with positive weight" when such rows were left out.
4. **Replicate refits always contain zeros.** A half-sample column zeroes about half the rows, so every `refit` of a density-route fit with `replicates=` gets new bins and, by default, fewer. That follows the rule, but it moves results of
   fits whose own weights are all positive, which the plan's "bit-identical" promise hides. Say so in the docs, and measure one BRR refit before and after.
5. **Two-phase data.** With masks, the internal weight 0 of people who were not selected needs no special rule. Keep the existing mask there and add one test.
6. **The separate mechanisms of section 3** are an inventory, not findings, as the plan says. Open no row until a public call shows a difference. X415's battery covers many of them.

## Checks with no finding

- The gradient and the product remainder are unchanged by either form: every average weights these rows by 0.
- Unweighted quantiles among positive rows are the right choice. Weighted quantiles would change every weighted fit.
- No study rerun: no registered study was found to pass a weight of 0 to a density fit. The build confirms that in a full checkout, the replicate studies included.
- The evidence on main reproduces, and its correction of my scope is right: `low_dose_support_plugin` still shows an interval, so the fault reaches shown intervals. S3 stands.

## Next

Amend once to the mask form. I read the amendment, because the fix changes how the rule is carried out.
