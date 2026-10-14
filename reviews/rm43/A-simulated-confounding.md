# RM43 group A: simulated confounding (F8, F9, F10, F11, F12, F13, F15, F23)

Reviewer: Opus subagent, 2026-10-14. Repo read: cleverly-tmle `main` at `bb7a0ce`, read-only.
Brief: `reviews/rm43/BRIEF.md` plus the coordinator addendum (declared laws, identification
test, refusal text with `file:line`, search logs, step tables, references reconciliation, no
RM42 codes).

## Common frame for all eight rows

### What the surface is

`cleverly.sensitivity.simulated_confounding` (`src/cleverly/sensitivity/simulated_confounding.py`)
draws one standard-normal latent vector $U$ per call, independent of the data
(`simulated_confounding.py:932-936`), and for each grid cell perturbs the treatment and the
outcome, then refits the stored estimator on the perturbed data and reports the movement. The
laws are:

| axis | law | code |
| --- | --- | --- |
| binary treatment | flip $A$ where $U \ge -\Phi^{-1}(s)$ (flip probability $s$) | `_flip_mask`, `_flip_binary`, `simulated_confounding.py:597-606` |
| continuous treatment | $A' = A + k_A U$ | `_linear_treatment`, `:608-612` |
| Gaussian outcome | $Y' = Y - k_Y U$ | `_gaussian_outcome`, `:708-711` |
| binomial outcome | flip $Y$ in the same upper latent tail | `:983-984` |

