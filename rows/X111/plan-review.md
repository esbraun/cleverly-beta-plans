# X111 plan review, rev 1

Verdict: **approve with changes.** No blocker. 0 blocker, 6 major, 12 minor, 7 nit.

Reviewed: `rows/X111/plan.md` rev 1 against `rows/X111/scope.md`, `rows/X111/reviews/ug-analysis.md`
(UG-08 to UG-12, UG-17 to UG-19), and the code at `/home/user/wt-x111` (`8394abfb0`). Decisions
already taken on the open questions: (1) fix the vector-treatments row in PR (a); (2) no separate
`RegimeMean` fence; (3) "Most fits ...". The review takes those as settled.

Probes ran with `PYTHONPATH=/home/user/wt-x111/src /home/user/cleverly-tmle/.venv/bin/python`,
logistic or linear learners, each under a few seconds. Scripts are in the session scratchpad
(`x111r/`). Every proposed fence was extracted from the plan and passed `ruff format --diff
--line-length 100` unchanged. The proposed reader paragraphs were run through
`tests.prose.sentences` and `tests.prose.unlinked_claims`.

What checks out (no finding): UG-08's admitted targets, refusals and labels (`_strata.py:566-630`,
`_support_rows.py:880-940`, `point-treatment-tmle.md:557-582`); UG-09; UG-10 resolved by #763;
UG-11 (no owner states a timing); `weights_estimated=True` changes neither estimate nor variance
and adds "estimated" to the summary's Weights line (probe: identical `psi` and variance, both
`influence_curve`); `treatment_adjustment` refusals beside `treatment_probabilities=` (`DataError`)
and on an incremental target (`CapabilityError` at `estimate`, R-h3); a dose vector refuses `ATE`
and fits both `ModifiedTreatmentPolicy` and `ModifiedTreatmentPolicyEffect` of `JointPolicy`
plans; the `Randomizer` fence (n = 200: `ey_policy[natural course]` 0.470, randomized 0.475, which
is 0.75 x 0.470 + 0.25 x 0.490 of the `Shift(0.5)` fit, so "the fit averages over the draw" holds);
`IncrementalMean` keys; both MSM fences' keys; the CDE fence (n = 200: 0.917 and 1.517 under
`ate`; `ATT()` and `ATC()` contrasts fit; 0.5 and 2.0 refuse "must be fixed at 0 or 1"); the
in-sample `strategy="oat"` fit with a missing treatment (point estimates, status
`generated_design_plugin`); every new fence is placed after the names it uses and rebinds nothing
a later fence reads; each fit adds about 0.1 s to the page test.

## Major

### M1. `outcome_family`: a declared `"gaussian"` makes a cross-fitted fit need `q_bounds`

- Location: plan UG-17 edit 2 (`outcome_family` bullet).
- Evidence: the bullet's own example tells the reader to declare a 0/1 pilot score as continuous.
  Probe: `PointTreatment(..., outcome_family="gaussian")` on the docs frame's 0/1 `Y`, then
  `estimate(ATE())` with the default cross-fitting, raises `CapabilityError: a cross-fitted fit
  of a continuous outcome (Y, family='gaussian') needs a declared q_bounds`. A reader who follows
  the advice hits a refusal the bullet does not mention (R7: a condition the claim needs stays).
- Fix: add one sentence: "A continuous outcome, declared or read, needs its known range
  (`q_bounds`) for a cross-fitted fit, as the opening section says." The page states that rule
  at `data-design.md:12-15` with its owner link, so link nothing new.

### M2. The C-TMLE missing-treatment sentence drops the condition its point estimate needs, and the gloss describes a different method

