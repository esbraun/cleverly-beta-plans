# Post-0.2.0 priorities (Eric, 2026-11-05)

Eric approved this order on 2026-11-05 03:02Z in the thread "Propose roadmap prioritization
criteria" (proposal doc https://claude.ai/artifact/63NCPTQzkSxDkPoLLLtCvw). It replaces the
"after beta" ordering of the roadmap grid. The development pause of 2026-11-04 is lifted for this
work.

## Criteria

Rows are scored for popular use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics.

| criterion | points | top score |
| --- | --- | --- |
| reach (counts twice) | 0 to 4 | one point per audience whose routine questions the row answers |
| default path | 0 to 2 | the gap is hit on a default or near-default analysis |
| unlocks | 0 to 2 | two or more later rows reuse the work |
| readiness | 0 to 2 | published support already read first-hand |
| cost | 0 to 1 | the studies run in the cloud in under 24 hours |

A dependency goes first. A wrong published number jumps the queue (remediation tiers unchanged).
A missing comparator never lowers a score. Readiness and cost order rows within a tier only.

## Order

| rank | tier | row | note |
| ---: | ---: | --- | --- |
| 1 | 1 | P1 part A: CATE contract | `ConditionalContrast` estimands, modifier schema, conditional prediction result, persistence, out-of-fold calibration, assessment |
| 2 | 1 | P1 part B: EP learner | source https://arxiv.org/html/2402.01972v2 (van der Laan, Carone and Luedtke); CATE and conditional relative risk |
| 3 | 1 | P1 part C: EP curve as the declared rule learner of the learned-rule value | no new theory once part B lands |
| 4 | 1 | X90 adaptive TMLE | arXiv:2405.07186, ATE from an RCT augmented with real-world data |
| 4b | 1-2 | X92 plots and visualizations | Eric 2026-11-07 02:23Z: after the tier-1 rows and before the survival estimands; plan X92-plan.md |
| 4c | 1-2 | X93 smooth dose-response curve for a continuous treatment | Eric 2026-11-07 03:06Z: its own row right after X92; Kennedy et al. 2017, npcausal `ctseff` |
| 5 | 2 | X91 survival targets across the estimators, taking in X56 | Eric 2026-11-05 03:06Z: survival estimands on as many current algorithms as possible. Today LTMLE (both survival models), SDR, IPSI, SequentialGComputation, SequentialIPW and ParametricGFormula fit survival and competing risks; CTMLE, DRTMLE and AdaptiveIPTW have no longitudinal or TimeToEvent path, and StructuralNestedMean refuses survival. Parts: (a) X56 (a) eliminated competing events on every longitudinal engine; (b) C-TMLE for time to event (Stitelman and van der Laan 2010, IJB); (c) DR-TMLE and AdaptiveIPTW survival after a source audit; (d) sensitivity checks on censored and survival fits (simulated confounding refuses them today; F16 owns the bounds); (e) X56 (b, c) separable effects after their audit; (f) structural nested failure-time models after a source audit |
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | published support |
| 7 | 2 | X6 continuous-time survival and competing risks | `concrete` comparator runs local |
| 8 | 3 | X54 few-cluster intervals | |
| 9 | 3 | X77 censored price policies | |
| 10 | 3 | X35 efficient known-score ATT and ATC | |
| 11 | 3 | X76 widened with the X69 gaps: `ratio_trim=`, `markov_order=` (X33), a binding isotonic projection (X14) | |
| 12 | 3 | X32b and X71 repeated outcomes | |
| 13 | 3 | X73 pooled g-formula | |
| 14 | 3 | X11 remaining parts | |
| 15 | 3 | X81, X80, X75 | |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19 | 5 | X7 two-phase sampling | |
| 20 | 6 | on demand: X10, X50 to X53, X55, X57, X58, X60 to X66, X72, X74, X78, X82 remaining parts, X85, X87 | start when a user or a higher row needs one |

X59 keeps running in the local queue outside this ranking.

## Standing decisions

- HAL is outside the scope of this repo (Eric, 2026-11-05 02:54Z). Neither the EP learner nor
  adaptive TMLE requires it: the EP sieve can be any basis and the adaptive working model can be
  chosen with the shipped lasso. No basis-learner row. X55 (b) needs an external HAL fit.
- arxiv.org is blocked in cloud sessions. First-hand source reads run in a local session and land
  as `P1-sources.md` and `X90-sources.md` in this repo.
- The roadmap gate "P1, R1, and R2 move forward only when they reduce a concrete implementation
  burden of a beta row" is lifted; the cleverly-tmle roadmap edit removes it.