It makes **no inference claim**: the cells are descriptive point refits ("a qualitative stress
surface", `docs/references.md:1823-1825`). Every row of this group is therefore a
**definitional** stop: the missing item is a perturbation law and its interpretation, not an
estimator, influence function or interval.

### The test applied (addendum item 1)

For each sub-claim:

1. **Declarable?** Can the caller declare the law (a level, a link, a contrast, a model) so the
   package needs only a written definition and its reading, and no new identification,
   regularity or asymptotic argument? If yes, and no source records an objection: **move**.
2. **Identification break?** Does the perturbation break identification of the refit target,
   so the movement mixes in a bias that the strength parameter does not name? If yes: **keep**,
   kind "identification", with the reason.

The standard-step table of `docs/roadmap.md` (Eligibility) is written for estimators. For a
definitional law the steps that apply are: the DoWhy base law (published implementation,
exact locator), **an indicator reduction** (apply the binary law to $1\{A=a\}$ or to a
two-arm sub-population), **a finite categorical sum** (a fixed number of categories),
**a cluster as the unit**, and **the delta method / a fixed smooth map** (a fixed monotone
transform of the outcome scale). Where a step is not in the table, I say so.

### Base law, read first-hand

- **DoWhy `add_unobserved_common_cause.py` at the pinned commit `2116d5c`** (fetched from
  `raw.githubusercontent.com/py-why/dowhy/2116d5c.../dowhy/causal_refuters/add_unobserved_common_cause.py`,
  1135 lines).
  - `_include_confounders_effect`, lines 346-419. Line 370: `w_random = stdnorm.rvs(num_rows,
    random_state=random_state)`, an iid row-level draw with no group argument. Lines 372-384:
    treatment `binary_flip`; lines 385-396: treatment `linear`; lines 397-407: outcome
    `binary_flip`; lines 408-416: outcome `linear`, `confounder_y_effect = (-1) * kappa_y *
    w_random`. Any other value raises `NotImplementedError("'" + effect_on_t + "' method not
    supported ...")`.
  - Docstring line 54: `confounders_effect_on_treatment ... Possible values are ['binary_flip',
    'linear']`.
  - Calibration helpers, lines 213-340: `preprocess_observed_common_causes` (213-245) one-hot
    encodes categoricals with `Encoders()` and standardizes; `_infer_default_kappa_t` (248-292)
    zeros one standardized column at a time for `binary_flip` ("compare predictions using all
    features compared to all features except a given confounder") and uses
    `corrcoef ... * std_dev_t` for `linear`.
  - `include_simulated_confounder`, lines 422-606: a second, residual-based simulated-U
    construction ($U \sim N(c_1 d_y + c_2 d_t, 1)$, then residualized on $X$). Single-time,
    unclustered, linear OLS.
- **DoWhy `main` tip, fetched 2026-10-14**: byte-identical to the pinned file (`cmp` reports no
  difference). **DoWhy 0.14** (latest PyPI release, 2025-11-08; wheel and tag `v0.14` read):
  1060 lines, *older* than the pin (it lacks the `random_state`, `n_jobs` and `verbose`
  arguments the pin adds). Neither version adds a categorical, clustered, bounded-outcome,
  missing-outcome, intermediate or longitudinal branch. The `causal_refuters` directory in 0.14
  holds only `add_unobserved_common_cause`, the partial-R2/E-value analyzers and unrelated
  refuters.

### Other sources read first-hand in this review

| source | version read | locators | what it settles |
| --- | --- | --- | --- |
| `treatSens` (Carnegie, Harada, Dorie; Hill ctb) | GitHub `vdorie/treatSens` master: `DESCRIPTION` (Version 3.0, 2024-02-03), `R/treatSens.R`, `R/treatSensMLM.R`, `R/treatSensBART.R`, `R/genU_contY.R`, `R/warnings.R`, `man/treatSens.Rd` | see rows | binary (probit) or continuous treatment; Gaussian response only; a multilevel variant with an explicit **individual vs group** latent level |
| Dorie, Harada, Carnegie and Hill (2016), *Stat Med* 35(20):3453-3470, DOI 10.1002/sim.6973 | PMC5084780 (author manuscript), Sections 3-5 | Section 4.1, Eqs. (1)-(2) | binary $U$, binary treatment, Normal outcome |
| Imbens (2003), *AER* 93(2):126-132 | author PDF (scholar.harvard.edu) | Section I p. 126; Section II p. 127 | binary $U \sim B(1, 1/2)$, binary logistic treatment, Normal outcome |
| Hu, Zou, Gu, Ji, Lopez and Kale (2022), *AOAS* 16(2), DOI 10.1214/21-AOAS1530 | arXiv:2012.06093 PDF (version not printed in the read copy) | Section 2.1, 2.2 Eq. (1), 2.3.1 Eq. (3), Theorem 2.1, Remark 2 | categorical $A$ with $J$ levels; outcome-side confounding functions; treatment not perturbed |
| Zheng, D'Amour and Franks, *Copula-based sensitivity analysis for multi-treatment causal inference* | arXiv:2102.09412 HTML (dated 2022-02-25; version number not shown) | Section 2.1; Section 3.1 Eq. (7); Section 4 Eqs. (12)-(15) | vector treatments; a Gaussian-copula outcome law $Y = F^{-1}_{Y \mid t}(\Phi(\tilde Y))$ that keeps the outcome's own support |
| Tan (2025), *Biometrika* 112(1), DOI 10.1093/biomet/asae044 | arXiv:2308.15725 PDF (dated 2023-08-31; version number not shown) | Section 3.1 Eq. (11); Section 4.1 Eq. (34) | density-ratio sensitivity models and bounds; no simulated latent; "We leave further development of estimation methods with sample data to future work." |
| `mediationsens` 0.0.3 (Qin and Yang) | CRAN reference manual (cloud.r-project.org) | `sens()` | simulated pretreatment $U$ entering mediator and outcome (and treatment if not randomized); binary treatment; natural effects only |

Abstract-only reads (no verdict weight): Ou, Tang and Chang (2023), arXiv:2301.12396v1;
Hartman and Huang (2024), arXiv:2206.07119v2; Strezhnev (2026), *Omitted variable bias
sensitivity analysis with clustered treatment assignment*, arXiv:2607.13334v1 (2026-07-14; the
PDF returned no machine-readable text); Chen and Heitjan (2023), *Sensitivity analysis for
incomplete data via unmeasured confounding*, arXiv:2302.03740v1.

Not read (access failed): Carnegie, Harada and Hill (2016), *JREE* 9(3):395-420, DOI
10.1080/19345747.2015.1078862 (DOI and tandfonline PDF fetches failed; CRAN, arXiv and other
hosts are blocked for direct download in this container, only GitHub raw and PyPI pass).
I cite only its implementation (`treatSens`), whose `man/treatSens.Rd` names it as the
reference. Rosenbaum and Rubin (1983, JRSSB) is not read and not cited.

### Global search log

| query (WebSearch unless noted) | sources checked | result |
| --- | --- | --- |
| DoWhy pinned vs main vs PyPI latest | raw GitHub (pin, `main`, tag `v0.14`), PyPI JSON, 0.14 wheel | no new branch (above) |
| "simulated potential confounder" Carnegie Harada Hill JREE | ICPSR record, author site, tandfonline (fetch failed) | paper not readable; `treatSens` source read instead |
| Dorie et al. (2016) PMC | PMC5084780 | read |
| Imbens (2003) PDF | author PDF | read |
| multi-valued categorical treatment simulated latent confounder | arXiv 2102.09412, 2209.11383, 1908.01444, escholarship 3sz3f6xd, Dorie 2016, tandfonline | no category-valued treatment perturbation law |
| Hu et al. multiple treatments binary outcome | arXiv:2012.06093 | read; outcome-side only |
| bias inflation grouped data / clustered sensitivity treatSens | arXiv:2607.13334, 1910.05600, PMC5841353 | Strezhnev 2026 (abstract) |
| bounded outcome logit latent simulated confounder | arXiv 2104.13020, 2508.08752, 2211.04697, `causens`, `mediationsens` | no bounded-continuous perturbation law; copula law of 2102.09412 is the closest |
| missing outcome + simulated confounder MAR | arXiv 2302.03740, 2607.17775, 2102.01935 | Chen and Heitjan (abstract): missingness from unmeasured confounding is MNAR |
| controlled direct effect simulated mediator-outcome confounder | `mediationsens`, PMC5517807 | natural effects only, simulate-and-adjust |
| time-varying latent simulation longitudinal g-formula | arXiv 2103.03857, 2602.24261, `LongitudinalEvalue` | no time-indexed perturb-and-refit law |
| Tan (2025) arXiv | arXiv:2308.15725 | read |
| Hartman and Huang arXiv | arXiv:2206.07119v2 | abstract only |

### Two construction families

The sources split into two families. The verdicts keep them apart.

| family | how $U$ enters | sources | cleverly surface |
| --- | --- | --- | --- |
| perturb-and-refit | $U$ independent of the data; perturb $A$ and $Y$ with it; refit without $U$ | DoWhy `_include_confounders_effect` | the shipped surface |
| simulate-and-adjust | draw $U$ from its conditional law given $(Y, Z, X)$ under a parametric sensitivity model; refit **with** $U$ | `treatSens`, Dorie et al. (2016), Imbens (2003), `mediationsens` | not shipped |

A simulate-and-adjust law can justify a *design choice* for the perturb-and-refit surface
(for example the latent's level in a clustered design). It cannot be transplanted as an
estimator: its parametric outcome model is not the TMLE refit.

---

## F8. Multi-arm simulated-confounding stress surface

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F8a: a stress surface for a declared pairwise contrast $(a, b)$ of a $K$-arm treatment | `_refuse_multi_arm`, `_simulated_confounding_request.py:189-194`, via `_FIT_WIDE_RULES` (`:402`) | `_MULTI_ARM_REFUSAL`, `:128-131`: "simulated_confounding has no category-valued perturbation law for a multi-arm treatment; docs/roadmap.md F8 tracks this stop" | `tests/unit/test_simulated_confounding.py::test_multi_arm_refusal_precedes_the_latent_draw` (`:4696`), `::test_each_missing_science_refusal_says_its_own_thing` (`:2290`); `tests/unit/test_assessment_contract.py::test_multi_arm_simulated_confounding_capability_matches_direct_refusal` (`:444`) |
| F8b: a single category-valued perturbation over all $K$ arms at once (one surface for every contrast) | same | same | same |

Status: refusal (capability `unavailable`), not an inference status.

### 2. Sources read

- DoWhy pin, lines 372-384: the binary flip is `new_data.loc[rel_interval <= w_random,
  treatment_name] = 1 - new_data.loc[...]`. It needs a 0/1 coding; nothing defines it on $K$
  levels.
- Hu et al. (2022), arXiv:2012.06093: Section 2.1, "A takes values a from a set of J possible
  treatments"; Section 2.3.1, the method works by "modifying the observed outcome Y and
  estimating the causal effect via outcome modeling"; Remark 2, the bias "depends not only on
  the pair of treatments of interest ... but also on contrasts between them and all other
  treatment options". The treatment is never perturbed.
- Zheng, D'Amour and Franks (arXiv:2102.09412), Section 2.1: "Let T be a random k-vector of
  treatment variables". Multi-treatment means a vector, not one $K$-level factor; the
  sensitivity parameter acts on the outcome side (Section 4, Eq. (14)).
- `treatSens` `R/warnings.R`: binary treatment must be `binomial(link="probit")`, otherwise
  Gaussian; `R/treatSensMLM.R` line 48: "treat factor-level Z as numeric...?" (an open
  comment, no factor branch).
- References reconciliation: Hu et al. (2022) is listed (`docs/references.md:1929-1938`);
  Zheng et al. and `treatSens` are **new**.

### 3. Route analysis

**F8a, declared pairwise contrast.** Proposed law: for the contrast $(a, b)$ the caller
assesses, restrict the binary DoWhy flip to rows with $A \in \{a, b\}$ and swap $a \leftrightarrow b$
where $U \ge -\Phi^{-1}(s)$. Rows in other arms keep their treatment.

| step | carried by | note |
| --- | --- | --- |
| binary tail flip on a two-level variable | base: DoWhy pin lines 372-384 | the shipped binary law |
| apply it to the two-arm sub-population $\{a, b\}$, i.e. to $1\{A = a\}$ among $A \in \{a, b\}$ | **an indicator reduction** | the swap is symmetric in $(a, b)$, so it does not depend on arm codes or their order: label invariance holds by construction |
| known mechanism under the swap: $g'_a = (1-s) g_a + s g_b$, $g'_b = (1-s) g_b + s g_a$, others unchanged | the shipped `flipped_mechanism` identity (`simulated_confounding.py:615-635`) applied to two columns | a fixed linear map of the declared mechanism |
| induced association | correlation of $U$ with $1\{A' = a\}$ on rows in $\{a, b\}$ | a definition, reported per cell |

Identification test: no response indicator or intermediate is involved; $U$ is independent of
the data, so the perturbed data have one unmeasured confounder of the $(a, b)$ membership and
$Y'$, exactly as in the binary case. No break. The roadmap's sentence "Do not reuse a binary
flip by choosing two arm codes" is a policy sentence, not a recorded objection: the concern it
names (label order) does not arise for a symmetric swap of the two arms the contrast names. No
read source records an objection.

**F8b, one law for all $K$ arms.** A general $K \times K$ transition matrix $M$ in the latent
tail is declarable (**a finite categorical sum**: $g' = (1-s) g + s M^\top g$). But the
movement of a contrast $(a, b)$ then depends on transitions into and out of every other arm,
which Hu et al., Remark 2 records as the structure of multi-arm bias. With a caller-declared
$M$ there is still no identification break; the package only needs the definition. This is
declarable too, but it is a different, less interpretable surface; I propose it as an optional
declared argument, not the default.

Comparator: none (no library perturbs a categorical treatment). Not a gap.

### 4. Verdict

- F8a: **move: natural extension** (definitional; DoWhy binary flip plus an indicator
  reduction). Confidence high.
- F8b: **move: natural extension**, as an optional declared transition matrix. Confidence
  medium (interpretation, not theory, is the risk).

### 5. Action

Proposed row **"Pairwise simulated confounding for a multi-arm treatment"**, milestone B3 (or
"after beta" if the owner keeps sensitivity surfaces out of beta), readiness **natural
extension**.

Contract:
- Target: the refit movement of a declared pairwise contrast `ate[a, b]`, `rr[a, b]`,
  `or[a, b]`, or an arm mean `ey[a]` with a declared partner arm `b`.
- Law: swap $a \leftrightarrow b$ on rows with $A \in \{a, b\}$ in the upper latent tail of
  probability $s$; other arms unchanged. Optional `transition=` $K \times K$ row-stochastic matrix
  for F8b. Outcome laws unchanged.
- Known mechanism: carried as $g'$ above.
- Reports: induced association on the $\{a, b\}$ rows, the fraction of rows in $\{a, b\}$, and
  the swap law text.
- Inference: none (descriptive).
- Evidence: a label-relabelling invariance test (swap the codes of $a$ and $b$ and of a third
  arm; identical cells), a nonzero witness that a third arm's rows never change, a mutation
  control that swaps into a third arm and fails, the $g'$ identity on a declared mechanism, and a
  $K=2$ reduction test equal to the shipped binary surface.
- Inherited conditions: those of the shipped binary surface (exact ordinary TMLE, C-TMLE or
  DR-TMLE replay as today; fixed probability weights).

Refusal change: a multi-arm fit **without** a declared contrast keeps a refusal whose text cites
the new row: "simulated_confounding needs a declared pairwise contrast for a multi-arm
treatment; name it with estimand='ate[a,b]' (roadmap <new ID>)". The failed condition (no
declared contrast) and the alternative (declare one) stay in the message.

---

## F9. Clustered simulated-confounding stress surface

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F9a: a cluster-level latent (one $U_j$ per cluster) on a clustered fit | `_refuse_clustered`, `_simulated_confounding_request.py:227-231` | `_CLUSTERED_REFUSAL`, `:156-160`: "simulated_confounding has no source-backed choice among row-level, cluster-level, and mixed latent causes for clustered fits; docs/roadmap.md F9 tracks this stop" | `test_simulated_confounding.py::test_fit_wide_refusals_have_one_order_and_match_assessment` (`:2188`), `::test_each_missing_science_refusal_says_its_own_thing` (`:2290`) |
| F9b: a row-level iid latent on a clustered fit | same | same | same |
| F9c: a mixed latent $U_{ij} = \rho U_j + \sqrt{1-\rho^2}\,\varepsilon_{ij}$ | same | same | same |

### 2. Sources read

- DoWhy pin line 370: one iid draw per row, no group argument (row-level only).
- `treatSens` `R/treatSensMLM.R`, lines 4-7: `trt.level = "indiv", #treatment level -
  individual ("indiv") or group ("group")`. Lines 157-176: an individual-level treatment is
  modelled with `glmer(Z ~ X + (1|group))`; a group-level treatment with a group-level `glm` on
  group means. Lines 474-475 and 532-533: the treatment model with $U$ is
  `Z ~ U + X + (1 | g)` for `"indiv"` and `Z ~ U + X` (group level) for `"group"`.
- `treatSens` `R/genU_contY.R`, `contYZU` (line 28): for `trt.lev == "group"` the code collapses
  `Y = tapply(Y, gp, sum)`, `Z = tapply(Z, gp, mean)` (lines 37-39), draws one value per group
  `eps.u[i] = rnorm(1, 0, sqrt(var.U))` (line 68) and expands it to rows with a group indicator
  matrix (lines 79-84). For `"indiv"` it draws a row vector within each group with a group
  covariance, `rmvnorm(1, rep(0, n.gp[i]), var.U)` (line 66). So the package ties the latent's
  level to the treatment's level.
- Strezhnev (2026), arXiv:2607.13334v1, abstract only: with treatment assigned at a higher
  level, the outcome-confounder $R^2$ includes within-group variation "which a group-level
  confounder cannot explain". No verdict weight; it agrees with the `treatSens` choice.
- Ou, Tang and Chang (2023), abstract only: mixed-model bias correction, normal or binary
  outcome. No verdict weight.
- References reconciliation: Ou et al. listed (`docs/references.md:1939-1944`); `treatSens`
  and Strezhnev **new**.

### 3. Route analysis

The roadmap asks for "a source-backed choice of row-level, cluster-level, or mixed latent
perturbation". `treatSens.MLM` supplies a published choice rule: the latent sits at the level at
which the treatment is assigned. Under the addendum the choice can also simply be declared.

| step | carried by | note |
| --- | --- | --- |
| row-level flip / shift (F9b) | base: DoWhy pin lines 370-416 | unchanged law; clusters only change the refit's variance, which the surface does not report |
| cluster-level draw, $U_{ij} = U_j$ (F9a) | `treatSens` `genU_contY.R` lines 37-84 (group-level $U$), then the DoWhy law applied to the expanded vector | **a cluster as the unit**: the clusters stay independent and the latent is a cluster attribute |
| mixed draw (F9c) | a declared convex combination of the two draws above | not in the standard-step table; it is a definition with one declared parameter $\rho$, needing no argument |
| default when $A$ is constant within every cluster | cluster level | a row-level flip would create within-cluster treatment variation that the design forbids; `treatSens` `trt.level="group"` and Strezhnev (abstract) agree |

Identification test: the refit uses whole-cluster folds and cluster-summed curves; the latent,
at any declared level, is independent of the data. No response indicator or intermediate is
involved. No break. The roadmap's warning ("Do not infer a shared cluster draw from grouped
folds or cluster-robust variance") stays right: the level must be declared, never inferred
from the fit's `id=`.

### 4. Verdict

- F9a: **move: established method** for the level choice (`treatSens.MLM`, group-level $U$
  for a group-level treatment) composed with the DoWhy law. Confidence high.
- F9b: **move: natural extension** (the shipped law; clusters change no definition). Confidence
  high.
- F9c: **move: natural extension**, declared $\rho$. Confidence medium.

### 5. Action

Proposed row **"Clustered simulated confounding with a declared latent level"**, milestone B3
or "after beta", readiness **natural extension** (F9a: **published support** for the level
rule).

Contract:
- Target: the shipped targets on a clustered point-treatment fit.
- Law: `latent_level="cluster" | "row" | ("mixed", rho)`, required on a clustered fit (no
  default inferred from `id=`). A cluster-level draw is one $N(0,1)$ value per cluster expanded
  to its rows; a mixed draw is $\rho U_j + \sqrt{1-\rho^2}\varepsilon_{ij}$.
- Refuse `latent_level="row"` with a binary treatment that is constant within every cluster,
  because a row-level flip breaks the declared cluster-level assignment; the message names
  `latent_level="cluster"`.
- Inference: none.
- Evidence: a nonzero witness that a cluster-level draw is constant within each cluster and
  perturbs every row of a flipped cluster together; a mutation control that draws per row and
  fails it; a $\rho = 1$ / $\rho = 0$ reduction test; seed independence of the latent from the
  cluster folds.
- Inherited conditions: independent clusters; the shipped cluster refit rules.

Refusal change: a clustered fit without `latent_level=` refuses with text citing the new row
and naming the argument.

---

## F10. Logical categorical confounder calibration

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F10a: a calibration benchmark for a whole categorical covariate on the binary-flip scale | `_calibration_refusal`, `_simulated_confounding_request.py:914-944` | `:938-939`: "simulated_confounding cannot calibrate categorical covariate {name!r}; zeroing one encoded column does not define a logical-covariate benchmark" | `test_simulated_confounding.py::test_invalid_calibrations_are_refused_before_refit` (`:3928`, case `"categorical"`) |
| F10b: the same on the continuous linear scale ($k$ in units of the perturbed variable) | same | same | same |

Note: the message cites no roadmap ID; only `docs/technical-reference/validation-methods.md:1470`
links F10.

### 2. Sources read

- DoWhy pin lines 213-245 (`preprocess_observed_common_causes`): categorical columns are
  one-hot encoded by `Encoders()` and then standardized. Lines 261-273: for `binary_flip`,
  `observed_common_causes[:, i] = 0` per encoded column and count changed predictions; lines
  275-279: for `linear`, `corrcoef_var_t * std_dev_t` per encoded column. Neither rule treats a
  covariate's columns as a block.
- `treatSens` `R/treatSens.R` uses `X.partials` per column of the model matrix (lines 254,
  283); no grouped rule.
- References reconciliation: the DoWhy calibration helpers are listed
  (`docs/references.md:1903-1906`).

Search: no source defines a block calibration of a categorical covariate for these two
strength scales (queries in the global log; the same sources).

### 3. Route analysis

Two block rules follow from the DoWhy rules, and each is invariant to labels and to the
reference level.

**F10a (binary flip).** Zero the whole standardized block. A standardized column at zero is
the column at its sample mean, so the rule sets every indicator of the covariate to its mean.
With reference coding, linear predictor $\eta = \alpha + \sum_{k \ne r}\beta_k D_k$; at the means
$\bar\eta = \alpha + \sum_k \beta_k p_k$ with $\beta_r = 0$. A change of reference to $r'$ maps
$\alpha' = \alpha + \beta_{r'}$, $\beta'_k = \beta_k - \beta_{r'}$, and gives
$\bar\eta' = \alpha + \beta_{r'} + \sum_{k \ne r'}(\beta_k - \beta_{r'})p_k = \alpha + \sum_k \beta_k p_k = \bar\eta$.
The fitted $\eta$ of every row is also unchanged, so the count of changed predictions is
invariant. This holds for an **unpenalized** fit. The shipped helper `_binary_calibration`
(`simulated_confounding.py:714-731`) uses `LogisticRegression(max_iter=1000)`, whose default L2
penalty is not reparametrization-invariant. The contract must fit the block either
unpenalized or with a full one-hot block (no reference column), which is symmetric under any
relabelling.

