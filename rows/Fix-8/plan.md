# Fix-8 plan: registered studies of the shipped targeting and fitting options (X76)

Rev 2.2, 2026-11-13 (Part G replanned on law `LG2`; rev 2.1, 2026-11-12, folded review 2.1 minors into 5.0). Row: Fix-8 (TRACKER row 52), roadmap item X76
(`docs/roadmap.md:1496-1516` at cleverly-tmle `1136744`). Every `file:line` below is at `1136744`
unless it says otherwise. Pilot scripts are in `rows/Fix-8/pilots/`; the rev 2 readings are in
`rows/Fix-8/pilots/rev2-results.txt` (its last two sections hold the rev 2.1 and rev 2.2 readings). The review of
rev 1 is `rows/Fix-8/plan-review.md`; the review of rev 2 is `rows/Fix-8/plan-review-2.md`.

## Rev 2.2.2 (Part G implementation review, `review-partG.md`, folded in)

- m1: 5.8's reading stands: a red witness is a shortfall of `G31.isotonic`, not a defect suspect.
  The design test passes only the three calibration cells to `gating_findings` and checks that
  each red witness appears in a `G31.isotonic` shortfall sentence with its measured share. Part C
  (5.5) had no witness sentence, and its design test (already run, every gated cell green)
  treats a red stop-share witness as a defect suspect; 5.5 now says so. No gating code changed.
- n1: the section 4 Part G identity is checked as D = followers - residual + others at 1e-12,
  with the node-1 score residual bounded at 1e-8 on its own; the follower-indicator mutation
  fails the residual bound (with the residual term the decomposition holds for any covariate).
- n3: the tolerance rule's "refits 300 draws" is met by the committed 300-draw table and three
  fast-tier refits (draws 1, 0 and 9: no move, 0.095 SE and 0.107 SE, so the material indicator
  is set on one refit). Recorded in the study README.
- n4: both streams publish a reported `stalled_fits` count (logistic fits stopped at
  `max_iter`). n5: a share cell's placeholder columns are kept off the evidence page by a design
  test; the binding and material events are passed as explicit comparisons.
- m2, n2: limit text (never regimen named; the gs2 clause says the unprojected interval
  under-covers there, SE ratio about 0.94) and the two "never binds" conditions in the docs.

## Rev 2.2.1 (review of rev 2.2, folded in)

- Major: `projected_t1` R is declared from the arm-pooled predictive rule on the pooled pre-read (expected 4,000 to 4,800, about 0.5 CPU-h more), not 2,400; the 5.0 pre-read trigger also covers the SE-ratio band, not only coverage. Supersedes the R in 5.8 and the 5.9 Part G row.
- Minor: the limit says the projection "changed coverage by at most {disagreement share}" instead of "costs no coverage".
- Minor: a reported paired cell on the gs = 2.0 law (mean move about 0.20 SE, max about 0.78 SE) measures larger moves; the limit quotes its number instead of "larger moves untested".

## Rev 2.2

Part G only (2.7, 3.8, the section 4 Part G row, 5.8 and the section 6 Part G rows); nothing else
changed. The Part G implementer stopped before coding with four findings (`progress.md`, Part G
entry of 2026-11-13; `pilots/isotonic_tolerance_check.py`, `pilots/isotonic_structural_check.py`).
All four are adopted. Part G's law changes (`LG` to `LG2`), so the plan needs another review of
Part G. New readings: `pilots/isotonic_continuous_pilot.py`, `pilots/isotonic_point_survival_pilot.py`,
section "Rev 2.2" of `pilots/rev2-results.txt`.

| finding | decision | sections changed | rev 2.1 text superseded |
| --- | --- | --- | --- |
| 1 The `LG` binding is the lbfgs default tol 1e-4 (share 0.577, 7.1e-4 SE; 0.20 and 1.7e-8 SE at tol 1e-12; 0.03 and 4.5e-11 SE with an exact Newton fit) | adopted. `LG` is dropped. 2.7 now derives when a projection can bind from the node-1 score identity: saturated node regressions give D >= 0 exactly, so `LG` cannot bind once the score is solved. The study's logistic learners are pinned at tol 1e-13, and the design test refits pilot draws at tol 1e-10 and gates nothing that differs between the two | 2.7, 5.8 | 2.7 third bullet (extrapolation, targeting steps); 5.8 law `LG`, `move_bound` |
| 2 Rev 2.1's mechanisms do not operate on `LG` | adopted. New law `LG2`: two nodes on `G31.isotonic`'s key, continuous W, logistic outcome learner and linear pseudo learner, so the two horizons' node-1 fits differ in class. It binds on 0.350 of 2,400 draws, moves the level by at least 0.1 SE on 0.182, by up to 0.65 SE, and the moves agree to 1.5e-7 between tol 1e-10 and 1e-13. With linear learners at both horizons it bound on 0 of 400 draws. Unlike `LG`, `LG2` gives a material move with an interval present, so Part G gates the projected interval's calibration, not only a binding share | 2.7, 3.8, 4, 5.8 | 3.8 cells and limit text; 4 row G; 5.8 cells, R |
| 3 Horizon 2 of `always` withholds `std_error` on 0.597 of `LG` draws | adopted. Horizon-2 cells are reported only, with the share of draws that have an SE (on `LG2`: 0.961 for never, 0.822 for always), and coverage is read on those draws | 5.8 | none |
| 4 The Phi(-sqrt(m)) explanation is the wrong mechanism | adopted. Part G rewrites the paragraph of `point-survival-curve.md:217-220` and the docstring of `point_survival_curve_properties.py:40-48` from the identity, and drops the 0.136 share there (its learner tolerance is unrecorded) | 6 | 6 point-survival-curve row |

Outside the Part G sections, these lines are superseded and were left as written: item 3 of "What
the row is" (a material move is now measured on `LG2`), the 1.1 row G (cells per 3.8), the 0
row "Pilots, rev 2" (add the two rev 2.2 pilots), rev 2 finding 8's decision, and the 5.9
`isotonic-binding` row (R 2,400, budget unchanged at 0.5 CPU-h).

## Rev 2.1

All 5 findings of the rev 2 review are adopted; none is rejected. One study law changed (Part F's
treatment mechanism), so the plan needs another review of that change; the rest is wording,
limits and declared design-test steps. Rev 2.1 supersedes the rev 2 text named in the last column.

| finding | decision | sections changed | rev 2 text superseded |
| --- | --- | --- | --- |
| 1 (major) Part F EY cell reads about 0.93 | adopted. Read on 2,200 draws: the `markov_order=1` EY cell covered 0.919 (SE ratio 0.94). Diagnosis: no defect in the `markov_order` path (the full-history fit reads the same, 0.919; at n = 8,000 both read 0.953, SE ratio 1.02), so a finite-sample effect of the heavy-tailed cumulative ratio. The law's treatment mechanism changed to strong persistence; on 2,100 draws the K cells read 0.956, 0.948 and 0.947 with SE ratios 0.99-1.01, the control 1.36 SD and the DR positive 0.008 SD. The L4 K cells were read the same way (2,100 draws: widened 0.949 and 0.946, SE ratio 0.978): no change. 5.0 gains a pre-read rule for every calibration cell | 5.0, 5.2, 5.7 | 5.7 `LF1`/`LF2` treatment mechanisms and pilot numbers |
| 2 (major) LC3 greedy bias unstated on the greedy rows | adopted. Diagnosis run: greedy selects W1 plus a varying subset of the instruments, and the plain TMLE with those propensity sets and the same wrong outcome regression has limit bias 0.78-1.07 SD at n = 400,000 (0.10-0.13 SD with the full, correct propensity). A law property when both selected nuisances are wrong, with no code cause, so no fix entry. `C12.greedy` and `C01.greedy` both state it as a limit, and the C-TMLE evidence page gains a limitation row | 1.1, 2.3, 3.4, 5.5, 6 | 2.3 "Also measured on `LC3`" paragraph; 3.4 limit text; 5.5 greedy row's last sentence |
| 3 (minor) "no such law exists" | adopted: "no law we tried (8 laws, cell-mean and logistic GLM learners, in sample)", and flexible node-1 learners are named as untried | What the row is item 3, 2.7, 3.8, 6 | the same sentences |
| 4 (minor) LC3 sizing takes b at its point estimate | adopted: the design test states b's 99% interval and takes its lower limit; the limit stays above 0.45 SD down to b = 1.0 (0.62 SD; 1.20 SD at b = 3.0) | 5.5 | none |
| 5 (nit) "X91 part G takes G52-G54" | adopted: dropped. The reserved ids `T52`-`T54`, `C12`, `G55`-`G57` collide with nothing on main or remote branches; confirm with the X91 part G thread | 1.1, 7 | 1.1 first paragraph; 7 "takes `G52`-`G54`" |

## Rev 2

All 20 findings of the rev 1 review are adopted; none is rejected. Rev 2 changes the theory of
Parts A and G, five study laws (the Part A necessity laws, Parts C, E, F and G) and the scope of
Part A (step-bounded and best-iterate fits under a rule are keyed apart; derived estimates are
widened). It therefore needs another review.

| finding | decision | sections changed | rev 1 text superseded |
| --- | --- | --- | --- |
| 1 (blocker) necessity control cannot fail | adopted. The N cells are rebuilt on a misspecified initial outcome regression with a near-calibrated SE and read on an arm mean: law `LN` (point) and the `mechanism_correct` configuration of the `survival` law (LTMLE). Pilots: plain coverage 0.84 and 0.85 at K = 8, widened 0.965 and 0.975. 2.1 now states the defect as a missing guarantee that is favourable on correct laws | 2.1, 5.1, 5.2, 4 (A) | 5.1 `residual_necessity` row and law `L2` as its law; 5.2 N row; 2.1 "Measured sizes" |
| 2 (blocker) realized-b bound is not a bound | adopted. The summary prints the residual and says the interval adds it, with no coverage sentence. `score_check` prints a bound only from the a priori cap `rule_bound_se` (arm means under `scaled_var`, rule met). `bound_check` is deleted; plain coverage of every rule cell is a reported row. Nit applied: the extreme case is B = -b sign(Z) | 2.1, 3.2, 4 (A), 5.1, 5.2, 6 | 2.1 "The printed bound"; 3.2 `wald_coverage_bound` row; 4 row A bound test; 5.1 and 5.2 `bound_check` |
| 3 (blocker) conservative-reading clause | adopted: deleted. K cells take the standard reading; only the N positive keeps its declared coverage-floor reading | 5.0 | 5.0 last sentence of the red-cell bullet |
| 4 (blocker) `step_bound=`/`iterate=` licensed by deletion | adopted, option (a). PR 0 keys `step_bound` (with `step_search`) and `iterate` whenever `stopping != "relative"`; under `relative` the key records the defaults, so those fits keep their rows. A rule fit with a step bound or `iterate="best"` matches no `T52`/`G55` row and reads experimental. The `step_bound` cell stays reported | 1.1, 1.3, 2.1, 3.1, 4 (0, A) | 1.3 first bullet; 5.1 `step_bound` row's parenthesis |
| 5 (major) derived estimates unwidened | adopted. `make_estimate` takes a required `rule_widened` keyword; every builder that combines estimates inherits it (any input widened). `T52`/`G55` kinds include `derived`. Relative fits are tested by `ci == plugin_interval` | 1.1, 2.1, 3.2, 4 (A) | 1.1 row A kinds; 3.2 estimate-builder row; 4 "byte-equal" control |
| 6 (major) mixture inflates the control's SD | adopted. LC3 is sized by the mixture formula at the pilot stop share's lower limit (p = 0.68, limit 1.29 SD); the stop-before-confounder share is a gated witness (>= 0.3); the conditional bias is reported; greedy with patience on LC3 is a gated paired positive; whole-path positivity was checked (bias 0.001 SD) | 2.3, 5.5 | 5.5 `late_confounder` row and LC3 law |
| 7 (major) "correct Q" is not correct | adopted. Parts E and F use laws whose time-varying covariate and outcome are linear-probability, so `LinearRegression` contains every iterated regression; mechanisms are logistic and fitted by logistic regression. L3 keeps `canonical-ltmle`'s known mechanisms. The design tests report every positive's exact-law limit | 2.5, 2.6, 5.2, 5.6, 5.7, 4 (E, F) | 5.6 law `LE`; 5.7 laws `LF1`, `LF2`; 5.2 L3 learners |
| 8 (major) binding immaterial | adopted, the fallback. Eight pilot laws (2,400 fits, a flat truth included) found no material move: saturated learners never bind, GLM learners bind on 19-95% of draws with moves of at most 7.1e-4 SE. 2.7 gives the reason. Part G measures the binding share and the move size, and the limitation is reworded to "binds, with moves of at most X SE". The rule for a missed binding share is declared | 1.1, 2.7, 3.8, 5.8, 6 | 2.7 two-horizon coverage argument; 5.8 K cells and law; 6 "drop the limitation row" |
| 9 (major) trimmed point beyond evidence | adopted. `G56` rows set `learners=` to the study's classes; "when", not "iff" | 1.1, 2.5, 3.6 | 2.5 first bullet; 3.6 row text |
| 10 (major) docs list incomplete | adopted: every page named is in section 6 against its part | 6 | 6 table |
| 11 (minor) delta formula exact only for linear fluctuation | adopted: the witness tests the Q* formula under the default logistic fluctuation and the delta formula under `fluctuation="linear"` | 4 (D) | 4 row D |
| 12 (minor) LR reference (i) | adopted: dropped; reference (ii) stays | 5.4 | 5.4 LR references row |
| 13 (minor) tangent-space argument | adopted for Parts D and F, with the testable restriction | 2.4, 2.6 | 2.4 "as every identification assumption does" |
| 14 (minor) greedy heuristic | adopted: called a heuristic, joint-only confounding named as a counterexample class, the row's claim kept to the measured cells | 2.3 | 2.3 greedy bullet |
| 15 (minor) CP level | adopted (moot for the deleted gate): every coverage and share limit is the registry's two-sided 99% Clopper-Pearson interval | 5.0 | 5.1 sizes sentence |
| 16 (minor) pilot misread | adopted: mean b 0.045-0.076 SE on one-step walks; widening costs about 0.09-0.15 SE of width | 2.1, 8 | 2.1 "Measured sizes"; OQ1 cost |
| 17 (minor) A-ltmle budget | adopted; the budget is recomputed for the redesigned study (11 CPU-h) | 5.2, 5.9 | 5.2 and 5.9 budgets |
| 18 (minor) Newton cells measure the relative estimator | adopted: said in 2.1 and on the page; every rule cell records the share of fits that met the rule within `max_iter` | 2.1, 5.1, 5.2, 6 | none |
| 19 (minor) PR 0 vs X91 part G | adopted | 7 | 7 PR 0 row |
| 20 (nit) shifted-interval rejection | adopted: re-argued about the interval | 2.1 | 2.1 alternatives row |