- Location: plan UG-17 edit 6 (append to `data-design.md:201-202`), and its gloss.
- Evidence: `collaborative-tmle.md:1231-1232` ("what the point claims"): consistency for each arm
  mean "when $\bar Q_n(a,\cdot)$ is consistent"; "With $\bar Q_n$ inconsistent, the estimator has
  neither leg." So, unlike the TMLE and DR-TMLE fits in the same paragraph, this point estimate is
  on target only when the outcome model is. The proposed gloss, "a variant that chooses the
  treatment model's inputs by how much they help the outcome estimate", paraphrases the selector
  of `collaborative-tmle.md:3-35`. `strategy="oat"` with the default per-arm design selects
  nothing: it regresses each arm's indicator on the one column $\bar Q_n(a, W)$
  (`collaborative-tmle.md:731-737`, `:1199-1205`). "(the per-arm design)" is library vocabulary
  (R4).
- Fix: "In sample, collaborative TMLE with `strategy="oat"`, whose treatment model reads only the
  outcome model's prediction for each option, gives point estimates of the option means and their
  contrasts. They are on target only when the outcome model is right, and they come with no
  interval ([collaborative TMLE](...collaborative-tmle.md), section "Baseline strata and missing
  data in the per-arm design")." Drop "(the per-arm design)". See m8 for the interval owner.

### M3. "Every question on estimands works" for an all-categorical vector is false

- Location: plan UG-17 edit 4 ("### Several treatment columns"), second sentence.
- Evidence: probe on `treatment=["A", "coupon"]` (both 0/1): `ATE`, `ATT`, `CounterfactualMean`
  and `LearnedRuleValue` fit with tuple levels, but `MSMProjection(MSM.linear())` raises
  `DataError: a dose must be finite and have length 1 or 1000; got 2`. `MSM.linear` reads the arm
  as a number (`msm.py:807-812`); a tuple is not one. The EP rule and the dose questions also do
  not apply. The technical reference says "every estimand of a categorical treatment"
  (`point-treatment-tmle.md:2926`), which is narrower than "every question on estimands".
- Fix: "When every part takes a few values, cleverly treats each combination as one option (up to
  20), so the questions about options, such as `ATE` and `CounterfactualMean`, report one
  estimate per combination." Optional X124 note: the `MSM.linear` error on a tuple-level
  treatment does not say what is missing (CLAUDE.md "refuse explicitly and explain").

### M4. Declaring `treatment_support=` or `dose_atoms=` on the design makes `MSMProjection` refuse on that study

- Location: plan UG-17 edit 5 (two sentences at the end of "Continuous treatment"), and the
  follow-up sentence of edit 4.
- Evidence: probe on the docs `dose_study` with `treatment_support=Support(-10, 10)`, and again with
  `dose_atoms=(0.0,)`: `MSMProjection(MSM.linear(doses=(1.0, 2.0, 3.0)))` raises `DataError:
  treatment_support= and dose_atoms= declare the dose a modified treatment policy moves, so they
  need policies=[...]`; `ModifiedTreatmentPolicyEffect` with the support fits. Owner:
  `msm-projections.md:270`. The same "Continuous treatment" section lists `MSMProjection` as a
  question this design answers (`data-design.md:251`), so "declare it if you know it" sends the
  reader into the refusal.
- Fix: one clause: "These two declarations serve the policy questions and the dose curve; a trend
  line over doses (`MSMProjection`) refuses them, so fit it on a study without them
  ([MSM projections](../technical-reference/msm-projections.md), section "Variations")."

### M5. The CDE fence fits in sample, and the page never says why

- Location: plan UG-18 fence (`cross_fit=False`).
- Evidence: the reason (a continuous outcome needs `q_bounds` to cross-fit) appears only in the
  plan, not in the proposed page text. The in-sample fit on this continuous outcome reads
  `experimental` (probe: both levels, and `ATT`/`ATC`), and the reader guide on conditional
  effects says the cross-fitted CDE is the setting a study checked and that "a fit without
  cross-fitting read[s] `experimental`" (`conditional-effects.md` user guide, "Hold a later variable
  fixed"). A reader copies `cross_fit=False` as the normal way to fit this target. `make_cde`'s
  outcome is unbounded, so the fence cannot honestly declare a known range (the page says never
  to take `q_bounds` from the observed range, `estimands.md:483-484`).
