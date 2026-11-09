# X96 plan review (rev 1)

Reviewer: Opus plan review, 2026-11-09. Inputs: `X96-plan.md`, `CLAUDE.md`,
`docs/development/example-notebooks.md` (EN), `docs/development/writing-for-readers.md` (WfR), the
cell dumps in `/tmp/claude-0/nb/`, the notebooks and callbacks at HEAD `85039c81`.

**Verdict: revise, then implement.** The direction is right. Cross-fitting really does repeat
point-treatment's main path: same `navigation_data` law (seed 34 against 21), the same boosted
learners, 5 folds and `q_bounds`. Trimming the checks that are copied across pages is the right
lever, and the method-family table stays intact. But the new rule contradicts three of the
removals, one "keep" describes something the page does not do, and one removal loses a unique
negative finding. Fix B1 and M1 to M5 before you implement.

Note: the working tree of `/home/user/cleverly-tmle` (branch `claude/project-thread-8jjtkz`)
already holds an uncommitted implementation of section 3.1 (cross-fitting notebook and callback).
B1(a) and M4 apply to it as it stands.

---

## Blocker

### B1. The new rule and the sensitivity table contradict three of the removals

Section 2 says every page other than point-treatment "runs ... the sensitivity analysis the
sensitivity table names for its fit, because its conclusion needs them". It edits only the table's
"Add `evalue()` and `simulated_confounding()`" phrases and the MSM slope surface. After the merge
the guide would still require these:

| page | table row (EN, "Sensitivity analysis for each kind of fit") | plan removes |
| --- | --- | --- |
| (a) cross-fitting | point-treatment TMLE **or CV-TMLE**: `robustness_value()`, `benchmark()`, `omitted_confounding()` | the whole main-path bound, cells 25 to 28 |
| (b) collaborative-tmle | C-TMLE: "`robustness_value()`, `omitted_confounding()`, and `simulated_confounding()` on the selecting fit" (base list, not an "Add") | the stress surface on both fits, cells 43 to 45 |
| (c) survey-nonresponse | missing outcomes: "`missingness()` and `tipping_gamma()`, `evalue()` with the missing-at-random plug-in of the outcome SD, and the omitted-variable bound" (base list) | the E-value, cells 41 to 43 |

A reviewer or the next author would then read the guide and put these sections back.

**Fix.** Pick one answer for each row and write it into the plan:
- (a) See M4. Either keep a cut-down bound on cross-fitting, which I recommend, or add an
  explicit sequel exemption to the rule: "a page that refits point-treatment's law, estimand and
  method may cite that page's bound and say so".
- (b) See M1. Either keep a reduced surface on the collaborative fit, or edit the C-TMLE row so
  the surface is optional when the reading shows it only mislabels.
- (c) See M2. Keep the survey E-value, which is the case the row describes, or edit the row.

---

## Major

### M1. collaborative-tmle: the "keep" names a bound the page does not compute

Plan 3.2 keeps the "C-TMLE bound with its declaration", and section 2 cites C-TMLE
`assume_consistent_mechanism` as its model exception. No notebook passes
`assume_consistent_mechanism` or `mechanism_learner` (grep of `docs/examples/*.ipynb` and the
dumps finds nothing). Collaborative cell 32 says "`cleverly` computes this bound only for standard
TMLE", and cell 33 runs `tmle.sensitivity`. The fit is `strategy="oat", oat_design="per_arm"`
(cell 21), which the table says needs a declared `mechanism_learner=`. After the plan, the
simulated surface (cell 44) is the only sensitivity output that reads the collaborative fit itself.
Its reading (cell 45) does show it only mislabels, and that the two fits move together.

**Fix.** Correct the keep-list to say "the omitted-variable bound on the standard TMLE fit, which
does not cover the collaborative selection". Then either:
- keep the surface on the collaborative fit alone, with a smaller grid and a two-sentence reading,
  or
- drop it, change the C-TMLE row (B1b), and add one sentence to the conclusion (cell 35): no
  sensitivity output on this page covers the collaborative selection.

Do not cite `assume_consistent_mechanism` as an example in the rule unless a page shows it, or
say that the example is hypothetical.

