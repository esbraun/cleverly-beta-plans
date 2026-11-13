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
| 1c | Fix-10 hazard step search reports false nonconvergence | `step_bound=` fits of the hazard walk (and the point fit if it shares the fault) report `converged=False` at the default `tol` while the estimate is right | no `step_bound=` walk stalls above the round-off floor; one-cause fits on the diagnosis law converge within the default `max_iter`; several-cause fits converge with a `max_iter` set from the measured rate (`GridLaw(causes=2)`: 24 to 101 iterations); nonzero witnesses pin the slope and the step | none. Coordinate shared hazard files with X70 and X91 |
| 1d | Fix-11 seeded Super Learner candidates | `SuperLearner(random_state=s)` leaves a library candidate with `random_state=None` on numpy's global RNG, so a seeded fit is not a function of its data and seed. `adaptive-tmle-selective` (SAGA lasso candidate) differs on all 40 rows between two runs at one commit (median 2e-5, max 0.007 in the estimate); its committed artifacts cannot be replayed | a seeded ensemble and a seeded estimator are bit-identical under any global RNG state, with a deliberate-mutation witness; the A/B replay of every study shows only the intended change; the study's artifacts are regenerated or the owner keeps them by decision | none |
| 2 | Fix-2 simultaneous bands below 0.95 | the other five `band-finite-sample` cells: `all_reported` of `canonical-ltmle-survival`; `categorical_ltmle`, `categorical_ltmle_crossfit` and `cde_z0` of `default-simultaneous-bands`; `clustered_regimens` of `clustered-cross-fitted-ltmle` | the owner's acceptance: a small-sample band correction with its own registered study, or re-declared cells, passes | the six-regimen thread. If it finds a defect or ships a correction, apply it here first |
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
| 5 | 2 | X91 survival targets across the estimators | in flight (row 40) |
| 6 | 2 | X70 hazard targeting beyond a held baseline treatment | next feature row; published support |
| 7 | 2 | X6 continuous-time survival and competing risks | `concrete` comparator runs local; RMST and bootstrap deferred here from X91 part G |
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
| X91 part G: continuous-time survival TMLE | "Plan survival estimands row" | implementation reviewed; local pilot queued; two decision cards open with Eric |

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 40 | X91 survival targets on as many shipped estimators as possible | parts A (#580), B (#597), C (#586), D (#585, stall fix #626) and F (#618) merged; E refused (no EIF in any source); AdaptiveIPTW survival and SNFTM dropped (Eric 2026-11-07). Plan rev 2.3: `X91-plan.md` | cloud thread "Plan survival estimands row" | part G study pilot |
| 43 | X94 PyTorch learners in the optional extra `cleverly[torch]`: MLP for any nuisance, a discrete-time cause-specific hazard network, the Deep LTMLE joint learner | reserved; Shirakawa et al. read (`X91-sources.md` 8.1) | none | plan, alongside X91 part G |
| 46 | Fix-2 the other five `band-finite-sample` cells | claimed; diagnosis and plan rev 3.1 (`rows/Fix-2/diagnosis.md`, `rows/Fix-2/plan.md`), reconciled with Fix-3's plan rev 2 (shared `kish_count` and cap at 5; a constant-cell estimate refuses the band as `constant_arm_cell`; held-out strata cell at n = 1,000 declared at risk). After Wave 2 three cells remain: `categorical_ltmle`, `cde_z0` (`default-simultaneous-bands`) and `strata` (`canonical-stratified-tmle`, shared with Fix-3). Route: opt-in per-coordinate t reference on the band (`band_reference="t"`, df = Kish count, floor 5) with its own study `band-t-reference`; decisions D1 to D7 for Eric | cloud thread "Fix six-regimen simultaneous band coverage" | plan review of rev 3.1 |
| 47 | Fix-3 Wald intervals in small strata and sparse arms | plan rev 4 final (`rows/Fix-3/plan.md`; reviews `plan-review.md`, `-2`, `-3`, implement and run confirmed). Range-logit Wald for bounded binary means and differences, t at max(nu, 5) for unclustered continuous-outcome targets, two withheld statuses; study `small-sample-wald` with three held-out laws. PR 1 (functions, study modules, declaration, run), PR 2 (default flip, audit, regeneration). Decision E1 (library-wide logit default) with Eric | cloud thread "Fix small-strata Wald intervals" | PR 1 implementation |
| 49 | Fix-5 heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`) | implemented and reviewed on cleverly-tmle `claude/project-thread-rjlmr8`; study `mtp-policy-variance` declared at a1c62db0 after design review; A/B replay of the default path equal on 131 of 132 studies (the other nondeterministic on main, routed) | cloud thread "Fix heavy inverse-weight intervals" | queue item 58, then register and PR |
| 50 | Fix-6 DR-TMLE one-correct bias on the pooled construction | plan rev 2.6 (`rows/Fix-6/plan.md`): pooled cells stay standing records; three gated records of the foldwise default declared and design-reviewed (`design-review.md`, fixes in cleverly-tmle `9ace1a3c`); support rows D12/D13 follow the runs | cloud thread "Fix DR-TMLE single-nuisance bias" | two cloud runners: `runner-brief-A.md` (multi-arm + n1500, about 8.5 CPU-hours) and `runner-brief-B.md` (stratified + ladder, about 63 CPU-hours) |
| 51 | Fix-7 study-design faults | waiting on each study's next regeneration; no standalone run | none | fold into the next regeneration of each study |
| 54 | X70 Hazard targeting beyond a held baseline treatment | claimed; reading of Stitelman, De Gruttola and van der Laan (2012) and Rytgaard, Gerds and van der Laan (2022) sent to the local research thread for parts (a) and (b) | cloud thread "Add hazard targeting beyond held baseline" | plan |
| 55 | Fix-9 MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | claimed; defect found by X70 (`rows/X70/design-review-c.md` finding 1 on plans branch `claude/project-thread-tkiwcw`) | cloud thread "Fix MTP density-ratio tail weighting" | plan |
| 58 | Fix-5 / `mtp-policy-variance` (PRIORITY: fix study) | `claude/project-thread-rjlmr8` @ `a1c62db0` | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py --output "$HOME/study-runs/mtp-policy-variance-<UTC stamp>" --jobs 16`, after the smoke of `rows/Fix-5/runner-brief.md` | 57 CPU-h measured, 72 with margin; about 4.5 h wall at 16 jobs; stop at 9 h | module docstring of `tests/studies/canonical_mtp_policy_variance.py` (red-cell reading) | `queued`; runs before row 55 (fix studies first) |
| 56 | Fix-10 Hazard step search reports false nonconvergence | diagnosis (`rows/Fix-10/diagnosis.md`) and plan rev 2.1 (`rows/Fix-10/plan.md`; review `plan-review.md`, amend then implement, all findings adopted): the step length becomes the root of the exact slope of the loss along the direction (brentq), at the point fit and the hazard walk; `walk_loss` split into helpers so X70 part (c) swaps its node weights. X70's 3.3e-5 two-cause case is slow real convergence cut by `max_iter=20`, not a stall. `option-stopping-point` gets a complete regeneration (its step-bound cell moves by about 1e-8) | cloud thread "Fix hazard step-search false nonconvergence" | re-review of rev 2.1, then implementation |
| 57 | Fix-11 Seeded Super Learner candidates: `adaptive-tmle-selective` does not replay run to run | cause: an unseeded SAGA lasso candidate inside a seeded `SuperLearner` reads numpy's global RNG. Plan rev 2 (`rows/Fix-11/plan.md`; reviews `plan-review.md`, `impl-review.md`, all findings fixed): every `random_state` left `None` takes the fit's seed (`seed_unset`), in `SuperLearner`, `resolve_learner` and the direct-fit sites; the longitudinal replay audit follows. Eric 2026-11-13: no regeneration, run 2 stays with a README note. cleverly-tmle #639 open | cloud thread "Fix nondeterministic adaptive-TMLE study" | A/B replay of the other studies, green CI, merge |

## Study queue

Local queue items for the "Run the local Study queue" thread ([guide/studies.md](guide/studies.md#the-local-study-queue)).
A finished item leaves this table in the PR that registers its result.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 54 | band-finite-sample wave 2 / share L | `band-wave2/run-commit` (91a56e7b) | `band-finite-sample-wave2-runner-brief.md` on plans branch `claude/project-thread-obrtl5` | in the brief | `band-finite-sample-wave2-declaration.md` | running on the local thread |
| 55 | X91 G / continuous-survival pilot (`--jobs 8`, about 7.5 h) | X91 thread branch | in the X91 thread's brief | 7.5 h × 8 cores | `X91-G-design.md` | queued after row 54 |

## IDs

Next free: **X99**, **F42**, **Fix-12**, queue **59**, row order **58**. Take the next one and bump
this line in the same plans PR.

## Log

Newest last. One dated line per event of an open row; lines of closed rows move to the archive.

- 2026-11-07 04:30: X91 claimed by cloud 9h4v0k; plan rev 2.1 merged via plans PR (two Opus medium reviews, all findings adopted). Sources `X91-sources.md` (#493).
- 2026-11-07 05:0x: ID reservation (cloud 9h4v0k): X94 (PyTorch learners, optional extra `cleverly[torch]`). X91 plan rev 2.2 adds part G (continuous-time survival and competing-risks TMLE).
- 2026-11-11 12:36: X91 part F merged as cleverly-tmle #618 (main f22208d8).
- 2026-11-11: plans repo reorganized (thread "Reorganize plans repo and roadmap"): `README.md` and `guide/` replace HANDOFF, AGENT-BRIEF, STEP-PROMPTS and PRIORITIES; finished rows moved to `archive/`.
- 2026-11-12 16:0x: X91 part D stall fix merged as cleverly-tmle #626 (main 621294cf): iterative TMLE and full-Jacobian fallbacks, `cell_separated`; declared `separable-effects` rerun at 31f57eb (99.28% of cross-fitted fits converge); three near-tol `newton_stalled` fits investigated and recorded (Eric). Plans `X91-D-stall-*.md` (#543, #545, #552, #553).
- 2026-11-12 17:2x: X98 reserved (cloud guuuq5): roadmap item "Score assessment compositions" in cleverly-tmle #628, the roadmap id the X97 score-assessment refusals name (main CI fix after #627). Roadmap only, no row.
- 2026-11-12 20:10: Fix-3 claimed by cloud thread "Fix small-strata Wald intervals"; one joint reading request (Fix-2 and Fix-3) sent to the local research thread; `strata__simultaneous_band` stays with the band thread (Fix-2).
- 2026-11-12 20:1x: Fix-5 claimed by cloud thread "Fix heavy inverse-weight intervals" (rjlmr8); planning.
- 2026-11-12 21:47: Fix-2 claimed by the band thread ("Fix six-regimen simultaneous band coverage"); diagnosis of the three remaining red band cells (all 7,200 replicates refitted; no defect) and plan rev 1 written (`rows/Fix-2/`), plan review next.
- 2026-11-12 22:08: Fix-2 plan rev 2: review findings addressed; reconciled with Fix-3's plan (one function, two rules; withheld estimates stay in the band or refuse it); `rows/Fix-2/sources.md` applied (common-df arm added as a diagnostic). Plan review of rev 2 next.
- 2026-11-12 22:34: Fix-2 plan rev 3: rev 2 re-review addressed (3 majors, 13 minors); reconciled with Fix-3 plan rev 2 (no df withholding; constant-cell estimates refuse the band); held-out strata cell kept at n = 1,000, declared at risk (planning 0.9345, pass probability 0.70 at R = 4,000). Plan review of rev 3 next.
- 2026-11-12 22:45: Fix-2 plan rev 3.1: rev 3 re-review addressed (2 majors, 4 minors); Fix-3's status split adopted (band refuses only on `constant_arm_cell_plugin`; `out_of_range_plugin` keeps today's band); declared R 5,200 with control clauses in the sizing; held-out cell a reporting row.
- 2026-11-12 23:30: Fix-3 plan rev 4 final after three review rounds (study design review included); F41 reserved for intervals for a constant arm cell or an estimate on its bound (Fix-3 plan 8.1).
- 2026-11-12 23:14: Fix-5 plan rev 3.1 after three reviews (`rows/Fix-5/`): diagnosis is SE dispersion coupled with error below the tail size, not an estimator defect; fix is a `policy_weighted` variance option; sources `rows/Fix-5/sources.md` (#566).
- 2026-11-13 05:4x: X70 claimed by cloud thread "Add hazard targeting beyond held baseline" (tkiwcw); planning; first-hand reading of Stitelman et al. (2012) and Rytgaard et al. (2022) requested from the local research thread.
- 2026-11-13 15:0x: Fix-9 opened (Eric's OK 14:54Z, via the coordinator) and claimed by cloud thread "Fix MTP density-ratio tail weighting" (3rxpsh): MTP density-ratio tail weighting found by X70 design review (c), finding 1. Ranked 1b, a confirmed defect ahead of the interval rows.
- 2026-11-13 15:2x: Fix-10 opened (Eric approved fix rows 14:54Z, via the coordinator) and claimed by cloud thread "Fix hazard step-search false nonconvergence" (sln0rg): the `step_bound=` search floor near 1.5e-8 leaves hazard fits `converged=False` at `tol=1e-10` (X70 plan rev 2.5). Ranked 1c: a wrong convergence report, not a wrong estimate.
- 2026-11-13 16:0x: Fix-10 plan rev 2.1 after one review (1 blocker, 3 majors, all adopted); definition of done reworded (several-cause walks converge linearly and need a larger `max_iter`); X70's 3.3e-5 case read as slow convergence, not a stall.
- 2026-11-13 17:2x: Fix-5 study `mtp-policy-variance` declared at cleverly-tmle a1c62db0 (design review rows/Fix-5/design-review.md, fixes applied); queue item 58 filed ahead of row 55 (fix first); about 72 CPU-h with margin.
- 2026-11-13 17:2x: Fix-11 opened (coordinator, from the Fix-5 thread's A/B replay) and claimed by cloud thread "Fix nondeterministic adaptive-TMLE study" (1tqhtc): `adaptive-tmle-selective` does not replay run to run; cause is an unseeded SAGA lasso candidate inside a seeded `SuperLearner`. Ranked 1d: a confirmed reproducibility defect, no wrong estimate.
