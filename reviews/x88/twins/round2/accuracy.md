# X88 twins: accuracy review, round 2

Reviewed: `p2/page.md` (fresh outputs), `p2/report.md`, `p2/persona.md`, `key.md`, round-1
`accuracy.md` and `persona.md`, the probe logs (`generated_outcome_400.log`, `.py`), and `src/cleverly`
(`sensitivity/simulated_confounding.py` flip mask, `validation/nuisance.py` calibration rule,
`data/causal_data.py` `CategoricalEncoding.dropped_level`, `validation/outcome_processes.py`
`BoundedAdjustmentOutcome`). Link anchors checked: `cv-tmle.md#validation-issues-special-to-this-method`,
`results-assessment.md#sensitivity-analysis` and the `validation-methods.md` omitted-variable anchor all
exist, and so do `point-treatment-tmle.ipynb` and `cross-fitting.ipynb`. I edited no repository file.

## Verdict

**FIX NEEDED (small).** All round-1 findings are resolved correctly, and none of the fixes adds an error.
Every number in the prose matches its stored output or the probe log. My own pass found no false
claim. It found two wordings that a reader can take the wrong way (F1, F2) and three minor
imprecisions (F3 to F5). Of the persona's 18 blocking flags, 11 block under the guide. Seven of those
can be fixed for free (code comments or text after "Go deeper"). Four need main-path words, and the
cuts below cover them. Quiz: Q2, Q3, Q5 and Q7 are correct, Q4 is correct apart from one minor item,
and Q1 and Q6 are partly correct.

## Round-1 findings: resolution

| id | status | evidence in p2 |
| --- | --- | --- |
| A1 | resolved | `interpret`: "That is the gain from no tobacco at any time in the pregnancy; a mother who quits partway through is recorded as a smoker." (but see F1) |
| A2 | resolved | `overlap` comment "five pairs of limits, b and 1 - b"; reading "across the five pairs of limits" |
| A3 | resolved | "0.954, below the upper limit, so no smoking pair is capped". Correct: the 105 smoking pairs are *raised* to the lower limit, and none are capped at the upper one |
| A4a | resolved | "on a correlation-like scale (see Details) ... whose correlations ... are 0.0018, -0.23, and 0.24". The order fits 0, +0.1, −0.1 (−0.2318, 0.2352), and the rounding is correct |
| A4b / L1 | resolved | "Flipping smoking alone, which is not confounding". The flip is `1{U ≥ −Φ⁻¹(s)}` with U independent of W and A (`flipped_mechanism`), so "not confounding" holds. The net rise in recorded smoking (induced association 0.0851) supports "raises both smoking and the weights" at outcome −0.1 |
| A5 | resolved | `gestation-reading` reversal sentence |
| A6 | resolved | `protocol-heading` "optional ... carries an ID" |
| A7 | resolved | `assessment-reading` "Accurate here means close to the true average weight..." |
| A8 | resolved | `interpret` "that smoking did not change the 18 facts" |
| A9 | resolved | Details "passes on bias ... says nothing about the interval". This matches the log: "standard-error ratio and coverage withheld" |
| A10 | resolved as an accuracy fix | the sign clash is gone. The persona still cannot parse it (P1 below), and the second sentence drops a condition (F2) |
| A11 | resolved | "did its job" |
| A12 | resolved (legend) | legend has 18 items, including "whether these medical items were recorded". The title grouping is unchanged (optional) |
| A13 | resolved | `data-heading` drops the covariate claim. The Details has pooling and "not recorded" |
| L2 | resolved | key ledger records both fates |
| overlap clause | resolved | "which weigh only their small odds of smoking in the ATT" (weight g/(1−g)) |
| `Targeting`, `cf_d`, CV-TMLE | resolved | fit-heading bullet; sensitivity-heading; method-evidence "the TMLE with cross-fitting used here" |
| covariates = 60 | resolved, true | `CategoricalEncoding` keeps a `dropped_level`. That is 11 string covariates expanded to indicators with one level dropped, plus 7 numeric 0/1 columns, 60 in all |
| calibration next step, "too moderate", biased path, Exchangeability, initial-predictions purpose, "for your own data" comments | resolved | all present |

