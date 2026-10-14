# X39 plan: longitudinal evidence over three to five decisions (rev 3.1)

Row: roadmap B1, `docs/roadmap.md:652-670` at cleverly-tmle `bb7a0ce`. Owner: cloud session qy2g99,
branch `claude/project-thread-qy2g99` in both repos. Rev 1 written 2026-10-14; rev 2 written
2026-10-14 against `X39-plan-review.md` (plans `980376a`); rev 3 written 2026-10-14 against
`X39-plan-review-rev2.md` (plans `bf5be99`); rev 3.1 written 2026-10-14 on the user's
decisions for Q12, Q13 and review finding 2. Every code anchor is at `bb7a0ce` unless a line says
otherwise. Rev 1 is kept byte for byte at `_x39/X39-plan-rev1.md`, rev 2 at `_x39/X39-plan-rev2.md`, rev 3
at `_x39/X39-plan-rev3.md`.

The row is evidence. It registers three studies over 3, 4 and 5 decision nodes, for `LTMLE` and
`SDR`, with censoring and support loss that grows over time. It changes `src/` only where a study
or a witness exposes a defect (section 3.1 found none by probe). A defect found later is fixed in
this row, and the affected study is regenerated in the same PR. It changes one piece of shared
harness: a per-scenario n in the primary driver (Q10(a), section 5.4).

## Review remediation (rev 3)

Every rev-3 number comes from a script in `_x39/rev3/` run in this session with
`/home/claude/cleverly-tmle/.venv/bin/python` (commands in section 9). The exact-law scripts fit the
weighted exact frame, whose output is a limit, not a reading. The one sample fit is `perplan.py`,
an identity check at n = 4,000 whose output is a difference of 0.0; no script reads a gated
statistic from a sample. The rule for every choice below: the best option on statistical merits.
No law is weakened, no margin moves, no control is re-floored, and no replicate count is bought.
Study time and rerun cost decide nothing.

| finding | change | section |
| --- | --- | --- |
| B1 G-P is an RMS that dilutes one broken replicate by $\sqrt R$ | G-P is now a per-replicate gate: $\max_r \lvert \texttt{cleverly}_r - \texttt{ltmle}_r\rvert \le \tau_{GP} = \max(0.01\,\mathrm{RMS}_{\mathrm{design}}(\mathrm{move}),\ \texttt{PARITY\_FLOOR})$, with `PARITY_FLOOR = 1e-6` declared absolute (five times the largest shipped two-node difference, 2e-7). The tolerance is fixed by the design test before the run, so the run cannot move it. G1 takes the same max form with $\tau = 10^{-6}$. The RMS is published as a summary only. One replicate at $d > \tau_{GP}$ fails the gate, whatever R is | 5.4 |
| M2 one law per arm count gated all three-level evidence on a near-randomized law | the law is assigned per quantity. Every gated quantity (calibration, primary truth row, and now every bias-family quantity) runs on the realistic law $L_R = (1, 0.1, 3.5)$ when it meets the exact-law criterion there at $n \le N_{\max}$. Only the quantities that cannot meet it run on the milder law $L_M$ (the rev-2 declared law of the arm count). The assignment is tabled per cell. 11 of 15 three-level gated calibration quantities and all 16 binary ones now sit on $L_R$. Regimes become (study, law, K, folds, n). Primary scenarios split by law: a `_mild` companion carries only the plans whose rows fail on $L_R$ | 5.1, 5.2, 5.4 |
| M3 the bias-family controls cannot reach their 3 SD floor | the 3 SD floor stays. The both-wrong misspecification is now chosen by a declared rule before any pilot: the first candidate of an ordered list whose exact displacement on the weighted frame is at least 3 SD of its own limit curve at the cell n. Computed: binary (S1) picks C2, a W-blind mechanism with the declared GLM, at 4.23 SD; three levels (S2) pick C4, a W-blind treatment mechanism with retention set to 1 and a W-blind GLM, at 3.20 SD. The rev-2 pair reads 1.43 and 0.10 SD on the same law. The S3 controls take the same rule in the design test | 5.3 |
| M4 the $c_t \equiv 1$ witnesses cannot see their shift | the witnesses move to a censoring-witness law: $L_R$ with the censoring covariate terms scaled by $\gamma_C = 4$. They read the static top plan with the declared GLM and the known mechanism, on the exact frame with `g_bounds=(1e-12, 1)`. The exact shift is $8.4\times10^{-3}$ to $2.0\times10^{-2}$ at every node, for both arm counts and K = 3 and 5. That is 8.4 to 20 times the unchanged $10^{-3}$ floor. Every exact witness declares `n_folds=1` | 4.2 |
| M5 the per-arm sizing branch fires in 80 percent of homogeneous regimes and cannot reach 0.95 | replaced by two floors. F1 is the brief's floor with no pilot: with every true SE ratio at 1, each cell passes with probability at least 0.90 and the family with at least 0.95. F2 is a study-level random-effects posterior with REML $\tau^2$ and normal-normal shrinkage, from a pilot of 3,200 replicates per arm; its family predictive pass probability must be at least 0.95. Under homogeneous arms, 200 simulated pilots per family size give P(stop) = 0.000. The chosen R has a 99th percentile of 5,604 to 6,004, and the true family pass at the chosen R is at least 0.975. A 400-replicate pilot would stop up to 25 percent of homogeneous studies (20 pilots per size), so it is not used | 5.3 |
| M6 the one-frame sample archive needs 76 to 550 GB | samples are no longer archived. The R input is written per chunk of ten replicates in replicate order, read by `study_stream`, and deleted after R writes that chunk's rows. Each replicate archives a summary: seed, n, the sha256 of its R input, and its support diagnostics. A declared raw subsample keeps the eight G-P smoke replicates of each scenario. Measured R input at n = 64,000, K = 5, m = 3, 146 columns: 4.3 MB gzip and 75 MB in memory per replicate. The archive is about 1 KB per replicate (6 to 11 MB per study), the subsample at most 310 MB, and one chunk 43 MB on disk and 0.75 GB in memory | 5.4 |
| M7 `OracleRegression` skips the regression path | replaced by `OracleOffsetGLM`, a test-side learner that goes through `_fit_node_regression` like any learner. It fits a quasibinomial GLM with main terms and offset $\mathrm{logit}\,\bar Q^A_{0,t}$ on the node's own pseudo-outcome rows (a least-squares fit with offset $\bar Q^A_{0,t}$ on the SDR transform). Its coefficients converge to zero. A defect in rows, followers or pseudo-outcome biases the fit. The offset depends on the plan, so each correct-outcome arm fits one plan per call. `perplan.log` shows that a one-plan call reproduces the joint call's estimate and curve for every plan (difference 0.0) | 3.3, 4.1, 4.2, 5.2 |
| new: covariance witness | the rev-2 requirement "corr at least 0.5" becomes "inflation at least 1.3", the statistic the `inflated_se_control` reads; on $L_R$ the K = 4, m = 3 pair reads corr 0.497 with inflation 1.374. Flagged to the user as Q13 | 4.2, 8 |
| m1 scanned set is not the declared set | $\mathcal Q$ is every quantity any gated cell or truth row reads, over every plan of every scenario. The MSM scenario's estimand list is the two coefficients only; the six per-plan means are inputs and publish no rows (`dur1` needs 154,599 on $L_R$ and 78,112 on $L_M$) | 5.1, 5.4 |
| m2 primary rows not at the criterion n | Q10(a) is adopted: each scenario runs at its own criterion n | 5.4, 7 |
| m3 $N_{\max}$ rationale miscited | $N_{\max} = 64{,}000$ is a cost bound. The X19 kill came from the `ipsi` bootstrap matrix, not from `lmtp`. `lmtp` memory comes from G0 | 5.1 |
| m4 9996b04 image does not build | the Dockerfile installs `origami` and `collapse` pinned by archive sha256. It asserts `packageVersion('lmtp') == '1.5.5'` and writes every installed package version into the image. The NAMESPACE diff joins the audit table. "Image fails to build" is a fallback trigger | 3.4, 5.5 |
| m5 inner-fold saving already counted | the shipped adapters already run `.learners_outcome_folds = 2`, and the new adapters keep it. The "inner folds 5" label and the "a third" saving are gone. Per-replicate `cf_density_ratios` time is measured in step 6 | 3.4, 5.6 |
| m6 RM39b2 rev 3 | cited. `FAILURE_BOUND = 0.01`, confirmed by the owner on 2026-10-14 (`RM39b2-plan-rev3.md:246`, `:394`). Each property module declares a clause tree for every verdict family it uses (rev 3 sections 2 and 5). `support_loss`, `learned_mechanism` and the realistic reporting rows have no verdict (rev 3 section 5.3) | 3.3, 5.6, 7 |
| m7 tripwire reads the wrong statistic | two-sided, and it reads coverage too. The pages word weak support from measured coverage. Predictions quote bootstrap MC SDs | 5.2, 6 |
| m8 margins rows not sized | each margins row's pass probability over its four legs comes from the step-6 paired SDs, as X30 does. The family floor is 0.95 per study, on the ladder {1,200, 2,000, 3,000} | 5.3 |
| m9 MSM gcomp calls carry no claim | removed. Each MSM plan takes one R call | 3.4, 5.4 |
| m10 sections 4.1 and 5.2 disagree | resolved by M7: every correct-outcome arm uses `OracleOffsetGLM` at every K. Saturated cell means stay on the exact frame only | 4.1 |
| nit 2.1 versus 2.22 | the noise-control condition reads $\sigma_\infty < 2.22\,\sigma_{\mathrm{eff}}$ | 5.3 |
| Q10 | (a), per-scenario n | 5.4, 7, 8 |
| Q11 | property phase in the cloud with RM39b2's per-replicate checkpoints, resumed about 36 times; RM39b2 rev 3 is a hard dependency | 5.6, 7, 8 |
| $N_{\max}$ | kept at 64,000, with the corrected rationale | 5.1 |
| **rev 3.1** | **the user's decisions on Q12, Q13 and finding 2, under the same rule. $L_M$ in the rows above is the rev-3 milder law: (1, 0.05, 3.5) for m = 2, (0.25, 0, 3.5) for m = 3** | |
| Q12, $N_{\max}$ | raised to 128,000. Newly on $L_R$: the binary `always` mean, K = 4 `switch` and `switch_vs_low`, K = 5 `respond` and `mixlast` and `mix_vs_mixlast`. All 16 binary and 13 of 15 three-level gated calibration quantities run on $L_R$ | 5.1, 8 |
| finding 2, fallback law | each quantity that still fails on $L_R$ at 128,000 runs on the most support-depleted grid law that admits it (nine quantities, seven laws), not on one common milder law. Primary scenarios gain one companion per fallback law. The near-randomized (0.25, 0, 3.5) keeps only the K = 5 `high` mean and the m = 3 band | 5.1, 5.2, 5.4 |
| cell n | each gated cell runs at its own $n_\kappa$ on its law, rounded up to 4,000, not at its group's largest; each scenario at the largest over its gated rows. The `coin_vs_coinlast` power cell rises to 48,000 by the existing power rule. The both-wrong picks hold: C2 3.45 SD at 40,000 (m = 2), C4 3.20 SD at 48,000 (m = 3) | 5.1, 5.2, 5.3 |
| feasibility at 128,000 | Python: about 150 MB per replicate frame and 1.3 GB per fit set; chunks of five replicates above 64,000. R: peak unmeasured here (no Docker). The `*_k5_crossfit` scenarios at 116,000 and the scenarios at 120,000 to 128,000 are at risk on the 16.6 GB VM. G0 sets the worker count; a scenario whose one replicate exceeds 15 GB stops and reports, and n never falls | 5.1, 5.4 |
| Q13 | inflation at least 1.3 is the declared criterion; corr at least 0.5 was a rev-2 design proxy. Inflation is the SE ratio the control reads | 4.2, 8 |
| budgets | R units 84.8 / 733.1 / 728.9; local about 2,740 to 3,880 CPU-h; cloud about 415 CPU-h, about 52 resumes | 5.6, 8 |

## Review remediation (rev 2), kept for the record

Every number below comes from a script in `_x39/` run in this session with
`/home/claude/cleverly-tmle/.venv/bin/python`; the commands are in section 9.

