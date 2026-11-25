# population-impact: claim ledger

Main-path words before: 2,574. After round 1: 1,973. After round 2 (review fixes): 1,975. After round 3: 1,974 (budget 2,000).

Code cell moved: `ratios` (with `ratios-heading` and `ratios-reading`) now sits after "Go deeper",
just before the E-value section. Relative order of all code cells is otherwise unchanged; the
notebook needs re-execution for contiguous execution counts.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | program, survey, top box is best rating, a quarter never answer | reworded |
| title | manager's two questions | kept |
| title | gain 0.0956 (0.0739 to 0.1173), 0.5756 to about 0.67, about 10 per 100 | kept |
| title | current practice adds 0.0872; ATE 0.1828 also counts what current practice collected | kept |
| title | direct effect 0.1153 (0.0592 to 0.1724) with visit guaranteed | dropped (repeats direct-reading and interpret) |
| title | ATE 0.1828 when the visit follows the offer | dropped (repeats the sentence above and direct-reading) |
| title | two assumptions; confounding the more fragile; strong unrecorded cause could erase gain | reworded |
| title | question for program staff is whether such a factor exists | dropped (repeats sensitivity-reading "Only program staff can judge") |
| title | simulated, truth 0.0799 inside interval | reworded |
| plan | teams favor high-risk patients | kept |
| plan | manager must decide whether to extend the offer | dropped (repeats title's question) |
| plan | gain and "what current practice achieves" definitions, over every eligible patient | kept |
| plan | PAR definition, gain = minus PAR(reference=1), achieved = PAR(reference=0) | moved to identify-heading (next to the code that names it) |
| plan | offer raises visit, so gain does not adjust for visit; CDE sets every visit to yes | reworded |
| plan | enumeration of the graph's arrows | dropped (restates the drawn graph) |
| plan | missing at random from absent outcome-to-answer arrow | kept |
| data-reading | row contents; true gain is gap 0.6440 vs 0.5641 | reworded |
| association-heading | quick answers use respondents | reworded |
| association-reading | 0.1241 difference compares offered vs not, not everyone vs today | reworded |
| association-reading | offered had higher risk (0.302 vs -0.233), lowers top box | kept |
| association-reading | respondent rate 0.5869 overstates today's (0.5641) because high-risk answer less | reworded |
| protocol-heading | describe study; records meaning, does not change estimate | reworded ("so a reviewer can check it" dropped as not needed) |
| protocol-heading | four changed fields, intercurrent event definition | reworded |
| protocol-reading | strategies; current practice is teams' mix | reworded |
| protocol-reading | no deaths here; deaths break MAR; need another design first | reworded |
| identify-heading | PointTreatment, missingness column, identify lists conditions | reworded |
| identify-heading | PAR definition and signs (from plan) | moved here from plan |
| identify-reading | well-defined treatment, no interference, rest on standard offer and reserved capacity | reworded |
| identify-reading | data cannot check no hidden confounding or MAR | kept |
| identify-reading | positivity conditions for answering and offer; overlap check probes them | reworded (exact form stays in assessment-heading) |
| identify-reading | today's rate needs only survey conditions | kept |
| estimate-heading | TMLE: three models, correction step weights, NaturalCourseMean | reworded |
| estimate-heading | learner bullets (pairwise products, true form, flexible classifier safer, cross-fitting) | reworded |
| estimate-heading | Runtime bullet: a fixed seed | dropped (repeats setup-heading "Every fit sets its seeds") |
| estimate-reading | gain 0.096 (0.074 to 0.117) from par; p-value tests zero | reworded |
| estimate-reading | fit kept the 967 missing-outcome patients | reworded |
| estimate-reading | Probability limits are the caps | dropped (caps are defined in assessment-heading, not needed here) |
| estimate-reading | interval valid in large samples with reasonably accurate models | kept |
| estimates-reading | intervals contain truths; shares 0.1661 and 0.1515; supported meaning | kept |
| estimates-reading | experimental when no study does | dropped (not needed; no result here is experimental) |
| failure-heading | common mistake reports ATE as gain | reworded |
| failure-reading | ATE 0.1828 = 0.0872 + 0.0956; interval misses 0.0799 | reworded |
| failure-reading | 0.563 not offered; ATC < ATT (0.1412 vs 0.1957) because teams favor high-risk | reworded |
| failure-reading | ATE as gain would promise what practice already delivers | dropped (repeats this cell's first sentence and the title) |
| ratios-heading | RiskRatio and OddsRatio definitions | moved after Go deeper (own section, heading now level 3) |
| ratios-heading | some readers expect a relative effect | dropped (empty opener) |
| ratios-reading | RR 1.3742 (1.2846 to 1.4700); OR 2.1379 further from 1, gap large as top box common | moved after Go deeper |
| ratios-reading | like the ATE both compare everyone with no one | dropped (heading says so) |
| direct-heading | would offer help with guaranteed visit | dropped (repeats heading question) |
| direct-heading | replace/intermediate_learner/ControlledDirectEffect roles | reworded |
| direct-heading | in-sample fit, because that is the setup its study checks | reworded |
| direct-heading | cleverly does not cross-fit this fit with missing outcomes | dropped (the reason given is the study setup; the refusal is owned by the technical reference) |
| direct-heading | added conditions: visit positivity, no visit-outcome confounder, answering not depending on visit | reworded |
| direct-reading | 0.1153 (0.0592 to 0.1724) contains 0.1160; does more than produce visit | reworded |
| direct-reading | different fits, no interval for difference; holding at no could differ | reworded |
| assessment-heading | positivity need; division by chances; caps 0.0095 and 0.01; calibration slope | kept |
| assessment-heading | these are what the code calls nuisance models | dropped (library word, not in the output) |
| assessment-reading | nothing needs attention, no cap reached | kept |
| assessment-reading | smallest chances above caps | dropped (repeats "no patient reached a cap") |
| assessment-reading | slopes near 1; PASS means weighted errors average zero, interval relies on it | reworded |
| assessment-reading | attention or FAIL means fix models or data first | reworded |
| assessment-reading | direct-effect fit thinner, 0.0045, caps per model, widens interval | kept |
| tilt-heading | worry about differential non-response, either direction shrinks gain | reworded |
| tilt-heading | missingness_tilt recomputes without refitting; gamma meaning | reworded |
| tilt-heading | the code calls each option an arm | dropped (the code comment defines arm) |
| tilt-reading | zero at 1.912, odds factor 6.77 both directions; offer OR about 2 | reworded (points to the ratios under Go deeper) |
| tilt-reading | moving only offered never erases gain | kept |
| tilt-reading | whether survey could miss that strongly is a judgment | dropped (repeated caveat; interpret states the assumption) |
| sensitivity-heading | confounder definition; cannot bias today's rate, can bias everyone-offered rate | reworded ("compares no options" reason stays in identify-reading) |
| sensitivity-heading | bound on everyone-offered rate minus today; cf_y and cf_d meanings; benchmark yardstick | reworded |
| sensitivity-reading | discharge_risk-strength range 0.0623 to 0.1289, ignores sampling error | reworded |
| sensitivity-reading | outcome-side strengths 0.041 or less; tipping 0.016 below 0.047 | kept |
| sensitivity-reading | much stronger unrecorded outcome cause swaying the offer could erase gain; staff judge | reworded |
| interpret | gain 0.096 (0.074 to 0.117) counting non-responders; current practice 0.087; ATE 0.183 wrong number | reworded |
| interpret | guaranteed visit would not replace offer | kept ("still helps with every visit set to yes" dropped, repeats direct-reading) |
| interpret | MAR assumption, 6.77 both arms; no confounder for offer, or for visit for the direct effect | reworded |
| interpret | one simulated sample, not general performance | reworded ("with a known answer" dropped, repeats title) |

## Round 2: review fixes

| cell | claim (short) | fate |
| --- | --- | --- |
| estimate-heading | three learner bullets | kept (restored as three list items after a rewrap merged them) |
| estimate-heading | each model can be any scikit-learn classifier | reworded (folded into the bullet: "a flexible scikit-learn classifier") |
| title | confounding is the more fragile assumption "on this page's checks" | reworded (qualifier restored) |
| interpret | guaranteed visit would not replace the offer | reworded (finding restored: still raises the rate by 0.115, 0.059 to 0.172, with every visit set to yes) |
| interpret | refit checks behave as expected but test the ATE, not the gain | added (persona Q7) |
| interpret | an unrecorded factor that predicts the outcome well could erase the gain | dropped in round 2, restored in round 3 |
| interpret | 30-day rate | reworded ("top-box rate"; the 30-day horizon is stated in the title) |
| assessment-reading | an attention flag or FAIL means fixing models or data first | reworded (replaces the unclear "Otherwise") |
| assessment-heading | the gain predicts every outcome with the offer, so positivity is needed | reworded (the need is kept; the division-by-chances sentence gives the reason) |
| plan | graph shows what we assume causes what | reworded ("The analysis rests on what the graph leaves out.") |
| protocol-reading | strategies are offer vs usual support; current practice is the teams' mix | reworded |
| evalue-reading (after Go deeper) | 2.09 with both offer and outcome explains away RR 1.374; 1.89 pulls interval to no effect | added |

## Round 3: verification fix

| cell | claim (short) | fate |
| --- | --- | --- |
| interpret | an unrecorded factor that predicts the outcome well could erase the gain | kept (restored; the page's only conclusion on the missing-confounder result) |
| title | about 10 more top-box patients per 100 | dropped (restates the 0.0956 gain in the same sentence) |
| tilt-heading | moves outcomes "in steps", recomputes "without refitting the models" | reworded ("without refitting"; the code cell shows the gamma steps) |