**F10b (linear).** Replace one column's correlation by the block's multiple correlation $R$
(square root of the $R^2$ of $A$ on the block's indicators), times $\mathrm{sd}(A)$. $R^2$
depends only on the column space of the block, so it is invariant to labels and reference. The
sign is lost: a categorical covariate has no direction. The benchmark reports a magnitude and
the grid uses $\pm$ that magnitude.

| step | carried by |
| --- | --- |
| per-column binary rule | base: DoWhy pin lines 261-273 |
| block of $K-1$ (or $K$) indicator columns | **a finite categorical sum** over a fixed set of columns; invariance shown above |
| per-column linear rule | base: DoWhy pin lines 275-279 |
| block $R$ instead of one $r$ | a fixed finite-dimensional projection of $A$ on the block (closest named row: **a fixed full-rank projection**) |

The roadmap's own sentence, "a coefficient norm, grouped deletion, or permutation score does
not supply that mapping by itself", is a policy sentence. The two block rules above state the
mapping and the label/reference behaviour the contract asks for. Identification test: a
calibration changes no refit. No break.

### 4. Verdict

- F10a: **move: natural extension**. Confidence high.
- F10b: **move: natural extension** (magnitude only). Confidence medium-high.

### 5. Action

Proposed row **"Block calibration of a categorical benchmark covariate"**, milestone with the
other F-moves of this group, readiness **natural extension**.

Contract: target is a benchmark strength for a whole categorical covariate; F10a block
mean-imputation with an unpenalized or full one-hot logistic model; F10b block $R \cdot
\mathrm{sd}$, reported as a magnitude. Evidence: a reference-change and a label-permutation
invariance test (exact equality); a mutation control that zeros one column only and fails it;
a binary covariate reduction test equal to the shipped per-column value; a nonzero witness
that the block value exceeds every single-column value on a constructed design.

Refusal change: the categorical refusal is removed when the row ships; until then its text
gains the row ID: "... does not define a logical-covariate benchmark (roadmap <new ID>)".

---

## F11. Estimated-weight simulated-confounding replay

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F11a: replay of supplied estimated weights whose model the caller declares reads only baseline covariates, not $A$ or $Y$ | `_refuse_estimated_weights`, `_simulated_confounding_request.py:220-224` | `_ESTIMATED_WEIGHT_REFUSAL`, `:151-155`: "simulated_confounding cannot replay estimated observation weights; the fitted result stores no weight model, target-population semantics, or regeneration rule; docs/roadmap.md F11 tracks this stop" | `test_simulated_confounding.py::test_fit_wide_refusals_have_one_order_and_match_assessment` (`:2188`), `::test_each_missing_science_refusal_says_its_own_thing` |
| F11b: replay where the weight model reads $A$ or $Y$ and is regenerated on perturbed data | same | same | same |
| F11c: a latent that also enters the weight (selection) model | same | same | same |

### 2. Sources read

- Package code: `causal_data.py:240, 264` take `weights_estimated: bool`; the package receives
  the weights, it never fits them. `drtmle.py:510-521` states the ordinary interval "conditions
  on the weights, as `weights_estimated=` declares".
- DoWhy pin: `_include_confounders_effect` takes no weight argument (lines 346-356), as
  `docs/references.md:1838-1840` records.
- Hartman and Huang (2024), abstract only (arXiv:2206.07119v2): sensitivity of survey weights
  to an omitted confounder through "graphical and numerical summaries of the potential bias"
  and benchmarking. No verdict weight; the cleverly reference entry (`docs/references.md:1924-1928`)
  already records it as "a different sensitivity question".
- `treatSens` `man/treatSens.Rd`, `weights`: computes ATE/ATT/ATC weights from the fitted
  propensity of each refit, i.e. regenerates them inside the procedure.

### 3. Route analysis

**F11a.** If the weight model reads only baseline covariates $W$ (survey or selection weights
built from demographics), the perturbation touches neither its inputs nor its fitted values:
regeneration on the perturbed data returns the same weights. Holding them fixed is then exact,
and the target population is the same weighted population the fixed-weight surface already
uses. Steps: **the chain rule with a known weight** (the weight is a fixed function of
unperturbed inputs). This is an API gap: the fit must record the caller's declaration of the
model's inputs. No identification break.

**F11b.** If the weights depend on $A$ or $Y$, replay must regenerate them. A caller-supplied
refittable weight model (a callable on the frame) makes regeneration a deterministic rerun of
the declared pipeline, the same thing `treatSens` does for its propensity weights. That needs
stored provenance (an API) and no new argument. No identification break for the descriptive
surface: the refit target is the declared pipeline applied to perturbed data.

**F11c.** A latent in the selection model is a sensitivity analysis of the weighting, not of
treatment-outcome confounding. Hartman and Huang (abstract) address that question with bounds.
It is outside this surface's claim; it is not a theory stop of this surface.

### 4. Verdict

- F11a: **move: natural extension** (API gap: a declared input set). Confidence high.
- F11b: **move: no new theory** (API gap: a stored refittable weight model). Confidence medium;
  the risk is engineering provenance, not theory.
- F11c: leave the grid: out of this surface's scope. If wanted, it is a separate established
  method row (Hartman and Huang, after a full first-hand read). Confidence medium.

### 5. Action

Proposed row **"Simulated confounding with declared estimated weights"**, readiness
**natural extension** (F11a) / **no new theory** (F11b).

Contract: `weights_inputs="baseline"` declaration (F11a) or `weight_model=` callable (F11b),
stored on the result. F11a holds the weights fixed; F11b reruns the callable on each perturbed
frame and refits. Evidence: a nonzero witness that F11b weights change on a cell where the
treatment flips; a mutation control that holds F11b weights fixed and fails; an F11a test that
rejects a declared baseline model which reads $A$ (column check on the declared input list).

Refusal change: an estimated-weight fit with neither declaration keeps a refusal citing the
new row and naming both arguments.

---

## F12. Missing-outcome simulated-confounding replay

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F12a: outcome-axis-only cells (treatment strength 0) on a fit with missing outcomes | `_refuse_missing_outcome`, `_simulated_confounding_request.py:197-201` | `_MISSING_OUTCOME_REFUSAL`, `:132-136`: "simulated_confounding has no joint observation, treatment, and outcome perturbation law with identified missing-outcome refit semantics; docs/roadmap.md F12 tracks this stop" | `test_simulated_confounding.py::test_real_mar_fit_refuses_before_calibration_draw_or_refit` (`:2167`), `::test_fit_wide_refusals_have_one_order_and_match_assessment` (`:2188`); `tests/unit/test_drtmle_missing.py` |
| F12b: treatment-axis cells when the response mechanism reads only $W$ (declared) | same | same | same |
| F12c: treatment-axis cells when the response mechanism reads $A$ | same | same | same |
| F12d: the same three for a declared missing treatment | `_refuse_missing_treatment`, `:204-208` | `_MISSING_TREATMENT_REFUSAL`, `:137-142`: "simulated_confounding has no joint treatment-observation, treatment, and outcome perturbation law with identified missing-treatment refit semantics; it refuses a declared missing treatment for the reason it refuses a missing outcome; docs/roadmap.md F12 tracks this stop" | **no test pins this text**: only the rule name `"missing_treatment"` in `::test_the_fit_wide_rule_table_declares_one_documented_order`; it is absent from `_REFUSAL_WITNESSES` (`:2280-2287`) |

### 2. Sources read

- DoWhy pin lines 346-419: perturbs treatment and outcome columns only; no response
  indicator.
- Díaz and van der Laan (2017) is the shipped estimator source (`docs/references.md:485`); the
  reference entry at `:1845-1849` records that it defines no response-indicator perturbation.
  I did not re-read it; the analysis below uses only the MAR condition the shipped estimator
  states, $Y \perp \Delta \mid A, W$.
- Chen and Heitjan (2023), arXiv:2302.03740v1, abstract only: "we assume that the missingness
  arises through unmeasured confounding", that is, a latent of the response and the outcome
  makes the data MNAR. No verdict weight; it agrees with the argument below.

### 3. Route analysis

Write $A' = A \oplus F$ with $F = 1\{U \ge c\}$, $Y' = Y - k_Y U$, $U \perp (W, A, \Delta, Y)$,
and $\Delta$ held fixed.

- **F12a** ($s = 0$, $A' = A$): $Y' \perp \Delta \mid A, W$ holds, because $U$ is independent of
  everything and $Y \perp \Delta \mid A, W$. MAR survives; the refit's missing-outcome target is
  identified. But a zero-treatment-strength cell has no confounding path at all (the shipped
  docstring says so, `simulated_confounding.py:899-912`). The axis is legal but carries no
  confounding stress.
- **F12b** ($\Delta$ depends on $W$ only, declared): $\Delta \perp (A, U, Y) \mid W$, so
  $\Delta \perp Y' \mid A', W$. MAR survives. The declaration is checkable on observed data
  ($\Delta$, $A$, $W$ are observed). Steps: the DoWhy base law; MAR preserved by the
  independence above (an elementary conditional-independence argument, not a standard-step row).
- **F12c** ($\Delta$ depends on $A$): given $A', W$, $\Delta$ depends on $A = A' \oplus F$, and $Y'$
  depends on $U$ through $F$ and $-k_Y U$. So $\Delta \not\perp Y' \mid A', W$ in general: the
  perturbation turns MAR data into MNAR data. The movement then mixes a missingness bias that
  neither strength parameter names. Regenerating $\Delta$ at $A'$ instead is impossible: a row
  whose $Y$ was never observed cannot become observed. **Identification break.**
- **F12d**: the composite indicator $C_a = \Delta_A \Delta_Y 1\{A = a\}$ behaves the same way:
  if $\Delta_A$ or $\Delta_Y$ reads $A$, the treatment perturbation breaks the composite
  conditions $Y(a) \perp \Delta_A \mid A, W$ and $Y \perp \Delta_Y \mid A, \Delta_A = 1, W$.

### 4. Verdict

- F12a: **move: natural extension**, low value (no confounding path); fold into F12b's row as
  the outcome-axis case. Confidence high.
- F12b: **move: natural extension** under a declared $W$-only response mechanism (and, for a
  missing treatment, $W$-only observation mechanisms). Confidence medium-high.
- F12c, F12d with $A$-dependent mechanisms: **keep: new argument needed**, kind
  **identification**. Confidence high.

### 5. Action

Proposed row **"Simulated confounding with a covariate-only response mechanism"**, readiness
**natural extension**. Contract: a declared `response_inputs="baseline"` (and the same for a
treatment observation mechanism); the fit's response learner must read $W$ only (refuse
otherwise); laws unchanged; `ordinary TMLE` and the randomized missing-outcome `DRTMLE`
separately, as the roadmap asks. Evidence: a nonzero witness on a design where $\Delta$ reads $A$
and the refit movement contains a missingness bias (shows why the refusal stays); an exact-law
check that under a $W$-only $\Delta$ the perturbed MAR target equals the complete-data target
of the perturbed law; a mutation control that lets the response learner read $A$ and must be
refused.

Rescoped grid row (keep):
- missing result: "a perturbation law that preserves missing at random when the response or
  treatment-observation mechanism reads the treatment, or a refit target that names the induced
  missing-not-at-random bias"
- current boundary: "complete outcomes, and (after <new ID>) a declared covariate-only response
  mechanism"
- kind: identification.

Refusal change: the $A$-dependent case keeps a message that names the failed condition
("the response mechanism reads the treatment, so a treatment perturbation breaks missing at
random") and the alternative (declare a covariate-only mechanism, or use the omitted-variable
bounds). Add a pre-fit test that pins `_MISSING_TREATMENT_REFUSAL`, which no test pins today.

---

## F13. Longitudinal simulated-confounding replay

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F13a: a time-fixed baseline latent $U$ that flips each binary treatment node in the same tail and shifts the final outcome; no censoring, no survival outcome | `_refuse_longitudinal`, `_simulated_confounding_request.py:163-188` | `_LONGITUDINAL_REFUSAL`, `:123-127`: "simulated_confounding has no time-indexed latent law for longitudinal treatments, censoring, histories, outcomes, and contrasts; docs/roadmap.md F13 tracks this stop" | `tests/unit/test_assessment_contract.py::test_longitudinal_simulated_confounding_refuses_the_missing_scientific_law` (`:419`); `test_simulated_confounding.py::test_each_missing_science_refusal_says_its_own_thing` |
| F13b: the same with censoring nodes or survival / competing-risk outcomes | same | same | same |
| F13c: a time-varying latent $U_t$ affected by past treatment (treatment-confounder feedback) | same | same | same |

### 2. Sources read

- DoWhy pin: single-time law only (lines 346-419).
- Tan (2025), arXiv:2308.15725: sensitivity models are density-ratio constraints, Section 3.1
  Eq. (11), "$\Lambda_1^{-1} \le \lambda_1^*(\bar L_1, y) \le \Lambda_1$", and Section 4.1
  Eq. (34) for $K$ periods. No simulated latent. Section 3.1: "We leave further development of
  estimation methods with sample data to future work." (Already listed,
  `docs/references.md:2215`.)