| finding | what changed | where |
| --- | --- | --- |
| B1 MSM pairs two estimands | `ltmleMSM` fits a weighted quasibinomial projection (`ltmle` 1.3-0 `R/ltmle.R:1018`, `FitPooledMSM`, `family=quasibinomial()`, `weights=weight.vec`; Petersen et al. 2014, Section 2.3, pages 153-154, and Section 3.4, page 159), not `cleverly`'s identity-link least-squares projection. `ltmleMSM` is gone. The R side is the shipped fixed projection of six per-plan R `ltmle` fits with their joint influence curves (`tests/canonical/ltmle_msm/run_study.R` pattern), identity link, unit weights. The pair is labelled "different estimator of a shared target" (pooled MSM fluctuation against projected per-plan TMLEs), read under margins only, and excluded from G-P | 1.1, 3.4, 5.4 |
| B2 calibration n chosen from the gated statistic | n and the law now come from an exact-law criterion declared before any pilot: $\sqrt{(\kappa-1)/n} \le 0.25$ for every gated or primary quantity, with $\kappa$ the exact influence-curve kurtosis, plus an exact support check. No SE-ratio pilot reading can move n or the law. The realistic three-level law cannot reach that regime at any n a container holds (static `high` at K = 5 needs 4.2 million rows). Gated cells therefore use, per arm count, the most support-depleted law on a declared grid that meets the criterion at n at most 64,000; the realistic three-level law becomes a reporting family read against an exact-law prediction. The oracle-curve check shows what the criterion buys: an ideal linear estimator reads an SE ratio of 0.989 at the criterion n and 0.43 on the realistic law at n = 4,000, where the rev-1 pilot read 0.468 | 5.1, 5.2, 5.3, 5.6, Q5 |
| M3 `9996b04` breaks the `lmtp_tmle` adapters | decided now: pin `9996b04` with two new 9996b04-specific adapters that never read `fits`, guard its new `data.table` structure, and publish R's `initial_estimate` as missing with a declared reason. No X39 gate reads R's initial. G0 tests this design. The `rbind_depth` concern is struck | 3.2, 3.4, 5.5, Q2 |
| M4 positives and primary rows not sized | every positive (bias, primary truth row, band, overfitting, power, ladder rung) has a closed-form pass probability as a function of its true bias or coverage and R (`sizing2.py`), and the design test evaluates it from a pilot on the declared law at the declared n against a declared floor. The 0.99 sentence is corrected (a 0.15 SD bias passes with 0.72 at R = 1,000). Primary rows run at the criterion n | 5.3, 5.4 |
| M5 mechanism mutations blind with saturated learners | every mechanism-side mutation runs with the misspecified GLM and the known mechanism, where the unmutated exact-law estimate equals the truth with a nonzero update. Each asserts the estimate moves above its floor and the curve departs from the longhand curve at the fit's own regressions. The design test records each exact shift | 4.2 |
| M6 checkpoints not on main | RM39b2 (TRACKER row 0, IN PROGRESS) is a hard dependency of the property modules (step 4b), the declaration (7) and the cloud property phase (8) | 3.3, 7 |
| M7 support criterion and `g_bounds` | the criterion is an exact minimum over the followed support. Every gated, primary and bias cell uses `g_bounds=(1e-8, 1)` on both sides, and the design test asserts that no followed path's cumulative probability is below 100 times that bound, so the binding share is exactly zero. Per-cell bounds are tabled. Pilot readings are labelled non-declared-law readings | 5.1, 5.6 |
| M8 pooled unlike cells | the sizing pilot draws one independent replicate stream per gated arm, pools only arms of one regime (study, arm count, K, folds, n), and uses the per-arm predictive form when $\tau_{80} > 0$. R = 6,000 is no longer quoted as derived for K = 5; provisional R is 10,000 to 12,000 | 5.3 |
| M9 locators | rev 2 cites the first-hand source checks of `X39-sources.md` (papers read on the user's machine). Node-wise robustness: Rotnitzky, Robins & Babino (2017), Section 4.7.1, Lemma 2(i), Equation (34), pages 33-35, and Luedtke et al. (2017), Section 2, Definition 2, and Section 4, Theorem 2. The LTMLE published form is Díaz et al. Lemma 2 (v4 page 22, "$\tau+1$ multiply robust", one switch point). van der Laan & Gruber Theorem 2 (page 13) is cited only as global double robustness. Interval rates: Díaz et al. Theorem 3 (v4 page 22) and Theorem 4 (page 25, with $\check m^\dagger_t$ defined on page 24); Luedtke et al. Remark 8 (pages 18-19). The remainder display uses $\tilde Q^A_t$ and is marked a derivation. No "to verify" marker remains | 2.1, 2.3, 2.5, Q1 |
| m10 `mix` not explained by heavy weights | step 3 depends on step 2. The design test publishes, per gated arm, SD against $\sigma_\infty$ and mean SE against $\sigma_\infty$ | 5.3, 7 |
| m11 G-P floor and scope | G-P reads RMS(diff) $\le \max(0.01\,\mathrm{RMS(move)}, 10^{-6})$, only for estimands whose design-test move exceeds $10^{-4}$; the design test lists the excluded ones | 5.4 |
| m12 noise control direction, power SD | corrected: the noise-control ratio is $(1+\sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2} \ge 1/\sqrt2$ and rises with inefficiency. Both it and power use the exact $\sigma_\infty$ of the declared GLM | 5.3 |
| m13 empty cells | confirmed and worse than stated: at K = 5 a saturated cell-mean regression meets an empty cell with probability near 1 at every n up to 64,000 (`emptycells.log`). The "correct outcome" arms at K = 4 and 5 use a declared oracle-regression learner; K = 3 keeps saturated cell means at n = 8,000, where the bound is 0.003 | 4.1, 5.2 |
| m14 probe law misnamed | corrected: `fitprobe.log` used `law.draw` defaults $(s, c_0) = (0.35, 3.0)$ | 3.1 |
| m15 categorical SDR only at K = 5 | S3 calibrates both arm counts at K = 3, 4 and 5 | 5.2, 5.3 |
| m16 leakage and covariance contrast | `crossfit_overfitting` runs on `policy_vs_ref`. The covariance control moves to the stochastic pair `policy_vs_policylast`, because the exact law shows the rev-1 pair carries no covariance: corr(`switch`, `always`) is 0.005 to 0.011 at every K and arm count, inflation 1.003. The new pair has corr 0.53 to 0.58 and inflation 1.39 to 1.45 | 4.2, 5.2, Q7 |
| m17 two-node statements missed | `tests/e2e/test_ltmle.py:236`, `evidence.md:378` and `:380` added | 6 |
| m18 order | step 3 depends on step 2 | 7 |
| new | the rev-1 power cell `switch_vs_always` would need about 465,000 rows (effect 0.025, $\sigma_{\mathrm{eff}} = 5.18$). Power moves to `policy_vs_policylast` | 5.2, 5.3 |
| new | at K = 5 with three levels, the default bound (0.01, 1) binds on every followed path of every plan of the declared law. The pages state it and `support_loss` measures it | 5.1, 6 |

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| `docs/roadmap.md` | 652-670 (X39), 212-216 (milestones), 276-288 ("first beta is ready"), 328-461 (Eligibility, routes, statuses), 461-475 (Definition of done) | the row text, its acceptance, the B1 role, and the bullets this row closes | first-hand |
| `docs/development/method-benchmarking.md` | 165-178 (cross-fitting survey; 173 is the `lmtp` row), 205-208 (one `reference` per study record) | the comparator boundary, and the reason the row needs three studies | first-hand |
| `X39-sources.md` (plans) | items 1-6 | first-hand locators for Díaz et al. (arXiv v4), van der Laan & Gruber (2012), Rotnitzky et al. (2017), Luedtke et al. (2017), Petersen et al. (2014) and `ltmle` 1.3-0 source | read on the user's machine by a local research session and relayed by the coordinator, 2026-10-14. Section 2 cites these locators |
| `docs/references.md` | 661-727 (Díaz, Williams, Hoffman & Schenck 2023: 672 Theorem 3, 715 "same rates" remark), 728-741 (Luedtke et al. 2017; Rotnitzky, Robins & Babino 2017, Lemma 2 at 737), 781-782 (van der Laan & Gruber 2012; Petersen et al. 2014) | the theory locators the shipped pages already rest on | first-hand for the repository entries. This container could not reach the papers (proxy 403 on arXiv, bepress, Europe PMC, PMC, Wayback). Where `X39-sources.md` covers a claim, section 2 cites its locator; elsewhere it cites `docs/references.md`; every derivation is marked as one |
| `docs/technical-reference/longitudinal-tmle.md` | 36-146, 212-348, 730-832, 909-1031 (SDR contract 979-991; rate row 983), 1296-1312 | the shipped constructions and the pages that change | first-hand |
| `docs/technical-reference/evidence.md` | 362-383 | the instrument rows that gain a K-node oracle | first-hand |
| `.../method-evidence/sequentially-doubly-robust-estimation.md`, `.../ordinary-longitudinal-msm-projection.md:7-8` | Limits; the projection label | the two-node limit, and the MSM pairing precedent | first-hand |
| `tests/canonical/ltmle_msm/run_study.R` | whole file | the shipped fixed projection of per-plan R `ltmle` fits (B1) | first-hand |
| `tests/canonical/lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R`, `lmtp_sdr_adapter.R` | 105-114, 188-255; 150-175; 93-122 | where the adapters read `fits` (M3) | first-hand |
| `tests/canonical/regenerate.py`, `tests/studies/evidence/registry.py:25-62`, `property_verdicts.py:290-320, 1280-1287` | the one-`n`-per-record primary phase; `Margins`; the root-n and overfitting verdicts | first-hand |
| `RM39b2-plan.md` (plans) | 1-30, 150-200, 395-404 | the `fit_properties` API and property checkpoints (M6) | first-hand |
| `TRACKER.md` (plans) | row 0, row 12b, row 20, log 2026-10-14 (X19 R container killed at n = 96,000) | dependency states; the X19 kill came from the `ipsi` bootstrap matrix (row 9a), so it bounds no `lmtp` memory (minor 3) | first-hand |
| `LINEAR-REMAINDER-AUDIT.md`, `PLAN-SCREEN-LINEAR-REMAINDER.md` (plans) | pattern section and LTMLE row; X4 row (19, 138-158) | the remainder test and existing verdicts | first-hand |
| R `lmtp` at `f04a2b4` and `9996b04` | `R/tmle.R`, `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/utils.R`, `R/make_folds.R`, `R/sl.R` (raw.githubusercontent.com) | the audit of section 5.5 | first-hand. Copies: `_x39/lmtp/`, `_x39/review/lmtp/` |
| rev-2 exact-law scripts (planner scratch) | `_x39/exactcrit.py`, `lawscan.py`, `oraclecurve.py`, `emptycells.py`, `sizing2.py`, `sizing3.py`, `timing.py`, `mem.py` and their `.log` files | every rev-2 number | run in this session; none fits the estimator on a declared law |
| rev-1 pilot | `_x39/pilot.py`, `law.py`, `pilot_*.jsonl`, `analyze.py`, `sizing.py` | non-declared-law readings at n = 4,000 and 8,000 | run in the rev-1 session |
| `X39-plan-review-rev2.md` (plans) | whole file; scripts and logs in `_x39/review2/` | the rev-3 findings (B1, M2-M7, minors 1-10, nit) and the answers to Q10, Q11 and $N_{\max}$ | first-hand |
| `RM39b2-plan-rev3.md` (plans) | 27-52 (decisions D3', OQ-3'), 168-240 (family rules, rows with no verdict), 241-268 (`FAILURE_BOUND`) | the clause trees and the confirmed bound (minor 6) | first-hand |
| `tests/canonical/regenerate.py` | 855-921 (`_python_phase` writes one `samples.csv.gz`) | the sample hand-off that M6 replaces | first-hand |
| `src/cleverly/longitudinal/sequential.py`, `data.py` | 1639-1720 (`_fit_node_regression`, `outcome_design`); `data.py:1502-1517` (`covariate_history` is $[W, L_1, \dots, L_t]$) | what an outcome learner sees, for `OracleOffsetGLM` (M7) | first-hand |
| rev-3 scripts (planner scratch) | `_x39/rev3/ctl*.py`, `mut.py`, `mutg.py`, `sizing4.py`, `store2.py`, `perplan.py` and their logs; `_x39/rev3/ec_5_2_R_dur.log` | every rev-3 number | run in this session |

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| oracle | `tests/discrete_law_longitudinal_horizon.py`: one finite law family indexed by K in {3, 4, 5}, the arm count m in {2, 3}, and the law parameters $(B, s, c_0, \gamma_C)$ of section 5.1. It enumerates the g-formula, writes the efficient influence function longhand, and computes the section 5.1 diagnostics. It imports nothing from `cleverly` (`tests/unit/test_oracle_independence.py`) |
| estimator side | `tests/longitudinal_horizon_plans.py`: the plans as `DynamicRegimen` and `Stochastic` nodes |
| exact-law witnesses | section 4 |
| study `long-horizon-ltmle` | ordinary `LTMLE`, binary nodes, K = 3, 4, 5, with an MSM scenario; R `ltmle` 1.3-0 reference (per-plan fits; the MSM scenario projects six of them) |
| study `long-horizon-categorical-ltmle` | `LTMLE`, three-level nodes and a binary known-stochastic scenario, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` through new 9996b04 adapters |
| study `long-horizon-sdr` | `SDR`, binary and three-level nodes at K = 3, 4, 5, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` |
| comparator audit | the `9996b04` verdict of section 5.5, recorded in `docs/development/method-benchmarking.md` |
| shared harness | a per-scenario n in the primary driver and a chunked sample hand-off with a per-replicate archive (section 5.4, step 4a0) |
| docs | section 6. The row leaves `docs/roadmap.md` |

### 1.2 What is refused, and with which text

The probes of section 3.1 show that `LTMLE` and `SDR` accept every composition the row names. The
row adds no new refusal. Three existing refusals stay, and two gain a pre-fit test at K = 4 or 5:

| request | refusal | anchor | X39 test |
| --- | --- | --- | --- |
| an odds tilt node on `SDR` | `SDR_TILT_REFUSAL` (`CapabilityError`) | `src/cleverly/longitudinal/estimator.py:4271-4293` | `test_long_horizon_refusals.py::test_sdr_tilt_at_node_five_refuses_before_any_learner` |
| `alpha`, `max_iter`, `tol` on `SDR` | `SDR_NO_FLUCTUATION` (`TypeError`) | `estimator.py:213-214`, `4241-4243` | not new |
| a callable rule without `rule_kind="known"` | `refuse_regimen_rules` (`CapabilityError`) | `src/cleverly/longitudinal/regimen.py:1186` | `test_long_horizon_refusals.py::test_an_undeclared_rule_at_node_four_refuses` |

No interval is withheld by this row. Section 2.5 states where an interval is supported and where it
is a reporting reading.

### 1.3 Out of scope

| item | reason | where it lives |
| --- | --- | --- |
| survival and competing-risk curves over 3 to 5 nodes | the row names end-of-study laws (`roadmap.md:654`) | X14, X32. Q4 |
| repeated fold draws | X46 (`roadmap.md:792-806`) reuses the X39 laws | X46 |
| a long-panel input | X38 (`roadmap.md:625-650`) | X38 |
| continuous nodes and MTPs over K nodes | X40 (`roadmap.md:672-704`) | X40 |
| learned (data-adaptive) policies | X11, F27 | future grid |
| re-pointing the shipped two-node `lmtp` studies to `9996b04` | no result-determining change touches them | Q3 |

## 2. Theory

### 2.1 Estimand and identification

Write the observed trajectory as
$O = (L_1, A_1, C_1, L_2, A_2, C_2, \dots, L_K, A_K, C_K, Y)$, with $L_1 = W$ the baseline and
$H_t = (\bar L_t, \bar A_{t-1})$ the history before $A_t$. $C_t = 1$ means the unit is still
observed after node $t$. A plan is a sequence of node interventions $q_t(a \mid H_t)$: an
indicator for a static label or a known rule $d_t(H_t)$, or a known density for a stochastic node.
Each plan also sets $C_t = 1$. The estimand is $\psi(q) = E[Y^{q}]$ for $K \in \{3, 4, 5\}$, and
contrasts $\psi(q) - \psi(q')$ between plans.

Identification needs sequential exchangeability of $(A_t, C_t)$ given $H_t$, consistency, and
positivity: $q_t(a \mid H_t) > 0$ implies $g_t(a \mid H_t)\,c_t(H_t, a) > 0$. Then

$$\bar Q_{K+1} = Y, \qquad
\bar Q_t(H_t) = \sum_a q_t(a \mid H_t)\, E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t], \qquad
\psi = E[\bar Q_1(W)].$$

This is the sequential regression of Bang and Robins (2005) and of van der Laan and Gruber (2012).
In Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), identification is Section 3 (page 11): positivity
"if $(a_t, h_t) \in \mathrm{supp}\{A_t, H_t\}$ then $(d(a_t, h_t), h_t) \in \mathrm{supp}\{A_t,
H_t\}$", and sequential randomization as Assumptions 2 and 3. Censoring is part of $A_t$ there
(page 11; page 12 writes $A_t = (A_{1,t}, A_{2,t})$ and the intervention $(d\{\cdot\}, 1)$), so the
$C_t$ conditions above are that paper's conditions with the censoring component written apart.
The published Section 2, page 849, admits the known randomizer of a stochastic node (per
`docs/references.md:688-694`). A fixed K is a fixed finite composition, so 3, 4 and 5 nodes need
no new argument. Known stochastic categorical nodes are the "finite categorical sum" standard step
inside each node, with the chain rule over nodes (`roadmap.md:378`), as the shipped two-node path
states (`longitudinal-tmle.md:212-348`).

### 2.2 Influence curve

With $r_s = q_s(A_s \mid H_s)\,1\{C_s = 1\} / \{g_s(A_s \mid H_s)\, c_s(H_s, A_s)\}$ and
$R_t = \prod_{s \le t} r_s$,

$$D^*(O) = \sum_{t=1}^{K} R_t \bigl\{\bar Q_{t+1} - \bar Q^A_t(A_t, H_t)\bigr\} + \bar Q_1(W) - \psi,$$

where $\bar Q^A_t(a, H_t) = E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t]$. A contrast has the
difference of the two curves (linearity), and a pair of plans has the stacked covariance (the
fixed-dimension stack, `roadmap.md:374`). An MSM over declared plans is the fixed full-rank
projection (`roadmap.md:379`). The SDR curve is $w(\varphi_1 - \hat\psi)$ of the transform
(`src/cleverly/longitudinal/sdr.py:1-30`), which equals $D^*$ at the truth.

### 2.3 Remainder, and the linear-remainder test

For LTMLE, write $\hat R_t$ for the estimated cumulative ratio and
$\tilde Q^A_t = E_0[\hat{\bar Q}_{t+1} \mid A_t, H_t, C_t = 1]$ for the true regression of the
*estimated* next-node value. Conditioning each node term on $(A_t, H_t, C_t = 1)$ and telescoping
$P_0[R_{0,t}(\tilde Q^A_t - \hat{\bar Q}{}^A_t)]$ over $t$ gives the exact identity

$$\Psi(\hat P) - \psi_0 = -P_0 D^*(\hat P) + \sum_{t=1}^{K} P_0\bigl[(\hat R_t - R_{0,t})\,(\tilde Q^A_t - \hat{\bar Q}{}^A_t)\bigr].$$

This display is a derivation. van der Laan and Gruber (2012) do not write the remainder as a sum of
terms (`docs/references.md:781`). Because
$\tilde Q^A_t - \hat{\bar Q}{}^A_t = (\tilde Q^A_t - \bar Q^A_{0,t}) + (\bar Q^A_{0,t} - \hat{\bar Q}{}^A_t)$
and the first bracket is the conditional mean of the next-node error, each term is a product of a
cumulative-ratio error and outcome-regression errors at nodes $t$ and $t+1$. So
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ suffices. This is
the hypothesis of Theorem 3 of Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), page 22: "Assume that
$\sum_{t=1}^\tau \lVert \hat r_t - r_t\rVert\,\lVert \tilde m_t - m_t\rVert = o_P(n^{-1/2})$ and that
$P\{r_t < c\} = P\{\hat r_t < c\} = 1$ for some $c < \infty$", with limit variance
$\mathrm{Var}\,\varphi_1$. For SDR, Theorem 4 (page 25) has the same form against
$\check m^\dagger_t = E[\varphi_{t+1}(Z; \check\eta_t) \mid A_t, H_t]$ (page 24), the true regression of
the estimated next-node pseudo-outcome, and Lemma 3, Equation (8), page 25, bounds the remainder by
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \check m_t - \check m^\dagger_t\rVert$. The shipped SDR
contract states the same product (`longitudinal-tmle.md:983`).

**Linear-remainder verdict: not exposed.** The test of `LINEAR-REMAINDER-AUDIT.md` asks whether a
regression or mechanism is fitted on an estimated index. Every node regression fits a generated
outcome on $(H_t, A_t)$, never on $\hat g$ or on a fitted $\bar Q$ index
(`src/cleverly/longitudinal/sequential.py:1639` `_fit_node_regression`). A known stochastic node
integrates the fitted per-arm regression against the declared $q_t$, a fixed function. A dynamic
node stratifies on followers of a declared rule. The pooled cross-fitted fluctuation is a
one-dimensional parameter per node: Section 5.2, Step 3 (v4 pages 20-21) fits "a generalized linear
model of the pseudo-outcome ... with only an intercept term, an offset ... and weights
$\omega_{t,i}$, using all the data points in the sample" (`X39-sources.md` item 1b). K changes the number of product terms, not their form. The SDR
screen reached the same verdict (`PLAN-SCREEN-LINEAR-REMAINDER.md:19`). Two cases get a sentence
each on the pages:

- **A bound that binds.** `g_bounds` replaces a cumulative product below the bound, and the
  bounded ratio acts as a misspecified ratio on those paths (`sdr.py:26-31`). The remainder keeps
  the product form. The term does not vanish when both factors are wrong; it is not linear.
  `support_loss` measures it (section 5.2).
- **A known mechanism.** With $\hat R_t = R_{0,t}$ every term is zero for any outcome learner (the
  H2 case of the audit). The studies still carry estimated-mechanism cells (`learned_mechanism`)
  because the product term then is not zero.

### 2.4 Positivity that weakens over time

