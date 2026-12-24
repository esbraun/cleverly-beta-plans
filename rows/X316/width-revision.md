# X316 width evidence for Waves B, C and D
Rev 1, 2026-12-24

Part of [plan rev 3](plan.md), answering [finding 3](independent-plan-review.md).
Static design at library main `2239d9229ed`, checked against X316 `4332c5dfc772`.
No pilot observations, permission to run, or new designs earned. Use [inventory](inventory.md)
for the exact levels, aliases, causes and owner calls, [width plan](width-plan.md) §§3–7
for the measurement and candidate algorithm and [sizing](sizing-revision.md) for the binding
wave budgets, search and validation. The historical G14 recount remains separate.

## How to read the register

Paths below use C = `src/cleverly`, L = C/longitudinal and S = `tests/studies`.
Read C/_design_width.py (`design_columns`, `_declared`, `_widest`, `StudiedDesign.answers`,
`open_regressions`), L/_node_widths.py (`read_by`, `WidthLog`, `_ratios`, `_plan_cells`),
L/estimator.py (`logging_widths`, `_FitWidths.ratios`) and C/_support_rows.py
(`DESIGN_WIDTH_LIMIT`, `CLUSTER_WIDTH_CAP`, `_measured_targets`).

* k is a requested target visit. For each k read each fitted visit t through k.
  Q means outcome, including earlier pseudo-outcome regressions, specific to the
  plan, cause and contributing horizon. H means hazard, shared across plans and
  horizons, including **both** fitted causes for either incidence. A pooled H has
  visit null. Keep every applicable level-specific ratio as well as the shared ones.
  A difference reads the union on its two contributors under its own target.
* P, R and Lvl mean effective plan_rows, risk_rows and level_rows respectively,
  using the actual fitting mask and Kish mass. Lvl takes the smallest applicable
  combination for that plan. For pooled layers aggregate weights by person
  (`persons` for the overall stacked regression). E means `events`, **four times**
  the effective rarer count, including fractional targets before bounding or the
  rarest present class for coded models. Count event mass at person level with
  the engine's weight scale. No E for Gaussian repeated responses.
* For clusters substitute effective plan_clusters, risk_clusters or level_clusters
  when shares differ. Equal shares require the corresponding *_equal_clusters
  **and** the row check. Use the live limit .20 only on equal-share cluster
  ratios, .02 elsewhere, including E on individuals. Keep the engine's tolerance.
  Never substitute n, the nominal cluster count or cases pooled over visits.
* Numbers are offered non-intercept columns for the specified owner fits. A slash
  between widths denotes overall / within level. The last column transcribes
  C/_studied_widths.py:94–210,267–393 on main. Unless indicated, entries are
  wald/wald. `t/k:d@u` is first regression visit / first contributing horizon,
  maximum columns and minimum units. A vector at one k starts at t=1 unless
  specified. Entries describe old row-wide eligibility only. **Every new target
  below starts with no exact answer**, even at a matching horizon. Inside-limit
  fits need none. Never infer a failure or success from the static counts alone.

## Wave B

