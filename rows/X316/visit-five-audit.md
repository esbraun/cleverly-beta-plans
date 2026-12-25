# X316 review of the existing G51 visit-five claims

2026-12-24. Owner-source audit only. Plans at `11e251c6f0e1`, library branch at
`8f693ae556ce` and library main at `e3862e42889`. No fits, probes or test runs.

## Finding

The labels record study coverage of a configuration. Main also makes a broader
**method claim** that needs correction. Keep the correction on the X316 branch.
I found no basis to discard a recorded verdict. This review supplies evidence for
the owner and Eric. It does not approve a label, a new screen or a run.

* Plans `archive/INDEX.md:97` points back to closed X91. At archive commit
  `3f90bc5`, `X91-F-design.md:238–249,289–307` specifies bounded denominators.
  The table's zero remainder for fully declared mechanisms is expressly conditional
  on the floor **not binding**. The argument also uses a solved score and convergence
  of the hazard fit with sampling conditions. See lines 530–557 for study gates and
  `X91-F-study-review.md:1–20` for the review of the declaration. The old design's
  proposed row name has since given way to two rows. The archive records the
  original restriction, with no decision on X316's proposed finite-size screen.
* Both library pins, `src/cleverly/_support.py:228–243` and
  `docs/user-guide/reading-output.md:241–263`, define support per estimate by
  applicable passing simulation evidence. A similar configuration can match.
  Neither the law nor a learner's performance on the user's data is certified.
* On main, `docs/technical-reference/dr-tmle/theorem.md:750–773` asserts exact
  cancellation and validity for any hazard with all mechanisms declared, despite
  noting approximate covariates. `docs/user-guide/methods-learners.md:264` and
  `survival-fitting.md:246–258` overstate one-wrong validity. The latter assigns
  an ordering condition to the wrong side. The main evidence page
  (`docs/technical-reference/method-evidence/survival-dr-tmle.md:38–44`) does
  condition exactness on no binding, but implies equality of the two fits.
  These claims can mislead readers of either label.
* The branch corrects those passages and the capabilities link. Its theorem
  (lines 727–813) separates the measured labels from general validity. At
  randomized L-S covariates (4,4), the declared product at five is
  0.5/(1+exp(1.5))^4, below .01 on an open set. Zero auxiliary scores leave the
  bounded ordinary score. Error in just one arm there can affect the difference
  too. The branch test in `tests/unit/test_survival_guard_support.py:573–655`
  illustrates the mechanism through **four**, without measuring bias at five.
  Estimated fits also change reductions and auxiliary scores. The relevant H1
  or H2 condition in a one-wrong argument does not establish negligible bounding
  error. See [the plan §2](plan.md) and [the review](independent-plan-review.md).

## What passed and what can match

Branch line references under `src/cleverly/` below. Both pins have the same
G51 row data and registered primary results. See `_support_rows.py:149–158,
8492–8558,9381–9391,9448,9536–9537`, the evidence page lines 1–73,106–122
and `tests/canonical/survival_dr_tmle/performance-tests.csv:1–19`.

| Row | Ten-fold L-S configuration | a0 coverage | a1 coverage | a1 minus a0 coverage |
| --- | --- | --- | --- | --- |
| G51.estimated | Observational, all nuisances estimated, correctly specified logits before bounding | .9422–.9513 | .9430–.9525 | .9415–.9482 |
| G51.declared | Randomized, assignment and retention known, hazard omits W2 | .9457–.9528 | .9488–.9550 | .9485–.9560 |

Each range spans n = 1,000, 4,000 and 16,000, 6,000 draws per size.
All 18 primary rows passed. Reversal uses the same contrast evidence. The
declared difference passed even though arm errors nearly cancel in the untargeted
control. No earlier visit follows. The recorded intervals were symmetric Wald.
The page reports a range-logit level recheck and explains the later MOVER and
skew-t scales. Those scales did not each have a new primary run.

The key is cross-fitted, binary baseline treatment held over five visits, hazard
engine with one event type. The declared row names treatment at 1 and retention
at 2–5. See `longitudinal/drift.py:1598–1603,1925–2019` and
`tests/unit/test_survival_guard_support.py:219–332,515–569`. Routing to the
engine when no mechanism needs estimation does not itself match every qualifier.
Partial censoring declaration with other censoring still estimated does not
inherit the declared row. The corrected fit refuses estimated treatment with
declared censoring. With any mechanism estimated, the empty guard routes to
ordinary hazard LTMLE. With all declared it can share G51.declared. Only the
corrected fit had primary gates. Hazard LTMLE was paired with a different stopping
rule, as the branch row docstring clarifies. Sharing the score does not imply
identical fits or separate calibration.

## Recommendation and open decisions

Retain the measured history. Complete the branch correction by spelling out the
table's scope in both public row limits and on the evidence page, including the
paired guard qualification, historical scales, user responsibility for nuisance
validation, possible persistent or first-order drift under binding and the missing
estimated fitted bound. Avoid implying that all intermediate sizes were tested.
The branch already explains binding for declared fits. Its row limits still omit
the caveats and the evidence page needs the estimated qualification.

Obtain explicit G51 owner confirmation or a designated successor within X316.
X91 is closed. This audit cannot substitute for that confirmation. Record whether
the existing measured interpretation and shared guard attribution are accepted.
Eric still decides whether the proposed screen may earn new measured claims and
must resolve scope before any label change. Under a validity requirement refer
**all six** existing targets as possible support defects. Under the proposed
screen declared clearance awaits review and all three estimated targets at five
remain unresolved, including the reverse contrast. Keep the [G51 hold](g51-revision.md)
in force. No evidence here invalidates a historical gate or justifies a rerun
under `guide/studies.md` (“When a study reruns”).
