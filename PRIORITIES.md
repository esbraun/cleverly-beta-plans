# Priorities

## Fixes first (Eric, 2026-11-11)

Eric, 2026-11-11 01:04Z: "update the roadmap to prioritize fixes after we finish the currently
inflight items". This section ranks above the 2026-11-05 order further down. The work in flight
finishes as it is. Then the fix rows below take threads and study compute before any feature row.

### Stage 0: in flight, finish as is

| work | thread | state on 2026-11-11 |
| --- | --- | --- |
| Codex A2: targeted missingness tilt and its study (CDR-001) | "Fix missingness-tilt intervals" | built; study declaration next |
| Codex B: linked MSM quasi-likelihood projection (CDR-005) | "Fix linked MSM projection" | cleverly-tmle #607 merged 2026-11-11; triage marked fixed |
| X93 S2: npcausal `ctseff` comparator, three of six equivalence pairs red | "Add smooth dose-response curves" | cleverly-tmle #608 open |
| X91 survival targets: sizing pilot, parts F and G (X94 with part G) | "Plan survival estimands row", "Run survival estimator sizing pilot" | in progress |
| `X4-finite-sample`: SDR `both_correct__n_2000` cell of `longitudinal-sdr` | "Fix SDR finite-sample bias at n=2000" | started 2026-11-11 |
| `band-finite-sample`: `six_regimens__simultaneous_band` cell of `longitudinal-sdr` | "Fix six-regimen simultaneous band coverage" | started 2026-11-11 |

### Stage 1: fixes, in this order

Confirmed defects come first, then intervals that cover below their level on outputs labelled
`supported`, then intervals already labelled experimental, then test-design faults, then shipped
options that no registered study measures. Each row follows the usual pipeline: diagnosis and plan
on Opus high, implementation and reviews on Opus medium, study runs on Sonnet medium runner
threads, with a design review before every run.

A red cell closes only by its owner's acceptance in the roadmap's Red-cell owners table. Prefer a
correction that improves the interval users get, with its own registered study, over a rerun at a
larger size. Eric, 2026-11-10: don't repeat long runs just to re-register a known-acceptable
result. The red-cell rule still holds: no margin, law, budget or cell changes to pass a test.

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1 | Fix-1 Codex leftovers | CDR-008: a transformed repeated longitudinal contrast loses its support record, because `transform_estimate` calls `make_estimate` without `support=` (`src/cleverly/inference/results.py:345`, still so on main 3fa0ff10), so the result says "built outside a classified fit". Q2: `docs/technical-reference/method-evidence/how-to-read.md` says a verdict "must become easier, or at worst stay put, as replications grow", which holds only for fixed empirical summaries | the support record survives the identity and logit transforms, with a test of each; the wording states the fixed-summary condition. No study | none; small, can start at once |
| 2 | Fix-2 simultaneous bands below 0.95 | the other five `band-finite-sample` cells: `all_reported` of `canonical-ltmle-survival`; `categorical_ltmle`, `categorical_ltmle_crossfit` and `cde_z0` of `default-simultaneous-bands`; `clustered_regimens` of `clustered-cross-fitted-ltmle` | the owner's acceptance: a small-sample band correction with its own registered study, or re-declared cells, passes | the six-regimen thread. If it finds a defect or ships a correction, apply it here first |
| 3 | Fix-3 Wald intervals in small strata and sparse arms | `strata-boundary-mean`, `X8-logit-small-stratum`, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `composite-high-arm`, `F4-calibration-draws`. Each reads a shortfall in a stratum of about 400 rows or an arm with a small mechanism, shared with the R comparator where one ran | one small-sample interval correction, read first-hand (local research thread), with its own registered study over these cells | the SDR n=2000 thread, if it ships a small-sample correction; Fix-2 for the stratified band cells |
| 4 | Fix-4 clustered intervals | X54 parts (d), (f) and (g), owner `F28`: the fold-evaluated degrees-of-freedom rule at 40 clusters or more, a fold-evaluated point at informative unequal sizes, a calibrated cross-fitted `DRTMLE` cluster variance or a redesigned IID control. Moved up from tier 3 | each part's registered study passes | none |
| 5 | Fix-5 heavy inverse weights | `X40-sdr-heavy-ratios`, `mtp-pricing-calibration` (support rows `G39.ltmle.tau5`, `G39.sdr.tau5` read experimental) | the owner's acceptance | the SDR n=2000 thread (weights up to about 85 there) |
| 6 | Fix-6 DR-TMLE one-correct bias | `RM18-one-sided-bias`, `X8-drtmle-one-sided-bias`. The cells fit `reduced_crossfit="pooled"`, the R `drtmle` parity construction, while foldwise is the default since X83 | a planning call first: whether these cells should measure the shipped default. If not, they stay standing records | none |
| 7 | Fix-7 study-design faults | `F1-power-design` (power cell declared at n = 4,000; exact power 0.80 needs 7,460), the `RM18-ordinary-weighted` control law, the `RM18-boundary` `lmtp` SE convention, `X82-short-study-sanity` (200-replication sanity phases), `adaptive-iptw-composite-l3` | each is re-declared in the study's next regeneration. No standalone run | the next regeneration of each study |
| 8 | Fix-8 shipped options with no registered study | X76 parts (a) to (g): `stopping=`, `outcome_by_arm=`, `patience=`, `treatment_adjustment=`, `ratio_trim=`, `markov_order=`, a binding `isotonic=True`. These are the X69 evidence gaps; the fits read experimental today. Moved up from tier 3 | a registered study per part and a support row naming the option | none |

