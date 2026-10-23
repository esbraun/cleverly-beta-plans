# X88 twins: answer key and claim ledger for twins-causal-inference.ipynb

Base: cleverly-tmle main 9d3f63b6 (X86 (j), #457). Rewrite branch: claude/project-thread-9wogav.
Probe for the new sensitivity cell: `reviews/notebook-review/probes/twins-birth-weight/sensitivity_all.py`
and its log.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Among same-sex twin pairs with two live births in the US in 1989–1991 whose mother smoked (in the states and years that asked about tobacco), how much heavier would the twins have been on average had she used no tobacco at any time in the pregnancy? This is the ATT, which a cessation program aimed at smoking mothers needs; a mother who quits partway through is recorded as a smoker, so it is the gain from no smoking throughout. | title, plan, load-data-reading |
| Q2 | Smoking lowered each twin's birth weight by about 173 g on average, 95% interval 156 to 191 g. The interval covers sampling variation only and may be a little narrow (subset check). | title, att-fit-reading, refute-reading, interpret |
| Q3 | Smoking mothers were more often unmarried and less educated, and those facts go with lighter twins even without smoking, so the raw 196 g gap overstates the effect. Birth order pushes the other way. | association-reading |
| Q4 | No unmeasured confounding, a correct smoking record, consistency (the effect of not smoking does not depend on how a mother came not to smoke: quitting before the pregnancy works like never smoking), no interference, no effect of smoking on the covariates, no effect of smoking on the chance of two live births with unequal weights (selection, including the source's removal of equal-weight pairs), and dropping the pairs with unstated smoking does not bias the effect: none checkable. Correct birth-weight records are partly checked by the plausibility rule. Overlap is partly checkable (and is checked). The interval also needs both models reasonably accurate. | title, plan, load-data-reading, protocol-reading, identify-reading, att-fit-reading, assessment-reading, plausibility, interpret |
| Q5 | The data cell (build a `pairs`-like frame), the covariate list in `association`, the protocol fields, the outcome and treatment names and `ADJUSTMENT` in `identify`, the learners and `q_bounds` in `att-fit`, and the covariates benchmarked in `sensitivity`. Code comments name each. | load-data, association, protocol, identify, att-fit, sensitivity (comments) |
| Q6 | Not an effect on infant survival, singletons, or other years and states; not an effect within weeks of gestation; not a split into the part through shorter pregnancy and the part through slower growth; the break-the-result checks cannot detect a missing confounder and give no pass or fail here; the bound's margin is modest (a confounder about twice birth order's outcome strength with alcohol's smoking strength could bring the 95% interval to zero; the effect itself is erased only by a stronger one). | interpret, refute-heading, refute-reading, sensitivity-reading |
| Q7 | "Before 32 weeks, twins of smoking mothers born in the same week weigh about the same as, or more than, twins of non-smoking mothers. Does this show that smoking does not lower the weight of early-born twins? What would a model that adjusts for gestational age estimate?" Answer: No. Within a week, an early non-smoking birth more often had another cause, such as a placental disorder that smoking does not cause, that also slows growth, so the within-week comparison sets smoking pairs against unusually troubled non-smoking pairs (collider path). Smoking also shortens pregnancies, so adjustment removes the part of the effect acting through gestation. An adjusted fit would estimate neither the total effect nor the part that bypasses gestation. The by-week table compares means and does not estimate effects. | plan, gestation-heading, gestational-age output, gestation-reading |

## Claim ledger

Fates: kept; simplified (new sentence); moved to Details; moved to a linked page; dropped (reason).
"Old" cell ids are those of main 9d3f63b6.

### title (old: situation, graph tables, three open points)

| old claim | fate |
| --- | --- |
| The page analyzes real birth records, estimates with TMLE, checks what the data can check | simplified: title "This page uses US birth certificates..." and the section headings |
| A perinatal program needs the birth weight smoking costs twins of smoking mothers | simplified: title first sentence, plan first sentence |
| Data: same-sex twin pairs born alive 1989–1991, weight in grams | kept: title, plan |
| Unit table (unit, A, Y, C, time order, observed, counterfactual) | simplified: plan paragraph and the graph legend; the counterfactual notation is dropped (redundant with the plain question) |
| The pair mean equals the mean weight per child; the pair is the unit because twins share A and C | simplified: plan "Each row ... is one pair"; the no-cluster point moved to the att-fit Details |
| Graph with C, A, M, U, Y | kept: plan graph, with a plain legend |
| Covariate groups table (mother, father, place/time, history, medical, behavior) with timing | simplified: the graph legend lists the groups; the timing caveat for diabetes/lung/alcohol moved to over-adjustment-heading |
| Arrow table (C→A, C→Y, C→M, A→M, M→Y, A→Y, U→M, U→Y, no U→A, no A→C, no other arrow) | simplified: plan "Each item of C can change both ... assuming nothing unrecorded does the same"; A→M and the U path in gestation-heading; "no A→C" in over-adjustment-heading. The C→M arrow and "no U→A" are dropped as separate statements (the collider argument in gestation-heading needs only U→M, U→Y and that U is not caused by A) |
| C blocks back-door paths so adjustment for C identifies the total effect | simplified: plan adjustment sentence and identify-reading formula sentence |
| Adjusting for M removes part of the effect and opens A→M←U→Y | kept in plain words: gestation-heading |
| Smoking can itself cause placental disorders; the collider argument concerns causes of U that smoking does not affect | simplified: plan graph legend (U is causes "that smoking does not cause, such as some placental disorders") |
| Alcohol treated as a marker of shared behavior; adjustment for in-pregnancy items can remove part of the effect | simplified: over-adjustment-heading |
| Prenatal care omitted because it can be a confounder or mediator | simplified: plan "or for prenatal care, which smoking can change" |
| No censoring node because every pair has two weights | dropped: redundant with the plausibility output (no missing weight) |
| Two selections: live births only; equal-weight pairs removed (selection on Y); these data cannot measure the bias | simplified: title last sentence, protocol-reading ("the source also dropped pairs with equal weights ... two live births with unequal weights"), interpret |

### plan (old: question, estimand table, assumption table, method tables)

| old claim | fate |
| --- | --- |
| The question among smoking mothers | kept: plan |
| Estimand table: target population, intervention, counterfactual, ATT formula, intercurrent event | simplified: plan question, protocol-reading (no smoking at any time; fetal death); formula dropped (identify output prints it) |
| ATT answers the program question; ATE would average over non-smokers, for whom "smoke" is no intervention | simplified: plan "A cessation program acts on mothers who smoke, so the question is about them"; the ATE contrast is dropped (the reader needs the ATT only; estimands page linked from the point-treatment page) |
| Crude difference replaces E[Y⁰\|A=1] by the non-smoking mean, valid only if groups match | simplified: association-reading "Part of the gap would therefore appear without any smoking ... A fair comparison matches mothers" |
| Assumption table (no unmeasured confounding, consistency, correct exposure record, correct outcome record, no effect of A on C, positivity, independent units, selection) | simplified: identify-reading (confounding, positivity, consistency, interference), interpret (exposure record, selection, confounding), plausibility (outcome record), over-adjustment (A on C). "Independent units": the pair as unit is in the att-fit Details |
| Selection: fetal loss of light smoking twins can move the estimate toward zero; equal-weight removal is selection on Y | simplified: title "the page cannot see any effect of smoking on fetal death"; the direction ("toward zero") is redundant: interpret states the condition, and the direction holds only under an assumption about which pairs are lost (review J1) |
| TMLE with two nuisance models, targeting solves the efficient influence-curve equation | simplified: fit-heading TMLE paragraph; Details names the influence curve |
| Super Learner with linear/logistic and boosting weighted by CV | kept: fit-heading bullet |
| Cross-fitting over three folds; no Donsker condition; product rate condition | simplified: fit-heading bullet; rate condition moved to att-fit Details; Donsker redundant: the Details rate condition and cross-fitting cover it |
| q_bounds from the NCHS range keep estimates recordable; logistic fluctuation | simplified: fit-heading bullet; logistic fluctuation moved to att-fit Details |
| Estimate consistent if either nuisance model consistent | moved to a linked page: point-treatment-tmle.ipynb (linked from where-next) teaches double robustness; this page keeps "valid ... when both models are reasonably accurate" |
| ATT update weights non-smoking pair by g/(1−g); overlap needed only where smoking mothers are | moved to att-fit Details (weights); overlap scope simplified in identify-reading ("each smoking mother has non-smoking counterparts") |
| Pair as unit, no cluster correction | moved to att-fit Details |
| Terms table (nuisance, propensity, targeting, influence curve, Super Learner, refutation) | simplified: each term defined where it is used (R3) |

### setup, load-data, plausibility

| old claim | fate |
| --- | --- |
| Needs a network connection | kept: setup-heading |
| Stored outputs came from these versions; another version can print other numbers | kept: setup-reading |
| TWINS extraction of Louizos et al. pinned to one commit, NCHS not responsible, references give rules | kept: setup-heading (commit pin is in the code) |
| Same-sex pairs without equal weights from the NCHS linked files | simplified: protocol-reading "the source also dropped pairs with equal weights" |
| States that did not collect tobacco, by name and years; keep state-year when at most half lack the item | moved to Details (load-data-reading) |
| Covariates at recorded levels, sparse levels pooled, missing → "not recorded"; risk factors missing together → indicator | moved to Details (load-data-reading): the indicator, pooling of sparse levels, and "not recorded" |
| No variable of M enters C | kept in substance: plan (no adjustment for gestational age); the semantics test pins it |
| Counts 71,345 / 16,739 / 2,732 / 51,874; share 0.1628; mean 2,395.3 g | kept: load-data-reading (counts); the share and mean are redundant: the output prints them and no later reading uses them |
| State codes match the guides; codes 52 and 55 | moved to Details |
| Estimate describes reporting states and years, assumes removal of unstated pairs does not bias | kept: load-data-reading |
| Plausibility rule fixed before estimate; NCHS range 227–8,165 from 1989 guide | kept: plausibility-heading |
| NCHS edit: a weight conflicting with both gestation measures became "not stated" | simplified: plausibility Details "NCHS already checked each weight against the gestation record", the reason the 28 likely errors stay |
| Dropping heavy, discordant, or heavy-early twins would select on the outcome | kept: plausibility-heading |
| No missing weight, no equal pairs, all 51,874 inside the range | kept: plausibility-reading |
| Pattern table (13, 5, 731, 28) with reasons | moved to Details (plausibility-reading), with the 28 early heavy pairs called probable recording errors; the "fewer than 800" total is redundant (the four counts carry it) |
| The rule is stated before the estimate, so the estimate cannot choose it | simplified: plausibility-heading "Before any estimate, the page fixes one rule" |

### association, protocol, identify

| old claim | fate |
| --- | --- |
| The two conditions for confounding (differs between groups, predicts the outcome) | simplified: association-reading |
| Crude -195.5 g, CI [-209.7, -181.2] | kept |
| Imbalance table and directions (unmarried, education: away from zero; birth order: toward; alcohol: unclear) | simplified: association-reading keeps marital status, education, birth order with the shares; the per-fact weights are printed; alcohol's imprecision is redundant: the sensitivity reading gives alcohol's role |
| Net bias needs adjustment for all of C | simplified: "A fair comparison matches mothers with the same recorded background" |
| StudyProtocol records the design before any model; results store its fingerprint | simplified: protocol-heading; fingerprint dropped from prose (library word; the guide allows at most one mention) |
| Protocol lines: population, eligibility, versions (no tobacco at any time), intercurrent (fetal death), rationale | simplified: protocol-reading keeps versions and fetal death |
| The design declares no cluster because each row is a pair | moved to att-fit Details |
| Identify output: ATT formula averaging over smoking pairs' covariates; 18 variables and no M | simplified: identify-reading formula sentence |
| The assumptions are the library's generic list; the plan says which need judgment | simplified: identify-reading |

### att-fit

| old claim | fate |
| --- | --- |
| Learners: GLM gaussian + boosting; logistic + boosting classifier; regularized, depth-limited, early stopping | simplified: fit-heading bullet (code shows the settings) |
| stacked CV-TMLE three folds; outcome scaled to [0,1]; TMLE for a bounded continuous outcome | moved to att-fit Details |
| Initial predictions 1,286 g to 3,152 g inside the range | moved to att-fit Details |
| ATT -173.3 g [-190.7, -155.9], influence-curve interval | kept: att-fit-reading (printed precision -173.27, -190.66, -155.88) |
| Quantity table (2,231.7 / 2,405.0 / 2,427.2 / ATT / crude) | simplified: att-fit-reading sentence |
| Crude and ATT share the smoking mean; adjustment moves the comparison mean; direction matches section 3 | simplified: att-fit-reading "so background explains 22 g of the 196 g simple gap" |

### gestation

| old claim | fate |
| --- | --- |
| Gestational age is a mediator and a collider; non-smoking early birth points to another cause | kept: gestation-heading |
| Hernández-Díaz et al. (2006) Figure 3 argument; applies to gestational age | kept: gestation-heading "(the argument that Hernández-Díaz, Schisterman and Hernán, 2006 make for birth weight)" (accuracy review round 3) |
| Uses NCHS gestat10; stratum associations are not effects; no estimator in the bands targets the ATT | simplified: "compares mean weights by week, not effects" |
| 115 not stated; preterm shares 0.4873 vs 0.5024; agrees with A→M though small and unadjusted | kept: shares; the 115 count is redundant (printed in the output and the code comment); "unadjusted" is redundant with "compares mean weights by week, not effects". The reading now says the reversal before 32 weeks is not a protective effect (accuracy review A5) |
| Differences from 32 weeks: -135.9 to -255.8; before 32 weeks: -40.9, 28.9, -28.0 on fewer pairs | simplified: range and the reversal at 20–27 weeks |
| Adjusted fit would estimate neither total nor direct effect | kept |
| No intervals, so no inference about the size of either difference | redundant: gestation-heading says the table compares means and does not estimate effects |

### assessment and overlap

| old claim | fate |
| --- | --- |
| assess() runs checks that need no refit; checks cannot detect a missing confounder | simplified: assessment-heading "These checks describe the fitted models; they cannot detect a missing confounder" |
| Score equation passed | kept: printed last line (reading dropped the sentence for words; the line prints "PASS") |
| nuisance_models: calibration slope 1.07 [1.05, 1.10]; above 1 too moderate; R² 0.0854 expected without gestational age | kept: assessment-reading |
| Propensity flag is a prompt, not a finding that the estimate is wrong | kept |
| Super Learner weights 0.634 / 0.307 | dropped: no longer true of the page, because the new assessment cell does not print them |
| support: 12.89% clipped at the ATT bound | simplified: 6,686 pairs raised to the lower limit; assessment-heading names both limits (0.025, 0.975) and that the upper one limits dominance |
| Largest propensity 0.9537 < 0.975; non-smokers thin at high propensities (99% q 0.5631; 5% of smokers above 0.7450) | kept |
| 6,581 non-smoking and 105 smoking pairs clipped; they weigh little | simplified: "Almost all pairs raised to the lower limit are non-smoking pairs, which weigh little in the ATT" (counts printed) |
| Truncation curve moves -173.38086 → -173.06262 against SE 8.872, so the bound does not carry the estimate | kept |
| Kish / target 0.375 concentration, descriptive | dropped: no longer true of the page, because the new assessment cell does not print it |
| These values describe the fitted model, not the true overlap | simplified: assessment-heading "These checks describe the fitted models" (the overlap-reading repeat was a repeated caveat, reader review p1) |

### refutation

| old claim | fate |
| --- | --- |
| Refutation refits on altered data; detects estimator/SE problems; cannot detect a missing confounder | kept: refute-heading |
| Placebo/subset/random_common_cause descriptions | kept: refute-heading bullets |
| 20 refits each; verdict only where a calibration covers | kept |
| No verdict, nearest row and differing axes | simplified: "none covers this ATT fit" |
| Placebo +0.5423, t 0.33659, p 0.74, SE ratio 1.002 | simplified: mean 0.5423 g; t, p and SE ratio dropped (printed t line remains) |
| Subset scatter 7.7493 vs 5.8082, rho 1.3342, p 0.0386, uncalibrated, prompt to read SE with care | simplified: refute-reading "spread about a third more than predicted (ratio 1.3342, p = 0.0386), so the interval may be a little narrow"; 7.7493 and 5.808 are printed |
| random_common_cause -0.081817 SE | kept: 0.08 standard errors |
| Generated outcome: truth -152.35, mean -148.93, bias 0.2523 [-0.3675, 0.8721], L1 | moved to Go deeper; numbers kept where printed |
| 400 draws: 8,767 s, bias 0.03182 [-0.06618, 0.1298], L2 pass; what pass and fail mean | moved to Details (Go deeper) |

### sensitivity

| old claim | fate |
| --- | --- |
| Three analyses on different scales (OVB, E-value, surface) | simplified: OVB on the main path; E-value and surface under Go deeper |
| OVB definitions cf_y, cf_d, rho = 1 worst case | simplified: sensitivity-heading; exact definitions in Details |
| Education + married benchmark: move -11.747, cf_y 0.0012, cf_d 0.0848, rho -0.6042; other covariates stand in | replaced: each covariate is benchmarked alone (sensitivity table); the strongest on each side is the new reference. The "other covariates stand in" caveat moved to Details: "Each benchmark is what that covariate adds beyond the other 17 ... could be stronger than any single benchmark" |
| Bound rows at cf_y 0.01, 0.03, 0.1; 95% limit crosses zero between 0.03 and 0.1 | replaced: the bisection prints the crossing at the largest recorded cf_d |
| Robustness value 0.0827 (0.0757); weaker-on-both-sides reading; unequal confounder can still erase | kept: sensitivity-reading |
| Bound assumes consistent propensity; calibration flag qualifies it | moved to Details |
| E-value 1.88 / 1.81; standardized by 630.6; RR 0.7798; approximation; not a bound; no continuous-outcome study | kept: Go deeper evalue-reading |
| Surface cells and readings, benchmark calibration, not a bound, the bound carries the sign | kept in Go deeper; treatment-only flips "not confounding" restores the old "no confounding path exists" (accuracy review L1); the benchmark outcome strengths are on a correlation-like scale and compared with the printed correlation column; "the surface reads only nine cells" is redundant (the printed grid shows the nine cells); "nearer ±0.1" dropped as imprecise between two grid points; strength definitions moved to Details |

### over-adjustment, method evidence, interpret, where next

| old claim | fate |
| --- | --- |
| In-pregnancy and prior-birth item groups and their concerns (M-structure) | simplified: over-adjustment-heading and reading ("a bias that adjusting for them creates, through unrecorded causes they share with this birth's weight") |
| The diabetes item can include gestational diabetes, which raises birth weight | kept: over-adjustment-heading |
| Moves -5.0 g (-0.57 SE) and +7.7 g (+0.87 SE), both under one SE | kept |
| Method evidence table (four studies) | simplified: Go deeper names the CV-TMLE study and the technical entry; the refutation, OVB and E-value studies are named where relevant ("no simulation study backs ..."). The OVB study is reachable through validation-methods.md, linked from the sensitivity Details; validation-methods.md also documents the E-value, and evalue-reading says no study covers it on a continuous outcome |
| No registered study covers this Super Learner, three folds, 51,874 pairs | kept |
| Interpretation: population, 2,231.7 / 2,405.0, ATT and interval, Wald with pair as unit | simplified: interpret |
| What supports it (score equation, cap, placebo, noise, coverage on a simpler law, benchmark bound) | simplified: interpret carries the bound; the rest is in the section readings |
| What remains unverified (graph, C, confounding, record, A on C, selection, subset scatter) | kept: interpret |
| Not supported: survival, singletons/years/states, within-band effects, split through gestation | kept: interpret (within-band effect is in gestation-reading) |
| Where next links | kept, plus the examples index |
