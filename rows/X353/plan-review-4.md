# X353 plan review 4

**Verdict: amend then implement.** Ordering by the chance before the bound is right, and the code has that chance. One detail can undo the order when a fitted chance is 0.

**Counts:** 0 blockers, 1 major, 5 minors, 2 nits.

## Findings

**1. Major: a fitted chance of 0 can merge all other cuts.** "Rounded to nine digits" is undefined. The prototype (`reach`, proto4.py) divides by the largest weight and rounds to nine decimals. Beside a weight of 1e299 all others become 0 and share one cut.

Law: `swapped`, horizon 1, plus a stratum with 3% of the rows and the share and treated chance of W = 0. Tree learners, coverage of flagged samples:

| small stratum | today | prototype | nine significant digits |
| --- | ---: | ---: | ---: |
| nobody treated (41) | .00 | .07 | 1.00 |
| somebody treated (9) | .00 | 1.00 | 1.00 |

A logistic treatment model does not trigger it (57 of 57 covered).

*Remediation:* round to nine significant digits. Rows with a chance of 0 and positive policy mass form the first group; slots with q = 0 add 0. Add the case to T1, with relative rounding as the mutation.

**2. Minor: X334 uses another weight.** Section 8 says "the same weight" and shares the cuts. X334 rev 8, line 67, uses "the bounded mechanism". *Remediation:* state the difference, pass the order as an argument, and tell X334.

**3. Minor: categorical modified policies are described in two ways.** Sections 2.2 and 2a give them cuts "like a policy". Code line 2 gives 1 to every weighted walk, and a categorical `Shift` is one. *Remediation:* pass `mtp_inputs` the raw chances by level, or declare one cut in 2.2, 2a and limit (d).

**4. Minor: "before `ratio_trim=`" is false on the iterated mean.** `cumulative_unbounded` is already trimmed there, for followers only. The other rows of their stratum then form a cut without followers. With a trim at .99 the standard error rose from about .04 to .25 (6 fits). A fit whose trim binds reports no interval, so only `plugin_std_error` suffers. *Remediation:* use the product before the trim, or one cut. Test it in T3.

**5. Minor: the `static` numbers hold `supported` estimates only, unsaid.** Over all reported estimates flagged samples cover .72 and .58 today, .81 and .71 with the rule; unflagged .66 and .44. *Remediation:* give these, as the gated cells do, and say how withheld estimates count.

**6. Minor: "count first" is missing from section 8.** Section 5 puts it "before any other code", but the steps start with T1 and T2. *Remediation:* list it first, run with the prototype.

**7. Nit:** limit (e) says unflagged samples cover ".3 to .4". They cover .33, .40 and .74.

**8. Nit:** `target_regimens` empties its chance columns before the walk. The new field needs the raw ones kept.

## The 9 findings of review 3

| # | state |
| --- | --- |
| 1 | closed for positive chances; finding 1 for 0 |
| 2, 3, 4, 6, 9 | closed |
| 5, 7, 8 | closed; findings 3, 5 and 6 are leftovers |

## Checked

- The restated claim holds under its conditions.
- Never narrower holds: the last cut is the whole cell, and the scale factor is at least 1.
- The pilots do not change, and the flagged ratios match.
- The published cells are sensible.

**Read, not run:** cross-fitted fits (same raw chance), clusters, the `boundary-node-ltmle` replay.

## What rev 5 of the plan does with each finding

The major is closed by the corrected rule and a test that fails without it, as the rule for a major allows when no pilot, scope or study changes.

| finding | rev 5 |
| --- | --- |
| 1 major | each weight is rounded on its own to nine significant digits, and rows with a chance of 0 form the first group (2.2). T1 has the case, with relative rounding as the mutation |
| 2 minor | the difference to X334 is stated, the order is an argument, and X334 is told |
| 3 minor | every modified policy has one cut, in all four places |
| 4 minor | a trimmed plan on the iterated mean has one cut; T3 |
| 5 minor | numbers over all reported estimates given |
| 6 minor | the count is the first step in section 8 |
| 7, 8 nits | corrected |
