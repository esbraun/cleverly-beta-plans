# X151 sources 1: cluster-robust variance under unequal cluster sizes

Read first-hand in the cloud on 2026-12-06 (arXiv and the authors' working-paper PDFs were
reachable), for the X151-F1 fix plan. Notation: n rows, G clusters of sizes n_g.

| source | what it states | where |
| --- | --- | --- |
| Hansen and Lee (2019), "Asymptotic theory for clustered samples", J. Econometrics 210(2), arXiv 1902.01497 | Assumption 1, max_g n_g/n -> 0, is **necessary** for the WLLN of a clustered mean under arbitrary within-cluster dependence ("Otherwise a single cluster could dominate the sample average"), and is equivalent to sum_g n_g^2 / n^2 -> 0 | Section 2, Assumption 1, Theorem 1 and the text after eq. (4) |
| same | the CLT (Theorem 2) and the consistency of the cluster-robust variance (Theorems 3 and 4, the latter for a common mean, `Omega_hat = n^-1 sum_g X_g X_g' - n^-1 sum_g n_g^2 Xbar Xbar'`) need Assumption 2: (sum_g n_g^r / n)^(2/r) <= C and **max_g n_g^2 / n -> 0** | Section 3, Assumption 2, Theorems 2 to 4 |
| Djogbenou, MacKinnon and Nielsen (2019), "Asymptotic theory and wild bootstrap inference with clustered errors", J. Econometrics 212(2); CREATES RP 2019-05 | one cluster holding half the rows violates their Assumption 3; the CRVE t-test's rejection rate then **rises** with G (Figure 3, N_1/N = 0.5, G = 11 to 201); "With extreme heterogeneity, it may be impossible" to get reliable inference; "especially when [the effective number of clusters] is small in absolute value (say, less than 30), asymptotic inference cannot be expected to work well" | Section 5 (Figure 3 experiments), Conclusion |
| MacKinnon, Nielsen and Webb (2023), "Cluster-robust inference: a guide to empirical practice", J. Econometrics 232(2), arXiv 2205.03285 | their eq. (26) (from DMN): "we cannot allow a single cluster to dominate the sample, in the sense that its size is proportional to N"; with uncorrelated scores the largest cluster must grow slower than N^(1/2), under a random-effects model slower than N; "half the sample in one large cluster": rejection approaches 50% at the 5% level at G = 201; recommends reporting G*, which is always below G | Sections 4.1 (after eq. 26), 4.3, 7 (eq. 39 and after) |
| Carter, Schnepel and Steigerwald (2017), "Asymptotic behavior of a t-test robust to cluster heterogeneity", REStat 99(4) (authors' PDF) | the effective number of clusters G* = G / (1 + Gamma), Gamma the squared coefficient of variation of the cluster components gamma_g = a'(X'X)^-1 X_g' Omega_g X_g (X'X)^-1 a; "It is the effective number of clusters that governs inference: If the effective number of clusters is large, then Gaussian critical values are appropriate"; the feasible G*_A sets Omega_g to a matrix of ones (conservative); with G* "well below 20" CRVE SEs are biased down and rejection reaches 30% at 5% | Sections 1 and 3, Lemma 1 |

## What follows for the fix (derived here, not read)

- For the influence-curve variance of a mean-type target the "regressor" is the constant, so
  gamma_g is proportional to n_g^2 with Omega_g a matrix of ones (CSS's feasible G*_A) and to
  n_g with Omega_g the identity (G*(0), MNW Section 7). Then G*(0) = G / (1 + CV^2(n_g)) =
  n^2 / sum_g n_g^2, the Kish-type effective count J_eff of S1, with weight mass in place of n_g on a
  weighted fit. Hansen and Lee's condition sum_g n_g^2 / n^2 -> 0 is J_eff -> infinity.
- No source gives a finite threshold with a theorem behind it. DMN's "less than 30" and CSS's
  "well below 20" are simulation conventions, as the package's own count floors (10 and 40) are.
