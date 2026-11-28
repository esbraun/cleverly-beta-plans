# X6 plan: continuous-time survival and competing risks, parts (a) to (f)

Rev 7.1, 2026-11-25 (revs 1 to 3 on 2026-11-13, rev 4 the same day, rev 5 on 2026-11-14, revs 6 and 7 earlier on 2026-11-25). Planner: cloud thread "Add continuous-time survival and
competing risks" (jceyf4). Code cited at cleverly-tmle `d25c4631` (main after X91 part G, #636), except the part (e)
sections of revs 6 to 7.1 (3.5, 4.5, 5.7, 7.5), which cite `a5d13ce6` (main after X70 (b2), #694, and PR D). The
roadmap row is `docs/roadmap.md:799-819`. This plan stands alone: a reviewer or implementer needs no
other file, but every claim names the file it rests on.

**[derivation]** marks this plan's own reasoning. **[relayed]** marks a source statement that a
first-hand reading recorded in the plans repo and that I did not re-read here. No PDF is in the
cloud container; the first-hand reading of R0 to R5 is `rows/X6/sources.md` (section 0.3).

## Summary

| part | what ships | study | where it runs | PR, in order |
| --- | --- | --- | --- | --- |
| (c) result methods | `curve()`, `contrast()`, `ratio()`, `rmst()`, `rmtl()`, `to_dict()` and `evalue`; restricted means enter the targeted vector through `restricted_horizons=` | new `continuous-survival-functionals` (risk ratio, RMTL, RMST, pointwise risks of that fit, band) | cloud (about 16 CPU-h) | C, first |
| (a) early-time SE | (a1) on both paths: the diagnosis and three support floors for risks and RDs. Eric chooses the default (8.1): **if S**, the IC variance raised to PV in sparse cells, applied to every stored and derived estimate, by rev 3's ship rule; **if IC**, the shipped interval unchanged. (a2), a corrected first-quartile interval, stays open | new `continuous-survival-variance` (held-out laws, a mild misspecification, 500 and 1,000 units); if S, `continuous-time-survival` and C's study regenerate | if S: about 90 CPU-h with margin, cloud, plus the regeneration (about 100 CPU-h, local); if IC: about 25 CPU-h, cloud | A, second |
| (b) one cause, three causes | studies only, plus the support rule's `causes == 2` condition lifted | new `continuous-survival-causes` | cloud (at most 50 CPU-h) | B, third |
| (d) bootstrap | `n_bootstrap=` full-refit bootstrap (percentile and BCa), copies of a unit in every fold; in sample gated, cross-fitted reported and experimental | new `continuous-survival-bootstrap` | local, about 2,300 to 3,500 CPU-h; scheduling is Eric's call (8.4) | D, fourth |
| (f) `concrete` comparator | three paired cells against `concrete` 1.0.5 pinned by the CRAN archive tarball's checksum | comparator phase of `continuous-time-survival` | local R, never blocks | F, fifth |
| (e) time-varying treatment and covariates | the continuous-time TMLE of Rytgaard, Gerds and van der Laan (2022), with competing causes as a natural extension (R1 read): static regimes and deterministic rules (8.10, decided by the planner); visit-indexed nodes targeted backward, every row tilted with the slot weight (3.5) | new `continuous-time-longitudinal` | local (about 80 CPU-h, 120 with margin, 5.7) | E1 (engine, experimental) then E2 (study), 7.5; X70 (b2) merged (#694) |

Linear-remainder verdict: **not exposed** in any part (2.7).

## Rev 7.1 changes

The reviewer's re-check of rev 7 (`plan-review-e.md`, "Re-check of rev 7", plans `5c423b1`)
confirmed B1, B2, B3 and S1 and found one blocking item, R7-1, in rev 7's visit bound, plus two small
points. Rev 7.1 changes only those places. Code is still cited at `a5d13ce6`.

| finding | change | where |
| --- | --- | --- |
| R7-1: $K_r$, read from the data, is a truncation of the estimator rather than a model restriction; C15 would fire in the fold that holds out the one unit with the most visits, so most default cross-fitted fits would refuse | the cap $K^*_r$ is the largest $K$ at which every outer training fold holds at least $m = 5$ units that followed $r$ through visit $K - 1$ and visit a $K$-th time before $\tau_K$. Visits after $K^*_r$ are ignored: their rows merge into segment $K^*_r$, whose only exits are deaths, so no exit gets probability zero. The fit targets $\psi^{(K^*)}_r$ (the regime at baseline and the first $K^*_r$ visits, natural treatment after them), and $\lvert\psi^{(K^*)}_r - \psi_r\rvert \le P^{G_r}(N^v(\tau) > K^*_r)$. The record keeps $K^*_r$ and the estimated weighted share past it. W2 warns above 0.05, and the label is experimental above E2's measured share. C15 now fires only when $K^*_r < 1$. New T-e23 (one unit holds the maximum) and T-e24 (the target statement checked exactly on PL2) | 3.5.2, 3.5.3, 3.5.9, 3.5.10, 3.5.12, 4.5 |
| re-check 2: at node 0, T-e9 (b) evaluates $\nu_0$ at $s_0 = 0$, an empty saturated cell, so it fails by an error rather than by a numeric miss | (b) also runs at node 1, where $s_1 = 1$ against $u = 2$ is a numeric miss | 4.5 |
| re-check 4: under cross-fitting a stitched held-out visit jump can reach one where the fold's training rows all visited | "every row at risk visits" is judged on the pooled pass's full-sample rows, per fitted row and time | 3.5.4, 4.5 |

## Rev 7 changes

The independent review of rev 6 (`plan-review-e.md`, plans `bcbeeda`, "implement after fixes")
found three blocking and nine should-fix findings, plus nine notes. Rev 7 applies all of them. B1
and B2 had to be fixed before E1's code starts, and B3 before E2's declaration. The coordinator took
the planner's recommendations on 8.10 to 8.12 as planner decisions on 2026-11-25, and they are
recorded as such, not as the owner's. Code is still cited at `a5d13ce6`.

| finding | change | where |
| --- | --- | --- |
| B1: the written weight gives the factual tilt | node $k$ tilts every row's slot curve with the slot weight $\tilde h_k$ (the earlier indicators, $1/\pi$ of the regime's level at visit $k$, censoring at the slot history); the visit-$k$ indicator enters only the score, as X70's weighted walk keeps its ratio in the loss weight (`hazard.py:3030-3031`). New T-e16b: the factual direction must miss the truth by more than 1e-3 | 3.5.3, 3.5.6, 4.5 |
| B2: no exact law has random visits at two nodes or two visit times | law PL2: random visits possible at times 1 and 2, deaths at 1, 2 and 3, targets 2 and 3, $2^{17}$ rows, with a test-only weight seam as the declared fallback. T-e1, T-e2a/b, T-e9 and T-e16b run on it. New mutations: the continuation at $s_k$ for $u$, the first bin started at $s_k$ (T-e9); node $k - 1$'s soft outcome from node $k$'s initial curve (T-e9b); the pass stopped at node 1 (T-e9c) | 4.5 |
| B3: `outcome_correct` is gated though its continuation is approximate | reported, with the pilot's bias stated; the repair of slot values rests on T-e8. No law with time-dependent confounding keeps the continuation exactly in a main-terms library. Gated primary rows: 60 (were 72) | 5.7 |
| S1: the $S_k = 0$ guard and visit-jump clipping | guard $Z_k(u) = v^p_v(u)$, which makes the per-term reductions and T-e2a's control hold. A visit jump of exactly one only where every at-risk row visits; elsewhere bounded at $1 - $ `JUMP_BOUND` with the death-jump warning and label. New T-e2d and T-e22 | 3.5.4, 3.5.5, 4.5 |
| S2: the history window is an unstated model restriction | stated on the fit and in the docs, in the words of X70's `markov_restriction` (`longitudinal/data.py:248-269`); `time_varying` may carry user-built summaries; the treatment design excludes $A(s_k)$. T-e3 runs X70 with `markov_order=0`, a floor that binds in neither engine and the same held-cell handling | 3.5.3, 4.5 |
| S3: T-e5 cannot hold to 1e-10 as written | saturated learners and `variance="influence_curve"` for 1e-10; with Cox learners, the plug-in and the IC at fixed hazards to 1e-10 and the targeted estimates within $2 s_n$ | 4.5 |
| S4: folds by unit | outer and inner folds assigned per unit; new T-e21 with a row-level-fold mutation | 3.5.3, 4.5 |
| S5: the family is sized at coverage 0.94 | per-row $R$ from the pilot's plug-in coverage and SE ratio (pass probabilities recomputed: 0.786 at 0.92, 0.958 at 0.925 at $R = 2{,}400$), a declared response for rows below 0.925, and a reported calibration reading at the sparsest gated row | 5.7 |
| S6: (a1)'s floors do not transfer | part (e)'s own `LONGITUDINAL_REL_SD` and share window from E2's floors file, valid only over the range E2's rows reach; a high SE ratio at a calibration row under the approximated continuation is declared the expected direction | 3.5.7, 3.5.9, 5.7 |
| S7: gaps in the refusals | C14 (more than two treatment levels), C15 (a node with rows but no follower's next visit, per fold), W1 (few full-regime followers at the last target) and a support condition on them; the visit bound $K_r$ | 3.5.2, 3.5.3, 3.5.9, 4.5 |
| S8: `plug_in_control` may be unable to fail | the omit-$L$ plug-in limit is computed on one large draw before the declaration, and $L$'s coefficients are tuned until the day-30 bias is at least 0.5 SD; the control then fires with probability above 0.999 | 5.7 |
| S9: the stopping tolerance in the exact tests | `tol=1e-10`, below the 1e-6 detection margin | 4.5 |
| N1 | $G$ held fixed during the pass, $N$ counted per regime before it, $\hat\sigma$ from the initial pass; the running-total rule named as an alternative | 3.5.6 |
| N2 | none needed (the IC-only variance is confirmed) | |
| N3 | rules are read at decision visits only (`decision=`) | 3.5.1, 3.5.2 |
| N4, N5 | X70 gets the visit × previous-treatment column in `ltmle_daily`; E1's smoke measures the `cont_cf` and 30-node X70 fit times and the peak memory, and E2 waits for it | 5.7, 7.5, 8.12 |
| N6 | T-e12 also runs on a stub node problem | 4.5 |
| N7 | one sentence: the order of $A$ and $N^c$ agrees with X70's `include_current` | 3.5.4 |
| N8 | C7 is an implementation gap, citing X70's known policies | 3.5.2, 8.10 |
| N9 | the section 5 preface: coverage above 0.99 is reported, not failed (`registry.py:42-43`, `performance.py:225`) | 5 preface, 5.7 |
| 8.10 to 8.12 | decided by the planner (2026-11-25): rules in scope, and a red rule row keeps only rules experimental; E1 merges first; E2 runs locally ahead of the bootstrap runs once E1's smoke has measured the fit times. The conditionals on them are removed. The local run estimate moves to 15 to 23 hours at the local machine's measured speed (progress, 2026-11-24) | 1.1, 1.2, 3.5.2, 4.5, 5.7, 7.5, 8 |

## Rev 6 changes

X70 (b2) merged (cleverly-tmle #694), so rev 6 writes part (e)'s detailed plan, as rev 5's 3.5
promised. Code is cited at cleverly-tmle `a5d13ce6` (main on 2026-11-23) in the rewritten sections.
Nothing outside part (e) changes, except the cross-references listed.

| change | where |
| --- | --- |
| the code plan: counting-process long format and its relation to `ContinuousSurvivalData`; static regimes and (if 8.10) deterministic rules; the refusal table; the nuisances (cause, visit and censoring intensities with delayed entry, treatment at every visit, the binned continuation $Z_{t,L(t)}$; the law of $L$ never modelled); the order within a time, with X70 (b2)'s order verified at file:line and the shift map; the clever covariates and the EIF as one multinomial cell per time; the backward walk and its stopping rule against §7.3; the IC variance; the block walk; support labels; modules; the coverage table | 3.5 |
| three design choices with reasons: visit-indexed nuisances (supplement display (17)), the binned continuation (X70 2.5.3), one backward pass (node-specific fluctuations make §7.3's iteration unnecessary) | 3.5 preface |
| the switched variance does not carry over: the covariate term's predictable variation needs the law of $L(s)$, which the method avoids; estimates report the IC variance and take (a1)'s `variance_rel_sd` floor | 3.5.7 |
| tests T-e1 to T-e20: point law PL with a random visit, X70 agreement on law (M), the reduction to the baseline engine, a mutation or a control for every term that vanishes somewhere | 4.5 |
| the study: laws CT and CT-day, cells, 72 gated primary rows (60 without rules) and two calibration rows at $R = 2{,}400$, double-robustness cells, an X70 paired reading, no R comparator, about 80 CPU-h (120 with margin), local, red-cell readings declared | 5.7 |
| PR E splits into E1 (engine, experimental) and E2 (study) | 7.5 |
| owner questions 8.10 (rules), 8.11 (merge E1 first), 8.12 (where E2 runs) | 8 |
| cross-references: Summary row (e); 1.1 (e); C7 in 1.2 points at 3.5.2; 2.5's "not verified here" now cites 3.5.4; 7.1 row E; 7.2 X70 | those places |

## Rev 5 changes

Review 4 (`plan-review-4.md`, "amend then implement") found R4-1: the implementable choice is S
against the IC, not S against IC × $k$, and 8.1 left out the supported median and upper-quartile
rows, where S helps. The coordinator has put S against the IC to Eric, recommending S. Rev 5 writes
both paths so that either answer can be implemented without another revision.

| finding | fix | where |
| --- | --- | --- |
| R4-1: the comparison and the rows 8.1 left out | 2.1.4 and 8.1 compare S with the IC on the same 1,637 fits at every row. Treated cause 2 at 1.12 rises from 0.916 to 0.930 (paired SE 0.0029, about 4.8 SEs) at +4.7% width; RD cause 2 at 1.12 from 0.926 to 0.933 (+2.6%); treated cause 2 at 2.32 from 0.935 to 0.944 (+2.7%). The other nine gated rows move by +0.000 to +0.003 at +0.1% to +1.0% width. Caveat: the registered run reads the IC at 0.923 at treated cause 2 at 1.12. The width-matched reading is relabeled as the mechanism (S gains through row-adaptive width), not the comparison | 2.1.4, 8.1 |
| R4-1: implementable either way | **if S**: rev 3's machinery is restored as the S path. That is `variance=` with default `"switched"`, the PV covariance on the result, S on contrasts (3.1), T-a7 to T-a14 (4.1), the regeneration (5.2), and rev 3's ship rule with its stated power plus the near-band control PV × 1.15 (fires with 0.908) and the width-matched readings (5.1). **If IC**: rev 4's IC-plus-floors path. (a1) is common to both | 1.1, 2.1.5, 3.1, 4.1, 5.1, 5.2, 7.1 |
| m9: what the floor labels | the `variance_rel_sd` floor labels risks and RDs only, the kinds 5.1 measures; PR C's RR, RMTL and RMST keep the functionals study's labels | 3.1, 5.1 |
| m10: V6 and the sizing | V6 moves to (a2), to run when a candidate exists. If IC: V1 to V4 and V7 are sized by the primary rule ($R = 1{,}200$: the coverage clause of 60 primary rows passes with 0.9989 at coverage 0.95). If S: $R = 3{,}600$, because the ship rule's power is stated there | 5.1 |
| m11: stale S text | 3.3's `MEASURED_DEFAULTS` sentence is now conditional on the S path; V6's "why" and 2.1.6's "(V6 reads it)" are removed | 2.1.6, 3.3, 5.1 |
| m12: roadmap evidence and the skewness shift | the (a2) roadmap entry cites 5.1's committed declared readings, not a plans file; the skewness-shift lead is stated as a derivation, with no source cited | 2.1.4, 6 |

## Rev 4 changes

Review 3 (`plan-review-3.md`, "amend then implement", checks in `exploratory/review3/`) found N5: the
two clauses of rev 3's ship rule would ship a flat IC × 1.05 as readily as S. Before declaring
anything, I regenerated the 1,637 B1 fits (the same seeds and configuration, so the same fits;
`exploratory/r4_draws.py`) with per-draw IC and PV variances, `variance_rel_sd` and skewness, and
compared each candidate with a width-matched IC × $k$ on the same fits, adding review 1's 193 draws
where they carry the needed columns (`r4_read.py`, `r4_read.out`).

**The check.** At treated cause 2 by the first quartile, S covers 0.927, IC × 1.081 covers 0.917 and
IC 0.898 (1,637 fits): of S's gain of 0.029, 0.019 is width and 0.010 is per-draw information
(paired 99% lower bound 0.001). Across the six first-quartile targets S's gain over the width-matched
IC is 0.001 to 0.010, and its lower bounds run from -0.003 to 0.001. With the review's draws pooled,
treated cause 2 reads 0.009 (lower bound 0.000). PV alone carries more per-draw information: 0.020 at
treated cause 2 (lower bound 0.008, $k = 1.021$) and 0.016 at control cause 1 ($k = 0.977$). Its level
is biased low by the hazard fit (B1), though, and it loses S ≥ IC. A skewness shift of the IC
interval (first-order Edgeworth, same width) gains nothing (-0.002 at treated cause 2).

**Decision on merits.** S buys its coverage mostly through width. Every first-quartile estimate reads
experimental on either path (the share floor), so no `supported` label depends on the choice. Rev 4
therefore ships the IC with honest sparse-cell labels and keeps the correction open. No rule ships S,
and S, PV and PV-switched are reported against their width-matched controls in the study.

| finding | fix | where |
| --- | --- | --- |
| N5 (1): the rule cannot tell S from a blanket inflation | checked on 1,637 + 193 draws: S beats IC × $k$ by at most 0.010. The ship rule is withdrawn, and the default stays the IC. The study reports S, MAX, PV and PV-switched beside IC × $k$, each with its paired coverage difference, as declared readings with no ship decision attached | 2.1.4, 2.1.6, 5.1, 8.1 |
| N5 (2): the harm clause's power | moot, because no ship rule remains. For a future rule: the clause fires at $R = 3{,}600$ with 0.04 at a true SE ratio of 1.08, 0.40 at 1.10 and 0.89 at 1.12, and it ships an over-wide S with about 0.87 (review 3, `harm_oc.out`); the near-band mutation PV × 1.15 (S ratios 1.065 to 1.112) fires it with 0.908 in one base cell (`r4_harm_pv115.py`, `.out`). So a future rule must read the point ratio, or carry that control with its power stated | 8.1 |
| m8: where the first-quartile shortfall lives | X6 (a) splits. (a1), the diagnosis and the floors, ships in PR A. (a2), the corrected interval, stays in the X6 table with the measured leads (PV's per-draw information, its biased level, the null skewness shift). (d)'s BCa reading at the first quartile is its next evidence. If X6 otherwise closes first, (a2) becomes its own main-roadmap row. It never becomes a red-cell owner row, because no gated cell is red | 1.1, 6, 7.1 |
| consequences | 3.1 shrinks to the floors and a private diagonal `predictable_variance` that the study reads. N4's covariance and S-on-contrast work is not built (kept in 3.1 as the design if a later decision ships a PV-based variance). T-a7, T-a8 and T-a10 to T-a14 drop. 5.2's regeneration does not happen. The band is unchanged | 2.1.5, 3.1, 4.1, 5.2, 7.1 |

**Part (c)**: unchanged by rev 4.

## Rev 3 changes

Review 2 (`plan-review-2.md`, "amend then implement", checks in `exploratory/review2/`) is folded in.
The new sizing is `exploratory/rev3_sizing.py` and its output `rev3_sizing.out`.

| finding | fix | where |
| --- | --- | --- |
| N1.1: `size_s` treated predictions as exact | redone predictively: registered IC ratio SD 0.008, S/IC SD 0.0043, coverage pooled over both runs with its SE, and a law-to-law SD $L$ for the held-out cells. Rev 2's rule (S passes every row IC passes) then passes six cells with probability 0.003 at $R = 4{,}000$, 0.46 at 14,400 and 0.83 at 50,000 with $L = 0$, and 0.21 at 50,000 with $L = 0.015$. It cannot reach the guide's 0.90 at any feasible $R$, so it is replaced, not resized: S ships iff it is nowhere demonstrably above the band where IC is not (harm), and demonstrably reduces coverage error at one row at least (benefit). For correct code (every true S row inside the band) the harm clause passes with 0.997 or more at $R = 3{,}600$ for $L$ up to 0.025. The benefit clause passes with 1.000. Both can fail: PV × 1.3 fires the harm clause with 1.000, and a switch that never fires fails the benefit clause with certainty. Supported labels stay with the absolute rules, applied to the default's rows | 2.1.4, 5.1, 8.1 |
| N1.2: pilot resizing cannot work | $R = 3{,}600$ per cell by the guide's at-target branch (row 0.99923, cell 0.9954, 36 rows 0.973), pilot extension where the plug-in pass is below 0.90, cap 7,200 per cell | 5.1 |
| N1.3: S's coverage quoted from the favourable run | settled from all 1,637 draws: at treated cause 2, S covers 0.927 (99% interval 0.911 to 0.943) against IC's 0.898. S reduces the under-coverage, does not repair it, and "repairs treated cause 2" is withdrawn | 2.1.4, 2.1.6 |
| N1.4: IC's rows at the declared $R$ | recomputed at 3,600 (IC / S pass: treated cause 1 0.993 / 0.619, treated cause 2 0.000 / 0.309, control cause 1 0.234 / 0.949, control cause 2 0.981 / 0.533, RD cause 1 0.422 / 0.926, RD cause 2 0.031 / 0.841). The ship rule no longer binds S to IC's passing set | 5.1 |
| N1.5: regenerations keep their sizes | checked: the registered calibration cell `both_rd` under S (predicted 1.008) passes with 0.999 at 7,586, and every other regenerated row takes the primary rule (5.4 now says so, m4) | 5.2, 5.4 |
| N2: V6 at 60 s and 3.2 GB per fit | per-fit times from `X91-G-design.md` §15 and the registered run's 9 s average; V6 in seed-range shards of 900 fits with `--jobs` = min(cores, ⌊RAM / 3.5 GB⌋); about 133 CPU-h, 175 with margin, 265 at the caps; no job over about 20 h | 5.1, Summary |
| N3: the fallback's floors | each floor is computed from the default's rows, and both paths are declared. $r^*$ is set per rule: $r^*_{\mathrm{prim}}$ from the primary rows, and $r^*_{\mathrm{cal}}$ only if the share floor falls. V7 enters $r^*$. Rule 2 reads V1, V2, V3, V4, V6 and V7, without the base. `MEASURED_N` reads V3's primary rows | 5.1 |
| N4: S and the result methods | PR A computes the full PV covariance over the targeted vector and stores it on the result. Every stored derived estimate and `contrast()`, `ratio()`, `rmtl()`, `rmst()` take S from $g^\top \hat\Sigma_{pv} g$, with the switch read on the functional's own curve. A generic contrast of S inputs without that covariance refuses. Tests T-a12 to T-a14 | 3.1, 4.1 |
| m1: V7 | halving reads the cause-1 targets at the median and upper quartile only; non-null witness: the untargeted plug-in's standardized bias above 0.2 SD on the pilot, else V7 is reported; S can fail V7 only upward | 5.1 |
| m2: J-cause coefficient on a grid | the coefficient conditions on no death of any cause at $t$ ($S(t)$, not $S(t^-)(1 - d\Lambda_l)$), and T-e1's exact law has large jumps so that the wrong conditioning fails | 2.5, 4.5 |
| m3: RMTL and RMST labels | supported only for an event share at $\tau$ from the measured share (about 0.75 at 2.32) up to 0.85; a smaller share reads experimental (change to (c); in PR C if not yet merged, else in PR A) | 3.3 |
| m4: 5.4's row rules | every gated row of the functionals study takes the primary rule; the band takes the joint-band rule; the family is sized by `FAMILY_WISE_PASS` | 5.4 |
| m5: regeneration seeds | the regenerated early rows describe and do not decide; part (a)'s decisions read only 5.1's fresh cells | 5.2 |
| m6: the bootstrap pilot | 5.5 names the at-target branch for its 400-replicate pilot | 5.5 |
| m7: 0.125's provenance; stale section 6; 8.2 | 0.125 was chosen after the X39 pilots were read (a disclosed post-reading choice, `sparse.py` docstring), and here it selects an estimator; section 6 rewritten; 8.2 reads 1.7% to 3.2% at the median and upper-quartile rows where the IC is fine, which agrees with 2.1.4's 1.7% to 4.7% over every such row | 2.1.4, 6, 8.2 |

**What changed for part (c)**: m3 (the RMTL and RMST support window) and m4 (5.4 names its row rules
and family sizing). N4's work is PR A's. PR C's IC-based contrasts are correct for the current
default.

## Rev 2 changes

Review 1 (`plan-review.md`, "amend then implement") and the first-hand reading (`sources.md`) are
folded in. Each finding and its fix:

| finding | fix | where |
| --- | --- | --- |
| B1: PV below IC at the gated times; part (a)'s default | diagnosed on 1,040 fresh draws (fitted against true hazards) plus 600 more (fitted against true weights): PV's formula is exact at the true nuisances, and its martingale term runs 4% to 11% low at the fitted hazards in the sparse cells, from the hazard fit, under the true Cox model as under selection; true weights remove a sixth of it. The IC shares the deficit and offsets it with a noisier plug-in part. PV alone is rejected. The default becomes S (the IC variance raised to PV where the IC is sparse), shipped only by the paired rule, with $R = 14{,}400$ per gated cell at S's predicted ratios; fallback IC with three floors | 2.1.4, 2.1.6, 5.1, 8.1 |
| M1: no gated cell exercises PV's model dependence | V7: a gated cell with $0.3(X_3^2 - 1)$ in the cause-1 log hazard, outside every default Cox member, propensity and censoring right, read paired against IC | 5.1 |
| M2: the events-per-cell floor | withdrawn; three explicit floors: the IC's `variance_rel_sd` with a monotone rule (every row at or below the floor passes), the share floor kept at 0.40 unless the first quartile passes at 500, 1,000 and 4,000 (then 0.25, the lowest measured share, no lower), `MEASURED_N` at 1,000 unless V3 passes. `variance_rel_sd` rises with few events and with heavy weights, so it covers the weight-driven shortfall; V2 and the new 4,000-unit cell V6 measure it. Rungs are observed values in a fit, which the support function can read | 5.1, 3.1 |
| M3: no paired ship rule | S ships only if it passes every gated row IC passes on the same fits and repairs at least one | 5.1 |
| M4: 5.3's wrong-hazard control could not fail | replaced by targeting necessity (initial plug-in biased, TMLE not) and the factual-tilt mutation, both under the wrong hazard with the right propensity | 5.3 |
| M5: bootstrap label, warp speed, budget | cross-fitted bootstrap stays experimental (no theorem; Cai and van der Laan warn against exactly this design), its cell reported only; in-sample cell gated, its label waits on R3(i); copies share the selectors' folds too; warp speed a screen only; $R$ by the family rule; $B = 500$ measured | 2.4, 3.4, 4.4, 5.5, 8.4, 8.9 |
| minor: C1's "60%" | "only about 40%" (the share where the score holds, `targeting-readings.csv`) | 1.2 |
| minor: drop-cross-term prediction | predicted to read as PV ($O(1/n)$ on a Breslow grid); T-a2 checks the term on the `PointLaw` | 5.1, 4.1 |
| minor: fits with `restricted_horizons=` | the functionals study gates the pointwise risks and RDs of such a fit; RMTL and RMST are labeled by the event share at $\tau$; a separate support check, not a `MEASURED_DEFAULTS` entry | 5.4, 3.3 |
| minor: C5 | dropped | 1.2 |
| minor: BCa at $B = 200$ | the study measures $B = 500$, the value the docs recommend | 5.5 |
| minor: C8 stricter than `science.md` | competing causes ship as a natural extension; R1 found no open step, so C8 is withdrawn | 1.2, 2.5 |
| minor: T-e3 tie order; Summary vs 7.1 | the paper's within-time order (S3.2) is the tie rule and is stated in T-e3 and T-e4; (e) starts after X70 (b2) merges in both places | 2.5, 4.5, 7.1 |
| minor: prototype weights | stated in 4.7: the prototypes used $\hat S \hat w \hat v$, equal to the floored form where the floor does not bind (mean `bounded_share` 4.6e-5) | 4.7 |
| nits: "for $l \ne j$"; T-a2's "zero" | fixed | 2.5, 4.1 |
| not a finding: row rules | rev 1 and review 1 both applied the calibration band to the registered study's twelve primary rows, which take the primary rule (coverage above 0.90, SE ratio in (0.8, 1.2)); only the `both_rd` calibration cell takes the band. Rev 2 names each row's rule | section 5 preface |
| new fact: Fix-3 PR 2 (#637) | the engine's risks already take the range-logit interval, differences stay identity until Fix-3 PR 3; every study reads the shipped interval; PR A's variance composes through `std_error` | 5.1, 5.4, 7.2 |
| new fact: PR order | C first, then A, B, D, F; E after X70 (b2) | 7.1 |
| `sources.md` | R0 (arXiv v2 locators only; Remark 5 refers the remainder to the *Biometrics* paper), R1 (generic lemmas S4, S7; Donsker Lemma S8; S3.2 = App C.2 and its within-time order), R3 (Cai and van der Laan is *Int J Biostat* 16(2); vdVW Section 3.9), R4 (warp speed a screen), R5 (no commit matches; the pin is the archive tarball) folded in; R2 and R3(i) remain and decide no design call | 0.3, 0.4, 2.1.1, 2.4, 2.5, 5.6, 6 |

**What changed for part (c)**, which is being implemented from rev 1 sections 2.3, 3.3 and 4.3:

1. Refusal C1's text: "held at only about 40% of random times" (was "about 60%").
2. The functionals study (5.4) gates the pointwise risks and RDs of the restricted-horizon fit at the
   median and upper quartile, and reads the shipped interval (influence-curve variance; range-logit
   levels with bounds $(0, 1)$, and $(0, \tau)$ for RMTL and RMST; identity differences until Fix-3
   PR 3). The RR rows are at the median and upper quartile only.
3. Support (3.3): an RMTL or RMST at $\tau$ is labeled by the event share at $\tau$; a fit with one
   restricted horizon labels its pointwise risks by the functionals study; more than one restricted
   horizon reads experimental. This is a separate check in `continuous_survival_support`, not a
   `MEASURED_DEFAULTS` entry.
4. PR C goes first and depends on nothing open; its band row waits for the band thread's PR 2 and may
   run as a second phase. If PR A later changes the default variance, PR A regenerates C's study.
5. Shared-test edit: `tests/unit/test_continuous_survival.py:717` reads restricted-horizon fits (7.3).

Nothing else in 2.3, 3.3 or 4.3 changed.

## 0. Sources read

### 0.1 Code and artifacts (read first-hand at `d25c4631`)

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/survival/engine.py` | 47-51 `_gap`; 230-355 `ContinuousSurvivalTMLE.__init__`; 359-406 `_arms`, `_causes`; 475-677 `_fit_arrays`; 680-702 `_off_grid_share` | the engine, its refusals, the grid, folds, nuisance loop, weight floor, walk call, band |
| `src/cleverly/survival/_targeting.py` | 38-76 `Problem`; 131-171 `evaluate`; 174-196 `_direction`; 199-228 `tilt_jumps`; 311-435 `walk` (factual mask 375-376, 385-386) | the influence curve on the grid, the reverse-cumsum direction, the walk |
| `src/cleverly/survival/result.py` | 26-58 limits; 65-171 `continuous_survival_support`; 243-329 `build_estimates`; 332-462 `ContinuousSurvivalResult` | levels carry bounds (0, 1), differences (-1, 1), ratios on the log scale; no `curve`, `contrast`, `ratio`, `rmst`, `to_dict` |
| `src/cleverly/survival/data.py` | 14-27, 143-183, 213-302 | the study route, `static_arms`, the method refusal |
| `src/cleverly/survival/cox.py` | 36-43, 115, 429-502, 505-513 | Cox library, Breslow ties, the mixed-library refusal |
| `src/cleverly/sensitivity/evalue.py` | 494-535 `_select_time_to_event`; 538-552 the continuous refusal; 908-916 the `time_to_event_rr` branch | the E-value route to reuse |
| `src/cleverly/study.py` | 1595-1625 the `grid="continuous"` refusal; 4610-4650; 6626-6637 | the study route |
| `src/cleverly/inference/influence.py` | 160 `parameter_bounds`; 691 `kish_count`; 1012-1028 `small_sample_df`; 1045 `interval_scale`; 1084-1106 `_wald_interval`; 1638-1743 `make_estimate` | Fix-3 PR 1 functions on main; the identity Wald interval still the default |
| `src/cleverly/inference/bootstrap.py` | 74-87, 145, 282-371, 398, 529-642, 739-791 | the library bootstrap: percentile, BCa, studentized band, `run_index_bootstrap` |
| `src/cleverly/inference/results.py` | 198 `smooth_contrast`; 797 `ratio_contrast`; 1021-1051 | delta-method contrasts on stored curves |
| `src/cleverly/longitudinal/estimator.py` | 2004 `contrast`; 2122 `ratio`; 2352 `rmst`; 2492 `rmtl`; 2828 `curve` | the API shape to mirror |
| `src/cleverly/_support_rows.py` | 5769 `EXEMPT_STUDIES`; 5871 its `continuous-time-survival` entry | the exemption shape |
| `tests/studies/continuous_survival.py`, `continuous_survival_law.py` | whole files | the registered study, its law, truths, closed-form `efficiency_sd` |
| `tests/canonical/continuous_survival/early-time.csv` | 6 rows, 7,586 fits | the registered early-time reading |
| `tests/studies/continuous_survival_pilot.csv.gz` | 1,000 draws per cell | the pilot |
| `tests/studies/repeated_sizing.py` | 87-126, 281-398 | `calibration_pass`, `calibration_control_probability`, `joint_band_pass_probability` |
| `tests/studies/evidence/registry.py:25` | `Margins` | SE-ratio band (0.93, 1.07), coverage band (0.92, 0.98), confidence 0.99 |
| `tests/studies/evalue_limit_coverage.py` | 1-40 | an E-value limit is a monotone map of the RR limit, so RR coverage is the claim |
| `tests/unit/test_continuous_survival.py` | 43-146 exact `PointLaw` helpers; 213 factual-tilt mutation; 717 support test | the exact-law machinery to extend |
| `docs/roadmap.md` | 85, 429, 535 (`X20-bootstrap`), 799-819 (X6), 1848 | scope; the cross-fitted bootstrap precedent |
| `docs/technical-reference/continuous-time-survival.md` | whole page | estimand, EIF, walk, refusal table |

### 0.2 Plans-repo readings relied on (first-hand by other threads)

| source | locator | what it gives |
| --- | --- | --- |
| `X91-sources.md` §8 (local research thread, PDFs and clones) | table of items 9-15; 8.2, 8.3, 8.5, 8.8 | item 10 = Rytgaard and van der Laan (2024), *Biometrika* 111(1):129-145, DOI 10.1093/biomet/asad033, read as arXiv:2107.01537v2: EIF Sec 3.1, Def 1, Sec 3.4, Remarks 1-3, Assumption 1, Sec 4.1-4.3, Theorem 1, Lemma 1, Table 4 **[relayed]**. Item 9 = Rytgaard, Eriksson and van der Laan (2023), *Biometrics* 79(4), DOI 10.1111/biom.13856, read as arXiv:2106.11009v1: remainder Sec 4.2, a product of $(S_{c,0}\pi_0 - S_c\pi)/(S_c\pi)$ and $(\lambda_0 - \lambda)$ **[relayed]**. Item 12 = `concrete` 1.0.5 source and arXiv:2310.19197v2 **[relayed]**. 8.8: PyTMLE's study finds rare events at early times fail on one side, and that a second-stage percentile bootstrap is worse than Wald under rare events **[relayed]** |
| `X91-G-design.md` | 1-62 (scope, refusals moved to X6), 210-211 (`concrete` divides the cutoff by a further 3, `getEIC.R:108`), 284-310 (curve, band, off-grid), 529-560 (study as run: 10 h 57 min on 9 jobs) | the engine's design and the cost of the registered study |
| X70 `sources.md` §2 on plans branch `claude/project-thread-tkiwcw` | Rytgaard, Gerds and van der Laan (2022), *Ann Statist* 50(5):2469-2491, DOI 10.1214/21-AOS2114, read first-hand: Theorem 1 and display (19) (canonical gradient as a sum over the non-interventional counting processes $x \in \{\ell, a, d\}$), displays (12)-(13) and Remark 1 (double-robust remainder), (15)-(18) (clever weights), §5 (targets $Z$, not the covariate density), §7.3 (iterate to $s_n$), §9 (simulations). Supplement S3.2 not obtained; arXiv v1 App C.2 read instead **[relayed]** | the base of part (e) |
| X70 `plan.md` rev 3.3, same branch | 22-34, 300-317 | X70 (b) split into (b1) held designs and (b2) treatment at every node, both with competing causes |
| `git show 6019021:rows/Fix-3/plan.md` rev 4 | 2.6, 5.6 | E1: range-logit Wald for every bounded unclustered target; PR 2 flips the default and audits every bounded row exactly from committed estimates |
| Fix-5 plan rev 3.3 (`rows/Fix-5/plan.md`, now archived: see `archive/INDEX.md`) | 4.1-4.3, 4.9, Decision | `CovarianceRule "policy_weighted"`, `variance_source`, support kind `wald_policy`; the max-of-two-variances construction |

### 0.3 First-hand reading of R0 to R5 (`rows/X6/sources.md`, 2026-11-13)

Read on Eric's machine for this plan. What it answers replaces the rev 1 reading requests.

| id | what was read | answer, as used in this plan |
| --- | --- | --- |
| R0 | arXiv:2107.01537v2 only; the *Biometrika* version was **not obtained** | No published locator exists here: every citation of Rytgaard and van der Laan (2024) names arXiv v2 (Sec 3.1 p. 4 EIF; Remarks 1-3 the norms; Sec 4.1 conditions (i)-(iii) and $R_2$; Sec 4.2 p. 9 Theorem 1; Sec 4.3 pp. 9-10 stopping rule and Lemma 1; Sec 5 p. 13 Table 4). v2 gives no explicit remainder; its Remark 5 refers it to "Rytgaard et al. (2021b)", which is the *Biometrics* paper (item 9), not the *Annals* paper (`sources.md` §1) |
| R1 | the published supplement of Rytgaard, Gerds and van der Laan (2022), doi:10.1214/21-AOS2114SUPP, S1, S2.1-S2.5, S3.2 | (i) the tangent-space and projection lemmas are generic per counting process (Lemma S4 pp. S4-S5, Lemma S7 pp. S6-S9; assembly S1.5 pp. S9-S10, a sum over a list of processes). Two caveats: the last step uses $E[Y \mid \Delta N^d(t) = 1, \mathcal F_{t^-}] = 1$, true for one death process; S1.6 (p. S12) assumes no simultaneous jumps. The coefficient for $J$ causes is a derivation, not the paper's (2.5). The remainder S1.7 (pp. S13-S14) is stated generically through $dQ_0 - dQ$. (ii) The Donsker condition is Lemma S8 (S2.4 p. S23, proof S2.5.1), not S2.1: bounded sectional variation of each nuisance (Assumption S1) and a uniformly bounded $\prod dG^*/dG$; a bound on the number of event times per unit is implicit. (iii) S3.2 matches arXiv v1 App C.2 nearly word for word; the recursion runs over pooled unique times, and the forward order within a time is $N^d$, then $N^a$, then $N^\ell$, then $L$, after the intervention nodes $(N^c, A)$ of the previous time; simultaneous jumps are excluded, not ordered |
| R2 | Andersen, Borgan, Gill and Keiding (1993): **not obtained** | Unanswered. It decides no design call: rev 2 does not ship the PV variance on its own (2.1.4), and where PV enters it does so as a lower bound under a max that keeps the IC variance, so the derivation in 2.1.3 stays marked **[derivation]** and uncited |
| R3 | (i) van der Vaart and Wellner (1996): **not obtained**; (ii) Cai and van der Laan, arXiv:1905.10299v2, full text | Corrections: the bootstrap delta method is vdVW Section 3.9, Theorems 3.9.11 and 3.9.13 (relayed through Beutner and Zähle, arXiv:1510.06207, read first-hand), not Section 3.6; the Cai and van der Laan paper is *Int J Biostat* 16(2), doi:10.1515/ijb-2017-0070 (published version not obtained). They prove bootstrap validity for a HAL-TMLE with the variation bound fixed (Theorems 3 and 4) and warn that a cross-validation selector rerun on a bootstrap sample makes the bootstrap generally inconsistent (Discussion, arXiv pp. 36-37) and anti-conservative (Section 4). No theorem covers a full refit of a selected library (2.4) |
| R4 | Giacomini, Politis and White, cemmap working paper CWP11/12 (journal version not obtained) | Warp speed estimates the coverage of the pooled-quantile interval (Corollary 2), which equals the per-sample interval's only when the bootstrap distribution's randomness vanishes (Assumption 3.9); the paper says it may miss variance-type failure (Section 1). It is a screen only (5.5) |
| R5 | `imbroglio-dc/concrete` cloned (225 commits), the CRAN 1.0.5 tarball, archive pages | Archived from CRAN 2024-04-02 ("issues were not corrected in time"). **No commit matches the 1.0.5 tarball byte for byte**: `94a86a4` agrees on 29 of 31 files, `ef91f89` on 28; the tarball's `R/formatArguments.R` appears in no commit. The pin is the CRAN archive tarball by checksum (5.6) |

### 0.4 Reading requests that remain

| id | source | exact question | blocks |
| --- | --- | --- | --- |
| R0' | Rytgaard and van der Laan (2024), *Biometrika* 111(1), published PDF | the published numbers of arXiv v2's Sec 3.1, Remarks 1-3, Sec 4.1-4.3 and Table 4; whether the published version states the absolute risk's remainder | docs citations only |
| R2 | Andersen et al. (1993), II.4, IV.1-IV.4 | as rev 1 | the docs citation of the PV component only |
| R3(i) | van der Vaart and Wellner (1996), Section 3.9, Theorems 3.9.11 and 3.9.13; Section 3.6.2, Theorem 3.6.13 | the exact conditions (envelope moments, tangential differentiability, the mode of conditional weak convergence) of the bootstrap delta method | the `supported` label of the in-sample bootstrap (2.4); not the design or the study |

## 1. Scope

### 1.1 What ships

**(a) The early-time standard error.** **(a1), on both paths, in PR A**: the diagnosis (2.1.2,
2.1.6) and three explicit support floors (5.1), read from the default's rows, which label sparse
risks and RDs: `variance_rel_sd`, the event share and `MEASURED_N`. **The default interval is Eric's
call (8.1).**

- **If S:** the variance S (2.1.4), the IC variance raised to the predictable variation where the
  influence curve is sparse, becomes the default by rev 3's ship rule (5.1). It applies to every
  stored and derived estimate through the PV covariance (3.1), and the band takes its half-widths
  from the reported SE (2.1.5).
- **If IC:** the shipped interval stays (range-logit levels by Fix-3 PR 2, identity differences until
  Fix-3 PR 3), and the band is unchanged.

**(a2) stays open in X6**: a corrected interval for the first quartile, which reads experimental on
either path (6).

**(b) One event type and three causes.** No engine change: `_causes` (`engine.py:389-406`) already
takes one cause and any number. The support rule's `causes != 2` reason (`result.py:65-171`) is
lifted to "one, two or three causes" after the study passes. Four or more causes stay experimental
with the existing reason text.

**(c) Result methods.**

- `curve(scale="risk" | "survival")`: the targeted points only, with pointwise intervals and the
  band columns when the fit has one.
- `contrast(function, names, *, name=None, scale="difference", gradient=None, transform=None)`:
  a smooth function of reported estimates by `smooth_contrast` (`results.py:198`), as on LTMLE
  (`estimator.py:2004`).
- `ratio(numerator, denominator, *, kind="rr" | "or", view="risk" | "survival", name=None)`: two
  risks of the two arms at one cause and time, on the log scale (`ratio_contrast`, `results.py:797`).
- `rmtl(arm, tau, cause=None, *, versus=None)` and `rmst(arm, tau, *, versus=None)`: read targeted
  restricted means. The engine gains `restricted_horizons: Sequence[float] = ()`; each $\tau$ adds
  $J$ targets per arm (2.3).
- `to_dict()`: a JSON-ready mapping of every estimate's `ParameterEstimate.to_dict()` (`influence.py:1371`),
  the record and the settings.
- `evalue(result, (numerator, denominator))` reads `result.ratio(...)` through a new
  `_select_continuous` beside `_select_time_to_event`.

**(d) A full-refit bootstrap.** `n_bootstrap: int = 0`, `bootstrap_interval: "percentile" | "bca"`,
`n_jobs` on the engine and through `TMLEMethod`'s bootstrap settings. Each replicate resamples units
and reruns everything: folds, selectors, the walk.

**(e) Time-varying treatment and covariates.** A new engine `ContinuousLongitudinalTMLE` in
`cleverly.survival` for the risk of each cause by $\tau$ under static treatment regimes at every
treatment monitoring time and deterministic rules at decision visits (8.10, decided by the planner), with time-varying covariates, right censoring and competing causes, by
the targeting of Rytgaard, Gerds and van der Laan (2022) (2.5). The code plan is 3.5 (rev 7); X70 (b2) has merged (#694); R1 is read (`sources.md` §2).

**(f) A comparator.** Three paired cells against `concrete` 1.0.5 pinned by its CRAN archive tarball (5.6), in a later PR,
run locally.

### 1.2 What is refused, with the text

All are `CapabilityError` with `RefusalReason` as shown, raised before any learner.

| id | request | reason | text |
| --- | --- | --- | --- |
| C1 | `rmst(tau=...)` or `rmtl(tau=...)` with a $\tau$ not in `restricted_horizons` | `API_REDIRECTION` | "rmtl() reads a restricted mean the fit targeted, and {tau} is not one of restricted_horizons={declared}. The risks at the target times do not solve the score of their integral: between them the score equation held at only about 40% of random times in the registered study. Refit with restricted_horizons=({tau},)." |
| C2 | `curve()` or `ratio()` at a time that is not a target time | `API_REDIRECTION` | "{t} is not a target time, and a risk between target times solves no score equation of the fit. Add it to horizons." |
| C3 | `ratio()` of two estimates that are not the two arms' risks at one cause and time | `API_REDIRECTION` | "ratio() compares the two arms' risks at one cause and one time; for any other smooth function of reported estimates use contrast()." |
| C4 | a $\tau$ past an arm's follow-up | `IMPLEMENTATION_GAP` | the existing follow-up text (`engine.py:503-508`), with "restricted horizon" for "target time" |
| C6 | a bootstrap where more than 1% of replicates raise `DataError` | interval withheld, status `"bootstrap_unstable"`, `ConvergenceWarning` | "{k} of {B} bootstrap refits failed ({reasons}); the percentile interval would condition on the replicates that fit, so it is withheld. The Wald interval stands." |
| C7 | (e): superseded in rev 6 by 3.5.2's refusal table, which refuses a stochastic policy, a modified treatment policy, an odds tilt, a continuous treatment and an intervention on the visit intensity, and lets deterministic rules fit (8.10) | `IMPLEMENTATION_GAP` | 3.5.2. Roadmap: none (8.6) |
| C8 | withdrawn in rev 2: R1 found no open step for competing causes (2.5) | | |

Unchanged: every refusal in the technical reference's table (`continuous-time-survival.md`,
"What is refused") and the study-route refusal at `study.py:1595-1625`. Their roadmap ids move
when the row closes (8.6).

### 1.3 Out of scope

HAL (decision). Clusters, observation weights, a dose, more than two arms, rules and stochastic
policies, eliminated causes, known mechanisms, mixed hazard libraries (`cox.py:470-478`), delayed
entry, interval censoring. None is in the X6 table, though several refusals cite X6 (8.6).

## 2. Theory

Notation: unit $O = (L, A, \tilde T, \Delta)$, grid $u_1 < \dots < u_M$ the observed times up to the
last horizon (`engine.py:509-510`), $\Lambda_l$ the cause-$l$ cumulative hazard with jumps
$d\Lambda_l(u_m \mid a, L)$, $S = \prod (1 - \sum_l d\Lambda_l)$, $S_c$ the censoring survival,
$\pi(a \mid L)$, and $w_a(u, L) = 1 / \max\{\pi(a \mid L) S_c(u^- \mid a, L), g_{\min}\}$ with the
floor of `engine.py:576-581`.

### 2.1 Part (a): the early-time standard error

#### 2.1.1 Estimand, identification, influence curve, remainder

Unchanged from the shipped engine: $\psi_{a,j,t} = E\,F_j(t \mid a, L)$, identified under
consistency, no unmeasured confounding, independent censoring given $(A, L)$ and positivity; EIF

$$
D_{a,j,t} = 1\{A = a\}\, w_a \sum_l \int_0^t c_l(u)\, \{N_l(du) - Y(u) \Lambda_l(du \mid a, L)\} + F_j(t \mid a, L) - \psi,
\quad c_l(u) = 1\{l = j\} - \frac{F_j(t) - F_j(u)}{S(u)}
$$

(item 10, arXiv v2 Sec 3.1 p. 4, read first-hand in `sources.md` §1; `continuous-time-survival.md`).
Item 10 gives no explicit remainder: its Remark 5 refers the double-robust structure to "Rytgaard et
al. (2021b)", the *Biometrics* paper (item 9; `sources.md` §1). The remainder is the double-robust
product of item 9 Sec 4.2 **[relayed]**: a factor $(S_{c,0}\pi_0 - S_c\pi)/(S_c\pi)$ times
$(\Lambda_0 - \Lambda)$, so $o_P(n^{-1/2})$ when both are $o_P(n^{-1/4})$ in $L_2$. Part (a)
changes the variance estimator only.

#### 2.1.2 Diagnosis

The exploratory runs are in `rows/X6/exploratory/` (section 4.7 lists the files). They use seed
streams `SeedSequence((20261113, 6, r))`, which no declared study reads.

**The registered reading.** From `early-time.csv` with the closed-form efficient SD
(`continuous_survival_law.efficiency_sd`), at $t = 0.46$, $n = 1{,}000$, 7,586 cross-fitted fits:

| target | expected events by $t$ in that arm and cause, per 1,000 | SD / efficient SD | mean SE / efficient SD | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| treated, cause 1 | 71 | 0.997 | 0.995 | 0.998 | 0.945 |
| treated, cause 2 | 16 | 0.992 | 0.917 | 0.924 | 0.881 |
| control, cause 1 | 41 | 1.024 | 0.984 | 0.962 | 0.919 |
| control, cause 2 | 57 | 0.996 | 1.002 | 1.005 | 0.945 |
| RD, cause 1 | | 1.016 | 0.991 | 0.976 | 0.931 |
| RD, cause 2 | | 0.990 | 0.955 | 0.965 | 0.924 |

The SD ratio's Monte Carlo SE at 7,586 fits is about 0.008. At $t = 1.12$ the treated cause-2 cell
holds about 32 events and passes.

**Two mechanisms.**

- **M1, a sparse cell (dominant).** Treated cause 2 at about 16 events: the estimator is efficient
  (0.992), but the IC variance is driven by a few squared martingale increments. Its SE has a
  coefficient of variation of 0.30 and correlates 0.47 to 0.57 with the estimate, misses are
  one-sided (pilot: 0.096 below, 0.025 above), and the mean SE runs 8% low. The range-logit scale
  repairs part of it (identity 0.878 to logit 0.910 in the pilot).
- **M2, a small excess spread.** Control cause 1 (heavy control weights, median largest factual
  weight 16 and 95% quantile 38 in the fresh run) has an SD 2.4% above the efficient SD (3 Monte
  Carlo SEs), while its IC SE tracks the efficient SD. The pilot showed 7.5%, the registered run
  2.4%.

**What the fresh runs add** (260 draws at $n = 1{,}000$ for the default cross-fitted fit; coverage
Monte Carlo SE about 0.014):

| target at $t = 0.46$ | IC identity | IC range-logit (E1) | PV range-logit | max(IC, PV) range-logit | oracle SE range-logit | cv(SE) IC / PV | corr(estimate, SE) IC / PV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| treated, cause 1 | 0.938 | 0.942 | 0.950 | 0.950 | 0.942 | 0.138 / 0.105 | 0.71 / 0.81 |
| treated, cause 2 | 0.892 | 0.923 | 0.954 | 0.954 | 0.938 | 0.301 / 0.172 | 0.47 / 0.86 |
| control, cause 1 | 0.938 | 0.938 | 0.938 | 0.954 | 0.950 | 0.152 / 0.079 | 0.45 / 0.59 |
| control, cause 2 | 0.946 | 0.946 | 0.950 | 0.950 | 0.935 | 0.158 / 0.116 | 0.62 / 0.81 |
| RD, cause 1 | 0.927 | 0.927 | 0.931 | 0.942 | 0.935 | 0.119 / 0.065 | |
| RD, cause 2 | 0.935 | 0.935 | 0.935 | 0.938 | 0.938 | 0.211 / 0.111 | |

- Repeated cross-fitting cannot fix M2: the variance across three splits is 0.3% to 1.9% of the
  efficient variance, against M2's excess of about 5% (registered) and the median-of-three
  interval covers like the single split.
- At $t = 0.46$ the PV variance repairs M1 on these draws (treated cause 2, 0.923 to 0.954 on the
  range-logit scale): its SE varies less from draw to draw and moves with the estimate. Rev 1 also
  wrote that its mean was "close to the IC's (ratio 0.99 to 1.04)"; that was the mean of per-draw
  ratios at 0.46 only. The ratio that sets an SE ratio is mean PV SE over mean IC SE, and at the
  gated times it runs **below** one in the sparse cells (2.1.6, B1).
- `max(IC, PV)` lifts control cause 1 too, and its mean SE is 2% to 9% above the IC's at every
  target (`max_ratio.out`). Rev 1 rejected it by applying the calibration band to the registered
  study's primary rows, which take the primary rule (section 5 preface); the correct reading is in
  2.1.4.

**Variant runs** (160 of the same draws refitted three more ways; coverage Monte Carlo SE about
0.018, SD-ratio Monte Carlo SE about 0.056; `variant_read.out`). Mean SE over the efficient SD,
IC / PV, and range-logit coverage, IC / PV:

| fit | treated cause 2: mean SE | coverage | control cause 1: mean SE | coverage | RD cause 1: mean SE | coverage |
| --- | --- | --- | --- | --- | --- | --- |
| default (10 folds, selected library) | 0.935 / 0.929 | 0.919 / 0.956 | 0.981 / 0.958 | 0.925 / 0.931 | 0.990 / 0.976 | 0.919 / 0.931 |
| 10 folds, the true Cox model only (no selection) | 0.946 / 0.925 | 0.912 / 0.944 | 0.973 / 0.965 | 0.931 / 0.938 | 0.985 / 0.981 | 0.912 / 0.919 |
| 5 folds | 0.935 / 0.926 | 0.931 / 0.950 | 0.983 / 0.958 | 0.944 / 0.925 | 0.991 / 0.975 | 0.925 / 0.919 |
| in sample | 0.890 / 0.928 | 0.919 / 0.944 | 0.925 / 0.957 | 0.919 / 0.944 | 0.942 / 0.975 | 0.894 / 0.912 |

Neither selection nor the fold count moves the SE readings or the coverage. In sample the IC SE runs
5% lower still while the PV SE does not move, so the PV variance is the more stable of the two across
nuisance modes. 160 draws cannot resolve a 2% excess in the SD, so the cause of M2 stays open; the
study's in-sample cell (V4) reads it; a 4,000-unit cell belongs to (a2) (5.1).

#### 2.1.3 The predictable-variation variance **[derivation]**

Write $D = M_a + (F_j(t \mid a, L) - \psi)$ with $M_a = 1\{A = a\} \sum_l \int_0^t w_a c_l\, dM_l$
and $M_l$ the cause-$l$ martingale with discrete compensator. Given $(A, L)$, $E[M_a \mid A, L] = 0$,
so the cross term vanishes and $E D^2 = \operatorname{Var} F_j(t \mid a, L) + E M_a^2$. On jump times
with a multinomial law of the cause given survival to $u$,

$$
\operatorname{Var}\Bigl(\sum_l c_l\, dN_l(u) \Bigm| \mathcal F_{u^-}\Bigr)
= Y(u)\, v(u), \qquad v(u) = \sum_l c_l(u)^2\, d\Lambda_l(u) - \Bigl(\sum_l c_l(u)\, d\Lambda_l(u)\Bigr)^2,
$$

and increments at different times are uncorrelated. With $E[Y(u) \mid A = a, L] = S(u^- \mid a, L)
S_c(u^- \mid a, L)$ and $P(A = a \mid L) = \pi(a \mid L)$,

$$
E[M_a^2 \mid L] = \sum_{u_m \le t} \frac{S(u_m^- \mid a, L)}{\pi(a \mid L)\, S_c(u_m^- \mid a, L)}\, v(u_m \mid a, L).
$$

The estimator replaces every nuisance by the fit's final (targeted) one, with the shipped floor:

$$
\hat\sigma^2_{\mathrm{pv}} = \operatorname{Var}_n \hat F_j(t \mid a, L)
+ P_n \sum_{u_m \le t} \hat S(u_m^- \mid a, L)\, \hat S_c(u_m^- \mid a, L)\, \hat\pi(a \mid L)\,
\hat w_a(u_m, L)^2\, \hat v(u_m \mid a, L),
$$

with $\hat w_a = 1/\max(\hat\pi \hat S_c, g_{\min})$, the IC's own weight. Where the floor does not
bind, $\hat S_c \hat\pi \hat w_a^2 = \hat w_a$ and the term is $\hat S\, \hat w_a\, \hat v$; where it
binds, the floored weight enters squared, as it does in $P_n \hat D^2$ (test T-a4).

- **Linear functionals.** For $\lambda^\top \psi$ over targets of one arm, replace $c_l$ by
  $\sum_p \lambda_p c_{l,p} 1\{u \le t_p\}$ inside $v$ and $\hat F$ by $\lambda^\top \hat F$; the
  two arms' martingale terms add, because $1\{A = 1\} 1\{A = 0\} = 0$. So the RD is
  $\operatorname{Var}_n(\hat F_1 - \hat F_0) + $ the two arms' terms; the log-RR uses
  $\lambda = (1/\hat\psi_1, -1/\hat\psi_0)$; an RMTL uses the grid weights of 2.3.
- **Exact identity.** At the true nuisances, $E\hat\sigma^2_{\mathrm{pv}} \to E D^2$; on an exact
  finite law (the `PointLaw` of `test_continuous_survival.py:43-146`, whose sample is the law),
  $\hat\sigma^2_{\mathrm{pv}}$ at the true nuisances equals $P\,D^2$ to rounding (test T-a1).
- **Consistency.** If $\hat\Lambda_l$, $\hat\pi$, $\hat S_c$ converge uniformly on $[0, t]$ and
  positivity holds, $\hat\sigma^2_{\mathrm{pv}} \to \sigma^2$ by the continuous mapping theorem, the
  same limit as $P_n \hat D^2$. Asymptotically the interval is the shipped one; the change is
  finite-sample.
- **Classical analogue.** $P_n \hat D^2$ squares realized martingale increments (an optional
  variation); $\hat\sigma^2_{\mathrm{pv}}$ integrates their conditional variance (a predictable
  variation), the covariate-adjusted analogue of the Greenwood-type estimator. R2 (not obtained,
  `sources.md` §3) would give the published comparison; nothing here rests on it.
- **Its weakness.** Under a wrong hazard model with a right propensity, the TMLE stays consistent,
  $P_n \hat D^2$ estimates $\operatorname{Var} D(\Lambda_1, g_0)$ including the drift
  $\int w c\, Y (d\Lambda_0 - d\Lambda_1)$, and $\hat\sigma^2_{\mathrm{pv}}$ omits that drift. Neither
  is claimed calibrated there today (a non-default library reads experimental, `result.py:65-171`).
  S never goes below the IC variance, so S keeps the IC's behaviour here; the gated cell V7 (a mild
  misspecification inside the default library) reads it paired (5.1).
- **Its finite-sample bias (B1).** At the fitted nuisances the PV martingale term runs below its
  value at the true nuisances in sparse cells; 2.1.6 gives the diagnosis.

#### 2.1.4 The choice: S or the IC (Eric's call, 8.1)

**S.** For each estimate, the reported variance is $\hat\sigma^2_{IC}$, raised to
$\max(\hat\sigma^2_{IC}, \hat\sigma^2_{pv})$ when the IC's `variance_rel_sd`
($\sqrt{(\hat\kappa - 1)/n}$, `cleverly.inference.sparse.influence_row`) exceeds
`SPARSE_INFLUENCE_THRESHOLD` 0.125 (`sparse.py:73`). The constant's docstring records that 0.125
(close to a Kish count of 64) was chosen after the X39 truth pilots were read, a disclosed
post-reading choice. In the library it raises a warning; here it selects an estimator. It is not
tuned on these draws. Properties **[derivation]**: S is at least the IC variance at the same centre,
so it covers at least as often as the IC on every fit and keeps the IC's double robustness;
`variance_rel_sd` falls like $1/\sqrt n$, so S equals the IC with probability tending to one. PV
alone is rejected: its martingale term is biased low at the fitted hazards (2.1.6).

**S against the IC on the same 1,637 fits** (`r4_read.out`; shipped scales; paired SE
$\sqrt{\mathrm{gain}/n}$, because S ≥ IC makes the discordance one-sided):

| row | rule | IC | S | S's mean SE over the IC's | gain in paired SEs |
| --- | --- | --- | --- | --- | --- |
| treated cause 2 @ 1.12 | primary (gated) | 0.916 | 0.930 | 1.047 | 4.8 |
| treated cause 2 @ 2.32 | primary | 0.935 | 0.944 | 1.027 | 3.9 |
| RD cause 2 @ 1.12 | primary | 0.926 | 0.933 | 1.026 | 3.4 |
| the other nine median and upper-quartile rows | primary | 0.939 to 0.962 | +0.000 to +0.003 | 1.001 to 1.010 | |
| treated cause 2 @ 0.46 | first quartile (experimental) | 0.898 | 0.927 | 1.081 | |
| control cause 1 @ 0.46 | first quartile | 0.929 | 0.947 | 1.033 | |
| RD cause 2 @ 0.46 | first quartile | 0.912 | 0.930 | 1.054 | |
| the other three first-quartile rows | first quartile | 0.930 to 0.955 | +0.005 to +0.010 | 1.025 to 1.032 | |

S lifts the lowest-covering supported rows by 0.7 to 1.4 points at 2.6% to 4.7% width and barely
changes the others. Caveat: this run's spread is high; the registered run reads the IC at 0.923 at
treated cause 2 at 1.12 (identity scale, 7,586 fits), which shrinks the gap but does not reverse it.
The first quartile reads experimental on either path (the share floor, 5.1).

**The mechanism (review 3, N5), not the comparison.** Against a width-matched IC × $k$ (the IC SE
times S's mean SE over the IC's in that row), S gains 0.001 to 0.010 at the first quartile, with lower
99% bounds from -0.003 to 0.001. IC × $k$ is not something a user can have, because $k$ is read from
S's own draws. What the reading shows is how S gains: it widens adaptively by row, where the IC's
curve is sparse, and carries little per-draw information beyond that. PV alone carries more
(0.020 at treated cause 2, lower bound 0.008), but its level is biased low and it loses S ≥ IC. A
shift of the IC interval by its skewness, $\mathrm{SE}\,\hat\gamma\,(2z^2 + 1)/(6\sqrt n)$ **[derivation]**,
gains nothing (-0.002 at treated cause 2).

| candidate | verdict |
| --- | --- |
| S | **if S** (8.1): the default by rev 3's ship rule (5.1), with the width-matched readings declared |
| IC | **if IC** (8.1): the default unchanged, with the floors |
| PV alone; PV where sparse | not a default: level biased low (2.1.6), and no S ≥ IC; a lead for (a2) |
| max(IC, PV) everywhere | not preferred: as S at the first quartile, and 1.7% to 4.7% wider at every median and upper-quartile row |
| repeated cross-fitting, median | rejected (split variance 0.3% to 1.9% of the efficient variance) |
| skewness shift | no gain at this law; a lead for (a2) only if a source supports it |
| full-refit bootstrap (d) | an option in (d); its BCa reading at the first quartile is (a2)'s next evidence |

**M2.** The registered excess spread of control cause 1 (SD 2.4% above the efficient SD at 1,000) is
a property of the estimator, not of the variance estimator: the oracle SE covers 0.950. S's coverage
there is 0.947 against the IC's 0.929. The share floor labels the cell experimental on either path.

#### 2.1.5 The band **[derivation]**

**If IC:** unchanged. **If S:** the multiplier band (`multiplier.py`, default `logit`, Mammen, 10,000
draws) standardizes each influence curve, and its critical value depends only on their correlation.
The band keeps that correlation from the influence curves and takes each half-width as the critical
value times the reported S SE on the reported scale. S is at least the IC SE for every target, so
each half-width is at least the IC band's and the band's coverage at least the IC band's; S converges
to the IC variance, so the band's asymptotic validity is unchanged. On either path the band thread's
PR 2 may change the default band; the (c) study measures whichever default is on main when it runs
(7.2).

#### 2.1.6 B1: why PV falls below IC at the gated times

**Runs.** `b1_diag.py`: 1,040 fresh draws (seeds `SeedSequence((20261113, 62, r))`), base law,
$n = 1{,}000$, each fitted twice, with the default library and with the true Cox model alone
(`CoxHazard("interaction")`), both cross-fitted with 10 folds; three fits per library failed
(`DataError`). Per target it records the IC variance and its plug-in, martingale and cross parts,
the PV variance and its two parts, and the same parts at the true nuisances by quadrature.
`b1_weights.py`: 600 more draws (seeds `(20261113, 63, r)`), the default fit, recording the PV
martingale term with the fitted and with the true weights $1/(\pi_0 S_{c,0})$, and, per estimate,
the IC's `variance_rel_sd`, so that S can be read. Both used 4 processes with one BLAS thread each.
Outputs: `b1_read.out`, `b1_weights_read.out`, `size_s.out`. Every variance is in units of the
closed-form efficient variance, so 1.000 is the truth at the true nuisances.

| target, default library | $n\,\widehat{\mathrm{Var}}(\hat\psi)$ | IC | PV | PV at the true nuisances | plug-in part, fitted / true | IC martingale part | PV martingale part, fitted / true | true Cox model only: PV martingale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| treated, cause 2, $t = 0.46$ | 1.054 | 0.874 | 0.886 | 0.998 | 0.017 / 0.009 | 0.861 | 0.869 / 0.989 | 0.864 |
| treated, cause 2, $t = 1.12$ | 1.086 | 0.929 | 0.900 | 0.999 | 0.028 / 0.021 | 0.905 | 0.872 / 0.977 | 0.864 |
| treated, cause 2, $t = 2.32$ | 1.063 | 0.976 | 0.927 | 0.999 | 0.048 / 0.043 | 0.932 | 0.878 / 0.956 | 0.870 |
| control, cause 1, $t = 1.12$ | 1.034 | 1.035 | 0.963 | 0.999 | 0.065 / 0.061 | 0.978 | 0.898 / 0.938 | 0.891 |
| control, cause 1, $t = 2.32$ | 1.075 | 1.050 | 0.999 | 1.000 | 0.115 / 0.112 | 0.944 | 0.885 / 0.888 | 0.868 |
| treated, cause 1, $t = 1.12$ | 0.920 | 1.024 | 1.032 | 1.000 | 0.079 / 0.078 | 0.948 | 0.953 / 0.922 | 0.951 |

1. **The formula is right.** At the true nuisances PV equals the efficient variance within 0.002 at
   all 18 targets, so the deficit is neither algebra nor quadrature.
2. **The deficit is in the martingale term at the fitted hazards, in the sparse cells.** It is 11%
   at treated cause 2 by the median, 8% by the upper quartile, 4% at control cause 1 by the median;
   in well-populated cells it vanishes or reverses (treated cause 1, 0.953 against 0.922).
3. **It is not selection.** The true Cox model alone gives the same deficit (0.864 at treated cause
   2 by the median).
4. **It is mostly not the weights.** With the true weights in place of the fitted ones, the term at
   treated cause 2 by the median moves from 0.873 to 0.889 against a truth of 0.978
   (`b1_weights_read.out`), a sixth of the gap; the mean fitted inverse propensity is 3.214 against
   3.245. The rest comes from the fitted hazards and the cumulative incidences built from them,
   which also enter the clever covariate $c_l$; these runs do not isolate which of those parts
   carries it.
5. **The IC shares the deficit and hides it.** Its realized martingale part is low in the same
   cells (0.905 against 0.977), but its plug-in part $\operatorname{Var}_n \hat F$ is inflated by
   the estimation noise in $\hat F(t \mid a, L)$ (0.028 against 0.021), so the IC ends above PV: mean
   PV SE over mean IC SE is 0.995, 0.981 and 0.970 in the three sparse rows at the gated times. Both
   lie below the estimator's own variance in this run (1.086 at treated cause 2 by the median; the
   registered run read 0.968 there, so this run's spread is about 2.5 Monte Carlo SEs high, and the
   finding is the comparison between the variance estimators, not the level of the SD).

**Consequence.** The deficit cannot be removed by swapping in true weights or dropping selection,
so PV alone is rejected as a default (2.1.4). PV's per-draw stability remains (coefficient of variation of the SE
0.091 against the IC's 0.173 at treated cause 2 by the median), and S uses it only as a floor under
the IC.

**S on the 600 draws** (`b1_weights_read.out`; coverage Monte Carlo SE about 0.010):

| target, first quartile | median `variance_rel_sd` | share switched | mean S SE / mean IC SE | coverage IC / S | predicted S SE ratio in the registered study (IC ratio) |
| --- | --- | --- | --- | --- | --- |
| treated, cause 1 | 0.168 | 0.928 | 1.033 | 0.948 / 0.962 | 1.031 (0.998) |
| treated, cause 2 | 0.377 | 1.000 | 1.083 | 0.913 / 0.938 | 1.001 (0.924) |
| control, cause 1 | 0.233 | 0.998 | 1.032 | 0.933 / 0.955 | 0.993 (0.962) |
| control, cause 2 | 0.178 | 0.988 | 1.032 | 0.952 / 0.957 | 1.037 (1.005) |
| RD, cause 1 | 0.185 | 0.952 | 1.024 | 0.937 / 0.952 | 1.000 (0.976) |
| RD, cause 2 | 0.249 | 1.000 | 1.055 | 0.918 / 0.940 | 1.018 (0.965) |

Pooled with the 1,037-draw run (where S equals max(IC, PV) at the first quartile, since 100% of
those draws switch at the sparse rows), S covers 0.966, 0.927, 0.947, 0.953, 0.940 and 0.941 at the six
first-quartile targets above, against the IC's 0.955, 0.898, 0.929, 0.948, 0.931 and 0.922 (the RDs
also pool the registered run, all on the identity scale); the 600-draw run is the more favourable of
the two (`rev3_sizing.out`). Rev 4 and rev 5 read the same 1,637 fits against the IC and a width-matched IC (2.1.4). At the median and upper quartile S
switches in 36% to 100% of draws, its mean SE is 0.2% to 4.7%
above the IC's, and its predicted SE ratios run 0.992 to 1.031. Coverage reads range-logit levels
and identity differences, the shipped interval. At $n = 1{,}000$ the 0.125 threshold flags most
first-quartile draws even in well-populated cells, so there S acts as max(IC, PV); at 4,000 the
medians halve and S should mostly equal the IC.

### 2.2 Part (b): one cause and three causes

The EIF and the walk are stated for any $J$ (item 10 Sec 3.1 **[relayed]**; `evaluate`,
`_targeting.py:131-171`, loops over causes). With $J = 1$, $c_1(u) = S(t)/S(u)$ and $v(u) =
c_1^2\, d\Lambda (1 - d\Lambda)$. With $J = 3$ the multinomial tilt carries three jumps per cell and
the negative cross terms of $v$ involve three causes. No new theory. What can go wrong in code is
indexing over $J$ in `Problem.weight`, the target order $p = (aJ + j)K + k$ (`evaluate`), and the
support function; the study and tests T-b1, T-b2 target that.

### 2.3 Part (c): ratios, restricted means, curve and E-value

**Risk ratio.** $\log(\psi_{1,j,t}/\psi_{0,j,t})$ with IC $D_1/\psi_1 - D_0/\psi_0$ (delta method),
already built in `build_estimates` (`result.py:243-329`); `ratio()` exposes it with
`ratio_contrast` and its odds-ratio and survival views.

**Restricted mean time lost.** $\mathrm{RMTL}_{a,j}(\tau) = E \int_0^\tau F_j(u \mid a, L)\, du$.
With $\hat F_j$ a step function on the grid, $\int_0^\tau \hat F_j = \sum_{u_m \le \tau}
\hat F_j(u_m) \Delta_m(\tau)$, $\Delta_m(\tau) = \min(u_{m+1}, \tau) - u_m$, exactly. Its EIF is
$\int_0^\tau D_{a,j,u}\, du$. On the sample $D_{a,j,u}$ is constant between grid points (every
observed time up to the last horizon is a grid point), so the EIF is $\sum_m \Delta_m(\tau)
D_{a,j,u_m}$ exactly **[derivation]**. $\mathrm{RMST}_a(\tau) = \tau - \sum_j \mathrm{RMTL}_{a,j}(\tau)$.

**It must enter the targeted vector.** The walk solves $P_n D_{a,j,t_k} \approx 0$ at the $K$
target times only. The registered study's targeting readings show the score also held at about 40%
of 100 random times on average (`targeting-readings.csv`, `mean_off_grid_share`), so
$P_n \int D_u du$ is not $o_P(n^{-1/2})$ in general, and a plug-in RMTL from a $K$-time fit has no
first-order guarantee. Item 10 Theorem 1 **[relayed]** covers the whole curve only on a grid of mesh
$O_P(n^{-1/3-\eta})$, which no user grid of a few times meets. So each declared $\tau$ adds the
targets $\mathrm{RMTL}_{a,j}(\tau)$, $a \in \{0, 1\}$, $j \le J$, to the walk; the score of RMST is
then solved by linearity.

**The direction carries grid weights in $O(nM)$ [derivation].** A target with grid weights
$\omega_m$ has clever covariate
$\sum_m \omega_m 1\{u \le u_m\} c^{(m)}_l(u) = 1\{l = j\} W(u) - \{\sum_{m: u_m \ge u} \omega_m F_j(u_m) - W(u) F_j(u)\}/S(u)$,
$W(u) = \sum_{m: u_m \ge u} \omega_m$: two reverse cumulative sums, the operation `_direction`
already performs for a single time (`_targeting.py:174-196`). A point target is the special case
$\omega = e_{m_k}$. So `Problem.target_index` (`_targeting.py:38-76`) generalizes to a weight matrix
`target_weights` of shape (targets, M), and `evaluate` reads it.

**Bounds.** RMTL and RMST lie in $[0, \tau]$; their differences in $[-\tau, \tau]$. They take the
range-logit interval with those bounds.

**Curve.** Only targeted points are reported (refusal C2). Interpolation between targets would be a
plug-in with no solved score.

**E-value.** An E-value limit is a monotone map of the RR limit (`evalue_limit_coverage.py:1-16`),
so the RR rows of the (c) study are the evidence; `_select_continuous` mirrors
`_select_time_to_event` (two arms' risks at one cause and time; every arm is static by construction).

**Refusing what the fit did not solve.** Every method reads targeted estimates or linear and smooth
functions of them. A smooth function of solved scores is solved to first order by the delta method,
so `contrast()` is allowed. Anything evaluated off the targeted set is refused (C1, C2).

### 2.4 Part (d): the full-refit bootstrap

**What is resampled.** Units with replacement, $n$ per replicate; every nuisance selected and fitted
again, the walk rerun. Copies of a unit share **every** fold: the cross-fitting folds
(`run_index_bootstrap`, `bootstrap.py:791`) and the selectors' `learner_folds`. Without the second,
a copy in the training part and its twin in the validation part leak, and the cross-validated
partial likelihood favours the larger Cox members on bootstrap samples, the failure Cai and van der
Laan describe for a cross-validation selector rerun on a bootstrap sample (`sources.md` §4(ii)).
Ties among copies are exact; the Breslow partial likelihood handles them (`cox.py:129`), and an event
and a censoring at one time keep the event-first order (`engine.py:516-518`).

**What the sources say.** No source read proves the validity of a full-refit bootstrap of a fit that
selects among a library by cross-validation. Cai and van der Laan (2020, *Int J Biostat* 16(2), read
as arXiv:1905.10299v2) prove it for a HAL-TMLE with the variation bound fixed (Theorems 3 and 4) and
warn that a rerun cross-validation selector makes the nonparametric bootstrap generally inconsistent
and anti-conservative (Discussion, arXiv pp. 36-37; Section 4). The bootstrap delta method for a
Hadamard-differentiable map is van der Vaart and Wellner (1996) Theorems 3.9.11 and 3.9.13
(**[relayed]** through Beutner and Zähle, arXiv:1510.06207; R3(i) not read first-hand).

**In sample, the default finite library [derivation].** The estimator composes M-estimators (Cox
partial likelihood, logistic likelihood, Breslow), an argmin over a finite library, and the walk.
Two cases. (1) A unique population minimizer of the selection loss: with folds on unique units, the
bootstrap CV loss converges to the same limit as the sample's, the same member is selected with
probability tending to one under both, and the fixed-member map is Hadamard differentiable, so the
bootstrap delta method applies. (2) Ties between correct members (the true model and a larger one
nesting it, as `main` and `interaction` on a law without the interaction): both give the same limit
and the same influence curve, so the selection noise does not enter the first-order term (review 1,
M5). Under misspecification of every member with a unique minimizer, case (1) holds. This argument
is a standard step **given** the textbook conditions, which R3(i) has not confirmed first-hand. So
B1 is studied and gated now, and its kind reads `supported` only once R3(i) is read and confirms the
conditions; until then it reads `experimental` with the reason "the bootstrap delta-method
conditions are not yet read first-hand". The design does not wait on R3(i).

**Cross-fitted.** No source read covers it; Cai and van der Laan's warning names exactly this design,
and the library's own cross-fitted bootstrap over-covers on the LTMLE cell recorded under
`X20-bootstrap` (`docs/roadmap.md:535`). Under `guide/science.md` a passing cell cannot carry
`supported` on study evidence alone. The cross-fitted bootstrap stays `experimental` ("no theorem
covers a bootstrap of a cross-fitted fit with a selected library; Cai and van der Laan (2020) warn
against it"), and its cell (B2) is reported only.

**Interval.** Percentile on the range-logit scale and BCa (`bootstrap.py:282-371, 398`), and the
studentized band (`bootstrap_band`, `bootstrap.py:594-642`) when `simultaneous=True`.

### 2.5 Part (e): time-varying treatment and covariates

**Estimand.** $\Psi^G = E_{P^G}[N^{d_j}(\tau)]$, the risk of cause $j$ by $\tau$ under the static
regime $G$ that sets treatment to $a^*$ at every treatment monitoring time and removes censoring
(Rytgaard et al. 2022, display (8), §2.2 **[relayed]**). Identification: positivity
$P_{Q,G} \ll P_{Q,G_0}$ and no unmeasured confounding at each treatment time (Assumptions 1 and 2
**[relayed]**).

**Targeting.** The covariate density is not modelled. The iterated expectations $Z_t$ and
$Z_{t,L(t)}$ are fitted as pooled regressions, $Z_{t,L(t)}$ is fluctuated by a logistic submodel
with clever weight $h^G_t = \prod_{s<t} dG^*_s / dG_s$, and each non-interventional intensity
$\lambda^x$, $x \in \{\ell, a, d_1, \dots, d_J\}$, by $d\Lambda^x(\varepsilon) = d\Lambda^x
\exp(\varepsilon h^G_t h^x_t)$, iterated to $|P_n D^*| \le \hat\sigma/(\sqrt n \log n)$ (§5, §7.3
**[relayed]**). The clever covariates are computed by backward recursion over the observed event
times (arXiv v1 App C.2 **[relayed]**).

**Competing risks: a natural extension (R1 (i) read).** The supplement's tangent-space and
projection lemmas are generic per counting process (Lemma S4, pp. S4-S5; Lemma S7, pp. S6-S9), and
the gradient is assembled as a sum over a list of processes (S1.5, pp. S9-S10; `sources.md` §2(i)).
The remainder is stated through $dQ_0 - dQ$ with $Q$ collecting every non-interventional factor
(S1.7), so adding death processes enlarges $Q$ and the product structure carries over. The one
single-death step is the last line of S1.5, $E_{P^{G^*}}[Y \mid \Delta N^d(t) = 1, \mathcal F_{t^-}]
= 1$. **[derivation]** With $J$ mutually exclusive absorbing death processes and $Y = N^{d_j}(\tau)$,
that conditional mean is 1 for $l = j$ and 0 for $l \ne j$, so the coefficient of
$N^{d_l}(dt) - \Lambda^{d_l}(dt)$ is $\prod_{s<t} (dG^*_s/dG_s)\,\{1\{l = j\} - E_{P^{G^*}}[Y \mid
\Delta N^{d}(t) = 0, \mathcal F_{t^-}]\}$, where $\Delta N^d(t) = 0$ means no death of **any** cause at
$t$. In continuous time conditioning on no cause-$l$ death is the same thing; on a grid with large
jumps it is not, because the death martingales at one time are correlated (covariance
$-d\Lambda_l d\Lambda_k$), and the coefficient that reduces to item 10's $c_l$ conditions on survival
through $t$, $S(t)$, not on $S(t^-)(1 - d\Lambda_l(t))$ (review 2, m2). T-e1's exact law has large jumps
so that the wrong conditioning fails. It reduces to item 10 Sec 3.1's $c_l$ when no $N^\ell$ or
$N^a$ jumps after baseline, and X70 (b) makes the same extension in discrete time. The paper does not
state this coefficient; it follows from its generic lemmas under three conditions the code states and
checks: (a) the death processes are mutually exclusive and absorbing (one event code per unit);
(b) no two processes jump at the same time for one unit (S1.6, p. S12), handled by the order rule
below; (c) only treatment and censoring are intervened on. Under `guide/science.md` this is a
standard step, so competing causes ship, with T-e1 and T-e2 on a competing-risk exact law as the
check. R1 found no open or defective step, so refusal C8 is withdrawn.

**Order within a time and ties.** S3.2's recursion runs over the pooled unique times, and within one
time its forward order is the intervention nodes $(N^c, A)$ of the previous time, then $N^d$, then
$N^a$, then $N^\ell$, then the covariate value $L$ (`sources.md` §2(iii)). The paper excludes
simultaneous jumps rather than ordering them. The engine adopts the paper's order as its tie rule: a
unit's death and its covariate change or treatment visit at one recorded time are read death first,
so the change is not in the history of that death's hazard. The docs state the rule.

**Donsker condition.** Lemma S8 (S2.4, p. S23; proof S2.5.1) needs each nuisance cadlag with bounded
sectional variation (Assumption S1) and a uniformly bounded $\prod_{s<t} dG^*_s/dG_s$; a bound on the
number of event times per unit is implicit in its finite-sum argument (`sources.md` §2(ii)). Part (e)
uses finite parametric learners in sample, which give a Donsker class directly, or cross-fitting,
which removes the condition; it bounds the weight product with the shipped floor, and labels experimental a fit with a unit
history longer than the longest the study measures.

**Relation to X70 (b).** X70 (b1) and (b2) implement Rytgaard's $Z$-form on the discrete node grid
of `LTMLE(survival_model="hazard")`. Part (e) is its continuous-time form. On a law whose
monitoring, covariate and event times all fall on an integer grid, the two EIFs coincide
**[derivation]** provided both order the jumps within one grid time the same way. Part (e) uses the
paper's order above; X70 (b2)'s within-node order, read from its merged code at `a5d13ce6`, is the
same under a shift map (3.5.4), and T-e3 states the order and checks agreement on such a law. (e) reuses
X70 (b2)'s exact laws, mutation controls and derivation notes, so it starts after (b2) merges.

**Supplement S3.2.** Read (R1 (iii)): it matches arXiv v1 App C.2 nearly word for word, so the
backward recursion of App C.2 is the published algorithm.

### 2.6 Part (f): what a paired cell can show

`concrete` 1.0.5 tilts only units whose received arm is the target's arm (`engine.py:11-13`;
`tilt="factual"`, `_targeting.py:375-376, 385-386`), uses the Euclidean norm, fits in sample, and
stops at a cutoff divided by a further 3 (`X91-G-design.md:210-211`). So:

- **Parity (P1).** cleverly with `tilt="factual"`, `cross_fit=False`, `norm="euclidean"`,
  `tol` matched to `concrete`'s rule, and the same two Cox models and logistic propensity, against
  `concrete` on the same draws: estimates should agree to the grid and tolerance difference PyTMLE
  measured (about 1e-3, `X91-sources.md` 8.8 **[relayed]**). This shows cleverly's path and
  stopping code reproduce an independent implementation of the factual form.
- **Correct law (P2).** Default cleverly against `concrete`: both unbiased; a paired-difference
  reading of RMSE and coverage.
- **Double robustness (P3).** Wrong hazard (treatment-only Cox), right propensity: `concrete` keeps
  a bias, cleverly does not. This is the factual-tilt mutation control seen from outside.
- **What no paired cell shows.** The all-unit tilt's correctness (only P3's contrast speaks to it),
  cross-fitting, the covariance norm, part (a)'s variance, restricted means, the bootstrap, part (e).

### 2.7 Linear-remainder verdict

**Not exposed** (`guide/linear-remainder-audit.md`, "The pattern"). (a)-(d) fit no regression or
mechanism on an estimated index: the hazards and propensity are fitted on $(A, L)$ and the remainder
is the plain product of 2.1.1. (a) changes a variance, not the estimator; S's switch reads the influence curve's own moments, not
a regression on an estimated index. (c) adds linear targets to
the same walk. (d) resamples the same estimator. (e): the $Z$ regressions are on observed history,
not on an estimated index, and the remainder is display (13), a product of $(\bar g_0 - \bar g)/\bar g$
and $(q_0 - q)$ with Remark 1's double robustness **[relayed]**, stated generically over the
non-interventional factors in supplement S1.7 (`sources.md` §2(i)), so adding causes keeps it a product.

## 3. Code (anchors at `d25c4631`)

### 3.1 PR A, part (a)

**(a1), on both paths.** `continuous_survival_support` (`result.py:65-171`) reads the three floors
of 5.1 from the default interval's rows: `MEASURED_REL_SD` ($r^*_{\mathrm{prim}}$, and
$r^*_{\mathrm{cal}}$ for event shares in [0.25, 0.40) only if the share floor falls),
`MEASURED_EVENT_SHARE` (lower edge 0.40 or 0.25) and `MEASURED_N` (1,000 or 500). The
`variance_rel_sd` floor labels **risks and RDs only**, the kinds 5.1 measures (review 4, m9); PR C's
RR, RMTL and RMST keep the functionals study's labels. `_fit_arrays` (`engine.py:651-653`) passes
each risk's and RD's `variance_rel_sd` (`cleverly.inference.sparse.influence_row`) to the support
function. An estimate above its floor reads experimental, with the value and the floor in the reason.

#### If S (rev 3's design, restored)

If Eric chooses S, PR A builds the following, and the ship rule of 5.1 decides whether `variance=`
defaults to `"switched"`; if the rule fails, PR A falls back to the IC path below.

**S on every reported quantity (review 2, N4).** PR C's `contrast()` and `ratio()` recompute a
variance from the stored influence curves (`smooth_contrast`, `ratio_contrast`), which is correct for
today's default but would put an IC variance beside S-reported inputs. PR A therefore adds:

- `predictable_variance` returns the **PV covariance matrix** over the whole targeted vector (every
  level of both arms, every cause and time, and PR C's restricted-mean targets), in the order of
  `evaluate`'s influence columns:
  $\hat\Sigma_{pv} = \widehat{\mathrm{Cov}}_n(\hat F) + \sum_a P_n \sum_{u_m} \hat S(u_m^-)\, \hat S_c\,
  \hat\pi\, \hat w_a^2\, V_a(u_m)$, with
  $V_a(u)_{pq} = \sum_l c_{l,p} c_{l,q}\, d\hat\Lambda_l - (\sum_l c_{l,p}\, d\hat\Lambda_l)(\sum_l c_{l,q}\,
  d\hat\Lambda_l)$ for targets $p, q$ of arm $a$ and zero across arms ($1\{A = 1\}1\{A = 0\} = 0$);
  $c_{l,p}$ carries $1\{u \le t_p\}$ for a point target and the grid weights of 2.3 for a restricted
  mean **[derivation]**, the matrix form of 2.1.3. Its diagonal is 2.1.3's variance. Cost
  $O(nMJP^2)$ for $P$ targets per arm.
- `ContinuousSurvivalResult` stores it (`pv_covariance`, with the target names) beside the influence
  curves, and `to_dict()` carries it.
- Every stored derived estimate (RD, log-RR, RMST, the restricted-mean differences) takes its PV
  variance as $g^\top \hat\Sigma_{pv} g$ with $g$ its gradient in the levels (RD $e_1 - e_0$; log-RR
  $(1/\hat\psi_1, -1/\hat\psi_0)$; RMST $-\sum_j e_{\mathrm{RMTL}_j}$), and S reads the switch on that
  estimate's own curve.
- `contrast()` and `ratio()`: under `"switched"`, after `smooth_contrast` or `ratio_contrast` gives
  the derived curve, the method computes the gradient on the reported scales (the analytic one if
  given, else the central differences `delta_method` uses, `inference/delta.py:471`, which PR A
  factors out so both paths share one gradient), forms $g^\top \hat\Sigma_{pv}[\text{names}]\, g$
  times the squared slope of the log or the transform, reads the derived curve's `variance_rel_sd`,
  and builds the estimate with `make_estimate(..., covariance_rule="switched", variance=...)`.
  `rmtl()` and `rmst()` with `versus=` reversed keep the stored estimate's variance and
  `variance_source` (negation does not change a variance).
- `smooth_contrast` or `ratio_contrast` called on `"switched"` inputs without a covariance refuses
  with a `CapabilityError` naming the result methods, so no path silently reports an IC variance for
  a contrast of S estimates.
- `make_estimate` (`influence.py:1638`) under `covariance_rule="switched"` requires the variance as
  an argument and stores `variance_source`. If Fix-5 merges first, its mechanism is reused.

The files:

- `src/cleverly/survival/_targeting.py`: new `predictable_variance(problem, result, weights) ->
  FloatArray` beside `evaluate` (`:131-171`), returning the PV covariance matrix above from the final
  hazards, survival, censoring weights and the clever covariates already computed by `evaluate`, with
  the floored weight of 2.1.3. One pass over the grid with the same reverse cumulative sums.
- `src/cleverly/survival/engine.py`: `__init__` (`:288-355`) gains `variance:
  Literal["switched", "influence_curve"]`, documented in the class docstring (`:230-287`, numpydoc).
  `_fit_arrays` (`:651-653`) computes the IC's `variance_rel_sd` per estimate
  (`cleverly.inference.sparse.influence_row`) and, under `"switched"`, the variance
  $\max(\hat\sigma^2_{IC}, \hat\sigma^2_{pv})$ where it exceeds `SPARSE_INFLUENCE_THRESHOLD`
  (0.125, `sparse.py:73`) and $\hat\sigma^2_{IC}$ elsewhere; the band block (`:654-667`) passes the
  reported SEs as half-width scales.
- `src/cleverly/survival/result.py`: `build_estimates` (`:243-329`) takes the variances and builds
  each estimate with `make_estimate` (`influence.py:1638-1743`) under a new `CovarianceRule`
  `"switched"`. The estimate keeps its influence curve (diagnostics and the band read it) and sets
  Fix-5's `variance_source` (`"influence_curve"` or `"predictable_variation"`, whichever was used).
  `continuous_survival_support` (`:65-171`) reads the three floors as in (a1) below, from the
  default interval's rows: `MEASURED_REL_SD` ($r^*_{\mathrm{prim}}$, and $r^*_{\mathrm{cal}}$ for
  event shares in [0.25, 0.40) only if the share floor falls), `MEASURED_EVENT_SHARE` (lower edge 0.40
  or 0.25) and `MEASURED_N` (1,000 or 500); `MEASURED_DEFAULTS` (`:48-58`) gains `variance`. `summary()` and `to_frame()`
  print `variance_source`.
- `src/cleverly/inference/influence.py:138`: `CovarianceRule` gains `"switched"`.
- `src/cleverly/_support.py`: the kind `"wald_switched"`, label "Wald interval, influence-curve variance
  raised to the predictable variation in sparse cells".
- `src/cleverly/survival/data.py:213-302` (`continuous_kwargs`): reads `variance` from the
  `TMLEMethod` inference settings if Fix-5 adds one there; otherwise the study route takes the
  default only, and `_READ` (`:186-206`) is unchanged.

#### If IC (rev 4's design)

- `src/cleverly/survival/_targeting.py`: a private `_predictable_variance(problem, result) ->
  FloatArray`, the per-target and per-RD PV variance of 2.1.3 (diagonal only), with the floored
  weight. It is on no result or public path; the study reads it through a study-side helper, and
  T-a1 to T-a6 test it.
- (a1) above. No change to `build_estimates`, `make_estimate`, `CovarianceRule`, `_support.py`, the
  band or `data.py`.

### 3.2 PR B, part (b)

- `src/cleverly/survival/result.py:65-171`: the `causes != 2` reason becomes `causes > 3`.
- `tests/studies/continuous_survival_causes.py`, `continuous_survival_causes_law.py` (new).

### 3.3 PR C, part (c)

- `_targeting.py:38-76`: `Problem.target_index` becomes `target_weights` (targets × M);
  `evaluate` and `_direction` (`:131-196`) read it. Point targets are unit vectors.
- `engine.py`: `restricted_horizons=` in `__init__`, validated (positive, at most the last arm's
  follow-up, C4); the grid extends to `max(horizons[-1], max(restricted_horizons))` (`:509-510`);
  the RMTL targets join the walk.
- `result.py`: names `rmtl_regimen[arm, cause @ tau=...]` (and `rmst_regimen[arm @ tau=...]`,
  `rmtl_difference`, `rmst_difference`) beside `level_name` and `contrast_name` (`:196-240`);
  methods `curve`, `contrast`, `ratio`, `rmtl`, `rmst`, `to_dict` on `ContinuousSurvivalResult`
  (`:332-462`) with refusals C1-C3. `continuous_survival_support` reads the new kinds:
  an RMTL or RMST at $\tau$ is labeled supported only when the share of observed events by $\tau$ lies
  between the share the functionals study measures at $\tau = 2.32$ (about 0.75) and the window's top,
  0.85, and experimental below it (review 2, m3: a restricted mean at an earlier $\tau$ weights the
  sparse early times more heavily **[derivation]**; rev 3 change to (c), made in PR C if it has not
  merged, else in PR A); a fit with one restricted horizon reads its
  pointwise risks and RDs as measured by the functionals study's rows (5.4), and a fit with more than
  one restricted horizon reads experimental ("the study targeted one restricted horizon"). The
  restriction is a separate check, not a `MEASURED_DEFAULTS` entry (`:48-58`), because its default
  `()` is not the only measured value. On the S path only, PR A later adds `variance` to
  `MEASURED_DEFAULTS`.
- `src/cleverly/sensitivity/evalue.py:538-552`: the refusal is replaced by `_select_continuous`.
- `src/cleverly/study.py:6626-6637` (`_estimate_continuous`): passes `restricted_horizons` from the
  estimand if `TimeToEvent` declares a `tau` (it does for the binned route's `rmst`); otherwise
  unchanged.

### 3.4 PR D, part (d)

- `engine.py`: `n_bootstrap`, `bootstrap_interval`, `n_jobs`; a `_refit(indices)` that reruns
  `_fit_arrays` on resampled rows; `run_index_bootstrap` (`bootstrap.py:791`) drives it with fold
  labels drawn on unique units, for the cross-fitting folds (`_stratified_folds`, `engine.py:217-223`)
  and for the selectors' `learner_folds` (`select_hazard`, `cox.py:429-502`; `_fit_propensity`,
  `engine.py:184-214`), which take a `groups=` argument of unit ids. Failed replicates are counted
  (C6).
- `result.py`: estimates carry the `BootstrapResult` (`bootstrap.py:145`) through
  `with_bootstrap`; support kinds `bootstrap`, `bootstrap_bca`, `bootstrap_band` read by
  `continuous_survival_support` per mode (in sample, cross-fitted).
- `data.py:186-206`: `_READ` gains the bootstrap settings.

### 3.5 PR E, part (e) (rev 6; code cited at cleverly-tmle `a5d13ce6`)

Part (e) is X70 (b2)'s node design (`LTMLE(survival_model="hazard")` with covariates after baseline
and a treatment at several nodes, cleverly-tmle #694) carried to continuous time, with the baseline
engine's walk doing the targeting inside each node. A node is a visit (a monitoring event), not a
grid time. Between two visits of a unit its history is fixed, and the death, visit and censoring
intensities run on the pooled grid of observed times, as in the baseline engine. Every number below
that depends on the pilot is an estimate until E2's pilot measures it.

**Three design choices, with the reason for each.**

| choice | taken | reason | rejected |
| --- | --- | --- | --- |
| what indexes the nuisances | the visit count $k$: segment $k$ runs from visit $k$ to the next exit, with the history $\bar O_k$ fixed | Rytgaard et al. index every nuisance by the number of event times so far, $f^x = \sum_k 1\{K(t) = k\} f^x_k(t, \bar O_k)$ (supplement display (17), Assumption S1, p. S21; `sources.md` §2(ii) **[relayed]**). It also makes X70 (b2)'s node $k$ the continuous engine's visit $k - 1$ on an integer grid (3.5.4), which T-e3 checks | one regression of $Z_{t,L(t)}$ pooled over all $t$ with no visit index (the paper's initial fits are regressions pooled over $t$, arXiv v1 App. C.4 **[relayed]**): its fit couples every time, which forces the iteration of §7.3 and loses the X70 bridge |
| how the continuation $Z_{t,L(t)}$ is held | one binned sub-distribution of the event time after the visit, over the bins $(u, \tau_{b_0}], (\tau_{b_0}, \tau_{b_0+1}], \ldots$ cut at the target times, by cause, fitted by the soft-label hazard loss | X70 2.5.3: one scalar regression per horizon and cause gives each horizon its own nuisance, so a risk curve can decrease and the causes can sum above one. The binned curve keeps each regime's plug-in non-decreasing in $\tau$ and the causes' sum at most one, by construction **[derivation]** | X70's option C (a scalar $Z$ per target), which is the paper's form read literally for one $\tau$ |
| how often each node is targeted | once, backward from the last visit index to the baseline segment, each node's walk after every later node is final (X70 (b2), `backward_pass`, `hazard_backward.py:971-1082`) | node $k$'s score terms read node $k$'s intensities and continuation, the clever weight and the targeted value $Z_{k+1}$ at the observed next visit; later nodes never read node $k$. So one backward pass solves every term, with node-specific fluctuation parameters **[derivation]**. Rytgaard et al. iterate updates until $|P_n D^*| \le s_n$ (§7.3, p. 2484 **[relayed]**). With regressions pooled over all times an update moves every time's fit, which the visit index and the per-node fluctuation avoid **[derivation]** | the iterated alternation of §7.3 over all nodes at once |

#### 3.5.1 Data layout

`ContinuousLongitudinalData.from_frame(data, *, id, start, stop, event, treatment, baseline,
time_varying, causes=None, decision=None)` reads the counting-process long format (`survival::tmerge`'s
layout): one row per interval between monitoring events. A row starts at a visit, where the
`time_varying` covariates $L(s)$ are measured and then the `treatment` $A(s)$ is decided; both are
constant on (start, stop]. A unit's first row starts at 0 (the baseline visit, holding $L(0)$ and
$A(0)$). Its rows are contiguous, and only its last row carries an event code (0 for censored at
the last stop). The container holds unit arrays (`time`, `event`, `baseline`, `n`) and visit arrays
(`unit`, `visit_time`, `visit_index` $k$, `covariates`, `treatment`, `previous_treatment`), with the
backend kept as `ContinuousSurvivalData` keeps it.

**Relation to `ContinuousSurvivalData`** (`survival/data.py:31-140`). The unit arrays are its
`time`, `event` and `baseline` columns. A frame with one row per unit is a `ContinuousSurvivalData`
with $A(0)$ as `treatment` and $L(0)$ added to `baseline`; `baseline_view()` returns that object,
and T-e5 fits both engines on it. Rows after the last target time are dropped at preparation,
since no target reads them.

**One visit process.** Rytgaard et al. keep two monitoring processes, $N^a$ (treatment visits) and
$N^\ell$ (covariate visits), and exclude their simultaneous jumps (S1.6, p. S12; `sources.md`
§2(i) **[relayed]**). The engine holds one marked visit process $N^v$: each jump records $L(s)$, then
$A(s)$. The generic lemmas apply to any list of counting processes (Lemmas S4 and S7), so the
gradient keeps its form with $N^v$ in place of the pair and no simultaneous jumps arise
**[derivation]**. A visit that measures covariates only, or decides treatment only, is a visit with
the other value carried forward.

**Decision visits.** `decision=` names a boolean column marking the visits where the
treatment can change (rev 7, review N3). At any other visit the treatment is carried forward, its
factor is one and is not fitted, and no rule is read there (3.5.2); without `decision=`, every visit
is a decision visit.

**Data errors** (`DataError`, raised before any learner): rows of one unit that overlap or leave a
gap; a zero-length row anywhere but last; an event code on a non-final row; a non-finite value; a
treatment level outside the declared levels; a treatment that changes at a visit `decision=` marks
as not a decision visit; a unit whose first row does not start at 0. A last row
of zero length is read by the order of 3.5.4. With an event code (a visit and a death at one time)
it is read death first: the visit is dropped, and a `UserWarning` names the count, which the record
keeps. With code 0 (a visit, then censoring at one time) the visit is kept.

#### 3.5.2 Estimands, and what is refused

A regime $r$ fixes $A$ at baseline and at every visit: a static level $a^*$, or a deterministic rule
$A(s) = d_r(s, k, W, L(s), A(s^-))$ evaluated at each observed decision visit (8.10, decided by the planner; the callable receives a
frame of those columns and returns levels). Between decision visits the regime's value is its value
at the last decision visit, so a rule never asks for a switch where the data cannot show one
(review N3). Censoring is removed. For
each regime, cause $j$ and target time $\tau$,

$$
\psi_{r,j,\tau} = P^{G_r}(T \le \tau,\ \text{cause } j),
$$

the risk had every unit followed $r$ at every visit (Rytgaard et al. display (8), §2.4, with
$Y = N^{d_j}(\tau)$; §2.2 allows dynamic regimes **[relayed]**). The fit reports each regime's risk of
each cause at each target time, and the risk difference of each regime against the reference
regime. `ratio()` gives the log risk ratio by the delta method, labelled as the baseline engine
labels it (`RATIO_REASON`, `result.py:175`).

Identification: positivity $P_{Q,G_r} \ll P_{Q,G_0}$ and
no unmeasured confounding at each treatment time (Assumptions 1 and 2 **[relayed]**), and censoring
independent of the outcome process given the observed history. The visit process is not intervened
on: its intensity is left as observed.

| id | request | reason | text |
| --- | --- | --- | --- |
| C7 (revs 6 and 7, replaces 1.2's) | a known stochastic policy, a modified treatment policy, an odds tilt, a continuous treatment, or an intervention on the visit intensity | `IMPLEMENTATION_GAP`, roadmap none (8.6) | "ContinuousLongitudinalTMLE estimates static regimes and deterministic rules at every decision visit; {kind} is not built in continuous time. The discrete-time hazard LTMLE fits known stochastic policies; their continuous-time submodel is not written." (An implementation gap, not a theory gap: X70 fits known policies $q_{r,k}$, `hazard_backward.py:14-19`; review N8) |
| C9 | `rmtl()`, `rmst()` or a restricted horizon on the result | `API_REDIRECTION` | "A continuous-time longitudinal fit targets the risks at its target times only; a restricted mean is not one of its targets." |
| C10 | a rule that returns a level outside the treatment's levels, or a missing value, at some visit | `DataError` | "rule {label!r} returned {value!r} at {count} visits; it must return one of the treatment levels {levels}." |
| C11 | a target time past the follow-up of the units following some regime at baseline | `DataError` | the baseline engine's follow-up text (`engine.py:1372-1381`), with "the units following regime {label!r}" for "arm" |
| C12 | no event of a cause at or before the first target time among the units following some regime at baseline | `DataError` | the baseline engine's text (`engine.py:1361-1371`), likewise |
| C13 | a user learner (any nuisance) with `cross_fit=False` | `MethodConfigurationError` | "an in-sample fit takes the default finite libraries; Lemma S8 of Rytgaard et al. (2022) needs nuisances of bounded variation, which a user learner fitted in sample does not guarantee. Use cross_fit=True." (The baseline engine already needs `cross_fit=True` for a user treatment learner, `engine.py` class docstring.) |
| C14 (rev 7) | a treatment with more than two levels | `IMPLEMENTATION_GAP`, roadmap none (8.6) | "ContinuousLongitudinalTMLE fits a binary treatment: the treatment model at each visit is a binary logistic library (`_fit_propensity`, `engine.py:372-405`). A treatment with {count} levels is not built." |
| C15 (revs 7 and 7.1) | a cap $K^*_r < 1$: some outer training fold holds fewer than $m = 5$ units that follow regime $r$ at baseline and visit before the last target time (3.5.3) | `DataError` | "regime {label!r}: training fold {fold} holds {count} units that follow it at baseline and visit before {tau}, fewer than {m}, so no visit after baseline can be modelled. Use fewer folds, more units or an earlier last target time." |

**W1** (rev 7, review S7; `UserWarning`, recorded): fewer than 30 units following a regime through
every decision visit are at risk at the last target time. Their weights are large, the text names
the regime, the count and the target, and the label is experimental (3.5.9).

**W2** (rev 7.1, review R7-1; `UserWarning`, recorded): the estimated share of a regime's followers
with more than $K^*_r$ visits before a target time (3.5.3) is above 0.05. The text names the regime,
$K^*_r$, the share and the target, and says that it bounds the gap between the reported risk and
the risk under the regime at every visit.

The engine takes no `variance=`, `n_bootstrap=` or `restricted_horizons=` argument (3.5.7 says why
for the variance). The `CausalStudy` route is not extended: `TimeToEvent(grid="continuous")` keeps
reading one row per unit.

#### 3.5.3 Nuisances

Every intensity is a calendar-time model on the segment rows $(s_k, \text{stop}]$, with delayed entry
at $s_k$ and the design $x_k = (W, L(s_k), A(s_k), A(s_{k-1}), k, s_k)$, which is constant on the
segment (the Andersen-Gill form). Each is pooled over $k$ and fluctuated per node. Each segment's
hazards are evaluated with $A(s_k)$ set to the regime's value at the observed history: the slot rule
of X70 (b2) (`_multinode_slots`, `hazard_backward.py:477-509`; `_current_level_designs`,
`hazard.py:1577-1592`).

| factor | part | fitted on | default learner | fluctuated |
| --- | --- | --- | --- | --- |
| cause hazards $\lambda^{d_l}(t \mid \mathcal F_{t^-})$ | $Q$ | segment rows, event: death of cause $l$ at stop | the three Cox models of `default_library` (`cox.py:679`), selected by cross-validated partial likelihood (`select_hazard`, `cox.py:603`), with delayed entry | yes, as an exit of the segment |
| visit intensity $\lambda^v(t \mid \mathcal F_{t^-})$ | $Q$ | segment rows, event: the next visit at stop; a death at a visit time is moved below it (3.5.4) | the same | yes, as an exit |
| censoring $\lambda^c(t \mid \mathcal F_{t^-})$ | $G$ | segment rows, event: censoring; deaths moved below ties as `engine.py:1473-1475` does | the same | no; it enters the clever weight |
| treatment $\pi(a \mid \mathcal F_s, L(s))$ at baseline and every decision visit | $G$ | decision-visit rows, design $x_k$ without $A(s_k)$ | main-terms and L1 logistic, selected by cross-validated log loss (`_fit_propensity`, `_logistic_candidates`, `engine.py:341-405`) | no |
| continuation $\nu_k(b, l \mid u, \bar O_k)$, the binned law of the event time after a visit at $u$ ($Z_{t,L(t)}$ of the paper) | $Q$ | the visits $k + 1$ of units following $r$ through visit $k$; soft outcome: node $k + 1$'s targeted binned sub-distribution at $u$ | the weighted-fraction construction of `fit_continuation` (`hazard_backward.py:777-872`) with a main-terms and an L1 logistic member on the soft labels, selected by cross-validated log loss | yes, by a tilt of its bin hazards |
| the law of $L(s)$ | | never modelled (Rytgaard et al. §5, p. 2481, and Discussion, p. 2489 **[relayed]**) | | |

**Model restriction (rev 7, review S2).** Every factor reads the history only through $x_k$, so the
fit assumes that the intensities, the treatment model and the continuation depend on $\bar O_k$ only
through $W$, $L(s_k)$, the current and previous treatment, $k$ and $s_k$. The paper indexes them by
the whole $\bar O_k$ (display (17) **[relayed]**). The record states this as a restriction of the
observed-data model in the words of X70's `markov_restriction` (`longitudinal/data.py:248-269`), and
the docs repeat it. A user who suspects longer memory adds summaries (lags of $L$, cumulative
treatment, time since the last switch) as `time_varying` columns, which then enter $x_k$.

**Visit cap (rev 7.1, review R7-1).** The engine models at most $K^*_r$ visits per unit for regime
$r$. Before any learner, $K^*_r$ is the largest $K$ at which every outer training fold (the full
sample when `cross_fit=False`) holds at least $m = 5$ units that followed $r$ through visit $K - 1$
and visit a $K$-th time before $\tau_K$; $m$ is a module constant, `VISIT_CAP_MIN_FOLLOWERS`. Every
continuation for $k < K^*_r$ then has at least $m$ soft labels in every fold. Visits after $K^*_r$ are
ignored: their rows merge into segment $K^*_r$, which runs from $s_{K^*_r}$ to the unit's exit with
the design $x_{K^*_r}$, has deaths as its only exits and needs no continuation. Setting the visit
intensity to zero there instead would give a follower who does visit an exit of probability zero,
the S1 problem.

**What the fit targets past the cap.** For a unit with more than $K^*_r$ visits before $\tau$, the
treatment and covariates recorded after visit $K^*_r$ are not read, so it counts as following $r$
when it followed $r$ at baseline and at its first $K^*_r$ visits. The fit therefore targets

$$
\psi^{(K^*)}_{r,j,\tau} = P^{G_{r,K^*}}(T \le \tau,\ \text{cause } j),
$$

the risk had every unit followed $r$ at baseline and at its first $K^*_r$ visits, with treatment at
later visits left as it would evolve without intervention, and censoring removed. The two
interventions agree on every path with at most $K^*_r$ visits before $\tau$, so
$\lvert \psi^{(K^*)}_{r,j,\tau} - \psi_{r,j,\tau} \rvert \le P^{G_r}(N^v(\tau) > K^*_r)$ **[derivation]**.

**Bias, and what the record keeps.** On static-regime risks the cap is a bias of unknown sign,
bounded by that probability. With $m$ fixed, $K^*_r$ grows with $n$ so that the probability is
$O_P(1/n)$ under bounded weights, which is $o(n^{-1/2})$; the target of inference stays $\psi_r$, and
on a scheduled design $K^*_r$ reaches the true bound with probability tending to one (review R7-1)
**[derivation]**. Paths past the cap are also where the merged segment's hazards and censoring read
the history at visit $K^*_r$ only, so any misfit there acts on the same mass.

The record keeps
$K^*_r$ and, for each regime and target time, the share of followers through visit $K^*_r$ who visit
again before $\tau$, weighted by $\tilde h_{K^*_r}$, as the estimate of the bound. It is not called a
model restriction. W2 warns above 0.05 (3.5.2), and 3.5.9 labels an estimate experimental when its
share is above the largest E2 measured.

`CoxHazard.fit`, `StratifiedNelsonAalen.fit`, `partial_log_likelihood` and `select_hazard` gain
`entry=` (risk set $\{i : \text{entry}_i < t \le \text{stop}_i\}$), built on `_risk_sets`
(`cox.py:98-117`); `entry=None` keeps every shipped fit bit for bit (T-e13). Delayed entry stays out
of the baseline engine's public scope (1.3). Cross-fitting follows X70 (b2): each outer fold runs an
untargeted backward pass on its training rows, the held-out predictions are stitched, and one pooled
pass walks every node with the stitched fits as offsets (`hazard_backward.py:73-77`; `fold_hazards`,
`:1197`; `_stitched_continuations`, `:1564`). Folds are assigned per unit and broadcast to the unit's
segment and visit rows, in the outer cross-fitting (`_stratified_folds`, `engine.py:407`, on the unit
arrays) and in the inner cross-validation of every library (the `folds` labels of `select_hazard`,
`cox.py:603-625`, and of the treatment and continuation libraries), so no unit's rows straddle a
fold (rev 7, review S4; T-e21).

**Clever weights (rev 7, review B1).** Node $k$'s rows are the units that reached visit $k$ following
$r$ through visit $k - 1$, whether or not they follow it at visit $k$. Each row has two weights at
$u$ in its segment. The slot weight is

$$
\tilde h^{G_r}_k(u) = \prod_{m < k} \frac{1\{A_i(s_m) = d_r(\cdot)\}}{\pi(A_i(s_m) \mid \mathcal F_{s_m})}
\cdot \frac{1}{\pi(d_r(s_k) \mid \mathcal F_{s_k})}
\cdot \frac{1}{S_c(u^- \mid \bar O_k,\ A(s_k) = d_r(s_k))},
$$

a function of the row's history before visit $k$, its $L(s_k)$ and the regime's level, never of the
observed $A(s_k)$. Censoring after visit $k$ reads $A(s_k)$ (3.5.4), so $S_c$ is evaluated at the
slot. The score weight is $h^{G_r}_k(u) = 1\{A_i(s_k) = d_r(s_k)\}\, \tilde h^{G_r}_k(u)$, which for a
follower is the paper's weight at the observed history. The tilt uses $\tilde h_k$ on every row, and
$h_k$ decides which factual exits and next visits count in the score (3.5.6).

The cumulative denominators are floored at `g_bounds` (`"auto"` = $5/(\sqrt n \log n)$, `_floor`,
`engine.py:925-929`). The floored weights enter the score and the influence curve as in the baseline
engine, and the record keeps the share of weighted cells where the floor binds.

#### 3.5.4 Order within one time

**The paper's order** (supplement S3.2, displays (23)-(27); `sources.md` §2(iii) **[relayed]**).
The recursion runs over the pooled unique times. Within one time $t$ the forward order is $N^d(t)$,
$N^a(t)$, $N^\ell(t)$, the value $L(t)$; the intervention nodes $A(t)$ and $N^c(t)$ are integrated
out at the start of the next interval.

The relayed text lists $N^c$ before $A$ in that backward
integration, so the engine reads $A(t)$ before $N^c(t)$ forward **[derivation]**. The order of the two
intervention nodes does not move the estimand of a regime that removes censoring; it sets only which
history the censoring model reads, and it agrees with X70's `include_current`, under which
censoring at node $k$ reads $A_k$ (review N7). With one visit process: death, then the visit ($L(t)$, then $A(t)$), then
censoring. Simultaneous jumps are excluded, not ordered, so the engine adopts this order as its tie
rule (rev 2, 2.5).

**X70 (b2)'s order at a node, verified at `a5d13ce6`.** The survival panel's order is
$W, L_1, A_1, C_1, Y_1, L_2, A_2, C_2, Y_2, \ldots$ (`longitudinal/data.py:23`). Node $k$'s hazard
reads $[W, L_1, \ldots, L_k, A_1, \ldots, A_k]$ (`history_design(time, include_current=True)`,
`longitudinal/data.py:3469-3483`, called at `hazard.py:1400` and, for the slots, `:1590`), so $L_k$ and
$A_k$ precede $Y_k$. Its risk set is the rows uncensored through $k$ and event-free before $k$
(`event_indicators`, `hazard.py:1293-1294`), so $C_k$ precedes $Y_k$. The continuation conditions on
$(H_k, A_k = a, C_k = 1, Y_k = 0)$ (`hazard_backward.py:21`), so $Y_k$ precedes $L_{k+1}$. The order
is $\ldots, Y_{k-1}, L_k, A_k, C_k, Y_k, L_{k+1}, \ldots$

**The shift map.** Put X70's $(L_k, A_k)$ at visit time $k - 1$, $C_k = 0$ at time $k - 1/2$, and
$Y_k$ at time $k$. At each integer time the continuous order (death, visit, censoring) is then X70's
sequence, so on such a law the two EIFs coincide term by term **[derivation]**. The visit term
vanishes there, because every unit at risk visits at every integer time ($d\Lambda^v = 1$). T-e3
checks the agreement and T-e1 checks the visit term on a law with random visits.

**How the engine applies the order.**

- Exits at $u$ form one multinomial cell: $dE_{d_l}(u) = d\Lambda^{d_l}(u)$ and
  $dE_v(u) = (1 - \sum_l d\Lambda^{d_l}(u))\, d\Lambda^v(u)$, the visit hazard among those who did not
  die at $u$. Segment survival is $S_k(u) = \prod (1 - \sum_e dE_e)$.
- The visit-intensity fit moves each death time below the visit times it ties with, and the
  censoring fit moves each death time below the censoring times it ties with, by half the smallest
  gap between distinct times (the shift of `engine.py:1473-1475`).
- A censoring that ties with the unit's own visit (a final zero-length row with code 0) moves above
  the visit by half that gap, so the censoring model reads the post-visit history. No event time lies
  in between, so no hazard changes.
- Death jumps are bounded by `bound_jumps` (`_chunked.py:1007-1050`, `JUMP_BOUND` at `:67`), with its
  warning and experimental label. A fitted visit jump of one or more is kept at exactly one only at
  a time where every row of the node at risk then has its next visit there (a scheduled visit, as on
  law (M)); the multinomial tilt keeps it at one. Under cross-fitting this is judged per fitted row
  and time on the pooled pass's full-sample rows, since a stitched held-out prediction can reach one
  where the fold's training rows all visited (rev 7.1). Anywhere else it is bounded at $1 - $ `JUMP_BOUND`
  with the same warning and label, because a row there shows no exit and would get an arbitrary
  score and an infinite tilt loss (rev 7, review S1; T-e22).

#### 3.5.5 The clever covariates and the EIF

Fix a regime, a node $k$ and a row (a unit that reached visit $k$ following the regime through visit
$k - 1$). On the grid $u_m \in (s_k, \tau_K]$, target $p = (j, \tau)$ gives each exit a value:

$$
v^p_{d_l}(u) = 1\{l = j\}\, 1\{u \le \tau\}, \qquad v^p_v(u) = 1\{u \le \tau\}\, \bar Z^p_{k+1}(u),
\qquad \bar Z^p_{k+1}(u) = F^{\nu}_j(\tau \mid u, \bar O_k),
$$

where $F^\nu_j(\tau \mid u, \bar O_k)$ is the cause-$j$ incidence by $\tau$ of the binned curve
$\nu_k(\cdot \mid u, \bar O_k)$ started at $u$. The value after time $t$, with no exit yet, is

$$
Z^p_k(t) = \sum_{t < u \le \tau} \frac{S_k(u^-)}{S_k(t)} \sum_e v^p_e(u)\, dE_e(u),
$$

computed without cancellation by `conditional_risk`'s swap (`_targeting.py:201-221`) with the sum
over exits inside. The clever covariate of exit $e$ is $c^p_e(u) = v^p_e(u) - Z^p_k(u)$, and

$$
D^p = Z^p_0(0) - \psi^p + \sum_k \Bigl[\sum_e \int_{\text{seg } k} h_k(u)\, c^p_e(u)\, \{dN_e(u) - Y_k(u)\, dE_e(u)\}
+ 1\{\text{visit } k + 1 \text{ seen}\}\, h_k(s_{k+1}^-)\, \{Z^p_{k+1}(s_{k+1}) - \bar Z^p_{k+1}(s_{k+1})\}\Bigr],
$$

with $Y_k$ the at-risk indicator of segment $k$ and $dN_v$ the next visit. **[derivation]** This is
display (19) of Rytgaard et al. (**[relayed]**) with $N^v$ for the monitoring pair, the death terms
split by cause as in 2.5, and the death and visit terms written as one multinomial cell. Lemma S7's
projection onto a cell's tangent space, $\sum_e (E[Y \mid e] - E[Y \mid \text{none}])(dN_e - dE_e)$,
is the same in either coordinate system. The "none" value is $Z_k(u)$, the value given survival
through $u$, which is 2.5's conditioning on $S(t)$ (review 2, m2).

**Three reductions, each a test.** With no visits after baseline, $c^p_{d_l} = 1\{l = j\} -
(F_j(\tau) - F_j(u))/S(u)$, item 10's $c_l$ (T-e5). On the integer grid with certain visits, $c_{d_l} =
1\{l = j\} - M_k$ and the visit term vanishes under the guard below, so $D^p$ is X70's regrouped EIF
(`hazard_backward.py:27-38`) (T-e3). With one bin and one cause, the continuation's tilt below is the
logistic submodel of Rytgaard et al. §5.1 (a check beside T-e1).

**A guard (rev 7, review S1).** Where $S_k(u) = 0$ (a certain visit, as on the integer grid), the
"none" outcome has probability zero. On a row that exits, the projection's total is the same for any
finite value $z$ of $Z_k(u)$, since $\sum_e (v_e - z)(1_e - p_e) = \sum_e v_e (1_e - p_e) - z(\sum_e
1_e - 1)$, but its split between terms is not **[derivation]**. The engine sets $Z_k(u) = v^p_v(u)$
there: the visit term is then zero, the death coefficient is $1\{l = j\} - \bar Z^p_{k+1}(u)$, and the
per-term reductions above hold. With $Z_k(u) = 0$ instead, a death-1 cell at cause hazards 0.25 and
0.25 and $\bar Z = 0.4$ splits its total 0.55 into deaths (0.75, 0) and visit $-0.20$, against (0.45,
0.10) and 0 under the guard (the review's check). The guard acts only where a visit jump is exactly
one, which 3.5.4 allows only where every row visits; T-e2d is its mutation and T-e3 exercises it.

#### 3.5.6 Targeting

Each regime runs its own backward pass (X70 runs one per regimen, `target_time_varying`,
`hazard_backward.py:1322`). Node $k$'s walk is the baseline engine's universal walk (`run_walk`,
`_chunked.py:622`) over that regime's $J \times K$ targets, with the covariance norm held at the
initial fit (`_metric`, `_targeting.py:447-458`). Its submodel tilts two families with one step:

- **exits:** `tilt_jumps` (`_targeting.py:415-444`) over the $J + 1$ exits of every row and grid
  time, with direction $\sum_p \omega_p\, \tilde h_k(u)\, c^p_e(u)$ on every row of the node ($\omega$
  the walk's direction over targets), so the tilted slot curve is a function of the slot design. The
  score sums $h_k(u)\, c^p_e(u)\{dN_e(u) - Y_k(u)\, dE_e(u)\}$, so only followers' factual exits
  count. This generalizes `_direction` (`_targeting.py:380-412`, `own[l] - shared`) to row-varying
  exit values;
- **continuation:** the bin hazards of $\nu_k$ at every row and every visit-grid time $u$ of its
  segment, tilted multinomially with covariate $\tilde h_k(u)$ times the bins' clever covariate (X70's
  $\kappa^{l,\nu}$ over later nodes, now over later bins). The loss is the soft-label hazard
  log-likelihood at the followers' observed visits (weight $h_k$), whose score at zero is the covariate term: X70's
  counting-process identity (`hazard_backward.py:40-50`) holds on the coarsened time, because every
  target sits at a bin edge **[derivation]**. The tilt is a function of $(u, \bar O_k)$, so it applies
  at the counterfactual visit times where no data sit.

After a node's walk its targeted segment, evaluated at the slot, gives node $k - 1$'s soft outcome:
the binned sub-distribution of the event time from $s_k$, the analogue of `pseudo_distribution`
(`hazard_backward.py:730-764`).

**Why the slot weight (rev 7, review B1).** Node $k - 1$'s soft outcome reads $Z_k(s_k)$ at the slot
for every row of node $k$, including the rows that leave the regime at visit $k$. Double robustness
needs that value free of the observed $A(s_k)$, so that $E_0[h_{k-1} Z_k] = E_0[h_{k-1}\, 1\{A(s_k) =
d\}\, Z_k / \pi_0]$ **[derivation]**. A direction carrying $1\{A(s_k) = d\}$ would leave the deviating
rows' slot curves at the initial fit: the factual tilt of `concrete` 1.0.5, which the baseline engine
keeps only as a mutation control (`tilt="factual"`, `_targeting.py:554-556`, `engine.py:471-472`).
X70 reaches the same end with $\kappa$ as the covariate and the ratio in the loss weight
(`hazard.py:3030-3031`, `hazard_backward.py:678-690`). Part (e) keeps the ratio in the direction,
where `tilt_jumps` and `_direction` take it; both forms solve the same score equation, and T-e16b is
the factual-tilt mutation.

**Stopping.** Rytgaard et al. stop at $|P_n D^*| \le s_n = \hat\sigma_n/(\sqrt n \log n)$ (§7.3
**[relayed]**), which is the baseline engine's standardized cutoff (`default_cutoff`,
`_targeting.py:579-593`). $P_n D^p$ sums the nodes' score parts. Node $k$'s walk stops when each
target's node part, standardized by the target's whole-curve $\hat\sigma_p$ from the initial pass, is
at most $s_n / N$, with $N$ the number of the regime's nodes holding a row, counted before the pass.
The later walks, at earlier nodes, leave node $k$'s part unchanged, because $G$ stays fixed during the
pass and each walk fluctuates only its own segment and continuation; so every target's total is then
at most $s_n$ (**[derivation]**, confirmed by review N1). The record stores each node's and the total
standardized score, and a node walk that stops on its cap warns, as the baseline walk does.

The baseline divides by the current $\hat\sigma$ (`standardized`, `_targeting.py:507-521`); part (e)
holds the initial one, so that the $N$ cutoffs add up to one bound. A running-total rule, which stops
node $k$ once $|\sum_{m \ge k} P_n D^p_m| / \hat\sigma_p \le s_n$, also bounds the total and takes
fewer steps (review N1). The per-node cutoff is kept because each node's record then stands alone,
and T-e12 tests it.

#### 3.5.7 Influence curve and variance

Each unit's influence curve is the sum of its rows' score parts over the nodes, at each node's final
state, plus $Z^p_0(0) - \psi^p$. The variance is $P_n \hat D^2$ (Rytgaard et al. §8, display (27)
**[relayed]**), and `build_estimates` (`result.py:872`) builds the estimates. Levels take the
range-logit interval (Fix-3 E1, decision 2026-11-12), and differences take the shipped default for
differences. `simultaneous=True` adds the multiplier band over every risk and difference, labelled
`BAND_SUPPORT` (`result.py:468`).

**The switched variance does not carry over.** Its predictable variation integrates each martingale
increment's conditional variance under the fitted law (2.1.3). For the death and visit exits that is
computable: `_multinomial_moment` (`_targeting.py:600-632`) extends to $J + 1$ exits with row-varying
values. For the covariate term it is $\operatorname{Var}(Z_{k+1}(s) \mid \text{visit at } s, \bar O_k)$,
which needs the conditional law of $L(s)$, the factor the method avoids (§5). Estimating it by a
second regression of squared pseudo-outcomes is covered by no source and no study. So the engine
takes no `variance=` argument, every estimate carries `variance_source="influence_curve"`, and
part (e)'s own `variance_rel_sd` floor, read from E2's rows, labels sparse rows (3.5.9), because
(a1)'s constants were read where the S interval served sparse cells (review S6).

**Expected direction (rev 7, review S6).** Where $G$ is modelled correctly and the continuation only
approximately, as in E2's default cells, $P_n \hat D^2$ over-states the estimator's variance. The
estimation of $G$ removes the projection of $D$ onto $G$'s tangent space, which vanishes only when $Q$
is right **[derivation]**; it is the usual conservativeness of the influence-curve variance in a
double-robust estimator with $G$ estimated, and no source in `sources.md` states it for this method.
E2 therefore expects an SE ratio at or above one at its calibration rows and declares that reading
(5.7).

#### 3.5.8 Memory and the block walk

Each node's walk works through blocks of rows, as the baseline walk does (`blocks`, `chunk_size`,
`for_blocks`, `_chunked.py:76-185`), on that node's grid from $s_k$, reduced to the times where an
exit jumps (`Problem.expand`/`kept`, `_targeting.py:65-100`). The continuation is held only at
visit-grid times, since $dE_v = 0$ elsewhere. The `Plan` protocol (`_chunked.py:304-340`) and
`_Walker` (`:399`) take the regime count $R$ and the exit count $E$ from the plan in place of the
fixed 2 arms and $J$ causes, and gain a hook for the continuation family. The baseline engine passes
$R = 2$, $E = J$ and no hook. This is a refactor of shipped code, so `test_continuous_survival_blocks.py`
and `tests/unit/_continuous_dense_golden.py` must pass unchanged, and no study regenerates.

`_memory.py` gains `longitudinal_peak_bytes` beside `peak_bytes` (`:323`). Before any learner the fit
predicts its peak from the largest node's rows, its grid, $E$ and the $K \times J$ continuation cells,
and refuses through `check_memory` (`:580`) over `max_memory_bytes`. `resident_blocks`
(`engine.py:2267`) keeps blocks between passes, and `n_jobs` changes the run time only (T-e17).

#### 3.5.9 Support labels

`continuous_longitudinal_support` in `longitudinal_result.py` follows `continuous_survival_support`
(`result.py:252`). Until E2's record passes, every estimate reads experimental with the reason "no
registered study measures the continuous-time longitudinal TMLE yet (continuous-time-longitudinal is
declared and pending)". After E2, a risk or difference reads supported only when every condition
holds:

| condition | value from E2 | why |
| --- | --- | --- |
| cross-fitted, default libraries | as measured | the study measures that configuration |
| regime kind | static; rules only if the rule rows pass | each kind has its own rows |
| causes | the study's count (two) | (b) labels cause counts the same way |
| $n$ | at least the study's 1,000 | `MEASURED_N` pattern |
| event share at the target time | inside the window E2's gated rows reach | part (e)'s own window; (a1)'s 0.40 share floor does not transfer (review S6) |
| `variance_rel_sd` | at most `LONGITUDINAL_REL_SD`, part (e)'s own constant from E2's committed floors file: the largest median rung at which every gated primary row at or below it passes | (a1)'s constants (`MEASURED_REL_SD` and the share floor, `result.py:47-73`) were read where the S interval served sparse cells; an IC-only interval needs its own, which certifies only the range E2's rows reach (review S6) |
| followers of the regime at risk at the last target time | at least the fewest that E2's gated rows saw | positivity at later nodes (review S7); below 30 the fit also warns (W1, 3.5.2) |
| visits per unit | modelled up to $K^*_r$ by construction; the weighted share of followers past $K^*_r$ at most the largest E2's gated rows saw | Lemma S8 needs a bound on the event times per unit, implicit in its finite-sum argument (`sources.md` §2(ii) **[relayed]**); the share bounds the cap's gap to $\psi_r$ (3.5.3) |
| weight-floor share and jump bound | at most the measured share; no jump bound acted | as the baseline engine |

The ratio and the band stay experimental (`RATIO_REASON`, `BAND_SUPPORT`) until evidence of their
own exists. **Never supported:** a fit with a user learner for any nuisance. A study measures fixed
libraries and can never measure an arbitrary learner, which is the baseline engine's rule
(`default_nuisances`, `result.py:259`). In sample such a fit is refused outright (C13), because
Lemma S8 holds only for nuisances of bounded sectional variation and nothing checks that for an
arbitrary learner. Every other experimental label can move with a study.

#### 3.5.10 Modules and files

| file | content | reuses |
| --- | --- | --- |
| `src/cleverly/survival/_longitudinal_data.py` (new) | `ContinuousLongitudinalData`, `from_frame` with `decision=`, `baseline_view`, the order rule of 3.5.4, segment and visit arrays, the visit cap $K^*_r$ and the merged segment past it, and (only if PL2 needs it, 4.5) a private row-weight seam that no public argument reaches | `utils.frames`, as `ContinuousSurvivalData.from_frame` does (`data.py:71-140`) |
| `src/cleverly/survival/_longitudinal_nuisance.py` (new) | segment rows, exit, censoring and treatment fits, the continuation fit, unit-level folds and fold stitching, slot and score weights | `select_hazard`, `HazardSource` (`_chunked.py:1061`), `_fit_propensity`, `_stratified_folds` (`engine.py:407`), `fit_continuation`'s construction |
| `src/cleverly/survival/_longitudinal_targeting.py` (new) | `NodeProblem`, segment curves, `evaluate_node_rows`, the node direction, the continuation tilt and its score, the binned soft outcome | `curves`, `_before`, `_after`, `conditional_risk`, `tilt_jumps`, `_metric`, `default_cutoff` (`_targeting.py`) |
| `src/cleverly/survival/longitudinal.py` (new) | `ContinuousLongitudinalTMLE(horizons, *, regimes, reference=None, causes=None, cross_fit=True, n_folds=10, learner_folds=5, hazard_library=None, visit_library=None, censoring_library=None, treatment_learner=None, continuation_learner=None, norm="covariance", g_bounds="auto", max_iter=500, step_size=0.1, tol=None, alpha=0.05, random_state=None, simultaneous=False, max_memory_bytes=None, n_jobs=None)`, the backward pass, the record | `run_walk`, `bound_jumps`, `check_memory`, `resident_blocks` |
| `src/cleverly/survival/longitudinal_result.py` (new) | `ContinuousLongitudinalResult`, `ContinuousLongitudinalRecord`, `continuous_longitudinal_support` | `curve`, `contrast`, `ratio`, `_derive`, `to_dict` of `ContinuousSurvivalResult` (`result.py:1091-1925`), factored into a shared base so both results use one code path |
| `src/cleverly/survival/cox.py` | `entry=` on the fits and the partial likelihood | `_risk_sets` |
| `src/cleverly/survival/_chunked.py`, `_memory.py` | the regime and exit counts and the continuation hook; `longitudinal_peak_bytes` | |
| `src/cleverly/survival/__init__.py` | export the engine, data and result | |

#### 3.5.11 Plots, assessment and API (planning prompt section 6)

| operation | E1 | reason or test |
| --- | --- | --- |
| `curve()`, `contrast()`, `ratio()`, `to_dict()`, `summary()`, `to_frame()` | supported | the shared base; T-e19 |
| `plot()` (risk at the targeted points, per regime) | supported | plot result matrix entry `continuous_longitudinal` (`tests/unit/test_plotting_result_matrix.py`) |
| `diagnostics()` (support, scores per node, nuisance selections) | supported | `diagnostics.py` patterns; T-e19 |
| `refute()`, `validate()`, `continuous_truncation_curve`, `assess()` | refused, `IMPLEMENTATION_GAP`, roadmap X105 (a new part (d), "time-varying continuous fits", added in E1's roadmap edit) | no adapter replays a node pass |
| `sensitivity()`, `evalue` | refused, `INFERENCE_GAP`, roadmap none | an E-value reads one point exposure's risk ratio; a sustained regime is not one |
| capability sweep | kind `continuous_longitudinal` in `KINDS` (`tests/unit/_capability_sweep_support.py`) | each operation runs or refuses with its text |

The result class, the engine, the estimand family "continuous-time longitudinal risk" and the
support-key value `continuous_longitudinal` are new. The study is exempt from support rows, as the
baseline engine's are (`EXEMPT_STUDIES`, `_support_rows.py:6976`, entry shape at `:7133`; 7.3).

#### 3.5.12 Docs for E

A new technical-reference page `docs/technical-reference/continuous-time-longitudinal.md`: the
data, the estimand, the EIF with the order rule and the shift map, the three design choices, the model restrictions
(history window) and the visit cap with its target statement, the
variance and why S does not carry over, the refusal table, and the labels (E1). E2 adds its
method-evidence page and the evidence rows (`index.md`, `evidence.md`). `docs/user-guide/survival.md`
gains a short section, main path first. `docs/references.md` gains the supplement's locators
(section 6). E2 removes row (e) from the X6 table in `docs/roadmap.md`.

### 3.6 PR F, part (f)

`tests/comparators/concrete/` (R runner script, the tarball URL and SHA-256, container hash), and a comparator
phase in `tests/studies/continuous_survival.py`. No library code.

## 4. Tests (fast tier)

Each witness is exact (closed form or the `PointLaw` of `test_continuous_survival.py:43-146`) and
each mutation drops one term from both the score and the computation it feeds, so it fails where the
term is nonzero.

### 4.1 Part (a)

T-a1 to T-a6 and T-a9 are written on both paths; the rows marked "if S" only on the S path.

| id | test | vanishes at the truth? | nonzero witness or mutation |
| --- | --- | --- | --- |
| T-a1 | PV variance at true nuisances equals $P D^2$ on the exact law, for every level and RD, two causes | no | |
| T-a2 | the term $-(\sum_l c_l d\Lambda_l)^2$ | negligible on a fine grid ($O(\sum d\Lambda^2) = O(1/n)$ on a Breslow grid); with one cause $v = c^2 d\Lambda(1 - d\Lambda)$ | mutation: drop it; T-a1 fails on the `PointLaw`, whose jumps are large, by more than 1e-6 relative |
| T-a3 | the $S(u^-)$ factor (survival to $u$) | no | mutation: use $S(u)$; fails |
| T-a4 | the floor in $\hat w_a$ | yes, when the floor does not bind | witness: an exact law with $\pi = 0.01$ at one stratum and a floor that binds; PV variance equals the closed form with the floored weight |
| T-a5 | the RD adds both arms' martingale terms | no | mutation: one arm only; fails |
| T-a6 | the cross term $E[(F - \psi) M_a]$ is omitted because it is zero | yes, at the truth | witness: the empirical cross term on a large realized sample is within 3 Monte Carlo SEs of 0, and on the exact law is 0 to rounding |
| T-a7 (if S) | the band uses IC correlation and S widths | | witness: a two-target fit where S and IC SEs differ by 20%; the band half-width ratio equals the SE ratio |
| T-a8 (if S) | `variance="influence_curve"` reproduces the shipped intervals byte for byte | | |
| T-a9 | the three support floors of 5.1 (read from the default's rows; risks and RDs only) | each can vanish on a fit far from it | three fits per floor: just below reads experimental with the reason text, at and above supported; mutation: drop the monotone cap, and a fit above a red rung reads supported, which the test catches |
| T-a10 (if S) | the switch of S at `variance_rel_sd` > 0.125 | yes: a fit with every target below the threshold never exercises it | witness: one fit with one target above and one below the threshold, where PV exceeds IC on both; S equals max(IC, PV) above and IC below. Mutations: switch always on, switch always off; each fails one of the two targets |
| T-a11 (if S) | S is never below IC | | property over 50 seeded small fits: S's SE ≥ IC's for every target |
| T-a12 (if S) | the PV covariance: its diagonal is T-a1's variance, and $g^\top \hat\Sigma_{pv} g$ for $g = e_1 - e_0$ is the RD's PV variance | the cross-target block vanishes when targets share no grid support | witness: off-diagonal entries between two times of one arm on the `PointLaw` equal the closed form; mutation: zero the off-diagonal, and the log-RR and RMST PV variances fail |
| T-a13 (if S) | under `"switched"`, `contrast(lambda x: x[0] - x[1], [treated risk, control risk])` equals the stored RD's estimate, SE and interval; `ratio()` equals the stored log-RR's; `rmtl(versus=)` reversed keeps the stored variance | | witness: a fit where the RD switched and PV exceeds IC by at least 10%; mutation: the method's IC-only variance, which the test catches |
| T-a14 (if S) | `smooth_contrast` and `ratio_contrast` on `"switched"` inputs without a covariance refuse | | the refusal text names `ContinuousSurvivalResult.contrast` |

### 4.2 Part (b)

T-b1: on a one-cause exact law, the EIF equals the Gateaux derivative (the existing helper with
$J = 1$). T-b2: on a three-cause exact law, the same, and the three causes' incidences and the
survival add to one after the walk. The sum is an identity of the parametrization and cannot
catch a dropped tilt term (amended 2026-11-19, impl review B N5). The mutation control is instead:
drop cause 3 from `_direction`'s shared term; on a non-degenerate three-cause law (cause 1 gains
1/8 at w = 1, so the all-cause hazard is not constant) the log-likelihood path derivative along
the walk direction no longer equals the score norm, and that check fails for J = 3.

### 4.3 Part (c)

| id | test | witness or mutation |
| --- | --- | --- |
| T-c1 | the RMTL EIF equals the Gateaux derivative of $\sum_m \Delta_m F(u_m)$ on the exact law | |
| T-c2 | the weighted direction equals the brute-force sum over grid points | mutation: drop $W(u)F_j(u)$ from the reverse sum; fails |
| T-c3 | after the walk, $|P_n D_{\mathrm{RMTL}}|/\hat\sigma \le$ cutoff | mutation: leave RMTL out of the direction but keep it in the score; the walk stops on the cap with the score unsolved, and the test catches it |
| T-c4 | a fit without `restricted_horizons` refuses `rmtl()` (C1) with the text | |
| T-c5 | `ratio()` equals `exp` of the stored log-RR and its interval; C3 refusal | |
| T-c6 | `contrast()` with a nonlinear function matches the delta-method interval by finite differences | |
| T-c7 | `to_dict()` round-trips through `json.dumps` | |
| T-c8 | `evalue` on a continuous fit matches `evalue_from_rr` on `ratio()` and its limit nearer 1 | |
| T-c9 | RMST equals $\tau - \sum_j$ RMTL, with IC by linearity | |

Docstring examples for `rmst`, `ratio`, `curve` run in the fast tier with an explicit one-member
Cox library and `cross_fit=False` on 300 rows.

### 4.4 Part (d)

T-d0: a cross-fitted bootstrap estimate reads `experimental` with the missing-theory reason, and an
in-sample one reads the B1 kind's label. T-d1: with `n_bootstrap=20` on 200 rows, copies of a unit
share a cross-fitting fold and a learner fold (read both fold labels); mutation: draw the learner
folds on rows, and the test fails.
T-d2: a replicate's fit equals a direct fit on the resampled frame. T-d3: C6 fires on a frame built
so that 2 of 20 replicates have no early event of one cause (nonzero witness for the guard).
T-d4: `bootstrap_interval="bca"` matches `bootstrap.interval` on the stored draws.

### 4.5 Part (e) (revs 6 and 7)

Three exact laws, all in the new module `tests/discrete_law_continuous_longitudinal.py`. **Law PL** is
a point law on an integer grid that a finite sample realizes exactly, built as
`tests/discrete_law_point_survival.py:1-6` builds its laws, with every conditional probability a
multiple of one quarter. Its nodes are $W$ binary; $L(0)$ and $A(0)$; censoring; deaths of two causes
at time 1; a **random** visit at time 1 (its probability depending on $W$, $L(0)$ and $A(0)$) that
records $L(1)$ and then $A(1)$, with $A(1)$ depending on $L(1)$; censoring; deaths at time 2. Target
times are 1 and 2, and the cause hazards are at least 1/4 per time (large jumps, review 2 m2). A
common denominator of $2 \times 4^9$ rows realizes it, and putting some factors on multiples of one
half keeps it near $2^{17}$ rows.

**Law PL2** (rev 7, review B2) adds a second visit time. A visit is possible at times 1 and 2, each
with probability one half where the current $L$ is 0 and one where it is 1, so certain and uncertain
visits both occur. A unit that misses time 1 can visit at time 2, and one that visits at both reaches
$k = 2$. Deaths of two causes fall at times 1, 2 and 3 with hazards at least 1/4, censoring acts once
(after time 1), $W$ and $L$ are binary, and the targets are times 2 and 3. With the visits, $W$, $L$,
$A$ and censoring on multiples of one half and the deaths on multiples of one quarter, $2^{17}$ rows
realize it.

If a PL2 fit is too slow for the fast tier, E1 adds a private row-weight seam that no public argument
reaches, and passes PL2's support points weighted by their mass, as X70 passes law (M)
(`tests/unit/test_hazard_time_varying_multinode.py:3-4`). The truths and EIFs of PL and PL2 are
quotients of cell masses with complex-step Gateaux derivatives, as
`tests/unit/test_continuous_survival.py:43-146` computes them. **Law (M)** is X70 (b2)'s
`MultiNodeLaw` (`tests/discrete_law_hazard_time_varying.py:365`, `causes=2`), converted by 3.5.4's
shift map. Its visits are certain, so under the guard of 3.5.5 the visit term vanishes there term
by term.

Detection follows X70 (b2) (`tests/unit/test_hazard_time_varying_multinode.py:1-14`). A defect of a
term, a weight, an at-risk value or a clever covariate shows under wrong intensities and a wrong
continuation (`NoL`-style learners that drop $L$) with the right mechanism. A defect of the initial
slot values is repaired by the walk under the right mechanism, so it shows on the other side:
saturated intensities and continuation with a mechanism that omits $L$. Each mutation keeps a control
on which its term vanishes. Saturated learners are the stratified Nelson-Aalen by history cell with
`entry=` and cell means.

**Stopping tolerance (review S9).** Every exact-law test sets `tol=1e-10` on the standardized score
and raises `max_iter` as needed. The default cutoff at $n \approx 2^{17}$ is about 2.3e-4, so a
defect of 1e-6 would hide under it. With the right mechanism on an exact law, $\hat G = G_0$ and
$P_n = P_0$, so the remainder vanishes and a correct estimate misses the truth by at most the
tolerance **[derivation]**.

| id | test | vanishes at the truth, or in some law? | nonzero witness or mutation |
| --- | --- | --- | --- |
| T-e1 | on PL and PL2, saturated learners in sample: every risk and RD equals the law's g-formula, and its influence curve equals the Gateaux derivative, to 1e-10. Because $A(1)$ depends on $L(1)$, the IC check also catches the covariate term's weight timing $h_k(s_{k+1}^-)$ and a covariate term given to non-followers | | the base witness for T-e2 to T-e11 and T-e16b |
| T-e2a | the visit-intensity term | yes, with certain visits (law (M)) or when the visit moves nothing | mutation: drop it; T-e1 fails by more than 1e-6 on PL and on PL2. Control: PL with certain visits, where the mutation passes under the guard $Z_k = v_v$ |
| T-e2b | the covariate term $Z_{k+1} - \bar Z_{k+1}$ | yes, when $L$ enters no later factor | mutation: drop it; fails on PL and PL2. Control: PL with `l_moves=False`, where it passes |
| T-e2c | each cause's death term, and the competing coefficient $-Z_k(u)$ for $l \ne j$ | the conditioning on $S(u)$ against $S(u^-)(1 - d\Lambda_l)$ is invisible in continuous time | mutations: drop cause 2's term; condition on $S(u^-)(1 - d\Lambda_l)$. Each fails on PL's large jumps |
| T-e2d | the $S_k = 0$ guard $Z_k(u) = v^p_v(u)$ (3.5.5) | the total is the same for any value on a row that exits | on law (M) the visit term is zero for every unit, and the death coefficient is $1\{l = j\} - \bar Z^p_{k+1}$. Mutation: $Z_k(u) = 0$; T-e3's totals still agree, but the visit term is nonzero and this test fails |
| T-e3 | X70 agreement: a 2,000-unit draw from law (M), shift-mapped. Both engines run in sample with saturated learners on the same window: X70 with `markov_order=0`, whose window $W, L_t, A_{t-1}$ plus $A_t$ is $x_k$ (`longitudinal/data.py:3525-3533`). Both take a floor that binds in neither (`g_bounds=1e-3`; the `"auto"` value at $n = 2{,}000$ is 0.0147, close to law (M)'s never-treat cells at about 0.017, review S2) and the same held-cell handling (`soft_held_cells`, `hazard_backward.py:512`). Estimates and per-unit influence curves agree to 1e-9 and equal the empirical g-formula on the window. The docstring states both orders (3.5.4) and the restriction (3.5.3) | the visit term vanishes here (T-e2a and T-e2d cover it) | exercises the guard; mutation: leave $Z_k$ as $0/0$, and the test fails on NaN |
| T-e4 | the tie order: on PL a death and the visit share time 1, and the visit's $L(1)$ would raise that death's hazard | yes, in continuous time | mutation: the visit before the death (visit hazard not conditioned on survival at $u$, and $L(1)$ in the death's design); fails by more than 1e-3 |
| T-e5 | the reduction (review S3): one row per unit, `baseline_view()`, `cross_fit=False`, the same seed. (i) Saturated learners, the baseline with `variance="influence_curve"`: no walk moves, and estimates and SEs agree to 1e-10. (ii) One-member Cox libraries: the untargeted plug-in and the IC at the initial hazards agree to 1e-10, and the targeted estimates within $2 s_n$, the two walks' cutoffs. The baseline walks both arms jointly under one metric and one stop (`_direction`, `standardized`, `_targeting.py:380-412`, `:507-521`) and part (e) one regime at a time, so their stopping points differ by $O(s_n)$ | | |
| T-e6 | the treatment factor at every visit in $h_k$ | yes, where $A(1)$ is not random | under `NoL` intensities and the right mechanism on PL; mutation: the baseline factor only; fails |
| T-e7 | the censoring weight $S_c(u^-)$ at the slot history, and censoring after a visit at one time | yes, with no censoring at a visit time | mutations: $S_c(u)$; censoring before the visit; $S_c$ read at the observed $A(s_k)$ on deviating rows. Each fails on a PL variant that censors at visit times and lets censoring read $A$ |
| T-e8 | the regime slot: segment hazards and continuation evaluated with $A(s_k)$ at the regime's value | repaired under the right mechanism | saturated $Q$, a mechanism omitting $L$; mutation: the observed slot; fails |
| T-e9 | the continuation at the counterfactual visit times $u$ of the segment | yes, with certain visits, or with one possible visit time | mutations on PL2: (a) $\bar Z$ read only at the observed next visit; (b) the continuation evaluated at $s_k$ in place of $u$, at node 1 (where $s_1 = 1$ against $u = 2$ is a numeric miss) as well as at node 0 (where $s_0 = 0$ is an empty saturated cell, so it fails by an error); (c) the first bin started at $s_k$ in place of $u$. Each fails T-e1 on PL2 by more than 1e-6, and (a) also on PL |
| T-e9b | the binned soft outcome chained from node 2 to node 1 to node 0 | repaired only if every link is targeted | on PL2 under `NoL` intensities and continuation and the right mechanism; mutation: node $k - 1$'s soft outcome built from node $k$'s initial, untargeted segment; misses the truth by more than 1e-6 |
| T-e9c | node $k = 2$ on a random schedule | | witness: on PL2 under `NoL` learners the node-2 score part is nonzero on units of positive mass; mutation: the pass stops at node 1, as if no unit had a second visit; fails T-e1 on PL2 |
| T-e10 | the earlier treatment $A(s_{k-1})$ in the design | yes, when no factor reads it | law (M) with `prefix_hazard=True` in T-e3's setup; mutation: drop the column; fails |
| T-e11 | the weight floor | yes, when the floor does not bind | PL variant with one cell at $\pi = 1/64$ and a floor that binds; the influence curve equals the closed form with the floored weight (as T-a4) |
| T-e12 | the stopping rule: every target's total standardized score is at most $s_n$ after the pass | | on a three-node fixture where the per-node cutoff $s_n$ (not divided by $N$) leaves a total above $s_n$, and on a stub node problem with fixed linear scores that does not depend on walk residual signs (review N6); mutation: that cutoff; the assertion fails |
| T-e13 | `entry=` in `CoxHazard`, `StratifiedNelsonAalen` and `partial_log_likelihood`: the Breslow jumps and the log partial likelihood equal a hand computation on six rows; `entry=None` is bit for bit the shipped fit | yes, when every entry is 0 | mutation: ignore `entry`; fails |
| T-e14 | each regime's plug-in risks are non-decreasing in $\tau$ and the causes sum to at most one, on 20 seeded small fits with the default learners | | |
| T-e15 | a rule is evaluated at each observed decision visit, and not at a visit that `decision=` marks otherwise (3.5.2) | yes, for a rule that reads only $W$ | PL with "treat when $L = 1$"; mutations: the rule read at baseline only; the rule read at a non-decision visit (on a PL variant with one). Each fails |
| T-e16 | non-followers: exits of segment $k$ count in the score with weight zero once $A(s_k)$ differs from the regime's value | | under `NoL` intensities; mutation: keep their exits; fails |
| T-e16b | the slot-weight tilt (review B1): every row of node $k$, deviating at visit $k$ or not, tilts its slot curve with $\tilde h_k$ | yes, where no row deviates at a visit | on PL and PL2 under `NoL` intensities and continuation and the right mechanism; mutation: the factual direction $h_k$, which leaves deviating rows' slot curves at the initial fit; the estimate misses the truth by more than 1e-3 |
| T-e17 | `n_jobs` 1 against 4, and a small `max_memory_bytes` against `None`, give bit-identical results; the memory refusal fires above the prediction | | |
| T-e18 | refusals C7, C9 to C15 (C15 per outer fold), each with its text; warning W1; the dropped-visit warning of 3.5.1; warning W2; the record's statement of the history window, and of $K^*_r$ with its share (3.5.3) | | |
| T-e19 | the capability sweep kind and the plot matrix entry run or refuse each operation (3.5.11) | | |
| T-e20 | docstring examples for the engine and the result's `curve` and `contrast` run in the fast tier: explicit one-member Cox libraries, `cross_fit=False`, 300 units | | |
| T-e21 | folds by unit (review S4): every unit's segment and visit rows share one outer fold, and one fold in each library's inner cross-validation | | mutation: folds drawn by row; the assertion fails |
| T-e22 | the visit-jump bound (3.5.4): a one-member Cox visit model whose fitted jump reaches one at a time where some row at risk does not visit is bounded at $1 - $ `JUMP_BOUND`, with the warning and the label; at a scheduled time where every row at risk visits, the jump stays at one; under cross-fitting the judgment uses the full-sample rows, on a fixture where a stitched held-out jump reaches one but some full-sample row does not visit | yes, where no fitted jump reaches one | mutation: clip to one everywhere; the score is non-finite there and the test fails |
| T-e23 | the visit cap under cross-fitting (review R7-1): a 400-unit draw from law CT in which one unit holds the most visits, `n_folds=10` | | the cross-fitted fit runs; $K^*_r$ equals the rule's value counted by hand; the recorded share equals a hand computation; W2 fires on a variant with many units past the cap. Mutation: the cap at the full-sample maximum; C15 fires (or the score is non-finite) and the test fails |
| T-e24 | the target past the cap: on PL2 with `VISIT_CAP_MIN_FOLLOWERS` patched so that $K^*_r = 1$, saturated learners in sample, the estimate and its IC equal $\psi^{(K^*)}_r$ and its Gateaux derivative from the law (the regime at baseline and visit 1, treatment at visit 2 natural) to 1e-10 | yes, where no unit has a second visit | mutation: zero visit intensity at node $K^*_r$ in place of the merge; the score is non-finite or the estimate misses $\psi^{(K^*)}_r$, and the test fails |

T-e1 to T-e4, T-e9b, T-e9c, T-e16b and T-e24 are written and fail before the engine
exists (7.4).

### 4.6 Part (f)

None in the fast tier; the comparator artifacts carry their own replay test.

### 4.7 Committed exploratory files

`rows/X6/exploratory/`: `pilot_read.py`, `pilot_read.out`, `x6_early_diag.py`, `x6_early_read.py`,
`early_read.out`, `max_ratio.py`, `max_ratio.out`, `x6_variant_diag.py`, `x6_variant_read.py`,
`variant_read.out`, `events.out`. The raw CSVs are not kept. The prototype PV used $\hat S \hat w
\hat v$, not the floored $\hat S \hat S_c \hat\pi \hat w^2 \hat v$ of 2.1.3; the two are equal where
the floor does not bind, which covers the base law (mean `bounded_share` 4.6e-5 over the
registered run's 7,586 fits, `targeting-readings.csv`), so the readings stand. Rev 2 adds `b1_diag.py`, `b1_read.py`, `b1_read.out`,
`b1_weights.py`, `b1_weights_read.py`, `b1_weights_read.out`, `size_s.py`, `size_s.out`,
`registered_eff.py` and `registered_eff.out` (2.1.6), and the reviewer's `review/` files. Rev 3
adds `rev3_sizing.py` and `rev3_sizing.out` (5.1); the second reviewer's checks are in `review2/`.
Rev 4 adds `r4_harm_pv115.py` and `.out`, `r4_draws.py` (the 1,637 B1 fits regenerated with per-draw IC, PV, `variance_rel_sd`
and skewness), `r4_read.py` and `r4_read.out` (2.1.4); the third reviewer's checks are in `review3/`. The raw CSVs are not kept.

## 5. Studies

Common to all: the registered study's law (`continuous_survival_law.py`) unless stated, `Margins`
defaults (`registry.py:25`), sizes from the shared rule on a pilot (`repeated_sizing.py`), seeds from
`tests.studies.evidence.seeds` streams named per study. Studies run on runner threads after an
Opus-medium design review; Python studies gate merges.

**Two row rules, as the registered study uses them (rev 2 correction).** A *primary* row
(`performance-tests.csv` of `continuous-time-survival`) passes when the coverage interval lies above
`coverage_floor` 0.90, the SE ratio's interval lies inside
`se_ratio_sanity` (0.8, 1.2), and the bias is equivalent to zero within 0.2 SD; coverage whose
interval lies above `over_coverage_ceiling` 0.99 is reported as conservative, not failed
(`registry.py:42-43`; `performance.py:225`, `:233-235`; rev 7, review N9). A *calibration* row
(`interval_calibration`, in that study the one cell `both_rd`, the cause-1 RD at 1.12) passes only
when the SE ratio's 99% interval lies inside (0.93, 1.07) and the coverage interval inside (0.92,
0.98). Rev 1, and review 1's pass probabilities in B1, applied the calibration band to the twelve
primary rows; at the predicted ratios of B1 a primary row passes with probability near 1, and only
the calibration cell is tight. Each study below names which rule each row takes. A claim that an SE
is calibrated (part (a)) takes the calibration rule.

Pass probability of one calibration row, SE-ratio band (0.93, 1.07), coverage at the Wald value
(`calibration_pass`; the shared rule raises $R$ until the family passes with `SIZED_SHARE`):

| R | ratio 0.97 | 0.98 | 1.00 | 1.03 | 1.05 |
| --- | --- | --- | --- | --- | --- |
| 2,000 | 0.473 | 0.721 | 0.934 | 0.452 | 0.085 |
| 2,400 | 0.589 | 0.824 | 0.977 | 0.545 | 0.104 |
| 3,200 | 0.760 | 0.933 | 0.997 | 0.702 | 0.146 |
| 4,000 | 0.866 | 0.976 | 1.000 | 0.815 | 0.192 |
| 7,600 | 0.994 | 1.000 | 1.000 | 0.987 | 0.410 |

The shrunk-SE control (SE times 0.70 or 0.85) is detected with probability 1.000 at every $R$ above.
A joint band at coverage 0.95 passes with probability 0.998 at 2,000.

### 5.1 `continuous-survival-variance` (new; PR A)

**What it decides.** On both paths, the three floors of (a1), from the default interval's rows. **If
S**, also whether S becomes the default, by rev 3's ship rule below. On both paths it records the
width-matched readings for (a2).

**Implementations read on the same fits.** The IC (shipped interval: influence-curve variance,
range-logit levels, identity differences until Fix-3 PR 3); S (2.1.4); reported only: max(IC, PV),
PV, PV where `variance_rel_sd` exceeds 0.125, the oracle SE, and for each PV candidate the
width-matched IC × $k_{\mathrm{row}}$ ($k_{\mathrm{row}}$ the candidate's mean SE over the IC's in that
row).

**Cells, declared before any run on them.** V1, V2 and V7 are new laws; V3 and V4 reuse the base law
at another size or mode. Rev 4's V6 (4,000 units, first quartile only) moves to (a2), to run when an
(a2) candidate exists (review 4, m10). It has no primary rows, so it can move only rule 2, and rule 2
is predicted to keep the share floor at 0.40 on V1 to V4 and V7 alone (8.3).

| cell | law and fit | why | sparsest cell, expected events by the first quartile | role |
| --- | --- | --- | --- | --- |
| V1 | base law, cause-2 intercept -2.6 in place of -2.0; times re-read as that law's event-time quartiles (0.52, 1.30, 2.69) | a rarer cause | 9.5 per 1,000 (treated, cause 2) | gated; first quartile read |
| V2 | base law, propensity $\omega = (2, -1, 1.5)$ | heavier control weights (the weight-driven M2) | 15.6 (treated, cause 2); control cause 1 falls from 40 to 30 | gated; first quartile read |
| V3 | base law at $n = 500$ | half the events; decides whether `MEASURED_N` falls to 500 | about 8 | gated; first quartile read |
| V4 | base law, `cross_fit=False` | in sample, where the IC SE runs lowest | 16 | gated; first quartile read |
| V7 | base law plus $0.3\,(X_3^2 - 1)$ in the cause-1 log hazard, which no default Cox member holds (each is linear in $X_3$); propensity and censoring right; default library | a mild misspecification inside the default library, where PV's drift omission (2.1.3) could show (review 1, M1) | about 16 | gated; first quartile read |

**V7 (review 2, m1).** The coefficient is fixed now at 0.3. Its pilot reads the IC interval's coverage
at the cause-1 targets at the median and upper quartile; if any is predicted below 0.93, the
coefficient halves once, to 0.15, before declaration, and the reading says so. Non-null witness, read
on the pilot and declared with the cell: the standardized bias of the untargeted plug-in of the
cause-1 risks at the median must exceed 0.2 SD, or V7 is reported rather than gated. S ≥ IC per draw,
so S can fail V7 only upward.

**Row rules.** Median and upper quartile: the primary rule of the registered study (section 5
preface); these rows are the merge gate and set $r^*_{\mathrm{prim}}$. First quartile: the
calibration rule (SE ratio in (0.93, 1.07), coverage in (0.92, 0.98), both at 99%), read for floor
rule 2 and, if S, the ship rule's clauses; not merge gates.

**If S: the ship rule (rev 3, declared now).** On the same fits of V1, V2, V3, V4 and V7, S becomes
the default if and only if both clauses hold.

1. **Harm.** At no row of any of these cells does S's 99% SE-ratio interval lie entirely above 1.07,
   or its coverage interval entirely above 0.98, while the IC's does not.
2. **Benefit.** At one first-quartile row at least, the paired 99% bootstrap interval (over
   replications) of $|\mathrm{cov}_{IC} - 0.95| - |\mathrm{cov}_S - 0.95|$ lies above 0.

Stated power at $R = 3{,}600$ (`rev3_sizing.out`, computed for six cells, so five are at least as
likely to pass; review 3's `harm_oc.out`; `r4_harm_pv115.out`):

- Clause 1 passes with 0.997 or more when every true S row is inside the band. It detects
  over-width only near the band's edge and beyond: it fires with 0.04 at a true SE ratio of 1.08,
  0.40 at 1.10 and 0.89 at 1.12, and ships an S truly above 1.07 somewhere with about 0.87 at a
  law-to-law SD of 0.015.
- Clause 2 passes with 1.000 (treated cause 2 alone gains 0.029 at paired SE 0.0028).
- Declared controls on the same fits:
  - PV × 1.15 (S ratios 1.065 to 1.112) fires clause 1 with 0.908 in one base cell;
  - PV × 1.3 fires it with 1.000;
  - a switch that never fires fails clause 2 with certainty.
- The width-matched readings below are declared beside the rule. They explain the gain and do not
  decide.

If the rule fails, PR A takes the IC path.

**Declared readings, both paths, no decision attached.** For each PV candidate and each row, on the
same fits: the candidate's coverage against the IC's, its $k_{\mathrm{row}}$, the coverage of
IC × $k_{\mathrm{row}}$, and the paired 99% intervals of both differences. These committed readings are
(a2)'s evidence (6).

**Controls.** Shrunk-SE (the default's SE times 0.85) on the gated fits must read red (power 1.000).
The IC at the sparsest first-quartile rows fails the calibration rule, as in the registered study; if
it does not, the cell does not exercise the sparse-cell failure and the reading says so. The
drop-cross-term PV variant (T-a2's mutation) is reported.

**Support floors (review 2, N3; both paths declared).** Every floor is computed from the default
interval's rows: S's if the S path ships S, the IC's otherwise. The `variance_rel_sd` floor labels
risks and RDs only (review 4, m9).

1. **`variance_rel_sd` floor, per rule.** Rungs are the observed medians of each row's
   `variance_rel_sd` across the gated cells, V7 included. $r^*_{\mathrm{prim}}$ is the largest rung
   such that every primary row at or below it passes; it labels risks and RDs whose event share is
   inside the share window. A first-quartile red never caps it. If rule 2 lowers the share floor,
   $r^*_{\mathrm{cal}}$, computed the same way from the first-quartile rows under the calibration
   rule, labels risks and RDs with event share in [0.25, 0.40).
2. **Share floor.** The lower edge of `MEASURED_EVENT_SHARE` stays 0.40 unless every first-quartile
   row of V1, V2, V3, V4 and V7 passes the calibration rule; then it falls to 0.25, and no lower.
   Predicted not to fall on either path (the IC fails treated cause 2 with probability 1; S passes it
   with 0.309 per cell, `rev3_sizing.out` (6)).
3. **Size floor.** `MEASURED_N` stays 1,000, and falls to 500 only if every V3 primary row passes.

**Ladder.** $n$ = 500 (V3) and 1,000 (V1, V2, V4, V7); expected events in the sparsest cell about 8
(V3), 9.5 (V1) and 16 (V2, V4, V7).

**Replications (review 4, m10).**

- **If IC:** the primary rule decides everything, so $R = 1{,}200$ per cell. At coverage 0.95 the
  coverage clause of the 60 primary rows (12 per cell, five cells) passes with 0.9989 against the
  clause share 0.9918, and the bias clause with 1.000 (`repeated_sizing`). The pilot (500 per cell)
  sets the final value, capped at 2,400. The first-quartile rows are read at that $R$ as readings
  only.
- **If S:** $R = 3{,}600$ per cell, because the ship rule's power is stated at 3,600. It is also the
  guide's at-target branch for the first-quartile calibration rows (row 0.99923), with pilot extension
  where the plug-in pass is below 0.90 (S's over-width rows near 1.035 will trigger it; their
  departure is diagnosed in 2.1.6). The cap is 7,200.

**Comparator.** None (part (f) is the comparator and never gates).

**Declared red-cell reading.** A red primary row caps $r^*_{\mathrm{prim}}$ below its rung and is
diagnosed under `guide/studies.md`. First-quartile rows are not gates. On the S path, a
first-quartile red whose SE-ratio interval lies above 1 while the IC's paired row is green is S's
designed over-width; it goes to Eric as a red-cell decision rather than an automatic owner row. A
failed ship rule keeps the IC.

**Budget.** Per fit: 9 s at 1,000 (the registered run's average), 4 s at 500, 6 s in sample.

- **If IC:** V1, V2, V7 at $3 \times 1{,}200 \times 9$ s ≈ 9 CPU-h; V3 ≈ 1.3; V4 ≈ 2; pilots ≈ 5.5.
  About 18 CPU-h, 25 with margin. Cloud, one job per cell.
- **If S:** V1, V2, V7 ≈ 27 CPU-h; V3 ≈ 4; V4 ≈ 6; pilots ≈ 5.5; pilot extensions up to 25. About
  68 CPU-h, 90 with margin, about 130 at the cap. Cloud, one job per cell, each under 20 h on a
  4-core runner.

### 5.2 Regeneration: both studies, on either path

**Amendment (2026-11-14, design re-review 3; impl review 2 finding 2).** bc630ef4 removed the
survival-floor refusal (a rounding defect: the clever covariate now keeps its digits where the
fitted survival is tiny). The committed failures of both `continuous-time-survival` (14 of 7,600)
and `continuous-survival-functionals` (19 of 14,800) are that refusal, so both studies regenerate
whatever the ship rule reads: under S if it ships, under the influence-curve default if not. Same
law, cells, seeds and sizes. The "if IC" and "if S does not ship" lines below are superseded.

**If IC (superseded):** no regeneration. Fix-3 PR 2's audit already covered the registered study
(progress.md, 21:00).

**If S** (rev 3's text):

If the ship rule ships S (5.1), the registered study's rows no longer describe the default
interval, and S cannot be recomputed from committed rows (`REPLAYED` holds estimate and SE only). It
then regenerates once, with $t = 0.46$ moved from `early-time.csv` into the gated rows if the share
floor falls to 0.25. Same law, cells, seeds and sizes. Measured 10 h 57 min on 9 jobs
(`X91-G-design.md` 16), about 100 CPU-h: over 24 h on a 4-core runner, so **local queue**. PR C's
`continuous-survival-functionals` (5.4) regenerates with it, about 16 CPU-h on the cloud. If S does
not ship, neither study regenerates: Fix-3 PR 2's audit already covered the registered study
(progress.md, 21:00), and PR A changes only the support rule.

**Sizes under S (review 2, N1.5).** The registered calibration cell `both_rd` (RD cause 1 at 1.12) has
S's predicted SE ratio 1.008 and passes with probability 0.999 at its 7,586 replications
(`rev3_sizing.out` (7)); every other regenerated row takes the primary rule, which S's predicted
ratios (at most 1.031) pass. The sizes therefore stay. **Seeds (m5).** The regeneration reuses the
registered seeds, whose IC ratios entered S's predictions. Its early-time rows describe and decide
nothing; part (a)'s ship rule and floors read only 5.1's fresh cells.

### 5.3 `continuous-survival-causes` (new; PR B)

**Laws.** L1: one cause, $h_1$ of the base law, $h_2 \equiv 0$. L3: three causes, the base $h_1, h_2$
and $h_3 = \exp(-2.5 + 0.5X_1 + 0.5X_3 + 0.5Z)$. Truth in closed form for constant hazards
($F_j = h_j/h \cdot (1 - e^{-ht})$, integrated over $X$ as `risk()` does). Target times: each law's
event-time quartiles from a fixed-seed draw of 2,000,000, as `event_time_quartiles` reads them.

**Cell.** The default cross-fitted fit at $n = 1{,}000$ per law. Gated rows: every risk and RD at the
times part (a) licensed (all three quartiles if the floor allows them, otherwise the median and upper
quartile); 9 rows for L1, 27 for L3.

**Controls.** Shrunk-SE (0.85): power 1.000. On 1,000 draws per law with the wrong hazard
(treatment-only library) and the right propensity, where the shipped TMLE is doubly robust and must
stay unbiased (as the registered study gates in `double_robustness/treated_c1__mechanism_correct`),
two controls that can fail:

- **targeting necessity:** the initial plug-in (`initial_estimates`) must miss the truth by more than
  the standardized-bias margin at the middle time while the TMLE does not;
- **factual-tilt mutation:** the same fits with `tilt="factual"` must be biased beyond the margin.

Power for each is read from the pilot's bias; if the wrong model does not move the plug-in at this
law, the reading says the control is uninformative there and the three-cause tilt rests on T-b2.

**Replications.** Pilot 800 per law, then the shared rule. Design value $R = 3{,}200$; the cap is the
registered study's 7,600.

**Red-cell reading.** A red L3 row keeps three causes experimental; a red L1 row keeps one cause
experimental. Either reading is a result; no rerun with a new law.

**Budget.** One cause about 4 s, three causes about 8 s per fit (estimate; the pilot measures).
At the cap: $7{,}600 \times 12$ s ≈ 25 CPU-h, pilots 2.7, controls (two fits on 1,000 draws per law)
5.6; about 33, at most 50 with margin: 12.5 h on 4 cores. **Cloud.**

**Amendment (2026-11-19, design review b, `rows/X6/design-review-b.md`).** As declared: gated rows are
every risk and RD at the median and upper quartile (6 for L1, 18 for L3; the first quartile is
reported, since the share floor stays 0.40). Each law adds a gated calibration cell (`l1_rd`,
`l3_rd`, the median RD; cause 3 for L3) at 3,200 replicates, from which the shrunk-SE (0.85) and
noise controls derive. The double-robustness cells (wrong hazards, right propensity) run on 1,600
draws per law (review b, S2), each with `mechanism_correct`, `plug_in_control` and
`factual_tilt_control`; the plug-in control's SE screen is vacuous and its coverage is no claim.
Primary R = 7,200 from the pilot. Measured cost: L1 about 2.5 s and L3 about 5.4 s per fit; about
28 CPU-h, 42 with margin. Experimental labels tag X6.

### 5.4 `continuous-survival-functionals` (new; PR C)

**Law and cell.** The base law, default cross-fitted fit, $n = 1{,}000$, `restricted_horizons=(2.32,)`,
with the interval the library ships when the study runs: today the influence-curve variance, the
range-logit interval for levels (Fix-3 PR 2, #637, bounds $(0, 1)$ for risks and $(0, \tau)$ for
RMTL and RMST) and the identity interval for differences until Fix-3 PR 3 (correlated MOVER).

**Rows.** Gated: the RR (log scale) of each cause at the median and upper quartile; RMTL of each arm
and cause, RMST of each arm, and their differences at $\tau = 2.32$; **the pointwise risks and RDs of
this fit at the median and upper quartile** (the RMTL targets enlarge the walk, so these estimates
differ from a fit without them and need their own rows); the joint sup-t band over every risk and RD
(joint coverage). Truth: $\int_0^\tau F_j = h_j/h\,\{\tau - (1 - e^{-h\tau})/h\}$ integrated over $X$.
If the S path ships S, PR A regenerates this study (5.2).

**Controls.** Shrunk-SE (0.85); the band's pointwise-only control (critical value 1.96) must read
below the joint band's floor (power from the pilot's band correlation); **targeting necessity**: a
second fit without `restricted_horizons` on 1,000 of the same draws gives the plug-in RMTL. Declared
reading: its $|P_n D_{\mathrm{RMTL}}|/\hat\sigma$ exceeds the cutoff in most fits, and its bias and
coverage are reported. If the plug-in's bias is below the margin at this law, the reading says the
law does not separate them, and the claim rests on the score (T-c3), not on this cell.

**Row rules (review 2, m4).** Every gated row (the RRs, RMTL, RMST and their differences, and the
pointwise risks and RDs of this fit) takes the primary rule of the registered study (section 5
preface); the band takes the joint-band rule. No row takes the calibration rule.

**Replications.** Pilot 800; design value $R = 3{,}200$, sized by the shared primary rule with the
family at `FAMILY_WISE_PASS` over the gated rows (rows taken as independent); a row covering 0.93
passes the coverage floor with probability 0.9998 at 3,200, and the pilot sets the final value. Band
rows read by `joint_band_pass_probability` (0.998 at 2,000).

**Comparator.** None.

**Order.** PR C goes first (7.1). The band row waits for the band thread's PR 2, so the band
measured is the default one (7.2); if C's other rows are ready first, the band row runs as a second
phase of the same study.

**Budget.** About 8 s per fit with the extra targets (estimate): $3{,}200 \times 8$ ≈ 7.1 CPU-h,
pilot 1.8, untargeted control 1.6. About 11, 16 with margin: 4 h on 4 cores. **Cloud.**

### 5.5 `continuous-survival-bootstrap` (new; PR D)

**Cells.** B1 in sample, gated; B2 cross-fitted, reported only (2.4: its label cannot move on study
evidence). Base law, $n = 1{,}000$. $B = 500$, the value the docs will recommend: at $B = 200$ the
BCa endpoints are too noisy to recommend, so the study measures the recommended $B$ rather than the
sibling study's 200. Rows of B1: the percentile interval of every risk and RD at the three quartiles
(12 rows, gated); the BCa interval on the same draws (12 rows, reported unless the family rule is
re-sized for 24).

**Controls.** Shrunk-SE on the bootstrap SE (0.85); the shipped Wald interval on the same fits as
the reference.

**Replications.** By the family-wise rule (`FAMILY_WISE_PASS` 0.95 over 12 gated rows, rows taken as
independent, which is conservative): per-row pass 0.9957, so $R = 3{,}200$ at a design SE ratio of
1.00 and $R = 5{,}600$ at 0.98 (`calibration_pass`). The shared rule on a 400-replicate pilot sets the
value; a 400-replicate pilot leaves the SE ratio's predictive SD near half the band, so the sizing
takes the guide's at-target branch (`guide/studies.md`, "Calibration budgets across arms": each arm
at SE ratio 1 and nominal coverage, family product at least 0.95, pilot extension where the plug-in
pass is below 0.90). B2: $R = 1{,}000$ (coverage Monte Carlo SE about 0.007).

**Screen, not gate.** The warp-speed method (R4) pools one bootstrap draw per replicate, so every
replicate gets the same pooled quantiles. That removes the sample-to-sample variation of the
interval width, which is exactly the failure part (a) studies, and BCa's acceleration has no
warp-speed analogue. It may run first as a cheap screen (about 4,000 fits, 10 CPU-h) to decide
whether the full run is worth queuing; it never gates.

**Budget.** B1: $3{,}200$ to $5{,}600$ replicates $\times$ 501 fits $\times$ 3.5 s ≈ 1,560 to 2,730
CPU-h. B2: $1{,}000 \times 501 \times 5.5$ s ≈ 765 CPU-h. Total about 2,300 to 3,500 CPU-h,
**local only** (6 to 9 days on 16 cores). Scheduling is Eric's call (8.4); cost does not change the
design.

**Red-cell reading.** A red B1 row keeps the in-sample bootstrap of that row's kind experimental,
with the reading in the docs, as `X20-bootstrap` does for LTMLE. B2's reading is documented as a
diagnostic.

### 5.6 Part (f): the `concrete` phase (PR F, local R, never blocks)

**Cells.** P1, P2, P3 of 2.6 at $n = 1{,}000$; 500 replicates each (enough to read a parity
tolerance and a bias of P3's size; no calibration claim). **Pinned version:** no commit matches the CRAN 1.0.5
tarball byte for byte (`sources.md` §6: `94a86a4` agrees on 29 of 31 files, `ef91f89` on 28, and the
tarball's `R/formatArguments.R` is in no commit), so the pin is the tarball itself:
`https://cran.r-project.org/src/contrib/Archive/concrete/concrete_1.0.5.tar.gz`, installed with
`R CMD INSTALL` and checked against its SHA-256 recorded in the runner (a copy is in
`cleverly-references\X6\` on the local machine). The runner records `94a86a4` and `ef91f89` as the
nearest commits. The R runner's container hash is gated as every R runner's is.
**Reading (amended 2026-11-19, design review F B1):** P1a (gated): a Python emulation of
`concrete`'s initial plug-in form on the mirrored hazards (its baseline is the treatment-only Cox
at Z = 0 for every hazard, exp(-Lambda), risk accumulated with survival after the jump) agrees
with `concrete`'s initial row to about 1e-5. P1b (reported only): targeted-estimate agreement as
a distribution over both-converged draws; the walks differ in path (no step regrowth, exp tilt,
exp censoring weight, all-cause survival rows in the stopping check), so no per-draw 2e-3 gate.
P3 `concrete` bias above the margin, cleverly's below; P2 reported only. Each gated verdict needs
a minimum paired-draw count. **Budget:** `concrete` time per fit unknown (estimate 30-60 s), about 25 CPU-h
local.

### 5.7 Part (e): `continuous-time-longitudinal` (PR E2; revs 6 and 7)

**What it decides.** Whether the default cross-fitted fit's risks and RDs read supported, and in
which configuration (3.5.9): static regimes and rules (8.10, decided by the planner); two causes; $n$ from
1,000; tied (daily) and untied (continuous) times. Every row is a Python row; nothing waits on R.

**Law (CT).** A continuous-time version of the setting of Rytgaard et al. §9 (binary $A(t)$ and
$L(t)$, a baseline covariate with six levels, time-dependent confounding of treatment and censoring,
$n = 1{,}000$; pp. 2485-2488 **[relayed]**), with two causes added. The paper's own coefficients were
not read, so this law is the plan's own. Time is in days on $[0, 30]$, and every intensity is constant
between visits given the history:

| factor | design value |
| --- | --- |
| $W_1 \sim$ Bernoulli(0.5), $W_2$ uniform on $\{1, \ldots, 6\}$ | |
| $L(0)$ | Bernoulli(expit$(-0.5 + 0.6 W_1)$) |
| $A(0)$ | Bernoulli(expit$(-0.3 + 0.8 L(0) + 0.3 W_1)$) |
| visit intensity | $0.10 \exp(0.4 L - 0.3 A)$ per day (about three visits a unit) |
| $L(s)$ at a visit | Bernoulli(expit$(-0.4 + 1.2 L(s^-) - 0.8 A(s^-) + 0.4 W_1)$) |
| $A(s)$ at a visit | Bernoulli(expit$(-1.0 + 1.0 L(s) + 2.0 A(s^-) + 0.2 W_2 / 6)$) |
| cause 1 | $0.010 \exp(-0.6 A + 0.8 L + 0.3 W_1)$ per day |
| cause 2 | $0.006 \exp(0.2 A + 0.5 L - 0.3 W_1 + 0.1 W_2)$ per day |
| censoring | $0.008 \exp(0.6 L - 0.4 A)$ per day |

**Law (CT-day)** is the same law on whole days: each day's probabilities are $1 - e^{-\lambda}$, and
events are recorded in the order death, visit ($L$, then $A$), censoring, so the tie rule of 3.5.4
acts on every day. The default libraries hold every intensity of law CT (a Cox model with a constant
baseline, linear in the design) and approximate those of CT-day through Breslow ties on whole days.
They hold the treatment model. They hold the continuation only approximately, which is why
`outcome_correct` is reported (review B3, below).

Before the declaration a truth-only feasibility check may adjust these values. It reads only
simulated event counts and weights, never a fit: at least 30 expected events of each cause by day 10
among each regime's baseline followers, and a 99th weight percentile at most 20. The plug-in
separation below then sets $L$'s coefficients, and the values are fixed.

**Plug-in separation (rev 7, review S8).** Before the declaration, one draw of $2 \times 10^5$ units
from CT-day is fitted once with `mechanism_correct`'s outcome side (intensities and continuation
without $L$), and its untargeted plug-in is the control's limit. This is a population quantity read
before any replicate; it reads no interval and no coverage. The SD it is compared with is the
true-weight IPW estimator's SD at $n = 1{,}000$ on the same draw, which bounds the efficient SD from
above, since knowing $G$ leaves the efficiency bound unchanged **[derivation]**. $L$'s coefficients
in the cause hazards and in the $L$ transition are raised until the limit's bias is at least 0.5 of
that SD at day 30 for always or never. At $R = 1{,}600$ the control's criterion, a bias above 0.2 SD,
then fires with probability above 0.999: the standardized bias has an SE of about 0.025, so 0.5 SD
sits 12 SEs above 0.2.

**Regimes, targets, truths.** Always treat, never treat, and the rule "treat when $L(s) = 1$" (8.10,
decided by the planner); every visit of this law is a decision visit. Target times are days 10, 20
and 30. Truths come from $10^7$ simulated units per regime under the intervention, with no censoring
(Monte Carlo SE about $1 \times 10^{-4}$, against SEs near 0.015), from a stream named `truth`.

**Cells, declared before any run on them.**

| cell | law, fit | gated rows (primary rule) | calibration row | role |
| --- | --- | --- | --- | --- |
| `day_cf` | CT-day, default cross-fitted, all regimes | every risk (3 regimes × 2 causes × 3 times = 18) and RD against never (2 × 2 × 3 = 12): 30, of which 12 are rule rows | RD always minus never, cause 1, day 20 | gated |
| `cont_cf` | CT, default cross-fitted, always and never | 12 risks and 6 RDs: 18 | the same RD | gated |
| `mechanism_correct` | CT-day; intensities and continuation omit $L$; treatment and censoring right | risks and RDs at days 20 and 30, always and never: 12 | | gated: double robustness, targeting repairs $Q$ |
| `outcome_correct` | CT-day; treatment and censoring models omit $L$; intensities and continuation as the default | | | reported (rev 7, review B3): the pilot's bias at the same 12 rows is stated; the repair of wrong slot values rests on T-e8 |
| `plug_in_control` | the `mechanism_correct` fits' untargeted plug-in | | | control: its bias must exceed 0.2 SD at day 30 for always or never; separation set before the declaration (above) |
| `shrunk_se` | the two calibration rows with SE × 0.85 | | | control: detected with probability 1.000 (section 5 preface) |
| `sparse_calibration` | `day_cf`'s RD always minus never, cause 2, day 10, read under the calibration rule | | | reported (review S5): a third gated calibration row would drop the at-target family to 0.933 at $R = 2{,}400$ |
| `both_wrong` | CT-day, both sides omit $L$ | | | reported |
| `ltmle_daily` | the first 1,000 `day_cf` draws, refitted by X70 (b2) (`LTMLE(survival_model="hazard")`) on the 30-node daily panel (covariates carried forward, a visit indicator and its product with the previous treatment among them, `markov_order=0`) | | | reported: the paired difference and SE ratio against the continuous engine on the same draws. The product column lets X70's main-terms mechanism hold $A_t = A_{t-1}$ on days without a visit, so the pairing compares engines rather than nuisances (review N4). Rytgaard et al. Table 1 (**[relayed]**) found the discrete LTMLE's SE drifting off as days grow |

**Why `outcome_correct` is reported (review B3).** Its "right" side includes the continuation, the
regime's binned incidence after a visit, which integrates later visits, $L$ transitions and three
hazards. A main-terms or L1 logistic member holds it only approximately, so with the treatment and
censoring models omitting $L$ the remainder is a product of two first-order errors, and a gated row
would be red by design. A law whose continuation the library holds exactly would need $L$ to enter
no later factor, which removes the time-dependent confounding the study exists to test
**[derivation]**. Rytgaard et al. show only the $Q$-misspecified side (Table 2 **[relayed]**).

**Row rules.** A primary row passes when the coverage interval lies above 0.90, the SE-ratio
interval inside (0.8, 1.2), and the bias equivalent to zero within 0.2 SD; coverage whose interval
lies above 0.99 is reported as conservative, not failed (section 5 preface). A calibration row
passes when the 99% interval of its SE ratio lies inside (0.93, 1.07) and its coverage interval
inside (0.92, 0.98).

**Sizing** (`guide/studies.md`, "Sizing"). Pilots of 400 for each gated cell and for
`outcome_correct`, whose bias the reading states. The two calibration rows take the at-target branch
(each sized at SE ratio 1 and nominal coverage, family product at least 0.95): $R = 2{,}400$ gives
0.977 per row and 0.954 for the pair. Any row whose plug-in pass is below 0.90 extends its pilot, and
a confirmed departure is diagnosed before the declaration.

The 60 gated primary rows are sized as a family at `FAMILY_WISE_PASS` 0.95 from the pilot's per-row
plug-in coverage and SE ratio, rows taken as independent (rev 7, review S5). The coverage clause
alone, 99% Clopper-Pearson at $R = 2{,}400$, passes with 0.786 at coverage 0.92, 0.958 at 0.925,
0.996 at 0.93 and 1.000 at 0.94 (recomputed for rev 7). Part (a) read the IC at 0.916 to 0.923 at
the baseline's sparse gated rows (8.1), so day-10 rows near 0.925 are the likely binding ones:
twelve such rows pass together with 0.59 at 2,400 and 0.998 at 4,800. Each cell's $R$ is therefore
the smallest of 2,400, 3,200 and 4,800 at which the family product reaches 0.95.

If no $R$ up to the caps carries the family, every row whose plug-in coverage is below 0.925 moves to
reported before the declaration. Those rows stay experimental through part (e)'s own
`variance_rel_sd` floor (3.5.9), and the first target stays at day 10 so that the floor is measured
there. The bias clause passes with 0.9993 for a true bias up to about 0.08 SD at $R = 2{,}400$ (its
99% half-width is 0.053 SD). Design values are 2,400 for `day_cf` and `cont_cf` and 1,600 for
`mechanism_correct`, whose finite-sample bias the pilot reads (X70's `outcome_correct` needed 2,800,
rev 3.8). The caps are 4,800 and 3,200, `outcome_correct` and `both_wrong` run 800 each, and every
row has one $n$ (1,000).

**Seeds.** One new integer base seed per cell, with streams named `day_cf`, `cont_cf`,
`mechanism_correct`, `outcome_correct`, `both_wrong`, `pilot/<cell>`, `plugin_limit` and `truth`. The
design test records each one, and the seed test that scans `tests/` checks that they are distinct.
Smoke: two replicates per cell, read by code.

**Comparator.** None in continuous time. `concrete` 1.0.5 handles a baseline treatment only (5.6).
R `ltmle` on the daily panel would compare one discrete estimator with another, which `ltmle_daily`
already does with the shipped and separately registered X70 engine
(`hazard-time-varying-multinode`). The paper's own code uses HAL (arXiv v1 App. C.4
**[relayed]**), which is out of scope (decision 2026-11-05); it is no released package and was not
read. So no R phase exists and nothing waits on idle capacity.

**Budget** (per-fit times are estimates; E1's smoke and the pilot measure them, and the brief uses
the measured values).

| item | fits | seconds per fit (estimate) | CPU-h |
| --- | --- | --- | --- |
| `day_cf` | 2,400 | 10 (grid at most 30 days, about 4,000 segment rows, up to about 12 nodes) | 6.7 |
| `cont_cf` | 2,400 | 60 (grid about 3,500 times) | 40 |
| `mechanism_correct` | 1,600 | 10 | 4.4 |
| `outcome_correct`, `both_wrong` | 2 × 800 | 10 | 4.4 |
| `ltmle_daily` | 1,000 | 30 (30 nodes; unmeasured, E1's smoke times it) | 8.3 |
| pilots (400 for each of four cells), smoke | 1,600 + | | 11 |
| truths, the plug-in limit | $6 \times 10^7$ simulated units; one fit on $2 \times 10^5$ units | | 2.5 |
| **total** | | | **about 80; 120 with a 1.5× margin; about 130 at the caps (about 195 with the margin)** |

If E1's smoke or the pilot projects more than 200 CPU-h, the row thread holds the run and reports
before it starts.

**Pilot finding (2026-11-25, `e2-pilot-diagnosis.md`).** The first pilot (a6b630d2) carried no
rung: the influence-curve SE ran 7 to 8% wide on every static cell at any n, because the default
treatment model pooled baseline and visit rows under one main-terms fit while the law's baseline and
visit mechanisms differ. "The defaults hold the treatment model" was therefore false, and
`mechanism_correct` did not test double robustness. The row lead chose the fix (option A): the
default treatment library fits baseline and visits separately, a witness test checks the influence
curve against the exact EIF on a law whose mechanisms differ, and the pilot reruns on the fixed
engine. No gate moved. The rule-regime bias (pooled +0.093 SD, present before targeting) is not a
demonstrated defect and stays a reported reading.

**Measured and accepted (row lead, 2026-11-25).** E1's smoke put a 30-node X70 fit above 3,000 s, so
`ltmle_daily` as written projected over 800 CPU-h. The row lead accepted the redesign E2 declares:
the first 400 `day_cf` draws on a 9-node X70 panel ending at days 3, 6, 10, 13, 16, 20, 23, 26 and
30, reported, with that panel's own truth computed by simulation (it is a different estimand from
$\psi_r$; design review E2, S5). With it the smoke projects about 93 cloud CPU-h, under the hold. The `cont_cf` time may be well above 60 s: node rows times a grid of about 3,500
times and three exits, plus the continuation over every row, visit-grid time and eight cells, is
about 5 to 15 times the baseline's cells per step (review N5). Peak memory is estimated at 1.5 GB, so
`--jobs` is min(cores, ⌊RAM / 2 GB⌋) until E1's smoke replaces the estimate with
`longitudinal_peak_bytes` (3.5.8).

**Where it runs.** Local (8.12, decided by the planner), ahead of the X6 bootstrap runs, which Eric
put at the lowest local priority (2026-11-19), and only after E1's smoke has measured the `cont_cf`
and 30-node X70 fit times. The local machine ran the bootstrap keys at about a third of a cloud
core's speed (progress, 2026-11-24), so 80 to 120 CPU-h take about 15 to 23 hours on its 16
threads. A cloud runner on 4 cores would take about 20 to 30 hours. No R phase exists.

**Red-cell readings, declared now.**

- A red calibration row is a finite-sample red only when the 99% interval of its SE ratio contains
  1, its coverage is consistent with 0.95, and the diagnosis finds no defect. It then goes to
  `reporting` with an owner in the roadmap's Red-cell owners table. Any other red row is a defect
  suspect, and an unfixed defect never ends as an owner row (`guide/studies.md`, "Red cells").
- One exception is declared (rev 7, review S6). With $G$ right and the continuation approximated,
  the IC variance is expected to be conservative (3.5.7), so an SE ratio above 1 is the expected
  direction. A calibration row red only because its SE-ratio interval lies above 1.07, with its
  coverage interval at or above 0.95 and no defect found, reads as conservative: it goes to
  `reporting` with an owner, and the labels follow the primary rows. A red on the low side stays a
  defect suspect.
- Diagnosis first reads where the red falls. Red in `cont_cf` only points at the untied path (the
  reduced grid, the continuation held at many visit times). Red in `day_cf` only points at the tie
  rule. Red at day 30 in both, with day 10 green, points at the visit or covariate term, which grows
  with the visits.
- Red rule rows alone point at the rule's slot, its evaluation or the decision visits. Red in
  `mechanism_correct` points at targeting and the slot weight (3.5.6). Each diagnosis runs paired
  arms on fresh seeds and reruns at most the affected cell, only for a code defect.
- A red rule row keeps only rules experimental (8.10). Static regimes are labelled from their own
  rows, so a red rule row holds back no static label.
- `outcome_correct`, `sparse_calibration` and `both_wrong` are reported and start no diagnosis.
  `ltmle_daily` gates nothing either; a mean paired difference above 0.5 of the continuous engine's
  SE starts a diagnosis of both engines on the same draws.

### 5.8 What each study extends

`continuous-time-survival` gains the comparator phase (5.6), and regenerates only on the S path (5.2). The four new
studies are new slugs; none extends another registered study, because each has its own law or its
own fitted configuration.

## 6. Docs and the roadmap

Per PR, following `docs/development/writing-for-readers.md` and the documentation procedure
(`python -m tests.prose`, judge, `--update`, `accepted:` reasons), `nox -s docs` before handoff.

- `docs/technical-reference/continuous-time-survival.md`: "Inference" gains the early-time
  diagnosis (the sparse-cell and weight mechanisms, B1's fitted-hazard deficit) and the three floors
  and what they label (risks and RDs). If S, it also gains S with the PV covariance formula, the
  switch and its threshold's provenance, the comparison with the IC on the gated rows and the
  width-matched mechanism. If IC, it gains the comparison and why the default stayed (A). The refusal table gains the live refusals C1 to C4, C6 and C7 (C5 dropped, C8
  withdrawn; C, D, E). The "Evidence" section states each new study's reading (A-D).
- `docs/technical-reference/method-evidence/`: a page per new study; `continuous-time-survival.md`
  gains the comparator phase.
- `docs/technical-reference/index.md:52` and `evidence.md:525`: rows updated.
- `docs/user-guide/survival.md:170-207`: the restricted mean and the ratio, main path first (C); the
  bootstrap in a Details dropdown (D).
- `docs/references.md`: Rytgaard and van der Laan (2024) keeps "the locators are those of arXiv v2"
  (the published version is still unread, R0'); the Rytgaard, Gerds and van der Laan (2022) entry
  gains the supplement (doi:10.1214/21-AOS2114SUPP; Lemmas S4, S7, S8, S1.6, S3.2) for (e); Cai and
  van der Laan (2020), *Int J Biostat* 16(2), doi:10.1515/ijb-2017-0070, read as arXiv:1905.10299v2,
  for (d)'s warning; Giacomini, Politis and White (2013) read as CWP11/12 if the screen ships; van der
  Vaart and Wellner (1996) Section 3.9 and Andersen et al. (1993) only after R3(i) and R2 are read.
- Roadmap, part (a) (review 3, m8; review 4, m12): PR A replaces row (a) of the X6 table by (a2),
  "a corrected interval for the first quartile", citing `continuous-survival-variance`'s committed
  declared readings (5.1). The entry says that the first quartile stays experimental under the share
  floor, and that the default interval there under-covers by a one-sided miss. It records that PV
  carries per-draw information at matched width but its level is biased low by the hazard fit, and
  that S gains mostly through row-adaptive width. A shift by the influence curve's skewness, stated
  as a derivation with no source cited, did not help in the exploratory runs. The 4,000-unit cell (rev 4's V6) runs
  when a candidate exists. (d)'s BCa reading at the first quartile is its next evidence. If every other X6
  part closes first, (a2) becomes its own main-roadmap row with that text. It never becomes a
  red-cell owner row, because no gated cell is red.
- Roadmap: each delivered part leaves the X6 table in its PR. The row leaves `docs/roadmap.md`
  (lines 85 and 799-819 and the reference at 1848-1853) in the PR that delivers the last part, with
  the refusal retargeting of 8.6.

## 7. Order of work, PR split, dependencies

### 7.1 PRs (rev 2 order: C first)

| order | PR | content | depends on | conflicts |
| --- | --- | --- | --- | --- |
| 1 | C | (c): weighted targets, methods, E-value, `continuous-survival-functionals` | nothing open; its study reads the shipped interval (influence-curve variance, range-logit levels from Fix-3 PR 2 #637, identity differences until Fix-3 PR 3). The band row waits for the band thread's PR 2 | `_targeting.py`, `result.py` (methods) |
| 2 | A | (a1) on both paths: the floors of 5.1 and `continuous-survival-variance`; if S, S with the PV covariance and S on contrasts (3.1) and the regeneration (5.2); if IC, the private PV computation; the X6 table's row (a) becomes (a2) | C merged (A rebases on C's `result.py`; if S, extends its `contrast()`, `ratio()`, `rmtl()`, `rmst()`); Fix-3 PR 2 merged; if S, Fix-5 merged for `variance_source`, or PR A adds the explicit-variance path to `make_estimate` itself | `result.py` (support; if S, estimates) |
| 3 | B | (b): support rule, `continuous-survival-causes` | A (its gate reads the default interval and floors A ships) | `result.py` support only |
| 4 | D | (d): bootstrap, `continuous-survival-bootstrap` | C (it resamples the whole fit, restricted means included); A for the Wald reference | `engine.py` |
| 5 | F | (f): comparator phase | if S, A's regeneration of the registered study; if IC, nothing open | tests only |
| - | E1, E2 | (e): new engine (E1, experimental), then its study (E2); 7.5 | X70 (b2) merged (#694); E2 after E1 | new modules; `_chunked.py`, `cox.py`, `result.py` shared |

B's code and A's code can be written while C is in review; their studies run in the order above.
If Fix-3 PR 3 (correlated MOVER differences) lands after A's studies run, Fix-3 PR 3's own audit
reads A's and C's difference rows, as Fix-3 PR 2's audit read the registered study (progress.md,
21:00).

### 7.2 Coordination

- **Fix-3:** PR 2 (#637) already gives the engine's risks the range-logit interval and audited
  `continuous-time-survival` (10/10 groups moved, largest coverage change 0.0079, no flips;
  progress.md 21:00). A's variance composes through `std_error`, so A's studies read the shipped
  interval, and after PR 3 the MOVER differences.
- **Fix-5:** if S, reuse `variance_source` and the support-kind pattern (or PR A adds the
  explicit-variance path itself); if IC, no dependency.
- **Band thread:** C's band row waits for its PR 2.
- **X70:** (b2) merged (#694); E reuses its node design, slot rule, continuation and law (M) (3.5, 4.5). `rows/X6/sources.md` §2 (R1) is shared with X70, whose (b) rests on the same paper: Lemma S8's bounded-number-of-jumps condition and S3.2's within-time order apply to X70 (b) too.

### 7.3 Shared-test and allow-list edits (pre-approved under Eric's 2026-11-13 20:46Z rule; each needs the implementation review's confirmation that it is needed and does not game a test)

| PR | file | edit | why it is needed |
| --- | --- | --- | --- |
| C, A, B, D, E | `src/cleverly/_support_rows.py:5769` `EXEMPT_STUDIES` | one entry per new slug, with the reason text of the `continuous-time-survival` entry (`:5871`) | the continuous engine has no node structure for a support key; `continuous_survival_support` reads these studies directly |
| A, B, C, D, E | `tests/studies/evidence/registry.py:~740` | import each new `STUDY` | registration |
| A, B, C, D, E | `tests/studies/evidence/descriptions.py:9727-9730` | one description block per study | the grid's description of each row |
| A, B, C, D, E | `tests/unit/test_method_evidence.py:4113` `UNCOMMITTED_MODULES` | each new study module while its artifacts are not committed, removed in the same PR once they are | the fast tier otherwise fails on a declared study before its run |
| A | `tests/unit/test_continuous_survival.py:717` | the support test reads the three floors of 5.1 (`variance_rel_sd`, share, size) | the rule it checks changes |
| C | `tests/unit/test_continuous_survival.py:717` | the support test reads restricted-horizon fits (3.3) | a new configuration the support function labels |
| C | `tests/unit/test_documentation_api.py` `EXAMPLE_TARGETS` | add `ContinuousSurvivalResult.rmst`, `.ratio`, `.curve` if the task spine lists them | the Examples requirement |
| F | the R-runner container hash list | the `concrete` runner's hash | R-runner hashes are gated |

### 7.4 Order inside each PR

Theory notes and tests first (exact witnesses fail before the code), then code, then the study module
and declaration, design review, pilot, run, artifacts, docs, roadmap edit.

### 7.5 PR E: order and size (revs 6 and 7)

E splits in two, as PR D did once Eric chose to merge D's code before its full run (2026-11-19).

| PR | content | merges when | size (estimate) | effort (estimate) |
| --- | --- | --- | --- | --- |
| E1 | the engine, data, nuisances, targeting and result (3.5.1 to 3.5.10), `entry=` in `cox.py`, the `_chunked.py` and `_memory.py` generalization, laws PL and PL2 and tests T-e1 to T-e24, the capability-sweep kind and plot-matrix entry, the technical-reference page, every estimate experimental, and a smoke pilot of 50 fits per cell that measures the `cont_cf` and 30-node X70 per-fit times and the peak memory (review N4, N5) | review and remediation done, the fast suite and `nox -s docs` green, the baseline engine's block and golden tests unchanged (8.11, decided by the planner) | library about 2,500 to 3,500 lines; tests about 2,500 to 3,000; docs about 400 | 3 to 4 implementer sessions, the implementation review and remediation: about 5 to 7 days |
| E2 | the study module (law, plug-in separation, truths, pilot, properties, regeneration), declaration, design review, pilot, run, registration, part (e)'s support constants (3.5.9), the method-evidence page, the roadmap edit | the record is committed and passes | study code about 2,500 to 3,500 lines | 2 to 3 sessions and about 15 to 23 hours of local run: about 3 to 5 days |

E1 goes first and E2 starts from main after E1 merges, because the study reads the merged engine.
Rev 6 took its plan review (`plan-review-e.md`), and rev 7 applies it: B1 and B2 are fixed in the
plan before E1's code starts, and B3 before E2's declaration. E1 touches files the baseline engine
shares (`_chunked.py`, `cox.py`, `result.py`). Open follow-ups touch them too: PR F is tests only,
and the bootstrap registration reads committed artifacts. So E1 rebases on whatever lands first.

## 8. Open questions

| # | question | recommendation | whose call |
| --- | --- | --- | --- |
| 8.1 | Which interval is the default of part (a)? | **Both paths are written** (2.1.4, 3.1, 4.1, 5.1, 5.2). On the same 1,637 fits, S against the IC at the supported (gated) rows: treated cause 2 at 1.12 rises from 0.916 to 0.930 (4.8 paired SEs) at +4.7% width; treated cause 2 at 2.32 from 0.935 to 0.944 at +2.7%; RD cause 2 at 1.12 from 0.926 to 0.933 at +2.6%. The other nine gated rows move by +0.000 to +0.003 at +0.1% to +1.0% width. The registered run reads the IC at 0.923 at treated cause 2 at 1.12, which shrinks but does not reverse the gap. At the first quartile, experimental on either path, S lifts treated cause 2 from 0.898 to 0.927 at +8.1%. Mechanism: row-adaptive width; against a width-matched IC, S gains at most 0.010. **If S:** rev 3's machinery and ship rule (power stated, PV × 1.15 control 0.908), $R = 3{,}600$, regeneration, about 90 + 100 CPU-h. **If IC:** the floors only, $R = 1{,}200$, about 25 CPU-h. Planner: either is defensible on the evidence; S is the merit case on the supported rows, and the coordinator recommends it | Eric (decision card) |
| 8.2 | max(IC, PV) everywhere? | No: as S at the first quartile, and 1.7% to 4.7% wider at every median and upper-quartile row (2.1.4). Reported in the study | settled |
| 8.3 | The support floor | Three explicit floors (5.1) for risks and RDs, each from the default's rows with both paths declared: `variance_rel_sd` per rule with a monotone cap ($r^*_{\mathrm{prim}}$ from the primary rows, V7 included), the share floor at 0.40 unless every first-quartile row of V1 to V4 and V7 passes (then 0.25, no lower; predicted not to fall), `MEASURED_N` at 1,000 unless every V3 primary row passes | planner, confirmed by the study |
| 8.4 | (d) design and budget | Settled by `sources.md` §4-§5: warp speed is a screen only (it estimates the pooled-quantile interval's coverage and can miss variance-type failure, which is (a)'s failure); no theorem covers the cross-fitted bootstrap, so B2 is reported at $R = 1{,}000$; B1 is the full run sized by the family rule, about 1,560 to 2,730 CPU-h, plus B2's 765, local. Only the scheduling is Eric's | Eric (scheduling) |
| 8.5 | (e) competing risks | Settled: ship. R1 shows the lemmas are generic per process (S4, S7); the coefficient for $J$ causes is derived under three stated conditions (2.5) and checked by T-e1, T-e2 on a competing-risk exact law. C8 withdrawn | settled |
| 8.6 | When X6 closes, where do the refusals that cite roadmap X6 point (`engine.py:47-51`, `cox.py:36-43, 470-478`, `data.py:16-27, 170-184, 230-265`, `study.py:1605-1623`, `evalue.py:552`)? None of clusters, weights, doses, rules, more arms, eliminated causes or mixed libraries is in the X6 table. `cox.py:477` says mixed libraries are "planned (roadmap X6)", which the table does not hold | Retarget each to `roadmap=None` in the PR that closes X6, and drop "is planned" from `cox.py:477`. Adding them as X6 parts would keep the row open on work no one has scoped | Eric |
| 8.7 | Should the restricted mean be allowed without `restricted_horizons=` as an untargeted plug-in labeled experimental? | No: it is a different estimator with no solved score; refuse (C1) | settled |
| 8.8 | Should `TimeToEvent(grid="continuous")` pass `restricted_horizons` from a declared `tau`? | Yes, where the estimand declares one; otherwise the study route offers only the risks | planner |
| 8.9 | The in-sample bootstrap's label before R3(i) is read | `experimental` with the reason "the bootstrap delta-method conditions are not yet read first-hand", lifted to the B1 reading once R3(i) confirms them (2.4) | planner; R3(i) via the local research thread |
| 8.10 | Should part (e) fit deterministic rules ("treat when $L(s) = 1$") beside static regimes? Rev 5's C7 refused them for want of a study | **Decided: yes.** Rytgaard et al. §2.2 define the target for dynamic regimes (**[relayed]**), the gradient keeps its form with $1\{A = d(\cdot)\}$ in the clever weight, and X70 (b2) already fits known policies on the grid. The rule's 12 gated rows reuse `day_cf`'s fits; the rule adds one backward pass per fit, not draws (review Q7). Rules are read at decision visits (3.5.2). A red rule row keeps only rules experimental. Stochastic policies stay refused as an implementation gap (C7) | planner, decided 2026-11-25: the coordinator took the planner's recommendation as a planner decision, not the owner's |
| 8.11 | Merge E1 (the engine, every estimate experimental) before E2's study runs, as Eric chose for PR D on 2026-11-19? | **Decided: yes.** It keeps each PR reviewable (about 5,500 to 7,000 lines in E1), the labels say what is not yet measured, and the golden tests pin the shared `_chunked.py` refactor (review Q7). The study then runs on merged code | planner, decided 2026-11-25 (as 8.10). **Superseded 2026-11-25:** the project rule (a row's code merges only with its committed Python studies; Eric's code-first exception covered PR D only) holds, so E1 and E2 land together in one PR from `claude/x6-part-e2`; PR #752 was closed unmerged |
| 8.12 | Where does E2's run (about 120 CPU-h with margin) go? | **Decided: the local queue, ahead of the X6 bootstrap runs**, which Eric put at the lowest local priority on 2026-11-19, and only after E1's smoke has measured the `cont_cf` and 30-node X70 fit times (review N4, N5). At the local machine's measured speed that is about 15 to 23 hours on 16 threads. If the local machine is unavailable when E2 is declared, a cloud runner on 4 cores (about 20 to 30 hours). There is no R phase | planner, decided 2026-11-25 (as 8.10) |
