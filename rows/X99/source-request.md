# X99 local readings

The cloud gets 403 or a challenge page from bepress, PMC, Europe PMC, core.ac.uk and De Gruyter
(arXiv works). Please read these first-hand and write `rows/X99/sources-local.md` in
cleverly-beta-plans through a plans PR, with page, section and equation locators of the published
version (say when only a working paper was readable).

Purpose: roadmap X99 (a) targets the blip at node t (effect of the node-t treatment given the
history, later treatment held at the reference) as a projection on declared history features. The
working route is the history-adjusted MSM (HA-MSM) projection at node t, estimated by the pooled
longitudinal MSM TMLE run from node t with the node-t history as baseline. These readings decide
whether that route is sourced.

1. van der Laan, Petersen and Joffe (2005), "History-adjusted marginal structural models and
   statically-optimal dynamic treatment regimens", Int J Biostat 1(1) Article 4,
   doi 10.2202/1557-4679.1003 (Berkeley WP 158). Answer:
   (a) the exact definition of the HA-MSM parameter at time j, and whether it is a working-model
       projection (loss, weight h, which history it conditions on);
   (b) whether it conditions on A(j) or only the history before A(j); any stated equivalence with
       an SNMM blip with later treatment at the reference;
   (c) the identification assumptions;
   (d) every influence curve or estimating function given (IPTW, double robust, efficient), copied
       in full, including its terms for later nodes;
   (e) remainder, double-robustness or regularity conditions;
   (f) per-j or pooled over j parameters, and how the variance is formed;
   (g) any targeted (TMLE) or substitution estimator.
2. Petersen and van der Laan, "History-adjusted marginal structural models: optimal treatment
   strategies", Berkeley WP 175 (latest revision). Same (a) to (g); how it differs from item 1.
3. Zheng, Luo and van der Laan (2018), "Marginal structural models with counterfactual effect
   modifiers", Int J Biostat 14(1), doi 10.1515/ijb-2018-0039, PMC6682415. Answer: is its modifier
   counterfactual only, or does it also cover the observed history at a node (the HA-MSM case);
   target definition, EIF and TMLE algorithm in full (fluctuations, clever covariates, update
   order); remainder and conditions of its asymptotic-linearity result; simulation design and
   coverage.
4. Petersen, Deeks, Martin and van der Laan (2007), Am J Epidemiol 166(9), doi 10.1093/aje/kwm232,
   PMC2561999. Which HA-MSM estimator, working model and weights it used, and how intervals were
   formed.
5. Robins, Hernán and Rotnitzky (2007), "Invited commentary: effect modification by time-varying
   covariates", Am J Epidemiol 166(9), doi 10.1093/aje/kwm231. Its stated limitations of HA-MSMs
   against SNMMs (incompatibility across j; anything on the projection under misspecification).
6. Petersen, Schwab, Gruber, Blaser, Schomaker and van der Laan (2014), J Causal Inference 2(2),
   doi 10.1515/jci-2013-0007. Whether the modifier V may be any function of the baseline covariates
   while the Q regressions condition on all of them (section, page), and the Appendix B EIF in full.