| Row and new levels | Read on each draw | Old designs and gaps |
| --- | --- | --- |
| G14.continuous_time, both arms k=1–4 | Q 7 P,E. Resolve the grid to indices. | Q E 4/4:7@280 only. No earlier k. |
| G14.end_of_study, both means k=2 | Q 7 P,E at both nodes for the binary endpoint. | None, including at the endpoint. |
| G14.competing, both arms × both causes k=1 | Q 7 P,E for the requested cause. | Q E 2/2:2@60 and k=4 d=7 @ [339.17,210.74,111.16,36]. No k=1. |
| G30.competing, both arms × both causes k=1 | Iterative H 15/7 R,E/Lvl. | H E k=4 d=15 @ [268,236,196,160]. No k=1. |
| G31.competing, both arms × both causes k=1–4 | One-step H 15/7 R,E/Lvl. | H E k=4 d=15 @ [268,240,208,164]. No earlier k. |
| G16, arm0 k=1–4 and arm1 k=1–5 | Q 7 P,E with cluster rules, both 25×80 and 100×80. | wald_t/wald k=5 only, Q d=7 plan_clusters @ [22.68,21.69,20.38,19.28,17.87], plan_equal_clusters t=1 @24.46 and E t=5 @204. |
| G31.clustered, same levels and sizes | One-step H 5/4 R,E/Lvl with cluster rules. | wald_t/wald k=5 only, H risk_clusters d=5 @ [25,24.79,24.42,23.92,23.16], level_clusters d=4 @ [22.42,21.34,20.56,19.14,17.47]. |
| G31.clustered_per_horizon, same levels and sizes | Iterative H 5/4 R,E/Lvl with cluster rules. | wald_t/wald k=5 only, H risk_clusters d=5 @ [25,24.8,24.43,23.93,23.22], level_clusters d=4 @ [22.49,21.44,20.08,18.74,17.61]. |
| G11.nodes4, never and always k=1–4 | Q 3 P,E on W and current L. | No ordinary wald/wald at any k. Existing d=3 P,E designs are bootstrap/percentile, derived/wald and restricted mean or restricted mean difference kinds. |
| G31.isotonic, never k=2, always k=1, rule k=1–2 where fitted | Q P,E d=[1,3] on the discrete design, [1,2] on LG2. | Q 2/2:3@52 E and 2/2:3@42 P only. No k=1. |
| G45.mean_model, both arms k=1–2 | Q 2 P,E on W1,W2. Saturated binary-W alternative 3. | Q E 2/3:2@76.82 and 3/3:2@28. Neither reaches k=1–2. |
| G45.hazard_model, both arms k=1–2 | Pooled H 6/5 persons,E/Lvl. Preserve the actual pooled time range. | None. |
| G55.sample_size.survival, both arms k=1–5, and G55.scaled_var.survival, arm0 k=1–5 and arm1 k=1–4 | One-step L4 primary H 3 R,E on W1,W2,A. No product split for the plain logistic. | Neither row has designs. Preserve the scaled-variance arm1 k=5 declaration. |

Source checks for B:

* S/point_survival_common.py (`Scenario`, `CellMeans`), S/point_survival_properties.py
  (`learners`, `fit_label`), S/point_survival_hazard_properties.py (`AdditiveLogistic`,
  `learners`) and S/point_survival_curve_properties.py:280–332. Eight W cells give
  7 within each held arm, 15 overall in a binary-arm saturated hazard. The additive
  declaration adds two to each input count, triggering the conservative Lvl check.
  Keep the primary GLM variants distinct from these property fits.
* S/full_refit_bootstrap_properties.py:76–130, tests/discrete_law_longitudinal.py:616,
  S/_isotonic_binding_law.py:229–275 and L/sequential.py (`outcome_block_nodes`).
  The discrete projection uses W then W,L2. LG2 uses logistic and linear main terms.
  Keep both horizons on each projected curve. L/estimator.py `_project_fits` moves
  levels jointly but retains the individual influence curves. Audit the live
  contributor set against the raw inputs to the projection, including a binding
  example. Record both horizons' dependencies for a pooled block. Resolve any
  omitted dependency for new targets before credit. Keep separate evidence for
  the rule and always fit outputs even where their first prefixes coincide.
* S/canonical_survival_node_bounds.py:145–223, S/survival_node_bounds_law.py:1–62,
  S/_option_stopping_laws.py:341–380 and S/canonical_point_survival_hazard.py
  `primary_learners`. The pooled declaration adds two to four inputs and also
  to three within arm. Keep L4 stopping and widening variants separate. The
  intercept-only necessity control cannot supply the primary's evidence.

## Waves C and D

| Row and new levels | Read on each draw | Old designs and gaps |
| --- | --- | --- |
| G29.g3, none k=1–4 both causes, all relapse k=1 and death k=1–3 | NICE covariate R,E d=[1,3,5,7] and multinomial H R,E d=[3,5,7,9]. Both n. | H E 2/2:5@212, 2/4:5@204, 3/4:7@140, 4/4:9@88. No k=1, no covariate answer. At k=3 the earlier pair cannot cover d=7. |
| G37.bounded, natural and both tilts k=1–2 | IPSI Q P,Lvl d=5/2 then 107/17 as declared. | Q 3/3 only, Lvl 107@378, P 863@6871. Neither reaches k=1–2. |
| G38.continuous, never, always and rule k=1–2 | SDR Q P d=2 then 17. No policy split. | Q P 3/3:107@3434 only. Neither new visit covered. |

* S/parametric_gformula_laws.py:896–926 and L/gformula.py `fit_models`, `_log_width`.
  The prefix starts at W and adds L,A each visit. Count the observed class model
  once per fit, using the rows at the respective stage. The two static plans read
  no natural treatment score. No fitted censoring score or simulated sample size
  belongs in these denominators.