Open-question answers taken from the review: OQ4 is closed (`roadmap=None` is accepted for an
`INFERENCE_GAP` condition, `tests/unit/test_refusal_codes.py:191-193`, `:243+`; no F41), and OQ7
is closed (an exact unit test replaces the `sample_size` units cell). OQ2, OQ3, OQ5, OQ6 and OQ8
keep the recommendations the reviewer agreed with. OQ1 stays Eric's call.

Two more corrections found while re-reading for rev 2:

- Under `sample_size` the one-step residual is 0.002-0.004 SE on the review's pilot laws
  (`review-evidence/contrast.out`, `ss1`), so the residual witness cannot be gated on the
  `sample_size` cells. Rev 1 gated all four one-step cells; rev 2 gates the two `scaled_var`
  one-step cells and reports the others.
- `tests/unit/test_stopping_rule_report.py` checks the printed coverage bound
  (`docs/technical-reference/evidence.md:428`), so Part A rewrites it (4, 6).

## What the row is

Seven shipped options run, and every fit that declares one reads `experimental` because no
registered study measures it. The conditions live in
`src/cleverly/estimators/_option_support.py:45-144` (point fits, called from
`estimators/tmle.py:2602` and `estimators/iptw.py:1169`; the longitudinal stopping condition from
`longitudinal/estimator.py:5179`). Two more options read experimental because the longitudinal key
records them and no row names them: `ratio_trim=` and `markov_order`
(`_support.py:945-946`, `_support_rows.py:3101-3116`). The binding isotonic projection has a row
(`G31.isotonic`, `_support_rows.py:3638-3646`) whose only cell never binds
(`docs/technical-reference/method-evidence/point-survival-curve.md:210-221`).

X76 acceptance: a registered study per part, red cells reported, and a support row that names the
option. Parts: (a) `stopping="scaled_var"`/`"sample_size"`, point and LTMLE; (b)
`outcome_by_arm=True`; (c) `patience=` on the cross-validated C-TMLE path; (d)
`treatment_adjustment=`; (e) `ratio_trim=` on `LTMLE` and `SDR`; (f) `markov_order=`; (g) a
binding `isotonic=True`.

Three findings change what ships, decided on merits below:

1. **(a) Under a declared stopping rule nothing guarantees the Wald interval its level, and the
   coverage bound the summary prints is not a bound.** Part A ships a residual-widened interval,
   for base and derived estimates (2.1). Open question 1 asks Eric to confirm, because it departs
   from `tmle3`.
2. **(c) `patience=` on a pre-ordered path can stop before a needed candidate with a probability
   that does not shrink with n.** Only the greedy path gets a row; the pre-ordered strategies keep
   a permanent experimental label with an explanation (2.3). The pilot measures it: 74% of
   ordered fits stop before the confounder, with a standardized bias of 1.46.
3. **(g) On the two-horizon iterated-mean design a binding projection moves the earlier level by
   less than 0.001 SE.** Part G measures that and rewords the limitation; it cannot test an
   interval after a material move, because no law we tried (8 laws, cell-mean and logistic GLM
   learners, in sample) produces one (2.7).

## 0. Sources read

| source | locator | what it gives | read by |
| --- | --- | --- | --- |
| cleverly-tmle code and docs at `1136744` | cited inline | every option's construction, current labels, the key and row machinery, the existing exact tests (`docs/technical-reference/evidence.md:416-440`) | this plan |
| van der Laan & Rubin (2006), *Int J Biostat* 2(1), DOI 10.2202/1557-4679.1043 | Section 4.2, article pp. 24-25 (expansion, remainder, Donsker and L2 conditions) | the expansion psi(Q*) - psi0 = (P_n - P_0)D* - P_n D* + R2 used in 2.1 | read first-hand per `docs/references.md:19-25`; not re-read here |
| Westling, van der Laan & Carone (2020), *EJS* 14(2), DOI 10.1214/20-EJS1740 | arXiv:1810.09022v2 Section 2.1, Theorem 1 (i), (iv), (v), Theorem 2, Corollary 1 | PAVA on a grid; band limits projected; pointwise intervals at a projected level valid only for a strictly increasing truth | read first-hand per `docs/references.md:1711-1716` and `docs/technical-reference/longitudinal-tmle.md:1359-1393`; not re-read here |
| Ju et al. (2019), *SMMR* 28(2):532-554, DOI 10.1177/0962280217729845 | author preprint arXiv:1703.02237: Algorithm 1, Sections 4.1-5.5, 7.4 | greedy and pre-ordered C-TMLE paths, CV selection | read first-hand per `docs/references.md:1103-1116`; it does not describe `patience` as far as that entry records |
| R `tmle3` at `ed72f8a` `check_convergence`; R `ctmle` `ctmleDiscrete` `patience` | as transcribed in `fluctuation/_score.py:403-423` and `estimators/ctmle.py:1785-1830` | the two stopping thresholds; the patience counter | implementation references already pinned in the repo |
| Bickel, Klaassen, Ritov & Wellner (1993), *Efficient and Adaptive Estimation for Semiparametric Models* | Section 3.3 (gradients in a submodel; the efficient influence function is the projection on the tangent space) | the tangent-space sentences of 2.4 and 2.6 | standard result; check `docs/references.md` for an entry before the page cites it (R5) |
| Pilots, rev 1 | `pilots/stopping_binary_pilot.py`, `stopping_contrast_pilot.py`, `timing.py`, `sizing.py`; the reviewer's `review-evidence/necessity.py`, `*.out` | residual sizes under each rule, fit timings, pass probabilities | rev 1 and the review |
| Pilots, rev 2 | `pilots/necessity_arm_pilot.py`, `necessity_hazard_pilot.py`, `ratio_trim_pilot.py`, `markov_order_pilot.py`, `late_confounder_pilot.py`, `isotonic_binding_pilot.py`; readings in `pilots/rev2-results.txt` | the redesigned controls' power, the new laws' calibration, the LC3 stop share, the binding move sizes | this plan |

Readings for the local research thread (none blocks implementation; each blocks only the
sentence that would cite it):

- **R1.** van der Laan & Gruber (2016), "One-step targeted minimum loss-based estimation based on
  universal least favorable one-dimensional submodels", *Int J Biostat* 12(1):351-378, DOI
  10.1515/ijb-2015-0054. Listed but unread (`docs/references.md:372`). Need: the stopping rule
  sigma/(sqrt(n) log n) and what the paper claims about the residual. Part A's docs cite it as
  the origin of `scaled_var` once read; the widening argument does not depend on it.
- **R2.** Any published analysis of early stopping (`patience`) on a C-TMLE candidate path:
  Ju et al. (2019) published version Sections 4-5 and the R `ctmle` vignette/manual for
  `ctmleDiscrete(patience=)`. Need: whether any source states a consistency property of the
  early-stopped selection. Part C cites it if it exists; the row's claim is the measured cells.
- **R3.** Westling et al. (2020), published version: confirm the arXiv v2 locators of Theorem 2
  and Corollary 1. Part G's page cites them.
- **R4 (optional, context only).** Petersen, Porter, Gruber, Wang & van der Laan (2012),
  "Diagnosing and responding to violations in the positivity assumption", *SMMR* 21(1):31-54,
  DOI 10.1177/0962280210386207: the bias-variance trade of weight truncation, for Part E's page.
- **R5.** A first-hand entry for the tangent-space facts of 2.4 and 2.6 (BKRW 1993 Section 3.3,
  or van der Laan & Robins 2003 Section 1.4). The argument is standard; the sentence on the page
  cites whichever entry `docs/references.md` holds or gains.

## 1. Scope

### 1.1 What ships, per part

Row ids reserved for this row: `T52`, `T53`, `T54`, `C12`, `G55`, `G56`, `G57`. They collide with
no row on main or on any remote branch; confirm with the X91 part G thread, which adds `G` rows,
before PR 0 lands (open question 8).

| part | study (slug) | new or changed support rows | label after the study passes |
| --- | --- | --- | --- |
| 0 | none | plumbing: four point options and `stopping` enter the keys; `step_bound` (with `step_search`) and `iterate` enter both keys under a declared rule; `markov_order` becomes a declared flag | no label changes |
| A | `option-stopping-point`, `option-stopping-ltmle` | `T52.<rule>.<targeting>.<outcome>` (8 rows over the `T01` key: rule in {`scaled_var`, `sample_size`}, `targeting` in {`iterative`, `one_step`}, outcome in {binary, continuous}; `step_bound` none, `iterate="last"`); `G55.<rule>.end_of_study` (`G01` key) and `G55.<rule>.survival` (`G31.survival` key, hazard one-step) | `supported`. Kinds: Wald and derived (`point_row` adds `derived` to every P1/P2 row, `_support_rows.py:176-177`; derived estimates inherit the widening, 2.1); not band, not bootstrap. Limit names the widened interval and says the Newton cells measure a walk that lands inside the threshold. Every other composition with a declared rule (step bound, best iterate, DRTMLE, CTMLE, cross-fitted, weighted, clustered, strata, MSM, policies, bands, bootstrap) stays experimental through the key |
| B | `option-outcome-by-arm` | `T53.in_sample.<outcome>`, `T53.stacked.<outcome>` (`T01`/`T02` keys with `outcome_by_arm=True`) | `supported`, Wald and derived. DRTMLE/CTMLE/multi-arm/weighted with `outcome_by_arm=True` stay experimental |
| C | `option-patience` | `C12.greedy` (`C01.greedy` key with `patience` declared), kinds point; `C01.greedy` gains a limit | point `supported`, with the LC3 limit on both greedy rows (3.4); the interval stays withheld (`working_mechanism_plugin`, F18). Pre-ordered strategies with `patience` stay experimental permanently, with the text in 1.2 |
| D | `option-treatment-adjustment` | `T54.in_sample`, `T54.stacked` (`T01`/`T02` binary keys with `treatment_adjustment` declared), families P1, P2 | `supported` under the declared restriction, limit states the restriction and the measured failure when it is false. Continuous outcome, DRTMLE, CTMLE, AdaptiveIPTW with the option stay experimental |
| E | `option-ratio-trim` | `G56.ltmle.in_sample`, `G56.ltmle.cross_fitted`, `G56.sdr.in_sample`, `G56.sdr.cross_fitted` (`G01`, `G02`, `G23.in_sample`, `G23.cross_fitted` keys with `ratio_trim=True`), kinds point, `learners={"outcome": LinearRegression, "pseudo": LinearRegression}` | point `supported` with a limit (consistent when the outcome regressions are, and measured only with a parametric outcome regression); the interval stays withheld (`trimmed_ratio_plugin`, F30). A trimmed fit with any other outcome learner matches no row |
| F | `option-markov-order` | `G57` (LTMLE, end of study, four binary nodes, censoring, in sample, `markov_order=True`) | `supported` under the declared restriction. SDR, gcomp, IPW, IPSI, cross-fitted and survival fits with `markov_order` stay experimental |
| G | `isotonic-binding` | `G31.isotonic` gains the binding cells (`binding_witness`, `move_bound`) | stays `supported`. Its limitation is reworded, not dropped: the projection binds on the study's law with moves of at most the measured X SE, and no cell measures an interval after a material move. A red binding cell becomes a shortfall of `G31.isotonic` |

### 1.2 Refusals and permanent experimental labels

No new refusal. Each option computes the requested quantity, and the estimand never changes, so
the scope-and-refusals rule ("refuse when the code returns a misleading number or has no path")
does not apply.

Part C keeps one condition, rewritten, for `patience=` on `ordered`, `discrete`, `lasso` and
`learners` (reason `INFERENCE_GAP`, `roadmap=None`, accepted by
`tests/unit/test_refusal_codes.py:191-193` and `:243+`; the reason code describes the uncertainty
calculation, `_refusal.py:43-45`, so the text carries the consistency reason):

> "The setting patience={p} stops a pre-ordered candidate path after {p} candidates whose
> cross-validated risk is not a new minimum. A candidate the outcome regression needs that is
> ordered after them is never scored, so the estimate can stay biased at every sample size
> (study option-patience, cell ordered_late_confounder). patience=None scores the whole path; on
> strategy='greedy' each step adds the candidate that lowers the risk most, and the registered
> row C12.greedy covers it."

### 1.3 Out of scope

- `iterate=` and `step_bound=` under `stopping="relative"` keep the label of the fit
  (`_option_support.py:23-27`); PR 0 records their defaults in the key under `relative`, so this
  is unchanged. Under a declared rule they are keyed and stay experimental (finding 4).
- `node_bounds=`, `hazard_pooling=` (X33 rows `G45`), `ratio_trim=` on the hazard path (X80, R-d1).
- Comparator runs. The existing fixtures (`tmle3_updater.json`, `drtmle_stratify.json`,
  `ctmle_patience.json`, `ctmle_wg.json`) stay as implementation parity. An `lmtp` pairing of
  Part E's trimmed fits is possible later on the local R queue and blocks nothing.
- Intervals after quantile trimming (F30) and after a selector path (F18). This row measures their
  point estimates only.
- Bootstrap intervals of a rule fit are not widened; the `T52`/`G55` kinds exclude bootstrap, so
  they stay experimental.