## Library words (report first-use table)

All have a plain definition at or before first use: ATT (plan), protocol ("describe the study"),
identify ("lists what must be true"), nuisance ("two helper models"), positivity/overlap, targeting
and q_bounds (fit bullet), placebo/random_common_cause/subset (bullets), verdict (at use), sensitivity
analysis (the question), cf_y/cf_d (heading; see P12 for "weights"), benchmark ("refitting without
it"), robustness value (at use), cross-fitting (fit bullet, before the method-evidence hit), CV-TMLE,
L0/L1/L2 ("shows the numbers without a pass or fail"), E-value (heading). "method evidence" is a
false positive (link path). "folds" is covered only by the `CrossFitting(n_folds=3)` bullet. That is
acceptable, because its one later use is under "Go deeper".

## Dropdowns

None of the six holds main-path explanation. The att-fit Details holds the exact interval condition
and the main path keeps the plain version. The sensitivity Details holds the definitions and the
benchmark caveat, which round 1 accepted. The 400-refit Details holds probe numbers.

## Accuracy findings (my pass)

| # | cell | quoted text | problem | evidence | fix (main-path words) |
| --- | --- | --- | --- | --- | --- |
| F1 | `protocol-reading` | "\"No smoking\" means no tobacco use at any time in the pregnancy, whether the mother never smoked or quit." | "or quit" reads as "quit during the pregnancy". That contradicts `interpret` ("a mother who quits partway through is recorded as a smoker") and the protocol code ("quitting before the pregnancy"). | `protocol` `assumption_rationale` and `treatment_versions` | "...whether the mother never smoked or quit before it." (+2) |
| F2 | `title` | "One twice as tied to birth weight could stretch the interval to no loss." | It drops the condition: the 1.9× tipping point holds at alcohol's smoking-side strength (cf_d 0.1822). A factor twice birth order's outcome tie and weakly tied to smoking would not reach zero. `interpret` keeps the condition ("with alcohol's on the smoking side"). | `sensitivity` bisection at `strongest_d` | Merged into P1 below ("with the same link to smoking") |
| F3 | `refute-generated-reading` (Go deeper) | "With 400 refits, run once for this page, the check passes." | The pass covers bias only, and the Details says so. The main sentence reads as a full pass. | log: SE ratio and coverage withheld | "...the bias check passes." (free, after Go deeper) |
| F4 | `refute-heading` | "These checks change the data in a known way and refit 20 times." | The fit is refit 20 times per test, 60 in all. | `refute.py` 20 replicates per test (round-1 check) | "refit 20 times each" (+1) |
| F5 | `interpret` | "Among same-sex twin pairs born alive in 1989–1991 whose mother smoked" | It leaves out "US", which the title and protocol carry. This is minor, because the title states it. | protocol target population | optional "born alive in the US in" (+3) |

## Persona blocking flags: triage

"Free" means a code comment or text after "Go deeper".

| # | cell / flag | blocking? | smallest fix | main-path words |
| --- | --- | --- | --- | --- |
| P1 | title sensitivity sentences ("as tied to ... One twice as tied") | **yes** (the caveat the reader must repeat, with no measure). Also covers F2 | "Even a missing factor that predicts birth weight as well as birth order and smoking as well as alcohol use, the strongest recorded facts, would leave a clear loss. One twice as predictive of birth weight, with the same link to smoking, could stretch the interval to no loss." | +4 |
| P2 | protocol field names (`time_zero`, `intercurrent_event_handling`, `interference_unit`) | **yes** (code the reader fills in, with unexplained vocabulary) | Code comments: `# time_zero: when follow-up starts.` / `# intercurrent_event_handling: events after time zero that change or hide the outcome.` / `# interference_unit: the unit whose treatment affects only its own outcome.` "Exchangeability", "Consistency" and "Positivity" already carry plain text or are defined in `identify-reading` | free |
| P3 | protocol purpose | no. The ID is the stated purpose, and the step is optional | optional code comment: `# Writing this before the fit fixes the population and comparison before you see the estimate.` | free |
| P4 | att-fit header lines | no (R12 is met: the reading points to the table) | optional att-fit Details sentence: "The header lines record the method's settings; the propensity limits are read in "Check the fit", and the two hashes identify the data and the fold split." | free |
| P5 | att-fit-reading negative number vs "lowered 173 g" | **yes** (the sign convention is never put in words) | "The bottom table gives -173.27 g: smoking made each twin about 173 g lighter (95% interval -190.66 to -155.88 g)." This replaces "The answer is in the bottom table: -173.27 g, with a 95% interval of -190.66 to -155.88 g." and also removes the narration tell | +1 |
| P6 | 2,405.0 vs 2,427.2 "why this matters" | **yes** (number with no meaning). The persona's guess is correct: 2,427.2 − 2,405.0 = 22.2 = 195.5 − 173.3 | Replace "a little less than the 2,427.2 g of the non-smoking pairs" with "so background explains 22 g of the 196 g simple gap" | −1 |
| P7 | calibration "asks for a review" with no action | **yes** (no next step) | Replace "asks for a review of the treatment model, such as trying a richer learner, but it" with "suggests refitting with a richer treatment learner before you report; it". This matches the library note "Review the learner before you change the model" (`nuisance.py` `_calibration_finding`) | −3 |
| P8 | `('support', 'nuisance_models')` not mapped | **yes** (library names in output, no plain mapping) | "Two checks need attention: `nuisance_models` (the calibration slope) and `support` (overlap)." in place of "Two checks need attention." | +7 |
| P9 | why the lower-limit flag matters | no (the next cell answers it with the truncation curve) | optional: "...which 6,686 pairs are raised to, because changing that many predictions could move the estimate." | (+9, optional) |
| P10 | overlap histogram and gestation figure have no reading | no (the readings use the same quantiles and the table) | code comment in `overlap`: `# Look for the range where only smoking pairs appear: there, non-smoking counterparts are scarce.` | free |
| P11 | "may be a little narrow", no action | no (the action is to report the caveat, which `interpret` does). A numeric widening from one uncalibrated test (p = 0.04) would overclaim | none | 0 |
| P12 | cf_d "weights the estimate gives each pair" vs birth weight | **yes** (the term collides with the outcome) | "measured on how much the estimate counts each pair" | 0 |
| P13 | `move (g)` and "one-sided 95% limits" have no reading | no for the main path (no prose uses them). Fix free | Code comments: `# move (g): how far the estimate shifts when that covariate is left out.` and `# The limits are the shifted estimates widened by one-sided 95% sampling error.` These match the output: −173.27 ∓ 114.0, widened by about 1.645 × 8.87 ≈ 14.6, gives [−302.0, −44.4] | free |
| P14 | simulated confounding: why flips, three scales, what it adds | **yes** (purpose unclear) | heading cell (free): "A variable is a confounder when it changes who smoked and also shifts birth weight; the test makes it change who smoked by flipping records. Unlike the bound, it refits the whole method, so it shows how this fit reacts, but only at the nine simulated strengths." Keep the scales in Details | free |
| P15 | `L1`/`L2`/`rung` vocabulary | no (defined at use) | none | 0 |
| P16 | bias 0.2523 outside the band with 10 draws | **yes** (an apparent failure left unread) | `refute-generated-reading` (free): "The bias of 0.25 lies outside the band, but with 10 refits its interval (-0.37 to 0.87) is too wide to count as a failure." | free |
| P17 | probe path in Details | **yes, minor** (the evidence cannot be reached; "probes" is internal vocabulary) | link the script to the repository on GitHub at the commit, and call it "a script in the cleverly repository" | free |
| P18 | E-value "risk ratio 0.7798", a risk of what? | **yes** (the reader cannot explain the E-value) | `evalue-reading` (free): "...converts the effect into an approximate risk ratio, 0.7798, for twins weighing above a cutoff, using the standard deviation of 630.6 g." Chinn's step maps d = −173.3/630.6 to log OR = 1.81·d on a dichotomized outcome, and a negative d gives OR < 1 for the upper category | free |

Persona tells worth taking, with the cuts:

- `title`: "The interval may also be a little narrow. The records also hold" has "also" twice. Drop both (−2).
- `plan`: "The graph shows what we assume causes what." is narration. Delete it (−8). The legend and the
  next paragraph say it.
- `association-reading`: "(95% interval -209.7 to -181.2 g)" restates the output, and no later
  reading uses it. Delete it (−7). The four-decimal shares could become percentages, which costs no words.

## Word budget

Main path at 1,993. Additions: F1 +2, F4 +1, P1 +4, P5 +1, P6 −1, P7 −3, P8 +7, P12 0, which is **+11**
(+20 with optional P9, +23 with F5). Cuts: "also" ×2 −2, plan narration −8, crude interval
restatement −7, which is **−17**. Net: 1,987 without the options. With P9, also cut "here" in
`gestation-heading` ("would be wrong here", −1) and drop F5. That gives 1,995.

## Quiz grades

| Q | grade | reason |
| --- | --- | --- |
| Q1 | **partly correct** | It has the program framing and the ATT among smoking mothers. It leaves out the scope (same-sex, two live births, reporting states and years) and "no tobacco at any time; a partway quitter counts as a smoker". The persona does give the latter, under Q6. It did not cite `load-data-reading` or `interpret`. This is a reader miss: the cited `plan` says only "had she not smoked", and F1's ambiguity in `protocol-reading` does not help. |
| Q2 | **correct** | It has 173 g lighter, 156 to 191 g, sampling only and possibly narrow, the scope, and the crude 196 g overstating it. The cited cells support it. |
| Q3 | **correct** | Unmarried and less educated, both lighter among non-smokers; birth order the other way (`association-reading`). |
| Q4 | **correct, one minor gap** | It has every key item: confounding, the smoking record, A on C, selection with unequal weights, unstated pairs, overlap (partly checkable), consistency, no interference, and accurate models. It leaves out "birth weights recorded correctly, partly checked by the plausibility rule". That is a small page gap, because `plausibility-heading` never names it as an assumption. |
| Q5 | **correct** | Every key item and more. Its note that the `association` comment does not name `factors` is fair (a free comment fix: `# ... edit the factors dict`). |
| Q6 | **partly correct** | It has survival, singletons, years and states, the split through gestation, partway quitting, no proof of causation, "smoking helps early twins", that the checks do not detect or bound confounding, and the 400 pass. It is missing the bound's modest margin (about twice birth order's outcome strength with alcohol's smoking strength brings the interval to zero) and that the refutation checks give no pass or fail here. The first miss traces to P1: the persona could not parse the title sentence. |
| Q7 | **correct** | The collider mechanism, the mediator point, and "neither the whole effect nor the part that bypasses gestation". The cited cells support it. |

## Findings, numbered

1. F1 `protocol-reading` "whether the mother never smoked or quit": add "before it" (+2).
2. P1/F2 `title` sensitivity sentences: use "predicts ... as well as", and keep "with the same link to smoking" (+4).
3. P5 `att-fit-reading`: say in words that −173.27 g means 173 g lighter (+1).
4. P6 `att-fit-reading`: "so background explains 22 g of the 196 g simple gap" (−1).
5. P7 `assessment-reading`: "suggests refitting with a richer treatment learner before you report" (−3).
6. P8 `assessment-reading`: map `nuisance_models` and `support` to their plain names (+7).
7. P12 `sensitivity-heading`: "how much the estimate counts each pair", not "weights" (0).
8. F4 `refute-heading`: "refit 20 times each" (+1).
9. Free code comments: P2 (protocol fields), P10 (overlap plot), P13 (`move (g)`, one-sided limits), and optionally P3 and the `association` `factors` dict.
10. Free Go-deeper text: P14 (purpose of the simulated confounder), P16 (bias outside the band with 10 refits), P17 (link the probe script), P18 (risk of what), and F3 ("the bias check passes").
11. Cuts: the two "also" in `title`, the `plan` narration sentence, and the crude-interval restatement in `association-reading` (−17).
12. Optional: P9 (+9, with the "here" cut), F5 ("US" in `interpret`), P4 (att-fit Details header sentence).
13. Update the key ledger row for over-adjustment ("a biased path that they open" is now "a bias that adjusting for them creates..."). Re-execute only if code strings change. Comments do not change outputs, but rerun `python -m tests.prose` and its ledger.
