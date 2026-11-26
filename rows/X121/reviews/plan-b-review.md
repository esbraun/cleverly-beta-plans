# Review of `plan-b.md` (X121 part (b), `treatment-rules`)

Reviewed against cleverly-tmle at the working tree in `/home/user/cleverly-tmle` (0.2.8). I re-ran
the plan's probes on the notebook's own namespace (`scratchpad/probe/base.py`) and added three of
my own (`r1.py`: the contrast fit, its truths and shares; `r2.py`: both simulated-confounder
surfaces with summaries; `r3.py`: the EP curve beside the true curve). Every number the plan quotes
reproduces: the contrast rows (0.0481 [0.0293, 0.0669], 0.0229 [0.0074, 0.0385], 0.0487
[0.0191, 0.0782], all `supported`, `T58.combined.fold_evaluated`), `OptimalRuleValue` 0.7174
[0.6900, 0.7433] `experimental`, the option fits (EP 0.7097 T51, blip 0.7196 T39.blip, weighted
classification 0.7176, `repeats=3` 0.7167 T38.split_mean, stacked 0.7174 T42.rows) and the EP
curve values. `learned_rule_truth` accepts the contrast fit (axis `learned_rule`, same rules as
`learned` on every row, truth 0.7174). Timings are small (contrast 0.1 s, EP rule 3.1 s, curve
0.7 s, rule surface 0.3 s). The main path is 1,974 of 2,000 words today.

## Blocking

### B1. The simulated-confounding reading inverts the mislabel test

The plan's lesson 3 says the induced treatment association, -0.033 at treatment strength 0.3,
"shows the treatment cells are not the mislabel case". The output says the opposite. On this fit
the anchor association is +0.019 and the treated share is 0.530, close to one half, where the
tail flip induces almost no association by construction
(`validation-methods.md`, "The binary treatment axis": 0 at pi = 0.5, sign reverses above).
The surface's own note [2] prints "An association near zero says the treatment axis moved the
estimate by misclassification and not by confounding", and `docs/user-guide/sensitivity.md:319`
reads -0.05 as "near zero, so switching treatments mostly mislabelled rows". The regime row of the
sensitivity table also requires the reading to say a treatment-only cell moves the estimate by
misclassification. (The original review's TR-6 made the same error with -0.0446; the plan copied
it.) The reading must say the treatment-axis cells here measure mislabeled offers, not a
confounder.

### B2. The learned rule's surface should be cut (checks rule), not read as a scenario

Probe `r2.py` on `learned` with the plan's grid: 0.7174 moves to 0.5638 (outcome 0.3 only), 0.6988
(treatment 0.3 only), 0.6149 (both), associations +0.019 and -0.033. Two problems:

- The treatment-axis cells are the near-zero mislabel case (B1). The checks rule
  (`example-notebooks.md:337-340`) admits such a surface as a further check "only when it is the
  only sensitivity output that reads the page's own fit". The rule's value already has
  `robustness_value` and `omitted_confounding` in `rule-sensitivity`, so it does not qualify.
- The outcome-only cell moves the value by -0.15 with no association between the simulated cause
  and the offer, so it carries no confounding path. On a value (a level, not a contrast), flipping
  30% of outcomes moves the level directly. A reader would take "-15 per 100 under a moderate
  confounder" as a confounding scenario, which it is not.

Keep only the random offer's surface, which the regime row of the sensitivity table names
(`density_kind="known"`), with the corrected reading from B1. In the TR-18 table row, do not list
`simulated_confounding()` as an analysis to run on a learned-rule value. Name it at most as a
frozen-rule replay that the checks rule governs, and say its outcome cells move the level.

## Should fix

### S1. The deploy paragraph cannot go into a dropdown to pay for words

`writing-for-readers.md:173` says a dropdown holds only formulas, exact conditions, derivations
and probe numbers, and line 259-260 tells the reviewer to "confirm that no main-path explanation
sits in a dropdown to meet the word budget". "The rule you would deploy" is a main-path
explanation, and the plan moves it "to pay for it". Move it under "Go deeper" instead. It merges
naturally with the optimal-value lesson (below, S6): "Which rule to deploy, and the best possible
rule" can hold the deployed rule's true value 0.7175 (`NARRATION_SOURCES` entry moves with it),
the TR-2 in-sample sentence, and `OptimalRuleValue`. That also removes a lesson.

The plan gives no word arithmetic. My estimate: the new heading, intro and reading cost about
130 to 160 words, `interpret` about 25 more and the title about 5, against about 90 for the deploy
paragraph and a little from `lottery-heading`. That lands near or over 2,000. Measure a draft
before committing to the section shape, and look for cuts that are true redundancies: the clear
best rule is stated in `identify-reading` and again in its dropdown, and the share-varies sentence
in the `rule-reading` dropdown repeats the main reading.