The variance bound contains $E[R_t^2 \,\mathrm{Var}(\bar Q_{t+1} \mid \cdot)]$, which grows like the
inverse of the cumulative follow probability. At K = 5 that probability is a product of five
treatment factors and five retention factors. The finite-sample consequence is set by the tail of
$D^*$, not by its variance alone: the plug-in variance has relative SD $\sqrt{(\kappa-1)/n}$ with
$\kappa = E D^{*4}/\sigma^4$. On the rev-1 pilot law ($L_R$ of section 5.1) the three-level static plan `high` at K = 5 has
$\kappa = 263{,}901$ (`ec_5_3_pilot.log`). An ideal linear estimator with the exact curve then
reads an SE ratio of 0.428 at n = 4,000 (`oc_R3.log`), and the rev-1 pilot's fitted estimator read
0.468. The shortfall is a property of the law. Section 5.1 turns this into the criterion that fixes
n and the law.

### 2.5 Consistency conditions and interval conditions

Each evidence page carries this table, in its own estimator's rows. It is the "states the
conditions for consistency apart from the conditions for valid intervals" clause of the row.

| estimator, configuration | consistency | valid Wald interval |
| --- | --- | --- |
| `LTMLE`, any K, in sample | published form: for some switch point $k$, the ratios are consistent at nodes $t \le k$ and the outcome regressions at nodes $t > k$ (Díaz et al., Lemma 2, v4 page 22, "$\tau+1$ multiply robust"). The section 2.3 identity gives the node-term form that contains it: at every node $t$, the cumulative ratio through $t$ is consistent, or the node-$t$ regression is consistent for $\tilde Q^A_t$ (a derivation). The same sum-of-node-terms structure is Rotnitzky, Robins & Babino (2017, arXiv v1, no published version), Section 4.7.1, Lemma 2(i), Equation (34), pages 33-35: "a sum of K terms. Each term is equal to 0 if either" nuisance at its node is right. Global double robustness only: van der Laan & Gruber (2012), Theorem 2, page 13 | both nuisances consistent with $\sum_t \lVert \hat r_t - r_t\rVert\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ (section 2.3), a Donsker-type class for the in-sample nuisances, and positivity bounded away from zero over the K nodes |
| `LTMLE`, known mechanism | always, for any outcome learner that converges to a fixed limit | the remainder is 0. The interval holds with the curve at the outcome limit (van der Laan & Gruber 2012, Section 4, page 19, per `docs/references.md:781`) |
| `LTMLE`, estimated parametric mechanism, correctly specified | as above | the curve omits the mechanism score projection; the interval is conservative (Petersen et al. 2014, Section 3.7, page 162, per `docs/references.md:782`) |
| `LTMLE`, cross-fitted, pooled update | as in sample | the product rate with bounded ratios, without the Donsker class (Díaz et al., Theorem 3, v4 page 22; published page 853 per `docs/references.md:672`) |
| `SDR`, in sample or training-fold cross-fit | at every node $t$, $\lVert \hat r_t - r_t\rVert = o_P(1)$ or $\lVert \check m_t - \check m^\dagger_t\rVert = o_P(1)$ (Díaz et al., Lemma 4, v4 page 25, "$2^\tau$-multiply robust consistency"); the sequential double robustness of Luedtke et al. (2017, arXiv v2), Section 2, Definition 2, and Section 4, Theorem 2. Lemma 4 gives no interval | the Theorem 4 rate product (v4 page 25), as the shipped contract states (`longitudinal-tmle.md:979-991`). Luedtke et al. state the interval rate condition in Remark 8 (pages 18-19), not as a theorem; in sample it adds their Donsker condition DC (`docs/references.md:730-734`) |
| either, `g_bounds` binds | consistent when the outcome regressions are consistent on the truncated paths | no interval claim on the bounded paths unless the outcome regressions are consistent at the product rate. `support_loss` is a reporting reading |

No configuration claims a multiply robust interval (`sequentially-doubly-robust-estimation.md`
Limits).

## 3. Code

### 3.1 Estimator gap check (probes)

The probes ran on the default law of `_x39/law.py`, $(s, c_0) = (0.35, 3.0)$, at n = 4,000
(`_x39/fitprobe.py:46` calls `law.draw(K, m, 4000, 7)` with the defaults; log `_x39/fitprobe.log`).
That law is neither $L_R$ nor a fallback law of section 5.1.

| composition | `LTMLE` n_folds 1 / 5 | `SDR` n_folds 1 / 5 | evidence |
| --- | --- | --- | --- |
| K = 3 and 5, binary, censoring, static, dynamic rule at every node, known stochastic at every node | fits | fits | `fitprobe.log`: one replicate per setting; every estimate is within 3 reported SEs of the enumerated truth |
| K = 3 and 5, three levels, the same plans | fits | fits | same |
| `ate_regimen[mix vs low]`, a policy against a label | reported with the joint curve | reported | same |
| MSM over six duration plans at K = 5 | fits, simultaneous band on | fits | `msmprobe.py` |
| known probabilities through `treatment_probabilities=` and `censoring_probabilities=` | accepted | accepted | `data.py:343-356` |
| per-node support diagnostics | `diagnostics.support()`: followers, largest weight, effective n, truncated share, epsilon per node | the binding share per node (`sdr.py:26-31`) | `msmprobe.py` |

**No estimator gap.** The engine is K-generic: `node_factors` and `partial_weights` loop over
`data.n_times` (`sdr.py:133-209`); the recursion runs `for time in range(horizon, 0, -1)`
(`sdr.py:236`); `from_frame` reads K from the length of `treatment=` (`data.py:384`). A fit set
(four plans, K = 5, n = 8,000) costs 0.29 to 1.21 CPU seconds (`timing.log`) and raises peak RSS by
82 MB (`mem.log`).

### 3.2 Why the shipped study helpers do not extend as they stand

| helper | limit | what X39 does |
| --- | --- | --- |
| `KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:175-222`) | decodes by design width, two-node panel only | X39 passes probability columns through `treatment_probabilities=` and `censoring_probabilities=` (`data.py:343-356`) |
| `KnownCategoricalMechanism` (`tests/studies/categorical_longitudinal_common.py:144-200`) | the same, two-node three-level law | the same |
| `untargeted` (`canonical_ltmle.py:260-292`) | hard-codes two nodes | a K-node `untargeted_plugin(frame, plan, K)`: the full unfluctuated sequential regression |
| `regimen_initials` (`canonical_ltmle.py:304-320`) | `steps[0].initial` regresses the already targeted later node (rev-1 pilot: its bias matches the targeted fit's to two decimals on three of four plans) | not used for `targeting_necessity` |
| `ltmle_regimen_adapter.R:14-30`, `ltmle/run_study.R:10-31` | two nodes hard-coded | a new K-node runner (section 3.4) |
| `lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R` | pinned to `f04a2b4`; both read `regressions$fits` to rebuild R's unfluctuated plug-in (`lmtp_crossfit_adapter.R:188-241`, `lmtp_policy_adapter.R:163`). At `9996b04`, `R/tmle.R:51` stores `summary(fit, time, fold)` and line 100 returns `rbindlist(fits)`, so both stop | new `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R` (section 3.4). The shipped adapters stay unchanged for the shipped studies |
| `lmtp_sdr_adapter.R` | passes `regressions$fits` to `theta_dr` only (lines 112-122); `R/sdr.R` and `R/theta.R` are identical across the two commits | reused unchanged at `9996b04` |

### 3.3 New Python modules

| file | content |
| --- | --- |
| `tests/discrete_law_longitudinal_horizon.py` | `conditionals(K, m, law)`, `support(K, m)`, `masses(K, m, law, outcome=None)`, `truth(K, m, plan)`, `eif(K, m, plan, law)` (longhand), `curve(K, m, plan, law, regressions)` (the longhand curve at given node regressions, for section 4.2), `diagnostics(K, m, plan, law)` ($\sigma$, $\kappa$, $n_\kappa$, minimum cumulative follow probability, node-K effective sample fraction, binding share under a bound), `oracle_regression(K, m, plan, law, t)` ($\bar Q^A_{0,t}$ as a function of the node design row), `draw(K, m, n, seed, law)` with columns `g{t}_{a}` and `pc{t}`, `weighted_frame(K, m, law)`. A law is $(B, s, c_0, \gamma_C)$; $\gamma_C$ scales the censoring covariate terms, is 1 for every study law and 4 for the censoring-witness law of section 4.2. Plans are tables over cell indices, as `tests/discrete_law_longitudinal.py:85-122` does. The scripts `_x39/exactcrit.py`, `_x39/review2/wframe.py` and `_x39/rev3/ctl*.py` are its prototypes |
| `tests/longitudinal_horizon_plans.py` | the estimator side of the plans |
| `tests/studies/long_horizon_common.py` | shared fits, `untargeted_plugin`, `independent_se`, rows (reusing `regimen_rows`, `canonical_ltmle.py:323-368`), the overfitting learners, `OracleOffsetGLM` and the declared wrong nuisances of section 5.3 (`ColumnSubsetGLM`, the W-blind, constant and confounder-blind mechanisms), the chunked sample writer of section 5.4, and `property_cells(study)` |
| `tests/studies/canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py` and `long_horizon_*_properties.py` | the three studies |
| `tests/unit/test_long_horizon_design.py` | the pre-declaration design test (sections 5.1 and 5.3): the law assignment, every cell n, the control picks, the witness shifts, the sizing floors |
| `tests/unit/test_long_horizon_exact.py`, `test_long_horizon_mutations.py`, `test_long_horizon_refusals.py` | section 4 |

`OracleOffsetGLM(plan, K, m, law)` is a scikit-style learner. `fit(X, y, sample_weight)` reads the
node $t$ from the design width and the plan (a label or rule plan's design is $[W, L_2, \dots,
L_t]$, `data.py:1502-1517`; a policy plan appends one arm-indicator block per policy node,
`sequential.py:1606-1626`). It computes the offset $o = \mathrm{logit}\,\bar Q^A_{0,t}(a, H_t)$ per
row from the oracle and fits $\mathrm{logit}\,E[y] = o + \beta_0 + X\beta$ by the quasibinomial IRLS
of `QuasiBinomialGLM`. `predict` returns $\mathrm{expit}(o + \beta_0 + X\beta)$. On the SDR
transform before the horizon it fits $y - \bar Q^A_{0,t}$ on $X$ by weighted least squares and
predicts $\bar Q^A_{0,t} + \beta_0 + X\beta$, as `lmtp` fits the transform. The offset is a
function of the plan, and `LTMLE` and `SDR` take one learner for every regimen of a call
(`estimator.py:3016-3024`). Each correct-outcome arm therefore fits one plan per call, and a
contrast is the difference of the two calls' estimates and curves (linearity). `perplan.log`
(K = 5, m = 3, n = 4,000, GLM, known mechanism) shows that a one-plan call returns the joint
call's estimate and curve for each of `low`, `high`, `respond` and `mix` with difference 0.0. The
design test repeats that check on every arm that fits per plan.

Each study module follows the shipped contracts: `draw_and_fit` returns `replication.PhaseResult`
(`tests/unit/test_study_drivers.py`); every R call is wrapped in `study_stage`; every R
`withCallingHandlers(warning=...)` raises `study_fatal_error`; each R runner's `chunk_lines` holds
several replicates. **The property modules are written against RM39b2's `fit_properties` and
`run_cells` (`RM39b2-plan.md` sections 4.1-4.2) and its ambient checkpoint root, so a killed
property phase resumes (`RM39b2-plan.md:403-404`).** Under RM39b2 rev 3 (`RM39b2-plan-rev3.md`)
each module declares `FAILURE_BOUND = 0.01` (rev 3 section 6, confirmed by the owner on
2026-10-14, lines 246 and 394). Each module also declares, beside its verdict code, the clause
tree of every verdict family it uses: the shared rules of rev 3 section 5.1 for
`interval_calibration` and its controls, `double_robustness`, `root_n_and_efficiency`,
`root_n_rate`, `type_i_error`, `power`, `simultaneous_coverage`, `crossfit_overfitting` and the
displacement families, and a 5.2-form module rule for `sequential_double_robustness`. The
reporting rows (`support_loss`, the realistic cells, `learned_mechanism`) have no verdict and no
accounting row (rev 3 section 5.3). Each module declares `DERIVED_CELLS` for its controls. These
modules are step 4b and wait for the RM39b2 merge (section 7).

### 3.4 R runners and containers

| study | directory | image | runner and adapters |
| --- | --- | --- | --- |
| `long-horizon-ltmle` | `tests/canonical/long_horizon_ltmle/` | the shipped `cleverly-ltmle-reference:1.3-0` (`tests/canonical/ltmle/Dockerfile`), unchanged | new `long_horizon_ltmle_runner.R` and `ltmle_horizon_adapter.R`: K-node `abar` (static, rule), numeric `gform` from the law's probability columns, `Qform` per node. The `binary_k*` scenarios take two calls per plan (targeted, then `gcomp=TRUE`), because G-P reads the targeting move. The MSM scenario takes one targeted call per duration plan (minor 9) and projects the six fits with the joint influence curves, identity link and unit weights, as `ltmle_msm/run_study.R:42-63` does (there with weights 0.1 and 10). Settings matched to `cleverly`: `stratify=TRUE`, `variance.method="ic"`, `gbounds=c(1e-8, 1)`, initial Q clipped to `[1e-4, 0.9999]` on the R side (`ltmle` 1.3-0 clips every Q on the link scale at `R/ltmle.R:1824-1826`, and `gcomp=TRUE` skips the fluctuation at `R/ltmle.R:1147-1149`, `man/ltmle.Rd:119-120`, keeping the same bounds), `alpha=0.9995` on the `cleverly` side (`estimator.py:4035`) |
| `long-horizon-categorical-ltmle` | `tests/canonical/long_horizon_categorical_ltmle/` | new `cleverly-lmtp:9996b04` from `tests/canonical/lmtp_9996b04/Dockerfile` (below) | new runner; new `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R`: the shipped adapters' task construction, fold substitution and supplied density ratios, with three changes. (1) No read of `regressions$fits` and no `.return_full_fits` requirement. (2) A structure guard: `regressions$fits` must be a `data.table` with columns `time`, `fold`, `level`, `learner`, `risk`, `coef` (`9996b04` `R/utils.R:107-113`), so an image built from the wrong commit stops. (3) `initial_estimate` is `NA`, and the runner records the reason "R's unfluctuated plug-in is not recoverable from `lmtp` 9996b04 fits" in the scenario metadata |
| `long-horizon-sdr` | `tests/canonical/long_horizon_sdr/` | the same `cleverly-lmtp:9996b04` | new runner; shipped `lmtp_sdr_adapter.R`, unchanged |

**The `9996b04` image (minor 4).** `tests/canonical/lmtp_9996b04/Dockerfile` starts from
`tests/canonical/lmtp_crossfit/Dockerfile` and changes four things. (1) The `lmtp` archive commit
is `9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9`, with its sha256 recorded at the first build. (2)
It installs `origami` from the CRAN archive, pinned by URL and sha256, because the `9996b04`
NAMESPACE adds `importFrom(origami,make_folds)` while its DESCRIPTION does not list it.
`collapse` stays installed, pinned the same way, for `importFrom(collapse,fmean)` and
`importFrom(collapse,fsum)`. (3) It asserts `packageVersion('lmtp') == '1.5.5'`. (4) It writes
`installed.packages()[, c("Package", "Version")]` to `/opt/cleverly/r-packages.tsv`. The shipped
`cleverly-lmtp-crossfit:1.5.4` image gains no change; G0 reads its versions with the same command
at run time. G0 compares the two lists on every package both images load, so a byte-identity
failure cannot come from dependency drift unnoticed.

**Inner folds (minor 5).** The shipped runners already pass `.learners_outcome_folds = 2` and
`.learners_trt_folds = 2` (`lmtp_sdr_adapter.R` default, `lmtp_policy_adapter.R:86`,
`categorical_ltmle_runner.R:92-93`, `stochastic_categorical_ltmle_runner.R:126,155-156`). The new
adapters keep 2. With the one-learner library `SL.glm`, SuperLearner's NNLS weight is 1 and its
prediction is the full-data fit (`9996b04` `R/sl.R:1-22`), so the inner fold count does not move
an estimate. The rev-2 R base (`longitudinal_sdr/timing.csv`) already ran with 2, so no saving is
claimed. The crossfit and policy adapters also run `cf_density_ratios` on every replicate. The
SDR-based base does not contain that time, so step 6 measures it. Each directory holds
`regenerate.py` built on `tests/canonical/regenerate.py`. The Dockerfiles and `run_*.R` are
hashed under `reference_sha256`, so they are written with LF bytes.

### 3.5 Registration points

Per study: the import and tuple entry in `tests/studies/evidence/registry.py:330-440`; a
description in `tests/studies/evidence/descriptions.py`; owner rows in
`tests/studies/evidence/red_cells.py` only if a declared route needs one; the evidence page; the
validation-grid row (`tests/unit/test_method_evidence.py`); the module list in the manifest
(`tests/unit/test_study_provenance.py`).

## 4. Tests: exact-law witnesses and mutation controls

### 4.1 The weighted exact realization, and the learners

X39 lays one row per support point with the observation weight equal to its mass. A weighted fit
estimates $\Psi(P_w)$ with $dP_w = w\,dP/E[w]$, and on this frame $P_w$ is the law. Support sizes
(four baseline levels, binary $L_t$, $m$ arms, binary $C_t$ and $Y$; formula
$\sum_t 4m(2m)^{t-1} + 2 \cdot 4m(2m)^{K-1}$, verified by the reviewer):

