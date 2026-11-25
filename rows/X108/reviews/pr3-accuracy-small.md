# PR3 accuracy review: small-trim notebooks (X108 part e)

Reviewer: accuracy-small. Commit 9e439343 against parent 6a67283a, worktree /tmp/claude-0/wt/pr3.
Method: markdown-cell diff by cell id for each page, read against the stored outputs of the
section's code cells, the claim ledger in `rows/X108/claims/<stem>.md`, and the dropdown rule in
`docs/development/writing-for-readers.md` (a dropdown holds formulas, exact conditions,
derivations and probe numbers, no main-path explanation). `pytest tests/unit/test_documentation_runtime.py
-k "gated_reader or narrated_decimal"` passes (66 passed) on the worktree.

Severity: **high** = a claim is now false or a main-path reading was moved into a dropdown;
**medium** = a condition or emphasis became misleading; **low** = clarity, no falsity.

## Summary of open findings

| page | cell | severity | finding |
| --- | --- | --- | --- |
| collaborative-tmle | `sensitivity-reading` | high | the reading of the staffing row (lower limit -0.204, actual-share limit 0.027, success-side 0.0073) moved into the dropdown; the main path no longer reads two printed outputs, one of which crosses zero |
| collaborative-tmle | `tmle-reading` | high | "The ATT and ATC rows ... are not used here": the stored summary has no ATT or ATC rows |
| separable-effects | `title` | medium | "above all" ranks no-confounding and frailty over the isolation conditions, which the supplement numbers rest on most and which only a trial of the separated parts could test |
| point-treatment-tmle | `assessment-reading` | low | the page-specific verdict "that matters little here" now sits in the new dropdown; the main path raises the smoothing caveat without resolving it |
| point-treatment-tmle | `sensitivity-reading` | low | the note that explains why the bold line crosses right of 0.24 in the figure moved into the dropdown |
| conditional-effects | `data-reading` | low | "one row is one customer" is no longer said; the outline asks for what one row is |
| survey-nonresponse | `identify-reading` | low | "The two chance conditions" no longer names the treatment-overlap one |
| sequential-offers | `data-heading` | low | "draws ... and the true values" reads as if the true values were drawn |

Pages with no findings: plots, dose-response, randomized-pilot, interventions,
longitudinal-survival, model-based-over-time, msm-projections.

---

## plots

No findings.

- Structure: `interpret` now sits after `tilt-reading` and before `## Go deeper`, which opens
  `node-overlap-heading`; the three moved lessons are level three. The outline matches
  `docs/development/example-notebooks.md` (conclusion, then Go deeper, then Where to go next),
  and the gated test confirms one level-two Go deeper after `interpret`.
- `interpret`: "the coverage figure under "Go deeper" needs a simulation that you design" is
  right: the coverage (zipper) figure is the third lesson under Go deeper, "Do a method's
  intervals cover the true value?". "The three confounding figures" still names the three
  main-path figures (E-value, gamma bound, simulated confounding).
- The new lead in `node-overlap-heading` ("offers at several visits, exact event times, and a method
  run on many simulated samples") matches the three sections' data (two-visit dataset, exact-time
  dataset, repeated simulation). No prose was cut, so no claim was lost.
- At a glance still mentions "how often a method's interval misses"; that figure is now under Go
  deeper, which is acceptable for a summary cell.

## dose-response

No findings.

- `method-evidence` opens `## Go deeper` with "How we know the method works" at level three, and
  `deeper-heading` lost its level-two line; the outline row for method-evidence explicitly allows
  this. `interpret` precedes it. No main-path text refers forward to the moved section. No prose
  changed.

## randomized-pilot

No findings.

- `plan`: the dropped sentence repeated the graph fence's legend, which still defines W (including
  `discharge_risk`), R, A, Y and U.
- `estimate-reading`: the dropped "a correctly specified fitted treatment model ... printed interval
  is no narrower" is carried by the pre-existing Details paragraph 2 (smaller true spread, reported
  SE too large, interval conservative; Moore and van der Laan 2009, Sec. 4.2). The Details states it
  slightly differently (SE too large rather than "no narrower than with recorded chances"), but the
  practical advice "Use the recorded chances when you have them" stays on the main path, so nothing
  false results.

## point-treatment-tmle

**Finding 1 (low).** Cell `assessment-reading`. Quoted: "The check describes the fitted model,
which can smooth over thin edges." followed by the new dropdown "Details: fitted against true
probabilities ... That matters little here, because even the true probabilities stay above 0.05."
- What is wrong: the probe numbers (0.0027 against about 1.9%) belong in a dropdown, but the verdict
  for this page ("matters little here") is a main-path reading. The main path now raises a caveat
  and leaves the reader without the answer.
