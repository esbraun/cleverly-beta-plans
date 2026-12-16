# X182-F5 plan review 1 (Opus medium, 2026-12-06), and remediation

| id | finding | remediation in plan rev 2 |
| --- | --- | --- |
| B1 | Saved `config.support_conditions` is passed back into `classify` by the band, derived estimates, omitted-variable bounds, two-phase and the positivity sweep, so the sentence would double; the sweep would label each bound by the estimator's own `g_bounds` | classifiers take the effective pair, drop an incoming tagged condition and add a fresh one; `retarget` passes the pair it targets; witnesses for both |
| M1 | Bare "auto is covered" makes a fixed bound wider than `"auto"` at small n (or ATT's 0.025) read experimental | covered if at least as wide as the studied bound or as `"auto"` at this fit |
| M2 | Fits whose estimate reads no bounded probability would be flagged | rule 1 restated: the estimate divides by an estimated probability that `g_bounds` bounds; exemptions listed and tested |
| M3 | `classify_blip_fit` and `mediation_support` escape | both added; already-handled routes stated |
| M4 | Longitudinal bound is cumulative, resolved by `resolve_cumulative_g_bounds` | stated; per-fit rule; scalar 0.01 LTMLE witness |
| M5 | `STUDIED_G_BOUNDS` misses C12.greedy; test must exclude declared rows and C11; check "no record = auto" | added and specified |
| m1 | Text must sit in `condition`; row ids are stripped from plain text | reworded |
| m2 | Condition without roadmap records `None` | stable `TRUNCATION_TAG` |
| m3 | Tests likely to move | listed |
| m4, m7 | Point experimental is right; leave `UNMEASURED_TRUNCATION` | kept |
| m5 | Statistical witness | p13 smoke cited |
| m6 | `nuisance_bound` has the same question | filed X182-F7 |