| K | rows, m = 2 | rows, m = 3 | terms of one stochastic plan's g-formula, m = 3 |
| ---: | ---: | ---: | ---: |
| 3 | 424 | 1,380 | 432 |
| 4 | 1,704 | 8,292 | 2,592 |
| 5 | 6,824 | 49,764 | 15,552 |

A bridge witness comes first: on the shipped two-node law, the weighted support realization and
the $N$-row realization give the same estimate and the same per-unit curve to `rtol=1e-12` (the
weighted curve per row divided by $n w_i / \sum w$). If they differ, the row stops to diagnose.

**Every fit on the weighted exact frame declares `n_folds=1`.** `LTMLE` defaults to
`n_folds=10` (`estimator.py:4031`); with the default the frame is cross-fitted over support points
and the known-mechanism fit misses the truth by 0.016 to 0.032 at K = 3
(`_x39/review2/wf_3_3_known_default_folds10.log`). With `n_folds=1` it returns every truth to
1e-6 at K = 5, m = 3 (`wf_5_3_known.log`), and to 1e-12 in every `_x39/rev3/mut*.log` run.

Learners. Four kinds, each declared per cell:

| learner | use | why |
| --- | --- | --- |
| misspecified main-terms quasibinomial GLM (the declared GLM) | every gated, primary and mutation cell, and the "outcome wrong" arms | $W$ enters through $z^2$ and a step, so the fit is wrong at every node and the update is nonzero |
| saturated cell means (honour `sample_weight`) | exact witnesses on the weighted frame only | exact on the finite law, because every support point is a row |
| `OracleOffsetGLM` (section 3.3) | every "outcome correct" arm, at every K: `double_robustness` `both_correct` and `outcome_correct`, and the correct nodes of the SDR patterns | a fitted, correctly specified regression on the node's own pseudo-outcome rows. Its coefficients converge to zero, it has no empty cells, and it goes through `_fit_node_regression`. A wrong follower mask, wrong pseudo-outcome rows or a targeted-versus-initial mix-up biases it (witnesses in section 4.2). Rev 2's `OracleRegression` ignored its training rows and is gone |
| declared wrong nuisances (section 5.3) | the both-wrong controls | each is a named misspecification picked by the declared rule, never a convenience |

### 4.2 Witness and mutation table

Every component that can vanish at the truth has a nonzero witness or a mutation that fails.
"Fails" means the stated quantity moves by more than a named floor above the CI noise of `1e-12`.
Every witness here runs on the weighted exact frame with `n_folds=1`.

**Mechanism-side mutations run on the censoring-witness law** $L_C$: $L_R = (1, 0.1, 3.5)$ with the
censoring covariate terms scaled by $\gamma_C = 4$, so that
$\mathrm{logit}\,c_t = 3.5 - 0.35(t-1) + 4\{0.3z - 0.5L_t - 0.4e(A_t)\}$ (node-1 retention 0.927).
They use the declared GLM, the known mechanism and `g_bounds=(1e-12, 1)`. The bound is lowered on
this exact frame because two followed `mix` paths have cumulative probability 8.6e-9 there, and
the known-mechanism preflight refuses a bound that truncates them (`sequential.py:1109`). The
unmutated estimate equals the truth to 1e-12. A mutation that breaks the mechanism therefore shows
in the estimate. The shift is a product of a mechanism error and an outcome error, so it needs
retention that varies with the history. On the study laws, with retention 0.93 to 0.97, the exact
$c_t \equiv 1$ shift was 1.6e-6 to 1.3e-3 with the GLM (`review2/mutc_5_3.log`) and at most 1.9e-4
at node 1 with an intercept outcome even at $c_0 = 1.5$ (`rev3/mut_5_3_1.5_intercept.log`). On
$L_C$ the witness plan, the static top plan, gives these shifts:

| K, m | node 1 | node 2 | node 3 | node 4 | node 5 | log |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 5, 3 (`high`) | -8.98e-3 | -1.51e-2 | -1.73e-2 | -1.82e-2 | -2.00e-2 | `mutg_5_3_g4_glm.log` |
| 5, 2 (`always`) | -8.44e-3 | -1.41e-2 | -1.60e-2 | -1.68e-2 | -1.85e-2 | `mutg_5_2_g4_glm.log` |
| 3, 3 (`high`) | -9.98e-3 | -1.61e-2 | -1.82e-2 | | | `mutg_3_3_g4_glm.log` |

The floors stay at $10^{-3}$. The design test records every exact shift of every mechanism-side
mutation on $L_C$ and requires it to be at least 5 times its floor before the floor is used (the
censoring witness clears it by 8.4 to 20 times). For a mutation that falls short, the witness
law steps up the declared ladder $\gamma_C \in \{4, 6, 8\}$ for that witness only. The floor
never moves. If $\gamma_C = 8$ falls short, the row stops and diagnoses before declaration.

| component | why it can hide | witness or mutation | assertion |
| --- | --- | --- | --- |
| the K-node g-formula | a node dropped from the recursion still returns a number | saturated learners, K = 3, 4, 5, m = 2, 3, every plan | estimate equals `truth()` and the curve equals `eif()` row by row, `rtol=1e-10` |
| the longhand EIF | the oracle could share an error with the estimator | complex-step derivative of `truth()` over the weighted masses at K = 3, m = 3 (1,380 cells) | `eif()` equals the derivative to `1e-10` |
| targeting with a wrong outcome model | a saturated first block makes targeting vacuous | GLM, known mechanism, every K, plan and arm count, on $L_R$ and on every fallback law of section 5.1 | estimate equals `truth()` to `1e-8` (fluctuation tolerance) with $\lvert\varepsilon_t\rvert > 10^{-3}$ at every node; the curve equals the oracle's `curve()` at the fit's own node regressions to `1e-10` and differs from `eif()` by more than $10^{-3}$ in sup norm; and for each $t$, skipping node $t$'s update moves the estimate by more than $10^{-4}$ and breaks the node-$t$ score equation by more than $10^{-6}$. The design test records each value and requires 5 times its floor |
| the censoring factor at node $t$ | ignorable censoring at one node hides a dropped factor there | $L_C$, GLM, known mechanism, static top plan | for each $t$, setting $c_t \equiv 1$ in the cumulative product moves the estimate by more than $10^{-3}$ (recorded 8.4e-3 to 2.0e-2, table above), and the curve departs from `curve()` at the fit's regressions by more than $10^{-3}$ in sup norm |
| the censoring mask | a unit censored at node $t$ must not enter node $t+1$ | keep censored units as followers; $L_C$, GLM | estimate moves by more than $10^{-3}$; `at_risk` equals the oracle path set |
| the follower mask at a rule node | a rule equal to a static plan on most rows hides a wrong mask | the `respond` rule reads $L_t$ at every node and $W$ at node 1 | saturated: exact; $L_C$ with GLM: a rule that reads $L_{t-1}$ for $L_t$ moves the estimate by more than $10^{-3}$ |
| the third arm | a binary complement is right at m = 2 | `BinaryComplementMechanism` pattern generalized to node $t$; $L_C$, GLM, known mechanism | for each $t$, the mutated arm probability moves the estimate by more than $10^{-3}$ and the curve departs from `curve()` |
| a stochastic node's earlier-arm input | a policy frame without $A_{t-1}$ reads a different policy | the policy rotates its row by $L_t + A_{t-1}$ | on $L_C$, dropping $A_{t-1}$ from the policy frame moves the estimate by more than $10^{-3}$ |
| the regression path under a correct outcome (M7) | an oracle that ignores its rows passes any row defect | `OracleOffsetGLM` on $L_R$, with the known mechanism and with the constant mechanism | unmutated: every coefficient and every $\varepsilon_t$ is 0 to `1e-8`, and the estimate equals `truth()` to `1e-10`. Mutations, each moving the estimate by more than $10^{-3}$: the node-$t$ fit on the at-risk rows instead of the followers; the pseudo-outcome taken from the untargeted instead of the targeted next node, with the constant mechanism; a follower mask that drops node $t$'s rule check |
| paired-contrast covariance | disjoint followers make curves nearly uncorrelated, so a wrong covariance is invisible. The exact law shows the rev-1 pair `switch`/`always` is such a pair: corr 0.005 to 0.011, inflation 1.003 (`ec_*_decl.log`) | the pair `policy` and `policylast` (the policy through node K-1, then the reference label), which share every follower path | on $L_R$, where section 5.1 places every `policy_vs_policylast` cell, inflation $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a-D_b)}$ at least 1.3 at every K and arm count. Measured: 1.361 to 1.400, with corr 0.480 to 0.537 (`ec_*_pilot.log`). The reported contrast variance equals $\mathrm{Var}(D_a - D_b)$ on the exact frame. **Why inflation, not corr (rev 3.1, Q13 decided).** The `inflated_se_control` replaces the paired variance by $v_a + v_b$, so its SE ratio is the inflation, and inflation fixes whether that control can fail. Corr is a proxy: inflation equals $(1-\rho\,\cdot 2\sigma_a\sigma_b/(\sigma_a^2+\sigma_b^2))^{-1/2}$, so the same corr gives a different inflation when the two SDs differ. Rev 2 required corr at least 0.5 as a design proxy for inflation near 1.4 with equal SDs. Both pairs at m = 3, K = 4 and 5 read corr below 0.5 (0.497, 0.480) with inflation 1.374 and 1.361. The requirement is fixed now, before any run, and the design test prints corr beside inflation |
| the pooled cross-fitted update | a per-fold update gives the same estimate when every fold's fit agrees | the four mutations of `tests/unit/test_pooled_longitudinal_targeting.py`, rerun at K = 5 with the GLM | each moves the estimate by more than `1e-4` |
| trajectory-level folds (leakage) | a per-node split leaks a unit's later pseudo-outcome into its held-out prediction | the rigged law of `tests/unit/test_crossfit_leakage.py`, extended to K = 5 | array equality under the shipped split at every node; inequality under per-node folds |
| SDR partial weights | a weight that starts at node 1 instead of node $t$ is right at $t = 1$ | longhand recursion of `tests/unit/test_sdr_construction.py` at K = 5, three levels, censoring | `1e-12` agreement; M7a and M7b each move the estimate by more than `1e-4` |
| SDR multiply robust patterns | a pattern right at every node hides a node-specific error | `OracleOffsetGLM` at even nodes and the section 5.3 control mechanism at odd nodes, and the reverse, on $L_R$ | the exact-law estimate equals the truth to `1e-10` in both patterns; an LTMLE fit in the same pattern misses by more than `1e-3`, recorded by the design test at 5 times the floor or the pattern's mechanism steps down the section 5.3 candidate list |

## 5. Studies

### 5.1 The law family, the exact-law criterion, and the law of each quantity

**Law family** (`tests/discrete_law_longitudinal_horizon.py`; prototype `_x39/exactcrit.py`).

| node | conditional |
| --- | --- |
| $W$ | uniform on {0, 1, 2, 3}; $z = (W - 1.5)/1.5$ |
| $L_t$, $t \ge 2$ | binary, logit $-0.4 + 0.5 z + 0.9\, e(A_{t-1}) + 0.7 L_{t-1} - 0.2(t-2)$ |
| $A_t$ | m arms, softmax; arm $k \ge 1$ has logit $B\,\{1 + s(t-1)\}\,\{-0.3k + 0.7 z\,\gamma_k + 0.9(L_t - 0.5)\,\delta_k + 1\{A_{t-1} = k\}\}$ with $\gamma_{m-1} = \delta_{m-1} = 1$ and $\gamma_k = -0.5$, $\delta_k = 0.5$ otherwise. $B$ scales confounding; $s$ sharpens it over time |
| $C_t$ | logit $c_0 - 0.35(t-1) + \gamma_C\{0.3 z - 0.5 L_t - 0.4\, e(A_t)\}$, with $\gamma_C = 1$ on every study law and $\gamma_C = 4$ on the censoring-witness law of section 4.2 |
| $Y$ | logit $-0.6 + 0.4 z + 0.9 z^2 - 0.6\,1\{z > 0.5\} + \sum_t 0.22\, e(A_t)(1 + 0.1 t) + 0.8 L_K + 0.4 L_{K-1} - 0.3 L_K e(A_K)$ |

$e(a) = a/(m-1)$. The truths depend on $L$ and $Y$ only, so every law of the family has the same
truths ($\psi(\text{always}) = 0.8242$, $\psi(\text{never}) = 0.5388$ at K = 5).

**Plans.** m = 2: `never`, `always`, `respond` (top arm when $L_t = 1$, at node 1 when $W \ge 2$),
`switch` (`always` through node K-1, then `never`), `coin` (known stochastic: 1/2 at node 1, 3/4 when
$L_t = 1$ and 1/2 otherwise), `coinlast` (`coin` through node K-1, then `never`), and `dur0` to
`dur5` in the MSM scenario. m = 3: `low`, `high`, `respond`, `switch`, `mix` (known stochastic,
rotated by $L_t + A_{t-1}$), `mixlast`, and `taper` (`high` at node 1, then `mix`) in
`sdr_policy_k5`. "Policy" below means `coin` or `mix`, "policylast" `coinlast` or `mixlast`, "ref"
`never` or `low`, and "static top" `always` or `high`.

**The laws (declared now, before any pilot; rev 3.1).** Every quantity has one law, chosen by an
ordered rule that reads no estimator output.

1. $L_R = (B, s, c_0) = (1, 0.1, 3.5)$ for both arm counts, the realistic law: the rev-1 pilot law,
   full confounding that sharpens by 10 percent per node. Arm probabilities over every node and
   history lie in [0.020, 0.850] for m = 3 (`review2/grange.py`). A quantity runs on $L_R$ when it
   meets the criterion there at $n \le N_{\max} = 128{,}000$.
2. Otherwise it runs on its own fallback law: among the grid laws ($B \in \{0.25, 0.5, 0.75, 1\}$,
   $s \in \{0, 0.05, 0.1\}$, $c_0 \in \{3.5, 4.5, 5.5\}$) that meet the criterion for that
   quantity at $n \le N_{\max}$, the one with the smallest node-K effective sample fraction
   $1/E[R_K^2]$ of the static top plan at the quantity's K, the most support loss the criterion
   admits for it. $B \ge 0.25$ stays because a $B = 0$ law is a randomized trial on which a
   constant mechanism is correct, so a mechanism-side witness or control on it is vacuous. The
   rev-2 reason ("the double robustness controls need it") is withdrawn (review finding 3).

Rev 3 used one milder law per arm count for every failing quantity. Rev 3.1 replaces it by the
per-quantity fallback, as the review recommended (finding 2), because a common law must be mild
enough for the hardest quantity and so understates the support loss the others can carry.

**The criterion (declared now, before any pilot).** Let $\mathcal Q$ be every quantity that any
gated cell or primary truth row reads: each plan mean and each contrast of every primary scenario,
over every plan the scenario fits (minor 1), the gated calibration quantities, every bias-family
quantity, and the MSM coefficients. The MSM scenario publishes the two coefficients only; its six
per-plan means are inputs of the projection and publish no row. For each $q \in \mathcal Q$ and
each law, compute from the oracle, with no fit:

| diagnostic | definition | requirement |
| --- | --- | --- |
| tail | $\kappa_q = E D_q^4/\sigma_q^4$ for both $D^*_q$ and the declared GLM's limit curve $D_{\infty,q}$ (from the weighted exact realization, divided per row as in the bridge witness) | $\sqrt{(\kappa_q - 1)/n} \le C_\kappa = 0.25$, so $n \ge n_\kappa = \lceil(\kappa_q - 1)/C_\kappa^2\rceil$ |
| support | the minimum over every followed support point of the cumulative probability $\prod_{s \le t} g_s c_s$ | at least $100 \times$ the cell's `g_bounds` lower limit, so the bound binds on no path (binding share exactly zero) |
| truths | every regimen mean | in [0.15, 0.85] |

$C_\kappa = 0.25$ makes the relative SD of the plug-in variance at most 0.25. What that buys, for an
ideal linear estimator with the exact curve (`oraclecurve.py`, 10,000 to 20,000 draws of n
support points each; normal-theory MC SD 0.005 to 0.007; the bootstrap MC SD of the SE ratio is
0.0092 at n = 4,000 and 0.0111 at n = 64,000, `review2/ocboot.log`):

| law, plan, K = 5 | n | $\sqrt{(\kappa-1)/n}$ | oracle SE ratio | oracle coverage |
| --- | ---: | ---: | ---: | ---: |
| (1, 0.05, 3.5) binary, `always` | 4,000 / 60,000 | 0.961 / 0.248 | 0.904 / 0.989 | 0.911 / 0.943 |
| (1, 0.05, 3.5) binary, `always_vs_never` | 4,000 / 60,000 | 0.608 / 0.157 | 0.955 / 0.990 | 0.956 / 0.948 |
| (0.25, 0, 3.5) three-level, `high` | 4,000 / 64,000 | 0.997 / 0.249 | 0.898 / 0.989 (bootstrap rerun 1.018 +- 0.011) | 0.863 / 0.941 (rerun 0.943) |
| $L_R$ binary, `never` | 4,000 / 16,000 / 64,000 | 0.995 / 0.498 / 0.249 | 0.932 / 0.976 / 0.985 | 0.946 / 0.944 / 0.945 |
| $L_R$ three-level, `high` | 4,000 / 16,000 / 64,000 | 8.12 / 4.06 / 2.03 | 0.428 / 0.585 / 0.764 (bootstrap rerun at 4,000: 0.435 +- 0.009) | 0.947 / 0.937 / 0.930 (rerun 0.946) |

