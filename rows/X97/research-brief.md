# X97 source-read brief (for the local research session)

Cloud sessions cannot reach paper hosts. Read each source first-hand, cite the published (DOI)
version with locators you read (say so where only a preprint exists), and land the notes as
`rows/X97/sources.md` on plans main through a plans PR from your own branch. For each source say
whether its estimator or selector is a TMLE or EP form (TMLE-first rule, `guide/science.md`).

## Why

X97 adds two things to cleverly's conditional-effect tools:

- **(B)** a paired risk difference of two external CATE scores, R(s1) - R(s2) with
  R(s) = E[s^2 - 2 s tau], with a Wald interval (`assess_score(compare=)`). Its influence curve is
  the difference of two curves cleverly already ships (van der Laan, Carone and Luedtke,
  arXiv:2402.01972v2, Thm 1, read first-hand in P1-sources.md, now archived: see `archive/INDEX.md`). B needs no new reading; item 7 is
  optional context.
- **(C)** cross-validated selection of the CATE final-stage learner from a finite library by the
  one-step (DR) or EP risk. This is **data-adaptive selection**, which `guide/science.md` forbids
  without a source theorem. Eric (2026-11-11 23:08Z): part C may be dropped if the reading shows
  the method is unreliable. So the central question is whether a published theorem covers it,
  under which conditions, and what the empirical record says.

## Central questions (answer these first, in a short verdict section)

1. Is there a published **oracle inequality for a cross-validated selector** among a finite
   library (fixed K, or K growing polynomially in n) when the **loss depends on nuisances**
   (outcome regression, propensity) that are themselves estimated? State the exact theorem, its
   conditions, and the form of the extra term the estimated nuisance adds: a product of two
   nuisance errors (second order), or linear in one nuisance's error.
2. Which losses does it cover: the DR / one-step pseudo-outcome loss, the EP plug-in loss, the
   R-loss? Must the nuisances be fitted on folds separate from the candidate learners' folds?
3. Does it cover libraries of arbitrary learners (random forests, boosting), or only empirical
   risk minimizers over a class?
4. Does any source give an interval for the risk of the **selected** learner, or for the selected
   CATE curve? (None is expected; say so if none does.)
5. What does the empirical literature report about how reliably these selectors pick a good CATE
   model, and where they fail (weak overlap, small heterogeneity, small n)?

## Sources

| # | source | extract |
| --- | --- | --- |
| 1 | van der Laan and Dudoit (2003), Unified cross-validation methodology for selection among estimators and a general cross-validated adaptive epsilon-net estimator, UC Berkeley Div. Biostat. WP 130 | the finite-sample oracle inequality; whether and how it treats a loss indexed by a nuisance estimated on the training sample; the remainder term |
| 2 | van der Vaart, Dudoit and van der Laan (2006), Oracle inequalities for multi-fold cross validation, Statistics & Decisions 24(3):351-371, doi 10.1524/stnd.2006.24.3.351 | the theorem and conditions (bounded loss, variance condition, library size); any nuisance-dependent loss |
| 3 | Luedtke and van der Laan (2016), Super-learning of an optimal dynamic treatment rule, Int J Biostat 12(1):305-332, doi 10.1515/ijb-2015-0052 | the oracle inequality with a doubly robust loss whose nuisances are estimated; the form of the nuisance remainder; whether it transfers from rule value to CATE (blip) squared-error risk. cleverly already cites this paper for its rule learners |
| 4 | van der Laan, Carone and Luedtke, arXiv:2402.01972v2 (and any published version) | Algorithm 4 (cross-validated sieve size by one-step risk): the "it can be shown" claim in Sec 5.1; any appendix argument; whether a published version adds a theorem |
| 5 | Nie and Wager (2021), Quasi-oracle estimation of heterogeneous treatment effects, Biometrika 108(2):299-319, doi 10.1093/biomet/asaa076 | the R-loss; any model-selection or cross-validation result with estimated nuisances; the excess-risk bound and its nuisance term |
| 6 | Foster and Syrgkanis (2023), Orthogonal statistical learning, Annals of Statistics 51(3):879-908, doi 10.1214/23-AOS2258 | excess-risk bounds for orthogonal losses with estimated nuisances; any result for selection or aggregation over a finite library |
| 7 | Kennedy (2023), Towards optimal doubly robust estimation of heterogeneous causal effects, Electron J Stat 17(2):3008-3049, doi 10.1214/23-EJS2157 | the pseudo-outcome regression oracle inequality (the DR-learner theorem) and whether it covers model selection by held-out pseudo-outcome loss |
| 8 | Schuler, Baiocchi, Tibshirani and Shah (2018), A comparison of methods for model selection when estimating individual treatment effects, arXiv:1804.05146 | which selection criteria were compared, the designs, and the headline findings |
| 9 | Mahajan, Mitliagkas, Neal and Syrgkanis (2024), Empirical analysis of model selection for heterogeneous causal effect estimation, ICLR 2024 (arXiv:2211.01939) | same: criteria, designs, findings, failure modes |
| 10 | Curth and van der Schaar (2023), In search of insights, not magic bullets: towards demystification of the model selection dilemma in heterogeneous treatment effect estimation, ICML 2023 (arXiv:2302.02923) | same, and their argument for when pseudo-outcome selectors are biased toward the learner that shares their nuisance |
| 11 | Alaa and van der Schaar (2019), Validating causal inference models via influence functions, ICML 2019; Saito and Yasui (2020), Counterfactual cross-validation, ICML 2020 | the criterion each proposes, its stated guarantee (consistency, ranking preservation), and conditions |
| 12 | arXiv:2212.10076, the paper causaltune's README links for its energy score | only: does it state any theorem that the energy score is minimized at the true CATE, and under which model? The X97 review rejected the score from the code and a simulation |

## Out of scope

Interval methods for cross-validated test error (for example Bayle et al. 2020) are not needed
unless a source above uses them for the selected CATE.
