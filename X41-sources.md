# X41 source answers (research session on Eric's machine, relayed 2026-10-14 19:09)

Files on Eric's machine: cleverly-references\x41. Use only these locators in docs.

| q | source | locator to cite | what it supports | caveat |
| --- | --- | --- | --- | --- |
| C1 | Bang and Robins (2005), *Biometrics* 61(4):962-972 (pages 962-972, not 973) | Section 3, p. 966 (missing-data ICE: H_K = E(H_{K+1} given C >= K+1, L_K), ..., psi = E(H_1)); Section 4, p. 969, algorithm steps 1-5 (causal form, "under sequential ignorability, H_m(beta) ... equals E{T_{m+1}(beta) given L_m, A_m}") | the ICE recursion | no equation number; causal form is stated for an MSM parameter, the plain g-formula is a special case |
| C2 | Robins, Hernán and Brumback (2000), *Epidemiology* 11(5):550-560 | stabilized weights: section 6.1, p. 554; time-varying: section 7, p. 555, eq. (14); estimates section 8, eq. (17) | stabilized weights for IPW | normalization (Hajek vs n) is never discussed. Do not attribute a Hajek formula to this paper. Hajek in X41 rests on ltmle CalcIPTW (read first-hand) and the delta method |
| C3 | Stefanski and Boos (2002), *Am Stat* 56(1):29-38 | read as preprint "The Calculus of M-Estimation" (NCSU Mimeo 2528, 2001): section 2, eqs. (5), (6), (8), (10); stacking section 1, p. 3; nonsmooth psi section 4 eq. (11) | the stacked sandwich A^-1 B A^-T; conditions iid, smooth psi, fixed dimension, unique root | published page/eq numbers unverified: cite "Section 2" only |
| C4 | Lunceford and Davidian (2004), *Stat Med* 23(19):2937-2960 | section 3.1, p. 2945, eqs. (13)-(16) | with an ML-estimated correct parametric propensity, Sigma_IPW = Sigma*_IPW - H^T E^-1 H (PSD subtraction): the fixed-propensity variance is conservative | point treatment, correctly specified model, IPW1-IPW3 |
| C5 | Ertefaie, Hejazi and van der Laan (2023), *Biometrics* 79(2):1029-1041 (PMC9840713) | section 3, Theorem 1; condition (4), assumptions 1-2; cross-fitted version supplement Theorem 2 | undersmoothed HAL IPW is asymptotically linear | single time point only, binary A, E(Y^1). So F32's missing result is real: no longitudinal theorem |
