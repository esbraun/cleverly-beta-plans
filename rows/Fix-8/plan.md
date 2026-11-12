# Fix-8 plan: registered studies of the shipped targeting and fitting options (X76)

Rev 1, 2026-11-12. Row: Fix-8 (TRACKER row 52), roadmap item X76
(`docs/roadmap.md:1496-1516` at cleverly-tmle `1136744`). Every `file:line` below is at `1136744`
unless it says otherwise. Pilot scripts cited here are in `rows/Fix-8/pilots/`.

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

Two findings change what ships, decided on merits below:

1. **(a) The Wald interval under a declared stopping rule is not asymptotically exact, and the
   coverage bound the summary prints is not a bound.** Part A ships a residual-widened interval
   (section 2.1). Open question 1 asks Eric to confirm, because it departs from `tmle3`.
2. **(c) `patience=` on a pre-ordered path can stop before a needed candidate with a probability
   that does not shrink with n.** Only the greedy path gets a row; the pre-ordered strategies keep
   a permanent experimental label with an explanation (section 2.3).

## 0. Sources read

| source | locator | what it gives | read by |
| --- | --- | --- | --- |
| cleverly-tmle code and docs at `1136744` | cited inline | every option's construction, current labels, the key and row machinery, the existing exact tests (`docs/technical-reference/evidence.md:416-440`) | this plan |
| van der Laan & Rubin (2006), *Int J Biostat* 2(1), DOI 10.2202/1557-4679.1043 | Section 4.2, article pp. 24-25 (expansion, remainder, Donsker and L2 conditions) | the expansion psi(Q*) - psi0 = (P_n - P_0)D* - P_n D* + R2 used in 2.1 | read first-hand per `docs/references.md:19-25`; not re-read here |
| Westling, van der Laan & Carone (2020), *EJS* 14(2), DOI 10.1214/20-EJS1740 | arXiv:1810.09022v2 Section 2.1, Theorem 1 (i), (iv), (v), Theorem 2, Corollary 1 | PAVA on a grid; band limits projected; pointwise intervals at a projected level valid only for a strictly increasing truth | read first-hand per `docs/references.md:1711-1716` and `docs/technical-reference/longitudinal-tmle.md:1359-1393`; not re-read here |
| Ju et al. (2019), *SMMR* 28(2):532-554, DOI 10.1177/0962280217729845 | author preprint arXiv:1703.02237: Algorithm 1, Sections 4.1-5.5, 7.4 | greedy and pre-ordered C-TMLE paths, CV selection | read first-hand per `docs/references.md:1103-1116`; it does not describe `patience` as far as that entry records |
| R `tmle3` at `ed72f8a` `check_convergence`; R `ctmle` `ctmleDiscrete` `patience` | as transcribed in `fluctuation/_score.py:403-423` and `estimators/ctmle.py:1785-1830` | the two stopping thresholds; the patience counter | implementation references already pinned in the repo |
| Pilots (this plan) | `rows/Fix-8/pilots/stopping_binary_pilot.py`, `stopping_contrast_pilot.py`, `timing.py`, `sizing.py` | residual sizes under each rule, fit timings on this machine, pass probabilities from `tests/studies/repeated_sizing.py` | this plan |

Readings for the local research thread (none blocks implementation; each blocks only the
sentence that would cite it):

- **R1.** van der Laan & Gruber (2016), "One-step targeted minimum loss-based estimation based on
  universal least favorable one-dimensional submodels", *Int J Biostat* 12(1):351-378, DOI
  10.1515/ijb-2015-0054. Listed but unread (`docs/references.md:372`). Need: the stopping rule
  sigma/(sqrt(n) log n) and what the paper claims about the residual (o_P(n^-1/2)?). Part A's
  docs cite it as the origin of `scaled_var` once read; the widening argument does not depend on it.
- **R2.** Any published analysis of early stopping (`patience`) on a C-TMLE candidate path:
  Ju et al. (2019) published version Sections 4-5 and the R `ctmle` vignette/manual for
  `ctmleDiscrete(patience=)`. Need: whether any source states a consistency property of the
  early-stopped selection. Part C's permanent-experimental text cites the finding either way.
- **R3.** Westling et al. (2020), published version: confirm the arXiv v2 locators of Theorem 2
  and Corollary 1, and whether the paper says anything about pointwise intervals at a projected
  level when the true increment is small relative to its standard error at finite n. Part G's
  page cites it.
- **R4 (optional, context only).** Petersen, Porter, Gruber, Wang & van der Laan (2012),
  "Diagnosing and responding to violations in the positivity assumption", *SMMR* 21(1):31-54,
  DOI 10.1177/0962280210386207: the bias-variance trade of weight truncation, for Part E's page.

## 1. Scope

### 1.1 What ships, per part

Row ids reserved for this row: `T52`, `T53`, `T54`, `C12`, `G55`, `G56`, `G57`. `G52`-`G54` are
left for X91 part G; confirm with that thread before PR 0 lands (open question 8).

| part | study (slug) | new or changed support rows | label after the study passes |
| --- | --- | --- | --- |
| 0 | none | plumbing: four point options and `stopping` enter the keys; `markov_order` becomes a declared flag | no label changes |
| A | `option-stopping-point`, `option-stopping-ltmle` | `T52.<rule>.<targeting>.<outcome>` (8 rows over the `T01` key: rule in {`scaled_var`, `sample_size`}, `targeting` in {`iterative`, `one_step`}, outcome in {binary, continuous}); `G55.<rule>.end_of_study` (`G01` key) and `G55.<rule>.survival` (`G31.survival` key, hazard one-step) | `supported`, kinds Wald (not band, not bootstrap), limit names the widened interval. Every other composition with a declared rule (DRTMLE, CTMLE, cross-fitted, weighted, clustered, strata, MSM, policies, bands, bootstrap) stays experimental through the key |
| B | `option-outcome-by-arm` | `T53.in_sample.<outcome>`, `T53.stacked.<outcome>` (`T01`/`T02` keys with `outcome_by_arm=True`) | `supported`, Wald and derived. DRTMLE/CTMLE/multi-arm/weighted with `outcome_by_arm=True` stay experimental |
| C | `option-patience` | `C12.greedy` (`C01.greedy` key with `patience` declared), kinds point | point `supported`; the interval stays withheld (`working_mechanism_plugin`, F18). Pre-ordered strategies with `patience` stay experimental permanently, with the text in 1.2 |
| D | `option-treatment-adjustment` | `T54.in_sample`, `T54.stacked` (`T01`/`T02` binary keys with `treatment_adjustment` declared), families P1, P2 | `supported` under the declared restriction, limit states the restriction and the measured failure when it is false. Continuous outcome, DRTMLE, CTMLE, AdaptiveIPTW with the option stay experimental |
| E | `option-ratio-trim` | `G56.ltmle.in_sample`, `G56.ltmle.cross_fitted`, `G56.sdr.in_sample`, `G56.sdr.cross_fitted` (`G01`, `G02`, `G23.in_sample`, `G23.cross_fitted` keys with `ratio_trim=True`), kinds point | point `supported` with a limit (consistent only when the outcome regressions are); the interval stays withheld (`trimmed_ratio_plugin`, F30) |
| F | `option-markov-order` | `G57` (LTMLE, end of study, four binary nodes, censoring, in sample, `markov_order=True`) | `supported` under the declared restriction. SDR, gcomp, IPW, IPSI, cross-fitted and survival fits with `markov_order` stay experimental |
| G | `isotonic-binding` | `G31.isotonic` gains the new evidence and cells | stays `supported`; its page loses the "does not bind" limitation. A red binding cell becomes a shortfall of `G31.isotonic` (label experimental with the measured number) |