### M2. survey-nonresponse: the removals lose a unique negative finding and a unique E-value scale

- **Generated outcomes (cells 37 to 39).** The plan calls them "L1 only". The Details dropdown in
  cell 39 reports the 400-refit probe (`reviews/notebook-review/probes/sn-refute/probe.py`):
  `simulated_outcome` reads a bias of -0.134 in (-0.232, -0.03598), outside the band, while
  `dummy_outcome` and `plasmode` pass. The likely cause is the boosted model on a bounded score.
  This is the only failed generated-outcome reading on a missing-outcome fit, and it is not
  redundant: point-treatment's 400-refit run passes, but that fit has no missing outcomes (cell
  36). Cell 37 also states "a missing score stays missing", and the callback
  `_check_generated_outcomes` asserts the probe log. The plan's own exception list names "missing
  outcomes" as a generator that warrants a further check.
- **E-value (cells 41 to 43).** This is the only tutorial E-value that converts with the
  missing-at-random plug-in of sd(Y). `survey_nonresponse.py:_check_evalue_and_bounds` asserts
  "missing-at-random plug-in of the population sd(Y) = 0.2504". The table names exactly this. The
  plan keeps population-impact's E-value, which is a plain risk ratio with no conversion, and drops
  the one whose reading differs.

**Fix.** Keep survey's generated outcomes, shortened to the code, two sentences and the 400-refit
dropdown. Keep its E-value with a two-sentence reading. Remove population-impact's generated
outcomes instead (see M3). If you still remove the survey generated outcomes, move the 400-refit
finding with its probe path into a Details dropdown under the survey refutation reading, and keep
the callback's probe assertion.

### M3. The audit missed the closest true duplicate: survey-nonresponse and population-impact

