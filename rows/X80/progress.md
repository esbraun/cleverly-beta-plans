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
