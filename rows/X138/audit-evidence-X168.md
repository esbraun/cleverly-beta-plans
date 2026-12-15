# X138 audit evidence from X168 (discrete-time survival)

Recorded, not judged (audit plan "Learners": the default library's cost belongs to X138).

X168 ran the library default learners end to end on its survival route with the X145 harness
(cleverly-tmle `7fec4e78`, 4 cloud cores, 16 GB, no other load): `TimeToEvent`, 20 intervals, one
cause, binary treatment, n 100,000, p 100, `RegimeContrast` at grid times 5, 10, 15 and 20, the
iterated mean (the default model), cross-fitted with 10 folds (the default), 1,200 planned fits.

| cell | result |
| --- | --- |
| default learners, iterated mean, n 100k x p 100 | timed out at the harness's 5 h cap with no estimator fit finished; peak RSS 1.24 GB |
| the same route with CatBoost (`iterations=500`, `depth=6`, `thread_count=4`) | 3,669 s cold, of which 3,533 s learner time |

So the default stack takes more than 5 h, against about one hour with CatBoost, on this design.
Tables: [`external-review/library-audit-2026-12-06/evidence/X168/scale/R1-results.md`](../../external-review/library-audit-2026-12-06/evidence/X168/scale/R1-results.md).
