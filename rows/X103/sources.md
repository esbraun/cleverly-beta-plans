# X103 source read: Jackson (2016), covariate balance diagnostics for time-varying exposures

First-hand read on Eric's machine, 2026-11-14, for the coordinator's X103 brief. Files are in
`cleverly-references\X103\`. **[derivation]** marks this session's own reasoning, never the paper's claim.
"Not read" means exactly that, and nothing below rests on it.

## 0. What was obtained

| item | status |
| --- | --- |
| Jackson JW (2016), "Diagnostics for confounding of time-varying and other joint exposures", *Epidemiology* 27(6):859-869, doi:10.1097/EDE.0000000000000547 | **Author's accepted manuscript on PMC (PMC5308856)**, full text with all displays, **Tables 1 and 2** and the six **figure captions**, taken from NCBI's article XML (the PMC PDF is behind a browser challenge). It is **not the journal's typeset version**: it has no journal page numbers, and the wording or numbering may differ. |
| The online **eAppendix** (details of the example simulations, the multivariate time-varying extensions, eTable 1, eFigures 1-6, the parametric g-formula version, the bias-metric variants), the **video abstract** | **Not obtained.** Everything the main text defers to the eAppendix is listed in section 6. |
| The author's software ("easy-to-use R functions", SAS macros "forthcoming", on `http://www.hsph.harvard.edu/john-jackson/`) | **Not obtained** (not checked; no package name is given in the paper). |

Locators below are the paper's section headings, display names (Diagnostic 1, 2a, 2b, 3), Table 1 and Table 2, and Figures 1 to 6.

## 1. What the paper proposes

Three **covariate-balance diagnostics** for confounding by time-varying covariates `C(t)` of a time-varying exposure `A(t)`, with optional right censoring `S(t)` (1 = censored). The paper's focus is a single time-varying exposure; the multivariate case is in the eAppendix. Each diagnostic is a **mean difference** in a covariate between an arbitrary exposure level `a′` and a common referent `a″` (Overview, "We measure covariate balance using the mean difference between any arbitrary level of exposure a′ and a common referent a″"), computed **within strata of exposure history** (or of a propensity score), and reported **per exposure time, covariate time and exposure history pattern**, then optionally averaged over person-time.

## 2. The metrics (Table 1; text of "Diagnostic Framework")

Notation: `V̄(t) = (V(0), ..., V(t))`; `k` is how far a variable precedes time `t`; `E` is the population (or weighted) mean.

- **Diagnostic 1, time-varying confounding in the study population (unweighted).**
  `E[C(t − k) | A(t) = a′, Ā(t − 1)] − E[C(t − k) | A(t) = a″, Ā(t − 1)]`, for each exposure time `t` and each `0 ≤ k ≤ t`.
  It conditions on **exposure history** `Ā(t − 1)` and compares **prior covariates** across the **current** exposure. Rationale: with exchangeability `Y^ā ⫫ A(t) | Ā(t−1), C̄(t)`, if each exposure were randomized given its own history, then `C̄(t) ⫫ A(t) | Ā(t − 1)` ("statistical exogeneity", a testable property); any departure is measured confounding. The text notes it must adjust for exposure history, otherwise it would "capture imbalance for covariates that do not confound current exposure but are affected by prior exposure".
- **Diagnostic 2a, exposure-covariate feedback, by inverse probability weighting.**
  `E[W_{a′(t−k)} × I(A(t−k) = a′) × C(t) | Ā(t−k−1)] − E[W_{a″(t−k)} × I(A(t−k) = a″) × C(t) | Ā(t−k−1)]`, for `1 ≤ k ≤ t`, with the **stabilized inverse probability weight of the prior exposure** at time `t − k`: `W_{a(t−k)} = P[A(t−k) = a | Ā(t−k−1)] / P[A(t−k) = a | Ā(t−k−1), C̄(t−k)]`.
  It compares the **later** covariate `C(t)` across the **earlier** exposure `A(t − k)`, within exposure history before that exposure, in a population weighted so that exposure is exogenous. Any remaining imbalance reflects that exposure's causal (or unmeasured-common-cause) effect on the covariate; the diagnostic tells whether g-methods are needed (stratifying on such covariates can block exposure effects or induce selection bias, Figure 3).