- Search log (global): arXiv 2103.03857 (g-null paradox), 2602.24261, `LongitudinalEvalue`
  (E-value type bounds). No time-indexed perturb-and-refit law.

### 3. Route analysis

- **F13a.** Declared law: one $U$, the binary DoWhy flip applied at every treatment node in the
  same tail, $Y'_K = Y_K - k_Y U$. Steps: the DoWhy law; **a finite categorical sum** over a
  fixed number of nodes (one law per node). Later covariates $L_{t+1}$ stay as generated under
  the original $A_t$; with a non-differential flip that is the misclassification reading the
  point surface already uses. Without censoring the perturbed data have one time-fixed
  unmeasured confounder of the treatment sequence and the outcome. No break.
- **F13b.** If censoring reads the treatment, the flip makes censoring depend on $U$ given the
  observed history, and $U$ also moves $Y'$: coarsening at random fails, the F12c argument at
  each node. A survival outcome adds a second problem: an additive shift of an absorbing 0/1
  event process is not a law on its support (the F23 problem). **Identification break**
  (censoring) and no declared law for an event process.
- **F13c.** A latent fed by past treatment needs a structural law for $U_t \mid \bar A_{t-1},
  \bar L_t$. No read source supplies one for perturb-and-refit; Tan's models are bounds on
  density ratios. Declarable in principle, but each declaration fixes a feedback structure whose
  reading the surface cannot state from its strength parameters. I classify it as identification
  (the latent changes the post-treatment history that the sequential refit conditions on).

