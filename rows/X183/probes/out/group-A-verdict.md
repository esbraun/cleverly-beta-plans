# Group A verdict: src/cleverly/datasets/synthetic.py (v0.2.10, 828bb2c7)

| generator/option | keys checked | max \|gap\|/SE | verdict | probe |
|---|---|---|---|---|
| linear_ate (1.5, 2.0) | all pop + att/atc + sample_* | ~0 | pass | p22-p24 |
| nonlinear_ate | all | 1.99 | pass | p22-p24 |
| nonlinear_bounded (beta) | all | 1.54 | pass | p22-p24 |
| weak_overlap (3, 1.5) | all | 1.08 | pass | p22-p24 |
| instrument | all | 0.31 | pass | p22-p24 |
| missing_outcome (s1, s2) | all | 1.94 | pass | p22-p24 |
| missing_outcome_bounded (s1, s2) | all | 1.66 | pass | p22-p24 |
| binary_outcome (rr/or) | all | 1.21 | pass | p22-p24 |
| missing_outcome_binary (rr/or) | all | 1.21 | pass | p22-p24 |
| cde (z=0,1) | all | exact | pass | p22-p25 |
| heterogeneous (1.5, 0.5) | all | 0.81 | pass | p22-p24 |
| clustered gaussian/binomial (k10,k4) | all, hidden latent via RNG replay | 0.83 | pass | p22-p24 |
| multi_arm gaussian/binomial | means, ate, cond. att/atc, reference | 0.7 | pass | p25 |
| shift_dose (default, custom) | all | gap <1e-3 | pass (capped accuracy ~1e-4) | p25, p27 |
| biased_sample | population keys | exact | pass (semantics notes) | p26 |
| incremental_truth | ey_ipsi, ate_ipsi | 2.26 | pass | p26 |
| GENERATORS registry | callable, binary A | n/a | pass | p24 |
| clustered design-effect claims | n/a | n/a | not checked (needs estimator fits) | - |

Precision: DGP.truth max |lib-exact| = 9.8e-6 (p23), supports ~1e-5 claim.

Confirmed discrepancies (brief threshold): none.

Sub-threshold notes:
1. Capped ShiftDGP truth error 1.0e-4 (closed form 0.7761764 vs 0.7760761), 10x the "~1e-5" claim; discontinuous integrand (p27).
2. make_biased_sample: sample_* describe the hidden n_population draw, not the returned rows (sample_ate 1.0196 vs 1.5035 on returned rows); ate_selected is in-sample, n-dependent, lacks sample_ prefix (p26).
3. sample_att/sample_atc are g-weighted, not averages over realised treated rows (p24).
4. Docstring nits: heterogeneous "1.68/0.32" vs 1.6913/0.3087; missing_outcome s1 "three quarters" vs 0.787, s2 "about 0.13" vs 0.146; clustered "contrast 1.0 at every covariate value" is only the conditional mean (true 1+2*w2); truth-cache doc says keyed by name, actually by DGP object; last cluster short when n % cluster_size != 0 (p26, p24).
