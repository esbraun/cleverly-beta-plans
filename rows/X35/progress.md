# X35 progress

One dated entry per step, newest last.

- 2026-11-14: row opened and claimed (cloud thread hutgbn); Hahn (1998) reading requested.
- 2026-11-14 04:3x: sources landed (plans #609): Hahn not obtained; Chen-Hong-Tarozzi (2008) Thms 1-2, Imbens (2004) and Frolich (2002) restate the bounds; judged sufficient.
- 2026-11-14 05:0x: plan rev 1, review (`plan-review.md`: amend then implement, 0/6/9/4); rev 2 adopts all findings. Rev 2 re-review started; implementation started on cleverly-tmle `claude/project-thread-hutgbn`.
- 2026-11-14 06:xx: plan re-review (`plan-review-2.md`: amend then implement, 0/2/6/0); rev 2.1 adopts all. Implementation on cleverly-tmle `claude/project-thread-hutgbn` (faf2477 + reader/engine follow-ups); fast tests green on the touched modules.
- 2026-11-14 05:5x: study declared (cleverly-tmle 5f34589; `study-declaration.md`); design review found nothing blocking; sizes moved to the study-wide allocation (red 0.025), plan rev 2.2. Capability sweep kind `known_score`, plot and bound-row refusals (ee92793).
- 2026-11-14 06:00: declared run on a Sonnet runner thread, results 385f955: 40/40 property rows and both primary rows pass; paired spread ratios 0.903 / 0.909 (exact 0.9014 / 0.9081); declared-constant control bias -11.2 SD.
- 2026-11-14 06:xx: registered with support rows T55 (in_sample, stacked, binary, arms3); implementation review (nothing blocking) applied (c5b7245); evidence page, grid row, X35 moved to the delivered page; main merged with the plot matrix (#649) and sweep coverage (#648), known-score family pinned.