Both pages fit the same missing-outcome mechanism and run `tipping_gamma`. Their refutation blocks
are near copies: survey cells 34 to 36 against population cells 42 to 44, with the same three tests
and the same "none covers a fit with missing outcomes" reading. So are their generated-outcome
blocks (survey 37 to 39 against population 45 to 47, the same three-test loop and the same "a
missing outcome stays missing" sentence) and their "Two checks this page cannot run" sections
(survey 40 against population 51, the same negative-control and F12 sentences). The audit table
does not list this pair.

**Fix.** Add the pair to the section 1 table. Shared: missing at random, tilt, refutation,
generated outcomes, refused checks. Only survey: continuous score, respondents-only comparison,
the 400-refit failure. Only population: natural course, PAR and PAF, risk and odds ratios, CDE.
Differentiate by letting population-impact defer the missing-outcome checks to survey. Remove its
generated outcomes, keep a short refutation, the tilt and the risk-ratio E-value, and add one
sentence that links `survey-nonresponse.ipynb` for the known-effect checks on missing outcomes.

### M4. cross-fitting: dropping the main-path bound leaves the conclusion on another sample's numbers

Removing cells 25 to 28 deletes this page's own robustness value (0.419), its benchmarks and the
"about twice the strongest recorded characteristic" margin. The conclusion (cell 29) then has to
point to point-treatment, whose numbers come from another draw (0.445, "more than three times").
The working-tree version reads "The point-treatment example measures, on data drawn the same way,
how strong a missing confounder would have to be". That is honest, but it leaves a page whose
headline is a CV-TMLE estimate with no sensitivity reading of that estimate, which B1(a) forbids.
The removal also drops the only tutorial reading of a bound on a cross-fitted fit with
`repeats=3`: cell 38 says no study licenses a median-of-splits bound.

**Fix (recommended).** Keep cell 26 (`robustness_value()` and `nu^2`). It is not a refit cell, so
it costs the fast tier nothing. Give it a two- or three-sentence reading and keep its one-sentence
conclusion caveat with this page's 0.419. Drop cell 27 (benchmarks and bisection) and its
dropdown, and link point-treatment for the benchmarked reading. Keep `_check_robustness` without
its `_law_nu2` part, or keep that part only if the reading still quotes 0.409. Move one sentence
of cell 38 into the repeated-folds reading (cell 36): "A sensitivity bound on a repeated fit also
takes the median, and no simulation study yet covers its limits." Alternatively, take the
explicit sequel exemption of B1(a).

### M5. The plan has no claim ledger for the removed sections

EN ("Keep every scientific claim ... Drop a claim only when it is redundant or no longer true, and
record the reason in the claim ledger") and WfR ("The answer key and the claim ledger") require a
fate for each claim. The plan asserts this in one sentence. These claims are unique to removed
cells and are not obviously redundant:

| page, cell | claim |
| --- | --- |
| cross-fitting 41 | the simulated effect varies across patients, so the fixed-patient check prints no standard-error ratio or coverage; placebo is skipped because point-treatment runs it; no negative-control outcome exists in these data |
| cross-fitting 38 | no study licenses the limits of a median-of-splits bound |
| cross-fitting 47 | the E-value of a continuous outcome goes through an approximate risk-ratio conversion (point-treatment 41 covers this, so mark it redundant) |
| collaborative 42 | the collaborative fit's E-value limit carries no calibration |
| collaborative 45 | diagonal flips (offer and outcome on the same rows) barely move either estimate, because the contrast survives |
| interventions 51 | the nudge needs `plasmode` because its truth depends on the true offer chances; the raise has no plasmode because `cleverly` cannot yet redraw a continuous intensity |
| treatment-rules 42 | generated outcomes have no simulated truth for a learned rule yet |
| msm 51 | an outcome-only push moves the slope only through chance correlation; label swaps move it by up to -0.1696; the slope stays positive in every cell |
| survey 37 and 39 | see M2 |

**Fix.** Add a claim ledger to the review record, by cell id, with one fate per claim (kept,
simplified, moved, linked, or dropped with its reason), and list it in the PR report as EN's "Own
one notebook" section asks.

---

## Minor

### m1. The audit numbers are off

There are 20 notebooks under `docs/examples/`, not 21. Counting code cells:

| call | plan says | pages | which |
| --- | --- | --- | --- |
| `refute(` | 17 | 17 | |
| `simulated_outcome` | 12 | 11 | |
| `simulated_confounding(` | 11 | 7 | collaborative, interventions, msm, plots, point-treatment, schedules, twins |
| `evalue(` | 8 | 7 | |
| `truncation_curve(` | 7 | 3 | plots, point-treatment, twins |

Cross-fitting's surface and E-value were also code (`simulated_confounding(clustered, ...)`,
`.sensitivity.evalue()`) at HEAD. Recount against `git show HEAD:`, because the working tree
already lacks them. "Copied onto most pages" overstates the case: outside point-treatment, plots
and twins, the E-value and surface pair sits on about five pages. The trim is still worth doing.
Correct the numbers so the rationale holds.

### m2. Point-treatment does not "teach every point-treatment check in full"

Point-treatment runs `simulated_outcome` and `plasmode` (cell 35) but not `dummy_outcome` and not a
negative-control outcome. After the plan, `dummy_outcome` survives only on msm-projections (on a
slope), or on survey if M2 is taken.

**Fix.** Reword the rule to list what point-treatment runs, or add `dummy_outcome` there. A code
edit means re-execution and a callback change, so prefer the rewording.

### m3. The exception clause is ambiguous, and the outline's "Go deeper" row invites what the rule removes

The rule allows a further check for "a different target (MSM slope ...)" and "a different generator
(... clusters)". The plan still removes the MSM slope surface (msm 49 to 51) and the team-level
surface (cross-fitting 48 to 50), the only tutorial use of `latent_level="cluster"`. Those
removals are defensible, because both readings say the surface measures mislabeling rather than
confounding. But the clause as written would license them.

The page-outline table's "Go deeper" row also says Go deeper holds "checks that print nothing to
act on for this fit", which invites the sections being removed.

**Fix.**
- Make the test per check: "a check whose reading changes or adds to the page's conclusion for
  that target or generator".
- State that a simulated surface whose induced association stays near zero does not qualify.
- Edit the Go deeper row of the outline table in the same change.

### m4. Placement of the moved 400-refit findings conflicts with EN

EN, "How we know the method works", says the `method-evidence` cell carries one sentence about the
page's own simulations, and "Quote its result in the reading that uses it". Plan 3.1 and 3.2 move
the cross-fitting and interventions 400-refit results into "How we know the method(s) work".

**Fix.** Put each in a Details dropdown under the refutation reading of its page. The working tree
does this for cross-fitting, though in plain prose. Keep each decimal in `UNPRINTED_DECIMALS`,
asserted against its log; the cross-fitting working tree keeps "-0.03615".

Interventions' source, `reviews/x86d/` "in the project's plans repository", is not a committed
`cleverly` probe, which EN requires. This was true before the plan. Either commit the probe log
or quote no number from it.

### m5. The checks fall short of CLAUDE.md

Plan section 5 says "No full suite in the cloud". CLAUDE.md makes the fast suite
(`pytest -q -n auto --dist loadgroup`) the default handoff gate. EN's no-`-n` and no-full-suite
limits apply only on a shared local machine; in a cloud session the author has its own.

**Fix.**
- Run the fast suite before handoff.
- Cross-fitting loses about 40% of its cells and both setup readings, so run at least the
  mechanical report (`scripts/render_for_reader_review.py`). Weigh whether this counts as the
  whole-page rewrite that triggers the reader review.

### m6. Reword the in-page cross-references and code comments the removals touch

| page, cell | text to change |
| --- | --- |
| survey 33 | "the E-value below are descriptive too" (only if the E-value goes) |
| cross-fitting 43 | the comment "The same two settings as in the check above" (a code edit, so cell 43, a 400-refit cell of about 28 s, re-executes) |
| cross-fitting 32 | `BoundedAdjustmentOutcome` becomes an unused import that ruff flags (the working tree fixed this) |
| cross-fitting 44 and 47 | they lean on the L1/L2 explanation in cell 41 and on "the benchmark above" |
| collaborative 31 | "a check these data cannot run" stays; no change |

Callbacks to update:
- `REFIT_CELLS`: collaborative `stress`, survey `generated-outcomes`, population
  `generated-outcomes`, msm `surface`, interventions `generated`, treatment-rules
  `refute-generated`.
- Namespace reads: `surfaces`, `generated_tests`, `evalue`.
- Treatment-rules cell 42 (`refute-reading`) is cut in its tail only. Keep its id.

### m7. Tell cross-fitting's reader where the rest of the analysis lives

Once cross-fitting is a sequel, a reader who arrives from the index row ("flexible models such as
gradient boosting, or patients who share a care team") will not find the study setup, conditions
or confounder analysis on the page.

**Fix.** Add one sentence to the At a glance, and optionally to the index row: "This page builds
on [one treatment, one outcome](point-treatment-tmle.ipynb); read that first for the setup and the
confounder checks." That is clearer than a bare link in two section readings.

---

## Nits

- **n1.** Cell ranges all match the dumps: cross-fitting 25 to 28, 37 to 38, 39 to 41, 45 to 47,
  48 to 50; collaborative 40 to 42, 43 to 45; survey 37 to 39, 40, 41 to 43; population 45 to 47,
  51; msm 49 to 51; interventions 51 to 53; treatment-rules 42 (tail) to 44. Cross-fitting 37 to
  38 sits inside "Does the random fold split change the answer?" (34 to 38), so the heading stays.
- **n2.** No link in `docs/` or `README.md` targets a heading the plan removes. Sibling links are
  file links, as EN requires, and the technical-reference links point to `.md` reference pages.
  The link test risk is nil.
- **n3.** Re-execution risk is low. The working-tree cross-fitting re-execution changed no stored
  output except `setup`, so later fits do not depend on the removed cells' RNG use. The narration
  test will catch any number that moves elsewhere.
- **n4.** The method-family table stays true. No row depends on a removed cell. "Inference,
  diagnostics, and sensitivity | every tutorial" still holds, and only if M1 or M4 removes a
  page's last sensitivity output would that need a second look.
- **n5.** The callback witnesses lost from cross-fitting are covered elsewhere:
  - The `benchmark=record` pass-through and formula witness in `_check_sensitivity`: point-treatment
    checks the pass-through.
  - The median-of-splits warning assertion: `tests/unit/test_omitted_variable_repeats.py` covers
    the rule.
  Say so in the PR so a reviewer does not read it as lost coverage.
