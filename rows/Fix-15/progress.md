# Fix-15 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: plan rev 1, review 1 (amend then implement), rev 2 adopts all findings; PR 1 implementation started on cleverly-tmle claude/project-thread-abqnh4.
- 2026-11-14: PR 1 opened as cleverly-tmle #656; implementation review 1 (`impl-review-1.md`) findings fixed; CI found the ratio kinds belong in M10's `fails_on` and the estimand-choice `ValueError` needed a `BUILTIN_ALLOWED` entry (16219c7).
- 2026-11-14: PR 2 (branch `fix15-sweep`): 26 sweep kinds; fixes: the projection E-value row and call now agree with and without an explicit estimand (R9, P1); a LearnedRegimen fit's `truncation_curve` and `refute` rows quote the F27 refusal. Implementation review 2 (`impl-review-2.md`): one medium (explicit-estimand E-value on a projection) and five lows, all fixed or answered. The remaining exemptions (no assessment facade) moved to X104.
- Follow-ups taken from Fix-3's thread (PR 3): refutation p-values of the future-treatment and negative-control-outcome tests use the estimate's Wald test; the missingness tilt at delta = 0 keeps bounds, outcome family and components.
