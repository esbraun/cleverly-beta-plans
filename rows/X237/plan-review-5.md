# X237 plan review 5

**Verdict: ready to implement, with three small text amendments.** No blocker and no major. The width reader can be
coded now. Make finding 1's sentence before the studied pairs are coded, and finding 2's before the texts are.

Read: plan rev 5 at plans commit `bfcaef9dafd77ff2d67a4e51a7ac8c473a0d858d`; code at `4940e26b`. This review covers
the fixes of [review 4](plan-review-4.md) and what they touched.

Counts: **0 blockers, 0 majors, 3 minors, 1 nit.**

## Runs behind this review

The scripts ran with `/home/user/cleverly-tmle/.venv/bin/python`. They are in
[pilot/review5](pilot/review5).

| script | what it does |
| --- | --- |
| `cells.py` | the design each learner really fits in the `T33` and `T34` cells and the point cell of the full-refit bootstrap study; main's labels there and on one fit each of `insample_2k` and `insample_crr_2k`, with 200 bootstrap refits |
| `arms.py`, `past.py` | the smallest arm in all 20,400 registered draws of `insample_2k`, `insample_crr_2k` and `mtreat_both_4k`; main's labels on the draws past .02 |
| `rule.py`, `products.py 4000` | fits where a pair answers one ratio and another is past its limit; the spline and polynomial counts; the columns of cells 12 to 14 |
| `t59.py` | the gate and the ratios on 200 draws of each in-sample `T59` layout |
| `cell21.py 2600` | cells 20 and 21 as rev 5 declares them |

## Review 4's findings

| finding | resolved | why |
| --- | --- | --- |
| 1 spline count | yes | 18 columns, and 0 of 20,400 registered draws past .02 in each 2,000-row cell. `mtreat_both_4k` keeps 9 draws past it (finding 3) |
| 2 two limits, two texts | **partly** | every ratio has its own limit. The rule does not say how a pair enters it (finding 1), and two of the sentences are false for some rows (finding 2) |
| 3 exceptions | yes | the study's own fit is used and the 40-cluster cell is named |
| 4 pair on 10 clusters | yes | it answers the cap only, with its own unit. Its text is finding 2 |
| 5 cells 20 and 21 | yes | they pass as declared, see check 4 |
| 6 card | yes | both cluster limits are in section 9 |
| 7 wording | yes | the text says 100 clusters only |

## Minor

**1. The rule does not say what happens when a pair answers the governing ratio and another ratio is still past its
limit.** Section 2 says that the ratio largest relative to its limit "governs ... and decides the label". It also says
that a pair answers for its own unit only. The two give opposite labels in these fits:

| fit | governs | second ratio | main's label |
| --- | --- | --- | --- |
| products of the treatment and one covariate, 40 equal clusters of 20 treated whole | 3/40 = .075, 3.75 times its limit, answered by the 3-on-40 pair | smallest arm 1/20 = .05, 2.5 times | `T11.in_sample`, supported in 20 of 20 |
| two covariates, 10 clusters of 12 treated by row | 3/10 = .30, 1.5 times the cap, answered by the 3-on-10 pair | rows 3/120 = .025, 1.25 times | experimental, 20 of 20, for another reason |

In the first fit the pair must not decide, because cell 19 is additive and measures no arm of 20 clusters. The wrong
reading does no visible harm there (coverage .961 (.003), SE/SD 1.026), so this is a rule to state and not a
failure.
*Fix:* add to "Which count governs": "A pair first removes the ratio it answers. The largest of the ratios that remain
governs, and the fit is supported only when none of them is past its limit." Add the first fit to "Studied pairs" as
experimental. In "The cluster cap", give the 3-on-10 test clusters of 40 rows: with 30 or fewer, main already reads
experimental.

**2. Two "No study measured" sentences are false for rows whose own study did.**

- *The cap.* "No study measured this interval above 0.20 per cluster." The 3-on-10 pair comes from a gated cell of
  `T11.in_sample` at .30 per cluster. So the sentence is false on that row, for example at 4 columns on 15 clusters.
- *The refit route.* "No study measured this kind of interval above 0.02", when the row has no pair. The `T59` refit
  rows have none, by section 2, and their gated refit cells ran past it. The gate fires in 79% to 100% of the
  in-sample draws, and 4 columns per arm then give .167, .080 and .039 per sampling unit at 30, 62 and 126 units.