The main-path placement of the contrast itself is the right call. The gain over current practice
answers the manager's question ("should we switch to the rule?"), replaces a stale "no interval"
claim in `title`, and `title` may quote only main-path cells.

### S2. The title will show 71.7, 67.0 and a gain of 4.8 that do not subtract

The headline value comes from `learned` (0.7174, printed 71.7). The contrast fit reports the
rule's value as 0.7176 (71.8) and current practice as 0.6695 (67.0, the sample mean), so the gain
is 4.8 while 71.7 - 67.0 = 4.7. If `title` keeps "Under current practice 67.0% did" beside the
gain, the reader sees an arithmetic slip. Drop the 67.0 from the title, or quote both values from
the contrast fit.

### S3. The rule's own value also moves in the contrast fit

The plan's reading says "the comparator values differ slightly from the in-sample fit above". The
rule's value moves too, 0.7174 to 0.7176 (0.717 to 0.718 at three places), because one pooled
fluctuation now targets every column. The rules are identical (checked row by row). Say that the
rules are the same and the numbers differ in the third or fourth decimal because the fit targets
all options together, or print the contrast rows only and not the four values.

### S4. Print and pin the true gain over current practice

The plan prints true gains over no offers and over the random offer only, yet the title quotes the
gain over current practice. Its truth is available: the generator documents the offer law
(`logit g = -0.1 + 0.5 need + 0.3 lives_alone`), so
`treatment_rule_value(lambda d: expit(-0.1 + 0.5 * d["need"] + 0.3 * d["lives_alone"]))` gives
0.6735, and the true gain is 0.7174 - 0.6735 = 0.0439, inside [0.0293, 0.0669]. Mark the line
"simulation only" and have the callback assert `covers`. For the record, the other truths are
0.0653 over no offers (estimate 0.0487) and 0.0318 over the random offer (estimate 0.0229). Both
intervals contain them, but both points sit about one standard error low, so the reading must not
call the estimates close to the truths.

### S5. Wording of the current-practice condition

"Exact only when the outcome model is right or the treatment chances are known" misstates the
owner. The estimands guide says the interval "is right" under those conditions and, otherwise,
"read it as approximate", because no result says it errs on the safe side. Use that, linked. Add
that the simulation meets the condition: the generator's docstring says the page's outcome model
(all pairwise products, logistic) contains the true outcome law. The comparator study
(`learned-rule-contrast-comparators.md`) uses this law shape, these learners and this exact random
offer, which belongs in the `method-evidence` row.

### S6. Cut the generated-outcome refit (TR-8): the checks rule excludes it

The check table's rows run "under the rule that follows the table", and that rule
(`example-notebooks.md:335-341`) admits a further check only when its reading changes or adds to
the page's conclusion "for its target or its data", such as missing outcomes, clusters or events
over time. This page's data have none of those, and the random offer is the supporting fit, not
the page's target. A level-1, R = 20, descriptive `simulated_outcome` and `plasmode` on it adds
nothing that `point-treatment-tmle.ipynb` does not show. Do only the other half of TR-8: tighten
the `refute-reading` sentence to say that the learned rule has no generated-outcome tests yet
(refused: "learned rules have no generated truth yet") and link the point-treatment page. That
also leaves `REFIT_CELLS` with one fewer entry to maintain.

### S7. The rule-options reading compares different targets with the wrong yardstick

"Differences are inside one standard error, so not a ranking" breaks two rules. First, the
Comparisons table (`example-notebooks.md:169`) says to compare numbers only for methods that
estimate the same quantity, or to make the difference the lesson. Each row here has its own
target: the value of that loss's own fold rules, a mean over three splits (`repeats=3`), a
differently weighted average (stacked), or a group value (`strata`). Second, the fits share every
row, so the standard error of a difference is much smaller than each value's standard error.
"Inside one standard error" therefore does not show the rows are indistinguishable. The honest
reason there is no ranking is that `cleverly` refuses a contrast of two learned rules (X11 (c3),
the `_check_against` message: "Their intervals do not hold jointly"). Say what each row
estimates, why its label reads supported, and that the page cannot rank them.

Keep only the rows that teach a distinction:

- `loss="ep"` on need alone (a rule that is easier to deploy and explain), with the curve below.
- One rule learner (`blip` or `weighted_classification`), as "a rule fitted directly rather than
  read off the outcome model", or both in one row pair.
- `repeats=3`, which answers the page's own remark that the value depends on the split.
- `strata=` by living situation, which answers "who should get it" by group. Its overall value
  is 0.7168, not 0.7174, so say why.

