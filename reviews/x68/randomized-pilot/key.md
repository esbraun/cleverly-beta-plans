# X68 N2: answer key, claim ledger and label probe for randomized-pilot.ipynb

Branch: cleverly-tmle `claude/project-thread-036g1e` (first commit 8c7e721e, from main fa202b44).
Reader's view: `randomized-pilot.reader.md` beside this file, regenerated each round.
Word budget: the default 2,000 (the page has one analysis plus its failure mode).

## Label probe (plan rule 3.2)

Each fit on the page's own law (`make_randomized_pilot(n=3000, seed=21)`), with logistic outcome
and treatment learners. Recorded in `reviews/notebook-review/probes/randomized-pilot/` on the
branch (sweep) and by the callback (`_check_comparison`, `_check_estimate`, `_check_step_bound`).

| part | fit | label | row |
| --- | --- | --- | --- |
| main estimate | TMLE, `treatment_probabilities={0: "chance_no_offer", 1: "chance_offer"}`, in sample | supported | T31 |
| comparison | the same TMLE, five folds | supported | T32 |
| comparison | `DRTMLEMethod`, default guards `("Q", "g")`, declared chances, in sample, `reduced_outcome_learner=LinearRegression()`, `reduced_treatment_learner=LogisticRegression()`, `reduced_mechanism_residual_learner=LinearRegression()` | supported | D06.qg |
| comparison | `AdaptiveIPTWMethod(models=ModelSpec(), reduced_outcome_learner=LogisticRegression())`, declared chances, five folds | supported | AI.known_arms.targeted |
| Go deeper | TMLE with `Targeting(step_bound=0.5, iterate="best", max_iter=1000)` | supported | T31 |
| failure mode | TMLE with a fitted main-terms logistic treatment model, in sample | supported (the label reads the configuration, not whether the model is right) | T01.binary |
| not shown | DR-TMLE with declared chances, five folds | experimental (nearest D11) | |
| not shown | adaptive IPTW with declared chances, in sample | experimental (nearest AI.known_arms.targeted, differs on splitting) | |
| not shown | `Targeting(step_bound=..., stopping="sample_size")` | experimental (X76: no study measures coverage at the remainder a declared rule leaves) | T31 |

The tmle3 pairing `stopping="sample_size"` reads experimental, so the page uses the shipped
`relative` rule with `max_iter=1000` and prints no iteration count (the count near `tol` depends on
the platform, `point-treatment-tmle.md` "The step bound").

## Sensitivity choice (plan rule 3.1)