### 4. Verdict

- F13a: **move: natural extension**, later beta work as the owner's plan places F13.
  Confidence medium.
- F13b: **keep: new argument needed**, kind **identification** (censoring) plus no law for an
  event process. Confidence high.
- F13c: **keep: new argument needed**, kind **identification**. Confidence medium.

### 5. Action

Proposed row **"Longitudinal simulated confounding with a time-fixed latent"**, milestone
"after beta" or late beta per the owner's plan, readiness **natural extension**. Contract:
binary treatment nodes, terminal continuous or binary outcome, no censoring nodes, static or
known-policy regimes; one $U$; per-node tail flip; terminal outcome law as in point treatment.
Evidence: a two-node exact witness that the same rows flip at both nodes; a mutation control
with independent per-node draws; refusal of any fit with censoring or a survival target before a
draw.

Rescoped grid row (keep): missing result "a latent law that preserves coarsening at random
under treatment perturbation, a law for an absorbing event process, and a time-varying latent
with treatment feedback"; current boundary "point-treatment results, and (after <new ID>) a
time-fixed latent on uncensored terminal-outcome fits"; kind identification.

---

## F15. Controlled-direct-effect simulated-confounding replay

### 1. Claim and refusal

| sub-claim | raising code | refusal text (verbatim) | test |
| --- | --- | --- | --- |
| F15a: treatment-axis cells on a fit with an intermediate $Z$ | `_refuse_intermediate`, `_simulated_confounding_request.py:211-217` (predicate `declares_intermediate`, `estimators/direct_effect.py:382`) | `_INTERMEDIATE_REFUSAL`, `:143-147`: "simulated_confounding has no ordered treatment, intermediate, observation, and outcome law with a controlled-direct-effect contrast contract; docs/roadmap.md F15 tracks this stop" | `test_simulated_confounding.py::test_fit_wide_refusals_have_one_order_and_match_assessment`, `::test_each_missing_science_refusal_says_its_own_thing` |
| F15b: outcome-axis-only cells on such a fit | same | same | same |

