# RM43 reference checks by the local research session (2026-10-14)

Relayed by the coordinator; source files on Eric's machine in cleverly-references\rm43.

1. Schnitzer, Sango, Ferreira Guerra and van der Laan (2020), Biometrics 76(1):145-157,
   doi:10.1111/biom.13135. NOT VERIFIED: paywalled, abstract only. Do not cite locators. Keep F5 C7
   with "first-hand read pending".
2. Wang, Park, Small and Li (2024), JASA 119(548):2959-2971, doi:10.1080/01621459.2023.2289693,
   arXiv:2210.07324. Remark 3 is in Section 4.2 (v3 and the NIHMS accepted manuscript PMC11795269).
   The accepted manuscript adds the m = 100 / m = 20 recommendation; arXiv v3 gives no counts. The
   package's "about 20 vs about 100" matches the JASA accepted manuscript. Cite PMC11795269.
3. VanderWeele (2010), Epidemiology 21(4):540-551, PMC4231822. Theorem 1 ("Sensitivity Analysis for
   Controlled Direct effects", proof Appendix 2) assumes Y_am indep A | C and Y_am indep M | A, C, U:
   U confounds only the M-Y relation. Appendix 1 gives the risk-ratio bias for binary U with constant
   gamma. So it is context for X49, not its base (X49's bias split is the package's own identity and
   allows U to confound A too).
4. Coyle and van der Laan (2018), "Targeted Bootstrap", ch. 28, pp. 523-539 (paywalled). Read via
   Coyle's 2017 Berkeley dissertation (escholarship 9kh0b9vm), ch. 1 Section 1.4 and Appendix A
   (thesis numbering). Model-based bootstrap from the targeted fit P~_n; Super Learner and TMLE
   refitted and retargeted on each sample; centred at psi(P~_n). Theorem 9 (App. A.3): efficient
   score solved to o_P(1/n), the remainder negligible, a uniform Donsker class, L2 convergence of D*;
   conclusion sqrt(n)(psi(P*_n#) - psi(P~_n)) => N(0, sigma^2(P0)). Treatment-specific mean: Lemma 2
   and Corollary 1 (o_P(n^-1/4) rates under P~_n, positivity, bounded sectional variation).
   "Consistent for the first two moments". Readiness: published support (dissertation; chapter not read).
5. PMC8536652 is Stensrud, Hernan, Tchetgen Tchetgen, Robins, Didelez and Young (2021), Lifetime
   Data Analysis 27(4):588-631, doi:10.1007/s10985-021-09530-8, the published arXiv:2004.14824.
   arXiv Section 7.2 Eq. (19) is published Section 6.2 Eq. (19), with notation L_{Y,k}/L_{D,k} and
   the survival factor conditioning on Lbar_{j-1}. Cite LIDA 2021 Section 6.2, Eq. (19). Censoring
   is published Section 6.3.