- Evidence: rule on dropdown contents in `writing-for-readers.md`; the moved text is the cell's
  conclusion, not a formula or probe number.
- Fix: keep the numbers in the dropdown and end the main-path sentence with "...thin edges, though
  here even the true probabilities stay above 0.05." (about 9 words; page is at 1,974).

**Finding 2 (low).** Cell `sensitivity-reading`. The sentence "The bold line in the figure leaves out
sampling error, so at the top edge it crosses a little to the right of 0.24." moved into the
dropdown.
- What is wrong: the main path describes the bold line ("where the low end of the estimate's range
  reaches zero") and then quotes 0.24 for the *lower limit*. A reader who looks at the figure sees
  the line cross at the top edge to the right of 0.24 and gets no main-path reason. It is a figure
  reading, not a formula or probe number.
- Evidence: `sensitivity` output prints "weight-side strength that pulls the lower limit to zero at
  cf_y = 1: 0.24"; the bold line is the estimate's range, which ignores sampling error.
- Fix: optional. Either restore a short clause ("the bold line, which ignores sampling error,
  crosses a little to its right") or accept with a reason.

Other changes check out: the dropped "probabilities near 0 or 1" warning sign is stated in
`assessment-heading`; the dropped "capped at 1" note for `discharge_risk` is in the dropdown with the
gain 1.3360 and the printed cf_y 1.0000; "a death before day 30 counts as the worst score" matches
the protocol output ("The protocol scores death before day 30 as the worst transition score");
"needs two helper models" is carried by `estimate-heading`; `failure-reading` rewording keeps both
claims.

## separable-effects

**Finding 3 (medium).** Cell `title` (At a glance). Quoted: "These numbers rest on conditions no
data can check, which "Set up the analysis" lists: above all, that age and prior admissions capture
every common cause of the dose, leaving follow-up and the events, and that no unrecorded factor,
such as frailty, affects both events."
- Is it still accurate: the pointer is right (the seven conditions are listed in `identify-reading`
  under "Set up the analysis"), and both named conditions are real and untestable. But "above all"
  is a ranking, and for the supplement numbers, the page's headline novelty (-13.6 and +1.0), the
  conditions that matter most are the isolation conditions now dropped from At a glance: the fluid
  part changes death only through readmission and the potassium part readmission only through death,
  and the supplement blocks the potassium part and nothing else. `identify-reading` says "only a
  trial that gave the two parts apart could test the last three", and `interpret` says the
  supplement answer "needs outside evidence, such as a trial, that the supplement blocks the
  potassium part and nothing else". Naming frailty (one of the three supplement conditions) while
  omitting the other two gives the wrong emphasis. The At a glance outline row asks for "the one
  caveat that matters most".
- Evidence: `identify-reading` bullets; `interpret` paragraph 2; `plan` "assumed absent" line.
- Fix (about +15 words; page is at 1,975, so trim elsewhere or drop "above all" phrasing):
  "...above all, that age and prior admissions capture every common cause of the dose, leaving
  follow-up and the events, and, for the supplement, that each part reaches the other event only
  through its own and no unrecorded factor, such as frailty, affects both." Alternatively drop
  "above all" and name the two groups: "no unrecorded common cause of the dose and the events, and,
  for the supplement, that each part acts only through its own event."

Other changes check out: Note [1] in a Details dropdown is interval construction, acceptable; the
dropped `nuisance_models` sentence named a stored attribute, not a reading; "followed" rewording
keeps the meaning.

## sequential-offers

**Finding 4 (low).** Cell `data-heading`. Quoted: "`make_sequential_offers` draws 20,000 simulated
customers, one row per customer and week, and the true values, which real data never give." The
generator *returns* the true values; "draws ... the true values" misreads. Fix: "...and returns the
true values, which real data never give."

Other changes check out: the "three arrows" sentence moved into `association-reading` and the three
numbers match; Note [2] in a dropdown is interval construction; other edits are rewordings.

## survey-nonresponse

**Finding 5 (low).** Cell `identify-reading`. Quoted: "The two chance conditions are partly checked
under "Check the fit"." The cell names only one chance condition (a real chance of a recorded
score); the other, overlap of the offer, is hidden in "the usual four". Fix: "The two chance
conditions, of each option and of a recorded score, are partly checked under "Check the fit"." (+7
words; page at 1,962).

Other changes check out: MAR is defined in plain words in `plan`; the dropped "lower-risk and gain
more" is in `association-reading` and At a glance; the dropped "own interval" rationale is in the
`sensitivity-reading` dropdown, and the main path keeps "from a new correction step for the moved
assumption".

## collaborative-tmle

