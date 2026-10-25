# Accuracy review 1: schedules-and-intensity.ipynb

Reviewer: a fresh Opus medium agent with repository access, read-only. Inputs: the reader's view
and `key.md` at round 1 (cleverly-tmle 766b281d). Outcome: key approved with amendments; three
major and eight minor findings, none blocking. Every finding was fixed before persona round 1
(see the fix notes at the end).

## Key

Approved, with amendments.

- Q7 approved. Grade point (c) on the larger weights and smaller effective sample size; a link to
  the interval width is optional.
- Q4: add that the tilt's interval still needs the outcome model not to be badly wrong (the
  study's `single_robustness` cells, right treatment model and constant outcome model, covered
  0.894 at n = 8,000 and 0.907 at n = 16,000). Credit the 4.6 SE swap only as "recording errors
  matter".
- Q4 (doses): "invertible on each piece".
- Ledger amendments: the rate condition and `single_robustness` cells as sources of the estimate
  Details; the sensitivity mechanism claim (false, F2); the route table as source for
  invertibility; drop or add the `q_bounds` label claim; the second study's source is the cell
  `point_vector_classifier__correctly_specified` and the Limits row "the classifier is a
  one-feature oracle"; "within 3%" (false, F4); success as a protocol definition only (the law
  draws success directly).

## Findings

| # | cell | quote | class | what is wrong | fix |
| --- | --- | --- | --- | --- | --- |
| F1 | estimate Details | "a product of two errors: the outcome model's error and the treatment model's error ... zero, whatever the outcome model" | major | the first factor is the error of the tilted mean, which carries both models; a correct g keeps the estimate centred but the interval still needs the product rate; the study's right-g, constant-Q cells undercovered | reworded; the undercoverage and the sweep stated |
| F2 | sensitivity-reading | "because the refitted treatment model carries the swapped schedules into the doubled odds" | major | quadrature: swapped g with true Q gives 0.0219, swapped Q with true g 0.0164, both 0.0170, truth 0.0208; the drop comes from the blurred outcome difference | reworded |
| F3 | dose-identify-reading | "the raise can be undone" | major | a capped Shift is invertible only piecewise; the classifier route never computes the inverse | reworded |
| F4 | refutation-reading | "within 3%" | minor | SE/SD 0.97 to 1.04 | "within 4%" |
| F5 | estimate-reading | "a validation study covers this kind of fit" | minor | the row does not vouch for this fit's models | added |
| F6 | interpret | dose conditions absent from the conclusion | minor | positivity and model conditions of the dose answer | added |
| F7 | dose-support-reading | "which is why its interval is the widest" | minor | overstated cause | "which helps explain" |
| F8 | assessment-heading | "A TMLE fit divides by chances" | minor | the tilt never divides by g | reworded |
| F9 | estimate-heading | "The Details below say why" | minor | main-path justification in a dropdown | one sentence moved to the main path |
| F10 | sensitivity-reading | "Swapping 10% of the schedules" | minor | only high and low patients in the top tail swap | reworded |
| F11 | dose-estimate Details | "372 for both (about 380 is expected)" | minor | 372 is 1.8 Monte Carlo SD low | "within simulation noise" |

Checked and correct: every number against the outputs and `sweep.log` (true difference 0.01749);
the weight range and effective sample sizes; the classifier route description ("nearly matches"
because of the cap); the simulated-confounding descriptions; "recording errors only" (outcome
strength 0); the bound refuses both fits (`omitted_variable.py`); both method-evidence rows.