**Cell n (rev 3.1).** Each gated cell runs at its own quantity's $n_\kappa$ on its law, rounded up
to a multiple of 4,000, at least 4,000: the least favourable n the criterion admits for that cell.
Rev 3 ran every cell of a (law, K) group at the group maximum. Under the 128,000 ceiling that would
put, for example, the m = 3 K = 5 `policy_vs_ref` cell ($n_\kappa$ 14,646) at 116,000, far inside
its regime, which weakens its test. A primary scenario is one fit set, so it runs at the largest
$n_\kappa$ over the rows it gates (section 5.4). The design test repeats every assignment with
$D_\infty$ and may move a quantity to a milder law or raise an n. It never moves one the other way.

**Quantities that fail on $L_R$ at 128,000, and their fallback laws** (`_x39/rev3/perq_law.log`
from `lawscan*.jsonl`; `taper` from `rev3/ec_taper_*.log`, scanned in depletion order). Every other
quantity of $\mathcal Q$, at both arm counts and every K, runs on $L_R$.

| m, K | quantity | $n_\kappa$ on $L_R$ | fallback law $(B, s, c_0)$ | $n_\kappa$ there | cell n | smallest cumulative follow probability |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 3, 4 | `high` mean | 336,944 | (0.75, 0.1, 3.5) | 106,415 | 108,000 | 8.3e-4 |
| 3, 4 | `high_vs_low` (static contrast) | 273,587 | (1, 0, 4.5) | 121,829 | 124,000 | 6.3e-4 |
| 3, 5 | `high` mean | 4,222,406 | (0.25, 0, 3.5) | 63,602 | 64,000 | 1.0e-3 |
| 3, 5 | `high_vs_low` (static contrast) | 3,754,107 | (0.5, 0.05, 3.5) | 123,271 | 124,000 | 4.1e-4 |
| 3, 5 | `switch` mean | 1,646,022 | (0.5, 0.05, 3.5) | 119,056 | 120,000 | 4.8e-4 |
| 3, 5 | `switch_vs_low` | 1,362,592 | (0.5, 0.1, 3.5) | 68,013 | 72,000 | 4.4e-4 |
| 3, 5 | `mix` mean (`policy`) | 173,126 | (1, 0.05, 3.5) | 92,984 | 96,000 | 8.0e-6 |
| 3, 5 | `taper` mean | 246,603 | (1, 0, 3.5) | 74,816 | 76,000 | 1.5e-5 |
| 3, 5 | `taper_vs_mix` | 173,469 | (1, 0.05, 3.5) | 93,227 | 96,000 | 8.0e-6 |

The K = 5 `simultaneous_coverage` band needs every plan mean on one law. For m = 2 that is $L_R$
(largest $n_\kappa$ 75,504). For m = 3 the most depleted grid law admitting all six means is
(0.25, 0, 3.5) at 64,000, because only that law admits the `high` mean.

**Gated calibration cells, law and n** ($n_\kappa$ on $D^*$; `ec_*_pilot.log` for $L_R$):

| m | K | `respond_vs_ref` | `policy` | `policy_vs_ref` | `policy_vs_policylast` | `static_contrast` |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 3 | $L_R$ 528: 4,000 | $L_R$ 173: 4,000 | $L_R$ 806: 4,000 | $L_R$ 289: 4,000 | $L_R$ 920: 4,000 |
| 2 | 4 | $L_R$ 4,241: 8,000 | $L_R$ 449: 4,000 | $L_R$ 7,132: 8,000 | $L_R$ 849: 4,000 | $L_R$ 5,320: 8,000 |
| 2 | 5 | $L_R$ 38,219: 40,000 | $L_R$ 1,481: 4,000 | $L_R$ 57,839: 60,000 | $L_R$ 2,071: 4,000 | $L_R$ 34,500: 36,000 |
| 3 | 3 | $L_R$ 777: 4,000 | $L_R$ 3,280: 4,000 | $L_R$ 563: 4,000 | $L_R$ 1,739: 4,000 | $L_R$ 20,270: 24,000 |
| 3 | 4 | $L_R$ 5,183: 8,000 | $L_R$ 22,032: 24,000 | $L_R$ 2,652: 4,000 | $L_R$ 10,927: 12,000 | (1, 0, 4.5) 121,829: 124,000 |
| 3 | 5 | $L_R$ 44,025: 48,000 | (1, 0.05, 3.5) 92,984: 96,000 | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | (0.5, 0.05, 3.5) 123,271: 124,000 |
| 3 | 5, five folds | | | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | |

S1 adds `msm_duration__k5` on $L_R$ ($n_\kappa$ 25,454): 28,000. So all 16 binary and 13 of 15
three-level gated quantities run on $L_R$ (rev 3: 11 of 15), and the other two on their own
fallback laws, none of them near-randomized. The near-randomized (0.25, 0, 3.5) remains only for
the K = 5 three-level `high` mean and the band that contains it. Every cell meets the support
check: the smallest cumulative follow probability is $4.1 \times 10^{-6}$ (`mix` on $L_R$),
against the $10^{-6}$ requirement.

**$N_{\max} = 128{,}000$ (rev 3.1, Q12 decided).** $N_{\max}$ is a cost and memory bound, not a
statistical one (minor 3: the X19 container kill at n = 96,000 came from the pinned `ipsi`
bootstrap matrix, about 19 GB, TRACKER row 9a, and says nothing about `lmtp`). Raising it from
64,000 moves to $L_R$ the binary `always` mean (75,504), the K = 4 `switch` mean (126,713) and
`switch_vs_low` (96,085), and at K = 5 the `respond` (115,291) and `mixlast` (85,128) means and
`mix_vs_mixlast` (83,950). Feasibility at 128,000:

| resource | at n = 64,000 | at n = 128,000 | where it fits |
| --- | --- | --- | --- |
| Python R-input frame, one replicate (146 columns, `store2.log`) | 74.8 MB, 4.3 MB gzip | about 150 MB, 8.6 MB gzip | chunk of five replicates at n > 64,000: 43 MB on disk, 0.75 GB in memory |
| Python fit set (about 10 KB per row, `mem.log`) | about 0.7 GB | about 1.3 GB | four workers about 6 GB, inside the 16 GB cloud and local hosts |
| Python fit time, K = 5 four-plan fit set (linear in n, `timing.log`) | 5 to 10 s | 10 to 19 s | |
| R `lmtp`, one-fold label scenario | not measured | not measured | G0 measures one replicate per scenario |
| R `lmtp` policy adapter (four copies per unit) and five-fold cross-fit at 116,000 | not measured | 464,000 rows per policy plan, five folds of fits | **at risk on the 16.6 GB local VM**; G0 decides |
| R CPU per replicate, `categorical_k5_crossfit` (unit model, section 5.6) | | about 0.56 to 0.77 CPU-h | feasible in time; memory sets the worker count |

No cell is shown infeasible by a measurement here: this container has no Docker, so the R peak is
unmeasured. The cells at risk are the S2 and S3 `*_k5_crossfit` scenarios at 116,000 (five folds,
policy copies) and the 120,000 to 128,000 scenarios. G0 records each scenario's R peak for one
replicate and sets the worker count so that workers times peak stays below 15 GB. If one replicate
alone exceeds 15 GB, that scenario is infeasible on the local VM; the row then stops and reports to
the user before declaration. It does not lower n or change the law.

**Rev-1 pilot readings ($L_R$, read as non-declared readings).** The rev-1 pilot ran $L_R$ at
n = 4,000 and 8,000 with `g_bounds=(1e-8, 1)`, 400 replicates, quasibinomial GLMs and known
mechanisms. It is not a declared pilot, and it describes no declared cell. What it still
shows:

| reading | value | consequence |
| --- | --- | --- |
| bootstrap SD of one arm's SE ratio at 400 replicates, K = 3 | 0.033 to 0.037 | the per-replicate scale $s = 0.0354$ that budgets R (section 5.3) |
| K = 5 SE ratios at n = 4,000 / 8,000, binary `mix`, `respond`, `low`, `high` | 0.905 / 1.019; 0.948 / 1.052; 0.867 / 0.928; 0.850 / 0.871 | below the criterion n every plan reads short, and the static plans most; the oracle-curve table predicts the static shortfall |
| three-level `high`, K = 5, n = 4,000 | 0.468 in sample | the exact law predicts 0.428 for an ideal linear estimator |
| bias of `steps[0].initial` against the targeted fit, static plans | equal to two decimals | `steps[0].initial` is not an untargeted estimate (section 3.2) |
| LTMLE n_folds 1 and 5, SDR n_folds 1, K = 3 | SE ratios agree to 0.01 | not used to pool unlike cells (section 5.3) |

### 5.2 Property families

A family is listed once, with the study columns that declare it. "Positive" cells are gated;
controls must fail; "reporting" cells publish values under a declared reading and no verdict.
Notation: S1 `long-horizon-ltmle`, S2 `long-horizon-categorical-ltmle`, S3 `long-horizon-sdr`.
"Known mechanism" means the law's probabilities passed as columns; "GLM" means the declared
misspecified main-terms quasibinomial outcome regressions. The positive calibration arm is named
`known_mechanism` (`property_verdicts.py:834-837`). Unless a row says otherwise a cell runs on the
law section 5.1 assigns to its quantity, at its cell n (section 5.1), with `g_bounds=(1e-8, 1)`. The "law"
column names the assignment for the cells whose law is not obvious from the section 5.1 table.

