---
priority: S2
title: [Cover the risk of one arm when nobody in a small high-risk group responds](scope.md)
status: pull request 1427 open, waits for a patch; statistical
owner: local builds (build)
next: the patch for contrasts built by hand, its reading, then merge PR 1427 when its checks are green, then close
---

## Log

- 2027-01-02: X441 opened.
- 2027-01-02: claimed for the plan.
- 2027-01-02: [Plan rev 1](plan.md): a change for the risk of one arm alone. In 3,000 draws of small12 coverage goes from 89.3% to 95.6%; the median width stays 1.00 in ordinary overlap and goes to 1.02 in moderate. It asks for a confirming study of about 23 CPU-hours.
- 2027-01-02: [Plan rev 2](plan.md) after an [independent review](independent-plan-review.md): the rule stands, and the study is five deciding cells of 16,000 samples and two of 4,000, 88,000 fits in all.
- 2027-01-02: Build started on the join of X433.
- 2027-01-02: Built on the join of X433. Eight mutations are caught, and 274 compared records show no unintended difference.
- 2027-01-02: [Build report](build-report.md): on main with X426, X428 and X433. 636 nearest tests pass. The study has 88,000 fits, about 11 CPU-hours.
- 2027-01-02: [Independent review of build and study](independent-build-review.md): clear, no findings. The study was handed over on 9bad9410.
- 2027-01-02: [Reading of the study](study-reading.md): all six decisions clear. The treated risk covers 94.0% to 96.9% in the five cells, and the old rule 89.4% in the first.
- 2027-01-02: PR 1427 is open on main with PR 1424, with the corrections from the independent reading of the results pages.
- 2027-01-02: The last independent reading found two faults that are on main already: `contrast()` loses the allowance for a difference without `gradient=`, and for `ey_obs - ey0` with clusters. PR 1427 takes the repair, with scaled differences and single levels (a working decision, open to the review). Other contrasts are [X445](../X445/scope.md).
