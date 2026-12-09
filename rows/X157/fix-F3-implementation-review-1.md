# X157-F3/F10 implementation review 1, 2026-12-07

Fresh reviewer, review model, medium effort, on cleverly-tmle `claude/x157-f3-factor-range`
(`c18d07aa`). Verdict: fix first (code correct; docs and one test gap). All fixed in the next
commit, then PR cleverly-tmle #1053.

Confirmed: matching rule (a fit with a range option never matches a row without it; row-only
range options let G29 static fits keep G29); P9 point fits always carry `tilt_ratio`; every
longitudinal estimator reaches the one call site; JointPolicy traversal matches the real
structure; every planned row value set; tests fail under equality, missing 1/delta, missing
unnamed-level 1, first node only, min-only delta and first tilt only (mutations run, reverted).

Findings and disposition:
1. must-fix: `incremental-mediation-effects.md` said `supported` "at any delta": fixed.
2. must-fix: docs-impact gate: `longitudinal-plans.md` gained the IPSI ratio and the
   `RiskRatioTilt` range; four pages waived with reasons in the PR body.
3. should-fix: no end-to-end witness that the longitudinal call site passes `rr_delta` (a
   mutation to `None` survived): added an LTMLE `RiskRatioTilt` test (0.5 reads G10.rr_tilt,
   2.0 reads experimental naming both ranges), and a mediation end-to-end witness.
4. nits: G29 wording in `longitudinal-tmle.md` and the G29 table in `parametric-gformula.md`:
   fixed.
5-6. nits (shared helper reuse, three-level length-1 plan test): left as is, correct as written.