### 2. Sources read

- DoWhy pin: no intermediate branch.
- `mediationsens` 0.0.3 reference manual: `sens()` simulates a pretreatment $U$ with
  coefficients in the mediator model (`b.m`) and the outcome model (`b.y`), plus `b.t` when
  treatment is not randomized; binary treatment; estimands NDE and NIE; no controlled direct
  effect. A simulate-and-adjust construction, not perturb-and-refit.
- VanderWeele (2010) bias formulas are listed (`docs/references.md:1790`); they are bounds, not a
  perturbation law (not re-read here; no claim rests on them).

### 3. Route analysis

- **F15a.** $Z$ was generated from the original $A$. After a flip $A' = A \oplus F(U)$, given
  $A', W$ the intermediate $Z$ depends on $A$, hence on $U$, and $Y'$ depends on $U$. The latent
  therefore confounds the $Z$-$Y$ relation as well as $A'$-$Y'$. A controlled direct effect is
  identified only without unmeasured $Z$-$Y$ confounding, so the perturbation breaks the refit
  target's identification and the movement mixes a path the strength does not name. Regenerating
  $Z$ at $A'$ would force regenerating $Y$ through an outcome model, which is the
  simulate-and-adjust family. **Identification break.** A fit that also has missing outcomes
  inherits F12c.