- Fix: add one sentence after the fence: "The example fits without cross-fitting because its
  outcome has no known range; with one, pass `Targeting(q_bounds=(lower, upper))` and keep the
  default cross-fitting. Without cross-fitting the result reads `experimental`
  ([conditional effects](conditional-effects.md), "Hold a later variable fixed")." If the label
  link is unwanted, keep only the first sentence.

### M6. The MSM reading states a coefficient as an effect, which holds only when the line is right

- Location: plan UG-19, reading after the fence.
- Evidence: "`msm[a]` is the effect for units with `W1` equal to 0" is the causal reading of a
  correctly specified working model. The plan's own preceding sentence says the coefficients are
  the best line "even when the true means do not lie on a line", and
  `msm-projections.md:30-36` defines the coefficient as that least-squares projection. Under a
  wrong line the coefficient is not the effect at `W1 = 0` (R7). The dose sentence has the same
  issue in a smaller form: on a dose grid the fit takes a trapezoid sum over the grid
  (`msm-projections.md:48`), so `msm[a]` is the slope of the best line through the mean-outcome
  curve between doses 1 and 3, not a "line through the mean outcomes at the doses 1, 2 and 3".
- Fix: "On the yes-or-no treatment, `msm[a]` is the line's effect at `W1` equal to 0, and
  `msm[a:W1]` is how the line's effect changes per unit of `W1`. On the dose, `msm[a]` is the
  slope of the best straight line through the mean outcome between doses 1 and 3."

## Minor

### m1. The stacked-label sentence makes its paragraph seven sentences

- Location: plan "Stacked learned-rule report label", `estimands.md:300-308`.
- Evidence: `tests.prose.sentences` counts the paragraph at line 300 as six sentences today, so the
  appended sentence gives seven and a `paragraph-length` finding. The plan says it "keeps it at
  six".
- Fix: fold it into the "A third study ... measures it" sentence, for example "..., with known
  weights and with clusters, and cleverly marks the default report `supported` in those
  settings." The paragraph already links the study page, which owns the label.

### m2. "`summary(detail="full")` prints the assumption first" is false, and the fence builds no result