| family | cells | role | configuration | law and n | failure it targets | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | per K in {3, 4, 5}: `respond_vs_ref__k{K}`, `policy__k{K}`, `policy_vs_ref__k{K}`, `policy_vs_policylast__k{K}`, `static_contrast__k{K}` | positive, gated | known mechanism, GLM | section 5.1 table | the curve, the covariance of paired plans, and the stochastic-node term over K nodes | m = 2 | m = 3 | m = 2 and m = 3 |
| same | S1: `msm_duration__k5`. S2, S3: `policy_vs_ref__k5_crossfit`, `policy_vs_policylast__k5_crossfit` (m = 3) | positive, gated | five folds for the cross-fitted cells | `msm_duration` $L_R$ 28,000; cross-fitted `policy_vs_ref` $L_R$ 16,000 and `policy_vs_policylast` $L_R$ 84,000 | the projection curve; the pooled update (S2) and the training-fold recursion (S3) | yes | yes | yes |
| same | every positive: `shrunken_se_control` (SE times 0.8) and `noise_control` (one efficiency-bound unit of added noise), from `calibration_controls` (`property_verdicts.py:809-878`) | controls | no new fit | the positive's | a curve right on average and wrong per replicate | yes | yes | yes |
| same | `policy_vs_policylast__k{K}__inflated_se_control` (and the cross-fitted one): the contrast SE from the two variances alone (pattern of `mar_attributable_properties.py:171-179`) | control, must rise above the band | no new fit | the positive's | a contrast variance that ignores the paired covariance | yes | yes | yes |
| `support_loss` | `static__k5__n4000__{default_bounds,no_bounds}` and `policy__k5__n4000__{default_bounds,no_bounds}`; for m = 3 also `static__k5__n{16000,64000}__no_bounds` | reporting | known mechanism, GLM | $L_R$ at the named n, below the regime for every static top plan | the shortfall below the regime, and what the bound trades for it; publishes the binding share per node beside the exact-law prediction | m = 2 | m = 3 | m = 2 and m = 3 |
| `root_n_and_efficiency`, `root_n_rate` | m = 2: `static_contrast__k4__n_{4000, 12000, 48000}`; m = 3: `respond_vs_ref__k4__n_{4000, 12000, 48000}` | gated as shipped: 12,000 and 48,000 are positive rungs (coverage floor, SE sanity band (0.80, 1.20), bias); 4,000 is the control rung, which must resolve | known mechanism, GLM | $L_R$ ($n_\kappa$ 5,320 and 5,183, so 4,000 lies below the regime and 12,000 above it). The three-level K = 4 `static_contrast` needs (1, 0, 4.5) at 124,000, where every rung lies below the regime, so the ladder reads `respond_vs_ref` there | that the spread scales as $n^{-1/2}$ and the interval holds inside the regime | m = 2 | m = 3 | m = 3 |
| `double_robustness` | `respond_vs_ref__k5__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | three positives, one control | "outcome correct" is `OracleOffsetGLM` (one plan per call); "outcome wrong" the GLM; "mechanism wrong" in the positive `outcome_correct` is the constant mechanism. The `both_wrong` control is the section 5.3 pick: S1 C2, S2 C4 | $L_R$ at the cell n: 40,000 (m = 2), 48,000 (m = 3) | the sequential-regression and mechanism paths over five nodes, through a fitted regression | yes | yes | no |
| `sequential_double_robustness` | `P_odd`, `P_even` at 48,000 (gated bias) and at 4,000 (reporting), `node3_both_wrong_control`, `ltmle_P_odd_control` | positives report bias with a verdict and coverage without one; two controls | `OracleOffsetGLM` or the GLM, true mechanism or the section 5.3 control mechanism, per node | `respond_vs_ref` on $L_R$ at 48,000 | the multiply robust property over five nodes | no | no | m = 3 |
| `targeting_necessity` | `{policy,respond}__k{K}__{targeted,untargeted}` | positive and control | known mechanism, GLM; the untargeted arm is `untargeted_plugin` | per quantity: m = 2 all $L_R$; m = 3 `respond` on $L_R$ at every K (K = 5: $n_\kappa$ 115,291, n 116,000), `policy` on $L_R$ at K = 3, 4 and on (1, 0.05, 3.5) at K = 5 (96,000) | an update that does nothing at some node | yes | yes | no (S3 publishes `untargeted` beside `transform` as a reporting pair) |
| `censoring_necessity` | `policy__k5__{declared, ignored}` | positive and control | the ignored arm fits the uncensored rows with no censoring columns | m = 2 $L_R$ at 4,000; m = 3 (1, 0.05, 3.5) at 96,000 (the K = 5 `mix` fallback) | a dropped censoring factor | yes | yes | yes |
| `categorical_probability_necessity` | `third_arm__k5__{assigned_probability, binary_complement}` on `policy` | positive and control | node-5 mechanism replaced by its binary complement | (1, 0.05, 3.5) at 96,000 (the m = 3 K = 5 `mix` fallback) | a two-arm shortcut at the last node | no | yes | yes |
| `rule_necessity` | `respond__k5__{declared_rule, lagged_rule}` | positive and control | the control reads $L_{t-1}$ for $L_t$ | $L_R$: m = 2 at 4,000 ($n_\kappa$ 3,527); m = 3 at 116,000 | a rule on the wrong history | yes | yes | no |
| `policy_necessity` | `policy__k5__{declared_policy, uniform_control}` | positive and control | each node's density replaced by uniform | m = 2 $L_R$ at 4,000; m = 3 (1, 0.05, 3.5) at 96,000 | a policy table that is ignored | no | yes | yes |
| `crossfit_overfitting` | `policy_vs_ref__k5__{cross_fitted, in_sample_control}` | positive (SE ratio low limit at least `OVERFIT_SE_FLOOR = 0.85` and high limit at most 1.20, `property_verdicts.py:1287`) and control | fully grown trees for the outcome regressions, known mechanism | $L_R$ at 16,000 | own-row reuse over five nodes, on the paired policy contrast the roadmap names | no | yes | yes |
| `type_i_error`, `power` | `policy_vs_policylast__k5__{sharp_null, alternative}` | gated | the sharp-null law replaces only the $Y$ table so that no arm moves $Y$; the alternative uses the law | $L_R$ at 48,000, the n the power rule of section 5.3 sets | size and power of the paired contrast | yes | no | no |
| `simultaneous_coverage` | `k5__simultaneous_band`, `k5__pointwise_joint_control` | positive and control | the band over every K = 5 plan mean | one law for every mean: m = 2 $L_R$ at 76,000; m = 3 (0.25, 0, 3.5) at 64,000, the only grid law that admits the `high` mean (section 5.1) | a band built from the pointwise critical value | yes | yes | no |
| `learned_mechanism` | `respond_vs_ref__k5__learned` | reporting | main-terms (multinomial) logistic treatment and logistic censoring learners, correctly specified on this law, so the interval should be conservative (Petersen et al. 2014, Section 3.7) | $L_R$ at the `respond_vs_ref` cell n: 40,000 (m = 2), 48,000 (m = 3) | a non-H2 cell where the product term is not zero | yes | yes | yes |

**Reporting reading for the support-loss cells (declared; minor 7).** The design test computes,
from the exact law, the oracle-curve SE ratio and coverage of $D_\infty$ at each support-loss n,
with bootstrap MC SDs. On $D^*$ for the three-level static top plan they are SE ratio 0.428,
0.585 and 0.764 and coverage 0.947, 0.937 and 0.930 at 4,000, 16,000 and 64,000 (`oc_R3.log`;
the bootstrap rerun at 4,000 reads 0.435 with MC SD 0.009 and coverage 0.946, `ocboot.log`). The
page prints the measured SE ratio and coverage beside both predictions. The tripwire is two-sided
and reads both statistics. A cell is a defect suspect, diagnosed before publication, when its
measured 99 percent SE-ratio interval lies wholly outside [prediction - 0.10, prediction + 0.10],
or its measured 99 percent coverage interval lies wholly outside [prediction - 0.02, prediction +
0.02]. The exact law predicts short standard errors with near-nominal coverage on these cells, so
the pages word weak support from measured coverage and measured SE ratio, never from a claim that
weak support makes intervals undercover.

### 5.3 Sizing

Every pass probability below is a closed form in the cell's true value and R
(`_x39/sizing2.py`, `sizing2.log`, `_x39/rev3/sizing4.py`). Every pilot runs on the cell's own law
and cell n, before the declaration. **If no R on a declared ladder reaches a floor, the row stops
and diagnoses before the declaration.** It never raises n, changes a law or moves a margin to
reach a floor: n and the laws are fixed by section 5.1.

**Calibration cells (M5).** A positive passes when the 99 percent bootstrap interval of its SE
ratio lies inside [0.93, 1.07] and the 99 percent interval of its coverage inside [0.92, 0.98]
(`registry.py:55-59`; `property_verdicts.py:944-957`). Given the true ratio $\rho$ and R, the
estimated ratio is normal with SD $s\sqrt{400/R}$, and the coverage is binomial at
$2\Phi(1.96\rho) - 1$. R is the smallest multiple of 400 that meets both floors, up to 16,000.

| floor | statement | inputs |
| --- | --- | --- |
| F1, always applies (AGENT-BRIEF "Calibration cells need R sized for pass probability") | with every true ratio equal to 1, each gated calibration cell passes with probability at least 0.90, and the product over the study's k cells is at least 0.95 | none; closed form in $s$. F1 alone needs R = 3,200 for k = 16 and 17 (family 0.960, 0.958) and 3,600 for k = 32 (0.975) |
| F2, predictive | the posterior predictive probability that every gated calibration cell of the study passes is at least 0.95 | the pilot below |

The F2 pilot draws one independent stream of $P = 3{,}200$ replicates per gated calibration arm, at
the arm's law and cell n. Arm $j$ reads its SE ratio $\hat r_j$ and its bootstrap variance
$v_j$. The model is the study-level random-effects model $\hat r_j \sim N(\rho_j, v_j)$,
$\rho_j \sim N(\mu, \tau^2)$ over the study's k arms. It assumes nothing about which arms are
alike: $\tau^2$ measures how unlike they are. $\tau^2$ is the REML estimate. The posterior of
$\rho_j$ given $\mu$ is normal with mean $(\tau^2 \hat r_j + v_j \mu)/(\tau^2 + v_j)$ and variance
$\tau^2 v_j/(\tau^2 + v_j)$; $\mu$ is normal at its REML estimate with variance
$1/\sum_j (v_j + \tau^2)^{-1}$. F2 integrates the product of the k cell pass probabilities over
that joint posterior by Monte Carlo (4,000 draws). This replaces rev 2's two branches. Rev 2 used
$s^2 + \tau_{80}^2$, the predictive variance of a new arm, which fired in 80 percent of
homogeneous regimes and capped one cell at 0.879.

Operating characteristics (`sizing4.py`, 200 simulated pilots per row, $s = 0.0354$):

| pilot P | k | arms | P(stop) | chosen R: median / 90 % / 99 % | true family pass at the chosen R: min / mean |
| ---: | ---: | --- | ---: | --- | --- |
| 3,200 | 16 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 6,004 | 0.987 / 0.991 |
| 3,200 | 17 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 5,604 | 0.987 / 0.991 |
| 3,200 | 32 | all $\rho = 1$ | 0.000 | 3,600 / 4,400 / 5,604 | 0.975 / 0.983 |
| 3,200 | 16 | one arm at 0.96 | 0.075 | 4,800 / 8,800 / 14,400 | 0.478 / 0.657 |
| 3,200 | 32 | one arm at 0.96 | 0.000 | 4,400 / 6,000 / 10,000 | 0.472 / 0.601 |
| 1,600 | 16 / 17 / 32 | all $\rho = 1$ | 0.015 / 0.005 / 0.000 | 99 %: 9,648 / 12,416 / 11,204 | min 0.987 / 0.987 / 0.975 |
| 400 (20 pilots) | 16 / 17 / 32 | all $\rho = 1$ | 0.00 / 0.25 / 0.20 | | |

So with $P = 3{,}200$ the rule never stops a calibrated study, and the family pass probability at
the chosen R is at least 0.975 because F1 holds there. The 400-replicate pilot stops a fifth of
calibrated studies through upward REML noise in $\tau$, so it is not used. One arm at true ratio
0.96 is not perfectly calibrated. The posterior shrinks it toward the other arms, so R does not
rise far enough to make it pass. That is the intended behaviour: raising R to pass a miscalibrated
arm would buy a pass. Such an arm reads red, and the declared reading of section 5.6 diagnoses it.

Provisional R for the budget is the 99th percentile under homogeneity, rounded up: **6,000 for
each study** (S1 k = 16, S2 k = 17, S3 k = 32). The fresh pilot sets the declared R.

**Calibration controls.** At R = 6,000 the SE-ratio interval half-width is
$h = 2.576 \times 0.0354 \times \sqrt{400/6000} = 0.0235$.

| control | expected ratio | requirement checked by the design test |
| --- | --- | --- |
| `shrunken_se_control` (0.8) | 0.80 times the positive's ratio | upper limit below 0.93 with probability above 0.999 |
| `noise_control` | $(1 + \sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2}$, from $1/\sqrt2 = 0.71$ (efficient fit) up toward 1 as the GLM fit becomes inefficient; both $\sigma$ exact from the weighted realization | predicted ratio plus $h$ below 0.93. That needs $\sigma_\infty < 2.15\,\sigma_{\mathrm{eff}}$ at R = 6,000, and $\sigma_\infty < 2.22\,\sigma_{\mathrm{eff}}$ at R = 10,000 (nit: rev 2 wrote 2.1). Measured: `high` on (0.25, 0, 3.5), $\sigma_\infty/\sigma_{\mathrm{eff}} = 8.239/8.152 = 1.01$ |
| `inflated_se_control` | $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a - D_b)}$: 1.361 to 1.400 on $L_R$ (section 4.2) | lower limit above 1.07 with probability above 0.999 |

**Bias families** (`double_robustness`, `sequential_double_robustness`, `targeting_necessity`,
`censoring_necessity`, `categorical_probability_necessity`, `rule_necessity`, `policy_necessity`).
A positive passes when the 99 percent interval of its standardized bias lies inside $\pm 0.25$.

| R | largest true bias with pass probability 0.99 | pass probability at bias 0.15 SD |
| ---: | ---: | ---: |
| 1,000 | 0.095 SD | 0.72 |
| 1,200 | 0.108 SD | 0.81 |
| 2,000 | 0.140 SD | 0.96 |
| 3,000 | 0.160 SD | 0.997 |

The design test pilots each positive with 1,000 replicates (bias SD 0.032), predicts its true
bias, and takes R from {1,000, 1,200, 2,000, 3,000, 4,000} as the smallest value whose family pass
probability is at least 0.95. Provisional R: 2,000. **Each control's exact-law displacement must be
at least 3 SD of its own limit curve at its n**, so it fails with probability above 0.999 at any R
on the ladder.

**The both-wrong controls (M3, declared now).** A control's misspecification is the first
candidate of this ordered list whose exact displacement on the weighted frame is at least 3 SD.
Each candidate makes both nuisances inconsistent. The pick reads no estimator output.

| candidate | mechanism (probability columns) | outcome learner |
| --- | --- | --- |
| C1 | constant: per-node marginal arm and retention probabilities | the declared GLM |
| C2 | W-blind: treatment given $(L_t, A_{t-1})$, retention given $(L_t, A_{t-1}, A_t)$, the true projections with $W$ marginalized | the declared GLM |
| C3 | W-blind, as C2 | W-blind GLM (the declared GLM without the $W$ column) |
| C4 | W-blind treatment as C2, retention set to 1 (censoring treated as non-informative) | W-blind GLM |
| C5 | confounder-blind: treatment given $A_{t-1}$ only, retention set to 1 | intercept only |

Exact displacements for `respond_vs_ref__k5__both_wrong` on $L_R$ (`_x39/rev3/ctl*.log`; SD of the
arm's own limit curve, divided by $\sqrt n$):

| arm count, n | C1 | C2 | C3 | C4 | C5 | pick |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| m = 2, 60,000 (rev 3) | +0.0517 / 0.0362 = 1.43 | +0.0483 / 0.0114 = **4.23** | | | | C2 |
| m = 2, 40,000 (rev 3.1 cell n; displacement scales as $\sqrt n$) | 1.17 | **3.45** | | | | C2 (S1) |
| m = 3, 48,000 | +0.0212 / 0.2081 = 0.10 | +0.0181 / 0.0288 = 0.63 | +0.0592 / 0.0290 = 2.04 | +0.0591 / 0.0185 = **3.20** | +0.0894 / 0.0476 = 1.88 | C4 (S2) |

Rev 2's control (C1) reads 1.43 and 0.10 SD on $L_R$, and 1.39 and 0.09 SD on the rev-2 milder laws
(`review2/bothwrong.log`). On (0.25, 0, 3.5) for m = 3 the candidates scored there (W-blind and confounder-blind mechanisms with the GLM, the W-blind GLM and the intercept) stay below 0.6 SD (`ctl5_5_3_D.log`), so
the family runs on $L_R$ (section 5.2). The grid scripts also scored a reversed-$W$ mechanism, an
$L$-blind mechanism and scaled mechanisms (factors 0.5, 1.5, 2); none reached 3 SD for
`respond_vs_ref` at m = 3. The S3 controls `node3_both_wrong_control` and `ltmle_P_odd_control`
take the same list and rule. The design test computes them at step 3, before any pilot. If no
candidate reaches 3 SD for a control, the row stops and diagnoses before declaration. It never
leaves a passing control to the red-cell route, and it never lowers the floor.

**Root-n ladder.** R = 1,000 per rung. Positive rungs need true coverage at least 0.9394 for a 0.99
pass at R = 1,000 (`sizing2.log`). The control rung at 4,000 must resolve (coverage interval clear
of 0.95 on one side). The design test computes both pass probabilities from the oracle-curve
prediction and a 1,000-replicate pilot. A rung that would straddle 0.95 is a design defect,
diagnosed before declaration.

**Type I error and power.** R = 2,000 per cell. Size: the rejection interval's upper limit must be
at most 0.10; at true size 0.05 the half-width is 0.0126, so it passes above 0.999. Power: the
exact power $\Phi(\lvert\Delta\rvert\sqrt n/\sigma_\infty - 1.96)$ of `coin_vs_coinlast` on $L_R$
must be at least 0.90 (floor 0.80). At the cell's criterion n of 4,000 it is 0.15, so n rises for
this cell only, which moves it further into the regime. On $D^*$, $\Delta = 0.0176$ and
$\sigma_{\mathrm{eff}} = 1.181$ need $n \ge (1.96 + 1.2816)^2 (1.181/0.0176)^2 = 47{,}326$, so
n = 48,000 with power 0.904 (`ec_5_2_pilot.log`). The design test recomputes with $\sigma_\infty$
and raises n again if it reads below 0.90. The sharp-null cell runs at the same n.

**Band, overfitting, learned mechanism, support loss.** R = 2,000 per cell. The band's positive
reads the coverage floor: true band coverage at least 0.9293 gives a 0.99 pass at R = 2,000. The
overfitting positive's pass probability comes from a 3,200-replicate pilot of its SE ratio, as F2
reads it. The in-sample control must fall below 0.85 with probability above 0.999. Reporting cells
carry no verdict; 2,000 replicates put the coverage half-width near 0.013.

**Primary truth rows and margins rows (minor 8).** A truth row passes when the 99 percent bias
interval lies inside 0.25 SD and the coverage interval's lower limit is at least 0.90
(`performance.py:194`). At R = 1,200 a row passes with probability 0.99 when its true coverage is
at least 0.9365 and its true bias at most 0.108 SD (`sizing2.log`). A margins row is the four-leg
verdict of `comparison.py:154-200`: similarity 0.15 SD, RMSE non-inferiority 1.10, coverage
non-inferiority -0.025, and calibration non-inferiority 0.05 with a resolution requirement. The
design test predicts every truth row from a 400-replicate Python pilot of its scenario (same law,
same n), and every margins row's four legs from the step-6 paired SDs, as X30 recorded them. Each
study's product over its truth and margins rows must be at least 0.95. R is the smallest value on
{1,200, 2,000, 3,000} that reaches it. Otherwise the row stops and diagnoses.

### 5.4 Primary scenarios and comparators

**Per-scenario n (Q10(a), adopted).** Today a study record carries one n
(`tests/canonical/regenerate.py:1087`). X39 changes the primary driver so that each scenario
carries its own n: `StudyRecord` gains a per-scenario n, the schema validation and the manifest
record it, and `draw_and_fit` receives it per scenario. The change is shared harness code, so it
lands as its own commit with its own tests (step 4a0) and is reviewed with the plan (step 5). A
record whose scenarios share one n behaves as today, so no committed study moves. Each scenario
runs at the largest $n_\kappa$ over the rows it gates, on its law, rounded up to 4,000. A scenario
whose plans include one that fails on $L_R$ splits by law (rev 3.1). The $L_R$ scenario fits the
plans whose rows meet the criterion there. Each fallback law of section 5.1 that some row of the
scenario needs gets one companion scenario. The companion fits the reference and the plans of the
rows it gates, at the n of those rows. A row is gated in exactly one scenario, the one on its law.
Every other row a scenario fits is a reporting row there.

Each scenario fits with its law's mechanism, passed as probability columns to both sides, and
quasibinomial GLM outcome regressions (least squares on the transform for `SDR` before the
horizon, as `lmtp` fits it). `g_bounds=(1e-8, 1)` on both sides.

| study | scenario | law, n | K, m | folds | plans (reference first) | gated rows that set n ($n_\kappa$) | comparator call | pairing reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `binary_k3` | $L_R$, 4,000 | 3; 2 | 1 | `never`, `always`, `respond`, `switch` | every row (largest: `always`, 2,030) | R `ltmle` 1.3-0, `stratify=TRUE`, two calls per plan: targeted, then `gcomp=TRUE` | margins (`paired_difference` 0.15 SD) and G-P |
| S1 | `binary_k4` | $L_R$, 16,000 | 4; 2 | 1 | as above | `always` (12,053) | as above | as above |
| S1 | `binary_k5` | $L_R$, 76,000 | 5; 2 | 1 | as above | `always` (75,504); every row is gated on $L_R$ | as above | as above |
| S1 | `binary_k5_msm` | $L_R$, 48,000 | 5; 2 | 1 | `dur0` to `dur5` (treat through node $j$, then stop); working model intercept + duration, identity link, unit weights; rows: the two coefficients only | intercept (47,113, `ec_msm.log`) | six R `ltmle` targeted fits, one call per plan, projected with the joint influence curves (`ltmle_msm/run_study.R` pattern) | **different estimator of a shared target**: `cleverly`'s pooled MSM fluctuation (`longitudinal/msm.py:32-44`) against projected per-plan TMLEs. Margins only; excluded from G-P. The shipped two-node projection study shows paired differences of 3e-4 (`ltmle_msm/replicates.csv.gz`), so parity is not expected |
| S2 | `categorical_k3` | $L_R$, 28,000 | 3; 3 | 1 | `low`, `high`, `respond`, `switch`, `mix`, `mixlast` | `high` (27,896) | `lmtp` `9996b04`, `lmtp_tmle` through `lmtp_9996b04_crossfit_adapter.R` with one fold; `mix` and `mixlast` through `lmtp_9996b04_policy_adapter.R` (four copies per unit) | margins: `cleverly` stratifies a label node on followers and `lmtp` pools with the arm in the design (`canonical_stochastic_categorical_ltmle.py:16-27`) |
| S2 | `categorical_k4` | $L_R$, 128,000 | 4; 3 | 1 | `low`, `respond`, `switch`, `mix`, `mixlast` | `switch` (126,713), `switch_vs_low` (96,085) | as above | as above |
| S2 | `categorical_k4_high` | (0.75, 0.1, 3.5), 108,000 | 4; 3 | 1 | `low`, `high` | `high` (106,415) | as above | as above |
| S2 | `categorical_k4_static` | (1, 0, 4.5), 124,000 | 4; 3 | 1 | `low`, `high` | `high_vs_low` (121,829) | as above | as above |
| S2 | `categorical_k5` | $L_R$, 116,000 | 5; 3 | 1 | `low`, `respond`, `mix`, `mixlast` | `respond` (115,291), `mixlast` (85,128), `mix_vs_mixlast` (83,950); the `mix` mean reports | as above | as above |
| S2 | `categorical_k5_static` | (0.5, 0.05, 3.5), 124,000 | 5; 3 | 1 | `low`, `high`, `switch` | `high_vs_low` (123,271), `switch` (119,056) | as above | as above |
| S2 | `categorical_k5_switch` | (0.5, 0.1, 3.5), 72,000 | 5; 3 | 1 | `low`, `switch` | `switch_vs_low` (68,013) | as above | as above |
| S2 | `categorical_k5_high` | (0.25, 0, 3.5), 64,000 | 5; 3 | 1 | `low`, `high` | `high` (63,602) | as above | as above |
| S2 | `categorical_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix` | `mix` (92,984) | as above | as above |
| S2 | `categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 5, identical realized assignment | `low`, `respond`, `mix`, `mixlast` | as `categorical_k5` | `lmtp_tmle` at `9996b04`: per-fold fluctuation on validation rows | **different estimator of a shared target** (section 5.5). Margins only. The cross-fitted calibration quantities are gated by the property cells of section 5.2 |
| S2 | `binary_policy_k5` | $L_R$, 76,000 | 5; 2 | 1 | `never`, `always`, `coin`, `coinlast` | `always` (75,504) | `lmtp_tmle` at `9996b04` with the policy adapter | `coin` is an all-policy plan, so it is gate G1, as `ey_regimen[mix]` is at two nodes (`canonical_longitudinal_sdr.py:139-142`); the others read margins |
| S3 | `sdr_binary_k3`, `_k4`, `_k5` | $L_R$, 4,000 / 16,000 / 76,000 | 3, 4, 5; 2 | 1 | as `binary_k*` plus `coin` | as `binary_k*` | `lmtp_sdr` at `9996b04` through `lmtp_sdr_adapter.R` with supplied ratios | margins; `coin` is G1 |
| S3 | `sdr_categorical_k5`, `sdr_categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 1 and 5 | as `categorical_k5` | as `categorical_k5` | the same | with fold-free known ratios the training-fold recursion equals `lmtp::cf_sdr` (`longitudinal-tmle.md:1007-1008`), so `mix` is G1 at one and five folds; the label and rule plans read margins |
| S3 | `sdr_categorical_k5_static`, `_switch`, `_high`, `_mix` | as the S2 companions | 5; 3 | 1 | as the S2 companions | as the S2 companions | the same | as above, one fold |
| S3 | `sdr_policy_k5` | $L_R$, 48,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `taper_vs_low` (42,420); the `mix` and `taper` means and `taper_vs_mix` report | the same | `mix` is G1; `taper` and the contrasts read margins |
| S3 | `sdr_policy_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `mix` (92,984), `taper_vs_mix` (93,227) | the same | as above |
| S3 | `sdr_policy_k5_taper` | (1, 0, 3.5), 76,000 | 5; 3 | 1 | `low`, `taper` | `taper` (74,816) | the same | margins |

