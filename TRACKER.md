# Tracker

Open work only: what is in flight, the priority order, the open rows, the local study queue, the
next free IDs and recent log lines. Read [README.md](README.md) first. A finished row leaves this
file in the PR that closes it ([guide/process.md](guide/process.md#closing-a-row)); its history is
in [archive/](archive/INDEX.md).

Edit only your own row's lines and add log lines at the end of the log. Row order numbers and IDs
never change.

## Priority

### Fixes first (Eric, 2026-11-11)

After the work in flight finishes, the fix rows take threads and study compute before any feature
row. Runner briefs for fix studies are headed "PRIORITY: fix study". A feature row starts only when
every unblocked fix row has a thread. A defect that a fix thread finds outside its own cells joins
the fix table at the rank its harm sets.

Within the fixes, confirmed defects come first, then intervals that cover below their level on
outputs labelled `supported`, then intervals already labelled experimental, then test-design
faults, then shipped options that no registered study measures. A red cell closes only by its
owner's acceptance in the roadmap's Red-cell owners table. Prefer a correction that improves the
interval users get, with its own registered study, over a rerun at a larger size. The red-cell
rule holds: no margin, law, budget or cell changes to pass a test.

| rank | row | what it covers | closes when | depends on |
| ---: | --- | --- | --- | --- |
| 1b | Fix-9 MTP density-ratio tail weighting | the binned density route of the MTP shift ratio. On a Gaussian dose law (A ~ N(c(W), 1.5²), shift A + 1) the upper quantile bins are wider than the shift, so the ratio reads about 1 where the truth is 5 to 8; the influence curve misses the exact EIF by 0.17 to 0.71 efficiency SDs at n = 2,000 and 0.11 to 0.29 at n = 20,000 (classifier route 0.02), and the two routes' estimates differ by 0.3 to 0.7 SE on the same draws. Shared by the iterated-mean MTP path | a corrected density ratio whose IC gap to the exact EIF falls at the root-n rate on unbounded and truncated dose laws, with its own registered study; X70's untruncated reported row turns gated or is re-read | none; coordinate with X70, which gates its density cells on a truncated dose law meanwhile |
| 1c | Fix-12 Markov window drops the held treatment | a held design with `markov_order=` (labelled experimental, no support row). The window drops the node-1 treatment from later nodes' outcome regressions and censoring mechanisms. With every learner saturated on an exact law whose nuisances read the order-0 window, `SequentialIPW` misses every regimen by 1.1e-2 to 1.3e-2 under treatment-dependent censoring, `SequentialGComputation` misses a rule or a stochastic policy at node 1 by 7e-3 to 3.2e-2, and `LTMLE` and `SDR` miss them by about 1.3e-2; outcome-side double robustness fails at 1.5e-2 to 1.8e-2 without censoring. Found by X70 (b1) implementation review | the held treatment stays in every window, with exact-law witnesses of each estimator and a bit-for-bit check that non-held designs are unchanged | none; coordinate with X70, whose H32 refuses the hazard path's version |
| 3 | Fix-3 Wald intervals in small strata and sparse arms | `strata-boundary-mean`, `X8-logit-small-stratum`, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `composite-high-arm`, `F4-calibration-draws`. Each reads a shortfall in a stratum of about 400 rows or an arm with a small mechanism, shared with the R comparator where one ran | one small-sample interval correction, read first-hand (local research thread), with its own registered study over these cells | Fix-2 for the stratified band cells |
| 5 | Fix-5 heavy inverse weights | `X40-sdr-heavy-ratios`, `mtp-pricing-calibration` (support rows `G39.ltmle.tau5`, `G39.sdr.tau5` read experimental) | the owner's acceptance | none. The X4 finite-sample fix (#617) found a study-design cause, not an SDR correction |
| 6 | Fix-6 DR-TMLE one-correct bias | `RM18-one-sided-bias`, `X8-drtmle-one-sided-bias`. The cells fit `reduced_crossfit="pooled"`, the R `drtmle` parity construction, while foldwise is the default since X83 | a planning call first: whether these cells should measure the shipped default. If not, they stay standing records. Also, found by Fix-6 and owned by Fix-6 (coordinator, 2026-11-12): the default cross-fitted multi-arm and stratified `DRTMLE` read `experimental` while `reduced_crossfit="pooled"` reads `supported`; closes when support rows for both defaults ship with the reading their registered truth and coverage rows earn | none |
| 7 | Fix-7 study-design faults | `F1-power-design` (power cell declared at n = 4,000; exact power 0.80 needs 7,460), the `RM18-ordinary-weighted` control law, the `RM18-boundary` `lmtp` SE convention, `X82-short-study-sanity` (200-replication sanity phases), `adaptive-iptw-composite-l3` | each is re-declared in the study's next regeneration. No standalone run | the next regeneration of each study |

Not scheduled as fix work: owners whose reading finds no defect and whose interval errs wide or
already reads experimental or refused. They close only when their study regenerates for another
reason: `X19-competing-calibration`, `X13-finite-sample`, the three `X26-` owners,
`mtp-point-calibration`, `mtp-pricing-learned-density`, `mtp-longitudinal-limits`,
`X92-paired-conservative`, `X45-finite-sample`, `X39-below-tail-size`, `X16-plugin-variance`,
`RM18-fixed-weights`, `RM18-comparator-density`, `X41-negative-control` (a declared negative
control), `adaptive-iptw-flexible-learner`, `adaptive-iptw-finite-sample` and `X20-bootstrap`.
`F18`, `F19` and `F27` need new theory and stay future investigations.

### Features after the fixes (Eric, 2026-11-05, updated 2026-11-11)

Rows are scored for routine use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics. Reach (0 to 4, counts twice), default path (0 to
2), unlocks (0 to 2), readiness (0 to 2) and cost (0 to 1). A dependency goes first; a wrong
published number jumps the queue; a missing comparator never lowers a score; readiness and cost
order rows within a tier only.

| rank | tier | item | note |
| ---: | ---: | --- | --- |
| 5 | 2 | X91 survival targets across the estimators | parts A to G merged; only the R `lmtp` comparator runs are pending (row 40) |
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | next feature row; published support |
| 7 | 2 | X6 continuous-time survival and competing risks | row 58, what X91 part G (merged #636) left open: the early-time SE finding, one-cause and >2-cause studies, result methods (curve, ratio, RMST), bootstrap, time-varying treatment, `concrete` comparator |
| 8 | 3 | X54 few-cluster intervals | parts (d), (f), (g) delivered by Fix-4 (#632) |
| 9 | 3 | X77 censored price policies | |
| 10 | 3 | X35 efficient known-score ATT and ATC | |
| 12 | 3 | X71 repeated outcomes for the sequential baselines | |
| 13 | 3 | X73 pooled g-formula | |
| 14 | 3 | X11 remaining parts | |
| 15 | 3 | X81, X80, X75 | |
| 16 | 4 | R1 nested Riesz engine | R2 targets follow one by one |
| 17 | 5 | X5 mediation | on R1 where it helps |
| 18 | 5 | X2 replicate-weight designs | |
| 19 | 5 | X7 two-phase sampling | |
| 20 | 6 | on demand: X10, X50 to X53, X55, X57, X60 to X66, X72, X74, X78, X82 remaining parts, X85, X87, X95 | start when a user or a higher row needs one |

Ranks 1 to 4c (P1, X90, X92, X93) and 11 (X76, now Fix-8) are done or moved; the numbers stay so
older references still resolve.

## In flight

| work | thread | state |
| --- | --- | --- |
| band-finite-sample: six-regimen band (PR 1 merged #617) and the library default band flip (PR 2) | "Fix six-regimen simultaneous band coverage" | wave 2 reruns on cloud runners and the local queue; then decide and install the wave, then PR 2 |

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626), F (#618) and G (#636, plans #586) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md` | local queue | the R `lmtp` comparator runs of the part A eliminated-competing-events study; then `close-row X91` |
| 43 | X94 PyTorch learners in the optional extra `cleverly[torch]`: MLP for any nuisance, a discrete-time cause-specific hazard network, the Deep LTMLE joint learner | reserved; Shirakawa et al. read (`X91-sources.md` 8.1) | none | plan |
| 47 | Fix-3 Wald intervals in small strata and sparse arms | plan rev 4 final (`rows/Fix-3/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement and run confirmed). Range-logit Wald for bounded binary means and differences, t at max(nu, 5) for unclustered continuous-outcome targets, two withheld statuses; study `small-sample-wald` with three held-out laws. PR 1 (functions, study modules, declaration, run), PR 2 (default flip, audit, regeneration). Decision E1 (library-wide logit default) with Eric | cloud thread "Fix small-strata Wald intervals" | PR 1 implementation |
| 49 | Fix-5 heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`) | implemented and reviewed on cleverly-tmle `claude/project-thread-rjlmr8`; study `mtp-policy-variance` declared at a1c62db0 after design review; A/B replay of the default path equal on 131 of 132 studies (the other nondeterministic on main, routed) | cloud thread "Fix heavy inverse-weight intervals" | queue item 58, then register and PR |
| 50 | Fix-6 DR-TMLE one-correct bias on the pooled construction | plan rev 2.6 (`rows/Fix-6/plan.md`): pooled cells stay standing records; three gated records of the foldwise default declared and design-reviewed (`design-review.md`, fixes in cleverly-tmle `9ace1a3c`); support rows D12/D13 follow the runs | cloud thread "Fix DR-TMLE single-nuisance bias" | two cloud runners: `runner-brief-A.md` (multi-arm + n1500, about 8.5 CPU-hours) and `runner-brief-B.md` (stratified + ladder, about 63 CPU-hours) |
| 51 | Fix-7 study-design faults | waiting on each study's next regeneration; no standalone run | none | fold into the next regeneration of each study |
| 54 | X70 Hazard targeting beyond a held baseline treatment | part (d) MSM on the hazard walk merged (cleverly-tmle #638, main cad94194; study `hazard-msm`, rows G60). Part (c) baseline MTP declared, run queued locally (`claude/x70-part-c`); part (a) several treatment nodes implemented and reviewed, study `hazard-multinode` in design-review fixes (`claude/x70-part-a`); part (b1) covariates after baseline on held designs implemented and re-reviewed merge-ready, study being declared (`claude/x70-part-b1`); (b2) after (b1) and (a). Plan rev 3.3 `rows/X70/plan.md` | cloud thread "Add hazard targeting beyond held baseline" | implementation and studies
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | claimed; defect found by X70 (`rows/X70/design-review-c.md` finding 1 on plans branch `claude/project-thread-tkiwcw`) | cloud thread "Fix MTP density-ratio tail weighting" | plan |
| 58 | X6 Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | claimed | cloud thread "Add continuous-time survival and competing risks" | plan |
| 59 | Fix-12 Markov window drops the held treatment: on a held design, `markov_order=` drops the node-1 treatment (its arm, rule or policy block) from every later node's outcome regression and censoring mechanism, although each identity node's arm is that treatment | plan rev 1.1 (`rows/Fix-12/plan.md`; plan and implementation reviews adopted); `window_arm_start` keeps the held arm, exact-law witnesses and two half-mutation controls; no study moves | cloud thread "Check Markov-window history drop in LTMLE" | cleverly-tmle #642 green, merge, `close-row Fix-12` |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 54 | band-finite-sample wave 2 / share L | `band-wave2/run-commit` (91a56e7b) | `band-finite-sample-wave2-runner-brief.md` on plans branch `claude/project-thread-obrtl5` | in the brief | `band-finite-sample-wave2-declaration.md` | running on the local thread |
| 58 | Fix-5 / `mtp-policy-variance` (PRIORITY: fix study) | `claude/project-thread-rjlmr8` @ `a1c62db0` | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py --output "$HOME/study-runs/mtp-policy-variance-<UTC stamp>" --jobs 16`, after the smoke of `rows/Fix-5/runner-brief.md` | 57 CPU-h measured, 72 with margin; about 4.5 h wall at 16 jobs; stop at 9 h | module docstring of `tests/studies/canonical_mtp_policy_variance.py` (red-cell reading) | `queued`; runs before row 55 (fix studies first) |

## IDs

Next free: **X99**, **F42**, **Fix-13**, queue **59**, row order **60**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews, all findings adopted). Sources `X91-sources.md` (#493).
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE).
- 2026-11-11 12:36: X91 part F merged as cleverly-tmle #618 (main f22208d8).
- 2026-11-13 18:04: X91 part G merged as cleverly-tmle #636 (d4da13c0; main CI green at d25c4631). Row 40 stays open for the R `lmtp` comparator runs of part A.
- 2026-11-11: plans repo reorganized (thread "Reorganize plans repo and roadmap"): `README.md` and `guide/` replace HANDOFF, AGENT-BRIEF, STEP-PROMPTS and PRIORITIES; finished rows moved to `archive/`.
- 2026-11-12 16:0x: X91 part D stall fix merged as cleverly-tmle #626 (main 621294cf): iterative TMLE and full-Jacobian fallbacks, `cell_separated`; declared `separable-effects` rerun at 31f57eb (99.28% of cross-fitted fits converge); three near-tol `newton_stalled` fits investigated and recorded (Eric). Plans `X91-D-stall-*.md` (#543, #545, #552, #553).
- 2026-11-12 17:2x: X98 reserved (cloud guuuq5): roadmap item "Score assessment compositions" in cleverly-tmle #628, the roadmap id the X97 score-assessment refusals name (main CI fix after #627). Roadmap only, no row.
- 2026-11-12 20:10: Fix-3 claimed by cloud thread "Fix small-strata Wald intervals"; one joint reading request (Fix-2 and Fix-3) sent to the local research thread; `strata__simultaneous_band` stays with the band thread (Fix-2).
- 2026-11-12 20:1x: Fix-5 claimed by cloud thread "Fix heavy inverse-weight intervals" (rjlmr8); planning.
- 2026-11-12 23:30: Fix-3 plan rev 4 final after three review rounds (study design review included); F41 reserved for intervals for a constant arm cell or an estimate on its bound (Fix-3 plan 8.1).
- 2026-11-12 23:14: Fix-5 plan rev 3.1 after three reviews (`rows/Fix-5/`): diagnosis is SE dispersion coupled with error below the tail size, not an estimator defect; fix is a `policy_weighted` variance option; sources `rows/Fix-5/sources.md` (#566).
- 2026-11-13 05:4x: X70 claimed by cloud thread "Add hazard targeting beyond held baseline" (tkiwcw); planning; first-hand reading of Stitelman et al. (2012) and Rytgaard et al. (2022) requested from the local research thread.
- 2026-11-13 15:0x: Fix-9 opened (Eric's OK 14:54Z, via the coordinator) and claimed by cloud thread "Fix MTP density-ratio tail weighting" (3rxpsh): MTP density-ratio tail weighting found by X70 design review (c), finding 1. Ranked 1b, a confirmed defect ahead of the interval rows.
- 2026-11-13 17:2x: Fix-5 study `mtp-policy-variance` declared at cleverly-tmle a1c62db0 (design review rows/Fix-5/design-review.md, fixes applied); queue item 58 filed ahead of row 55 (fix first); about 72 CPU-h with margin.
- 2026-11-13 20:2x: X6 claimed by cloud thread "Add continuous-time survival and competing risks" (jceyf4) after X91 part G (#636); roadmap X6 parts (a) to (f) remain; planning.
- 2026-11-13 20:5x: X70 part (d) merged (cleverly-tmle #638, main cad94194). Parts (c), (a), (b1) on their own branches; (b) split into (b1)/(b2) after plan review 3 (Eric chose to build (b)).
- 2026-11-13 20:5x: Fix-12 opened by the coordinator from X70 (b1) implementation review (`rows/X70/impl-review-b1.md` Re-review, plans 8b61775) and claimed by cloud thread "Check Markov-window history drop in LTMLE" (mcn8p3). Exact-law probes confirm the bias; ranked 1c, a confirmed defect.
- 2026-11-13 21:57: Fix-12 merged as cleverly-tmle #642 (main 742e0762): `window_arm_start` keeps the held treatment in every Markov window; exact-law witnesses for LTMLE, SDR, SequentialGComputation and SequentialIPW; no study moves.
