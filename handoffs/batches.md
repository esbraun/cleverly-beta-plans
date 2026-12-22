# Batches of S3 and S4 audit rows

Rules: [guide/process.md](../guide/process.md#batches-of-small-audit-rows). Order is priority: wrong
numbers, labels and refusals first, evidence pages last. S1 and S2 rows come before all of them.
Each row's scope is `rows/<ID>/scope.md`.

| batch | area | rows | shared files and order | owner | status |
| --- | --- | --- | --- | --- | --- |
| A | Dose and simultaneous bands | X204, X205, X206, X270, X272 | none | Claude batch A thread, 2026-12-22 | cleverly-tmle PR #1243 open, reviewed clean ([review](../rows/X204/impl-review.md)); merges on green CI, then all five rows close; branch `claude/project-thread-3cds16` |
| B | Support reasons and derived labels | X214, X215, X225, X227, X233, X284, X302, X305 | `_support.py`, `_inference_status.py` | Claude batch B thread, 2026-12-22 | [plan](../rows/X215/plan.md); implemented and [reviewed](../rows/X215/implementation-review-1.md) on cleverly-tmle `claude/project-thread-6fas3o` @ `e82398f4b`, built on `claude/x151-f18-pr`. Next: when X151 merges, merge main, rerun the affected tests, open the PR |
| C | Support rows and their caveats | X211, X212, X222, X223, X232, X234, X235, X243 | `_support_rows.py`, `support_dispositions.py`, which S1 rows also edit: sync first | none | free |
| D | Refusals and input checks | X196, X197, X247, X251, X252, X253, X300, X303 | none | claude/project-thread-1g6v3h | PR #1241, `claude/project-thread-1g6v3h` @ 70f9941c8, CI running (`rows/X196/progress.md`) |
| E | Available methods and the study API | X248, X249, X254, X256, X277, X278, X279, X280 | `study.py` | none | free |
| F | Refuters, learner checks and sensitivity | X191, X195, X262, X263, X265, X283, X291, X304 | none | batch F thread | implemented on `claude/project-thread-gm5ola`; implementation review next |
| G | Riesz fits | X194, X255, X297, X298 | none | none | free |
| H | Memory, cost and thread guidance | X230, X293, X294, X295, X306, X307, X308, X309 | none | none | free |
| I | Reports, forests and quickstart | X198, X245, X246, X257, X267, X268, X281, X282 | X198 and X257 share the quickstart with X188 | none | free |
| J | Trials with external data | X192, X193, X201, X250, X269, X292 | none | none | free |
| K | Clustered and survival evidence pages | X208, X209, X213, X244, X266, X275, X285, X289 | `evidence/document.py`, `descriptions.py` | none | free |
| L | DR-TMLE, case-control and hazard evidence pages | X226, X236, X241, X242, X258, X259, X260, X261 | none | none | free |

Batches that share a file, by their scopes, merge in letter order, and the later one builds on the
earlier one's branch: `_support_rows.py` and `support_dispositions.py` C, K, L; `_support.py` and
`inference/results.py` B, I, J; `study.py` D, E, J; `assessment.py` B, E, J; `methods.py` E, G;
`ctmle.py` and `crossfit.py` E, H; `causal_data.py` and `survival/engine.py` D, H;
`dose_response.py` B, H; `tmle.py` D, G; `estimators/base.py` A, I. A, B, D and F share none with
each other, so they can start together.

On their own, before the batches, because they may change a fitted result, a label's rule or a
statistical rule. Claim these in `TRACKER.md`.

1. X228 (critical value of repeated bands; classify the registered studies it moves), then X229 in
   the same thread, since both edit `median_bands`.
2. X200 (order of the adjustment columns in exposure ranking).
3. X301 (Riesz sieve growth, which can change when an interval is withheld).
4. X210 (the joint band control).