- **Diagnostic 2b, exposure-covariate feedback, by propensity-score stratification (binary exposure).**
  `E[C(t) | A(t−k) = a′, e_{a′(t−k)}] − E[C(t) | A(t−k) = a″, e_{a′(t−k)}]`, with `e_{a′(t−k)} = P[A(t−k) = a′ | Ā(t−k−1), C̄(t−k)]`. For a categorical exposure with `n` levels one must "jointly condition on the estimated probability of each non-referent exposure value given the past"; predicted values are coarsened into `j` classes, giving strata on a `j^{n−1}`-dimensional grid. Propensity scores are "usually coarsened into strata that retain statistical exogeneity".
- **Diagnostic 3, residual time-varying confounding in the weighted population.**
  `E[W_{a′(t)} × I(A(t) = a′) × C(t − k) | Ā(t − 1)] − E[W_{a″(t)} × I(A(t) = a″) × C(t − k) | Ā(t − 1)]`, for `0 ≤ k ≤ t`, with the **stabilized cumulative** inverse probability weight for the current exposure: `W_{a(t)} = Π_{k=0}^{t} P[A(t−k) = a | Ā(t−k−1)] / P[A(t−k) = a | Ā(t−k−1), C̄(t−k)]`, "perhaps ... to target the average causal effect".
  It is the **weighted analogue of Diagnostic 1**. It "can summarize residual imbalance in any weighted population, even for covariates that the weights ignore", can be estimated within levels of baseline covariates that appear in both the weight numerator and denominator, and is used to examine residual imbalance "under post-hoc model and weight specifications" (Figure 5). Sources of residual imbalance: positivity violations, finite-sample bias, misspecified models or weights (for example truncation).
- **The standard check the paper contrasts with.** Whether the **mean of the stabilized weights** diverges from one (Cole and Hernán 2008). The paper says it alerts to residual confounding "but it will not tell us which covariates to suspect", "only assesses departures from statistical exogeneity in aggregate", and "could still approach one" for misspecified weights whose strata deviations cancel. It "would be better used in concert with other diagnostics".

## 3. How the metrics are weighted and standardized

### Weighting
- **Unweighted** for Diagnostic 1 (weight 1). **Stabilized weights** for 2a (single prior exposure) and 3 (cumulative, product over all exposures up to `t`). Table 2's general form: `W(τ)` "is equal to one or an inverse probability weight, and follows the exposure time τ except for Diagnostic 2 under censoring where it follows covariate time τ_c".
- **The weight for the prior exposure in 2a is not cumulative** (a single factor at `t − k`); in 3 it is. Numerators and denominators both condition on exposure history; the denominators add covariate history.
- **The mean-difference metric is the default scale.** Table 1, footnote a: "They can be reported on the standardized mean difference scale by dividing by the (unweighted) pooled standard deviation conditional on exposure history (for Diagnostics 1, 2a and 3) or propensity-score strata (for Diagnostic 2b). Doing so places metrics for binary and continuous covariates on the same scale." So the standardization to an SMD uses an **unweighted** pooled SD **within the exposure-history stratum** (or PS stratum), not a population-level SD, and it is an option, not the default.

### Standardization over person-time (Table 2 and "Estimating time-specific and summary diagnostics")
- **General time-specific metric** (Table 2): `Q_{H(τ),τ,k} = E[W(τ) × I(A(τ) = a′) × C(τ_c) | H(τ), τ, k] − E[W(τ) × I(A(τ) = a″) × C(τ_c) | H(τ), τ, k]`, where `k = |τ − τ_c|` is the distance between exposure time `τ` and covariate time `τ_c`, `H(τ)` is the exposure history `Ā(τ − 1)`, and for Diagnostic 2b `H(τ)` is replaced by propensity-score strata `e(τ)`. It covers Diagnostics 1, 2a and 3.
- **Weighted person-time:** `N_{H(τ),τ,k} = Σ W(τ) × I(A(τ) = a′) | H(τ),τ,k + Σ W(τ) × I(A(τ) = a″) | H(τ),τ,k`.
- **Summary metrics are `N`-weighted averages** (Table 2):
  1. over exposure history: `Q̄_{τ,k} = Σ_H Q_{H,τ,k} N_{H,τ,k} / Σ_H N_{H,τ,k}`; interpretation (Diagnostic 1): "average balance for exposure A assessed at time 2 and covariate C assessed at time 1";
  2. over history and time: `Q̄_k = Σ_{H,τ} Q N / Σ_{H,τ} N`, one value per distance `k`;
  3. over history, time and distance: `Q̄ = Σ_{H,τ,k} Q N / Σ_{H,τ,k} N`, a single summary; or over disjoint **ranges of distance** (footnote d: for example "anywhere between time τ − 1 and τ − 10").
  The text puts the order as: "standardizing over the non-referent values within levels of history, time, and distance" first (when the exposure is categorical; footnote c: "the person-time contributing to this metric is the sum over all exposure levels"), then history, then time, then distance. "Standardizing over exposure history, ... time ... distance" "does not require that the diagnostic parameter be constant over any partition of person-time".