### 1.2 Refusals and permanent experimental labels

No new refusal. Each option computes the requested quantity, and the estimand never changes, so
the scope-and-refusals rule ("refuse when the code returns a misleading number or has no path")
does not apply.

Part C keeps one condition, rewritten, for `patience=` on `ordered`, `discrete`, `lasso` and
`learners` (reason `INFERENCE_GAP`):

> "The setting patience={p} stops a pre-ordered candidate path after {p} candidates whose
> cross-validated risk is not a new minimum. A candidate the outcome regression needs that is
> ordered after them is never scored, so the estimate can stay biased at every sample size
> (study option-patience, cell ordered_late_confounder). patience=None scores the whole path; on
> strategy='greedy' each step adds the candidate that lowers the risk most, and the registered
> row C12.greedy covers it."

Its roadmap id: X76 leaves the roadmap when all parts land, so the condition needs another
anchor. Open question 4.

### 1.3 Out of scope

- `iterate=` and `step_bound=` under `stopping="relative"` keep the label of the fit
  (`_option_support.py:23-27`); unchanged.
- `node_bounds=`, `hazard_pooling=` (X33 rows `G45`), `ratio_trim=` on the hazard path (X80, R-d1).
- Comparator runs. The existing fixtures (`tmle3_updater.json`, `drtmle_stratify.json`,
  `ctmle_patience.json`, `ctmle_wg.json`) stay as implementation parity. An `lmtp` pairing of
  Part E's trimmed fits is possible later on the local R queue and blocks nothing.
- Intervals after quantile trimming (F30) and after a selector path (F18). This row measures their
  point estimates only.
- The effect-modification axis (`T49`/`T50`) already measures `outcome_by_arm=True`; PR 0 moves
  its condition into the key without changing its label.

## 2. Theory per option

