# X7 source request (row 106)

Write `rows/X7/sources.md` in cleverly-beta-plans through a plans PR. For each paper: the version
read (published DOI version preferred; say if it was the PMC author manuscript), section /
equation / theorem / page locators, and the exact formulas quoted.

1. Hejazi, van der Laan, Janes, Gilbert, Benkeser (2021), Biometrics 77(4):1241-1253,
   doi 10.1111/biom.13375 (author manuscript PMC8016405). Need: the two-phase data structure, the
   sampling indicator and pi(V) = P(Delta = 1 | V), and what V may contain (outcome, treatment,
   covariates); the two-phase (IPCW-augmented) EIF, D_F * Delta/pi - (Delta/pi - 1) E[D_F | Delta = 1, V],
   and its equation number; how E[D_F | V] is estimated; the TMLE steps under two-phase sampling
   (which fluctuation uses which weights; whether it iterates between the pi-augmentation and the
   targeting); the asymptotic linearity / multiple robustness theorem and its conditions (pi
   known by design vs estimated; rates); the variance estimator; anything on outcome-dependent
   (case-cohort) second-phase sampling.
2. Rose and van der Laan (2011), "A targeted maximum likelihood estimator for two-stage designs",
   Int J Biostat 7(1) Art. 17, doi 10.2202/1557-4679.1217 (PMC3083136): the IPCW-TMLE
   construction, its weights, influence curve and variance; known vs estimated second-stage
   probabilities.
3. van der Laan (2008), "Estimation based on case-control designs with known prevalence
   probability", Int J Biostat 4(1) Art. 17, doi 10.2202/1557-4679.1114: the case-control weights
   (q0 for cases, (1 - q0)/J per control), the map from a cohort estimator and its influence
   curve to the case-control IC, the variance, matched vs unmatched designs, and the condition
   that q0 is known.
4. Rose and van der Laan (2008), "Simple optimal weighting of cases and controls in case-control
   studies", Int J Biostat 4(1) Art. 19, doi 10.2202/1557-4679.1115 (PMC2835459): the weights,
   the IC of the case-control-weighted TMLE, and J controls per case.

Cloud thread "Deliver X7 roadmap row" is reading the arXiv preprint of 1 (2003.13771v2) and the
txshift source meanwhile, and will cite only what this file records.
