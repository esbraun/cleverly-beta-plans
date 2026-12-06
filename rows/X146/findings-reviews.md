# X146 findings review 1 (2026-12-06)

Fresh Opus (medium) subagent, plan section 5 step 5. It reran p01, p04, p07 and p09 (all
reproduced), tried to refute F1 to F7, searched for estimator reach, and read the coverage file.

| item | review verdict | remediation |
| --- | --- | --- |
| F1 | confirmed; proposed minor (no page promises a frame); found that the encoded order is not the declaration order | kept major (section 1 "a crash on ... a likely input"), reason recorded in F1; the order trap added to F1 |
| F2 | confirmed; public-only (point, `SequentialIPW`, `LTMLE` with {1,2} coding unaffected); major defensible, table has no row | the table point recorded in F2; reach evidence cited |
| F3 | confirmed; no estimator reach (baselines refuse NaN; g-formula masks fit rows); proposed minor | reach recorded, the request to X163/X166 dropped; kept major for consistency with F2 |
| F4-F7 | plausible or confirmed | none |
| N1 (new) | two-class `predict_probabilities` swaps classes not {0,1}; reaches `ParametricGFormula` (0.393 against 0.687 and truth 0.69) | filed as [X146-F8](../../external-review/library-audit-2026-12-06/findings/X146-F8.md), major; reproduced in p12 |
| N2 (new) | untasked `SuperLearner` crashes in the g-formula categorical slot, against the documented task hand-off | filed as [X146-F9](../../external-review/library-audit-2026-12-06/findings/X146-F9.md), major (crash on a documented option) |
| coverage gaps 1-10 | listed | closed by p11 (keep_learners on DRTMLE, AdaptiveIPTW, LTMLE, CTMLE refusal; deep seeding; ungrouped-resampling warnings; untasked roles), p12, the p01 SE column fix, promises P36-P40, C4/C5/C6 marked open, the 1,000-level category and kept-learner memory named under C6, the tutorial run recorded |

No blocker. Review 2 checks F8, F9 and the remediation.

# X146 findings review 2 (2026-12-06)

Fresh Opus (medium) subagent on the remediation. It reran p12 (identical output) and confirmed F9
and the g-formula reach of F8. One major left: F8's statement that the other callers always pass
`[0, 1]` was false. The declared-atom dose density (`_nuisance.py:2506-2508`) drops class 0 when no
fit row is off an atom and passes `(1, 2)`, so the swap reaches point MTPs with `ratio="density"`
and `dose_atoms` and longitudinal dose nodes; the same path gives a Super Learner labels {1, 2}
(F2). Minor: F8's wording ("right only when [0, 1]"; `[0, k]` is right), stale coverage rows,
the promise count, unprobed P36 and P37.

Remediation: F8 gains the second reach, the precise condition and the atom evidence (p13, p14);
F2's reach now names the atom path; coverage rows and the promise count corrected; P36 and P37
probed (p15, pass); the one-atom case recorded as not traced and handed to X156 with F8. F1 and F3
at major judged defensible (F3 "at the generous edge").

# X146 findings review 3 (2026-12-06)

Narrow repeat review of the review-2 remediation: clean. Two minors fixed: F8's root-cause line
(`_fitting.py:644-646`) and an unsourced classifier-route SE dropped from F8's p14 citation.
The findings review is done; no blocker or major issue remains open.