- **F15b.** $s = 0$: $U$ enters $Y$ only and is independent of $(A, Z, W)$; no break, but no
  confounding path (as F12a).

### 4. Verdict

- F15a: **keep: new argument needed**, kind **identification**. Confidence high.
- F15b: no theory gap; not worth a row alone (no confounding path). Record it in the kept row's
  text. Confidence high.

### 5. Action

Rescoped grid row (keep): missing result "a latent law for the treatment axis that does not
create unmeasured intermediate-outcome confounding, or a contrast contract that names that
path"; current boundary "fits without an intermediate"; kind identification. The refusal text
keeps its citation of F15 and adds the failed condition: "a treatment perturbation makes the
latent confound the intermediate and the outcome". Alternative named in the message: the
omitted-variable bounds or the E-value surface where they apply.

---

## F23. Simulated confounding on a declared outcome scale

### 1. Claim and refusal

| sub-claim | raising code | text (verbatim) | test |
| --- | --- | --- | --- |
| F23a: an outcome-axis law for a continuous outcome with a declared support `q_bounds=(a, b)` | not a pre-fit refusal: each nonzero-outcome-strength cell fails in `OutcomeScaler.from_outcome`, `src/cleverly/utils/bounds.py:223-227`, and the surface retains the failure (`simulated_confounding.py:1011-1027`) | "observed outcomes fall outside q_bounds {(lower, upper)}: observed range ..." | `tests/unit/tutorial_semantics/interventions.py:315-321` (witness that strength 0.5 leaves $[0, 1]$); `tests/unit/test_bounds.py:217`; `tests/e2e/test_variants.py:174` |
| F23b: the same for the generated-outcome refutation | `_validate_generated_eligibility`, `src/cleverly/validation/refute.py:1416` | (out of this group's surface; noted by the roadmap) | — |

Status: a retained `ReplicationFailure` per cell, not an inference status. A cross-fitted
continuous fit must declare `q_bounds` (`test_simulated_confounding.py:485-486`), so the outcome
axis is unavailable on every such fit.

### 2. Sources read

- DoWhy pin lines 408-416: the outcome `linear` branch is additive on the outcome's own scale.
  Lines 397-407: the `binary_flip` branch for a 0/1 outcome (shipped).
- Zheng, D'Amour and Franks (arXiv:2102.09412), Section 4, Eq. (14)-(15):
  $\tilde Y = \gamma_t'(U - \mu_{u \mid t}) + \epsilon$, then "$Y = F^{-1}_{Y \mid t}(\Phi(\tilde Y))$".
  A latent acts on a latent normal score, and the outcome is mapped back through its own
  conditional quantile function, so the perturbed outcome stays on the outcome's support. A
  published construction of a support-preserving latent outcome law.
- `treatSens` `R/warnings.R` line 110: "An outcome variable needs to be continuous." and lines
  119-139: Gaussian identity link only. Dorie et al. (2016), Eq. (1), and Imbens (2003), Section
  II p. 127: Normal outcomes. None treats a bounded continuous outcome.
- The package's own scale: `docs/technical-reference/validation-methods.md:1673-1675`, "A
  continuous outcome maps onto $[0, 1]$ through the declared `q_bounds`." The TMLE logistic
  fluctuation works on that scale (Gruber and van der Laan (2010), listed at
  `docs/references.md:34`).

### 3. Route analysis

Declared law, two options:

1. **Logit link on the declared scale**: $\tilde Y = (Y - a)/(b - a)$,
   $Y' = a + (b - a)\,\mathrm{expit}(\mathrm{logit}\,\tilde Y - k_Y U)$. Rows at $\tilde Y \in \{0, 1\}$
   stay at the bound. The strength reads as a shift of the logit of the scaled outcome per unit
   of $U$, which is the scale the TMLE fluctuation uses.
2. **Normal-score (copula) link**: $Y' = \hat F^{-1}(\Phi(\sqrt{1 - \rho^2}\,\Phi^{-1}(\hat F(Y)) - \rho U))$
   with the empirical marginal $\hat F$; keeps the marginal law and the support, after the
   Zheng et al. Eq. (15) map.

| step | carried by |
| --- | --- |
| additive latent shift | base: DoWhy pin lines 408-416 |
| apply it on a fixed monotone scale and map back | **the delta method / a fixed smooth map** (a fixed, known, invertible transform of the outcome; no estimated quantity in option 1) |
| support preservation | by construction (range of `expit`); option 2 by Zheng et al. Eq. (15) |

Identification test: the outcome perturbation is a fixed function of $(Y, U)$ with $U$
independent of the data; nothing else changes. No break. The roadmap's objection to clipping
(clipping changes the induced association by an amount the strength no longer names) does not
apply: the link law has a stated strength reading on its own scale. A zero-strength cell is the
identity.

### 4. Verdict

- F23a: **move: natural extension** (option 1 as the default, option 2 optional). Confidence
  high for option 1, medium for option 2 (its empirical $\hat F$ is data-dependent; it is still a
  declared definition).
- F23b: same law can serve the generated-outcome refutation; outside this group's review.

### 5. Action

Proposed row **"Link-scale outcome perturbation for a bounded outcome"**, readiness **natural
extension**. Contract: `outcome_link="logit"` required when the fit declares `q_bounds` and the
outcome strength is nonzero (refuse `"identity"` before any draw, naming `"logit"`); optional
`"normal_score"`. Report the link in `outcome_law`. Evidence: every perturbed value lies in
$[a, b]$; rows at a bound are fixed; $k_Y = 0$ is the identity; a nonzero witness that interior
rows move by the stated logit shift; a mutation control with the additive law that must fail
inside the support check; the tutorial grid regains its outcome axis.

Refusal change: replace the per-cell failure with a pre-draw refusal for the additive law on a
bounded fit, citing the new row and naming `outcome_link="logit"`.

---

## Notes for synthesis

- No row of this group needs a reason code, an experimental status or a support row (addendum
  item 4). None makes an inference claim.
- `_MISSING_TREATMENT_REFUSAL` has no text-pinning test; RM43's refusal change for F12 should
  add one.
- The categorical calibration refusal (F10) cites no roadmap ID in its message; the change
  should add the new ID.
- References to add to `docs/references.md` if the moves land: `treatSens` 3.0 (GitHub
  `vdorie/treatSens`, files and lines above); Dorie et al. (2016) PMC5084780; Imbens (2003);
  Zheng, D'Amour and Franks (arXiv:2102.09412, name the version on a later read);
  `mediationsens` 0.0.3. Abstract-only items (Strezhnev 2026, Chen and Heitjan 2023) should
  not be cited as support until read in full.
- Carnegie, Harada and Hill (2016) was not readable here. A synthesis that wants to cite the
  paper (rather than `treatSens`) needs a first-hand read.

## Summary table

| row | sub-claim | verdict | confidence | deciding source |
| --- | --- | --- | --- | --- |
| F8 | a: declared pairwise contrast swap | move: natural extension | high | DoWhy pin `_include_confounders_effect` lines 372-384 (binary flip) + indicator reduction |
| F8 | b: declared $K \times K$ transition | move: natural extension | medium | same; Hu et al. (2022) Remark 2 for the reading |
| F9 | a: cluster-level latent | move: established method (level rule) | high | `treatSens` `R/genU_contY.R` lines 37-84, `R/treatSensMLM.R` `trt.level` |
| F9 | b: row-level latent on a clustered fit | move: natural extension | high | DoWhy pin line 370 |
| F9 | c: mixed latent, declared $\rho$ | move: natural extension | medium | `treatSens` (both levels) |
| F10 | a: block flip calibration | move: natural extension | high | DoWhy pin lines 213-273 + reference-invariance derivation |
| F10 | b: block $R \cdot \mathrm{sd}$ calibration | move: natural extension | medium | DoWhy pin lines 275-279 |
| F11 | a: baseline-only weight model, weights fixed | move: natural extension | high | `drtmle.py:510-521` (interval conditions on weights); DoWhy pin lines 346-356 |
| F11 | b: refittable weight model regenerated | move: no new theory | medium | `treatSens` `weights` regeneration (`man/treatSens.Rd`) |
| F11 | c: latent in the selection model | leave the grid (out of scope) | medium | Hartman and Huang (2024), abstract only |
| F12 | a: outcome-axis-only cells | move (fold into F12b row) | high | MAR argument; DoWhy pin |
| F12 | b: covariate-only response mechanism | move: natural extension | medium-high | MAR argument, $\Delta \perp (A, U, Y) \mid W$ |
| F12 | c, d: response or observation mechanism reads $A$ | keep: identification | high | MAR fails under the flip; Chen and Heitjan (2023, abstract) agrees |
| F13 | a: time-fixed latent, uncensored terminal outcome | move: natural extension (later beta) | medium | DoWhy pin, per node |
| F13 | b: censoring or survival outcome | keep: identification | high | coarsening at random fails (F12c argument); Tan (2025) Section 3.1 gives no law |
| F13 | c: time-varying latent with feedback | keep: identification | medium | Tan (2025) Eqs. (11), (34): bounds, no law |
| F15 | a: treatment axis with an intermediate | keep: identification | high | flip makes $U$ a $Z$-$Y$ confounder; `mediationsens` is simulate-and-adjust, NDE/NIE only |
| F15 | b: outcome-axis-only cells | no theory gap; no row (no confounding path) | high | DoWhy pin |
| F23 | a: link-scale outcome law on `q_bounds` | move: natural extension | high | Zheng, D'Amour and Franks, Eq. (15) (support-preserving map); DoWhy pin lines 408-416 |
