# X131 source read: Haider, Hoehn, Davis and Greiner on D-calibration

Local research session on Eric's machine. **[derivation]** marks this session's own reasoning or
computation; every other statement is read from the named source.

**Published.** Haider, Hoehn, Davis and Greiner, "Effective Ways to Build and Evaluate Individual
Survival Distributions", *Journal of Machine Learning Research* 21(85):1-63 (2020; submitted 11/18,
published 6/20; the arXiv record gives the reference as "JMLR Volume 21 (2020) 18-772").
arXiv:1811.11347 has one version, **v1 of 28 Nov 2018**.

**Both versions were read.** The arXiv v1 PDF (60 pages) and the JMLR PDF (63 pages, from
`jmlr.org/papers/volume21/18-772/18-772.pdf`, open access) are in
`cleverly-references\X131\`. The two differ in numbering and in some statements; the JMLR text is
the one to cite. Section 3.5, Appendix B.5 and the two result tables were read in full in both. The
rest of the paper (Concordance, L1-loss, Brier score, the other appendices) was searched for
censoring and calibration statements only. Locators below are JMLR pages.

The scope file (`rows/X131/scope.md`) cites v1 numbering. The table maps it.

## Locators

| scope.md (arXiv v1) | JMLR | page |
| --- | --- | --- |
| sec. 3.5, eqs (9)-(11) | Section 3.5, eqs (9)-(11) | 17-18 |
| eq (12) | Section 3.5.1, eq (12) | 19 |
| "Pearson's chi-squared test" in sec. 3.5 | Section 3.5.1; the statistic and degrees of freedom are in **Algorithm 2**, Appendix B.5 (v1 has no algorithm and states no degrees of freedom) | 19, 48 |
| App. B.5 eqs (24)-(26) | App. B.5 eqs **(21)-(23)** | 47 |
| Lemma 1 | **Lemma B.2** | 45-46 |
| Thm. B.2 | **Theorem B.3** | 49 (statement), 50-51 (proof) |
| Lemma 2 | **Lemma B.4** (Kaplan-Meier) | 52 |
| Prop. B.3 | **Proposition B.6** (v1 has no counterpart of the new Proposition B.5, D-calibration against the integrated Brier score) | after 52 |
| Table 6 | **Table 7** | 31 |
| `c` independent of `d` (sec. 2) | the same sentence in Section 2 (p. 5) and **a conditional form in App. B.5** (below) | 5, 46 |

## What the paper defines

**The measure** (Section 3.5, p. 17-19). Each patient has a true survival function `S(t | x_i)`, a
death time `d_i`, a censoring time `c_i`, `t_i = min{d_i, c_i}` and `δ_i = I[d_i ≤ c_i]` (Section 2,
p. 5). For a model with curves `Ŝ(· | x)`, the D-calibration set of uncensored patients whose time of
death lands in `[a, b]` of the model's own survival probabilities is `D_Θ([a,b]) = {i : δ_i = 1,
Ŝ_Θ(d_i | x_i) ∈ [a,b]}` (eqs (9), (12)). A calibrated model gives `|D_Θ([a,b])| / |D| ≈ b - a` (eq
(11)): the values `Ŝ_i(d_i | x_i)` are uniform on `[0, 1]`. The text asks whether each of 10 buckets
holds about 10% of patients.

**Why uniform** (Lemma B.2, p. 45-46). The probability integral transform: for the true continuous
`S`, `S(d_i | x_i) ~ U(0, 1)`.

**Censored rows** (App. B.5, pp. 46-47). The paper assumes "censoring time is independent of death
time, `c_i ⊥ d_i | x_i`" (p. 46; in Section 2, p. 5, the sentence is the unconditional "we follow the
standard convention that `d_i` and `c_i` are assumed independent"). A row censored at `c_i` has
`S(d_i) ≤ S(c_i)`, so its death-time probability is uniform on `[0, S(c_i)]`. With `B` buckets of
width `W = 1/B` indexed from the lowest survival probability up, bucket `j` holds `[(j-1)W, jW)`.
A censored row with `S(c_i)` in bucket `j*` spreads unit mass as:

- bucket `j*`: `(S(c_i) - (j*-1)W) / S(c_i)`;
- every bucket below it: `W / S(c_i)`.

The mass sums to one. A row with `d_i = c_i` counts as an event (p. 47). Observed bucket mass is
`b_k = (1/|V|) Σ_i [ I(S(d_i) ∈ I_k, d_i ≤ c_i) + (S(c_i) - p_k)/S(c_i) · I(S(c_i) ∈ I_k, c_i < d_i) +
(p_{k+1} - p_k)/S(c_i) · I(S(c_i) ≥ p_{k+1}, c_i < d_i) ]` (eqs (21)-(23), p. 47; v1 (24)-(26)).

**The test** (Algorithm 2, p. 48). Floor `s_i = max{Ŝ(e_i | x_i), 1e-5}` (`e_i` the observed time),
bucket `j* = ⌈10 s_i⌉`; an event adds 1 to bucket `j*`; a censored row adds `1/(10 s_i)` to each
bucket `k < j*` and `1 - (j*-1)/(10 s_i)` to bucket `j*`; the statistic is
`s = (10/n) Σ_j (b_j - n/10)^2`, where `b_j` here are the accumulated counts (so this is Pearson's
statistic with expected count `n/10`), and the p-value is read
from `χ²_9`, "B - 1 degrees of freedom", with success at `p > p*`. Table 9 (p. 49) lists the six
cases of `(δ_i, Ŝ(d_i), Ŝ(c_i))` and the weight each adds.

**Theorem B.3** (p. 49-51). If the true `S(· | ·)` is strictly monotonically decreasing, then
`E[b_k] = p_{k+1} - p_k` for every bucket. The proof reduces `d_i ≤ c_i` to `S_d ≥ S_c`, uses
`S_d ~ U(0,1)` and the independence of `S_c` and `S_d`, and the notation drops the conditioning on
`x_i` (footnote 23, p. 46). It uses no distributional assumption on `S_c` ("As the censoring distribution
is unknown", p. 51). The text after the proof says the strict monotonicity is needed because
flat parts of the curve put mass on `S(c_i) = S(d_i)` with `c_i ≠ d_i`, which makes the terms fail to
cancel, "leaving us with non-equivalent proportions within each bucket" (p. 52).

**Corollary and Lemma B.4** (p. 52). All consistent estimators of the true survival distribution
are D-calibrated if the truth is strictly monotone. With i.i.d. times, Kaplan-Meier is uniformly
consistent, so "the Kaplan-Meier distribution is asymptotically D-calibrated". The text then says
"If all of the data was uncensored, we would expect the typical 5% Type I error rate for claiming
p < 0.05 as significant; however, in the presence of censored data, the proportion of patients within
buckets become smoothed, boosting the p-value" (p. 52).

**Stated weakness** (footnote 24, p. 47). If `N_0` patients are censored at time 0, every bucket gets
`N_0/B`; if `N_0` is large relative to `n`, the buckets look uniform "no matter how the other
patients are distributed", so a model based on heavily time-0 censored data passes.

**Out-of-fold use** (Section 4.1, p. 26). The curves are 5-fold cross-validated predictions
(each patient's curve comes from a model fitted on the other 4/5, Figure 9 footnote 16, p. 19). The
p-values are not averaged over folds: "we combined the predicted survival curves from all
cross-validation folds for a single evaluation, and report the resulting p-value."

**Results** (Table 7, p. 31; v1 Table 6 has identical numbers). p-values for D-calibration, by data
set (% censored: GBM 17.2, GLI 44.3, Nacd-Col 51.9, NACD 36.6, READ 84.1, BRCA 86.2, DBCD 73.2,
DLBCL 42.5):

| model | GBM | GLI | Nacd-Col | NACD | READ | BRCA | DBCD | DLBCL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| km | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| aft | 0.000 | 0.017 | 0.290 | 0.000 | 0.807 | 0.988 | 0.000 | 0.000 |
| cox-kp | 0.046 | 0.049 | 0.107 | 0.000 | 0.939 | 0.995 | - | - |
| coxen-kp | 0.447 | 0.128 | 0.691 | 0.000 | 1.000 | 1.000 | 0.430 | 0.758 |
| rsf-km | 0.000 | 0.000 | 0.403 | 0.000 | 0.974 | 0.757 | 0.911 | 0.574 |
| mtlr | 0.688 | 0.883 | 0.656 | 0.411 | 1.000 | 0.995 | 0.994 | 0.755 |

Every model passes both of the two data sets with more than 80% censoring. `km` has `p = 1.000`
on all eight, including GBM at 17% censoring.

## What the paper does not cover

- **Competing risks, per-cause curves and time-varying covariates.** The model is one `x` known at
  entry (Section 2, footnote 2, p. 5); the right-censored all-cause setting only. Nothing defines a
  cause-specific censored PIT.
- **Step or tied curves.** Theorem B.3 assumes a strictly decreasing true curve. The paper's fitted
  curves are step functions (Cox, `rsf-km`, Kaplan-Meier); it does not say how ties between `S(d_i)`
  and `S(c_i)` or flat stretches are handled beyond the equivalence `d ≤ c ⇔ S(d) ≥ S(c)`. Algorithm
  2 reads `e_i` and `δ_i`, not a comparison of `S` values.
- **The null distribution of the statistic with censoring.** Theorem B.3 gives the **mean** of each
  `b_k`. The paper applies the plain Pearson statistic with `χ²_9` to fractional counts and does not
  derive its null law or its variance.
- **Local calibration.** The test is global in `x` and in time. The paper does not discuss a model
  that equals the true law given a reduction of the covariates.
- **A zero survival value for a censored row.** Algorithm 2 floors `s_i` at `1e-5`; the text does not
  discuss what the floor does to the weight `1 / (10 s_i)` of a late-censored row.

## Checks run here (**[derivation]**)

**1. The mean result holds given `x`, which the published text already states.** For fixed `x`, let
`U = S(d | x)`, uniform on `[0,1]` under the true law, and `V = S(c | x)` independent of `U`
given `x` (conditional independence). Conditional on `V = v`, the three terms contribute:
`v ≤ p_k`: `P(U ∈ I_k) = Δ`; `v ∈ I_k`: `P(U ∈ [v, p_{k+1})) + (v - p_k)/v · P(U < v) = (p_{k+1} - v) +
(v - p_k) = Δ`; `v ≥ p_{k+1}`: `Δ/v · P(U < v) = Δ`, where `Δ = p_{k+1} - p_k`. So the conditional mean
is `Δ` for every `v` and `x`, and the unconditional mean follows. This needs only `U ~ U(0,1)` and
independence of `V` from `U` given `x`; no assumption on the censoring law, and the censoring law may
depend on `x`. **The scope file's "this row extends that to independence given `x`, its own
(straightforward) extension" should read: the published appendix states the conditional assumption,
and the proof is pointwise in `x`.** The preprint's unconditional statement was the version scope.md
cited.

**2. Bin means under covariate-dependent censoring** (`rows/X131/dcal_bin_means.py`). Event time
exponential with rate `exp(0.5 x)`, `x ~ N(0,1)`; censoring exponential with rate `exp(x)`
(strongly `x`-dependent, 50% censored), `n = 400,000`, true curves. The ten bin masses are
0.1001, 0.1001, 0.1004, 0.1003, 0.1006, 0.0994, 0.1002, 0.1004, 0.0992, 0.0994 (every one within
0.0008 of 0.1). A model that ignores `x` (marginal exponential) under the same censoring gives
0.1194, 0.0992, 0.0947, 0.0924, 0.0913, 0.0917, 0.0937, 0.0973, 0.1038, 0.1166, a clear U shape.

**3. Algorithm 2's Pearson test is conservative on the correct law** (`rows/X131/dcal_false_alarm.py`).
Same event law, true curves, censoring exponential with rate `r exp(0.5 x)`, 2000 replications per
cell, the paper's statistic with `χ²_9`. The rate of `p < 0.05`:

| censored fraction | n = 200 | n = 1000 |
| --- | --- | --- |
| 0 (none) | 0.046 | 0.051 |
| about 0.17 | 0.016 | 0.023 |
| about 0.33 | 0.007 | 0.005 |
| about 0.51 | 0.002 | 0.002 |
| about 0.78 | 0.000 | 0.000 |
| about 0.92 | 0.000 | 0.000 |

With all rows uncensored the nominal 5% holds. With 17% censoring it is about 2%; at 50% it is 0.2%.
This is the paper's own remark ("boosting the p-value", p. 52) made quantitative, and it matches
Table 7: `km`'s `p = 1.000` on every data set and every model passing at 84% and 86% censoring. It is
the kind of false-alarm cell the X131 validation study reads for its own test. **A censored PIT test built on Algorithm
2's `χ²_9` has size well below 5% on the correct law and loses power as censoring grows.** A Wald test
of the vector of per-row contributions against `1/B` on its empirical covariance (the Part A proposal
in scope.md) does not use the multinomial variance that is wrong here, so the check above is a
reason for it, not against it.

## What this changes in scope.md

1. The numbering (table above): Part A's citations move to JMLR eqs (21)-(23), Theorem B.3, Algorithm
   2 and Lemma B.4. The scope's "Haider et al.'s Pearson df does not hold once censored rows
   contribute fractions" is confirmed by check 3 and not by any statement in the paper, which uses
   `χ²_9` without comment.
2. The conditional-independence extension is already in the published appendix (check 1 re-derives it).
3. The scope's "Ties follow Haider et al.'s convention (`d = c` counts as an event)" is p. 47 and
   Section 2; the paper gives no further tie or step-curve rule, so the part's own rule stands.
4. The "what it cannot show" sentence ("heavy early censoring makes any model look calibrated") is
   footnote 24 (time-0 censoring) plus p. 52 (smoothed bins) and Table 7 (READ, BRCA). Check 3
   shows the mechanism is general censoring, not only early censoring: the test loses power as the
   censored fraction grows, on a correct law.
5. The `1e-5` floor of Algorithm 2 is a rule the part's plan has to take a position on (a floor, a
   refusal, or a randomized PIT within a step); the source gives the floor and nothing else.

## Not obtained

- Andres et al. (2018, *PLoS ONE* 13(3):e0193523), which JMLR p. 17 names as the source of
  D-calibration. Not read; this session does not know whether it defines the censored weights or
  only the uncensored measure.
- The JMLR sections other than 3.5, Appendix B.5, Table 7 and Section 4.1's evaluation paragraph.