- **Estimation (tidy person-time data).** Each row is one person-time observation pairing an exposure measurement (value, time, history) with a covariate measurement (name, value, time), plus a weight (1 for unweighted). For a given covariate take weighted means within the joint levels of exposure value, exposure time, covariate time and strata, then form the contrasts.
- **Regression alternative** (same section): regress `C(τ_c)` on `A(τ)`, `H(τ)`, `τ`, `k` among rows with `τ_c ≤ τ` (Diagnostics 1 and 3; `τ < τ_c` for Diagnostic 2), possibly weighted. A saturated model reproduces Table 1. The paper's simpler specification is `E[C(τ_c) | A(τ), H(τ), τ, k] = β_0 + β_1 A(τ) + β_2 H(τ) + β_3 τ + β_4 k + A(τ) × (β_5 H(τ) + β_6 τ + β_7 k)`; if `β_5 = 0` the balance does not vary with history, if also `β_6 = 0` not with time, and if also `β_7 = 0` not with distance. The paper cautions that summary estimates are biased if the constraints are false; the standardization approach "does not require a correctly specified model for covariate measurements", and the regression approach "may be favored when investigators need to condition metrics on baseline covariates" and may handle continuous exposures at the price of "extrapolations that are hard to justify".

## 4. Censoring (Table 1 and the censoring subsection)

- **Diagnostics 1 and 3 are computed among the uncensored** at the exposure time: Table 1 conditions on `S̄(t) = 0`. Diagnostic 1 can pick up selection bias through censoring up to time `t` (Figure 1c, a collider), but not after `t`.
- **Statistical exogeneity for censoring itself** should be examined too: treat censoring as another exposure, check `A(t)` first and `S(t)` second within uncensored exposure history, in the study population and after joint inverse probability weights. This is "a special case of Diagnostics 1 and 3 for multivariate time-varying exposures" (eAppendix).
- **Diagnostic 2 in censored data:** without correction, selection bias from censoring appears as an imbalance that does not motivate g-methods. The proposed fix, "under strong assumptions": fit models for remaining uncensored at each `t − k`, `logit P[S(t−k) = 0 | Ā(t−k−1), C̄(t−k−1), S̄(t−k−1) = 0] = γ_0 + γ_1′ Ā(t−k−1) + γ_2′ C̄(t−k−1)`, and form the cumulative censoring weight `W_{s(t)} = Π_{k=0}^{t} P[S(t−k) = 0 | S̄(t−k−1) = 0] / P[S(t−k) = 0 | S̄(t−k−1) = 0, Ā(t−k−1), C̄(t−k−1)]`. For Diagnostic 2a the **final weight is the product of the cumulative censoring weight and the exposure weight** (Table 1: `W_{as(t−k)} = W_{a(t−k)} × W_{s(t)}`). The **censoring weight numerators do not condition on prior exposure** "because doing so could reintroduce selection-bias via paths like in Figure 1c". The exposure model is fit among the uncensored at `t − k`; the censoring models among those present at `t − k − 1`; the final metric uses those uncensored at `t`. The censoring weight can be omitted "when investigators artificially censor observations based on their exposure history before time t − k to focus Diagnostic 2 on specific regimes (when that is the only censoring mechanism)"; "it seems prudent to incorporate it whenever censoring is informative of future covariates". Requires no deterministically censored strata.

## 5. The plots (Figures 2 to 6)

The paper proposes **trellised plots** (Becker, Cleveland and Shyu 1996, "The visual design and control of trellis display"), one panel per combination of times, with **dots for each pattern of exposure history**.

