# X91 source-read brief (for a local research session)

Cloud sessions cannot reach paper hosts. Read each source first-hand, cite the published (DOI)
version with locators you read, and land the notes as `X91-sources.md` on plans main through a
plans PR from your own branch. For each source say whether its estimator is a TMLE (Eric's
TMLE-first rule, 2026-11-07).

| # | source | extract |
| --- | --- | --- |
| 1 | Stitelman and van der Laan (2010), Collaborative targeted maximum likelihood for time to event data, Int J Biostat 6(1) Art. 21, doi 10.2202/1557-4679.1249 (also UC Berkeley Div. Biostat WP 260) | target (treatment-specific survival at t, RD); the hazard TMLE it builds on and its clever covariates; the collaborative selection of the treatment and censoring mechanisms (candidate sequence, loss, CV choice of the step); stated inference (IC-based SE and its conditions); simulations used |
| 2 | Young, Stensrud, Tchetgen Tchetgen and Hernán (2020), Stat Med 39(8):1199-1236, doi 10.1002/sim.8471 (arXiv 1806.06136v3) | Sections 5, 6.1 (Eq. 23), 8.1: risk under elimination of competing events, identification conditions, the IPW and g-formula forms with the competing event treated as censoring, and the node order |
| 3 | Stensrud, Young, Didelez, Robins and Hernán (2022), JASA 117(537):175-183, doi 10.1080/01621459.2020.1765783 | Section 5.2 formula (5): separable-effect identification and its conditions (dismissible components, the partition of the treatment) |
| 4 | Stensrud, Hernán, Tchetgen Tchetgen, Robins, Didelez and Young (2021), Lifetime Data Anal 27(4):588-631, doi 10.1007/s10985-021-09530-8 | Section 6.2, Eq. (19): time-varying common causes, the user-declared partition of L_t |
| 5 | Wang et al., arXiv:2304.04904 (and the published version, if any) | the separable-effects estimator: TMLE or one-step, its efficient influence curve, the node order, rates and conditions |
| 6 | source audit | does any paper extend Benkeser, Carone, van der Laan and Gilbert (2017, Biometrika) doubly robust inference, or Ju, Schwab and van der Laan adaptive propensity truncation (C-TMLE / IPTW), to right-censored survival? Report what exists, or that nothing does |
| 7 | source audit | sensitivity analysis for censored or survival TMLE fits (for example Díaz and van der Laan 2013, Int J Biostat): only whether a source covers survival |

Structural nested failure-time models are not needed: the plan recommends dropping that part
under the TMLE-first rule.