The page runs no missing-confounder analysis. The offer was drawn at random with recorded chances,
so the omitted-confounder question has no target. `cleverly` refuses `benchmark()` on a declared
mechanism for that reason ("A known design mechanism leaves no omitted confounder of the treatment
to calibrate against"). The interpret cell says in one sentence which check the page did not run
and why, and names the threat that remains (a draw staff did not follow). Refutation runs.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | How much the share of successful 30-day transitions would change if every eligible patient going home from a participating hospital got the navigation offer, compared with no one (the ATE), estimated from a pilot that drew the offer at random with recorded chances. | title, plan |
| Q2 | About 15 percentage points (0.152), 95% interval 0.112 to 0.193; the interval covers sampling variation only. | title, estimate-reading, interpret |
| Q3 | The pilot gave high-risk patients an 80% chance of the offer and others 20%, and high-risk patients succeed less often (0.422 vs 0.588), so the offered group is mostly high-risk patients; the raw difference (-0.006) mixes the offer's effect with that group difference, while the true effect is 0.142. Randomization with unequal chances does not remove this confounding. | association-reading, plan |
| Q4 | That the pilot followed its random draw with the recorded chances (the data cannot check it; the pilot's records must), consistency (an offer means the same for everyone) and no interference (judgment). No hidden confounding and overlap hold by design given the draw (chances 0.2 and 0.8). Discharges treated as independent (interpret). The outcome model does not need to be right, if it is simple (fixed form) or fitted out of fold. | title, identify-reading, estimate-reading, interpret |
| Q5 | The data line (`make_randomized_pilot` to your own `pd.read_csv`, drop `truth`), the outcome and treatment names, the `covariates` list, the two chance columns in `treatment_probabilities`, the protocol fields, and the outcome learner. | data, association, protocol, identify, estimate |
| Q6 | Not the effect of completing the calls; not the effect at other hospitals; one simulated draw does not show how the method performs in general; the analysis cannot rule out a draw staff did not follow; DR-TMLE and adaptive IPTW add no protection over TMLE once the chances are recorded; the refutation checks give no pass or fail. | interpret, comparison-reading, refutation-reading. The DR-TMLE item is optional (accuracy review 1) |
| Q7 | "What does recording each patient's chance of the offer buy, compared with fitting a model of who got the offer, and does it always give the least variable estimate?" Answer: the recorded chances make the treatment model right by construction, so the correction step removes the outcome model's bias and TMLE's interval holds in large samples with a wrong outcome model, as long as the pilot followed its draw and the outcome model is simple or fitted out of fold. A fitted treatment model can be wrong; with a wrong outcome model too the estimate is biased (0.095 vs the truth 0.142 here; over 200 draws its interval contained the truth 61 times against 186). It does not always give the least variable estimate: with a wrong outcome model, a correctly specified fitted treatment model (for example a logistic regression on the risk group) can give a smaller true spread, though its reported standard error is conservative, so its printed interval is not narrower. | estimate-heading, estimate-reading (Details), failure-heading, failure-reading, interpret |

Grading Q7 (accuracy review 1): three points. (a) The chances hold only if the pilot followed
its draw. (b) The failure needs both models wrong. (c) "Always least variable?" is no, with the condition
under which a fitted model does better (a correctly specified fitted treatment model with a wrong
outcome model).

Amended after accuracy review 1 (B1, m5): Q4 and Q7 carry the outcome-model condition; the page
now states independence. Amended after accuracy review 2 (M2): Q7 asks about the least variable
estimate, since the fitted model's reported interval is not narrower. A persona answer that says
"narrowest interval" earns (c) only if it adds that the reported standard error is conservative.

## Claim ledger

A new page has no earlier claims, so the ledger lists every scientific claim with its source.

| cell | claim | source |
| --- | --- | --- |
| title | the pilot drew the offer at random with chances 0.8 (high-risk) and 0.2, recorded | `src/cleverly/datasets/pilot.py` (`PILOT_OFFER_CHANCES`), association output |
| title, estimate-reading | estimate 0.152, 95% CI 0.112 to 0.193; contains the truth 0.142 | estimate output; callback `_check_estimate` |
| title, association-reading | simple difference -0.006, because high-risk patients got the offer more and succeed less | association output; callback `_check_data` |
| title, interpret | the answer leans on the pilot having used the recorded chances | `point-treatment-tmle.md` "Known treatment mechanism" (claims hold when every mechanism the fit divides by is declared, i.e. is the true design mechanism) |
| plan | high-risk group = discharge-risk score above average; the draw used nothing else | `pilot.py` (`high_risk = 1{R > 0}`, `R` standard normal) |
| plan | the risk group predicts success, so it is a confounder; adjusting for the risk score covers it | `pilot.py` success equation (`-1.2 H`); `H` is a function of `discharge_risk` |
| plan | U affects success but has no arrow into the offer (random draw) | the design: the offer is drawn from `chance_offer` alone (`pilot.py`, `offer = rng.random(n) < chance`); U is conceptual and not in the generator |
| plan | the other three were measured before the offer; adjusting for those that predict success (prior utilization) adds precision; medication burden and age are unused by the law | `pilot.py` module docstring and `_success_probability(offer, risk, utilization)` |
| plan | the pilot favoured patients expected to gain most | `pilot.py` (offer effect `0.4 + 0.6 H` on the logit scale) |
| data-reading | chance columns 0.8/0.2, `chance_no_offer` = 1 - `chance_offer`; truth 0.573, 0.431, 0.142 | data output; `test_datasets_pilot.py` |
| association-reading | random draw with unequal chances leaves confounding by group; recorded chances allow an exact correction | standard result; `point-treatment-tmle.md` "Known treatment mechanism" (estimate consistent at the declared g0) |
| protocol-reading | three changed fields | callback `changed_fields` assertion |
| identify-reading | no hidden confounding holds by design given the risk score, if the pilot followed its draw; overlap holds by design (0.2, 0.8) | `pilot.py`; association output |
| estimate-heading | TMLE weights by one over the recorded chance; the fit needs no treatment model | `point-treatment-tmle.md` "Known treatment mechanism" ("The fit then divides by g0, and it fits no treatment learner") |
| estimate-heading | the logistic outcome model cannot capture the curves, and need not | `pilot.py` (`R^2` term, step at 0, interaction); same section (consistent for any limit of Q) |
| estimate-reading | with recorded chances the interval is valid in large samples with a wrong outcome model, if it is simple or fitted out of fold | `point-treatment-tmle.md` "Known treatment mechanism" (Moore and van der Laan 2009, Sections 2 and 5; the out-of-fold or Donsker condition added in this PR after accuracy review 1, whose 40-draw probe of an in-sample random forest covered 8 of 40) |
| estimate-reading Details | remainder product, first factor zero; consistency for any Q limit; interval not conservative | same lines |
| estimate-reading Details | a better outcome model narrows the interval | efficiency of TMLE at the true Q (influence curve variance at the Q limit); standard |
| estimate-reading Details | a correct parametric treatment model can give a smaller true spread, conservative SE | `point-treatment-tmle.md:1076` (Moore and van der Laan 2009 Section 4.2 and 7.3; Petersen et al. 2014 Section 3.7); `known-treatment-mechanism.md` variance_direction rows |
| estimate-reading Details | sweep: 186 of 200, mean error -0.0009, SE/SD 0.98 | `reviews/notebook-review/probes/randomized-pilot/sweep.log`; callback `_assert_sweep_log` |
| failure-heading | the fitted logistic model on four characteristics cannot reproduce the jump | failure-mode output (fitted ranges) |
| failure-reading | fitted chance ranges 0.004 to 0.539 and 0.441 to 0.989 | failure-mode output |
| failure-reading | fitted-chance estimate 0.095 (error -0.047); CI 0.043 to 0.147 just reaches the truth | failure-mode output; callback `_check_failure_mode` |
| failure-reading | 61 of 200 vs 186 of 200 | `sweep.log` |
| failure-reading | the correction step needs either a right outcome or a right treatment model; recorded chances make the treatment model right by construction; with both wrong the estimate is biased | `point-treatment-tmle.md` "Known treatment mechanism" and the double-robustness remainder; `known-treatment-mechanism.md` control `ate__estimated_g_wrong__q_wrong` |
| failure-reading Details | mean error -0.0622, SE/SD 1.27; miss is from bias, not a narrow interval | `sweep.log` |
| assessment-reading | most extreme chance 0.200, largest weight 5, no cap; ESS 0.64 each | assessment output; callback `_check_assessment` |
| assessment-reading | the overlap check reads the recorded chances | `support.truncated["most_extreme"] == 0.2` (callback); ESS 969 of 1,513; the nuisance report lists `propensity` from the declared chances |
| assessment-reading | an AUC of 0.65 is no problem: with recorded chances the outcome model need not be good, and a better one narrows the interval | `point-treatment-tmle.md` "Known treatment mechanism"; Moore and van der Laan (2009), Section 2 |
| assessment-heading | `cleverly` caps fitted chances; it never moves a recorded chance and refuses a fit whose bounds would, asking for `g_bounds=` | `TMLE._refuse_moved_known_values` (`src/cleverly/estimators/tmle.py`); `point-treatment-tmle.md` "Bounds"; `tests/unit/test_known_treatment_mechanism.py` |
| assessment-reading | AUC 0.65, 0.5 chance, 1 perfect | assessment output; definition |
| assessment-reading | with recorded chances the outcome model needs no further check for the interval to hold | `point-treatment-tmle.md:1075` |
| refutation-reading | placebo 0.0002; noise 0.0037 SE; subset 0.0108 vs 0.0136 (0.80); verdict descriptive | refutation output; callback `check_refits` |
| interpret | about 15 points (11 to 19); rests on the draw, consistency, no interference | estimate output; identify-reading |
| interpret | no missing-confounder analysis: the random draw left no confounder of the offer; open threat is a draw not followed | section "Sensitivity choice" above |
| method-evidence | TMLE study: binary outcome, two-level group chances, R `tmle`; DR-TMLE study same law, R `drtmle`; AIPTW study law PD, continuous-covariate chances, R comparator pending, ten folds | the three method-evidence pages |
| method-evidence | TMLE and DR-TMLE studies use a deliberately wrong outcome model | `known-treatment-mechanism.md` (`binary_q_wrong`), `known-mechanism-dr-tmle.md` (scenarios with the wrong regression) |
| comparison-heading | DR-TMLE adds correction steps for a fitted treatment model with one wrong model; adaptive IPTW fits no model of success on the characteristics, only a reduced regression of success on the chance among those who got each option, and weights by an adjusted chance | `dr-tmle/index.md` "What this solves"; `adaptive-iptw.md` "What this solves" |
| comparison-heading | DR-TMLE checked in sample, AIPTW out of fold; the other forms read experimental | label probe above |
| comparison-reading | estimates 0.144 to 0.153, all intervals contain the truth, all supported | comparison output; callback `_check_comparison` |
| comparison-reading | neither adds protection over TMLE with recorded chances; DR-TMLE page sentence | `dr-tmle/index.md` "What this solves"; `dr-tmle/theorem.md` "A known treatment mechanism" ("The ordinary TMLE interval is valid here too") |
| step-bound-heading | step_bound caps each step, as `tmle3` can (so it serves to match a `tmle3` analysis); the correction step runs until the weighted average of the errors is zero; iterate="best" reports the smallest-error step | `Targeting` docstring; `point-treatment-tmle.md` "Stopping rules, step bound and best iterate" |
| step-bound-reading | same stopping rule reached; estimate and interval match to four decimals | step-bound output; callback `_check_step_bound` |
| protocol-heading | every result stores an ID tied to the protocol | `provenance.protocol_fingerprint`, `src/cleverly/study.py` |
| protocol-reading | the output's "consistency" is the well-defined-treatment condition | identify output ("Each unit's observed outcome is the ...") |
| estimate-reading | an in-sample flexible outcome model can overfit, biasing the estimate and narrowing the interval | round-1 accuracy probe (in-sample random forest mean error -0.034, SD 0.0147); `point-treatment-tmle.md` mechanism table row 1 |
| estimate-reading | a correctly specified fitted treatment model can vary less, but its printed interval does not show the gain | `point-treatment-tmle.md` mechanism table row 2; `known-treatment-mechanism.md` `variance_direction` rows; accuracy review 2's 60-draw check |
| failure-reading | on target when either model is right; without recorded chances use flexible models for both | `point-treatment-tmle.md` "Known treatment mechanism"; `point-treatment-tmle.ipynb` failure-reading |
| interpret | discharges independent; shared teams need the grouped analysis | `cross-fitting.ipynb` "Patients who share a navigator team" |
| interpret | the missing-confounder analysis runs in the observational example | `point-treatment-tmle.ipynb` "What if a confounder is missing?" |
| step-bound-reading | here the cap changes only the path | step-bound output (both estimates equal at four decimals); callback `_check_step_bound` |
| title (At a glance) | without recorded chances, start with the observational example | `point-treatment-tmle.ipynb` fits a learned treatment model on observational data |
| comparison (code comment) | DR-TMLE's three reduced regressions (outcome residual on the chance, offer on predicted success, weighting error on predicted success); two signed targets need regressors; the explicit learners are the checked setup | `DRTMLEMethod` docstring (Q_r, g_r1, g_r2); accuracy review 3's refusal with the defaults; label probe D06.qg |
| comparison-reading | with recorded chances, use TMLE | `dr-tmle/index.md` (TMLE valid or conservative whenever DR-TMLE is) |
| identify-reading | no hidden confounding holds by design if the pilot followed its draw | the design; `pilot.py` (offer drawn from `chance_offer` alone) |
| refutation-reading | a subset ratio well above 1 means the interval is too narrow; below 1 errs on the safe side | the subset check compares the refits' spread with the standard error the fit predicts at that size |
