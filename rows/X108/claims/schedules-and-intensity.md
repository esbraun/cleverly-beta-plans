# Claim ledger: schedules-and-intensity

Main-path words: 2,651 before, 1,973 after (budget 2,000). Review round 1 (S1, S2, persona Q7) changed the rows marked "round 1".

Structural change: the sections "Try to break both results" (`refutation-heading`, code
`refutation`, `refutation-reading`) and "What if the records are wrong?" (`sensitivity-heading`,
code `sensitivity`, `sensitivity-reading`) moved, unchanged in order, to after `method-evidence`
under "Go deeper", with their headings demoted to level three. Code-cell order is unchanged
(both were already the last two code cells). `interpret` gained "which no check on this page can
test" so the main path still says that no check covers the judgment conditions.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | team assigns low/medium/high schedules and sets two service times | kept |
| title | first idea: nudge doubles odds of high schedule while team still chooses | reworded |
| title | a 20% chance of high becomes about 33% | dropped (illustration; the odds example in `plan`, 0.4 to 0.8, makes the same point) |
| title | second idea raises both service times | reworded |
| title | doubling odds raises mean score by 0.021 (0.019 to 0.023) | kept |
| title | about an eighth of the true 0.17 all-high vs all-low gap | dropped, round 1 (leans on a truth real data lack, per persona; `data-reading` keeps that an odds change is far smaller than the all-high vs all-low gap) |
| title | both raises add 0.075 (7.5 points, 0.062 to 0.087) to successful transitions | kept |
| title | the services help each other, so the joint raise exceeds the sum | kept |
| title | no validation study covers the size of the extra | reworded, round 1 ("an extra that no validation study yet covers"; repeated draws stay in the failure Details) |
| title | simple comparisons understate both answers because more goes to higher-risk patients | kept |
| title | answers assume recorded characteristics capture everything driving choices | kept |
| title | simulated data, true effects 0.021 and 0.073, each interval covers | kept (merged into the previous paragraph) |
| plan | first question shifts chances because the team keeps choosing | reworded |
| plan | odds example 0.4 doubled to 0.8; every patient keeps a chance of every schedule | kept |
| plan | second question adds a fixed amount to each dose, up to a limit | reworded |
| plan | W, A, Y, U definitions in prose | dropped (repeats the labels inside the graph block; U kept in prose) |
| plan | characteristics are confounders, adjusted for; no arrow from U to A means no unrecorded driver | kept |
| setup-heading | seeds make reruns reproducible; another version can differ | kept |
| data-heading | 3,000 simulated discharges with truths; TILTS names odds changes; current practice is factor 1 | reworded |
| association-reading | simple answers are a third and a sixth of the truth | kept |
| association-reading | high schedule goes to highest risk (0.432 vs -0.430), who score worse; confounding by discharge risk | reworded |
| protocol-heading | study description optional, does not change the estimate, records population, comparison, deaths | kept |
| protocol-heading | every result keeps a link to it | dropped (not a claim the reader needs; the code cell shows it) |
| protocol-reading | high doubled draws the schedule, does not promise it | kept |
| protocol-reading | compares assigned schedules regardless of completed contacts | reworded |
| protocol-reading | death before day 30 scores 0; the output calls it the composite strategy | reworded |
| identify-heading | PointTreatment names outcome, treatment, adjustment set | kept ("for one treatment decision per patient" dropped as not needed) |
| identify-heading | IncrementalEffect takes odds changes, first is the comparison; identify writes down conditions | reworded |
| identify-reading | consistency, no interference, no unmeasured confounding need judgment; each defined | reworded |
| identify-reading | odds change needs no positivity, unlike all-high | kept ("The fourth line is good news" dropped in round 1, a signpost) |
| identify-reading | changed chances are built from current chances, estimated by the treatment model | dropped (repeats `estimate-heading`: "The changed chances come from the treatment model") |
| estimate-heading | TMLE fits outcome and treatment models; correction step weights by how much more likely the odds change makes the patient's schedule | reworded |
| estimate-heading | the answer leans on the treatment model | reworded (reason stated: changed chances come from it) |
| estimate-heading | linear outcome model deliberately too simple; right treatment model keeps estimate on target | reworded ("the Details cover the interval" dropped in round 1, narration of the page) |
| estimate-heading | multinomial logistic treatment model matches the simulation | kept |
| estimate-heading | on own data fit a flexible learner (boosting, CrossFitting(n_folds=5)); report it if estimates differ by more than about an SE | reworded ("the simple model missed part of how the team chooses" folded into the instruction) |
| estimate-reading | 0.0209 (0.0190 to 0.0228) and 0.0146 (0.0130 to 0.0163), both cover | kept |
| estimate-reading | arm shares and simultaneous bands defined | dropped, round 1 (defines output labels no claim on the page uses) |
| estimate-reading | supported: a validation study covers this kind of fit, not this fit's models | kept |
| estimate-reading | a fit outside every study reads experimental | dropped (`failure-reading` defines experimental where it appears) |
| estimate-reading | note [1]: interval widened on the side a skewed outcome makes misses likelier | kept ("can sit off-centre" dropped as restating the widening) |
| assessment-reading | weights lie between 0.5 and 2; ESS 2,788 and 2,712 of 3,000 | kept |
| assessment-reading | AUC defined; characteristics shape choices only in part; no AUC problem since odds change needs no overlap | reworded |
| dose-heading | raise 0.5 h and 5 min, limits 7 h and 70 min, patients past a limit keep their dose | kept |
| dose-heading | second simulated sample, binary outcome, medication burden as third characteristic | reworded |
| dose-heading | own data would use one sample for both questions | dropped, round 1 (not a claim the reader needs to run or read the analysis) |
| dose-data-reading | columns; means 4.0 h and 40.0 min; ey_policy and ate_policy defined | kept |
| dose-association-reading | doses-only regression is one fifteenth of truth; risk gets more of both doses and succeeds less (4.47 vs 3.45, 0.36 vs 0.54) | kept |
| dose-association-reading | "the same confounding as before" | dropped (repeats `association-reading`) |
| dose-association-reading | adjusted gives +0.0616 short of +0.0731; straight line cannot hold the interaction; method adds products with weights as safeguard | reworded |
| dose-identify-heading | JointPolicy, Shift with cap, components={}, policy_kind="known", continuous_treatment | reworded |
| dose-identify-reading | first three conditions as before; positivity for the assigned dose defined; limits keep raises in range | kept |
| dose-identify-reading | fifth line: raise is a fixed rule of doses and characteristics | moved to Details (new dropdown "the two conditions on the rule") |
| dose-identify-reading | last line: original dose recoverable on each piece; check by reading the rule | moved to Details (the main path keeps that the last two lines concern the rule and are checked by reading it) |
| dose-estimate-heading | "TMLE again fits two models" | dropped (repeats `estimate-heading`) |
| dose-estimate-heading | outcome model with squares and products lets one dose's effect depend on the other | kept |
| dose-estimate-heading | weights are density ratios, estimated by a classifier (logistic regression) | reworded |
| dose-support-reading | nothing needs attention; under both every patient had a dose raised | kept |
| dose-support-reading | patients who kept a dose were those past the limit | dropped (repeats `dose-heading`) |
| dose-support-reading | weights average 1 when the classifier is right, and they do | reworded ("a mean far from 1 would warn" dropped, implied) |
| dose-support-reading | ESS has no pass mark; joint raise worth 1,780 of 3,000, which helps explain its wider interval; if lower, try smaller raises or tighter limits | kept ("a few patients carry the answer" dropped, repeats `dose-support-heading`) |
| failure-reading | together the raises add 0.0175 more than the sum (0.0135 to 0.0214) | kept |
| failure-reading | navigator time helps more with pharmacist time; adding up or one-at-a-time analyses miss it | reworded |
| failure-reading | the difference reads experimental, no validation study covers such a contrast | kept |
| failure-reading | the three plan estimates read supported | dropped (repeats `dose-estimate-reading`) |
| failure-reading | joint raise's larger weights help widen its interval | dropped (repeats `dose-support-reading`) |
| refutation-heading | checks change data in a known way and refit; none can detect a missing confounder | moved after Go deeper (Try to break both results); "look for signs of a broken fit" dropped as restating the purpose |
| refutation-reading | placebo t -0.17 and -0.07; noise moves by at most 0.01 SE; subset ratios 1.26 and 0.80, noisy from 20 refits; descriptive verdict | moved after Go deeper (Try to break both results), lightly reworded |
| sensitivity-heading | no check tests no unmeasured confounding; these test recording errors via a hidden variable on the treatment only | moved after Go deeper (What if the records are wrong?), reworded |
| sensitivity-reading | 10% swap moves high-odds estimate 4.6 SE; stays positive (+0.0165); direction survives a swap of this size, size does not; dose noise moves 0.2 SE; corruptions do not rank the answers | moved after Go deeper (What if the records are wrong?), lightly reworded |
| sensitivity-reading | missing-confounder bound not available for odds changes or dose raises; no unmeasured confounding rests on knowing how the team chooses | moved after Go deeper (What if the records are wrong?), reworded; `interpret` now says no check on the page can test the judgment conditions |
| interpret | answers, conditions, scope and limits | kept |
| interpret | judgment conditions untested; missing-confounder bound does not apply to either answer | added, round 1 (summarizes `sensitivity-reading` under Go deeper); "which no check on this page can test" restored in round 2 |
| interpret | shuffle, noise and 70% refit checks showed no problem | added, round 1 (summarizes `refutation-reading`) |
| interpret | swapping high and low in about 7% of records moves the schedule estimate 4.6 SE but leaves it positive; direction firmer than size | added, round 1 (summarizes `sensitivity-reading`; 7% is the share the `sensitivity` code comment gives) |