The $n_\kappa$ values come from `ec_*_pilot.log` for $L_R$ and from `_x39/rev3/perq_law.log` and
`rev3/ec_taper_*.log` for the fallback laws. Each fallback companion carries the reference so that
its contrast rows exist. A companion adds one fit set per replicate, never a plan the scenario's
gated rows do not read.

The S1 property cells for `coin` and `coinlast` have no R `ltmle` pair, because `ltmle` takes no
stochastic intervention. Their comparator evidence is S2's `binary_policy_k5`.

**Parity gate (G-P), S1 `binary_k*` scenarios (B1).** For each estimand whose design-test RMS
targeting move, `ltmle (targeted) - ltmle (gcomp=TRUE)`, exceeds $10^{-4}$, the tolerance is
$\tau_{GP} = \max(0.01 \times \mathrm{RMS}_{\mathrm{design}}(\mathrm{move}),\ \texttt{PARITY\_FLOOR})$,
with `PARITY_FLOOR = 1e-6` declared absolute, five times the largest shipped two-node parity
difference of 2e-7 (`ltmle_regimen_adapter.R:66-67`). The design test fixes $\tau_{GP}$ per
estimand from the scenario's 400-replicate pilot and writes it into the declaration. The gate is
per replicate:

$$\max_{r \le R}\ \lvert \texttt{cleverly}_r - \texttt{ltmle}_r \rvert \le \tau_{GP}.$$

One replicate beyond $\tau_{GP}$ fails the gate, whatever R is. This matches the per-replicate form
of a matching-implementation claim, "numerical parity within declared tolerances"
(`roadmap.md:412`), and of the shipped range statement (`ltmle_regimen_adapter.R:66-67`). The page
publishes the RMS of the differences and the replicate of the maximum as a summary, never as the
gate. The design test lists every excluded estimand and why. G-P is a smoke gate on eight
replicates before declaration and a primary gate after the run. **G1** (the `coin` and `mix` rows)
takes the same form: $\max_r \lvert \texttt{cleverly}_r - \texttt{lmtp}_r\rvert \le 10^{-6}$.

**Replicates.** 1,200 per primary scenario unless the section 5.3 rule for truth and margins rows
raises it. Both gates are per replicate, so their reach over rare paths (a Q clip at the 1e-4
bound, a weight near the largest $1/p_{\min}$) grows with R.

**Sample hand-off (M6).** Rev 2 inherited `draw_and_fit`'s single frame
(`canonical_longitudinal_sdr.py:626` `pd.concat`, written as one `samples.csv.gz` by
`regenerate.py:855-921`). At X39's sizes that frame needs 76 to 550 GB in memory. Rev 3 archives
no raw sample:

- The Python phase draws, fits and writes the R input one chunk at a time, in replicate order: ten replicates per
  chunk at n at most 64,000 and five above it, so a chunk stays near 43 MB on disk and 0.75 GB in
  memory, as `samples-<scenario>-<chunk>.csv.gz`, the order `study_stream`
  (`study_harness.R:939-1001`) already reads. Data columns are written as integers. Probability,
  ratio and shift columns keep full float precision, because both sides must read the same bytes.
- The R phase reads a chunk, writes that chunk's rows and checkpoint, and deletes the chunk. A
  resumed run regenerates a missing chunk from its seeds, then checks its sha256 against the
  archive.
- The archive holds one summary row per replicate: the seed, n, the sha256 of the replicate's R
  input bytes, and its support diagnostics (followers per plan and node, the largest cumulative
  weight per plan, retention per node). That is about 1 KB per replicate.
- A declared raw subsample is kept: the first eight replicates of each scenario, the G-P and G1
  smoke set, written in full beside the archive.

Storage, from `_x39/rev3/store2.py` (one replicate at n = 64,000, K = 5, m = 3, with 146 columns:
the 36 data and probability columns, 30 ratio columns and 80 shift columns, all deterministic in
the history): 4.29 MB as gzip CSV and 74.8 MB as a float64 frame. The data and probability
columns alone are 1.3 MB gzip (`store.log`). Size is linear in n, so a replicate at 128,000 is
about 8.6 MB gzip and 150 MB in memory. The table bounds every scenario by the K = 5, m = 3 column
count at the scenario's own n (rev 3.1 scenario list, 1,200 replicates each).

| study | scenarios | replicates | rev-2 one-frame hand-off (review finding 6) | per-replicate archive | raw subsample | one chunk in flight |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| S1 | 4 | 4,800 | about 76 GB in memory | about 5 MB | at most 77 MB | at most 43 MB on disk, 0.75 GB in memory |
| S2 | 11 | 13,200 | about 330 GB | about 13 MB | at most 564 MB | the same |
| S3 | 12 | 14,400 | about 550 GB | about 14 MB | at most 485 MB | the same |

Keeping every raw replicate as gzip would need at most 12, 85 and 73 GB. S2 and S3 exceed the 30 GB disk
of a cloud session. Step 6 measures the Python parent's peak and the archive's disk size, and the
declaration states both.

**Comparator pins.**

| comparator | pin | image | studies |
| --- | --- | --- | --- |
| R `ltmle` | 1.3-0, tarball sha256 `fb31d0dd...848aad`, source commit `338c029d` (`canonical_ltmle.py:29-34`) | `cleverly-ltmle-reference:1.3-0`, unchanged | S1 |
| R `lmtp` | commit `9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9` (DESCRIPTION 1.5.5, a development commit), archive sha256 recorded by the Dockerfile at its first build; `origami` and `collapse` pinned by archive sha256 (section 3.4) | new `cleverly-lmtp:9996b04` on `rocker/r-ver:4.5.2@sha256:fd4ccdd3...` | S2, S3 |

### 5.5 The `lmtp` 9996b04 audit and the adapter decision

Read at both commits from raw.githubusercontent.com (`_x39/lmtp/`, `_x39/review/lmtp/`; the
reviewer's fresh fetch is byte-identical). The commit's file list and message were not readable
(GitHub API refused); the date and message come from `docs/references.md:681-686`.

| file | `f04a2b4` (1.5.4) | `9996b04` (1.5.5 in development) |
| --- | --- | --- |
| `R/tmle.R` | training ratios and weights (23-24); fluctuation on training rows (78-79); `fits[[time]]` is the full fit when `.return_full_fits` (50-54); returns `fits` as a list (100) | validation ratios and weights (23-24); fluctuation on the fold's validation rows (75-79), whose coefficient also updates the training rows' next pseudo-outcome (81); `fits[[time]] <- summary(fit, time, fold)` regardless of `.return_full_fits` (51); returns `rbindlist(fits)` (100) |
| `R/utils.R` | | adds `summary.SuperLearner` (107-113), a `data.table` of `time`, `fold`, `level`, `learner`, `risk`, `coef` |
| `NAMESPACE` | | adds `importFrom(origami,make_folds)`, `importFrom(collapse,fmean)` and `importFrom(collapse,fsum)` (reviewer's fresh fetch, `_x39/review2/lmtp/`) |
| `DESCRIPTION` | Version 1.5.4 | Version 1.5.5; `Imports` lists neither `origami` nor `collapse`, so the image installs both (section 3.4) |
| `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/make_folds.R`, `R/density_ratios.R`, `R/recombine.R`, `R/eif.R`, `R/checks.R`, `R/lmtp_control.R`, `R/shift.R`, `R/sl.R`, `R/lmtp_survival.R`, `R/print.R`, `R/tidy.R`, `R/contrasts.R` | | identical (only `R/tmle.R` and `R/utils.R` differ among the R files compared) |
| `rbind_depth` | already called at `f04a2b4` `R/tmle.R:15-16` | the same; the rev-1 concern is struck |

**Verdict.**

1. One fold: both commits fit the fluctuation on the same rows, so the estimate and the curve are
   the same at either commit. `lmtp_sdr` is the same code.
2. Five folds: `9996b04` targets each fold on its held-out rows, so each fold's validation score is
   zero and the stitched curve has mean zero, which `f04a2b4`'s training-fold update does not give
   (`roadmap.md:395`). It is still not the pooled update of Díaz et al. (2023, Section 5.2 Step 3)
   that `cleverly` runs. The cross-fitted pairs are labelled "a different estimator of a shared
   target" (`roadmap.md:419`) and read under margins.
3. **Decision: pin `9996b04` as the X39 comparator, through new 9996b04-specific adapters
   (section 3.4).** On merits, `9996b04` is the stronger witness for the one scenario where the
   commits differ (`categorical_k5_crossfit`): its curve is mean zero, and `f04a2b4`'s training-fold
   fluctuation is a construction upstream withdrew as a bug. The cost of the new adapters is R's
   unfluctuated plug-in, which `9996b04` no longer exposes. No X39 gate reads it: S2's
   `targeting_necessity` reads `cleverly`'s `untargeted_plugin`, and every S2 and S3 pair is read
   under margins or G1, never G-P. Recovering it by tracing `lmtp`'s internal `run_ensemble` inside
   its futures was rejected as fragile and as reaching past the comparator's own output.
4. **Gate G0** (local, before the declaration commit): the image builds, its version assertion
   (`lmtp` 1.5.5) passes, and its package list is written; `library(lmtp)` loads; every
   internal locator the new adapters call (`LmtpTask`, `cf_density_ratios`, `cf_tmle`, `theta_dr`,
   `get_folded_data`, `current_trt`) resolves; the `fits` structure guard passes; on one replicate
   of each one-fold scenario, the 9996b04 adapters and the shipped adapters on
   `cleverly-lmtp-crossfit:1.5.4` give byte-identical `estimate`, `std_error` and per-unit curves,
   and the two images' versions agree on every package both load; on one five-fold replicate, each
   fold's validation-row score is zero to `1e-8`; and one replicate at each scenario's n records
   the R peak memory, from which the runner's worker count is
   set so that workers times peak stays inside the container. **Fallback, declared now:** if the
   image fails to build or its version assertion fails, or a locator, the guard, the one-fold
   identity or the validation-score check fails, the row pins
   `f04a2b4` (`cleverly-lmtp-crossfit:1.5.4`) with the shipped adapters and the training-fold label,
   records `9996b04` as audit-only with the failing check, and the declaration commit states it
   before any run.

### 5.6 Declared red-cell reading, gates, bounds and budgets

**Publication policy.** Each study registers under `reporting` with its gated cells listed in its
design test as merge-blocking, as `longitudinal-sdr` does (`canonical_longitudinal_sdr.py:56-61`).
`test_long_horizon_design.py` fails if any listed gated cell is red.

**Declared red-cell reading** (in each study module's docstring before the declaration commit;
AGENT-BRIEF "Reading a red calibration row").

| red cell | reading |
| --- | --- |
| a primary truth row, a G1 row, a failed G-P gate | blocks the merge; diagnosis. A defect is fixed and the run repeats under a fresh declaration. G-P and G1 fail on one replicate beyond tolerance |
| a paired margins row | diagnosis. If it reads as the stratified-versus-pooled design difference (one fold) or the pooled-versus-per-fold update (five folds), it gets an owner row declared before any re-run |
| a calibration positive | finite-sample only when its 99 percent SE-ratio interval contains 1, its coverage interval contains 0.95, and the diagnosis finds no defect. Then it goes to an owner row. Any other red calibration row is a defect suspect: diagnose, fix, re-run. An unfixed defect never ends as an owner row |
| a control that passes | a design defect. Fix the control or the law under a fresh declaration, never by buying replications or lowering its floor |
| a `support_loss` or `learned_mechanism` cell | reporting; no verdict. The page states the measured values beside the exact-law prediction (section 5.2). The two-sided tripwire of section 5.2 makes a cell a defect suspect |
| a recorded fitting failure | accounted by RM39b2's `require_accounted` under `FAILURE_BOUND = 0.01` (`RM39b2-plan-rev3.md` section 6) and the module's declared clause tree. A cell over the bound is red and diagnosed |

No budget, margin, law, learner, fold count or seed moves after a verdict is seen, except under the
red-cell rule's diagnosed-defect route with a fresh declaration commit.

**Bounds per cell.**

| cells | `g_bounds` | check |
| --- | --- | --- |
| gated calibration, primary scenarios (both sides), bias families, root-n, power, band, overfitting, `learned_mechanism` | `(1e-8, 1)` | the design test asserts that the exact minimum cumulative follow probability over every followed support point of every plan of the cell's law is at least $10^{-6}$ (smallest: $4.1 \times 10^{-6}$, `mix` paths on $L_R$ at K = 5, m = 3; on the fallback laws $8.0 \times 10^{-6}$, `mix` on (1, 0.05, 3.5)), so the binding share is exactly zero. `learned_mechanism` records the binding share of its estimated mechanism |
| `support_loss` `__default_bounds` cells | `(0.01, 1)` (the `LTMLE` default, `utils/bounds.py:36`) | the page states the exact binding share per node beside the measured one (K = 5 on $L_R$: 1.5 % of `always` paths and 13 % of `coin` paths at m = 2; 4.3 % of `high` paths and 62 % of `mix` paths at m = 3, `ec_5_*_pilot.log`) |
| `support_loss` `__no_bounds` cells | `(1e-8, 1)` | as the gated cells |
| exact witnesses on the censoring-witness law $L_C$ | `(1e-12, 1)` | the exact frame needs it (section 4.2); no sample is drawn |

**Budgets.** Python seconds per cell replicate scale from rev 2's calibration budget (0.945, 1.165
and 0.816 s per cell replicate for S1, S2 and S3), times the ratio of the cell n of rev 3.1 to that of rev 2, cell by cell. R CPU-h use the review's unit model: per replicate, n times K
times plan units, where a label or rule plan is 1, a policy plan 4 (four copies), five folds 4 times,
and `ltmle` 2 calls per plan in the `binary_k*` scenarios and 1 in the MSM scenario. Units are
normalized at n = 60,000 (S1) and 64,000 (S2, S3). CPU-h per unit come from the review's minimal
budget: 1.44 to 2.88 (S1), 1.85 to 2.56 (S2), 1.63 to 2.31 (S3). Step 6 replaces every estimate with
a measured one, including the per-replicate `cf_density_ratios` time (minor 5).

| scenario units, rev 3.1 | S1 | S2 | S3 |
| --- | --- | --- | --- |
| per scenario | k3 1.6, k4 8.5, k5 50.7, msm 24 | k3 15.8, k4 88, k4_high 13.5, k4_static 15.5, k5 90.6, k5_static 29.1, k5_switch 11.2, k5_high 10, k5_mix 37.5, k5_crossfit 362.5, binary_policy 59.4 | b3 1.5, b4 8, b5 47.5, cat5 90.6, cat5_crossfit 362.5, cat5_static 29.1, cat5_switch 11.2, cat5_high 10, cat5_mix 37.5, policy 33.8, policy_mix 67.5, policy_taper 29.7 |
| total (rev 3: 96.8 / 330.5 / 345.8; rev 2: 156 / 434 / 441) | 84.8 | 733.1 | 728.9 |

The Python rows scale rev 3's figures by the ratio of summed n times K times fitted plans (five
folds count 5) over the cells or scenarios of each row. The family rows without a per-study split
were scaled as one total.

