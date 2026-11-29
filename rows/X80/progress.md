# X80 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: own thread "Plan X80 ratio trimming on hazard path" took the row. Code read in the
  cloud: lmtp 1.5.4 (`.trim` acts only on the iterated-mean density ratios, `utils.R:41-42`,
  `density_ratios.R:21`; no hazard model), survtmle 1.1.3.9000 (`gtol`, a fixed lower bound on
  `g` and on the censoring survival `G_dC`, `censoring_estimate.R:243-246`,
  `treatment_estimate.R:176-182`), concrete 1.1.0 (`MinNuisance`, a lower bound on the
  clever-covariate denominator, `formatArguments.R:49,171-177`). None trims by a quantile. Paper
  read requested from the local research thread.
- 2026-11-29: plan rev 1 (`rows/X80/plan.md`): the `lmtp` per-node trim carried to the hazard
  clever covariate as a capped-factor function of the arm; new study `option-ratio-trim-hazard`;
  separable regimens refused. Plan review starts on rev 1 while the paper read runs; the read is
  folded in rev 2.
- 2026-11-29: local paper read merged (plans #932, `rows/X80/sources.md`): no source defines a
  quantile trim of the hazard weight. Plan review of rev 1 (`plan-review.md`): amend then
  implement, 1 blocker (path-engine slot weight dropped the future policy mass), 3 majors.
  Rev 2 resolves them and folds the read in; a narrow repeat review follows.
- 2026-11-29: repeat review of rev 2 (`plan-review-2.md`): amend then implement, 0 blockers,
  2 majors (path-engine identity stated for the slot instead of the prefix-class sum; D2
  underpowered with no exit for a suspect). Rev 3 resolves all seven findings; a narrow third
  review follows.
- 2026-11-29: third review of rev 3 (`plan-review-3.md`): no blocker or major; two minors and two
  nits fixed in rev 4. The plan review loop is done; implementation starts on cleverly-tmle
  `claude/project-thread-0era73`.
