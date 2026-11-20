# X6 plan: continuous-time survival and competing risks, parts (a) to (f)

Rev 5, 2026-11-14 (revs 1 to 3 on 2026-11-13, rev 4 the same day). Planner: cloud thread "Add continuous-time survival and
competing risks" (jceyf4). Code cited at cleverly-tmle `d25c4631` (main after X91 part G, #636). The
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
| (e) time-varying treatment and covariates | the continuous-time TMLE of Rytgaard, Gerds and van der Laan (2022), with competing causes as a natural extension (R1 read) | new `continuous-time-longitudinal` | local (about 150 CPU-h) | E, after X70 (b2) merges |

Linear-remainder verdict: **not exposed** in any part (2.7).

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
treatment monitoring time, with time-varying covariates, right censoring and competing causes, by
the targeting of Rytgaard, Gerds and van der Laan (2022) (2.5). Starts after X70 (b2) merges; R1 is read (`sources.md` §2).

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
| C7 | (e): a dynamic or stochastic regime, a continuous treatment, an intervention on the monitoring intensity | `IMPLEMENTATION_GAP` | "the continuous-time longitudinal TMLE estimates static regimes at every treatment time; Rytgaard, Gerds and van der Laan (2022) treat dynamic regimes, but no study here measures one." Roadmap: none (8.6) |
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
paper's order above; E reads X70 (b2)'s within-node order from its merged code (not verified here),
and T-e3 states the order and checks agreement on a law where the orders coincide. (e) reuses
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

### 3.5 PR E, part (e)

New module `src/cleverly/survival/longitudinal.py` (`ContinuousLongitudinalTMLE`) and
`_longitudinal_targeting.py`; a long-format data class beside `ContinuousSurvivalData` with one row
per monitoring event. The detailed code plan is written after X70 (b2) merges, as a later revision of this
section.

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

### 4.5 Part (e)

Written with rev 2. At least: T-e1, EIF against the Gateaux derivative on an exact discrete-time
law with a time-varying binary covariate and two competing causes, with large jumps (hazards of at
least 0.2 per grid time), so that a coefficient conditioned on $S(t^-)(1 - d\Lambda_l)$ in place of
$S(t)$ fails (2.5); T-e2, a mutation per intensity
term ($\ell$, $a$, each $d_l$) and the $Z_{t,L(t)}$ term, each with a competing-risk law where the
term is nonzero; T-e3, agreement with X70 (b2)'s EIF on an integer-grid law where both engines' within-time orders
coincide, with the paper's order ($(N^c, A)$ of the previous time, then $N^d$, $N^a$, $N^\ell$, $L$)
stated in the test (2.5); T-e4, a unit whose death and covariate change share a time reads the death
first (nonzero witness: the covariate change would move that death's hazard).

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
`coverage_floor` 0.90 and below `over_coverage_ceiling` 0.99, the SE ratio's interval lies inside
`se_ratio_sanity` (0.8, 1.2), and the bias is equivalent to zero within 0.2 SD. A *calibration* row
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

### 5.7 Part (e): `continuous-time-longitudinal` (PR E)

Designed with rev 2. Law: a continuous-time version of Rytgaard et al. §9 **[relayed]** (binary
$A(t)$ and $L(t)$, time-dependent confounding of treatment and censoring), truth by a large
Monte Carlo under the intervention, plus the integer-grid cell shared with X70 (b2). Estimated 100 to
150 CPU-h, **local**.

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
| - | E | (e): new engine and study | X70 (b2) merged (R1 already read) | new modules |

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
- **X70:** E waits for (b2). `rows/X6/sources.md` §2 (R1) is shared with X70, whose (b) rests on the same paper: Lemma S8's bounded-number-of-jumps condition and S3.2's within-time order apply to X70 (b) too.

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
