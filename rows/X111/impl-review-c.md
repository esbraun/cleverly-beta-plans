# X111 implementation review, part (c): tutorial links (UG-22)

Reviewed: `/home/user/wt-x111c`, `claude/x111-c` (PR #790), commit `5ceaa0651`, diff
`origin/main...HEAD -- docs/` (6 files, +69/-2). Notebook claims were checked against each
notebook's code cells, dumped from the `.ipynb` JSON. The randomizer sentence was checked against
`src/cleverly/interventions/policy.py`, its test and the owner page. No repository file was edited.

**Verdict: approve with changes.** 0 blocking, 4 should-fix, 8 nits.

Checks run: `python -m tests.prose` shows no new finding on a changed line. The two
`assessment.md` unlinked-claim rows (440, 625) were there before this change. Ran
`pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py`: 5487
passed. `nox -s docs` was not run.

## Verified correct

- `estimands.md`: `point-treatment-tmle` runs `ATE(reference=0)`. `population-impact` runs
  `CounterfactualMean`, `RiskRatio`, `OddsRatio`, `NaturalCourseMean`, `PopulationAttributableRisk`/
  `Fraction` and `ControlledDirectEffect(intermediate=1.0, contrast=ATE(reference=0))`.
  `trial-with-external-data` fits `TrialATE`. `msm-projections` fits `MSMProjection` over
  three schedules. `dose-response` fits `DoseResponseCurve`. `conditional-effects` fits
  `ConditionalContrast` over age.
- `data-design.md`: `randomized-pilot` declares the known chances ("Treatment model: known
  (declared)"). `cross-fitting` builds `teams_design = replace(patients_design,
  cluster="navigator_team")`. `survey-nonresponse` uses `missingness="responded"`.
  `sequential-offers` reads one row per customer and week.
- `results-assessment.md`: `cross-fitting` cell 20 compares "patients as units" with "teams as
  units".
- `refutation.md`: `randomized-pilot` runs the defaults (`DEFAULT_TESTS = ("placebo",
  "random_common_cause", "subset")`, `refute.py:194`). `twins` and `collaborative-tmle` run the
  defaults plus `simulated_outcome`. `cross-fitting` runs `("random_common_cause", "subset")`
  with `seed_spread=True`, plus `plasmode` on the clustered fit. `survey-nonresponse` and
  `msm-projections` run the defaults plus dummy/simulated/plasmode. `discharge-to-readmission`
  runs the defaults plus dummy/simulated. `longitudinal-survival` adds `bootstrap_stability`.
- `sensitivity.md`: `point-treatment-tmle` runs `omitted_confounding` with `benchmark`,
  `evalue`, `marginal_bounds` and `simulated_confounding`. `twins` runs those for `ATT`.
  `survey-nonresponse` and `population-impact` run the bound, the E-value, `missingness_tilt` and
  `tipping_gamma`. `collaborative-tmle` runs the bound and `simulated_confounding`.
  `schedules-and-intensity` runs `simulated_confounding` on both fits.
- `assessment.md`: the `point-treatment-tmle`, `cross-fitting` (`repeats=3`, `repeat_spread_frame`),
  `discharge-to-readmission`, `sequential-offers`, `weekly-outcomes` and `plots` (`balance.plot`,
  `truncation.plot`) rows are right.
- The randomizer sentence is true. `ModifiedPolicy.__post_init__` (`policy.py:744-754`) and
  `JointPolicy` (`policy.py:~926`) raise `CapabilityError` with `RefusalReason.IMPLEMENTATION_GAP`
  (roadmap X64) when `randomizer` is set and is not a `Randomizer`. The case is tested in
  `tests/unit/test_policy_randomizer_refusal.py`. The anchor resolves to the only "Modified
  treatment policies" heading in `point-treatment-tmle.md` (line 2731), and that section states
  the refusal at lines 2779-2785. The link follows the borrowed-facts rule.

## Findings

1. **should-fix: the `point-treatment-tmle` refutation row understates the notebook.**
   Evidence: `refutation.md:538` says "the default checks". Notebook cell 35 also runs
   `simulated_outcome` and `plasmode` with `BoundedAdjustmentOutcome`
   (`for name in ("simulated_outcome", "plasmode")`). It is the first tutorial a reader would
   pick for a known-answer check, and the row hides that.
   Change: remove `point-treatment-tmle` from the first row (leave `randomized-pilot` there alone)
   and add a row:
   `| [One treatment, one outcome](../examples/point-treatment-tmle.ipynb) | the default checks, and a known answer with `simulated_outcome` and `plasmode` |`.
   Another option is to add it to the survey/msm row, but that row also runs `dummy_outcome`, which
   this notebook does not.

2. **should-fix: the policy-tutorial sentence in `estimands.md` overstates, scopes a clause to
   the wrong analysis, and sits in only one of the two sections it covers.**
   Evidence: `estimands.md:705-707` says the two notebooks "run shifts and odds multipliers side
   by side, the second with two treatments at once". Neither notebook runs them side by side.
   `interventions` fits `IncrementalEffect` on the binary offer data and
   `ModifiedTreatmentPolicyEffect` with `Shift` on separate simulated intensity data
   (`make_shift_dose`). `schedules-and-intensity` multiplies the odds of a three-level `cadence`
   and, separately, shifts two doses (`make_navigation_doses`). The "two treatments at once"
   clause holds only for the shift half. The sentence sits at the end of the Incremental section,
   so a reader of "Modified treatment policies" (line 489) does not find the shift tutorials. That
   section links only `sequential-pricing` (line 630).
   Change: split the sentence. At the end of the MTP section, after the randomizer paragraph, add
   "[Three offer policies](../examples/interventions.ipynb) raises a navigation intensity by a
   capped and an uncapped shift, and [More contacts and more service time](../examples/schedules-and-intensity.ipynb)
   raises two doses at once." At the end of the Incremental section, add
   "[Three offer policies](../examples/interventions.ipynb) doubles the odds of an offer, and
   [More contacts and more service time](../examples/schedules-and-intensity.ipynb) changes the
   odds of three contact schedules."

3. **should-fix: the `cluster=` link is in the wrong part of `data-design.md`.**
   Evidence: `data-design.md:144-146` joins `randomized-pilot` (known chances) and
   `cross-fitting` (`cluster=`) in one sentence. The sentence follows the known-node-mechanisms
   paragraph. The `cluster` field is explained in the bullet at lines 45-57. The notebook also
   says "navigator team", not "care team", in this sentence and in `results-assessment.md:393`.
   Change: keep "[A randomized pilot](../examples/randomized-pilot.ipynb) passes the known
   treatment chances of a trial." where it is. Move "[Flexible models and shared
   teams](../examples/cross-fitting.ipynb) declares `cluster=` for patients who share a navigator
   team." to the end of the `cluster` bullet, after the floor sentence near line 57. In
   `results-assessment.md:393`, write "navigator teams" for "care teams".

4. **should-fix: `reading-output.md` gets no link, and nothing records why.**
   Evidence: UG-22 names four pages: `estimands`, `data-design`, `reading-output` and
   `results-assessment`. `scope.md` part (c) asks for "all four analysis pages and X110's pages".
   The diff does not touch `reading-output.md`, which links only the examples index (line 92).
   Every tutorial prints `protocol.summary_lines()`, `effect.summary()` and `result.summary()`.
   `point-treatment-tmle` walks through all three.
   Change: add one line under "The estimate" (or "The study description"), such as
   "[One treatment, one outcome](../examples/point-treatment-tmle.ipynb) prints and reads each
   of these summaries for one fit." If the omission is deliberate, record the reason in
   `progress.md`.

5. **nit: the "Known regimes" section links no tutorial.** `interventions` fits
   `RegimeContrast` over `Static(0)`, `Static(1)` and a `Rule` (cells 12-17). `treatment-rules`
   fits `Static` against a `Stochastic(..., density_kind="known")` random offer. Add one line at
   the end of the section (before "Learned treatment rules", line 201).

6. **nit: the survey link in `data-design.md:318` sits after the missing-treatment C-TMLE
   paragraph, and the section misses `population-impact`.** The section's material on missing
   outcomes is the role table. Everything after it is about missing treatments.
   `population-impact` also uses `missingness="responded"`. Move the line to just after the
   table, and add "[Gain over current practice](../examples/population-impact.ipynb) keeps the
   rows with a missing outcome in a population-impact fit."

7. **nit: the `interventions` sensitivity row understates.** `sensitivity.md:591` says "the
   planted confounder on policy effects". `interventions` also runs `robustness_value`,
   `benchmark` and `omitted_confounding(estimand=SCREEN, ...)` on the rule. Give it its own row:
   "the bound and robustness value on the rule, and the planted confounder on policy effects".

8. **nit: the assessment table misses tutorials that run the same checks.**
   `longitudinal-survival` runs `assess()`, `covariate_balance` and `truncation_curve` (cells near
   lines 334, 517 and 538 of its dump), the same as `discharge-to-readmission`. `sequential-pricing`
   runs `assess()` and `truncation_curve`. `sequential-offers` and `weekly-outcomes` also call
   `assess()`, which their row leaves out. Add `longitudinal-survival` to the
   `discharge-to-readmission` row, and add `assess()` to the longitudinal row.

9. **nit: the sensitivity table leaves out `plots`.** `plots.ipynb` draws the E-value, the
   worst-case bounds (`tipping_gamma`/`marginal_bounds`), the planted-confounder surface and the
   missing-answer tilt as figures. That matches the assessment table's `plots` row. Add
   `| [Plot results](../examples/plots.ipynb) | the E-value, the worst-case bounds, the planted confounder and the missing-answer tilt as figures |`.

10. **nit: the trial design and estimand lines sit beside a near-duplicate link.** At
    `data-design.md:378-381`, "[A small trial with external data](trial-with-external-data.md)
    shows the workflow" is followed by "[A small pilot with outside
    records](../examples/trial-with-external-data.ipynb) runs this design". The guide page already
    links the notebook (`trial-with-external-data.md:192`). The two titles read as the same thing,
    and `estimands.md:141-145` has the same pairing. Either drop the notebook line on
    `data-design.md`, or merge the two links into one sentence that says which is the guide and
    which is the worked example.

11. **nit: the randomizer sentence sits away from the randomized-policy sentences.** It follows
    the `natural course` sentence, two sentences after "the fit averages over the draw". Move it
    to right after that sentence. It could also tell the reader what to do, in the owner page's
    words: "...is refused; discretize it, as in `Randomizer((True, False), (delta, 1 - delta))`".

12. **nit: the link-check from UG-22's fix was not added.** UG-22 also proposes a test that each
    notebook using a typed estimand is linked from that estimand's page. The scope said
    "consider". If it is deferred, note it in `progress.md` so the decision is not lost.

Two smaller observations that are not findings: the "patients who share a care team" wording is
covered by finding 3. `estimands.md:132`'s "from start to finish" adds nothing and could be cut.
