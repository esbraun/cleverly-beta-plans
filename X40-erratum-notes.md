# X40: Williams and Díaz (2025) erratum, as read

Read in full on 2026-10-14 by a local research session on Eric's machine (open copy PMC13155344),
relayed by the coordinator. Not read first-hand by a cloud session.

Citation: Williams N, Díaz I. Errata to: "lmtp: An R Package for Estimating the Causal Effects of
Modified Treatment Policies". Observational Studies 11(3):365-367 (2025).
doi:10.1353/obs.2025.a973072. It corrects Obs Stud 9(2):103-122 (2023), doi:10.1353/obs.2023.0019.

What it corrects: only the identification assumptions. Abstract: "The published version of the
article contains an error in the assumptions required for identification. Below, we reproduce the
corresponding section, underlining the sentences that have been corrected." The reproduced
Section 2.2 "Identification" underlines:

1. "Briefly, the following assumptions must hold" (the original said "standard assumptions").
2. Assumption 2 is renamed "Strong Exchangeability":
   A_t ⊥⊥ Y(ā_t, d_{t+1}(A_{t+1}(ā_t), H_{t+1}(ā_t))) | H_t for all ā_t ∈ supp Ā_t and t ∈ {1,…,τ}.
   The original (2023 paper, Section 2.3, p. 106): "Exchangeability: A_t ⊥ Y(ā) | H_t for all
   ā ∈ supp Ā and t ∈ {1,…,τ}".
3. "The strong exchangeability assumption is a stronger version of the assumption commonly
   referred to no unmeasured confounding; it is satisfied if all common causes of the exposure,
   outcome, and future covariates and exposures are measured and adjusted for." The original
   required only the common causes "of the exposure and outcome".

Unchanged: consistency (Assumption 1), positivity (Assumption 3), and the sequential-regression
formula (2) with θ = E[m_1(A_1^d, L_1)].

Relation to JASA Theorem 1: the erratum cites Díaz et al. (JASA) as the technical source but does
not name Theorem 1. JASA Theorem 1(ii) identifies θ_lmtp (an MTP depending on the natural value of
treatment) under positivity plus "strong sequential randomization",
U_{A,t} ⊥⊥ (U_{L,t+1}, U_{A,t+1}) | H_t. The weaker "standard sequential randomization",
U_{A,t} ⊥⊥ U_{L,t+1} | H_t, identifies only θ_lmtp-si (Theorem 1(i)). The erratum's strong
exchangeability is the potential-outcome form of the strong condition.

Version caveat: the published JASA 118(542) is paywalled from Eric's machine too. The research
session read arXiv:2006.01366v4 (6 Jul 2021, Section 3, Assumptions 1-3 and Theorem 1). The
cloud plan reviewer read the published JASA paper and places Assumptions 1-3 and Theorem 1 on
p. 849 (X40-plan-review.md).