**Finding 6 (high).** Cell `sensitivity-reading`. The paragraph "Staffing's row reads its weight-side
gain of 0.93 as a share, giving a lower limit of -0.204. At its actual share, 0.48, the limit is
0.027, but a confounder that tied to the offer would need a success-side strength of only 0.0073 to
reach zero." moved into the dropdown.
- What is wrong: this is a main-path reading moved to meet the budget. The `sensitivity` code cell
  prints the staffing benchmark row (one-sided limits [-0.2040, 0.5257]) and a second block computed
  specifically for staffing ("staffing at its actual share of nu^2 (0.48): one-sided 95% lower limit
  0.0270"; "success side, at staffing's share of nu^2: 0.0073"). The main path now reads only the
  readiness numbers, so a reader sees a benchmark whose lower limit is negative and an explicit
  second calculation with no plain reading. The 0.0073 result (a confounder as tied to the offer as
  staffing needs almost no link to success to erase the effect) is the strongest sensitivity finding
  on the page and supports `interpret`'s "thin margin".
- Evidence: stored output of `sensitivity`; dropdown rule in `writing-for-readers.md`.
- Fix: put a plain-words reading back on the main path, e.g. "Staffing's row overstates its strength
  (Details); at its actual weight-side share, 0.48, the lower limit is 0.027, and a confounder that
  tied to the offer would need a success-side strength of only 0.0073 to reach zero." Keep the
  gain-versus-share explanation and the -0.204 in the dropdown. Recover the ~35 words from Finding 7
  and elsewhere.

**Finding 7 (high).** Cell `tmle-reading`. Quoted: "The ATT and ATC rows, effects among offered and
non-offered patients, are not used here."
- What is wrong: the stored `tmle` summary prints one row, `ate`; there are no ATT or ATC rows. The
  pre-trim sentence ("ATT and ATC are effects among offered and non-offered patients, which this page
  does not use") was already stale, and the rewrite now asserts rows that are not in the output.
- Evidence: stored output of cell `tmle` (table holds only `ate      0.163  0.035  [0.094, 0.230]`).
- Fix: delete the sentence (saves 14 words toward Finding 6).

Other changes check out: the dropped `plan` sentence on the key assumption is carried by At a glance,
`identify-reading` and `interpret`; the dropped "cannot show a confounder" in `failure-reading` is
carried by `refutation-heading` ("None can detect a missing confounder"); `interpret` keeps all four
conditions.

## conditional-effects

**Finding 8 (low).** Cell `data-reading`. The rewrite drops "Each row is one customer: age, ...
whether they bought in the following month." `data-heading` says "simulates 8,000 customers", and the
output prints the columns, but no sentence says one row is one customer, which the outline row "The
data" asks for. Fix: start the cell "Each row is one customer. Spend is last year's, ..." (+5 words).

Dropdown check: the new "Details: how the correction term is fitted" holds the exact construction
(log-odds sign, weights, score equations); the main path keeps what the step does and its condition
("as long as the treatment model is right"), and `assessment-heading` now gives the weighting in plain
words. Acceptable. The stand-in definition in `assessment-heading` matches the AIPW pseudo-outcome
(effect + error/g if treated, minus error/(1-g) if not). "only the `ep` method fits" matches the
`identify` output's methods table. The dropped "double robustness" label keeps its condition. No
other findings.

## interventions

No findings. The dropped "two thirds of the gain" is in At a glance; "differ only for patients the
cap holds back" is in `failure-heading`; "the limit must come from the staffing plan" is in
`dose-identify-reading`; true effects 0.7761 and 0.8125 are stated as values, no longer as a
contrast, which is not false.

## longitudinal-survival

No findings. The `identify-heading` absorbed "what each offer is adjusted for"; the sequential
g-formula is still described in words; "effective sample size is about 529, 78.8%" uses the term
defined in `assessment-heading`; the Kaplan-Meier rewording keeps the claim (death treated like
leaving the plan, as if still at risk). The dropped ID sentence repeats `protocol-heading`.

## model-based-over-time

No findings. The column list is printed by `data` and the graph legend in `plan`; `protocol-reading`
"three conditions of the next section that need judgment" matches `identify-reading` ("The first
three need judgment; "Check overlap" probes the fourth"); the dropped fold clause on `q_bounds` leaves
a true, shorter reason.

## msm-projections

No findings. The dropped 94% in `interpret` is in `trend-reading`; the dropped T18 note is covered by
`method-evidence` under Go deeper; the dropped "weaker than 0.394 cannot pull the slope to zero" is in
`sensitivity-heading` with 0.394 in the first paragraph of `sensitivity-reading`; the key-assumption
sentence is carried by At a glance and `identify-reading`.
