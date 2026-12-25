---
priority: S1
title: [Keep targeting's outcome floor from biasing intervals under wide bounds or rare outcomes](scope.md)
status: waiting for independent review. Plan rev 5 @ plans b87c480c07b8c3c58429adcee7bcec88bb923325 (four own reviews closed); no library code
owner: thread "Fix wrong intervals from wide outcome bounds [X337]"
next: check the independent review's findings and fix the confirmed ones ([early challenge](../../guide/early-challenge.md)), then implementation; no library code before that
---

## Log

- 2026-12-25: X337 opened, found by the check of the X133 plan challenge.
- 2026-12-25: X337 plan 37a5b945b808 and X314 at 26a892ca2a3 share iterative.py and targeting.py. First ready lands first. The later change takes the merged solver and rechecks outcome floors, coupled stopping, carries and affected evidence.
- 2026-12-25: claimed for triage, the plan and the plan review. The change is statistical: early challenge trial, row 5 of 5.
- 2026-12-25: triage: real, S1. It also biases a binary outcome with risks under .0005 ([scope](scope.md)).
- 2026-12-25: [plan](plan.md) rev 1: a floor of mean / (√E log E), with E the effective events, and a likelihood check in the hazard walk. Rare-event hazard fits had the same bias. Two simpler rules failed on stability ([pilots](evidence/results.md)).
- 2026-12-25: [plan review](plan-review.md): amend, 1 blocker and 8 major, all adopted. Rev 2 sets the floor by arm, resolves it in the caller, caps it at each route's floor today, and compares the hazard walk's loss with the initial fit's.
- 2026-12-25: repeat review: 1 blocker, 1 major, 4 minor, all adopted in rev 3. A rule, stratum or early horizon inside a common arm needs its own floor, so a group is now the set of rows behind one reported mean.
- 2026-12-25: second repeat: 0 blockers, 3 major, 2 minor, all adopted in rev 4 (three missing groups; cells D and F).
- 2026-12-25: third repeat: 0 blockers, 1 major, 2 minor, all adopted in rev 5. The major (weights of a stochastic policy on the backward walk) takes the review's own tested fix and a test, so the row's reviews stop here and the independent review reads the whole plan.
- 2026-12-25: [independent challenge](independent-plan-review.md) of rev 5 and its [check](independent-plan-review-check.md): no blocker, 5 majors. Keep the plan, add the residual size to the floor, pilot a clip of the start only. No library code before the majors are closed.
