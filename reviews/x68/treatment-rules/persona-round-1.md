# Persona round 1 (fresh Opus medium reviewer, reader's view only): not passed

Quiz: Q1 to Q7 correct and supported by the cited cells. At a glance gave numbers before any code
but did not answer its own "who should get it", gave the rule only as a share, and led with the
fold caveat before saying what a rule is.

| flag | class | remedy |
| --- | --- | --- |
| At a glance: fold caveat before a rule is explained; "who should get it" unanswered; no comparison for the rule | blocking | At a glance now leads with who the rule offers, compares 71.7% with the 67.0% under the staff's own choices (printed in `rule`), and says how the ten versions are learned and scored |
| how to get an honest number for the rule you would deploy | blocking | `rule-reading`: `cleverly` has no interval for that one rule; when the fold rules settle on one rule the full-sample rule settles on the same one, so the fold value is the guide |
| overlap used before it is defined | blocking | `identify-reading` defines it in place |
| "outer folds" in the output | blocking | `identify-reading` glosses it |
| "clear best rule" wording and purpose | blocking | `identify-reading`: the offer has some effect for almost every patient, so the rules do not flip at random |
| `regimes.values[:, 1, 0]` | blocking | comment says what each axis is |
| `score_equations passed`, `nuisance_models` | blocking | `assessment-reading`: the average remaining correction is zero; the two fitted helper models |
| effective sample compared with an unprinted number | blocking | `assessment` prints the 1152 patients whose offer matched the rule; callback pins it |
| "counterfactual mean under each declared regime" | blocking | `lottery-reading` translates it |
| `density_kind="known"`, `Static`, `RegimeMean`, `reference=` | blocking | `lottery-heading` says what each does |
| "gains more than offering to everyone" rests on the truth | blocking | `gains-reading` marks it as the simulation's truth |
| the offer-side strength | blocking | `sensitivity-reading`: the share of the variation in the correcting weights that comes from the confounder |
| is 0.076 / 0.039 large? | blocking | `sensitivity` prints living alone's strengths (0.003, 0.002); the reading gives the manager the tipping strength 0.039 (`example-notebooks.md` rule: quote the tipping strength, not "stronger than") |
| why refit with `RegimeContrast` | blocking | `sensitivity-heading`: the check reads a row of the fit, and the gain was built after it |
| purpose of the generated tests at 20 refits | blocking | reading: meant to run with 400, the number its study used; 20 keep the page fast |
| `**{keyword: declaration}` opaque; which lines to change | blocking | comments name the keywords and say the declarations set the simulated truth |
| placebo `t` and paired shift unread | blocking | `refute-reading` reads both |
| "X, not Y" habit; fold caveat three times | tell | At a glance and `interpret` reworded; the caveat is stated in At a glance and `rule-reading` |
| p-value caveat repeated | tell | dropped from `lottery-reading` |
| stacked qualifiers in `interpret` | tell | "if the conditions listed under "Name the columns and the question" hold and the models are good enough" (the model condition stays, key review 12) |
| "One simulated sample does not show ..." | tell | dropped (said in the probe paragraph) |
| "law" in the evidence table | tell | "simulated data" |
| code-label bullets | tell | `refutation-heading` written as sentences |
| one-idea sentences; "as the next section explains" | tell | joined; narration removed |
| backticks on output tokens | tell | removed from `estimate-reading` and `identify-reading`; kept on `score_equations passed`, which names the row to look for |
| restated output in `refute-reading` | tell | digits trimmed to the one number each reading carries |
| minor: "Nobody randomized" placement; "per 100" of whom; diagram arrow; meaning of 0 on the need scale; a quarter from where; band guidance; one-sided limits sentence; what the lottery study's known chances imply; `thread_limit` | minor | each reworded or explained |
| minor: "without navigation both lower ..." has no output | minor | retained: it states the simulated law, which the data step describes |
| minor: `protocol` cell length and `[1]` index | minor | retained: the shared X68 study description (plan 3.1); the reading says what changed |
| minor: `C=1e6` reason; probe path | minor | retained |

Main-path words after remediation: 2,492 of 2,600.
