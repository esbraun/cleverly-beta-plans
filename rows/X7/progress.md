# X7 progress

## Current state

Claimed 2026-11-29 by the cloud thread "Deliver X7 roadmap row". Branches: plans
`claude/project-thread-w0dhq8`; cleverly-tmle `claude/project-thread-w0dhq8` (implementation and study declarations, no PR yet).
No runs. Plan rev 1 `rows/X7/plan.md` (drafted from the arXiv preprint and the `txshift`
source). Sources read first-hand locally (`rows/X7/sources.md`, plans #976). Plan review 1 of rev 2
(`plan-review.md`: 3 blockers, 8 majors) all adopted in plan rev 3; review 2 (`plan-review-2.md`: 2 blockers, 2 majors) all adopted in plan
rev 4; review 3 (`plan-review-3.md`: 2 majors, 5 minors) all adopted in plan rev 5; review 4 (`plan-review-4.md`: 2 majors, 4 minors) all adopted in plan
rev 6; review 5 (`plan-review-5.md`: minors only, verdict implement) adopted in plan rev 6.1.
Implementation on cleverly-tmle `claude/project-thread-w0dhq8` (Parts A and B, to 4361c87;
preview labels df6185f); implementation reviews `impl-review-1.md` (4 majors), `impl-review-2.md`
(1 major), `impl-review-3.md` (accept). Studies S1 `two-phase-tmle` (d52af06) and S2
`case-control-known-prevalence` (d466e2a) declared, not run (`studies-design.md`). Study design reviews 1 (1 blocker, 4 should-fix; fixed in f67cab91, e6a927a9) and 2
(run pilots; nits fixed in 385d0baf); plan rev 6.3 folds the study changes in. Next: pilots on four
cloud runners (`runner-brief-pilots.md`), then sizing and the declared runs.

**State 2026-11-30 (for a successor).** Declared runs done (S2 914d8b49, S2 small 0fba614d, S1 small
40dab1b5, S1 a59318f5): S1 8/8 primary and 28/28 gated cells, S2 12/12 and 52/52, 0 failed fits.
Registered in 61f554ab; case-control support keyed on a declared prevalence (e35e4851: an
estimated-prevalence fit reads experimental). Docs and study-route keyword fix merged in (bd5a068f).
main merged in twice (52ddace6, 0883e214; X7 fits bit-identical across the first merge, the second
touched only `roadmap-delivered.md`). cleverly-tmle PR #952 is open at 0883e214, assigned to esbraun,
body in `rows/X7/pr-body.md`. Next: when CI is green, merge #952 with merge_method "merge" (Eric
approved opening and merging on 2026-11-30); if main moves and conflicts, merge main into the branch.
After the merge: TRACKER rank 19 to delivered, then S3 (`txshift` pairing, local queue) stays open
under X7.

## Log

- 2026-11-29: row opened and claimed.
- 2026-11-29: plan rev 1 written; published sources requested from the local research thread.
- 2026-11-29: sources landed (plans #976); plan rev 2.
- 2026-11-29: plan review 1 (amend then implement; 3 blockers, 8 majors), all adopted as plan rev 3.
- 2026-11-29: plan review 2 (2 blockers, 2 majors) all adopted as plan rev 4.
- 2026-11-29: plan review 3 (2 majors, 5 minors, 1 nit) all adopted as plan rev 5.
- 2026-11-29: plan review 4 (2 majors, 4 minors, 2 nits) all adopted as plan rev 6.
- 2026-11-29: plan review 5 (0 blockers, 0 majors, 4 minors) adopted as plan rev 6.1; plan done, implementation next.
- 2026-11-29: implementation of Parts A and B pushed (cleverly-tmle 70b4918, 7b8426f); targeted tests pass; test gaps being filled before the implementation review.
- 2026-11-29: implementation reviews 1 (4 majors) and 2 (1 major) remediated; review 3 accept. S1 and S2 declared; design review 1 next.
- 2026-11-29: study design reviews 1 and 2 done (verdict run pilots); pilot brief written, four cloud runners requested.
- 2026-11-30: pilots read (R = 3,600 both); fixes before the declared runs: tilt non-solve now DataError (c56b23e6), step cap 25 to 200 (0bbdd182), support rows unpinned from learners under the nuisance policy (001b5fff); design reviews 3 and 4 (run); case-cohort re-pilot briefed.
- 2026-11-30: case-cohort re-pilot at the 200-step cap (0 failures, R stays 3,600); nuisance-error reading added; design review 5: run. Declared runs briefed at cf4e6f22.
- 2026-11-30: declared runs pass (S1 30/30, S2 60/60 property rows); registered; PR #952 opened, CI running.
- 2026-11-30: cleverly-tmle #952 merged (cccc14bb, merge commit). X7 delivered; S3 (`txshift` pairing, local queue) remains open under X7.
- 2026-12-02: S3 redesigned as a reference-only run on the gated record's own shift draws (`S3-txshift-design.md`), txshift 0.4.0 through its external routes; NumPy mirror agrees within 0.21 SE on all 1,200 draws; txshift loop defect (Q* rescaled by own range from pass 2) avoided by reading the first pass. Design review 1 (1 blocker, 2 majors) fixed; re-review: run. Queued as Study queue item 67 at cleverly-tmle `claude/project-thread-id4q1z-x7` d444f8ce, brief `S3-txshift-brief.md`. Next: read the runner's report, register (pending to reference, PR), `close-row X7`.