Notation: D* the efficient influence curve at the fitted nuisances, se its plug-in standard
error, z the normal quantile, r_n = P_n D*(Q*, g_n) the score the targeting leaves (the
estimate's `score`, `inference/influence.py:1065-1071`).

### 2.1 (a) Stopping rules

**What the option does.** `stopping="scaled_var"` stops the targeting walk once every score
column, in the outcome's units, is at most sd_j / (sqrt(n_u) min(log n_u, 10)); `"sample_size"`
at 1/n_u (`fluctuation/_score.py:403-423`; Targeting docs `methods.py:654-664`). On an LTMLE fit
each node stops at the first Newton iterate that meets the rule; on the hazard model the rule
judges each horizon or every target (`longitudinal/estimator.py:6861-6874`).

**Expansion.** By the TMLE expansion (van der Laan & Rubin 2006, Section 4.2),

psi(Q*) - psi0 = (P_n - P_0) D* - r_n + R2.

The default solves r_n to `tol`, so it vanishes. Under a declared rule |r_n| <= sum_j |g_j| tau_j,
with tau_j the column thresholds. For a unit-weight arm mean under `scaled_var` this is
|r_n|/se <= c_n = 1/min(log n_u, 10) (`validation/score.py:980-998`). c_n is never below 0.1, so
r_n is O_P(n^-1/2) and not o_P(n^-1/2): **the Wald interval is not asymptotically exact under
`scaled_var`.** For a contrast the column thresholds use the arm curves, which share terms the
contrast cancels, so no a priori bound is small (`validation/score.py:84-89`). Under
`sample_size` the bound is sum_j |g_j| / (n_u se), which is O(n^-1/2) in SE units, so the interval
is asymptotically exact, but the residual depends on the outcome's units at finite n.

**The printed bound.** The summary note (`estimators/_point_summary.py:726-760`,
`longitudinal/_summary.py:819-850`, text `_summary/vocabulary.py:644-648`) and the score-check
rows (`validation/score.py:867-897`, `validation/_score_summary.py:282-289`) state
Phi(z - b) - Phi(-z - b) as the coverage "with that bias" (`fluctuation/_score.py:478-511`). That is
the coverage only when the shift is non-random or independent of the leading term. Here
B = r_n/se is computed from the same data as Z = (P_n - P_0)D*/se. For arbitrary dependence the
sharp bound is P(|Z| <= z - b) = 2 Phi(z - b) - 1, since |Z - B| <= |Z| + |B|, attained at
B = b sign(Z). At n = 2,000, c = 0.1316: the printed formula gives 0.9480, the valid bound 0.9325.
The note is misleading (fix tier d), and the interval under-covers by up to 1.75 points for an
arm mean and by an unbounded amount for a contrast (tier a, on outputs already labelled
experimental).

**Correction (ships in Part A).** Report psi_hat +/- (z se + |r_n|) under a declared rule, on the
inference scale. Then |psi_hat - psi0| <= se |Z_n| + |r_n| + o_P(n^-1/2), so the interval covers
whenever |Z_n| <= z, and coverage >= 1 - alpha + o(1) for either rule, any dependence, arm means
and contrasts alike. The interval contains the one-step-corrected Wald interval
psi_hat + r_n +/- z se. The cost is 2|r_n| of width. This is linearity applied to the read
expansion: a natural extension with no new argument.

Alternatives rejected on merits:

| alternative | why not |
| --- | --- |
| keep the plain Wald interval and print 2 Phi(z - b) - 1 | the interval stays below its level asymptotically (0.937 at the cap for an arm mean, no bound for a contrast) |
| centre at the one-step estimate psi_hat + r_n | leaves the parameter space and gives up the substitution property the user chose TMLE for |
| a bias-aware critical value cv(b) with Phi(cv - b) - Phi(-cv - b) = 1 - alpha | valid only for a non-random bias; no source read here covers a data-dependent one |

**Measured sizes (pilots, n = 2,000, 300-400 draws, this machine).** On the binary law of
`stopping_binary_pilot.py` and the continuous law of `stopping_contrast_pilot.py`, the Newton walk
(`targeting="iterative"`) under either rule left |r_n|/se below 5e-5 in every fit: it takes a
step and lands well inside the threshold. The one-step walk (`targeting="one_step"`) left the
residual near the threshold in 88-93% of fits: mean 0.04-0.07 SE, max 0.13 SE for EY1 (= c_n) and
0.34 SE for the ATE. Plain-interval coverage was 0.95-0.97 in every cell, so the defect is a
theory defect that these laws barely show; the study adds a control that exposes it. Under
`sample_size` with the outcome scaled to sd 0.0017 the one-step residual stayed at 0.29 SE, below
the theoretical 1/(n_u se); the design test must explain this (likely the walk's step size)
before declaring the units cell (open question 7).

Remainder form: a product remainder plus the residual. No linear-remainder pattern (no reduced
regression on a fitted index). Bands and the t reference widen the same way: each component's
half-width gains |r_n,j|.

### 2.2 (b) `outcome_by_arm=True`

One outcome regression per arm on the arm's rows and the covariates alone
(`estimators/_nuisance.py:1623-1680`, branch at `:2253`; R `drtmle(stratify=TRUE)`). It changes
the outcome model class only. The remainder is the ordinary product
P_0[(g_0 - g_n)/g_n (Q_0 - Q_n)], the interval needs both nuisances at a product rate, and double
robustness is unchanged. No linear-remainder pattern. The option helps exactly where a pooled
model misses an A-by-W interaction. A sparse arm leaves one per-arm fit on few rows, which is
Fix-3's territory; the study's arms are balanced.

### 2.3 (c) `patience=` on the C-TMLE path

The counter (`estimators/ctmle.py:1785-1830`) counts candidates whose CV risk is above the running
minimum and stops at `patience`; the selection is the smallest risk among the scored candidates
(`ctmle.py:2749-2756`). Selector paths withhold the interval (`working_mechanism_plugin`,
`_inference_status.py:241-275`, F18), so only the point estimate is at stake.

C-TMLE is consistent when the selected treatment model adjusts for what the outcome regression
misses. A candidate that removes O(1) outcome bias lowers the targeted CV risk by O(1). A
candidate with no bias to remove (an instrument, a precision variable) moves it by O(1/n) noise,
up or down with comparable probability.

- **Greedy path.** Each step adds the candidate that lowers the training targeted loss most, so the
  risk-reducing candidates come first. Once the count reaches `patience` the remaining candidates
  do not reduce risk at order one, so the early stop is asymptotically harmless. Finite-sample
  claim: the study.
- **Pre-ordered paths** (`ordered`, `discrete`, `lasso`, `learners`). The order is fixed before the
  risk is read; a logistic pre-order puts strong predictors of A, instruments included, first.
  With `patience` noise-level candidates before a needed confounder, the probability of stopping
  before it tends to a positive constant (with patience 2 and three instruments first, about the
  chance of two increases in three noisy steps). The estimator is then inconsistent with
  non-vanishing probability. No data check can exclude such an ordering. **Verdict: permanent
  experimental** (1.2), with the study's `ordered_late_confounder` cell as the measured witness.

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
ships under the declared restriction, where the term vanishes, as every identification assumption
does. science.md then requires one cell on a non-H1 law with an estimated index: Part D's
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
  consistent if and only if the outcome regressions are;
- with a correctly specified parametric Q the extra term is an O_P(n^-1/2) linear term that the
  plug-in curve omits, so the plug-in SE is not the SE. With a slower Q the bias grows in SD units.

The shipped withholding status (`trimmed_ratio_plugin`, `_inference_status.py:402-436`;
`longitudinal/estimator.py:4017-4038`) is right. The row licenses the point only, with that limit.
SDR's sequential double robustness degrades the same way (weights `W_{t,s}` trimmed,
`longitudinal-tmle.md:1687`). Not the index pattern; worse than it (first order in the Q error).

### 2.6 (f) `markov_order=`

Every nuisance at node t reads W and the last k + 1 nodes (`longitudinal/data.py:244-265`,
`:3185-3225`). If the law is Markov of order k (each L_t, A_t, C_t and Y depends on the past only
through W and that window), the iterated regressions and mechanisms under any regimen depend only
on the window too, so the windowed nuisances are correctly specified. The estimator is the
ordinary LTMLE with its product remainder, and the plug-in curve (the nonparametric EIF formula at
the windowed nuisances) is a gradient of the restricted model, so the interval is valid; it may
not be the efficient one in the restricted model, which the row does not claim. If the
restriction fails in both the outcome side and the mechanisms, the fit is inconsistent. If it fails
on one side only, LTMLE's double robustness keeps it consistent. No linear-remainder pattern.
The key should record whether an order is declared, not its value: the argument is the same for
every k (open question 3).

### 2.7 (g) A binding isotonic projection

Unit-weight PAVA moves levels and band limits only; influence curves and SEs stay
(`longitudinal/estimator.py:3617-3651`). The pointwise interval at a projected level is claimed
only for a strictly increasing truth, where the projection is asymptotically the identity
(`longitudinal-tmle.md:1385-1391`, Westling et al. Theorem 2, Corollary 1).

Why the shipped cell never binds: the increment's standard error scales with the node's event
mass, so the binding share is about Phi(-sqrt(m)) with m the expected events at the later node
(`point-survival-curve.md:217-221`). A true flat step means no events there, and an
iterated-mean node with no event among followers is a constant node with a withheld interval
(`constant_node_plugin`, `docs/technical-reference/inference.md:137`). So frequent binding with an
interval present comes from a near-flat later node moving the **earlier** level, which keeps its
interval.

Two horizons, the study's case: with D = theta_hat_2 - theta_hat_1,
theta_tilde_1 = theta_hat_1 - D^-/2 and theta_tilde_2 = theta_hat_2 + D^-/2, where D^- = max(0, -D).
With a true increment delta >= 0, D^- <= |D - delta|, so the move is at most half the increment's
estimation error, whose SD sigma_D is small against sigma_1 because the two levels share every
earlier event. The coverage loss of the projected horizon-1 interval is therefore O(sigma_D /
sigma_1). The design test computes the predicted coverage by a bivariate normal integral from the
exact EIF covariance. This is a derivation for the study's two-horizon case only; the general
PAVA move bound is not claimed (R3).

### 2.8 Linear-remainder verdicts

| part | verdict |
| --- | --- |
| A | no; product remainder plus a residual the correction absorbs |
| B | no |
| C | interval withheld (selector path, F18) |
| D | yes when the restriction is false (case B); the interval ships only under the declared restriction (case A, H1 analogue); `instrument_slow_outcome` is the required non-H1 cell |
| E | not the index pattern; a first-order Q-error term; interval withheld |
| F | no under the restriction |
| G | no |

## 3. Code

### 3.1 PR 0: plumbing (no study, no label change)

| file | change |
| --- | --- |
| `src/cleverly/_support.py:748-776` (`point_key` options) | add `"stopping"` (str, `getattr(estimator, "stopping", "relative")`), `"outcome_by_arm"` (bool), `"patience"` (bool: declared), `"treatment_adjustment"` (bool: `data.treatment_covariate_names is not None`). AdaptiveIPTW reads them by `getattr` with defaults |
| `src/cleverly/_support.py:937-949` (`longitudinal_key` options) | add `("stopping", ...)`; record `markov_order` as `data.markov_order is not None` |
| `src/cleverly/_support.py:1294-1311` (`support_for` nearest-row text) | when `options` differs, name each differing option and value, as the qualifier branch does at `:1300-1308`. An unstudied option composition then reads "differing on options (stopping='scaled_var')" |
| `src/cleverly/_support_rows.py:59-100` (`default_options`) | add `stopping="relative"`, `outcome_by_arm=False`, `patience=False`, `treatment_adjustment=False` for every engine |
| `src/cleverly/_support_rows.py:2973-3060` (`_projection_rows`) | `T49`/`T50` override `outcome_by_arm=True` |
| `src/cleverly/_support_rows.py:3101-3116`, `:3119-3254` (`_x33_options`, `long_row`) | `long_row` gains `stopping: str = "relative"`, `ratio_trim: bool = False`, `markov_order: bool = False`; `_x33_options` passes them through |
| `src/cleverly/_support_rows.py:3064-3073`, `:5248-5260` | append per-part hooks `_x76_stopping_point_rows()`, `_x76_by_arm_rows()`, `_x76_patience_rows()`, `_x76_adjustment_rows()` to `POINT_ROWS` and `_x76_stopping_long_rows()`, `_x76_trim_rows()`, `_x76_markov_rows()` to `LONGITUDINAL_ROWS`, each returning `()`. Each later part fills only its own function, so the PRs do not touch the same hunk |
| `tests/studies/support_cases.py` | the matching per-part case hooks, each returning `()` |
| `src/cleverly/estimators/_option_support.py` | unchanged. The conditions keep every label as it is |

The key options are not in `OPTION_ALLOWLIST` (`_support_rows.py:5370-5384`), which
`tests/unit/test_support_rows.py:484-487` requires.

### 3.2 Part A: stopping rules

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py:672-1071` | `ParameterEstimate` gains `rule_widened: bool = False`. `_wald_interval` (`:814`) adds `abs(self.score)` (inference scale) to the half-width when set, before any transform; `_plugin_wald_test` (`:869`) and `_plugin_pvalue` (`:891`) use the matching test: reject when the distance to the null exceeds z se + |r_n|, so p = 2(1 - Phi(max(0, |T| - |r_n|/se))), or the t analogue. `plugin_interval` (`:996`) stays the plain Wald of the curve, a diagnostic; its docstring changes |
| the estimate builders of point and longitudinal fits | set `rule_widened=True` exactly when `stopping != "relative"`. `relative` fits are byte-identical |
| `src/cleverly/inference` band builders | widen each component of a band built under a rule by its |r_n,j| |
| `src/cleverly/fluctuation/_score.py:466-529` | `wald_coverage_bound` becomes 2 Phi(z - b) - 1, documented as the coverage of the unwidened interval for any dependence; `RESIDUAL_LINE` reworded |
| `src/cleverly/_summary/vocabulary.py:644-648`, `estimators/_point_summary.py:726-760`, `longitudinal/_summary.py:819-850`, `validation/_score_summary.py:282-289`, `validation/score.py:60-89`, `:867-897` | the note says the interval adds the residual to its half-width; the score-check diagnostic row keeps `residual_se` and reports the corrected `coverage_bound` of the unwidened interval |
| `src/cleverly/_support_rows.py` `_x76_stopping_point_rows`, `_x76_stopping_long_rows` | `rows_over` the `T01` key for the 8 `T52` rows; `G55.<rule>.end_of_study` on the `G01` key and `G55.<rule>.survival` on the `G31.survival` key (`:3557-3567`), kinds `_LONG_WALD`. Limit text: "Under a declared stopping rule the interval adds the remaining score to its half-width (study option-stopping-...)" |
| `src/cleverly/estimators/_option_support.py:45-72`, `:90` and `longitudinal/estimator.py:5179` | delete `stopping_conditions` and its two calls; the key now decides |
| `tests/studies/canonical_option_stopping_point.py`, `option_stopping_point_properties.py`, `_option_stopping_laws.py`; `tests/studies/canonical_option_stopping_ltmle.py`, `option_stopping_ltmle_properties.py`; `tests/canonical/option_stopping_point/`, `.../option_stopping_ltmle/` (regenerate.py, README.md); `tests/studies/evidence/registry.py:581+` (two imports); `tests/studies/evidence/descriptions.py` | the studies of 5.1 and 5.2 |

### 3.3 Part B: `outcome_by_arm=True`

`_x76_by_arm_rows`: `T53.in_sample.{binary,continuous}` over the `T01` key and
`T53.stacked.{binary,bounded}` over the `T02` key, with `options={"outcome_by_arm": True}`.
Delete the arm-axis condition `_option_support.py:107-119` and the effect-modification condition
`:92-106` (the key already makes a pooled projection fit match no row since PR 0). Study files
`canonical_option_outcome_by_arm.py`, `option_outcome_by_arm_properties.py`,
`_option_by_arm_law.py`, `tests/canonical/option_outcome_by_arm/`.

### 3.4 Part C: `patience=`

`_x76_patience_rows`: `C12.greedy` = `C01.greedy` key (`_support_rows.py:1904-1915`) with
`options={"patience": True}`, kinds `_POINT`, limit "The selector plug-in interval is withheld."
`_option_support.py:120-130`: the condition fires only when `estimator.strategy != "greedy"`, with
the text of 1.2. Study files `canonical_option_patience.py`, `option_patience_properties.py`,
`_option_patience_laws.py`, `tests/canonical/option_patience/`.

### 3.5 Part D: `treatment_adjustment=`

`_x76_adjustment_rows`: `T54.in_sample` and `T54.stacked` over the binary `T01`/`T02` keys, families
`("P1", "P2")`, `options={"treatment_adjustment": True}`. Limit text: "The interval holds under the
declared restriction that treatment depends on the adjustment covariates only through the subset.
When treatment also depends on a left-out covariate, the bias grows with n (study
option-treatment-adjustment, cell instrument_slow_outcome)." Delete `_option_support.py:131-143`.
Study files `canonical_option_treatment_adjustment.py`, `option_treatment_adjustment_properties.py`,
`_option_adjustment_laws.py` (with the deterministic perturbation learner of 5.4),
`tests/canonical/option_treatment_adjustment/`.

### 3.6 Part E: `ratio_trim=`

`_x76_trim_rows`: four `G56` rows (keys of `G01`, `G02`, `G23.in_sample` and `G23.cross_fitted`,
`_support_rows.py:3756-3759`) with `ratio_trim=True`, kinds `point` only, limit: "The trimmed fit is
consistent only when every outcome regression is; the trim removes the double robustness on the
trimmed share (study option-ratio-trim, cell trimmed_wrong_outcome). No interval: F30." No
condition to delete. Study files `canonical_option_ratio_trim.py`, `option_ratio_trim_properties.py`,
`_option_trim_law.py`, `tests/canonical/option_ratio_trim/`.

### 3.7 Part F: `markov_order`

`_x76_markov_rows`: `G57` (`long_row` with `treatment=("binary",)*4` or the four-node level tuple
the key builds, `markov_order=True`, kinds `_LONG_WALD`), limit stating the restriction (the text of
`longitudinal/data.py:258-265`). Study files `canonical_option_markov_order.py`,
`option_markov_order_properties.py`, `_option_markov_law.py`, `tests/canonical/option_markov_order/`.

### 3.8 Part G: binding isotonic projection

`G31.isotonic` (`_support_rows.py:3638-3646`): evidence `[curve, "isotonic-binding"]`, cells
`["isotonic_t2", "binding_h1_risk", "binding_h1_contrast"]`. If a binding cell is red, the row
takes a shortfall instead (`SupportRow.shortfalls`, `_support.py:1034-1080`). Study files
`canonical_isotonic_binding.py`, `isotonic_binding_properties.py`, `_isotonic_binding_law.py`
(built on the `isotonic_t2` law of `tests/studies/point_survival_curve_properties.py` and
`canonical_point_survival_curve.py`; reuse the law, not its seeds), `tests/canonical/isotonic_binding/`.

## 4. Tests (fast tier)

Every support test asserts the **row id**, not only the label: a mutation that drops an option
from the key makes a studied fit match the default row (`T01`, `G01`, ...), which also reads
`supported`.

| part | exact test | nonzero witness | mutation control that must fail |
| --- | --- | --- | --- |
| 0 | each of the four point options and `stopping` lands in the key with the fit's value; every point row carries the defaults; `T49`/`T50` carry `outcome_by_arm=True`; `markov_order` key is `True` after `with_markov_order(1)` | a fit with `stopping="scaled_var"` has key option `stopping="scaled_var"` | `point_key` without the option: the key test fails. All of `tests/unit/test_option_support.py:44-129` passes unchanged |
| 0 | nearest-row text names the differing options | an unstudied composition's reason contains `options (stopping='scaled_var')` | the qualifier-only branch: the reason test fails |
| A | widened `ci` equals psi +/- (z se + abs(score)) at 1e-12 for EY1, ATE, RR (log scale), a t-reference fit and an LTMLE parameter; `p <= alpha` iff the null is outside `ci`, at five nulls | a one-step `scaled_var` fit on a fixed `_option_stopping_laws` sample has abs(score)/se > 1e-3 and `ci` wider than `plugin_interval` by 2 abs(score) | no widening: the witness fails; widening under `relative`: the "relative fits unchanged" test (byte-equal `ci` before and after the change) fails; widening on the wrong scale for RR: the RR exact test fails |
| A | `wald_coverage_bound(0.5, 0.05)` = 2 Phi(1.46) - 1 = 0.8557 at 1e-10; `(0, 0.05)` = 0.95 | differs from the old formula (0.9209) by > 1e-3 | the old formula: the exact test fails |
| A | each band component widened by its abs(score) at 1e-12 | a band under a rule is wider than the unwidened band | no band widening fails |
| A | support: `T52.scaled_var.one_step.binary` matches a one-step binary in-sample fit; `G55.scaled_var.survival` a hazard one-step fit; a DRTMLE fit under the rule is experimental | the row id differs from `T01` | `point_key` without `stopping`: the row-id test fails |
| B | `T53.*` match their fits; a DRTMLE `outcome_by_arm=True` fit is experimental and names the option | row id is `T53...`, not `T01` | key without `outcome_by_arm` fails the row-id test |
| C | `C12.greedy` matches a greedy patience fit; an `ordered` patience fit is experimental with the 1.2 text | on the `_option_patience_laws` greedy law and a fixed sample, `stopped_at` is set before the path end; on the late-confounder law, the selected `ordered` candidate excludes the confounder | a counter that never stops: the witness fails; a condition that fires on greedy fails the `C12` test |
| D | `T54.*` match; the existing exact witnesses (`-1/75`, `-0.0138815`) stay; the perturbation learner reproduces P_0[(1 - g_0/g_bar) delta_n k] on the weighted exact law at 1e-10 | the perturbed remainder exceeds 1e-3 | fitting g on the full set makes the remainder 0 and fails the witness |
| E | `G56.*` match LTMLE and SDR trimmed fits; the weighted-quadrature limit of the trimmed wrong-Q fit equals P_0[(r_trim - r_0)(Q_0 - Q*_inf)] at 1e-8 | that limit exceeds 0.01 | the untrimmed wrong-Q fit's limit is 0 at 1e-8 (shows the term is the trim's) |
| F | `G57` matches a `markov_order=1` and a `markov_order=2` fit (the flag key); on the weighted exact law of `_option_markov_law`, order 1 returns the truth at 1e-8 | order 0 misses it by > 1e-3 | a window one node short fails the order-1 exactness |
| G | the two-horizon projection identity theta_tilde = theta_hat -/+ D^-/2 at 1e-15; on a fixed binding sample the horizon-1 level moved and its interval is centred at the moved level with the unprojected SE | `isotonic_moves` non-empty and the horizon-1 move > 1e-6 | the existing M10 and M13 (`tests/unit/test_isotonic_projection.py`) stay |

Each study adds `tests/unit/test_<study>_design.py`: the exact truths, the declared constants,
the pass probabilities and powers of section 5, the exact-law limits of every control, and the
pilot readings that fix declared parameters.

## 5. Studies

### 5.0 Shared rules

- Policy: every study is `publication_policy="reporting"` (precedent `survival-node-bounds`).
  A passing positive cell licenses its row; a red positive cell becomes a shortfall of that row
  with the measured number, so the label reads experimental and nothing is hidden.
- Declared red-cell reading (all studies, in each declaration commit): a calibration row is a
  finite-sample red only when the 99% interval of its SE ratio contains 1, its coverage is
  consistent with 0.95 and the diagnosis finds no defect; it then gets an owner row. A red bias
  positive or a control that fails to fail is a defect suspect (or a design bug, fixed and
  re-declared). A SE ratio above the band with coverage inside it on a widened or residual cell
  reads conservative, not red.
- Sizing: calibration R is the smallest multiple of 400 whose family-wise pass probability under
  perfect calibration is at least 0.95, using the product of single-cell probabilities from
  `repeated_sizing.calibration_pass` as the floor (single cell: 0.934 at 2,000, 0.977 at 2,400,
  0.992 at 2,800, 0.998 at 3,200). The design test then applies the arm-pooled predictive rule to
  the pilot and may raise R, never lower it. Bias cells: R = 1,600 gives pass probability 0.9997
  at a true bias of 0.10 SD and 0.923 at 0.15 SD (`bias_equivalent_probability`); if a pilot
  bias exceeds 0.12 SD the design test raises R. Controls: the exact-law limit of each control
  is set at >= 0.45 SD, which gives discrimination power >= 0.9999 at R = 1,600.
- Seeds: each study its own `SEED` and named `stream_seed` per cell. Laws borrowed from a sibling
  study use the law, never its datasets.
- Fits: `n_folds`/`cross_fit` as the cell says, `max_iter=100` (200 for one-step walks),
  `tol=1e-10`, explicit learners, `simultaneous=False` except where a band is read.
- Budget: CPU-hours from the timings on this 4-vCPU cloud machine (`pilots/timing.py`: point
  TMLE 0.02-0.03 s per fit at n = 2,000-8,000; two-node LTMLE and SDR 0.03-0.05 s; five-visit
  hazard one-step 0.77 s; C-TMLE greedy 1.2 s, ordered 0.44 s, lasso 0.88 s, learners 0.55 s),
  times the fits per replication, times 2 for the harness, rounded up. Wall time is for the
  16-core local queue with `--jobs 16`.

### 5.1 Part A, `option-stopping-point` (n = 2,000)

Laws.

- `L1` = the `canonical-tmle` binary and continuous laws (`tests/studies/canonical_tmle.py`
  `scenario_dgp`), with that study's learners. Exact truths from `truth_for`.
- `L2`, contrast residual: W1, W2 iid N(0, 1); A ~ Bernoulli(expit(0.4 W1 - 0.3 W2));
  Y = 4 W1 + 0.5 W2 + 0.1 A + N(0, 1). Truth EY1 = 0.1, EY0 = 0, ATE = 0.1 exactly. Learners:
  `LinearRegression` and an unpenalized logistic regression (both correct). Strong prognosis and a
  small effect make the arm thresholds large against the contrast SE.

Cells (each fit also reports the relative fit on the same draw as a paired reference).

| family | cells | role |
| --- | --- | --- |
| `interval_calibration` (K), widened interval | rule {sv, ss} x targeting {iterative, one_step} on L1-binary (ATE) and on L1-continuous (ATE): 8 cells | gated positives, one per `T52` row, each with the derived `shrunken_se_control` and `noise_control` |
| `bound_check` (B), plain interval | the four one-step cells | gated: the 99% one-sided Clopper-Pearson upper limit of plain coverage must be at least the mean corrected bound 2 Phi(z - b) - 1 |
| `residual_witness` (W) | the four one-step cells | gated: share of draws with abs(score)/se >= c_n/4 is at least 0.5 (pilot share above 1e-2: 0.88-0.93; the design test reads the c_n/4 share on the pilot first) |
| `residual_witness`, Newton | the four iterative cells | reported (expected near 0: the Newton walk lands inside the threshold) |
| `residual_necessity` (N) | L2, one-step, threshold multiplied by K inside the study (a monkeypatched `rule_thresholds`), ATE. Two readings on the same fits: plain and widened | control: the plain interval's coverage interval lies below the calibration band. Positive: the widened interval's coverage lower limit clears 0.92 (coverage floor reading; the widened cell may over-cover, so no upper limit). K is the smallest integer with predicted plain coverage <= 0.88 from the pilot (expected 6-10) |
| `step_bound` | L1-binary, `sample_size` + `step_bound=0.05` (the `tmle3` pairing), ATE | reported calibration (a `step_bound` fit matches the iterative row, so measure it) |
| reported | L2 one-step EY1 and ATE under each rule: plain and widened coverage, printed old and corrected bounds, residual distribution | diagnostic |

Sizes: 8 gated calibration cells, R = 3,200, family pass probability 0.9975^8 = 0.980; each cell
0.998. `bound_check` false-fail probability at a true coverage equal to the bound 0.0049 per
cell (4 cells: 0.98 pass). Witness pass probability at a true share 0.7: 1 - 1e-100. Controls:
`calibration_control_probability` at ratio 0.7 is 1.0 at R = 3,200; the necessity control at
coverage 0.88 lies below the band with probability above 0.999 (the design test computes it).

Fits per replication 13 at about 0.03 s: 0.8 s x 3,200 = 0.7 CPU-h; **budget 2 CPU-h**, about
10 minutes on the queue.

### 5.2 Part A, `option-stopping-ltmle` (n = 2,000)

Laws: `L3` = the `canonical-ltmle` law (`make_longitudinal(censoring=True)`, two nodes, exact
truth), learners as `canonical-ltmle` but with fitted logistic mechanisms; `L4` = the
`point-survival-curve` `survival` law (five visits, hazard model, one-step), its learners.

| family | cells | role |
| --- | --- | --- |
| K, widened | L3 `ate_regimen[always vs never]` under sv and ss; L4 RD(5) under sv and ss: 4 cells | gated, with derived controls |
| B, plain | the 4 cells | gated, as in 5.1 |
| W | L4 cells gated (share >= 0.5 at c_n/4); L3 cells reported (per-node Newton may leave a small residual) | |
| N | L4 RD(5), threshold x K, plain below band (control), widened above 0.92 (positive) | |
| reported | relative fits on the same draws; L4 F(5 \| 1) | |

R = 2,800 (4 gated cells, 0.9922^4 = 0.969). Fits per replication: 4 hazard (0.8 s) + 3 LTMLE:
3.3 s x 2,800 = 2.6 CPU-h; **budget 5 CPU-h**, about 25 minutes.

### 5.3 Part B, `option-outcome-by-arm` (n = 2,000)

Law `LB`: W1, W2 iid N(0, 1); A ~ Bernoulli(expit(0.4 W1 - 0.4 W2)); binary Y with
logit Q(1, W) = -0.2 + 0.9 W1 + 0.2 W2 and logit Q(0, W) = -0.5 + 0.1 W1 + 0.7 W2. A pooled
main-terms GLM is misspecified; one logistic GLM per arm is correct. Truths by a 2-D
Gauss-Hermite rule with at least 80 x 80 nodes (error below 1e-12, checked in the design test).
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

Truths by Gauss-Hermite quadrature (Z integrates out of LDB exactly).

| family | cells | role |
| --- | --- | --- |
| K | LDA, correct logistic GLMs (g on W_g, Q on W), in sample and stacked, ATE: 2 cells | gated positives with derived controls |
| `double_robustness` | LDA intercept-only Q, correct g on W_g (positive); intercept-only Q and g (control) | gated |
| `instrument_slow_outcome` (LR) | LDB, Q = correct GLM on (A, W1, W2, Z) whose logit adds k n^(-1/4) (Z - E[Z \| W_g]) (a deterministic study-local wrapper), g on W_g. n = 1,000, 4,000, 16,000, R = 1,600 each. k is set so the exact-law limit bias is >= 0.45 SD at n = 16,000 | gated control: bias at 16,000 discriminated beyond 0.25 SD (power >= 0.9999); bias/SD reported at each n with the excluded-slope reading |
| LR references | the same perturbed Q (i) with Z removed from `adjustment=` (H2 analogue) and (ii) without `treatment_adjustment=` (g on the full set) | reported; expected bias near 0, which shows the term is the restriction's |
| `instrument_parametric` | LDB, unperturbed correct GLM Q on the full set, g on W_g | reported: SE ratio and coverage beside the exact asymptotic SE ratio from the stacked estimating equations (design test) |

R = 2,400 for K (2 cells, 0.954); LR 1,600 per n. Fits: K, DR and reported cells about 6 x 0.03 s
x 2,400 plus 9 x up to 0.1 s x 1,600: under 1 CPU-h; **budget 2 CPU-h**.

### 5.5 Part C, `option-patience` (n = 2,000)

Laws: `LC1` = the `canonical-ctmle-selector` binary law (three covariates) with that study's fit
settings (`tests/studies/canonical_ctmle_selector.py:167-196`); `LC2` = the
`canonical-ctmle-sequences` laws for `lasso` and `learners`; `LC3`, late confounder: a confounder
W1 that the main-terms outcome regression mis-models (Q omits a W1-by-A interaction present in the
law) and three instruments Z1-Z3 that predict A strongly; `ordered` with
`ordering=["Z1", "Z2", "Z3", "W1"]`, `patience=2`. Truths: `LC1`/`LC2` from their studies,
`LC3` by quadrature.

| family | cells | role |
| --- | --- | --- |
| `patience_bias` | `LC1` greedy with patience p* (the smallest p in {1, 2} whose pilot stop share is >= 0.5) | gated positive: bias inside 0.25 SD |
| `patience_witness` | the same | gated: share of draws stopped before the path end >= 0.5 |
| `late_confounder` | `LC3` ordered patience 2 (control: bias beyond the margin; exact-law limit is p_stop x bias_given_stop, computed in the design test from the pilot stop share and the weighted-law fits, set >= 0.45 SD) paired with the whole-path ordered fit on the same draws (positive: bias inside 0.25 SD) | gated pair |
| reported | `LC1` ordered and discrete with patience, `LC2` lasso and learners with patience, each with its whole-path fit: bias, stop share, paired displacement; plug-in diagnostic coverage of every cell | diagnostic |

R = 1,600 (bias cells; primaries >= 1,000). Fits per replication about 14 C-TMLE fits, about
8 s: 3.6 CPU-h; **budget 8 CPU-h**, about 40 minutes.

### 5.6 Part E, `option-ratio-trim` (n = 2,000)

Law `LE`, weak support: W ~ N(0, 1); two nodes; A1 ~ Bernoulli(expit(-1.5 + 1.8 W));
L2 ~ Bernoulli(expit(-0.2 + 0.6 W + 0.5 A1)); A2 ~ Bernoulli(expit(-1 + 1.5 W + L2 + A1)); mild
censoring at each node (retention expit(2.5 + 0.3 W)); Y binary with logit
-0.5 + 0.8 W + 0.6 L2 + 0.4 A1 + 0.5 A2 + 0.7 W A2. Regimen always-treat; the low-W units have
g1 g2 near 0.01, so `ratio_trim=0.99` binds on every draw. Truth by enumeration over (L2, C) and
a 1-D Gauss-Hermite rule. The wrong outcome regression omits W A2 at node 2, whose error
concentrates where the trim bites. Coefficients may move in the design test to put the control's
exact limit at >= 0.45 SD; they are then declared.

| family | cells | role |
| --- | --- | --- |
| `trim_point` | LTMLE and SDR, trimmed at 0.99, correct Q and g, in sample and cross-fitted (5 folds): 4 cells | gated positives: bias inside 0.25 SD |
| `trim_necessity` | LTMLE and SDR in sample, trimmed, wrong Q, correct g (control: bias beyond the margin), paired with the untrimmed wrong-Q fit (positive: bias inside 0.25 SD, double robustness) | gated pairs |
| `trim_witness` | every trimmed cell | gated: trimmed share > 0 on every draw (failure bound 1%) |
| reported | untrimmed correct fits (RMSE against trimmed), `ratio_trim=0.95`, the plug-in diagnostic interval's coverage and SE ratio of every trimmed cell | diagnostic |

R = 1,600; four bias positives 0.9997^4 at 0.10 SD; controls >= 0.9999. Fits per replication about
14 (cross-fitted ones 5x): 1.5 s x 1,600 = 0.7 CPU-h; **budget 2 CPU-h**.

### 5.7 Part F, `option-markov-order` (n = 2,000)

Law `LF1` (Markov order 1): W ~ N(0, 1); four nodes t = 1..4 with binary L_t, A_t and retention
C_t. L_t ~ Bernoulli(expit(-0.3 + 0.4 W + 0.8 L_{t-1} - 0.6 A_{t-1}));
A_t ~ Bernoulli(expit(0.2 W - 0.5 L_t + 0.8 A_{t-1} + 0.4 L_{t-1})); C_t retention
expit(2.5 + 0.2 W - 0.3 L_t); Y ~ Bernoulli(expit(-0.5 + 0.3 W + 0.7 L_4 + 0.5 L_3 - 0.6 A_4 - 0.4 A_3)).
Every factor depends on W and nodes t - 1, t only. `LF2` (one-sided violation): the lag-1 terms
enter L_t and Y only; A_t and C_t read W and L_t. Truths by enumeration over the 2^4 L paths and
a 1-D Gauss-Hermite rule; control limits by weighted fits on the quadrature law.

| family | cells | role |
| --- | --- | --- |
| K | `LF1`, correct windowed GLMs: `markov_order=1` on EY(always) and ATE(always vs never); `markov_order=2` on the ATE: 3 cells | gated positives with derived controls |
| `order_necessity` | `LF1`, `markov_order=0` (both sides violated): control, bias beyond the margin, exact limit >= 0.45 SD | gated |
| `order_double_robustness` | `LF2`, `markov_order=0`: Q windows wrong, mechanisms right | gated positive: bias inside 0.25 SD |
| reported | `LF1` with full history (`markov_order=None`): efficiency against the windowed fit | diagnostic |

R = 2,800 (3 cells, 0.977). Fits per replication 6 at about 0.08 s: 0.4 CPU-h; **budget 1.5 CPU-h**.

### 5.8 Part G, `isotonic-binding` (n = 2,000)

Law `LG`: the two-node `isotonic_t2` law of `point-survival-curve`, with the node-2 event hazard
scaled by s, chosen in the design test so that the expected node-2 events among each regimen's
followers is about 1.5 and the pilot binding share of the horizon-1 level is >= 0.3. Fitted with
`survival_model="iterated_mean"`, `isotonic=True`, in sample, the `isotonic_t2` learners, so the
key is `G31.isotonic`'s. The pilot also confirms that the projection moves the horizon-1 level when
horizon 2 is a constant node (`_project_fits` projects every fit's level).

| family | cells | role |
| --- | --- | --- |
| K | projected horizon-1 risk under the treated regimen, and the horizon-1 contrast: 2 cells | gated positives with derived controls; the design test also states the predicted coverage of 2.7 |
| `binding_witness` | horizon-1 level moved by > 1e-12 | gated: share >= 0.2 |
| reported | the same fits with `isotonic=False` (paired); move in SE units; horizon-2 risk on draws where it supplies inference, with the share of constant-node draws | diagnostic |

R = 2,400 (2 cells, 0.954). Fits per replication 2 at 0.05 s: 0.1 CPU-h; **budget 0.5 CPU-h**.

### 5.9 Budget total

| study | R | budget (CPU-h) | queue wall at 16 jobs |
| --- | ---: | ---: | ---: |
| `option-stopping-point` | 3,200 | 2 | 10 min |
| `option-stopping-ltmle` | 2,800 | 5 | 25 min |
| `option-outcome-by-arm` | 2,800 | 2 | 10 min |
| `option-treatment-adjustment` | 2,400 / 1,600 | 2 | 10 min |
| `option-patience` | 1,600 | 8 | 40 min |
| `option-ratio-trim` | 1,600 | 2 | 10 min |
| `option-markov-order` | 2,800 | 1.5 | 10 min |
| `isotonic-binding` | 2,400 | 0.5 | 5 min |
| pilots and smokes | | 3 | |
| **total** | | **26** | about 2.5 h of queue time |

No R phase.

## 6. Docs

Each part edits its own sections; the shared pages get per-part rows or paragraphs.

| page | change |
| --- | --- |
| `docs/technical-reference/scope-and-refusals.md:333-350` | option table: each studied option moves from "runs as experimental" to its row and the configurations that stay experimental; the `_x33_options` paragraph rewritten by E and F; Part C adds the pre-ordered patience text |
| `docs/technical-reference/evidence.md:416-440` | "have no registered study" becomes a per-option sentence naming the study; the table gains the registered study per row |
| `docs/technical-reference/index.md:57` | the options row's evidence column names the eight studies |
| `docs/technical-reference/method-evidence/` | one new page per study (eight), with generated blocks, measured-values tables and limitations; `index.md` (validation grid) rows |
| `docs/technical-reference/point-treatment-tmle.md:617+` (stopping), `:892+` (per-arm), `:934-1060` (treatment-mechanism covariates) | A: the expansion, the widened interval and the corrected bound; B, D: evidence paragraphs |
| `docs/technical-reference/inference.md:141-144` | A: a declared rule widens the interval by the residual |
| `docs/technical-reference/collaborative-tmle.md:161-200` (patience) | C: the greedy row, the pre-ordered verdict |
| `docs/technical-reference/longitudinal-tmle.md:1359-1393`, `:1672-1722`, `:1724+` | G: the claim table gains the binding study; E: the point row and its limit; F: the row and the restriction |
| `docs/technical-reference/method-evidence/point-survival-curve.md:210-221`, `:281` | G: point to the binding study; drop the limitation row when G is green |
| `docs/architecture-invariants.md:786-794` | G: the "Reconsider when" line cites the study |
| `docs/user-guide/methods-learners.md:479-486`, `longitudinal.md:911-940`, `survival.md:303-340`, `conditional-effects.md:36` | the plain-language status of each option (lead with what the fit prints) |
| `docs/roadmap.md:1496-1516`, `:53`, `:134` | each part strikes its row of the X76 table; the last part removes X76, its fixes-table row and the tier-table mention, and adds it to `docs/roadmap-delivered.md` |
| `docs/technical-reference/method-evidence/red-cells.md`, roadmap "Red-cell owners" | only for a red cell |
| `tests/prose-report.md` | `python -m tests.prose`, judge findings, `--update`, `accepted:` reasons |

## 7. Order of work, PRs and parallelism

| PR | content | depends on | queue item |
| --- | --- | --- | --- |
| 0 | plumbing (3.1) | band-finite-sample PR 2 if it is open when PR 0 is ready (both touch `_support_rows.py`); rebase only | none |
| A | stopping: the correction and two studies | PR 0. Coordinate the `_wald_interval` edit with Fix-3 if its small-sample correction is in flight: the widening adds abs(score) to whatever half-width that correction sets | 2 items |
| D | treatment adjustment | PR 0 | 1 |
| B | outcome by arm | PR 0 | 1 |
| F | Markov order | PR 0 | 1 |
| E | ratio trim | PR 0 | 1 |
| C | patience | PR 0; open question 4 | 1 |
| G | isotonic binding | PR 0; band-finite-sample PR 2 merged (it edits `point-survival-curve.md` and the rows beside `G31.isotonic`); X91 part G rebase | 1 |

Order by harm: A first (a misleading note and an interval below its level), then D (the
linear-remainder exposure), then B, F, E, C, G. Parts A-G are independent after PR 0: design
reviews can run in parallel, each study draws its own seeds and writes its own directory, and the
queue items can run in any order (one regeneration owns the 16 cores at a time; Python only).
Each PR edits only its own hook functions, its own study files, its own registry import and its
own doc sections, so PRs merged in this order rebase without conflict; the registry import list
and `descriptions.py` are the only shared hunks, both append-only.

Other rows touching the same files: band-finite-sample PR 2 (default band flip: `_support_rows.py`
band cells, `point-survival-curve.md`); X91 part G (new `G` rows and longitudinal estimator code;
takes `G52`-`G54`); Fix-3 (`inference/influence.py` interval code, if it ships a Wald
correction). None is a scientific dependency.

Per PR: the fast suite (`pytest -q -n auto --dist loadgroup`), `nox -s docs`, the prose procedure,
and the study's declared run committed before the PR opens. No existing registered study fits a
declared rule or these options, so no regeneration of another study is needed; Part A changes no
output of a `relative` fit.

## 8. Open questions

1. **Ship the residual-widened interval under a declared stopping rule?** Recommend yes. It is the
   only option of the three in 2.1 that keeps the stated level for arm means and contrasts, and it
   costs 2|r_n| of width (pilot mean 0.04-0.07 SE on one-step walks, zero on Newton walks). It
   departs from `tmle3`, whose interval is plain Wald; the parity fixtures compare
   `plugin_interval`, which stays plain. If Eric declines, Part A keeps the plain interval, prints
   2 Phi(z - b) - 1, and the `T52`/`G55` rows license arm means only with a limit; contrasts stay
   experimental.
2. **Pre-ordered `patience`: permanent experimental, or rows under a stated ordering condition?**
   Recommend permanent experimental (2.3): no data check can confirm that the needed candidates come
   first.
3. **Key `markov_order` as a declared flag, not its value?** Recommend the flag: the theory is
   identical for every k, as the `ratio_trim` key already treats every quantile.
4. **Roadmap anchor of the surviving pre-ordered patience condition after X76 leaves.** Recommend
   `roadmap=None` with the study cell named in the text, if `tests/unit/test_refusal_codes.py`
   accepts an `inference_gap` condition without one; otherwise reserve F41 ("inference after an
   early-stopped pre-ordered C-TMLE path") in the plans PR that lands Part C.
5. **License the trimmed point estimate?** Recommend yes, kind point with the Q-consistency limit:
   the estimand is unchanged, the point is consistent when Q is, and the interval stays withheld.
   The alternative (keep experimental) hides a measured, correctly described estimate.
6. **Configurations per option.** Recommend those in 1.1 (the default splitting of each estimator
   plus in-sample where a sibling row exists; binary only for D; LTMLE only for F). Everything else
   stays experimental through the key, with the PR 0 reason naming the option.
7. **The `sample_size` units cell.** Theory predicts a residual of 1/(n_u se) SE, which grows when
   the outcome's units are small; the pilot did not reproduce it on the one-step walk. Recommend:
   the design test finds the cause first; if no study law shows the growth, replace the cell by an
   exact unit test of the threshold arithmetic at small units, and say so on the page.
8. **Row ids.** Recommend `T52`-`T54`, `C12`, `G55`-`G57` as reserved here, after the X91 part G
   thread confirms it takes no id above `G54`.