- Location: plan UG-17 edit 3, paragraph after the fence.
- Evidence: probe of `restricted.estimate(ATE(), ...)`: under Assumptions the model restriction is
  the fifth item, after consistency, no interference, no unmeasured confounding and positivity.
  The plan copied `point-treatment-tmle.md:1092-1093` ("prints it as the first item under
  Assumptions"), which misdescribes the output. Also, the fence builds only a design, so the reader
  has no result to call `summary` on.
- Fix: "A fit's full summary (`summary(detail="full")`) lists the assumption under Assumptions."
  Correct the technical-reference sentence in PR (a) beside the vector row (drop "first"), or send
  it to X124. Either way the reader page must not say "first".

### m3. "Either model right" needs the restriction on its treatment-model leg

- Location: plan UG-17 edit 3, fifth sentence.
- Evidence: the pinned text (probe summary; `point-treatment-tmle.md:1095-1103`): consistent "when
  the treatment mechanism fitted on {Wg} is consistent, which needs the restriction, or when the
  outcome regression is consistent". The draft reads as if a good treatment model on `W1` rescues
  the estimate even when the assumption fails.
- Fix: "If the assumption holds, the estimate stays on target when either model is right; if it
  fails, only a right outcome model keeps it on target. The interval needs the assumption and both
  models to be reasonably accurate."

### m4. Section order: "Several treatment columns" sits under "Continuous treatment", and "the next paragraph" points backwards

- Location: plan UG-17 edits 4 and 5.
- Evidence: an `###` after "## Continuous treatment" nests under it, but an all-categorical vector
  is not a continuous treatment. Edit 5's sentences go at the end of "Continuous treatment", before
  the new subsection, so edit 4's "as in the next paragraph" refers to text above it. Edit 5 shows a
  single `Support`, not the mapping edit 4 describes. Edit 5's anchor "(`:250-253` prose)" is the
  text before the fence, while it says "at the end of".
- Fix: make it "## Several treatment columns" after "## Continuous treatment". Replace the follow-up
  sentence with "`treatment_support=` and `dose_atoms=` then take a mapping from the amount's column
  to its declaration, such as `treatment_support={"dose": Support(0.0, 10.0)}`." State where edit 5
  goes: after the `dose_study` fence.

### m5. The CDE conditions link a section that does not state them

- Location: plan UG-18, last paragraph.
- Evidence: `point-treatment-tmle.md:267-272` ("Missing outcomes and controlled direct effects")
  defines the target but states no identification conditions. They are at
  `technical-reference/conditional-effects.md:149-153`, which the plan itself cites as the source.
- Fix: link [conditional effects](../technical-reference/conditional-effects.md), section
  "Controlled direct effects".

### m6. The rewritten MSM paragraph drops the existing refusals link

- Location: plan UG-19, first paragraph (replaces `estimands.md:657-661`).
- Evidence: the current paragraph ends "[MSM projections](...#variations) gives the refusals." The
  draft has no link, and the refusal paragraph kept below (`:663-666`) covers only the
  missing-outcome case.
- Fix: keep the sentence, linking the file and naming the section in words (R14).

### m7. The `outcome_family` refusal sentence is an unlinked claim

- Location: plan UG-17 edit 2, last sentence.
- Evidence: `tests.prose.unlinked_claims` reports "A declared `"binomial"` refuses an outcome with
  any other value." (refuses + any, no owner link in the paragraph). The plan says each borrowed
  refusal names its owner. No technical-reference row quotes the message
  (`grep "requires a 0/1" docs/technical-reference` is empty).
- Fix: drop the sentence (the reader needs M1's sentence more), or rephrase without a universal
  ("A declared `"binomial"` checks that the recorded outcomes are 0 or 1.") and record nothing.

### m8. The C-TMLE "no interval" fact links the method page and not the interval owner

- Location: plan UG-17 edit 6.
- Evidence: writing-for-readers.md "Facts a reader page borrows": whether an estimate shows an
  interval is owned by the inference status table in `inference.md`. The probe status is
  `generated_design_plugin`.
- Fix: add "([inference](../technical-reference/inference.md), the status table)" or name both
  links in the sentence.

### m9. `weights_estimated`: say what the unchanged standard error assumes

- Location: plan UG-17 edit 1.
- Evidence: `weighting.py:205-225`: the reported variance conditions on the weights; it is
  conservative when the weights came from a correct maximum-likelihood model and carries no general
  guarantee for calibration or raking, where the module says to bootstrap the weight derivation.
  "It makes the report say so" leaves the reader without the consequence.
- Fix: replace "It makes the report say so" with "The standard error therefore leaves out the error
  of the weight model, and the summary's Weights line says the weights were estimated." Keep the
  label clause and its link.

### m10. Plan text is out of date with decision 1, and two more owner sentences misstate the vector route

- Location: plan sections 1, 3, 7 and 9.
- Evidence: section 1 still calls the technical-reference row optional. The same technical-reference
  section says "the message names `TMLE(policies=[JointPolicy(...)])`" (`point-treatment-tmle.md:
  2936-2937`), while the study refusal names `ModifiedTreatmentPolicy` and
  `ModifiedTreatmentPolicyEffect` (probe). The `PointTreatment` docstring says a dose vector "takes
  `ModifiedTreatmentPolicy` with `JointPolicy` declarations only" (`study.py:536-538`), but
  `ModifiedTreatmentPolicyEffect` also fits.
- Fix: list the row (and m2's word) as PR (a) work in sections 1 and 7, and add the prose ledger
  run for that page. Send the docstring to X124 (a docstring that misstates the code). Check the
  "message names" sentence while editing the row; fix it if it describes only the low-level
  estimator.

### m11. The CDE rewrite must keep the page footer

- Location: plan UG-18 ("rewrite the section").
- Evidence: `estimands.md:750-751`, "See the technical implementation matrix ...", sits inside the
  CDE section but serves the whole page. The plan says "three paragraphs and one fence" and shows
  two paragraphs, so it is unclear whether the footer survives.
- Fix: say that the footer line stays, after the new section.

### m12. UG-08 paragraph: "with one split" is ambiguous, and its first sentence is 38 words

- Location: plan UG-08 draft.
- Evidence: the supported row needs `repeats=1` and pointwise intervals (`_support_rows.py:889-892`).
  "One split" can read as one fold or a train/test split. `tests.prose.words` gives 38 words for the
  first sentence and 33 for the second (R9: under about 30).
- Fix: "... with a single draw of the folds (`repeats=1`), so those read `supported`." Split the
  first sentence after the list of targets.

## Nit

- n1. Library tokens on a reader page: "status `estimated_weight_plugin`" (the summary does not print
  it; name "the inference status table" instead), "rows R-h1 to R-h6" (link the table by section
  name), "the per-arm design" (M2).
- n2. Plan UG-17 edit 6 says the paragraph becomes four sentences; it becomes five. Still within the
  limit.
- n3. Decision 3: "Most fits on this page share one parametric configuration, so the estimand is the
  only thing changing between them" no longer follows. Suggest "Most fits on this page share one
  configuration, `quick`, so only the question changes between them."
- n4. CDE overlap: "a real chance of ... the held value of the intermediate" should say "under
  either treatment" (positivity of $q_z(a, W)$ for both arms, `conditional-effects.md:151`).
- n5. Vector with a dose: "policy questions that set each part" overstates; a `JointPolicy` component
  left out keeps its natural value (`point-treatment-tmle.md:2944-2945`). Say "that change one or
  more parts".
- n6. Sentences over 30 words in the drafts: vector paragraph (34), edit 5 (32), edit 6 (35), CDE
  first paragraph (32). Reported, not gated; split where it reads better.
- n7. X124 candidate, not for this row's PRs: the 20-level refusal on a vector suggests
  `treatment_kind='continuous'` (`validate.py:249-251`), which a vector refuses.

## The six checks

1. Claims against code and probes: M1 to M6 and m2, m3, m9 are the claims that need a fix; the rest
   held (see "What checks out").
2. Borrowed facts: UG-08, weights, `treatment_adjustment`, vector, and the stacked label link their
   owners. Gaps: m7 (refusal with no owner), m8 (interval owner), m5 (condition link to the wrong
   section). No page copies a full list of cases.
3. Examples: all six fences run in the page namespace at the shrunk n = 200, use explicit linear or
   logistic learners, follow the prelude (`_FRAME` for data-design, `_STUDY` for estimands), are
   ruff-clean, and print nothing, so no output is checked and no prose decimal narrates one. The CDE
   fence needs M5's sentence. The `treatment_adjustment` fence builds no result, so m2's sentence must
   not imply one.
4. Writing rules: paragraphs are within six sentences except m1; the headings are landmarks, though
   one is misplaced (m4); tokens in n1; long sentences in m12 and n6. No em dash, bold lead-in or
   narration in the drafts, and the plan removes the "The table names each class." tell it touches.
5. Scope: every listed finding is answered. Missed: the MSM refusal under a declared support (M4)
   and the stale owner sentences in m2 and m10. Beyond scope: none; the technical-reference edits are
   the corrections the reader pages borrow from.
6. Reader review for (b): not required. The guide triggers it for a whole-page rewrite or a new page
   (writing-for-readers.md, "The reader review"); part (b) edits six sections of a 751-line page and
   rewrites two short ones. This review covered the accuracy pass on the changed text. Run it only if
   the implementation grows beyond the plan.
