# X11 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14 05:0x: plan rev 1, review (amend: 1 blocker, 6 major), rev 2 adopts all findings.
- 2026-11-14 05:3x: PR 1 implementation review (impl-review-pr1.md), all findings fixed; capability-sweep kinds learned_rule+estimated_weights and learned_rule+level added.
- 2026-11-14 08:1x: PR 1 merged, cleverly-tmle #654 (main cfe5678c).
- 2026-11-14 06:0x: PR 2 (f3) implemented (impl-notes-pr2.md); review (impl-review-pr2.md): 0 blockers, 2 major, 5 minor, all fixed; six optimal-value sweep kinds. M1 general defect filed as Fix-16.
- 2026-11-14 10:0x: PR 2 declared run passed every gate (local queue, 31 min); registered (rows renumbered to T57 at merge: T55 X35, T56 Fix-16).
- 2026-11-14 11:2x: PR 3 (bound, simulated confounding) implemented, reviewed (impl-review-pr3.md), fixed; combined with PR 2 as #665.
- 2026-11-14 15:08Z: #665 merged (main fe2f8a59). (f3) delivered; new part (f4) for the replay beside known regimes or with strata. Row 63 closed.
- 2026-11-28 06:2x: (f4), (j4), (n2) claimed by cloud thread "Deliver X11 learned-rule extensions"; planning.
- 2026-11-28 06:4x: plan-f4-j4.md rev 1 written (no study: exact witnesses only); plan review next. plan-n2.md in progress.
- 2026-11-28 07:1x: plan-f4-j4 review (plan-review-f4-j4.md: 0 blockers, 2 major, 6 minor, 1 nit); rev 2 adopts all; repeat review next.
- 2026-11-28 07:3x: plan-n2.md rev 1 written (study learned-rule-ovb-limits, about 16 CPU-h declared); plan review next. f4-j4 repeat review: 1 blocker, 1 major; rev 3 in progress.
- 2026-11-28 07:4x: plan-f4-j4 reviews r3 (3 major), r4 (2 major), r5 (2 minor); rev 6 final. Implementation starts on cleverly-tmle claude/project-thread-wv3wzk.
- 2026-11-28 08:1x: plan-n2 reviews r2 (1 major), r3 (1 blocker), r4 (minors only); rev 5 final. Implementation starts on cleverly-tmle claude/x11-n2 (worktree /home/user/cleverly-tmle-n2).
- 2026-11-28 (n2 impl): PR 1 (point bounds in every setting) on cleverly-tmle claude/x11-n2, commits c88c86d (code and tests, subject still says checkpoint) and 7128e98 (docs), pushed. An amend-and-force-push to retitle c88c86d was denied by the permission check and not retried. PR 2 (limits, study) and PR 3 (benchmarks) not started; the session stopped at the denial. Verified: ruff format/check clean, mypy clean, targeted pytest 8504 passed and 2755 passed 1 skipped, sweep learned/optimal kinds 345 passed, slow treatment-rules notebook 1 passed, prose no unjudged findings (ledger unchanged), nox -s docs succeeded, docs_impact PASS with the body in pr-body-n2.md. Decisions where the plan was silent:
  - The DR nu^2 zero check admits nu^2 = 0 when the representer is identically zero (a stratum contrast whose rule equals the comparator there); a zero estimate with a nonzero representer still refuses.
  - A split-mean learned-rule fit combines its splits as one draw for every parameter it reports, ey_known_regime included, and its feature reads split_mean in place of repeats.
  - The natural-course contrast's m(O, alpha) was negated for the reversed order; fixed (the reversed representer is already negated).
  - The unit regime set that _sup_rule_nu2 builds takes reference code 0.0, since it holds one column.
  - Refusal 1's alternative drops the majorant clause until PR 2 ships the majorant.
  - The settings witnesses live in a new file, tests/unit/test_learned_rule_bound_settings.py, with exact-law helpers in tests/unit/_rule_bound_support.py; test_learned_rule_bound.py keeps the shipped part (n) witnesses.
  - evidence.md indexes no sensitivity unit test, so the new tests get no row there; validation-methods.md lists their claims.
  - Sweep: the repeats kinds must answer only nuisance_models, score_equations and the plug-in bound rows, because support, truncation_curve and refute decline over several splits; M2 and M3 name them with a declined-signature alternative.
  - _rule_bound.py needs no tests/docs_map.py edit: the sensitivity area's glob sensitivity/* covers it.
