# X82 source answers (research session on Eric's machine, 2026-10-21)

Answers to X82-plan.md section 10 (R1-R6). Files on Eric's machine: `cleverly-references\X82\`
(`r1r2\r1r2.md`, `r3\r3.md`, `r456\r456.md` hold the full quotes).

Citation rule: docs may cite a row only if its "read" column says **published**, or says
**AM** (an accepted manuscript of the DOI'd paper; cite section and theorem, not pages). Rows marked
**preprint** were read only as arXiv. Their numbering is unverified, so they support plan reasoning
but must not be cited in docs. **[derivation]** marks the research session's own reasoning.

## R1. Permutation law of a studentized asymptotically linear statistic

| source | read | locator | what it supports | caveat |
| --- | --- | --- | --- | --- |
| Chung and Romano (2013), *Ann Stat* 41(2):484-507, doi:10.1214/13-AOS1090 | published (IMS reprint on arXiv, journal pagination) | Thm 2.1 (unstudentized: permutation law N(0, tau^2(P-bar)), P-bar the pooled mixture); Thm 2.2 (studentized: permutation law asymptotically N(0,1)); Thm 3.1 (k-sample); Thm 5.1 (Hoeffding condition, necessary and sufficient); Thm 5.2 (Slutsky for randomization laws) | studentizing makes the permutation test asymptotically valid for any asymptotically linear one-sample functional, not only means | two independent iid samples; theta-hat computed separately per sample; expansion and variance estimator must also hold under iid draws from P-bar; p_m - p = O(N^-1/2) |
| Zhao and Ding (2021), *J Econometrics*, doi:10.1016/j.jeconom.2021.04.007 | preprint (arXiv v3) | Cor 1 | the robust t-statistic of the OLS-adjusted estimator, refit under each permutation, is exact under the sharp null and asymptotically conservative under the weak null | finite population, randomized assignment, OLS working model only |
| Cohen and Fogarty (2022), *JRSS-B*, doi:10.1111/rssb.12439 | preprint (arXiv v4) | Sec 7, Thm 2 | Gaussian prepivoting for asymptotically linear estimators | linear expansion assumed; shown only for Lin's estimator in a randomized experiment |
| Wu and Ding (2021), *JASA*, doi:10.1080/01621459.2020.1750415 | preprint (arXiv v5) | Cor 3 | studentized difference in means is asymptotically conservative for the weak null | "Our theory ignores covariates." |

Answer: no published theorem covers AIPW, TMLE or DML with nuisance models refit on each
permuted data set, in randomized or observational data. **[derivation]** In observational data,
permuting A tests independence of A from (X, Y), not ATE = 0. Chung-Romano's statistic is a
difference of two one-sample estimators, while AIPW is one joint fit on pooled data. A permute-
treatment refuter is therefore defensible as a diagnostic, not as a calibrated test.
Not read: DiCiccio and Romano (2017), Janssen (1997), Hoeffding (1952) (condition read only as
restated in Chung-Romano Thm 5.1).

## R2. Bootstrap for cross-fitted TMLE or DML with data-adaptive learners

Answer: **no published result found** for a refit bootstrap of cross-fitted TMLE or DML, or for
copies of one unit falling in different folds.

| source | read | locator | what it says | caveat |
| --- | --- | --- | --- | --- |
| Chernozhukov et al. (2018), *Ectj* 21(1):C1-C68, doi:10.1111/ectj.12097 | preprint (arXiv v7) | whole text | contains no bootstrap result | published text not searched |
| Belloni et al. (2017), *Econometrica*, doi:10.3982/ECTA12723 | preprint (arXiv v8) | Thm 5.2 | multiplier bootstrap that "does not involve recomputing the influence functions" | nuisances held fixed |
| Cai and van der Laan (2020), *Int J Biostat*, doi:10.1515/ijb-2017-0070 | preprint (arXiv v2) | main bootstrap theorem | refit bootstrap consistent for HAL-TMLE with variation-norm tuning fixed | not cross-fitted; fails if tuning is re-selected per resample |
| Cai et al. (2025), *Ann Appl Stat*, doi:10.1214/25-AOAS2036 | preprint (arXiv v2) | main text | naive splitting of a resample puts copies in train and test, biasing CV error; fix: assign folds on original units, carry bootstrap counts as weights | CV prediction error, not a causal estimator |

Preprints only, not citable: Lin and Han (2026, arXiv:2604.17239), valid DML bootstrap "without
refitting the nuisance estimator"; Tang and Westling (2024, arXiv:2404.03064), names the duplicate
train/test problem; Ohlendorff et al. (arXiv:2501.10289 v4), LTMLE intervals undercover with
resampling plus CV, propose subsampling without replacement.
**[derivation]** Supported designs: keep all copies of a unit in one fold; freeze nuisance fits or
tuning; or subsample without replacement.

## R3. Longitudinal sensitivity

| item | source | read | locator | what it supports | caveat |
| --- | --- | --- | --- | --- | --- |
| (a) E-value, regime contrast | Ding and VanderWeele (2016), *Epidemiology*, doi:10.1097/EDE.0000000000000457 | published | Result 1, eq. (1) (bounding factor RR_EU RR_UD / (RR_EU + RR_UD - 1)); eq. (6) (E-value threshold) | single exposure | **no published longitudinal E-value**. Sium (arXiv:2602.24261) multiplies per-time factors by assumption. **[derivation]** a regime contrast with feedback is a g-formula quantity; Result 1 does not carry over |
| (b) per-time to regime mapping | Tan (2025), *Biometrika* 112(1):asae044, doi:10.1093/biomet/asae044 | AM (13 Aug 2024) | Sec 4.2 eq. (39) (per-period odds-ratio bound Lambda_k); Prop 4 (sharp bound on E(Y^a), nested convex optimization); Prop 6 (product model conservative); Prop 7(ii) (sharp ATE bound = upper minus lower, jointly attainable) | sharp population bounds for static regimes | Prop 7 stated for K = 2; general K "the main ideas are applicable"; population level only |
| (b) cumulative Gamma | Bonvini, Kennedy, Ventura and Wasserman, arXiv:2210.04681 | preprint (v2) | Sec 6.1 (cumulative Gamma on product weight ratio); eq. (17) (sharpening left open) | estimators with HulC intervals | **no journal version found; not citable** |
| (c) OVB, sequential targets | Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis, "Long story short", *Rev Econ Stat* (forthcoming), doi:10.1162/REST.a.1705 | preprint (arXiv v6, carries the DOI) | Assumption 1 (linear functional of one long regression); Assumption 2 (score depends only on short variables); Conclusion p. 35 (dynamic settings as future work) | single-time-point OVB | **not covered**. **[derivation]** time-varying unmeasured confounding that affects later covariates breaks Assumption 2 |
| (d) estimator for longitudinal Gamma bounds | Tan (2025), as above | AM | Sec 3.2 and Sec 6.3: "We leave further development of estimation methods with sample data to future work" | none | **no published estimator with valid intervals**. Shen, Bacak and Kennedy (arXiv:2601.17779) also say none exists. Zou et al. (2026), *Stat Med*, doi:10.1002/sim.70481 (published, read) is Bayesian, not bounds |
| (e) censoring tilt | Smith, Scharfstein et al. (2024), *Biometrics* ujae154, doi:10.1093/biomtc/ujae154 | preprint (arXiv v4) | Assumption 1 (per-time exponential tilt); IF-based weighted estimator, Wald with IF or jackknife variance | randomized trial, assumes no dropout | **nothing published for LTMLE or confounded regimes** |
| (e) treatment tilt | Amoafo et al. (2026), *Biostatistics*, doi:10.1093/biostatistics/kxag005 | published | treatment-assignment tilt | not a censoring tilt | assumes non-informative censoring |

Not read in full: Scharfstein, Rotnitzky and Robins (1999), doi:10.1080/01621459.1999.10473862;
Scharfstein et al. (2014), doi:10.1080/19466315.2014.966920; Scharfstein et al. (2018),
doi:10.1111/biom.12729 and Rotnitzky et al. (2001), doi:10.1111/j.0006-341x.2001.00103.x
(abstracts only); VanderWeele and Ding (2017), doi:10.7326/M16-2607 (abstract only).
**[derivation]** Per-time Gamma_t implies cumulative Gamma = product of Gamma_t. That mapping is
conservative; Tan's is sharp.

## R4. Marginal sensitivity model

| source | read | locator | what it supports | caveat |
| --- | --- | --- | --- | --- |
| Tan (2006), *JASA* 101(476):1619-1637, doi:10.1198/016214506000000023 | published | Sec 4.2, eq. (9), p. 1629 | definition of the marginal sensitivity model | LP bounds with finitely many constraints, stated as conservative; no inference |
| Zhao, Small and Bhattacharya (2019), *JRSS-B* 81(4):735-761, doi:10.1111/rssb.12327 | preprint (arXiv v2) | Def 3.1 (model), Def 4.1 (parametric); Thm 4.2 (percentile bootstrap validity for one fixed sensitivity model); Thm 4.4 (mean interval); Cor 5.1 (ATE); Sec 4.4 eqs. (4.12)-(4.14), Prop 4.5 (O(m) linear-fractional program) | valid but not sharp intervals | logistic propensity plus supplement regularity; covers a region wider than the sharp set. **Correction (2023), doi:10.1093/jrsssb/qkad079, changes the last constraint of eq. (4.14) (a sum of outcomes should read m); seen only via a summary, re-read before quoting.** Code: github.com/qingyuanzhao/bootsens |
| Dorn and Guo (2023), *JASA* 118(544):2645-2657, doi:10.1080/01621459.2022.2069572 | preprint (arXiv v3, posted after publication) | Cor 1 (ZSB bounds not sharp, "can be arbitrarily conservative"); Thm 1 (sharp treated-arm mean); Cor 2 (control mean, ATT); Thm 2 (ATE); eq. (24) estimator; eq. (25) bootstrap interval; Thm 3 (sharp if quantiles consistent, valid otherwise); Thm 4 (interval covers the sharp set) | sharp bounds with valid intervals | Conditions 1-3 need continuous Y ("do not apply when Y is discrete"); Thm 4 needs parametric propensity and linear quantiles; no author code found |
| Dorn, Guo and Kallus (2025), *JASA* 120(549):331-342, doi:10.1080/01621459.2024.2335588 | preprint (arXiv v2, Jul 2022) | Thm 1 (doubly sharp and doubly valid); Thm 2 (efficiency); Thm 3 (sharp one-sided Wald bound); Thm 4 (Wald bound valid even if the estimator is not normal or not consistent) | the plan's preferred estimator | theorems stated for ATE; arm-mean versions are inference; numbering may have changed in review. Code: github.com/CausalML/DoublyValidDoublySharpSensitivity |

## R5. Plasmode and synthetic validation precedents

Answer: none of the four generates a time-varying treatment and confounder history.

| source | read | generates | keeps from real data | truth set by |
| --- | --- | --- | --- | --- |
| Franklin, Schneeweiss, Polinski and Rassen (2014), *CSDA* 72:219-226, doi:10.1016/j.csda.2013.10.018 | AM (PMC3935334) | event and censoring times from Cox models | bootstrap-resampled covariates and baseline exposure | investigator-set Cox coefficients (conditional HR); longitudinal claims data but single baseline exposure |
| Schuler et al. (2017), synth-validation, arXiv:1711.00083 | preprint (no journal version found) | outcomes from constrained models plus resampled residuals | covariate and treatment distribution | user-chosen average effects |
| Neal, Huang and Raghupathi, RealCause, arXiv:2011.15007 | preprint (no journal version found) | treatment and outcome from fitted neural models | real covariates | fitted model's interventional laws |
| Parikh, Varjao, Xu and Tchetgen Tchetgen (2022), Credence, PMLR 162:17346-17358 | published (no DOI) | whole dataset from autoencoders | nothing resampled directly | user-set effect and confounding functions, enforced as penalties; time series named out of scope |

## R6. DoWhy significance tests (commit 2116d5c)

| claim | locator |
| --- | --- |
| stated null "The estimate is a part of the distribution"; alternative "does not fall in the distribution" | `dowhy/causal_refuter.py:203-204` |
| 100 or more simulations (default 100): two-sided percentile p-value | `causal_refuter.py:148-152` |
| fewer than 100: normal tail p-value, one-sided and not doubled (rejects twice as often as two-sided at 0.05) | `causal_refuter.py:155-179` |
| placebo and dummy outcome compare 0 (or the set true effect) against re-estimates | `placebo_treatment_refuter.py:283-297`, `dummy_outcome_refuter.py:662-721` |
| random common cause, data subset, bootstrap compare the original estimate against same-data re-estimates | `random_common_cause.py:137`, `data_subset_refuter.py:152`, `bootstrap_refuter.py:240` |
| add unobserved common cause returns a (min, max) range, no p-value | docs and code |
| docs: "If an estimator fails the refutation test (p-value is <0.05), then it means that there is some problem with the estimator"; "An analysis that fails any one of the tests is incorrect and needs to be fixed" | DoWhy docs at 2116d5c |
| possible defects (read, not run): `("float" or "int")` evaluates to `"float"`, so integer columns get no noise; line 129 uses a variable assigned only in another branch | `bootstrap_refuter.py:113`, `:129` |

Sharma and Kiciman (2020), arXiv:2011.04216: preprint only (no journal version found).