- **Figure 2, Diagnostic 1.** Rows are **exposure measurement times**, columns are **covariate measurement times**. Each subplot shows the balance of covariates (`L, M, N, O, P`) at time `t − k` across `A = 1` versus `A = 0` at time `t`, one dot per exposure history pattern through `t − 1`. When every dot in a horizontal plane lines up at zero, that exposure measurement is not confounded by that covariate. Example finding: imbalance largest for the most recent covariates, decaying with distance.
- **Figure 4, Diagnostic 2a.** Rows are **covariate measurement times**, columns are **exposure times**; balance of `C(t)` across `A(t − k)`, one dot per history pattern through `t − k − 1`. For Diagnostic 2b the plot is per propensity-score stratum and the dots do not represent a history.
- **Figure 5, Diagnostic 3.** Balance at exposure time `t = 2` under five weighting scenarios: (a) correct exposure model; (b) misspecified exposure model (only recent covariates, no interactions); (c) correct model with random positivity violations, untruncated weights; (d) the same truncated at the 1st and 99th percentiles; (e) truncated at the 10th and 90th percentiles. Scenarios (b) to (d) show residual imbalance.
- **Figure 6, Diagnostic 1 summary.** The metric averaged over exposure history, time, and **segments of distance** (panels indexed by distance range), among the uncensored; with censoring the diagnostic "should be repeated to assess statistical exogeneity for censoring at time t" (eFigure 5).
- **Figure 1** (three causal DAGs for the simulation) and **Figure 3** (DAGs for exposure-covariate feedback) are explanatory, not diagnostics.
- **eFigures 1 to 6** (the DAG stratifications, eFigure 2 for Diagnostic 3, eFigure 3 for censored Diagnostic 2, eFigure 4 for the average over time by distance, eFigure 5 for censoring exogeneity, eFigure 6 on covariate selection) were **not obtained**.
- With many measurement times the paper suggests reporting "metrics for selected times or ... averages over person-time" (Diagnostic 1 text).
- **The simulated example (not an application).** A binary exposure `A(t)` randomized at baseline, five binary covariates `L, M, N, O, P`, an unmeasured `U`, censoring `S(t)`, `t = 0, 1, 2`, order `S, C, A` within a time; no outcome simulated.

## 6. What the paper defers to the eAppendix (not read)

- Extension to **multivariate time-varying exposures** (of which multivariate point exposures are a special case), including censoring treated as a second exposure.
- **Regime-specific diagnostics:** articulate contrasts between specific exposure regimes and "artificially censor observations once their exposure history becomes incompatible with them" (Discussion).
- **Bias metrics** that "incorporate empirical data on the covariate-outcome relationship" (Overview; Discussion says "Diagnostics 1 and 3 can be modified to incorporate empirical data on this relationship"), in place of a pure mean difference.
- The **parametric g-formula** analogue of Diagnostic 3.
- Details of the example simulation and eTable 1 (the multivariate formulae with censoring).

## 7. Stated limits and conditions

- Balance is on **marginal covariate means**: "It does not measure bias at the covariate level or in aggregate", "does not account for covariate-covariate correlations", "the joint distribution of measured covariates can still suffer imbalance even though the marginal means are balanced" (stricter balance definitions are mentioned, citing Imbens and Rubin 2015). Unmeasured confounding, unmeasured selection bias and measurement error "may still go undetected".
- **Positivity:** "Diagnostics need only be estimated at times when there is exposure variation given exposure history. When no one follows a regime of interest, though, this represents a fundamental positivity violation." Problems also arise with left-censoring or an unclear start of exposure regimes. Sparse data: "Future work could explore alternative implementations for sparse data that leverage functions of exposure history through modeling."
- Diagnostic 2 is "most interpretable when investigators are diagnosing covariate history sufficient enough to support exchangeability assumptions" (Figure 3 caption): otherwise it also picks up unmeasured confounding.
- Weights are assumed correctly specified for Diagnostics 2a and 3 to isolate residual confounding or feedback; the weight models need to include covariates that block all backdoor paths to the outcome.
- The diagnostics are meant to be applied **after** choosing covariates; "each imbalance for Diagnostics 1 and 3 is to be addressed unless one's assumptions involve a series of bias cancellations. Any imbalance for Diagnostic 2 would call for using g-methods".

## 8. [derivation] Notes for X103

- **Only Diagnostic 1 and 3 are balance of prior covariates across the current exposure within exposure-history strata; Diagnostic 2 reverses the direction (later covariate across earlier exposure).** The diagnostics' row and column roles swap in Figures 2 and 4 accordingly.
- **The history stratum matters.** The unit of display is "exposure history pattern" (a dot per observed pattern); for long follow-up the number of patterns explodes, which is why the paper averages by `N`-weighted standardization (Table 2) or suggests regression with a summary of history `H(τ)`. The paper does not define a coarsened history summary.
- **Whether the metrics apply to a continuous-time hazard TMLE, to a cross-fitted nuisance, or to propensity weights from a TMLE clever covariate** is not addressed: the paper is about inverse-probability-weighted marginal structural models and the parametric g-formula, with discrete measurement times.
- **Not read:** the eAppendix, the video abstract, the author's R code, the journal's typeset article.