| phase | where | S1 | S2 | S3 | total, CPU-h |
| --- | --- | ---: | ---: | ---: | ---: |
| F2 calibration pilots, 3,200 replicates per arm (16, 17, 32 arms) | cloud, Python | 7 | 23 | 22 | 52 |
| bias pilots (1,000 per positive), truth-row pilots (400 per scenario), overfitting pilot | cloud, Python | | | | about 80 |
| property: calibration at provisional R = 6,000 | cloud, Python | 13 | 43 | 42 | 97 |
| property: every other family | cloud, Python | | | | about 185 |
| **cloud total** | | | | | **about 415** (about 575 if every study's R reaches the 16,000 ceiling) |
| primary Python phase, 1,200 replicates | local | 5 | 25 | 25 | 55 |
| R phase, 1,200 replicates | local, Docker | 122 to 244 | 1,356 to 1,877 | 1,188 to 1,684 | 2,666 to 3,805 |
| smoke and gates G0, G-P, G1, R memory probe | local | 3 | 8 | 9 | 20 |
| **local total** | | | | | **about 2,740 to 3,880** |

Cloud: about 415 CPU-h, about 104 hours on four cores. A background command stops at two hours,
so the phase resumes about 52 times through RM39b2's per-replicate checkpoints (Q11). Rev 3
budgeted about 290. The rise comes from the m = 3 cells and scenarios at K = 4 and 5. Rev 3 ran them at 64,000 or
less; rev 3.1 runs them at their own criterion n, up to 128,000. Local: about
2,740 to 3,880 CPU-h, against rev 3's 1,350 to 1,970. That is 7 to 10 days of wall time on 16
workers, or 28 to 40 days if G0's memory reading limits the VM to four workers. The two
`*_k5_crossfit` scenarios at 116,000 are 725 units, about half of the R phase. Under the
best-option rule none of these numbers lowers a replicate count, a sample size or the law.

## 6. Docs

Every reader-facing edit follows the STE rules of `CLAUDE.md` and the documentation procedure of
`docs/development/contributing.md`. After the edits: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` rows in `tests/prose-report.md`, and
`nox -s docs`.

| page | change |
| --- | --- |
| new `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md` | the S1 page: what was compared, accuracy, the R `ltmle` pairing, G-P, the MSM projection pairing with its label, properties, measured values, limits, the section 2.5 table, and the section 5.1 criterion, the fallback rule and the law of each cell with its arm-probability range and exact diagnostics |
| new `.../long-horizon-categorical-longitudinal-tmle.md` | the same for S2, with the cross-fitted label, the section 5.5 audit summary, the missing R initial and its reason, the per-cell law (stating which three-level cells rest on a fallback law, and that only the K = 5 `high` mean and the band rest on the near-randomized (0.25, 0, 3.5)), and the `support_loss` reading with its two-sided tripwire |
| new `.../long-horizon-sequentially-doubly-robust-estimation.md` | the same for S3, including the node-alternating multiply robust patterns, the `OracleOffsetGLM` arms (a fitted regression with an oracle offset, one plan per call), and the declared both-wrong controls |
| `.../method-evidence/index.md`, `.../validation-grid.md` | three entries; grid counts derive from committed results |
| `.../method-evidence/red-cells.md` | only if a declared route produces an owner row |
| `docs/technical-reference/longitudinal-tmle.md` | evidence table (1296-1312): three rows and the new count (1310). A "Several decisions" subsection under "Validation issues special to this method" (1245): the weighted exact realization, the tail criterion and why it fixes n, the default bound at K = 5 with three levels, and the consistency-versus-interval table. The SDR contract (979-991): one row to the K-node evidence. Known stochastic policies (212-348): the K-node link |
| `docs/technical-reference/evidence.md` | the longitudinal table (362-383): a K-node row naming the oracle, the section 4 witnesses and the three studies; the end-of-study row at 378 and the SDR row at 380 point to the K-node evidence |
| `.../sequentially-doubly-robust-estimation.md`, `.../ordinary-categorical-longitudinal-tmle.md`, `.../cross-fitted-categorical-longitudinal-tmle.md`, `.../stochastic-categorical-longitudinal-tmle.md`, `.../ordinary-end-of-study-longitudinal-tmle.md` | each Limits row that says "two nodes" links the K-node page |
| `tests/e2e/test_ltmle.py:236` | the docstring sentence "every oracle law in this repository has two nodes" becomes false; rewrite it to name the K-node oracle |
| `docs/technical-reference/index.md` | the longitudinal row gains the three studies |
| `docs/development/method-benchmarking.md` | the `lmtp` row at 173: the `9996b04` audit verdict (with the NAMESPACE diff), the adapters, the image's extra packages, and which studies pin which commit. The per-scenario n of the primary driver and the chunked sample hand-off, in the section on study records |
| `docs/references.md` | the `lmtp` entry (681-686) gains the audited `9996b04` lines and the pin. The v4 locators of section 2 and their numbering caveat (Q1) |
| `docs/user-guide/longitudinal.md` | near line 52 and line 286: the evidence covers 3 to 5 decisions with censoring; below the regime the evidence pages name, weak support at later nodes gives standard errors that the measured SE ratio shows as short, and the page quotes the measured coverage beside it (section 5.2; the exact law predicts near-nominal coverage there); the default `g_bounds` binds at K = 5 with three levels; read `diagnostics.support()` |
| `docs/roadmap.md` | delete X39 (652-670) and its milestone row (216); rewrite the "first beta is ready" bullets (279-284) to link the three pages; fix every `x39-longitudinal-evidence` and `X39` reference |

## 7. Order of work and dependencies

| step | work | where | depends on |
| --- | --- | --- | --- |
| 1 | oracle module (with $\gamma_C$), estimator-side plans, the bridge witness | cloud | nothing |
| 2 | section 4 witnesses and mutations, every one with `n_folds=1`; the K = 5 refusal tests | cloud | 1 |
| 3 | design test: the section 5.1 law assignment on $D^*$ and $D_\infty$, every cell and scenario n, the section 5.3 control picks (including the S3 controls), the witness shifts on $L_C$, then the F2, bias, truth-row and overfitting pilots and the sizing floors. A pilot above n = 8,000 runs only when no study runs on the same machine, after a one-fit memory check | cloud, background, checkpointed | 2 (the curve-equals-`eif()` witness passes before any pilot is read) |
| 4a0 | per-scenario n in the primary driver (`StudyRecord`, schema validation, manifest, `draw_and_fit`), and the chunked sample hand-off with its per-replicate archive; tests that a single-n record and a one-chunk run behave as today | cloud | nothing; reviewed in step 5 |
| 4a | study modules (primary), registration, R runners, the two 9996b04 adapters, the `9996b04` Dockerfile | cloud (R written, never run there) | 3, 4a0 |
| 4b | property modules on RM39b2's `fit_properties`, with the rev-3 clause trees | cloud | 3 and **the RM39b2 merge** |
| 5 | Opus high pre-queue design review, including the 4a0 harness change | plans repo | 4a0, 4a, 4b |
| 6 | local smoke: G0, G-P on eight replicates, G1 on three, R timing and memory of one replicate per scenario, `cf_density_ratios` time, the paired SDs for margins sizing, the Python parent's peak and the archive size | local queue | 4a, 5 |
| 7 | declaration commit: laws per quantity, n per cell and scenario, R, $\tau_{GP}$ per estimand, margins, control picks, seeds, red-cell route, bounds, budget, storage | branch | 6, RM39b2 merged, `origin/main` merged |
| 8 | property phases | cloud, checkpointed | 7, X32a merged |
| 9 | primary and R phases with `--skip-properties` | local queue | 8 |
| 10 | post-run review, docs, prose ledger, `nox -s docs`, PR | cloud | 9 |

**Dependencies on other rows** (TRACKER.md at plans `bf5be99`):

| row | state | effect on X39 | X39 waits? |
| --- | --- | --- | --- |
| RM39b2 (property-loop resilience) | IN PROGRESS (row 0; rev 2 merged #49, rev 3 delta `RM39b2-plan-rev3.md`; implementing on `claude/rm39b-2cuzj7`) | brings `fit_properties`, failure accounting, the property checkpoints (`RM39b2-plan.md:403-404`), the per-family clause trees and `FAILURE_BOUND = 0.01` (rev 3 sections 5 and 6); on main today `_property_artifacts` has "no cache, no checkpoint, no record" (`RM39b2-plan.md:71`) | **yes, hard**: steps 4b, 7 and 8. The cloud property phase (about 73 hours, about 36 resumes) does not start without resumable checkpoints |
| X32a | implementing, fourth declaration (row 12b) | changes `sequential.py`; promises end-of-study fits bit-identical (`X32-plan.md:131`) | steps 1 to 7 do not wait; 8 and 9 do. If X32a merges after step 6, re-run the eight-replicate smoke at the merged head and compare byte for byte |
| X22, X33 | X22 waits for X32; X33 not merged | defaults bit-identical (`roadmap.md:217`) | no; the X39 smoke artifacts become their determinism witness |
| X19 | implementing | shared engine through `ipsi.py` | no; merge `origin/main` before step 7 |
| X38, X46 | not started | X46 reuses the X39 laws and the covariance controls | no |
| X4 (SDR) | merged | the SDR engine | no |

## 8. Open questions

| # | question | answer |
| --- | --- | --- |
| Q1 | Are the theory locators settled? | Yes, except one caveat. Section 2 cites the first-hand checks of `X39-sources.md`. Díaz et al. is cited at arXiv v4 numbering, because the JASA text is paywalled; the supplement's matching Lemma 1, Lemma 3 and Theorem 3 headings suggest the journal numbering is unchanged, and the pages say so. Published page numbers (849, 853, 854) come from `docs/references.md`. Rotnitzky et al. and Luedtke et al. have no published version, so the pages cite the arXiv versions named |
| Q2 | Pin the development commit `9996b04`? | Yes, through the new adapters and the rev-3 image, behind G0, with the declared fallback to `f04a2b4` (section 5.5) |
| Q3 | Re-point the shipped two-node cross-fitted studies to `9996b04`? | No. No result-determining change touches them, and their pages label the training-fold construction |
| Q4 | Survival or competing-risk curves over 3 to 5 nodes? | No. The row names end-of-study studies (`roadmap.md:654`); X14 and X32 own curves |
| Q5 | Gate static plans at K = 5 on the realistic law? | Binary: yes. With $N_{\max} = 128{,}000$ the `always` mean (75,504) and `always_vs_never` (34,500) are gated on $L_R$. Three levels: no; `high` needs 4.2 million rows on $L_R$. The K = 5 `high` mean is gated on (0.25, 0, 3.5), `high_vs_low` on (0.5, 0.05, 3.5), and the K = 4 ones on (0.75, 0.1, 3.5) and (1, 0, 4.5), each the most depleted grid law that admits it (section 5.1). The static top plan on $L_R$ is a `support_loss` reporting cell with an exact-law prediction and a two-sided tripwire |
| Q6 | Three studies? | Yes. One `reference` per study record (`method-benchmarking.md:205-208`) |
| Q7 | Which contrast carries the covariance control? | `policy_vs_policylast`, "stop the policy at the last decision". Rev 1's `switch_vs_always` carries no covariance: exact corr at most 0.011 at every K and arm count |
| Q8 | How many independent pilot arms? | One stream of 3,200 replicates per gated arm, read through the study-level random-effects posterior (section 5.3) |
| Q9 | May X39 declare before X32a merges? | Only with the byte-identity smoke at the merged head |
| Q10 | Per-scenario n? | **Decided by the user: (a).** Each scenario runs at its own criterion n (section 5.4); the harness change is step 4a0 |
| Q11 | Where does the property phase run? | **Decided by the user: the cloud**, with RM39b2's per-replicate checkpoints (RM39b2 rev 3 is a hard dependency). About 415 CPU-h, about 104 hours on four cores, about 52 resumes (section 5.6). The property artifacts come from the declared, pushed head that the local `--skip-properties` run reuses |
| Q12 | Raise $N_{\max}$ to 128,000? | **Decided by the user (rev 3.1): yes.** Every quantity that $L_R$ admits at $n \le 128{,}000$ runs on $L_R$; the others run on their own fallback laws (section 5.1). Feasibility is in the section 5.1 table: Python fits at 128,000 in about 1.3 GB per fit set; the R peak is unmeasured here, and G0 sets the worker count or stops a scenario whose one replicate exceeds 15 GB, without lowering n |
| Q13 | The rev-2 "corr at least 0.5" requirement of the covariance witness | **Decided by the user (rev 3.1): inflation at least 1.3** is the declared criterion, fixed before any run. Corr was a rev-2 design proxy; inflation is the SE ratio the `inflated_se_control` reads (section 4.2). On $L_R$: inflation 1.361 to 1.400, corr 0.480 to 0.537 |

## 9. Commands behind the rev-2, rev-3 and rev-3.1 numbers

Rev 2: all run from `/home/claude/cleverly-beta-plans/_x39` with
`P=/home/claude/cleverly-tmle/.venv/bin/python`, exit status 0, outputs redirected to the named log.

| command | log | gives |
| --- | --- | --- |
| `$P exactcrit.py K m s c0 B` for K in {3, 4, 5}, m in {2, 3}, on $L_R$ (0.1, 3.5, 1.0) and the rev-2 milder laws | `ec_{K}_{m}_pilot.log` ($L_R$), `ec_{K}_{m}_decl.log` (milder) | $\sigma$, $\kappa$, $n_\kappa$, minimum cumulative probability, binding share, effective fraction, pair correlation and inflation. Check: `high` at K = 5, m = 2 gives $\psi = 0.8242$, $\sigma = 3.552$, $\kappa = 4{,}720.0$, matching `truth_5_2.json` and the reviewer's `tail3.log` |
| MSM coefficients (`exactcrit.msm`) | `ec_msm.log` | $n_\kappa$ of the projection at K = 3, 4, 5 on both binary laws |
| `$P lawscan.py lawscan.jsonl` and `$P lawscan.py lawscan_lowB.jsonl 0,0.25` | `lawscan.log`, `lawscan_lowB.log` | the grid, 45 laws times 6 (K, m) |
| `$P oraclecurve.py K m s c0 B plan n,... reps` | `oc_test.log`, `oc_L2.log`, `oc_L3.log`, `oc_R3.log` | the oracle-curve table of section 5.1 |
| `$P emptycells.py m s c0 B plan n,...` | `emptycells.log` | rev-1 finding 13 |
| `$P sizing2.py`; `$P sizing3.py` | `sizing2.log`, `sizing3.log` | the bias, root-n, band and truth-row pass-probability tables |
| `OMP_NUM_THREADS=1 $P timing.py`; `$P mem.py` | `timing.log`, `mem.log` | fit-set seconds and memory at n = 8,000 |

Rev 3: run from `_x39/rev3/` with the same interpreter, `OMP_NUM_THREADS=1`, exit status 0 (each
log ends with `exit 0` where the command wrote one).

| command | log | gives |
| --- | --- | --- |
| `$P ../exactcrit.py 5 2 0.1 3.5 1.0 low dur1 dur2 dur3 dur4 dur5` | `ec_5_2_R_dur.log` | duration-plan $n_\kappa$ on $L_R$ (`dur1` 154,599), minor 1 |
| `$P ctl.py 5 m 0.1 3.5 1.0 n`; `ctl2.py`, `ctl3.py`, `ctl4.py`, `ctl5.py`, `ctl6.py` with the same law, m = 2 at 60,000 and m = 3 at 48,000; `ctl5.py 5 3 0.0 3.5 0.25 24000 ...` | `ctl_5_*_R.log`, `ctl2_5_*_R.log`, `ctl3_5_*_R.log`, `ctl4*_5_3_R.log`, `ctl5*_5_*.log`, `ctl6*_5_3_R.log` | the both-wrong candidate displacements of section 5.3 |
| `$P mut.py 5 3 0.1 c0 1.0 intercept` for $c_0$ in {3.5, 1.5}; `$P mut.py 5 2 0.1 0.5 1.0 intercept`; `GLO=1e-12 $P mutg.py K m 0.1 3.5 1.0 4 {GLM,intercept}` | `mut_*.log`, `mutg_*.log` | the $c_t \equiv 1$ shifts of section 4.2 |
| `$P sizing4.py 200 3200`; `$P sizing4.py 200 1600`; `$P sizing4.py 20` | `sizing4_3200.log`, `sizing4_1600.log`, `sizing4_smoke.log` | F1, F2 and their operating characteristics |
| `$P store.py 64000`; `$P store2.py 64000` | `store.log`, `store2.log` | per-replicate R input size |
| `$P perplan.py 5 3` | `perplan.log` | one-plan calls equal the joint call |

Rev 3.1: from `_x39/rev3/`, the same interpreter and settings.

| command | log | gives |
| --- | --- | --- |
| an inline scan of `../lawscan.jsonl` and `../lawscan_lowB.jsonl`: per (K, m) and quantity, the $L_R$ failures at 128,000, then the grid laws ordered by node-K effective fraction of the static top plan, first admitting law | `perq_law.log`, `k53_order.txt` | the fallback-law table of section 5.1 |
| `$P ../exactcrit.py 5 3 s c0 B low mix taper` on the first laws of `k53_order.txt` | `ec_taper_{s}_{c0}_{B}.log` | the `taper` and `taper_vs_mix` fallback laws (not in the lawscan plan set) |