- The effect-modification axis (`T49`/`T50`) already measures `outcome_by_arm=True`; PR 0 moves
  its condition into the key without changing its label.
- A binding projection on more than two horizons, after cross-fitting, or on a hazard model
  (2.7).

## 2. Theory per option

Notation: D* the efficient influence curve at the fitted nuisances, se its plug-in standard
error, z the normal quantile, r_n = P_n D*(Q*, g_n) the score the targeting leaves (the
estimate's `score`, `inference/influence.py:1065-1071`), Z = (P_n - P_0)D*_0/se and
B = r_n/se.

### 2.1 (a) Stopping rules

**What the option does.** `stopping="scaled_var"` stops the targeting walk once every score
column, in the outcome's units, is at most sd_j / (sqrt(n_u) min(log n_u, 10)); `"sample_size"`
at 1/n_u (`fluctuation/_score.py:403-423`; Targeting docs `methods.py:654-664`). On an LTMLE fit
each node stops at the first Newton iterate that meets the rule; on the hazard model the rule
judges each horizon or every target (`longitudinal/estimator.py:6861-6874`). A walk can also stop
at `max_iter` without meeting the rule; its residual is then not bounded by the threshold.

**Expansion.** By the TMLE expansion (van der Laan & Rubin 2006, Section 4.2),

psi(Q*) - psi0 = (P_n - P_0) D* - r_n + R2, so (psi_hat - psi0)/se = Z - B + o_P(1).

The default solves r_n to `tol`, so B vanishes. Under a declared rule that is met,
|r_n| <= sum_j |g_j| tau_j, with tau_j the column thresholds. For a unit-weight arm mean under
`scaled_var` this gives the a priori cap |B| <= c_n = 1/min(log n_u, 10)
(`validation/score.py:980-998`, `rule_bound_se`). c_n is never below 0.1, so B is O_P(1) and not
o_P(1). For a contrast the column thresholds use the arm curves, which share terms the contrast
cancels, so no small cap exists (`validation/score.py:84-89`). Under `sample_size` the cap is
sum_j |g_j| / (n_u se), which is O(n^-1/2) in SE units, but it depends on the outcome's units at
finite n.

**What fails: a missing guarantee.** The plain interval covers when |Z - B| <= z. Its coverage
depends on the joint law of (Z, B), which the user cannot check, so no argument gives it the
level 1 - alpha. Two regimes are measured:

- *Correctly specified initial fit.* The initial score is O_P(n^-1/2). The walk stops early, on
  the side of the initial score, which is positively correlated with the leading term, so the
  stopped error is a shrunken version of the full one. This is favourable: with the threshold
  multiplied by 8 the residual stays at 0.05-0.06 SE and plain coverage at 0.93-0.94
  (`review-evidence/nec_correct.out`, R = 300).
- *Misspecified initial outcome regression.* The initial score is O(1) with a fixed sign. The
  walk approaches the threshold from that side and stops at it, so B is nearly a constant b and
  the plain coverage is Phi(z - b) - Phi(-z - b). On law `LN` (5.1) at 8 times the threshold:
  mean b 0.99, SD of b 0.04, plain coverage 0.8425 against 0.832 predicted (R = 400). At the
  shipped threshold, b is at most c_n = 0.13, so plain coverage loses at most 0.2 points in this
  regime at n = 2,000.

Under arbitrary dependence with |B| <= c on every draw, the sharp bound is
P(|Z| <= z - c) = 2 Phi(z - c) - 1, attained at B = -c sign(Z) (the error is se(Z - B)):
0.9325 at c = 0.1316 (n = 2,000) and 0.9187 at c = 0.217 (n = 100). A contrast has no cap, so no
bound.

**The printed bound.** The summary note (`estimators/_point_summary.py:726-760`,
`longitudinal/_summary.py:819-850`, text `_summary/vocabulary.py:644-648`) and the score-check
rows (`validation/score.py:867-897`, `validation/_score_summary.py:282-289`) print
Phi(z - b) - Phi(-z - b) at the fit's realized b (`fluctuation/_score.py:478-511`). Neither that
formula nor 2 Phi(z - b) - 1 at the realized b bounds anything: across draws B is random and can
be largest where |Z| is near z. Only a cap fixed before the data are read gives a bound, so:

- the summary note says the interval adds the remaining score to its half-width and prints the
  residual in SE units, with no coverage sentence;
- `score_check` keeps `residual_se` and `rule_bound_se`, and reports `coverage_floor =
  2 Phi(z - c) - 1` at c = `rule_bound_se` only where that cap exists (an arm mean under
  `scaled_var` whose rule was met), as the floor of the *plain* interval (`plugin_interval`).
  Everywhere else it reports no number.

**Correction (ships in Part A).** Report psi_hat +/- (z se + |r_n|) under a declared rule, on the
inference scale. Then |psi_hat - psi0| <= se |Z| + |r_n| + o_P(n^-1/2), so the interval covers
whenever |Z| <= z, and coverage >= 1 - alpha + o(1) for either rule, any dependence between B and
Z, a walk stopped at `max_iter`, arm means and contrasts alike. The cost is 2|r_n| of width. This
is linearity applied to the read expansion: a natural extension with no new argument.

**Derived estimates.** A derived estimate phi(psi_hat) has curve grad(phi)' D and error
grad(phi)'(se Z - r_n) + o_P(n^-1/2) on the reported scales, so its residual is the mean of its
own curve, to first order, and the same widening by |mean of its curve| is valid. Every builder
that combines estimates (contrasts, transforms, ratio scales, strata) inherits the flag from its
inputs. A ratio's log-scale curve is the chain rule of the arm curves, so its mean is the
log-scale residual.

Alternatives rejected on merits:

| alternative | why not |
| --- | --- |
| keep the plain Wald interval and print a coverage number | the interval has no level guarantee, and no number computed from the realized residual bounds its coverage; a deterministic bound exists only for arm means under `scaled_var` |
| the shifted interval psi_hat + r_n +/- z se, point unchanged | asymptotically exact at Wald width, and it can be clipped to known bounds. The widened interval is preferred because it is simpler to state, it contains the shifted interval, and it stays valid when the first-order sign of r_n is wrong at finite n (for example a walk stopped at `max_iter` far from the rule) |
| a bias-aware critical value cv(b) with Phi(cv - b) - Phi(-cv - b) = 1 - alpha | valid only for a non-random bias; no source read here covers a data-dependent one |
| continue the walk to `tol` | makes the option a no-op |

**Measured sizes (n = 2,000).** The Newton walk (`targeting="iterative"`) under either rule left
|r_n|/se below 5e-5 in every pilot fit (`review-evidence/binary.out`, `contrast.out`): it steps
past the threshold and lands well inside it. The four iterative `T52` cells therefore measure an
estimator indistinguishable from the relative one; they license the rows and say so on the page.
The one-step walk under `scaled_var` left mean |r_n|/se of 0.045-0.076, at most 0.13 for EY1 and
0.34 for the ATE, with |r_n|/se above 0.01 in about 88% of fits; on the `survival` law with the
study's learners, 82-92% (`rev2-results.txt`). Under `sample_size` the one-step residual was
0.002-0.004 SE. So the widening costs about 0.09-0.15 SE of width on one-step `scaled_var` walks
and nothing measurable elsewhere.

**`sample_size` and the outcome's units.** With small units, 1/n_u in outcome units is many SEs,
and the widened interval absorbs it. An exact unit test of the threshold arithmetic at small
units plus the widening identity replaces the units cell (OQ7, closed).

**Step bound and best iterate under a rule.** A bounded walk can stop at `max_iter` without
meeting the rule (`methods.py:654-680`), and `iterate="best"` reports an iterate the rule did not
judge last. The widened interval is still valid for them (it never used the rule), but no gated
cell measures them, so PR 0 keys both under a declared rule and they stay experimental.

Remainder form: a product remainder plus the residual. No linear-remainder pattern. Bands and the
t reference widen the same way: each component's half-width gains |r_n,j|.

### 2.2 (b) `outcome_by_arm=True`

One outcome regression per arm on the arm's rows and the covariates alone
(`estimators/_nuisance.py:1623-1680`, branch at `:2253`; R `drtmle(stratify=TRUE)`). It changes
the outcome model class only. The remainder is the ordinary product
P_0[(g_0 - g_n)/g_n (Q_0 - Q_n)], the interval needs both nuisances at a product rate, and double
robustness is unchanged. No linear-remainder pattern. The option helps exactly where a pooled
model misses an A-by-W interaction. A sparse arm leaves one per-arm fit on few rows, which is
Fix-3's territory; the study's arms are balanced. The study law's per-arm logistic regressions are
correct by construction (point treatment, no iterated regression).

### 2.3 (c) `patience=` on the C-TMLE path

The counter (`estimators/ctmle.py:1785-1830`) counts candidates whose CV risk is above the running
minimum and stops at `patience`; the selection is the smallest risk among the scored candidates
(`ctmle.py:2749-2756`). Selector paths withhold the interval (`working_mechanism_plugin`,
`_inference_status.py:241-275`, F18), so only the point estimate is at stake.

C-TMLE is consistent when the selected treatment model adjusts for what the outcome regression
misses. A candidate that removes O(1) outcome bias lowers the targeted CV risk by O(1). A
candidate with no bias to remove (an instrument, a precision variable) moves it by O(1/n) noise,
up or down with comparable probability.

- **Greedy path (heuristic).** Each step adds the candidate that lowers the training targeted
  loss most, so a candidate that removes bias on its own comes first, and the remaining
  candidates do not reduce risk at order one. This is a heuristic, not a theorem: when confounding
  is removed only by two candidates together (joint-only confounding), no single step lowers the
  risk at order one and the counter can stop before the pair. No source read here states a
  consistency property of an early-stopped path (R2). The row claims only the measured cells:
  `LC1` (bias) and `LC3` (patience leaves the greedy selection unchanged: identical estimates on
  99.25% of pilot draws, mean paired displacement 0.012 SD).
- **Pre-ordered paths** (`ordered`, `discrete`, `lasso`, `learners`). The order is fixed before the
  risk is read; a logistic pre-order puts strong predictors of A, instruments included, first.
  With `patience` noise-level candidates before a needed confounder, the probability of stopping
  before it tends to a positive constant. The estimator is then inconsistent with non-vanishing
  probability. No data check can exclude such an ordering. Measured on `LC3` (n = 2,000,
  R = 400): 74% of `ordered` fits with `patience=2` exclude the confounder, their bias is 0.114
  (3.9 SD of the whole-path fit), and the cell's standardized bias is 1.46, while the whole-path
  fit selects the confounder in 99.5% of draws with standardized bias 0.001. **Verdict: permanent
  experimental** (1.2).

The early-stopped estimator is a mixture. With stop share p and bias b on stopped draws (in units
of the common SD), its standardized bias is p b / sqrt(1 + b^2 p (1 - p)), capped at
sqrt(p/(1 - p)) however large b is. At the pilot's p = 0.74 and b = 3.9 the formula gives 1.456
against 1.459 measured. 5.5 sizes the control with it.

Also measured on `LC3`: the greedy fit has standardized bias 0.42 with or without patience
(0.437 with patience 2). That path is the one `C01.greedy` and `C12.greedy` license, so the
measurement is evidence about both rows, not only a reported diagnostic. Diagnosis (rev 2.1,
`pilots/late_confounder_diagnosis.py`): the greedy path selects W1 in every draw and adds a
varying subset of the instruments (40 draws: W1 alone 7, W1 and one instrument 13, two 10, all
three 10). A logistic regression of A on such a subset is misspecified, because the true
propensity given the subset averages the logistic over the omitted instruments. With the outcome
regression also wrong, the targeted fit keeps a bias. The plain TMLE with the same propensity sets
and the same outcome regression, at n = 400,000, has limit bias 1.04-1.07 SD (W1 alone),
0.78-0.83 SD (W1 and Z1) and 0.10-0.13 SD (all four, the correct model; the design test finds whether this
residual is the default `g_bounds` truncation on this strongly instrumented law). Averaged
over the selected sets this is of the order of the measured 0.42 SD. The bias is
therefore a property of the estimator when both selected nuisances are wrong, reproduced without
the C-TMLE code; no code cause, so no fix entry. Both greedy rows state it as a limit (3.4), and
5.5 still reads the effect of `patience` as the paired difference against the greedy whole path.

### 2.4 (d) `treatment_adjustment=`

The repo already derives the theory (`docs/technical-reference/point-treatment-tmle.md:934-1027`).
The declaration restricts the model: g depends on W only through W_g. With Z = W \ W_g and
g_bar = E[g_0 | W_g], the remainder adds P_0[(1 - g_0/g_bar)(Q* - Q_0)].

| case | first part | interval |
| --- | --- | --- |
| A: restriction true (Z affects Y only) | 0 (H1 analogue) | covered at the product rate |
| B: restriction false, Z an instrument, Q on full W | linear in the Z-varying outcome error | not covered |
| B with Z removed from `adjustment=` | 0 (H2 analogue) | covered |

Case B **is** the linear-remainder pattern (science.md "The linear-remainder check"). The interval
ships only under the declared restriction, where the term vanishes. Why that is the same kind of
licence as a known mechanism: the restricted model changes only the treatment factor's tangent
space, from T_{A|W} to the smaller T_{A|W_g}. The parameter psi = E[Q(1, W)] does not depend on
g, and the nonparametric EIF D* = (A/g)(Y - Q) + Q - psi has components only in T_W and
T_{Y|A,W}, which the restriction leaves whole. So D* lies in the restricted tangent space and is
the EIF there too (R5); with g fitted inside the restriction, the remainder is the ordinary
product, and the interval is valid and efficient in the restricted model. The restriction is
testable from the data (A independent of Z given W_g, for example a likelihood-ratio test of Z in
the treatment regression), which the page states.

science.md then requires one cell on a non-H1 law with an estimated index: Part D's
`instrument_slow_outcome` ladder. With a correct parametric Q in case B the term is an extra
O_P(n^-1/2) linear term, so the plug-in SE is off by an amount the design test computes from the
stacked estimating equations; reported, not gated.

### 2.5 (e) `ratio_trim=` on LTMLE and SDR

The trim replaces per-node ratios above a quantile Q_q of all n x T entries (zeros included) by
Q_q, then multiplies (`longitudinal/ratio_trim.py:1-35`, `docs/technical-reference/longitudinal-tmle.md:1672-1722`).
For one node, psi(Q*) - psi0 = (P_n - P_0)D*_trim - P_n D*_trim + P_0[(r_trim - r_0)(Q_0 - Q*)].
Targeting solves the second term, and r_trim - r_0 does not vanish on the trimmed share at any
n. So:

- the estimand does not change, but double robustness is lost on the trimmed share: the point is
  consistent when the outcome regressions are (the converse is not shown);
- with a correctly specified parametric Q the extra term is an O_P(n^-1/2) linear term that the
  plug-in curve omits, so the plug-in SE is not the SE (pilot: plug-in SE ratio 0.54 at
  q = 0.95). With a nonparametric Q the term decays at the Q rate, so in SD units it grows like
  sqrt(n) times that rate. The `G56` rows therefore pin the outcome learners to the study's
  parametric class.

"Correctly specified" must hold at every iterated regression, not only at the last node. On a law
with continuous W and binary L the node-1 regression is a mixture of logistic terms and no GLM
contains it. Part E's law makes the time-varying covariate and the outcome linear-probability in
(W, history), so every iterated regression under a static regimen is linear in the history and
`LinearRegression` contains it; the treatment and censoring mechanisms stay logistic and are
fitted by logistic regression (5.6).

The shipped withholding status (`trimmed_ratio_plugin`, `_inference_status.py:402-436`;
`longitudinal/estimator.py:4017-4038`) is right. The row licenses the point only, with that limit.
SDR's sequential double robustness degrades the same way (weights `W_{t,s}` trimmed,
`longitudinal-tmle.md:1687`). Not the index pattern; worse than it (first order in the Q error).

