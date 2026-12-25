# X336 plan rev 3: review 3

**Verdict: amend then implement.** Plans commit read: `50c98c16`. Code read at cleverly-tmle `36e56a91`. Only the change from `cf68270f` was reviewed.

Counts: **1 blocker, 2 majors, 2 minors.** Each has a local fix in the text and the tests. None needs a new design, a new study or another round of theory.

The scratch scripts are in `/tmp/x336rev3`. "Prototype" is the rev 2 prototype. The score rule is not in it, so its checks apply the rule as written to main's fits.

## Earlier findings

| finding | closed by rev 3? |
| --- | --- |
| N1 no design variance | **in part.** Right for the case it named. An exact 0 is not what a contrast or a curve point has: P2 |
| N2 patterns read per call | closed. The binary score's row and the paired row are now withheld beside a continuous score. T11 does not say which rows it means: P4 |
| N3 a rare cell withholds the row | **in part.** The rare law is shown (B is about .13 of the SE), and .943 is right (.9428). The bound leaves out a term, which opens a new hole: P1. Its formula is 0 for an empty cell as written: P3 |
| N4 joint test scaled by $V_A$ | closed. The law, the sizes quoted and T8's mutation are right |
| N5 refit rule | closed. `few_deciding_units_plugin` keeps the earlier status in `design_status` (`influence.py:1088`, `:1296`, `:1399`), and a status that was already withheld never reaches that code. The rule reads the combination's own loading. T6 has the case |
| N6 T1's tolerance | closed |
| N7 T3's recoding | closed |
| N8 pilot evidence | closed. The two unpiloted readings are named, and a failed joint-test pilot returns the row to its plan |
| N9 a pilot below .943 | closed. Sections 2a and 5 now agree. At .943 and 160,000 fits the gate passes with probability about .99 |
| N10 $C$ in a dense fit | closed |

## Blocker

**P1. The bound B is first order in the cell's error, so a risk row with 0% coverage can be shown.** (Section 2, "Risk rows"; T11.)

$\widehat{RD}$ is quadratic in the average effect. If a pattern with share $P$ of the rows has its effect wrong by $\delta$, the row moves by

$$P\,\omega\,\delta \;-\; (P\delta)^2 ,$$

with $\omega$ read at the estimate. B holds the first term only. It is near 0 when the pattern's score is near $\hat\tau_{\text{ATE}}$, and then the second term is the whole bias. This is an ordinary case: a score of 0 for a group that has no untreated row, in a study whose estimated average effect is near 0.

`bound.py` has 2,000 rows, a binary score, and half the rows at S = 0 with no untreated row. The effect is 0 at S = 1. 200 samples each:

| true effect at S = 0 | samples that B lets through | bias in them | SE | coverage |
| --- | --- | --- | --- | --- |
| 1 | 28 | -.244 | .064 | **0%** |
| .5 | 31 | -.059 | .064 | 100%, though the bias is .9 of the SE and not .25 |

Rev 2's rule withheld these samples. With the square added to B, none of the 400 samples is shown, and the rare law stays shown (the square is about 3e-6 there).

*Remediation.* On the difference scale use

$$B = R\sum_c P_n[w\,|\omega|\,1_c] + \Big(R\sum_c P_n[w\,1_c]\Big)^2$$

for the row of one score. The paired row on the difference scale has no $\hat\tau_{\text{ATE}}^2$ term, so its first-order bound is exact. On the log-ratio scale $\omega$ is also 0 where the score equals the constant $c$, and the row is not linear there either. Define B as the largest change of the row when the means of the bad cells move by up to $R$, clipped to the outcome's range. The same definition gives the formula above on the difference scale. Add to T11 an empty cell whose score equals $\hat\tau_{\text{ATE}}$ on each scale, withheld, with "drop the second-order term" as the mutation. (Rev 2's T11 had the case $s=\hat\tau_{\text{ATE}}$ as shown. Rev 3 dropped it. It belongs back as withheld.)

## Majors

**P2. "$c^\top V_Ac = 0$" is not implementable as an exact 0, and contrasts still show a zero-width interval.** (Section 2, "A coefficient the design gives no variance"; T6b.)

`zero.py` uses review 2's certainty design. It reads the certainty level's mean and its effect from two codings of the same model:

| coding | $\operatorname{tr}S_c / c^\top Vc$ | $\nu_c$ |
| --- | --- | --- |
| indicator, the coefficients | 0 exactly | 0/0, so the plan's 0 applies |
| treatment, the sums that give the same means | 2e-33 to 7e-31 | **34 to 36** |