- *The arm.* The list of replacement units has no "clusters in the smallest treatment group". Yet section 2 lets that
  arm's clusters govern, for the cap and for whole-treated clusters.

*Fix:* state the limit of the label, not what studies did. Cap: "This label extends to 0.20 per cluster." On a row with
a cap pair add "or to 3 columns on 10 clusters". Refit without a pair: "This label extends to 0.02 for this kind of
interval." Add the fourth unit. Add a `T59` refit fit and a `T11.in_sample` fit past the cap to the text tests.

**3. The evidence test cannot hold for every draw of `mtreat_both_4k`.** At 18 columns an arm needs 900 rows. Of the
20,400 registered draws 9 have fewer (888 to 899), so .0200 to .0203. Main supports five of the nine: replicates 1850,
6168, 12362, 13930 and 14042. Section 4 says that the cell "stays supported" and that the implementer stops if another
cell moves. Review 4 read 1,000 draws and saw none.
*Fix:* use the plan's own rule for random units: a cell stays supported when at least 99.5% of its draws stay inside the
limit. The nine are .04%. Do not raise the limit or add a pair.

## Nit

**4.** "A spline's count is the rank of its design beside the intercept" holds for continuous inputs. With one binary
input of three the count is 18 and the rank 13, because some bases are never reached. The count stays right as "columns
offered", and errs on the strict side. State the test on continuous covariates.

## Checks

1. *The count.* A default spline on 3 continuous inputs has 21 bases and rank 18. With `include_bias=False` it has 18
   and 18, and the plan subtracts nothing. `PolynomialFeatures(2)` on 8 inputs gives 45 less 1, the 44 of cell 10, and 44
   directly without its bias. Within an arm the 44 lose `A`, `A²` and the seven repeats of `W`: 35, as stated. A spline
   followed by a polynomial is also right if the steps are applied in order. Cells 12 to 14 have the most columns
   that keep 99.5% of draws inside: 22 (23 keeps .989), 18 (19 keeps .976) and 7 (8 keeps .51).
2. *The unchecked cells.* None moves, apart from finding 3's nine draws.

   | cells | design | ratio | main |
   | --- | --- | --- | --- |
   | `T33.density`, `T33.classifier`, `point_vector_mixed` | 5 columns, squares included, 2,000 rows | .0025 | supported |
   | `T34`, the categorical vector | 5 columns, 2,000 rows | .0025, and .014 against the smallest cell | supported |
   | `boot_ate_point_tmle` (`T01.binary`) | cell means on 6 cells, so at most 5 columns, 1,000 rows | .005 | Wald and bootstrap supported |
   | `insample_2k`, `insample_crr_2k`, Wald and bootstrap | 18 columns, smallest arm 907 and 920 | .0198 and .0196 | both kinds supported |

   A bootstrap interval has the width of its fit, so the full counts settle it. The other cells of the full-refit
   study are longitudinal or cross-fitted, outside Part A.
3. *The rule's other cases.* Under a silent gate the smallest arm takes rows at .02 and its own clusters at .20, with no
   conflict. A tie at 10 clusters of 10 (1.5 times both limits) stays experimental under finding 1's rule.
   "Clusters with equal shares" keeps the 3-on-10 pair away from whole-treated clusters.
4. *Cells 20 and 21.* With the cluster-varying effect, 2,600 draws each and gate-silent draws only: cell 20 covers .943
   (.005) with SE/SD .994, and cell 21 .945 (.005) with .984. All of these draws are supported. The gate fires in 24.4% of
   cell 21's draws, so about 7,860 of 10,400 remain. The cell then passes calibration with probability .9999 at SE/SD
   .98, .995 at .97 and .989 at 1.03. Rev 5's "about 23%" and "about 8,000" are close enough.
5. *Budget.* 21 cells, 7 controls and 2 ridge cells at 8,000, with 2,400 more in cell 21, are 242,400. As stated.
6. *Fresh implementer:* with the three sentences above, nothing in the changed text leads to a wrong count, a wrong
   label or a test that cannot pass.

Not checked: property fits of other in-sample studies were not refitted under a stand-in width condition. The
bootstrap label was read on one draw of each `T49` and `T50` cell. The planned evidence test must cover both. The settled
parts of earlier reviews were not reopened.

## Remediation (rev 6)

All four are adopted in the reviewer's wording: 1 in sections 2 and 4, 2 in sections 3 and 4, 3 and 4 in section 4.
With no blocker or major, no repeat review is due.