Not scheduled as fix work: owners whose reading finds no defect and whose interval errs wide or
already reads experimental or refused. They close only when their study regenerates for another
reason: `X19-competing-calibration`, `X13-finite-sample`, the three `X26-` owners,
`mtp-point-calibration`, `mtp-pricing-learned-density`, `mtp-longitudinal-limits`,
`X92-paired-conservative`, `X45-finite-sample`, `X39-below-tail-size`, `X16-plugin-variance`,
`RM18-fixed-weights`, `RM18-comparator-density`, `X41-negative-control` (a declared negative
control), `adaptive-iptw-flexible-learner`, `adaptive-iptw-finite-sample` and `X20-bootstrap`.
`F18`, `F19` and `F27` need new theory and stay future investigations. Pending R comparator runs
keep their place in the local queue and never block.

### Compute and threads

Fix rows claim threads and study compute (the local queue and cloud runners) before feature rows,
as the Codex fixes did on 2026-11-10. Runner briefs for fix studies are headed "PRIORITY: fix
study". A feature row starts only when every unblocked fix row has a thread. A defect that a fix
thread finds outside its own cells joins this table at the rank its harm sets.

### Stage 2: features resume

The 2026-11-05 order below resumes after the fix rows, without X54 parts (d), (f), (g) and X76,
which moved into stage 1. The next feature rows are X70 and X6 (tier 2), then tier 3 from X54's
remaining parts.

## Post-0.2.0 priorities (Eric, 2026-11-05)

Eric approved this order on 2026-11-05 03:02Z in the thread "Propose roadmap prioritization
criteria" (proposal doc https://claude.ai/artifact/63NCPTQzkSxDkPoLLLtCvw). It replaces the
"after beta" ordering of the roadmap grid. The development pause of 2026-11-04 is lifted for this
work.

### Criteria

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

### Order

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
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) moved to Fix-4 on 2026-11-11 |
| 9 | 3 | X77 censored price policies | |
| 10 | 3 | X35 efficient known-score ATT and ATC | |
| 11 | 3 | X76 widened with the X69 gaps: `ratio_trim=`, `markov_order=` (X33), a binding isotonic projection (X14) | moved to Fix-8 on 2026-11-11 |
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

### Standing decisions

- HAL is outside the scope of this repo (Eric, 2026-11-05 02:54Z). Neither the EP learner nor
  adaptive TMLE requires it: the EP sieve can be any basis and the adaptive working model can be
  chosen with the shipped lasso. No basis-learner row. X55 (b) needs an external HAL fit.
- arxiv.org is blocked in cloud sessions. First-hand source reads run in a local session and land
  as `P1-sources.md` and `X90-sources.md` in this repo.
- The roadmap gate "P1, R1, and R2 move forward only when they reduce a concrete implementation
  burden of a beta row" is lifted; the cleverly-tmle roadmap edit removes it.