The stacked report gives the same number here because every fold holds 200 rows. One sentence
covers EC-28; a table row that repeats 0.7174 teaches nothing.

### S8. The EP curve lesson must show the true curve, not only the true sign change

Probe `r3.py`, the plan's call, against the true marginal effect on the risk-difference scale:

| need | -0.8 | -0.4 | -0.2 | -0.1 | 0 | 0.1 | 0.2 | 0.6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EP curve | -0.239 | -0.156 | -0.092 | -0.057 | -0.021 | 0.015 | 0.049 | 0.164 |
| truth | -0.149 | -0.065 | -0.022 | 0.000 | 0.022 | 0.044 | 0.067 | 0.156 |

On this draw the curve sits up to 0.09 below the truth at low need and crosses zero near 0.06, so
the sign is wrong between -0.1 and 0.06. The curve has no interval (`model=None`) and reads
`experimental`. Printing only "the true sign change at -0.1" hides the size of the offset. Print
the true curve beside the estimate (the "simulation only" formula is two lines from the
generator's documented law), read it as one draw with no interval, and tie it to the lesson that
already exists in `rule-reading`: near the true cutoff the effect is small, so both the curve and
the fold rules place the line too high. Then the EP rule's 0.7097 has a reason. The figure meets
TR-13 and its printed values meet the figure rule. EP sieve selection is cross-validated, so
check that the printed values reproduce at 1e-4 across two machines before pinning them. If not,
the cell goes in `HARDWARE_SENSITIVE_CELLS`.

The title's "Navigation helps high-need patients and harms low-need ones" (TR-12) is the
simulation's truth. A cheaper fix than relying on the curve is to attribute it: "In this
simulation, navigation helps...". The plan leaves the sentence as it is.

### S9. The lottery reading contradicts the new TR-2 sentence

After TR-2 the `rule-reading` dropdown will say `cleverly` does not read the page's `Pipeline` as
fixed-terms until it is marked. `lottery-reading` still says "Warning [1] concerns flexible models,
not this fit". Both are true, but read together they look inconsistent. Say once that the warning
prints because `cleverly` cannot tell this pipeline has fixed terms, which it does
(degree-2 products, unpenalized logistic). The random-offer rows still read `supported` (T20, the
callback pins it).

### S10. Interpret must mention what the Go deeper sensitivity found

The outline (`example-notebooks.md:133-135`) lets sensitivity move under "Go deeper" only if
`interpret` says in plain words what it found. The main-path section stays, so this is not
strictly triggered, but the random offer's surface is the analysis the table names for that fit.
One clause in `interpret` covers it: the surface is a stress test, and its treatment cells measure
mislabeled offers. A `NARRATION_SOURCES` entry is needed only if the clause quotes a decimal.

## Nits

- N1. The plan does not say which `OptimalRuleValue` reading explains the estimate sitting a
  little below the best value (0.7174 against 0.7197). The estimands guide gives the reason: the
  learned rules are slightly worse than the best rule, and the gap shrinks with n. Borrow it by
  link. Also print the label's reason in plain words, not the raw "Nearest row: T03.binary"
  string.
- N2. In the rule-vs-random row, say that the rule offers 0.4475 of patients and the random offer
  0.2468. The scenario's capacity is a quarter, so the rule is not feasible under it. The plan's
  "not a gain at equal capacity" is right; this states what follows from it.
- N3. Design option for the word budget, not required: the contrast fit already estimates the
  random offer's and no offer's values on the rule's folds (0.6947, 0.6689). Today the page
  prints them twice, from two fits. Making the `compare` cell the source of the random offer's
  gain would shorten `lottery`/`gains`. But `sensitivity` and `refute` need `random_fit`, and the
  callback pins the in-sample T20 rows, so the plan's shape is defensible.
- N4. If the deploy paragraph moves to another cell (S1), the `NARRATION_SOURCES` key
  `"rule-reading": {"0.7175": "failure-mode"}` must follow it, or the test fails on a stale entry.
- N5. Filtering `contour` and `elements` from the printed ledger is fine (the table rule asks for
  rows that run, and these did). Name them in the code comment as parts of the omitted-variable
  bound, as the plan says, so the reader is not left wondering what was hidden.
- N6. `method-evidence`: besides the T58 row, add a gap sentence for the EP curve (no study
  covers the curve with this outcome learner; it reads experimental). If any option rows stay,
  their studies (`learned-rule-learners`, `learned-rule-ep`, `learned-rule-split-mean`,
  `learned-rule-strata`) belong in the table too, since "one row for each fit" is the rule.
- N7. Handled correctly: TR-3, TR-15, TR-16, TR-17 (the outline now allows it), TR-19, TR-20 (out
  of scope), and EC-40 through the optimal lesson.

## Callback and test risks

- New fast cells (`compare`, optimal, curve, options) need `check` assertions. The `compare`
  assertions: the labels and rows, `CI > 0` for the current-practice gain, `covers` for all three
  truths (S4), the shares (N2). The plan lists most of these. Add the true current-practice gain.
- `REFIT_CELLS` becomes `("sensitivity", "simulated-confounding", "refute")` if S6 and B2 are
  taken (only the random offer's surface remains, and it reads `random_fit`). Run
  `test_the_derived_refit_cells_are_the_reviewed_ones` after placing the cells.
- The optimal cell and the contrast cell are cheap. The EP rule (3 s) and the curve (0.7 s) keep
  every fast cell well under 60 s. The refit total stays far under 5 minutes.
- `title` and `interpret` may quote main-path cells freely. Any decimal they quote from a Go
  deeper lesson needs a `NARRATION_SOURCES` entry.
- Re-execute with `scripts/execute_notebook.py` after `ruff format`, then run the slow tier for the
  refit cells.

## Verdict

**REVISE.** The main-path contrast section and the optimal-value lesson are sound, and the
numbers reproduce. The simulated-confounding lesson states the opposite of what its output and the
docs say (B1), and it runs a surface on the learned rule that the checks rule excludes and whose
outcome cells carry no confounding path (B2). The plan also pays for the new section by hiding a
main-path explanation in a dropdown (S1), which the writing guide forbids. Fix B1, B2 and S1 to
S7. Then the plan can go ahead with four Go deeper lessons (method evidence, refutation, the random
offer's surface, "which rule to deploy and the best possible rule") plus one combined lesson on
the EP curve and rule options.

## Re-review (Revision 2)

B1, B2, S1 to S3, S5, S6, S9 and S10 are answered correctly. The surface now runs on the random
offer only, with the mislabel reading. The TR-18 row is right. The deploy paragraph goes to Go
deeper, merged with the optimal value. The title arithmetic and the joint-fit wording are fixed.
Four items remain:

- **R1 (should fix): the S4 number is wrong.** The revision gives `truth["ey_natural_course"]` as
  "0.6256...". The true share under the generator's offer law is **0.6735** (probe `r1.py`:
  `treatment_rule_value` with `expit(-0.1 + 0.5 need + 0.3 lives_alone)`). Then the true gain is
  0.0439, inside [0.0293, 0.0669]. A value of 0.6256 would make the true gain 0.092, outside the
  interval. The value is also not "closed form": the offer chance times the outcome chance does not
  integrate in closed form, so compute it by the trapezoid rule, as `treatment_rule_value` does,
  and say so in the docstring. The Monte Carlo test must assert 0.6735 within its error.
- **R2 (should fix, coordinator call): code in a docs PR.** `scope.md` says a finding that needs a
  code change goes to X124 or X123, not into a docs PR. The plan header still says "Docs only".
  Two public additions to `cleverly.datasets` (a new truth key and a new public function) are a
  code change. They are small and result-neutral: no registered study reads this generator's
  truth dict, so no study needs regenerating. Choose one route explicitly:
  1. Accept it in this PR. Relabel the PR as docs plus a datasets helper. Add
     `treatment_rules_effect` to `__all__`, to the table and autosummary in `docs/api/datasets.md`,
     and to `docs/api/object-index.rst`. Give it a numpydoc docstring with `name : type` entries.
     Run `tests.docs_impact` and the API documentation tests.
  2. Keep the PR docs-only. Write the two truths in the notebook's "simulation only" lines from the
     generator's documented law (two short lambdas), and file the helpers under X124.

  Route 1 is cleaner for readers. Route 2 matches the row's rule. In either case, the plan must not
  stay labelled "docs only" while adding API.
- **R3 (should fix): TR-11 (`strata=`) was dropped without a reason.** S7 suggested keeping it,
  because "who should get it" by living situation is the page's own question, and the scope lists
  TR-11. The revised options list omits it. Restore the `strata=` fit (overall 0.7168, groups
  0.7502 and 0.6834, T41.binary supported, with a note on why the overall value is not 0.7174), or
  record why it is cut.
- **R4 (nit): curve reproduction.** "Pinned at 3 places after checking reproduction in the fast
  tier" checks one machine. The EP sieve is chosen by cross-validation. If CI prints a different
  third decimal, move the cell to `HARDWARE_SENSITIVE_CELLS` rather than loosening the reading.
  Keeping both `blip` and `weighted_classification` is acceptable now that the reading says each
  row is a different target.

**Verdict: IMPLEMENT WITH CHANGES.** Fix R1. Settle R2 explicitly before starting. Restore or
justify R3.
