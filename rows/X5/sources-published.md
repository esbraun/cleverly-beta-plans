# X5 sources: published-version locators

Local research session on Eric's machine, 2026-11-28, for the locators `rows/X5/sources.md` could
not give. **[derivation]** marks this session's own reasoning.

## What was read

| id | published source | read? |
| --- | --- | --- |
| [1] | Díaz, Hejazi, Rudolph and van der Laan, Biometrika 108(3):627-641 (2021), doi:10.1093/biomet/asaa085 | **no**. Oxford Academic answers "You do not currently have access to this article" (HTTP 403). No PMC copy and no open published copy exists (OpenAlex lists only the arXiv preprint) |
| [2] | Hejazi, van der Laan, Rudolph and Díaz, Biostatistics 24(3):686-707 (2023), doi:10.1093/biostatistics/kxac002 | **yes**: published PDF and supplement `kxac002_supplementary_data.pdf` (dated 7 Jan 2022), via PMC10345989 |

**So every [1] locator stays an arXiv:1912.09936v2 locator.** Nothing here says whether the
published Biometrika text differs. Eric, or anyone with Oxford access, would have to supply the
article and its supplement.

## [2] Locator map (arXiv:2009.06203v4 to published)

| arXiv v4 | published | page |
| --- | --- | --- |
| Assumption A1 (piecewise smooth invertibility), same words | A1 | 690 |
| Assumptions A2-A6 | A2-A6, Section 2.3 | 693 |
| Theorem 1 (identification), eqs. (6)-(7) | **Theorem 2.1**, eqs. (2.6)-(2.7) | 693-694 |
| eq. (4), exponential tilt | eq. (2.4) | |
| eq. (8), auxiliary nuisances u, v, s | eq. (3.8) | 694 |
| Theorem 2 (EIF), eqs. (9)-(12) | **Theorem 3.1**, eqs. (3.9)-(3.12) | 695 |
| Lemma 1 (MTP score), eqs. (13)-(14) | **Lemma 3.2**, eqs. (3.13)-(3.14) | 695 |
| Lemma 2 (exponential tilt score), eqs. (15)-(16) | **Lemma 3.3**, eqs. (3.15)-(3.16) | 695 |
| Lemma 3 (IPSI EIF), eq. (17) | **Lemma 3.4**, eq. (3.17) | 696 |
| Lemma 4 (low-dimensional L), eq. (18) | **Lemma 3.5**, eq. (3.18) | 696 |
| Lemma 5 (multiple robustness, MTP), Table 1 | **Lemma 3.6**, Table 1 | 697 |
| Lemma 6 (multiple robustness, tilt) | **Lemma 3.7** | 698 |
| eq. (19), one-step | eq. (4.19) | 698 |
| Theorem 3 (one-step), conditions C1-C4 | **Theorem 4.1**, C1-C4 | 698-699 |
| eqs. (20)-(21), TMLE | eqs. (4.20)-(4.21) | 699-700 |
| Theorem 4 (TML estimator) | **Theorem 4.2** | 700 |
| Supplement S4, TMLE algorithm | Supplement S4 | |
| Supplement S5, S6 (proofs of Theorems 3, 4) | S5, S6 (proofs of Theorems 4.1, 4.2) | |
| Supplement S7, Lemmas S1 and S2 | S7, Lemmas S1 and S2 | |

Page numbers were taken from the page holding each heading; a statement can run on to the next.

## [2] Differences of substance

**None found in what was compared.** The comparison covered, by reading the two texts side by
side: Section 2.3 and Theorem 2.1; Theorem 3.1 and Lemmas 3.2 to 3.5; Section 3's robustness
discussion; Section 4 with Theorems 4.1 and 4.2; and supplement S4. Table 1 and Lemma S2 were
also compared as page images and are identical. The differences seen are numbering
(section-based in print) and cross-references.

- Theorem 4.1 conditions, same in both:
  (C1) the EIF and its estimate are bounded;
  (C2) ‖m̂ − m‖{‖ĝ − g‖ + ‖ê − e‖ + ‖d̂ − d‖} = o_P(n^{−1/2}),
  ‖ĝ − g‖{‖ū̂ − ū‖ + ‖q̂ − q‖} = o_P(n^{−1/2}),
  ‖b̂ − b‖{‖v̂ − v‖ + ‖ŝ − s‖} = o_P(n^{−1/2});
  (C3) a piecewise smooth invertible MTP, or (C4) exponential tilting with
  P{∫(ĝ − g) dκ}² = o_P(n^{−1/2}).
- Theorem 4.2 needs (C1), (C2) and one of (C3), (C4).
- Supplement S4 has the same five steps: initialise; covariates H_D, H_I, K_D, K_I, M_D, M_I;
  logistic tilting of m, b and g; then the intercept-plus-covariate tilt of ū with
  J = g̃_δ/g̃; then the plug-ins. Section 4.2 says the tilting regressions are iterated until the
  estimating equations (4.20) hold up to o_P(n^{−1/2}).

## Not compared

Section 1, Section 2.1-2.2 beyond A1, the application, the simulations, and the proofs in S2, S3,
S5 and S6.