### 2.6 (f) `markov_order=`

Every nuisance at node t reads W and a window of the last nodes (`longitudinal/data.py:244-265`,
`:3185-3225`, `:1286-1313`): mechanisms read L_{t-k}, ..., L_t and A_{t-k-1}, ..., A_{t-1}; the
outcome regression reads L_{t-k}, ..., L_t plus the arms of rule nodes in the window. If the law
is Markov of order k in that sense, the iterated regressions and mechanisms under any static
regimen depend only on the window too, so the windowed nuisances can be correctly specified. The
estimator is the ordinary LTMLE with its product remainder.

Tangent-space sentence: the Markov model restricts every conditional factor to its window. The
nonparametric EIF is a gradient of every submodel, so the plug-in curve gives a valid interval in
the restricted model. Its components H_t (Q_{t+1} - Q_t) carry the cumulative ratio H_t, which
reads the full treatment history, so they generally lie outside the restricted tangent space and
the curve need not be the efficient one there; the row claims validity, not efficiency (R5). The
restriction is testable (each factor independent of the older history given the window).

If the restriction fails on both the outcome side and the mechanisms, the fit is inconsistent. If
it fails on one side only, LTMLE's double robustness keeps it consistent. No linear-remainder
pattern. The key records whether an order is declared, not its value: the argument is the same for
every k (open question 3).

As in Part E, the positives must be correct at every iterated regression: Part F's law makes L_t
and Y linear-probability in the window, so each iterated regression is linear in the window and
`LinearRegression` contains it (5.7).

### 2.7 (g) A binding isotonic projection

Unit-weight PAVA moves levels and band limits only; influence curves and SEs stay
(`longitudinal/estimator.py:3617-3651`). The pointwise interval at a projected level is claimed
only for a strictly increasing truth, where the projection is asymptotically the identity
(`longitudinal-tmle.md:1385-1391`, Westling et al. Theorem 2, Corollary 1).

Two horizons: with D = theta_hat_2 - theta_hat_1 and D^- = max(0, -D), the projection gives
theta_tilde_1 = theta_hat_1 - D^-/2 and theta_tilde_2 = theta_hat_2 + D^-/2. A move matters for
the horizon-1 interval only when D^-/2 is a material fraction of se_1.

**When D can be negative (rev 2.2).** For horizon k, the level is theta_hat_k = P_n Q*_k1, the mean
over all n rows of the targeted node-1 regression, and the node-1 fluctuation solves
P_n[H_1 (Y~_k - Q*_k1)] = 0, with H_1 the node-1 clever covariate (zero off followers) and Y~_k
the node-1 pseudo-outcome (`longitudinal/sequential.py:24-42`). Adding and subtracting P_n[H_1 Q*_k1]
and differencing the horizons gives the identity

D = P_n[H_1 dY] + P_n[(1 - H_1) dQ*],  dY = (1 - Y_1) Q*_22 >= 0,  dQ* = Q*_21 - Q*_11,

exact up to the two node-1 score residuals. The first term is nonnegative. So:

- Saturated node regressions never bind. If g_1 is fitted by cell shares and dQ* is constant
  within a cell, the clever covariate sums to the cell count in each cell, the second term is 0
  and D >= 0 exactly, whatever the event count. Law `LG` (binary W; node regressions train on
  followers only and a static arm adds no column, so main-terms logistic fits are saturated) is
  such a design. Its pilot binding (rev 2.1: share 0.577, at most 7.1e-4 SE) came from lbfgs
  stopping at its default tol 1e-4 with the node-1 score unsolved: at tol 1e-12 it read 0.20 and
  1.7e-8 SE, and with an exact Newton fit 0.03 and 4.5e-11 SE, which is rounding (implementer's
  check). Rev 2.1's "extrapolation to non-followers and the targeting steps" does not operate there.
- Non-saturated fits can bind. The second term is P_n[(1 - H_1) f] with E[(1 - H_1) f] = 0 at the
  true g, so it is noise of order n^(-1/2) scaled by the spread of dQ*. dQ* holds the true
  node-2 increment and the gap between the two horizons' node-1 fits: horizon 1's is the outcome
  learner's, horizon 2's the pseudo learner's (`estimator.py:3336-3339`). When their classes
  differ the gap does not vanish with the increment, and the projection binds whenever the
  increment is small against that noise. The binding share is about P(D < 0); Phi(-sqrt(m)), with
  m the node-2 event count, is not the mechanism, since m enters only the first term.

Pilots (logistic learners at tol 1e-13; each design was also refitted at tol 1e-10 on 300 or 400 of
its draws, and the shares agreed exactly):

| design | binding share | move (SE of the level) | on `G31.isotonic`'s key |
| --- | --- | --- | --- |
| `make_point_survival`, five horizons, W1 binary and W2 four-level, node-3 hazard x0.05, n = 400 | 0.36 | at most 0.014 | no (one baseline treatment over five nodes) |
| same, n = 2,000, hazard x0.01 | 0.363 | at most 3.4e-3 | no |
| `LG2` (5.8), never regimen, horizon 1, n = 2,000, 2,400 draws | 0.350 | mean 0.135 on moved draws; at least 0.1 on 0.182 of draws; max 0.65 | yes |
| `LG2` with `LinearRegression` outcome and pseudo learners, 400 draws | 0 | none | yes |

On 300 `LG2` draws the moves agree to 1.5e-7 relative between the two tolerances, no move falls
between 1e-12 and 1e-6 SE, and the smallest is 4.8e-4 SE. On `LG2` the unprojected
horizon-1 interval is calibrated (coverage 0.9421, SE ratio 0.968 on 2,400 draws), so the projected
interval can be read there. Stronger confounding gave larger moves (mean 0.20 SE at gs = 2.0) but
pushed the projected coverage under the 5.0 pre-read line (0.934 against 0.939 unprojected on 800
draws; 0.917 against 0.928 on moved draws), or made the unprojected fit under-cover (0.89-0.92 at
gs = 2.5). So `LG2` is the largest move tried with a calibrated base interval, and the gs = 2.0
reading hints that larger moves may cost coverage.

What this licenses. `LG2`'s truth is strictly increasing, with a horizon-2 increment of 0.0042, or
0.22 se_1, for the never regimen. A binding share of 0.35 at n = 2,000 means Theorem 2's
asymptotics have not taken hold. The study measures the projected interval in that finite-sample
regime; it does not extend the claim to a flat truth. At moves of this size the projected and
unprojected intervals disagree on 0.46% of draws, so a passing cell shows the projection does no
harm at moves up to about 0.65 SE and cannot show more. Larger moves, flat stretches and other
learner pairings stay untested, and the limitation says so (3.8).

If the design test's tolerance check fails (5.8), Part G falls back to no study: `G31.isotonic`
keeps `isotonic_t2` alone, its limitation states that no cell measures a binding projection, and
the docs rows of section 6 still replace the Phi(-sqrt(m)) explanation with the identity.

### 2.8 Linear-remainder verdicts

| part | verdict |
| --- | --- |
| A | no; product remainder plus a residual the widening absorbs |
| B | no |
| C | interval withheld (selector path, F18) |
| D | yes when the restriction is false (case B); the interval ships only under the declared restriction (case A, H1 analogue, with the tangent-space argument of 2.4); `instrument_slow_outcome` is the required non-H1 cell |
| E | not the index pattern; a first-order Q-error term; interval withheld |
| F | no under the restriction |
| G | no |

## 3. Code

### 3.1 PR 0: plumbing (no study, no label change)

| file | change |
| --- | --- |
| `src/cleverly/_support.py:748-776` (`point_key` options) | add `"stopping"` (str, `getattr(estimator, "stopping", "relative")`), `"outcome_by_arm"` (bool), `"patience"` (bool: declared), `"treatment_adjustment"` (bool: `data.treatment_covariate_names is not None`), and under a declared rule only: `"step_bound"` (`"none"`, `"search"` or `"fixed"`, from `step_bound` and `step_search`) and `"iterate"` (`"last"`/`"best"`). Under `stopping="relative"` the last two record `"none"` and `"last"` whatever the fit declares. AdaptiveIPTW reads every option by `getattr` with defaults |
| `src/cleverly/_support.py:937-949` (`longitudinal_key` options) | add `("stopping", ...)`, `("step_bound", ...)` and `("iterate", ...)` with the same rule (LTMLE takes both, `longitudinal/estimator.py:362-364`, `:1265`); record `markov_order` as `data.markov_order is not None` |
| `src/cleverly/_support.py:1294-1311` (`support_for` nearest-row text) | when `options` differs, name each differing option and value, as the qualifier branch does at `:1300-1308`. An unstudied option composition then reads "differing on options (stopping='scaled_var')" |
| `src/cleverly/_support_rows.py:59-100` (`default_options`) | add `stopping="relative"`, `step_bound="none"`, `iterate="last"`, `outcome_by_arm=False`, `patience=False`, `treatment_adjustment=False` for every engine |
| `src/cleverly/_support_rows.py:2973-3060` (`_projection_rows`) | `T49`/`T50` override `outcome_by_arm=True` |
| `src/cleverly/_support_rows.py:3101-3116`, `:3119-3254` (`_x33_options`, `long_row`) | `long_row` gains `stopping: str = "relative"`, `step_bound: str = "none"`, `iterate: str = "last"`, `ratio_trim: bool = False`, `markov_order: bool = False`; `_x33_options` passes them through |
| `src/cleverly/_support_rows.py:3064-3073`, `:5248-5260` | append per-part hooks `_x76_stopping_point_rows()`, `_x76_by_arm_rows()`, `_x76_patience_rows()`, `_x76_adjustment_rows()` to `POINT_ROWS` and `_x76_stopping_long_rows()`, `_x76_trim_rows()`, `_x76_markov_rows()` to `LONGITUDINAL_ROWS`, each returning `()`. Each later part fills only its own function, so the PRs do not touch the same hunk |
| `tests/studies/support_cases.py` | the matching per-part case hooks, each returning `()` |
| `src/cleverly/estimators/_option_support.py` | unchanged. The conditions keep every label as it is until each part deletes its own |

The key options are not in `OPTION_ALLOWLIST` (`_support_rows.py:5370-5384`), which
`tests/unit/test_support_rows.py:484-487` requires.

