# Cross-page check round 1 (isolated Opus medium; At a glance + headings of all ten notebooks)

Blocking: B1 msm calls its outcome "the 30-day transition score" but averages reach 1.46, while three pages define that score as 0 to 1.

Tells: T1 same opening question on collaborative, cross-fitting, point-treatment, survey. T2 "After adjusting for four recorded patient characteristics, offering navigation to everyone would raise the average score by" verbatim on cross-fitting and point-treatment (msm near copy); pages do not say whether their data are the same draw. T3 "The main caveat:" label on five pages. T4 "capture everything that drove both X and Y, which the data cannot check" frame on 8 of 10 (condition required; scaffold is mold). T5 "The data are simulated, so we know the true effect (X)." closer on 4 pages, variants on 3. T6 generic heading "Why a simple comparison misleads" on 6 pages. T7 five names for an omitted confounder; "confounder" in headings undefined in At a glance. T8 0-to-1 score translated differently (16 points; half an SD; none).

Minor: M1 "95% confidence interval" vs "95% interval". M2 setup landmark named four ways; offers has both "Setup" and "Write down the study design". M3 "Try to break the result" top-level on five pages, under Go deeper on five. M4 three names for "checks this page does not run"; pricing also has "What this analysis cannot check". M5 risk-ratio heading wording differs on cross-fitting. M6 twins never says its data are real. M7 survey and interventions say "simulated" twice. M8 tense shift in interventions list.

Heading sets: shared landmarks fine (At a glance, The question, The data, Check ..., What we can and can't conclude, Go deeper, How we know the method works, Where to go next).

H1 titles: convention "data situation: question" kept by point-treatment and sequential-offers; suggested titles for the other eight (collaborative method-name first; cross-fitting no question; interventions question first; pricing domain name; survey, longitudinal, msm no question; twins no data situation).

## Disposition (draft 2, markdown only; no code cell touched, so no re-execution)

Applied: B1 (msm At a glance says the score is in simulated units with no fixed range); T3 ("The main caveat:" label removed on collaborative, cross-fitting, offers, twins; point-treatment's sentence form kept); T4 varied on cross-fitting and twins; T6 page-specific headings on collaborative ("Why the raw success gap overstates the effect") and twins ("Why comparing smokers' and non-smokers' twins misleads"); M2 offers "Setup" to "Load the tools"; M5 cross-fitting risk-ratio heading aligned; M6 twins says the records are real; M8 interventions tense; M1 msm At a glance "95% confidence interval"; H1 titles of collaborative, cross-fitting, interventions, sequential-pricing, twins now "data situation: question" (plan section 2 titles, adjusted).

Retained, with reasons:
- M1 on pricing: the semantic test binds "95% interval" in At a glance (tests/unit/tutorial_semantics/sequential_pricing.py:1213); changing it means a test change for a two-word style point.
- T1, T2, T5: each page must state its own question, the required no-unrecorded-confounder condition, and its known truth (R10 places the one-draw/simulated statement once per page); the shared wording is the same true condition, and each page's owner judged its At a glance through three persona rounds.
- T7, T8: the omitted-confounder wording and score translation fit each page's manager question; harmonizing would reopen nine reviewed pages for minor gain.
- M3 placement of "Try to break the result": each page moved it under Go deeper when its checks have nothing for the reader to act on (pilot lesson); placement follows the page's evidence.
- M4, M7: minor; wording fits each page.
- Survey, longitudinal, msm H1s already follow the "data situation: ..." convention of plan section 2; point-treatment and offers unchanged.
