# Persona review, round 2: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq @ 799c777 (reader view rendered by
`scripts/render_for_reader_review.py`). Fresh isolated reviewer that read only the persona packet
and the page. Summary of its report (16 blocking flags, 7 tell groups, 14 minor; quiz Q1 to Q7
answered with supporting cells; At a glance gave the answer before any code).

## Blocking

- plan: "The effect is the always-minus-never difference, shown with deaths": unclear what "shown
  with deaths" means.
- association-heading: "patients whose recorded offers matched each plan": "plan" reads as the
  health plan; should say schedule.
- data comment: "after a patient leaves the health schedule": typo for health plan.
- estimate-heading: the `pseudo_learner` sentence does not say what the model predicts or what may
  replace it.
- estimate-heading: "correction step" is not explained, though "Check the fit" relies on it.
- assessment-reading: "the 0.01 floor" is explained only in a collapsed Details block.
- assessment-reading: "solved its equation (`score_equations passed`)": which equation, and what a
  failure would mean.
- refute-checks-reading: "Over 20 refits each": the code shows 20 only for `bootstrap_stability`.
- refute-checks output: the `statistic` column is never read; "scatter ratio" does not say what it
  compares.
- refute-checks-reading and refute-generated-reading Details: the probe path is internal; the
  reader cannot open it.
- generated-heading: why real events are treated as leaving follow-up is not said.
- refute-generated code: `history_effect` has no comment; "hazard" is undefined.
- refute-limits: the future-treatment and simulated-confounding checks are not described; the
  negative-control sentence is opaque.
- failure-heading: "`cleverly` refuses that recoding" does not say why it matters; Kaplan-Meier is
  named but not described.
- failure-mode code: outputs are named `risk_regimen[...]` here but `cif_regimen[...]` in the main
  fit, unexplained; the variable name `functional` is opaque.
- contrasts-reading and interpret: "no clear change" can be read as "no effect"; the interval does
  not rule out an increase of up to 5.8 per 100.

## Tells

- Output restated digit by digit in the two 100- and 400-refit Details blocks and in
  refute-fit-reading.
- The reason `SparseInfluenceWarning` is silenced is repeated in four places.
- "a linear regression rather than a classifier"; the elliptical contrast in sensitivity-heading.
- Narration: "Read the table:" (estimate-reading); "Check the intercurrent-event handling"
  (borderline).
- Bullets that open with a backticked test name (refutation-heading, generated-heading).
- Abstract vocabulary: "the shortcut's question", "its study description's ID".
- Backtick density in estimate-heading, refutation-heading, refute-checks-reading,
  refute-generated-reading.

## Minor

association-reading claims about risk factors come from the simulation; "differs ... by sampling
variation" asserts a cause; protocol-heading benefit is thin; identify-heading says "prints the
formula" but the output prints a method name; `navigation_nodes` and "nuisance" glossed only in
passing; "the second match the simulation" rereads; `Runtime(...)` unexplained; "bound" unexplained
in sensitivity-heading; the enrollment-model sentence in sensitivity-reading lacks a reason;
"another question" in interpret is vague; the refute-checks study sentence is dense; "exact theory"
vague; "doubly robust" and "consistent" undefined in Details (acceptable); "ordinary" in the
method-evidence link titles; ragged source line breaks.

## Quiz

Q1 to Q7 correct against the key, with the cited cells. Q5 noted no hint for `history_effect`.

## Structure

Headings that did not predict content: "Set up the analysis" also holds the four assumptions; "Check
the fit" is an overlap and weights check; "The data" opens with the setup cell. The death-as-dropout
section interrupts the checks on the main result.