$\nu_c$ is a ratio, so rounding error gives it an ordinary value. `pt.py` takes the same contrasts through `contrast`. Main and the prototype both show them as `influence_curve` with 36 degrees of freedom and an interval such as [.2021, .2021]. The variance that is reported is larger than the form's (an SE of up to 8e-12), so a test on the reported variance needs room as well. The defect is on main, so this is not a regression, but T7 asks that a contrast and a curve point agree with the coefficient. T6b, which has only the indicator coding, would pass. The words "beyond rounding" of N1's remediation were left out.

The same design makes $V_A$ singular, so $V_A^{-1/2}$ in section 2 does not exist there.

*Remediation.* Set $\nu_c = 0$ when $c^\top V_Ac \le \epsilon\, c^\top Vc$ with a declared $\epsilon$, such as 1e-12, for every combination: coefficient, contrast, curve point, band and test. State that $V_A^{-1/2}$ is the inverse on the range of $V_A$, and that $C$ is 0 off it. Add the treatment-coded model to T6b, with its curve point at the certainty level withheld and its four coefficients shown. Mutation: test for an exact 0.

**P3. The formula of B is 0 for an empty cell.** (Section 2, "Risk rows".)

The section defines a cell as one *arm* at one pattern, and *empty* as no row. Then $1_c$ is 0 on every row for an empty cell, B is 0, and no empty cell is ever withheld. For a constant cell $1_c$ covers only that arm's rows. One untreated row among 1,000 at S = 1 then gives $P_n[1_c]=1/2000$ in place of 1/2, and the row of finding 1 is shown. What the cell moves is the arm's prediction on every row of the pattern. T11 would catch the literal code, but the rule must not depend on that.

*Remediation.* Write $1_{p(c)}$: all rows of positive weight at the cell's pattern, of either arm. A pattern whose two arms are both bad enters twice. With that reading B is 4 to 17 times the SE in the cases of review 1, M4, of review 2, N2, and of finding 3 at 60 and at 1,000 rows (`known.py`, rounded inputs), so all of them are withheld.

*What was checked and holds.* The SE stays usable as the yardstick. An empty or constant cell adds no residual, so the SE is too small and the rule errs towards withholding. An SE of 0 is covered by P2.

## Minors

**P4. T11's "both risk rows" is ambiguous, and one reading contradicts section 2.** In a call with a binary score S and a continuous score Z there are three risk rows. S's row and the paired row are withheld. Z's own row is shown by the rule, because Z has more than 10 patterns. In review 2's law it covers .14 (bias -.074, SE .018), and the paired row .05 (120 samples, `other.py`).
*Remediation.* Name the two withheld rows in T11, and assert that Z's row is shown. State in the docs that a continuous score's row does not see an empty arm in a group, even one that the other score of the call shows.

**P5. Three sentences do not fit the new rule.**
- Paired row: "Its $B$ is the largest of these". When the joint patterns exceed 10 and each score has at most 10, the bad cells of the two scores can be different rows. Their biases add, up to .5 of the SE and a coverage of .921. Use the union of the bad rows of the sets read, for each arm.
- Section 3, after the table: "The cells of line 8 call X319's `empty_cells` and `constant_cells` as they stand". This holds for the calibration only. The risk rows need the patterns, shares and loadings. Say also that the calibration's `unread` record has a 0 loading for the risk coordinates of the joint `correct`. Otherwise `unestimable_shares` withholds a risk row whatever B is.
- Section 1, item 4: "The score assessment reads constant cells as projections do, for the calibration and the risk difference". The risk difference now has its own rule.

## Limits of this review

The probability at 160,000 fits is a normal approximation. The score rule was applied to main's SE, not to a corrected one. The log-ratio part of P1 is by derivation and has no simulation.

## Remediation

Plan rev 4, written by the row's session. No further review read it.

| finding | answer |
| --- | --- |
| P1 | Fixed as proposed, for both scales: the term $D$. Checked against brute force (`probes/bound_check.py`), the log-ratio scale included. T11 has the case and the mutation |
| P2 | Fixed as proposed: the relative threshold 1e-12 for every combination, the inverse on the range of $V_A$, and the treatment-coded model in T6b |
| P3 | Fixed: $P_p$ counts all rows of the pattern. T11 has the mutation |
| P4, P5 | Fixed in T11, section 1, section 2 and section 3 |