* S/ipsi_repeated_properties.py:315–348, S/sdr_repeated_properties.py:396–437,
  S/ltmle_repeated_properties.py:437ff and S/ltmle_repeated_law.py (path grid,
  CONTINUOUS). The owner lookup maps 1,2,3,5,8 inputs to 3,6,18,108,864 cells.
  Five inputs on the second tilted visit actually offer 3×3×2×4=72 cells
  (W,Y1,L2 and two arms), so the existing 107 is conservative there.
  Preserve it for that declaration. A separately implemented exact history
  declaration must distinguish the five-input third-visit within-arm call
  (108 cells) from the second-visit total (72). No silent reduction or change
  to historical evidence. The third visit is outside the new target prefixes.
* G50.in_sample (a0 k=1–2, a1 k=1) and G65.iterative.in_sample and
  G65.one_step.in_sample (never k=1–3, always and policy k=1–2) are point only.
  Record that disposition for every variant. The underlying pooled correct H
  has five W inputs plus A,time in S/survival_ctmle.py (`_outcome`, `fit`).
  The LH H has W,A at each node in S/_option_trim_hazard_law.py and
  S/_option_trim_law.py (`Logistic`). Retain any reported ratios for audit
  (persons or risk rows and E). No registry designs, interval test or allowance.
* Explicit split entries, no in-sample ratios or earned designs: B G12.nodes4,
  G32.competing and G32.survival_per_horizon, C G24.survival.cross_fitted,
  G24.competing, G34.competing, G61.cross_fitted, both G63 cross-fitted rows
  and the cross-fitted point counterparts above. D has **no in-sample target**:
  G51.estimated and G51.declared use ten folds, G68 five. Check actual outer
  splits, including companions. Inner selection folds alone give no exemption.
  This register releases no G51 hold.

## Required evidence and holds, all waves

1. Before each pilot reconcile an independent expanded roster against the live
   source and each call. Include primary and calibration, law, variant, size,
   nuisance arm, kind, interval, target, every expected fit and affected readers.
   Pin exact inputs and column counts for **each** added candidate and verify
   the widest offered design and within-arm width, regardless of fitted weights.
   Include all aliases and every newly requested reference difference in the
   inventory. Check both directions. Distinguish explicit constant paths from
   missing logs. An unread regression, unknown required width, missing ID or
   ambiguous join blocks credit pending repair.
2. Apply width plan §§5–6 to every new in-sample interval. Join exactly on row,
   statistic, canonical plan prefix, target visit, cause position, kind and
   interval, then role, unit, regression visit including null, contributing
   horizon, shared flag and modeled cause position. Preserve reader identity.
   Match intact column ceiling and unit floor pairs. Pin empty answer sets.
   No legacy fallback, earlier/later extrapolation, borrowing between levels
   and contrasts, or propagation to old targets. Regression-test old labels,
   old answers and old red records unchanged. Reconcile G11.nodes4 ordinary
   Wald in S/longitudinal_width_counts.py:110 only when qualifying evidence lands.
3. For each required positive separately, at least **R − floor(R/200)** of R
   requested draws must answer **every** ratio by the ordinary limit or an
   applicable exact design. A past-limit event ratio with E < 4d is unanswerable,
   including after flooring candidate minima. Equality satisfies the one-event
   floor alone. Charge the union of these misses and logged losses once per
   dependent draw. Keep all draws in statistical accounting. Use §5's stable
   tail selection, hundredth flooring, per-cell verification, pruning and final
   live rematch. Retain the full proposed evidence even when held. No red,
   held or solely diagnostic source may supply an indispensable allowance.
4. Report on pilots and certification by positive: requested count, inside-only
   and finally answered counts and shares, losses, below-floor counts, their
   union, unresolved ratios and dependence on each design. Show paired columns,
   minima and tails by role and unit. Repeat construction and rematching in
   each at-target and predictive sizing trial with the statistical and width
   vectors paired. Charge required width failures to the wave's all-gates
   budget, including failures from losing a design supplier. Preserve calibration
   obligations separately. Report width miss probability and joint pass with
   and without approved statistical shortfalls. For independent draws with
   mandatory miss probability p, the binomial CDF at floor(R/200) only bounds
   pass **above**. Check rare tails from history laws and pilot uncertainty,
   including constant paths, sparse causes and cluster imbalance. Extend or
   diagnose under the sizing rules before locking R.
5. A failed required share is a **width hold** under plan §5.5 even with green
   statistics. No shortfall exception waives it. Name the owner and affected
   levels, retain adverse evidence and withhold their declarations and designs.
   A passing share still leaves an individual unanswered wide interval experimental.
   Keep diagnostic learner readings separate from required design checks.