### 3.2 Part A: stopping rules

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py:672-1071` | `ParameterEstimate` gains `rule_widened: bool = False` (a dataclass field, documented under `Parameters`). `_wald_interval(widen: bool)` adds `abs(self.score)` on the inference scale to the half-width when `widen`, before any transform. `ci` (`:983`) calls it with `widen=self.rule_widened`; `plugin_interval` (`:996`) with `widen=False`, so it stays the plain Wald of the curve (docstring says so). `_plugin_wald_test` (`:869`) and `_plugin_pvalue` (`:891`) match `ci`: reject when the distance to the null exceeds z se + abs(score), so p = 2(1 - Phi(max(0, abs(T) - abs(score)/se))), or the t analogue |
| `src/cleverly/inference/influence.py:1349` (`make_estimate`) | a required keyword `rule_widened: bool` with no default, so mypy flags every call site that does not state it (17 call sites in `src/` today) |
| the 17 `make_estimate` call sites (`grep -rn "make_estimate(" src/cleverly`, less the definition and its doctest) | a builder that combines estimates passes `rule_widened=any(e.rule_widened for e in inputs)`, next to the existing `inference_status(...)`/`minimum_reference_df(...)` inheritance: at least `inference/results.py:239-268` (`smooth_contrast`, which `result.contrast` reaches from `estimators/base.py:876` and `longitudinal/estimator.py:1983`), `inference/results.py:861-893` and `inference/influence.py:2972-2995` (rr, or). A fit's own estimate builder (for example `estimators/tmle.py:6112`, `estimators/iptw.py:1826`, `:1859`, `longitudinal/estimator.py:4125`, `:4150`, `:4305`) passes `rule_widened=(stopping != "relative")` where the estimator has a `stopping` setting, else `False`. The implementer classifies each remaining site (`targets/base.py:680`, `:716`, `effect_curves.py:1579`, `inference/results.py:256`, `:346`, `estimators/dose_response.py:829`, `sensitivity/_tilt_targeting.py:558`, `longitudinal/structural.py:1798`) by whether it reads other estimates. The four direct `ParameterEstimate(` constructions (`inference/influence.py:1710`, `estimators/_strata.py:737`, `estimators/tmle.py:6514`, `estimators/atmle_result.py:888`) and every `replace(estimate, ...)` that builds a new estimate from others take the flag the same way; the field's default would let them omit it, so the stratified route has its own exact test (4). `relative` fits keep `ci == plugin_interval` exactly |
| `src/cleverly/inference` band builders | widen each component of a band built under a rule by its abs(score) |
| `src/cleverly/fluctuation/_score.py:466-560` | delete `wald_coverage_bound`; add `rule_coverage_floor(cap, alpha) = 2 Phi(z - cap) - 1`, documented as the asymptotic coverage floor of the unwidened interval when |B| <= cap on every draw; `RESIDUAL_LINE` reworded to state the residual and the widening, with no coverage number |
| `src/cleverly/_summary/vocabulary.py:644-648`, `estimators/_point_summary.py:726-760`, `longitudinal/_summary.py:819-850`, `validation/_score_summary.py:282-289` | the note says the interval adds the remaining score to its half-width and prints the residual in SE units; no coverage sentence |
| `src/cleverly/validation/score.py:60-89`, `:219`, `:362-370`, `:867-897` | the row keeps `residual_se` and `rule_bound_se`; `coverage_bound` becomes `coverage_floor` from `rule_coverage_floor(rule_bound_se, alpha)` where `rule_bound_se` is finite and the rule was met, else NaN; docstrings say it is the plain interval's floor |
| `src/cleverly/_support_rows.py` `_x76_stopping_point_rows`, `_x76_stopping_long_rows` | `rows_over` the `T01` key for the 8 `T52` rows (options `stopping=<rule>`, `step_bound="none"`, `iterate="last"`); `G55.<rule>.end_of_study` on the `G01` key and `G55.<rule>.survival` on the `G31.survival` key (`:3557-3567`), kinds `_LONG_WALD` plus derived where the sibling row has it. Limit text: "Under a declared stopping rule the interval adds the remaining score to its half-width (study option-stopping-...). On the Newton walk the rule leaves a residual below 5e-5 SE, so these cells measure an estimator indistinguishable from the default." |
| `src/cleverly/estimators/_option_support.py:45-72`, `:90` and `longitudinal/estimator.py:5179` | delete `stopping_conditions` and its two calls; the key now decides |
| `src/cleverly/_support_rows.py:4978-4980` (`G47` limit) | "a stopping rule reads experimental through its fit condition" becomes "a stopping rule is keyed apart and reads experimental" |
| `tests/studies/canonical_option_stopping_point.py`, `option_stopping_point_properties.py`, `_option_stopping_laws.py` (laws `L1` reuse, `L2`, `LN`, and the study-local threshold-scale context manager of 5.1); `tests/studies/canonical_option_stopping_ltmle.py`, `option_stopping_ltmle_properties.py`; `tests/canonical/option_stopping_point/`, `.../option_stopping_ltmle/` (regenerate.py, README.md); `tests/studies/evidence/registry.py:581+` (two imports); `tests/studies/evidence/descriptions.py` | the studies of 5.1 and 5.2 |

### 3.3 Part B: `outcome_by_arm=True`

`_x76_by_arm_rows`: `T53.in_sample.{binary,continuous}` over the `T01` key and
`T53.stacked.{binary,bounded}` over the `T02` key, with `options={"outcome_by_arm": True}`.
Delete the arm-axis condition `_option_support.py:107-119` and the effect-modification condition
`:92-106` (the key already makes a pooled projection fit match no row since PR 0). Study files
`canonical_option_outcome_by_arm.py`, `option_outcome_by_arm_properties.py`,
`_option_by_arm_law.py`, `tests/canonical/option_outcome_by_arm/`.

### 3.4 Part C: `patience=`

`_x76_patience_rows`: `C12.greedy` = `C01.greedy` key (`_support_rows.py:1904-1915`) with
`options={"patience": True}`, kinds `_POINT`, limits "The selector plug-in interval is withheld."
and the LC3 limit, which `C01.greedy` (`_support_rows.py:1904-1915`) also gains: "On a law where
the outcome regression omits a confounder and the selected treatment model is misspecified given
the selected set, the greedy point estimate keeps a bias (study option-patience, cell
greedy_late_confounder: 0.42 SD at n = 2,000)."
`_option_support.py:120-130`: the condition fires only when `estimator.strategy != "greedy"`, with
the text of 1.2 and `roadmap=None`. Study files `canonical_option_patience.py`,
`option_patience_properties.py`, `_option_patience_laws.py`, `tests/canonical/option_patience/`.

### 3.5 Part D: `treatment_adjustment=`

`_x76_adjustment_rows`: `T54.in_sample` and `T54.stacked` over the binary `T01`/`T02` keys, families
`("P1", "P2")`, `options={"treatment_adjustment": True}`. Limit text: "The interval holds under the
declared restriction that treatment depends on the adjustment covariates only through the subset,
which the data can test. When treatment also depends on a left-out covariate, the bias grows with
n (study option-treatment-adjustment, cell instrument_slow_outcome)." Delete
`_option_support.py:131-143`. Study files `canonical_option_treatment_adjustment.py`,
`option_treatment_adjustment_properties.py`, `_option_adjustment_laws.py` (with the deterministic
perturbation learner of 5.4), `tests/canonical/option_treatment_adjustment/`.

### 3.6 Part E: `ratio_trim=`

`_x76_trim_rows`: four `G56` rows (keys of `G01`, `G02`, `G23.in_sample` and `G23.cross_fitted`,
`_support_rows.py:3756-3759`) with `ratio_trim=True`, kinds `point` only,
`learners={"outcome": LinearRegression, "pseudo": LinearRegression}` (`SupportRow.learners`,
`_support.py:1080`, `:1108-1125`; `long_row(..., learners=)`). Limit: "The trimmed fit is
consistent when every outcome regression is; the trim removes the double robustness on the
trimmed share (study option-ratio-trim, cell trimmed_wrong_outcome). Measured only with a linear
outcome regression; any other outcome learner reads experimental. No interval: F30." No condition
to delete. Study files `canonical_option_ratio_trim.py`, `option_ratio_trim_properties.py`,
`_option_trim_law.py`, `tests/canonical/option_ratio_trim/`.

### 3.7 Part F: `markov_order`

`_x76_markov_rows`: `G57` (`long_row` with the four-node binary treatment tuple the key builds,
`markov_order=True`, kinds `_LONG_WALD`), limit stating the restriction (the text of
`longitudinal/data.py:258-265`) and that the data can test it. Study files
`canonical_option_markov_order.py`, `option_markov_order_properties.py`, `_option_markov_law.py`,
`tests/canonical/option_markov_order/`.

### 3.8 Part G: binding isotonic projection

`G31.isotonic` (`_support_rows.py:3638-3646`): evidence `[curve, "isotonic-binding"]`, cells
`["isotonic_t2", "projected_t1", "binding_witness", "material_move"]`, and a limit with the
measured numbers: "On the isotonic-binding law (two nodes, a continuous baseline covariate, a
strictly increasing risk) the projection moved the horizon-1 level on {share} of draws, by at
least 0.1 SE on {share_01} and by at most {max} SE, and the interval at the projected level read
coverage {cov}. At these move sizes the projected and unprojected intervals disagreed on {disagree}
of draws, so the cell shows that the projection costs no coverage at these sizes and cannot show a gain. The moves arise because the two
horizons' node-1 regressions use different learner classes; a flat truth, larger moves and other
learner pairings are untested." A red cell becomes a shortfall instead (`SupportRow.shortfalls`,
`_support.py:1034-1080`). Study files `canonical_isotonic_binding.py`,
`isotonic_binding_properties.py`, `_isotonic_binding_law.py` (law `LG2` of 5.8, with its quadrature
truths), `tests/canonical/isotonic_binding/`. The study's logistic learner is one named class,
`LogisticRegression(C=inf, max_iter=100000, tol=1e-13)`, defined once in `_isotonic_binding_law.py`.

## 4. Tests (fast tier)

Every support test asserts the **row id**, not only the label: a mutation that drops an option
from the key makes a studied fit match the default row (`T01`, `G01`, ...), which also reads
`supported`.

| part | exact test | nonzero witness | mutation control that must fail |
| --- | --- | --- | --- |
| 0 | each of the four point options and `stopping` lands in the key with the fit's value; `step_bound`/`iterate` land under a rule and read `"none"`/`"last"` under `relative`; every point row carries the defaults; `T49`/`T50` carry `outcome_by_arm=True`; `markov_order` key is `True` after `with_markov_order(1)` | a `stopping="sample_size", step_bound=0.05` fit has key option `step_bound="search"`; a `relative` fit with `step_bound=0.05` has `"none"` and still matches `T01` | `point_key` without the option: the key test fails; recording `step_bound` under `relative`: the `T01` test fails |
| 0 | nearest-row text names the differing options | an unstudied composition's reason contains `options (stopping='scaled_var')` | the qualifier-only branch: the reason test fails |
| A | widened `ci` equals psi +/- (z se + abs(score)) at 1e-12 for EY1, ATE, RR (log scale), a t-reference fit, a DRTMLE fit and an LTMLE parameter; `p <= alpha` exactly when the null is outside `ci`, at five nulls | a one-step `scaled_var` fit on a fixed `_option_stopping_laws` sample has abs(score)/se > 1e-3 and `ci` wider than `plugin_interval` by 2 abs(score) | no widening: the witness fails; widening on the wrong scale for RR: the RR exact test fails |
| A | relative fits: `ci == plugin_interval` exactly, on fixed samples of TMLE, DRTMLE, LTMLE and the hazard model | `rule_widened` is `False` on each | widening under `relative`: this test fails |
| A | derived: `result.contrast(lambda p: p[0] - p[1], ["ey1", "ey0"])`, the same with `transform=Transform.log()`, a stratified estimate and `rr`/`or` under a rule: half-width = z se + abs(mean of the derived curve) at 1e-12 on the inference scale | each derived estimate has `rule_widened=True` and abs(score)/se > 1e-4 | dropping the inheritance in `smooth_contrast`: the contrast test fails; a `make_estimate` call without `rule_widened`: mypy fails |
| A | `rule_coverage_floor(0.1316, 0.05)` = 0.9325 at 1e-4 and `(0, 0.05)` = 0.95; `score_check` reports it for an arm mean under `scaled_var` whose rule was met, NaN for a contrast and for a walk stopped at `max_iter`; the summary note prints the residual and no coverage number (`tests/unit/test_stopping_rule_report.py` rewritten) | the floor differs from the old formula at the same c (0.9480) by > 1e-3 | the old formula: the exact test fails; a floor printed for a contrast: the NaN test fails |
| A | `sample_size` units (OQ7): with the outcome scaled by 1e-4, `rule_thresholds` returns 1/n_u and the widened half-width equals z se + abs(score) at 1e-12 although abs(score)/se > 1 | abs(score)/se > 1 on the fixed sample | a threshold in standardized units: the arithmetic test fails |
| A | each band component widened by its abs(score) at 1e-12 | a band under a rule is wider than the unwidened band | no band widening fails |
| A | support: `T52.scaled_var.one_step.binary` matches a one-step binary in-sample fit; `G55.scaled_var.survival` a hazard one-step fit; a DRTMLE fit, a `step_bound` fit and an `iterate="best"` fit under the rule are experimental and name the option | the row id differs from `T01` | `point_key` without `stopping`: the row-id test fails; without `step_bound` under a rule: the `step_bound` fit matches `T52` and the test fails |
| B | `T53.*` match their fits; a DRTMLE `outcome_by_arm=True` fit is experimental and names the option | row id is `T53...`, not `T01` | key without `outcome_by_arm` fails the row-id test |
| C | `C12.greedy` matches a greedy patience fit; an `ordered` patience fit is experimental with the 1.2 text | on the `_option_patience_laws` greedy law and a fixed sample, `stopped_at` is set before the path end; on `LC3` with a fixed sample, the selected `ordered` candidate excludes W1 | a counter that never stops: the witness fails; a condition that fires on greedy fails the `C12` test |
| D | `T54.*` match; the existing exact witnesses (`-1/75`, `-0.0138815`) stay; on the weighted exact law the perturbation learner reproduces the remainder P_0[(1 - g_0/g_bar)(Q* - Q_0)] at the targeted Q* under the default logistic fluctuation, and P_0[(1 - g_0/g_bar) delta_n k] under `fluctuation="linear"` (where `point-treatment-tmle.md:996-1001` says the delta form is exact), both at 1e-10 | the perturbed remainder exceeds 1e-3 | fitting g on the full set makes the remainder 0 and fails the witness |
| E | `G56.*` match LTMLE and SDR trimmed fits with `LinearRegression` outcome learners; a trimmed fit with a gradient-boosting outcome learner matches no row; the weighted-quadrature limit of the trimmed wrong-Q fit equals P_0[(r_trim - r_0)(Q_0 - Q*_inf)] at 1e-8 | that limit exceeds 0.01 | the untrimmed wrong-Q fit's limit is 0 at 1e-8 (shows the term is the trim's); `G56` without `learners=`: the boosting fit matches and the test fails |
| F | `G57` matches a `markov_order=1` and a `markov_order=2` fit (the flag key); on the weighted quadrature law of `_option_markov_law`, order 1 returns the closed-form truth at 1e-8 | order 0 misses it by > 1e-3 | a window one node short fails the order-1 exactness |
| G | the two-horizon projection identity theta_tilde = theta_hat -/+ D^-/2 at 1e-15; the score identity D = P_n[H_1 dY] + P_n[(1 - H_1) dQ*] of 2.7, from the fit's node-1 clever covariates and targeted predictions, at 1e-8 (rev 2.2.2: 1e-12 with the residual term, residual at 1e-8) on a fixed `LG2` sample and on a fixed `LG` sample fitted with cell means; on the `LG` sample the second term is 0 at 1e-12, D >= 0 and nothing moves; on the `LG2` sample the never horizon-1 interval is centred at the moved level with the unprojected SE | on the `LG2` sample the second term is negative and larger than the first (D < 0), and the never horizon-1 move is at least 0.1 SE at `LogisticRegression` tol 1e-10 and 1e-13, the two agreeing to 1e-6 relative | dropping the second term, or replacing H_1 by the follower indicator, fails the identity on `LG2`; an interval centred at the unprojected level fails the centring test; the existing M10 and M13 (`tests/unit/test_isotonic_projection.py`) stay |

Each study adds `tests/unit/test_<study>_design.py`: the exact truths, the declared constants,
the pass probabilities and powers of section 5, the exact-law limit of every positive and every
control at the declared learners, and the pilot readings that fix declared parameters.
`tests/unit/test_option_support.py` is rewritten by each of Parts A-D as it deletes its condition.

## 5. Studies

### 5.0 Shared rules

- Policy: every study is `publication_policy="reporting"` (precedent `survival-node-bounds`).
  A passing positive cell licenses its row; a red positive cell becomes a shortfall of that row
  with the measured number, so the label reads experimental and nothing is hidden.
- Declared red-cell reading (all studies, in each declaration commit), per `guide/studies.md`
  "Red cells": a calibration row is a finite-sample red only when the 99% interval of its SE
  ratio contains 1, its coverage is consistent with 0.95 and the diagnosis finds no defect; it
  then gets an owner row. A red bias positive or a control that fails to fail is a defect suspect
  (or a design bug, fixed and re-declared). No other reading. The N positives of 5.1 and 5.2 are
  declared as coverage-floor readings (lower limit at least 0.90), because the widened interval
  is conservative by construction; that is their declared gate, not a reading of a red row.
- Every coverage limit and every share limit is the registry's two-sided 99% Clopper-Pearson
  interval (`Margins.confidence_level`, `repeated_sizing._first_passing_count`), so a lower limit
  is at the 0.5% tail.
- Sizing: calibration R is the smallest multiple of 400 whose family-wise pass probability under
  perfect calibration is at least 0.95, using the product of single-cell probabilities from
  `repeated_sizing.calibration_pass` as the floor (single cell: 0.934 at 2,000, 0.977 at 2,400,
  0.992 at 2,800, 0.998 at 3,200). The design test then applies the arm-pooled predictive rule to
  the pilot and may raise R, never lower it. Bias cells: R = 1,600 gives pass probability 0.9997
  at a true bias of 0.10 SD and 0.923 at 0.15 SD (`bias_equivalent_probability`); if a pilot
  bias exceeds 0.12 SD the design test raises R. Controls: the exact-law limit of each control
  is at least 0.45 SD, which gives discrimination power above 0.9999 at R = 1,600; a control whose
  limit is not exact (LC3) is sized as 5.5 says.
- Pre-read (rev 2.1): before declaration the design test reads every gated calibration cell's
  coverage and SE ratio on at least 2,000 pilot draws at the declared n and learners. A cell that
  reads coverage below 0.937 (where the band gate passes with probability below about one half at
  the declared R) is diagnosed first: a defect in the option's path is fixed; a finite-sample
  effect of the law (weights, skew) changes the law only when the option-free fit on the same
  draws shows the same shortfall, or a larger-n pilot clears it (review 2.1 minor 1). The
  discarded law and its reading are recorded in the declaration and on the method-evidence page.
  Raising R is not a remedy, and a cell is never declared knowing it will read red.
- Part C late-confounder whole-path bias (review 2.1 minor 2): the 0.10-0.13 SD figure comes from
  two single fits at n = 400,000 and is not a limit. Before declaration the design test computes
  the limit properly, sets `g_bounds` explicitly on the late-confounder law, and raises R if the
  bias exceeds 0.12 SD.
- Rule cells: every cell under a declared rule records the share of fits that met the rule within
  `max_iter` and the residual distribution, as reported rows.
- Seeds: each study its own `SEED` and named `stream_seed` per cell. Laws borrowed from a sibling
  study use the law, never its datasets.
- Fits: `n_folds`/`cross_fit` as the cell says, `max_iter=100` (200 for one-step walks),
  `tol=1e-10`, explicit learners, `simultaneous=False` except where a band is read.
- Budget: CPU-hours from the timings on this 4-vCPU cloud machine (`pilots/timing.py` and the
  rev 2 pilots: point TMLE 0.02-0.03 s per fit; two-node LTMLE and SDR 0.05-0.1 s; four-node LTMLE
  0.12 s; five-visit hazard one-step 1.1 s; C-TMLE greedy 1.2 s, ordered 0.26-0.44 s, lasso
  0.88 s, learners 0.55 s), times the fits per replication, times 2 for the harness, rounded up.
  Wall time is for the 16-core local queue with `--jobs 16`.

### 5.1 Part A, `option-stopping-point` (n = 2,000)

Laws.

- `L1` = the `canonical-tmle` binary and continuous laws (`tests/studies/canonical_tmle.py`
  `scenario_dgp`), with that study's learners. Exact truths from `truth_for`.
- `L2`, contrast residual (reported only): W1, W2 iid N(0, 1); A ~ Bernoulli(expit(0.4 W1 -
  0.3 W2)); Y = 4 W1 + 0.5 W2 + 0.1 A + N(0, 1). Truth EY1 = 0.1, ATE = 0.1. Learners:
  `LinearRegression` and an unpenalized logistic regression.
- `LN`, necessity: W1, W2 iid N(0, 1), V = W1^2 - 1; A ~ Bernoulli(clip(expit(0.2 + 0.5 W1 -
  0.3 W2 + 0.5 V), 0.03, 0.97)); Y = W1 + 0.5 W2 + V + 0.1 A + 3 N(0, 1). Truth EY1 = 0.1
  exactly (E V = 0). Covariates (W1, W2, V). Outcome learner: `LinearRegression` on (A, W1, W2),
  which omits the confounding term V, so the initial score is O(1) with a fixed sign. Treatment
  learner: unpenalized logistic regression on (W1, W2, V), correct. The noise SD of 3 makes the
  curve's variance mostly outcome noise, so the plug-in SE is near-calibrated with the wrong
  outcome regression (pilot SD of the error 1.015 SE).

The threshold scale K of the N cell is applied by a study-local context manager that multiplies
`cleverly.fluctuation._score.rule_thresholds` by K for one fit (its only caller is
`_score.py:452`). The design test checks that the patch reaches the fit (mean b near K c_n on
`LN`).

Cells (each rule fit on `L1` also reports the relative fit on the same draw as a paired
reference).

| family | cells | role |
| --- | --- | --- |
| `interval_calibration` (K), widened interval | rule {sv, ss} x targeting {iterative, one_step} on L1-binary (ATE) and on L1-continuous (ATE): 8 cells | gated positives, one per `T52` row, each with the derived `shrunken_se_control` and `noise_control`. Standard reading |
| `residual_witness` (W) | the two `scaled_var` one-step cells | gated: the lower limit of the share of draws with abs(score)/se >= 0.01 is at least 0.5 (pilot 0.88 on comparable laws; the design test reads it on 200 `L1` pilot fits first and declares the cell reported instead if that share is below 0.7) |
| `residual_witness`, reported | the two `sample_size` one-step cells and the four iterative cells | reported (expected 0.002-0.004 SE and below 5e-5 SE) |
| `residual_necessity` (N) | `LN`, one-step `scaled_var`, threshold x 8, EY1; two readings on the same fits | control: the plain interval's coverage upper limit is below 0.92 (pilot 0.8425 at R = 400, predicted 0.832 from b = 0.99). Positive: the widened interval's coverage lower limit is at least 0.90 (pilot 0.965). Paired references on the same draws, reported: K = 1 (pilot plain 0.940, widened 0.945, mean b 0.055) and the relative fit |
| `step_bound` | L1-binary, `sample_size` + `step_bound=0.05` (the `tmle3` pairing), ATE | reported calibration; the fit is keyed apart (finding 4) and reads experimental |
| reported | plain-interval coverage of every K cell; L2 one-step EY1 and ATE under each rule (plain and widened coverage, residual distribution); rule-met share of every rule cell | diagnostic |

K = 8 is fixed by the pilot: K = 1, 4, 6, 8 gave plain coverage 0.940, 0.9275, 0.895, 0.8425
(`rev2-results.txt`), and the design test recomputes the predicted coverage from the exact-law
limit of the initial bias and c_n.

Sizes: 8 gated calibration cells, R = 3,200, family pass probability 0.9975^8 = 0.980; each cell
0.998. Witness pass probability at a true share of 0.7: 1.0 to six places. N control: probability that
the plain upper limit lies below 0.92 at a true coverage of 0.86 is 1.0 to six places at
R = 3,200; N positive: floor pass probability at a true coverage of 0.95 is 1.0. Derived controls:
`calibration_control_probability` at ratio 0.7 is 1.0.

Fits per replication about 19 at 0.03 s: 0.6 s x 3,200 = 0.5 CPU-h; **budget 2 CPU-h**, about
10 minutes on the queue.

### 5.2 Part A, `option-stopping-ltmle` (n = 2,000)

Laws: `L3` = the `canonical-ltmle` law (`make_longitudinal(censoring=True)`, two nodes, exact
truth) with that study's learners unchanged (`QuasiBinomialGLM` outcome and pseudo-outcome,
`KnownLongitudinalMechanism` treatment and censoring, `canonical_ltmle.py:242-263`), its
registered calibrated configuration. `L4` = the `point-survival-curve` `survival` law (five
visits, hazard model, one-step), with that study's learners for the K cells and its
`mechanism_correct` configuration (`InterceptOnly` hazard, `CellProbabilities` treatment,
`CellMeans` censoring; `point_survival_hazard_properties.learners`) for the N cell. That
configuration reads SE ratio 0.974 and coverage 0.944 on `survival_t5` under the relative rule
(`tests/canonical/point_survival_curve/properties.csv`, `double_robustness`).

| family | cells | role |
| --- | --- | --- |
| K, widened | L3 `ate_regimen[always vs never]` under sv and ss; L4 `ate_regimen[arm1 vs arm0 @ t=5]` under sv and ss: 4 cells | gated, with derived controls; standard reading |
| W | L4 sv cell gated (share lower limit >= 0.5 at 0.01 SE; pilot 0.82-0.92 with the study's learners); L4 ss and L3 cells reported | |
| N | L4 `mechanism_correct`, one-step `scaled_var`, threshold x 8, `risk_regimen[arm1 @ t=5]`: plain upper limit below 0.92 (control; pilot 0.85 at R = 240, mean b 0.85); widened lower limit at least 0.90 (positive; pilot 0.975) | gated pair |
| reported | relative fits on the same draws; L4 N cell's contrast at t = 5 (pilot plain 0.76, widened 0.98); L4 `mechanism_correct` at K = 1 (pilot plain 0.95, widened 0.96); plain coverage of every K cell; rule-met share | diagnostic |

Pre-read of the L4 K cells (rev 2.1, 2,100 draws, the study's learners, `pilots/l4_preread.py`):
under `scaled_var` the t = 5 contrast's widened interval covers 0.949 (plain 0.946) with SE ratio
0.978, and under `sample_size` 0.946 (plain 0.945), SE ratio 0.978; the arm-1 risk reads 0.954 and
0.946 with SE ratio about 1.0. The rev 2 batch reading of 0.84 on 50 draws was noise. The share of
draws with abs(score)/se above 0.01 is 0.82 for the contrast under `scaled_var` (the gated W cell)
and 0.25 under `sample_size` (reported). The L3 K cells use `canonical-ltmle`'s registered
configuration and are pre-read in the design test like every other cell.

R = 2,800 (4 gated cells, 0.9922^4 = 0.969). N control at a true coverage of 0.87: probability of
an upper limit below 0.92 is 1.0 to six places. Fits per replication: 5 hazard fits (two K, N,
`mechanism_correct` K = 1, relative) at about 1.1-1.5 s plus 3 LTMLE fits at 0.05 s: about 7 s x
2,800 = 5.4 CPU-h; times 2 for the harness = 10.9; **budget 11 CPU-h**, about 45 minutes.

### 5.3 Part B, `option-outcome-by-arm` (n = 2,000)

Law `LB`: W1, W2 iid N(0, 1); A ~ Bernoulli(expit(0.4 W1 - 0.4 W2)); binary Y with
logit Q(1, W) = -0.2 + 0.9 W1 + 0.2 W2 and logit Q(0, W) = -0.5 + 0.1 W1 + 0.7 W2. A pooled
main-terms GLM is misspecified; one logistic GLM per arm is correct by construction. Truths by a
2-D Gauss-Hermite rule with at least 80 x 80 nodes (error below 1e-12, checked in the design test).
`LB-c`: the same with Y linear in arm-specific slopes plus N(0, 1) noise, truth closed form; the
bounded stacked cell declares `q_bounds` as `T02` does.

| family | cells | role |
| --- | --- | --- |
| K | by-arm GLM in sample (binary ATE, continuous ATE); by-arm GLM, stacked 5 folds (binary ATE, bounded ATE): 4 cells | gated positives with derived controls |
| `double_robustness` | by-arm intercept-only Q with a correct g (positive: bias inside 0.25 SD); by-arm intercept-only Q with intercept-only g (control: bias beyond the margin; exact limit = crude difference minus truth, >= 0.45 SD by construction) | gated |
| reported | pooled main-terms fit (`outcome_by_arm=False`) on the same draws: bias, SD, coverage, efficiency against by-arm | diagnostic |

R = 2,800 (4 cells, 0.969); bias positive 0.9997 at 0.10 SD; control power >= 0.9999. Fits per
replication about 8, 0.6 s: 0.5 CPU-h; **budget 2 CPU-h**.

### 5.4 Part D, `option-treatment-adjustment` (n = 2,000; ladder 1,000 / 4,000 / 16,000)

Laws. W1, W2, Z iid N(0, 1).

- `LDA` (restriction true): A ~ Bernoulli(expit(0.5 W1 - 0.5 W2));
  logit Q = -0.3 + 0.6 A + 0.7 W1 + 0.4 W2 + 0.8 Z. `treatment_adjustment=("W1", "W2")`.
- `LDB` (restriction false, Z an instrument): A ~ Bernoulli(expit(0.5 W1 - 0.5 W2 + Z));
  logit Q = -0.3 + 0.6 A + 0.7 W1 + 0.4 W2.

Truths by Gauss-Hermite quadrature (Z integrates out of LDB exactly). Point treatment, so the
logistic GLMs are correct by construction.

| family | cells | role |
| --- | --- | --- |
| K | LDA, correct logistic GLMs (g on W_g, Q on W), in sample and stacked, ATE: 2 cells | gated positives with derived controls |
| `double_robustness` | LDA intercept-only Q, correct g on W_g (positive); intercept-only Q and g (control) | gated |
| `instrument_slow_outcome` (LR) | LDB, Q = correct GLM on (A, W1, W2, Z) whose logit adds k n^(-1/4) (Z - E[Z \| W_g]) (a deterministic study-local wrapper), g on W_g. n = 1,000, 4,000, 16,000, R = 1,600 each. k is set so the exact-law limit bias is >= 0.45 SD at n = 16,000 | gated control: bias at 16,000 discriminated beyond 0.25 SD (power >= 0.9999); bias/SD reported at each n with the excluded-slope reading |
| LR reference | the same perturbed Q without `treatment_adjustment=` (g on the full set) | reported; expected bias near 0, which shows the term is the restriction's |
| `instrument_parametric` | LDB, unperturbed correct GLM Q on the full set, g on W_g | reported: SE ratio and coverage beside the exact asymptotic SE ratio from the stacked estimating equations (design test) |

R = 2,400 for K (2 cells, 0.954); LR 1,600 per n. Fits: K, DR and reported cells about 6 x 0.03 s
x 2,400 plus 6 x up to 0.1 s x 1,600: under 1 CPU-h; **budget 2 CPU-h**.

### 5.5 Part C, `option-patience` (n = 2,000)

Laws.

- `LC1` = the `canonical-ctmle-selector` binary law (three covariates) with that study's fit
  settings (`tests/studies/canonical_ctmle_selector.py:167-196`).
- `LC2` = the `canonical-ctmle-sequences` laws for `lasso` and `learners`.
- `LC3`, late confounder: W1, Z1, Z2, Z3 iid N(0, 1); A ~ Bernoulli(expit(0.8 (Z1 + Z2 + Z3) +
  0.6 W1)); Y ~ Bernoulli(expit(-0.3 + 0.5 A + W1)). Truth ATE = E[expit(0.2 + W1) -
  expit(-0.3 + W1)] = 0.102948 by an 80-node Gauss-Hermite rule. Outcome learner: unpenalized
  logistic regression on (A, Z1, Z2, Z3), which omits W1; treatment learner unpenalized logistic
  regression; `selection_folds=5`, `selection_inner_folds=2`, `penalty=False`. `ordered` uses
  `ordering=["Z1", "Z2", "Z3", "W1"]`, `patience=2`.

| family | cells | role |
| --- | --- | --- |
| `patience_bias` | `LC1` greedy with patience p* (the smallest p in {1, 2} whose pilot stop share is >= 0.5) | gated positive: bias inside 0.25 SD |
| `patience_witness` | the same | gated: share of draws stopped before the path end has lower limit >= 0.3 |
| `ordered_late_confounder` | `LC3` ordered, patience 2 | gated control: bias beyond the margin (sizing below) |
| `late_confounder_stop` | the same fits | gated witness: share of fits whose selection excludes W1 has lower limit >= 0.3 (pilot 0.74). The bias on those draws is reported (pilot 0.114, 3.9 SD) |
| `ordered_whole_path` | `LC3` ordered, `patience=None`, same draws | gated positive: bias inside 0.25 SD (pilot 0.001 SD; limit about 0.10-0.13 SD from the n = 400,000 fit with the full propensity, where the bias pass probability at R = 1,600 is still 0.9997 at 0.10 SD; W1 selected in 99.5%; SD 0.0305 against 0.0291 when W1 is selected, so the instruments do not break positivity) |
| `greedy_late_confounder` | `LC3` greedy, patience 2, paired with greedy `patience=None` on the same draws | gated paired positive: the mean paired difference, in SDs of the whole-path cell, has its 99% interval inside [-0.25, 0.25] (pilot 0.012; identical on 99.25% of draws). The greedy whole-path bias is reported and quoted in the limit of `C01.greedy` and `C12.greedy` (pilot 0.42 SD, diagnosed in 2.3) |
| reported | `LC1` ordered and discrete with patience, `LC2` lasso and learners with patience, each with its whole-path fit: bias, stop share, paired displacement; plug-in diagnostic coverage of every cell | diagnostic |

Sizing the LC3 control (finding 6). Its limit is not an exact-law number, because the stop share
comes from the CV noise. The design test takes the pilot's stop share at its 99% lower limit
(0.684 at R = 400) and the conditional bias b = 3.9 SD, and computes the mixture limit
p b / sqrt(1 + b^2 p (1 - p)) = 1.29 SD, which must be at least 0.45 (the cap sqrt(p/(1 - p)) at
p = 0.684 is 1.47). At 1.29 SD the discrimination power at R = 1,600 is 1.0 to six places. The
stop-share witness and the whole-path positive make the reading two-sided: if the control fails
to fail, the witness says whether the stop share or the conditional bias moved. The conditional
bias is also a pilot estimate, so the design test states its 99% interval and takes its lower
limit too. The limit is not sensitive to it: at p = 0.684 it is 1.20 SD at b = 3.0, 1.00 SD at
b = 2.0 and 0.62 SD at b = 1.0, all above 0.45.

Red cells (rev 2.2.2): 5.0's reading applies to every gated cell, and a red stop-share witness
(`patience_witness`, `late_confounder_stop`) is read like a red bias positive, a defect or design
suspect, through `gating_findings` in the design test. With the law, the learners and the CV
fixed and pass probabilities near 1, a red witness means something changed. The run read every
gated cell green.

R = 1,600 (bias cells; primaries >= 1,000). Fits per replication: LC1 2 greedy (2.4 s), LC3 2
ordered and 2 greedy (3 s), reported LC1 and LC2 cells 8 at about 0.7 s (5.6 s): about 11 s x
1,600 = 4.9 CPU-h; times 2 = 9.8; **budget 10 CPU-h**, about 40 minutes.

### 5.6 Part E, `option-ratio-trim` (n = 2,000)

Law `LE` (weak support, linear-probability outcome side): W ~ Uniform(0, 1); two nodes;
A1 ~ Bernoulli(expit(-3 + 4 W)); retention C1 ~ Bernoulli(expit(2.5 + 0.5 W));
L2 ~ Bernoulli(0.2 + 0.3 W + 0.2 A1); A2 ~ Bernoulli(expit(-2.5 + 3 W + 0.5 L2 + 0.5 A1));
retention C2 ~ Bernoulli(expit(2.5 + 0.5 W)); Y ~ Bernoulli(0.05 + 0.6 W + 0.15 L2 + 0.05 A1 +
0.1 A2). Regimen always-treat. Under it Q2 = 0.2 + 0.6 W + 0.15 L2 and Q1 = 0.26 + 0.645 W, so
both iterated regressions are linear and the truth is 0.5825 in closed form. Low-W units have
g1 g2 between about 0.005 and 0.009. `g_bounds=(1e-8, 1.0)` as `canonical-ltmle` declares (the default lower bound
0.01 binds on this law and moved the untrimmed estimate by 0.1 SD in the first pilot).

Learners: correct Q is `LinearRegression` as outcome and pseudo-outcome learner (every iterated
regression is in its class); treatment and censoring are unpenalized logistic regressions
(correct). The wrong Q is a W-blind linear regression (it drops W, so node 1 is intercept-only),
whose error is largest at low W, where the trim bites. Declared trim `ratio_trim=0.95` for the
gated cells; 0.99 reported.

| family | cells | role |
| --- | --- | --- |
| `trim_point` | LTMLE and SDR, trimmed at 0.95, correct Q and g, in sample and cross-fitted (5 folds): 4 cells | gated positives: bias inside 0.25 SD (pilot in sample 0.09 SD LTMLE, 0.085 SD SDR) |
| `trim_necessity` | LTMLE and SDR in sample, trimmed, wrong Q, correct g (control: bias beyond the margin; pilot 1.91 SD and 2.43 SD), paired with the untrimmed wrong-Q fit (positive: bias inside 0.25 SD, double robustness; pilot 0.035 SD and -0.013 SD) | gated pairs |
| reported | trimmed share per draw (it binds by construction); `ratio_trim=0.99` fits (pilot controls 0.43 and 0.51 SD, so 0.99 alone would leave the control under-powered); untrimmed correct fits (bias and SE ratio, pilot 0.90-0.93) and RMSE against trimmed; the plug-in diagnostic SE ratio of every trimmed cell (pilot 0.54 at 0.95) | diagnostic |

The design test computes every positive's and control's exact-law limit by weighted fits on a
quadrature law (a 40-node Gauss-Legendre rule in W times the enumeration of (A1, C1, L2, A2, C2,
Y)), with the population quantile for the trim. The positives' limits are 0 for the correct Q by
construction; the test shows it at 1e-8.

R = 1,600; four bias positives 0.9997^4 at 0.10 SD (the design test raises R if a pilot positive
reads above 0.12 SD); controls >= 0.9999. Fits per replication about 12, cross-fitted ones 5x:
about 2 s x 1,600 = 0.9 CPU-h; **budget 2 CPU-h**.

### 5.7 Part F, `option-markov-order` (n = 2,000)

Law `LF1` (Markov order 1, linear-probability outcome side): W ~ Uniform(0, 1); four nodes
t = 1..4 with binary L_t, A_t and retention C_t; L_0 = A_0 = 0.
L_t ~ Bernoulli(0.15 + 0.3 W + 0.3 L_{t-1} - 0.1 A_{t-1});
A_t ~ Bernoulli(expit(-1.0 + 0.4 W - 0.5 L_t + 2.0 A_{t-1} + 1.5 L_{t-1}));
C_t retention expit(2.8 + 0.3 W - 0.4 L_t);
Y ~ Bernoulli(0.15 + 0.15 W + 0.15 L_4 + 0.35 L_3 - 0.05 A_4 - 0.05 A_3).
Under a static regimen each iterated regression is linear in (W, L_{t-1}, L_t), so `LinearRegression`
on the order-1 window contains it; the mechanisms are logistic in the order-1 window and fitted
by logistic regression. Truths in closed form (everything is linear in W, so the g-formula at
W = 0.5): EY(always) = 0.268365, ATE(always vs never) = -0.16635. `LF2` (one-sided violation):
the same, with A_t ~ Bernoulli(expit(-1.0 + 0.4 W - 0.5 L_t + 2.0 A_{t-1})), so the mechanisms
read only the order-0 window while Y still reads L_3. `g_bounds=(1e-8, 1.0)`.

Why the treatment persistence is strong (rev 2.1). The rev 2 law had A_t persistence 0.3 and
intercept -0.6, which made the cumulative ratio on both static paths heavy-tailed. On 2,200 pilot
draws its `markov_order=1` EY(always) cell covered 0.919 with SE ratio 0.94, a skewed studentized
statistic (skew -0.32, lower tail 0.056) and an SE correlated with the error (0.64). The diagnosis
found no defect in the `markov_order` path: the full-history fit on the same draws read the same
(coverage 0.919, SE ratio 0.93), and at n = 8,000 both read 0.953 with SE ratio 1.02 (300 draws).
So it was a finite-sample effect of the weights, and the law changed instead of the cell. With
persistence 2.0 a unit tends to stay on either static path, so both paths' ratios are milder; the
truths do not depend on the mechanisms and are unchanged. `pilots/markov_order_pilot.py` runs
both versions (`LF1`/`LF2` there are the rev 2 law, `LF1b`/`LF2b` the declared one).

| family | cells | role |
| --- | --- | --- |
| K | `LF1`, `markov_order=1` on EY(always) and ATE(always vs never); `markov_order=2` on the ATE: 3 cells | gated positives with derived controls (pilot over 2,100 draws: coverage 0.956 EY and 0.948 ATE at order 1, 0.947 ATE at order 2; SE ratios 1.007, 0.993, 0.990; bias at most 0.03 SD) |
| `order_necessity` | `LF1`, `markov_order=0` (both sides violated), ATE | gated control: bias beyond the margin (pilot 1.36 SD; EY 0.46 SD reported) |
| `order_double_robustness` | `LF2`, `markov_order=0`: the outcome window is wrong, the mechanisms right | gated positive: bias inside 0.25 SD (pilot 0.008 SD ATE, 0.03 SD EY, R = 400) |
| reported | `LF1` with full history (`markov_order=None`): efficiency against the windowed fit; `LF2` SE ratios (pilot 0.93 ATE, 0.97 EY, not gated: a bias cell) | diagnostic |

The design test computes the exact-law limits of the K positives (0), the control and the DR
positive by weighted fits on a quadrature law (Gauss-Legendre in W times the enumeration of the
discrete path).

R = 2,800 (3 cells, 0.977). The design test re-reads the K cells' coverage on at least 2,000 fresh
pilot draws before declaration and stops the declaration if any reads below 0.937. Fits per
replication 6 at about 0.12 s: 0.6 CPU-h; **budget 1.5 CPU-h**.

### 5.8 Part G, `isotonic-binding` (n = 2,000)

Law `LG2` (rev 2.2; `LG` is dropped, 2.7). W ~ N(0, 1); A_1 ~ Bern(expit(1.5 W));
C_1 ~ Bern(expit(2.5 - 0.5 W)) with C = 1 observed; Y_1 ~ Bern(expit(-1.5 + 1.6 W - 0.5 A_1));
L_2 ~ Bern(expit(-0.3 + 0.6 W + 0.4 A_1)); A_2 ~ Bern(expit(1.5 W + 0.8 L_2 + 0.5 A_1));
C_2 ~ Bern(expit(2.0 - 0.5 W + 0.5 L_2)); Y_2 ~ Bern(0.01 expit(-0.5 + 1.2 W^2 - 0.4 A_2)); later
columns are missing after censoring or an event. Truths by 120-node Gauss-Hermite quadrature,
with p_1(W, a) = expit(-1.5 + 1.6 W - 0.5 a): theta_1(a) = E[p_1(W, a)] and
theta_2(a) = theta_1(a) + E[(1 - p_1(W, a)) 0.01 expit(-0.5 + 1.2 W^2 - 0.4 a)]; never (0.26074,
0.26493), always (0.19717, 0.20106), strictly increasing. Fitted with
`LTMLE({"never": 0, "always": 1}, reference="never")`, `survival_model="iterated_mean"`,
`isotonic=True`, in sample, `simultaneous=False`, `g_bounds=(1e-8, 1.0)`, the outcome, treatment
and censoring learners the pinned logistic class of 3.8 and a `LinearRegression` pseudo learner.
The fit lands on `G31.isotonic` (checked on a pilot fit, label `supported`).

| family | cells | role |
| --- | --- | --- |
| `interval_calibration` | `projected_t1`: never regimen, horizon 1, the interval at the projected level, coverage and SE ratio (empirical SD of the projected level over mean reported SE) | gated positive, the 5.0 calibration bands. Pre-read on 2,400 draws: coverage 0.9417 (99% 0.928-0.953), SE ratio 0.968 (99% 0.934-1.006) |
| `binding_witness` | never horizon-1 level moved by more than 1e-6 SE | gated: share lower limit >= 0.25 (pilot 0.350, 99% 0.325-0.376) |
| `material_move` | never horizon-1 level moved by at least 0.1 SE | gated: share lower limit >= 0.10 (pilot 0.182, 99% 0.162-0.203) |
| reported | the unprojected never horizon-1 interval on the same draws and the share where the two disagree (pilot 0.9421; 0.46%); both intervals' coverage on moved draws; the move distribution (pilot mean 0.135 SE on moved draws, max 0.648); never horizon 2 projected and unprojected (pilot 0.9458 and 0.9419 on the 0.961 of draws with an SE); the always regimen (pilot binding 0.109, max move 0.091 SE; horizon 2 has an SE on 0.822 of draws, SE ratio 0.782 there); per level, the share of draws that withhold `std_error` (no follower event at node 2) | diagnostic. Horizon-2 coverage is read only on draws with an SE, which is a selection, so it is never gated |

Tolerance rule (gate nothing that moves with the solver). The design test refits 300 pilot
draws at `LogisticRegression` tol 1e-10 and asserts, per draw and level: the same
`binding_witness` and `material_move` indicators as at 1e-13, moves equal to 1e-4 relative, no
move inside (1e-9, 1e-5) SE at either tolerance, and every logistic fit converged before
`max_iter` (pilot: identical shares, largest relative difference 1.5e-7, smallest move 4.8e-4
SE). Rev 2.2.2: the 300 refits are committed as a table that the design test reads, and the
fast tier refits three of its draws (1, 0, 9). If any assertion fails, the study is not declared and Part G takes the fallback of 2.7.

Red cells: a red `projected_t1` follows 5.0's red-cell reading and otherwise becomes a shortfall
of `G31.isotonic` (label experimental) with the measured number. A red witness becomes a shortfall
and the limitation states the measured share (rev 2.2.2: the design test checks the shortfall
sentence; only the calibration cells go through `gating_findings`). No re-run on a new law, more replicates or another
threshold.

R = 2,400 (one gated calibration cell: pass probability 0.977 under perfect calibration, 5.0);
the design test applies the arm-pooled predictive rule to the pre-read, which may raise R given
the 0.968 SE ratio. By the normal approximation to the Clopper-Pearson limit, the witnesses pass
with probability above 0.9999 at the pilot's lower 99% limits (0.325 and 0.162), 0.998 at a true
binding share of 0.30 and 0.9997 at a true material share of 0.14; the design test computes them
exactly. Fits per replication 1 at about 0.07 s (800 pilot fits took 55 s on one core): **budget
0.5 CPU-h** with the tolerance refits.

### 5.9 Budget total

| study | R | budget (CPU-h) | queue wall at 16 jobs |
| --- | ---: | ---: | ---: |
| `option-stopping-point` | 3,200 | 2 | 10 min |
| `option-stopping-ltmle` | 2,800 | 11 | 45 min |
| `option-outcome-by-arm` | 2,800 | 2 | 10 min |
| `option-treatment-adjustment` | 2,400 / 1,600 | 2 | 10 min |
| `option-patience` | 1,600 | 10 | 40 min |
| `option-ratio-trim` | 1,600 | 2 | 10 min |
| `option-markov-order` | 2,800 | 1.5 | 10 min |
| `isotonic-binding` | 1,600 | 0.5 | 5 min |
| pilots and smokes | | 4 | |
| **total** | | **35** | about 2.5 h of queue time |

No R phase.

## 6. Docs

Each part edits its own sections; the shared pages get per-part rows or paragraphs.

| page | part | change |
| --- | --- | --- |
| `docs/technical-reference/scope-and-refusals.md:333-350` | A-F | option table: each studied option moves from "runs as experimental" to its row and the configurations that stay experimental; the `_x33_options` paragraph rewritten by E and F; C adds the pre-ordered patience text |
| `docs/technical-reference/evidence.md:416-440` | A-D | "have no registered study" becomes a per-option sentence naming the study; each option's table row (`:427-434`) gains its registered study; A rewrites the `stopping=` report row (`:428`) for the residual line and the coverage floor |
| `docs/technical-reference/index.md:57` | all | the options row's evidence column names the eight studies |
| `docs/technical-reference/method-evidence/validation-grid.md` | all | the grid rows for the eight studies (the grid is this file) |
| `docs/technical-reference/method-evidence/` | all | one new page per study (eight), with generated blocks, measured-values tables and limitations |
| `docs/technical-reference/point-treatment-tmle.md:617+` (stopping), `:892+` (per-arm), `:934-1060` (treatment-mechanism covariates) | A, B, D | A: the expansion, the missing guarantee, the widened interval for base and derived estimates, the coverage floor in `score_check`, and that the Newton cells measure a walk that lands inside the threshold; B, D: evidence paragraphs; D: the tangent-space sentence and the testable restriction |
| `docs/technical-reference/inference.md:141-144` | A | a declared rule widens the interval by the residual, for derived estimates too |
| `docs/technical-reference/dr-tmle/targeting.md:158-190` | A | DRTMLE under a rule: the interval widens; the fit stays experimental through the key |
| `docs/technical-reference/conditional-effects.md:532` | B | `outcome_by_arm=True` on projections: the condition moves into the key, label unchanged |
| `docs/technical-reference/collaborative-tmle.md:161-200` (patience) | C | the greedy row as a heuristic with its measured cells; the pre-ordered verdict with the LC3 numbers |
| `docs/technical-reference/method-evidence/selector-based-point-treatment-c-tmle.md` | C | a limitation row for `C01.greedy`: the LC3 greedy bias when both selected nuisances are wrong (0.42 SD), with the diagnosis of 2.3 |
| `docs/technical-reference/longitudinal-tmle.md:1359-1393`, `:1672-1722`, `:1724+` | E, F, G | G: the claim table gains the binding study's cells (`projected_t1`, the two witnesses) and the 2.7 score identity as the reason a projection binds: never on saturated node regressions, and on non-saturated ones when the horizons' node-1 fits differ and the increment is small; E: the point row, its learner restriction and limit; F: the row, the restriction and the tangent-space sentence |
| `docs/technical-reference/method-evidence/point-survival-curve.md:210-221`, `:281` | G | the paragraph at `:217-220` is rewritten from the 2.7 identity: cell-mean (saturated) node regressions never bind, whatever the event count, and a projection binds when the two horizons' node-1 fits differ and the increment is small against that gap's noise. The Phi(-sqrt(m)) sentence and "there Theorem 2 does not apply" go. The limitation row (`:281`) becomes the 3.8 limit with the measured numbers, pointing to the isotonic-binding page |
| `tests/studies/point_survival_curve_properties.py:40-48` (docstring) | G | the same correction as `point-survival-curve.md`; the 0.136 share at 1.3 expected events is dropped (its learner tolerance is unrecorded). Docstring only, so no result moves; Python module hashes are not gated |
| `docs/technical-reference/method-evidence/learned-regimen-ltmle.md:107`, `:218` | A | "a stopping rule ... experimental" stays true; the reason becomes the key, as in the `G47` limit (`_support_rows.py:4978-4980`) |
| `docs/architecture-invariants.md:57-58` | A | the option-defaults list: `stopping`, `step_bound` and `iterate` under a rule are keyed; the widening applies only when `stopping != "relative"`, so the default branch is unchanged |
| `docs/architecture-invariants.md:664-676`, `:786-794` | E, F, G | trim and Markov paragraphs gain the row and its limit; G: the "Reconsider when" line cites the study and states that its moves come from a learner-class gap between horizons |
| `docs/development/example-notebooks.md:364` | A-D | the four point options' status: name each row, and the configurations that stay experimental |
| `docs/user-guide/methods-learners.md:479-486`, `longitudinal.md:911-940`, `survival.md:303-340`, `conditional-effects.md:36` | per option | the plain-language status of each option (lead with what the fit prints) |
| `docs/roadmap.md:1496-1516`, `:53`, `:134` | each | each part strikes its row of the X76 table; the last part removes X76, its fixes-table row and the tier-table mention, and adds it to `docs/roadmap-delivered.md` |
| `docs/technical-reference/method-evidence/red-cells.md`, roadmap "Red-cell owners" | any | only for a red cell |
| `tests/prose-report.md` | each | `python -m tests.prose`, judge findings, `--update`, `accepted:` reasons |

## 7. Order of work, PRs and parallelism

| PR | content | depends on | queue item |
| --- | --- | --- | --- |
| 0 | plumbing (3.1) | rebase only: band-finite-sample PR 2 if it is open (both touch `_support_rows.py`); X91 part G (it adds longitudinal rows and estimator code while PR 0 changes `long_row`'s signature, `_x33_options` and the `longitudinal_key` options tuple) | none |
| A | stopping: the widening, the derived inheritance, the coverage floor, two studies | PR 0. Coordinate the `_wald_interval` edit with Fix-3 if its small-sample correction is in flight: the widening adds abs(score) to whatever half-width that correction sets | 2 items |
| D | treatment adjustment | PR 0 | 1 |
| B | outcome by arm | PR 0 | 1 |
| F | Markov order | PR 0 | 1 |
| E | ratio trim | PR 0 | 1 |
| C | patience | PR 0 | 1 |
| G | isotonic binding | PR 0; band-finite-sample PR 2 merged (it edits `point-survival-curve.md` and the rows beside `G31.isotonic`); X91 part G rebase | 1 |

Order by harm: A first (a misleading note and an interval without a level guarantee), then D
(the linear-remainder exposure), then B, F, E, C, G. Parts A-G are independent after PR 0: design
reviews can run in parallel, each study draws its own seeds and writes its own directory, and the
queue items can run in any order (one regeneration owns the 16 cores at a time; Python only).
Each PR edits only its own hook functions, its own study files, its own registry import and its
own doc sections, so PRs merged in this order rebase without conflict; the registry import list
and `descriptions.py` are the only shared hunks, both append-only. Part A's `make_estimate`
keyword touches 17 call sites across the package; it should land before any other PR that adds a
`make_estimate` call.

Other rows touching the same files: band-finite-sample PR 2 (default band flip: `_support_rows.py`
band cells, `point-survival-curve.md`); X91 part G (new `G` rows and longitudinal estimator code); Fix-3 (`inference/influence.py` interval code, if it ships a Wald
correction). None is a scientific dependency.

Per PR: the fast suite (`pytest -q -n auto --dist loadgroup`), `nox -s docs`, the prose procedure,
and the study's declared run committed before the PR opens. No existing registered study fits a
declared rule or these options, so no regeneration of another study is needed; Part A changes no
output of a `relative` fit (its test asserts `ci == plugin_interval` there).

## 8. Open questions

1. **Ship the residual-widened interval under a declared stopping rule? (Eric's call.)** Recommend
   yes; the reviewer agrees. It is the only option in 2.1 that keeps the stated level for arm
   means, contrasts and derived estimates under any dependence between the residual and the
   error. It costs 2|r_n| of width: about 0.09-0.15 SE on one-step `scaled_var` walks, nothing
   measurable on Newton walks or under `sample_size`. It departs from `tmle3`, whose interval is
   plain Wald; the parity fixtures compare `plugin_interval`, which stays plain. If Eric
   declines, Part A keeps the plain interval, prints the residual and, for arm means under
   `scaled_var` only, the a priori floor 2 Phi(z - c) - 1; the `T52`/`G55` rows license arm means
   only, with a limit; contrasts and derived estimates stay experimental.
2. **Pre-ordered `patience`: permanent experimental.** Recommendation kept; the reviewer agrees.
3. **Key `markov_order` as a declared flag, not its value.** Recommendation kept; the reviewer
   agrees (the study measures k = 1 and 2; the restriction text records k).
4. Closed: `roadmap=None` (1.2).
5. **License the trimmed point estimate.** Recommendation kept, with `learners=` (1.1).
6. **Configurations per option.** Recommendation kept (1.1), with step-bounded and best-iterate
   rule fits keyed apart.
7. Closed: the units cell becomes an exact unit test (4, row A).
8. **Row ids.** `T52`-`T54`, `C12`, `G55`-`G57` are free on main and every remote branch at
   review time; confirm with the X91 part G thread before PR 0.
