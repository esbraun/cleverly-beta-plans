Verdict: merge after fixes.
Blocker 0, major 5, minor 6, nit 0.

Reviewed: 4940e26b...83ef0f87, with weight on ce09f4da and 83ef0f87, against plan rev 6. The study module
was not reviewed beyond its design test, because its own design review is running.

## Verified, no finding

- Review 1, finding 1 (observed outcomes): fixed. By hand: a shift policy with `delta` seen in 15 of 40 clusters reads 15.
  A two-node `LTMLE` shift plan with 15 of 40 clusters uncensored at the last node reads 15. PAR, PAF, `ey_obs`, ATT,
  ATC, RR and OR read 12 with 12 treated clusters. `data.event` is the all-cause matrix, so a competing event counts as seen.
- Review 1, finding 3 (repeats): fixed. A clustered survival curve and a forest with a band each print the condition once.
- Review 1, finding 4 and nit 6 (group words): fixed. Finding 5 stays, as the plan allows.
- Check 1: no plan item outside the known open state is missing, and nothing outside the plan is changed, except finding 2.
- Check 2: `sampled_clusters` still reaches no reference, status or interval.
- Mutations that fail a test in test_cluster_population.py: the observed mask of a point arm, the event branch and the
  censoring mask of `_outcome_shown`, the ranking and assessment repeats, the count over repeated splits, the simulation record.
- Check 7: test_sweep_coverage and test_plotting_result_matrix pass. The diff adds no exemption.
- Check 8: docs_impact passes. No map change. False or incomplete waivers are finding 9.
- Check 9: the src diff adds no learner class or learner read.
- Numbers in the docs: 10.9%, 4.9%, 1.5% and 1 in 20 are right.
- Passed: test_cluster_population, _clustered_site_composition_design, _support_label, _outcome_tail, _outcome_tail_grid,
  _sweep_coverage, _plotting_core, _plotting_curves, _plotting_zipper, _plotting_result_matrix, _plots_guide,
  _roadmap_layout, _docs_map, _test_tiers, _documentation_links; `ruff check` and `ruff format --check`.

Not settled: test_documentation_prose, test_summary_contract, test_summary_coverage and test_docs_impact did not finish
in my time limit (no failure seen before it). I did not build the docs site or run mypy.

## Findings

### 1. major. The branch breaks a fast test
`tests/unit/test_support_surfaces.py:153`,
`TestAssessmentItem::test_the_nuisance_item_names_the_experimental_reason` fails at 83ef0f87.
It asserts `f"experimental: {reason}" in item.detail`. ce09f4da moved the standing conditions out of that sentence
(`assessment.py:5427`) and did not update the test. The PR body says the shared tests pin the new texts.

Fix: assert `experimental: ` plus the reason without its conditions, and that each condition appears once. Fix finding 2
in the same edit.

### 2. major. An experimental fit can print an empty reason, on unclustered fits too
When the only reason is a standing condition, ce09f4da strips it and leaves nothing. This is every in-sample fit of a
continuous outcome without declared bounds on a measured row. I ran one, 1,500 rows, no clusters:

- assessment (`assessment.py:5427`): `...available; experimental: ; No outcome bounds were declared. Rare costs...`
- forest (`plotting/_core.py:1834`): `ate, ey1, ey0: No outcome bounds were declared...` and, apart from it,
  `ate, ey1, ey0: experimental.` with no reason.

At 4940e26b both said `experimental: No outcome bounds were declared...`. The outcome condition is here the reason for the
label, not a side note, so the reader loses why the label is there. By reading, the same pattern is in
`plotting/_curves.py` `_support_notes` and `_band_note`. `plotting/_diagnostics.py:1370` had it before this branch.

Fix: strip only `CLUSTER_POPULATION`, which is never the reason for a label, and leave the outcome conditions in the
experimental sentence. Or keep the full reason when stripping leaves nothing. Test with an unclustered, unbounded fit.

### 3. major. The technical reference gives a false reason for having no gate
`docs/technical-reference/inference.md`, "A population of clusters", last two paragraphs.

- "a rule that reads the outcomes would label the good draws and pass the bad ones". The plan's own table (section 2)
  shows the opposite at 52, 60 and 104 equal clusters: flagged fits cover .867, .839 and .503, and kept fits .965,
  .968 and .945. The sentence holds at 26 clusters only. "The samples that miss a kind ... look regular" is true of a
  sample with none, not of one with too few, which the same section never mentions as a cause.
- "two laws of the same cluster sizes where the failure cannot occur". It cannot under the constant law. Under the
  common law half the clusters respond, so it is very unlikely, not impossible.

Fix: "No one rule on the cluster totals works across the designs. A sample with one or two responding clusters shows
one dominant total, a sample with none looks like a constant effect, and which of them the bad samples are depends on
the number of clusters." Say "beside laws where half or all of the clusters respond". Name the second cause, too few
drawn, in the first paragraph. Cite the committed study for any number once it has run.

### 4. major. The user guide says no check can reveal a case the data do show
`docs/user-guide/inference.md`, "Kinds of clusters the sample can miss": "can include only one such clinic, or none, and
its data then look as if the effect were small and steady ... no check on the data can reveal it."

True for none, false for one. I simulated the study's rare law at 26 clusters, 20,000 draws a design:

| responding clusters | share of draws, unequal / equal | coverage | largest cluster's share of the squared totals (median) |
| --- | --- | --- | --- |
| 0 | 7% / 7% | .12 / .10 | .23 / .20 |
| 1 | 18% / 19% | .70 / .85 | .50 / .61 |

With one, that clinic stands out and a look at clinic-level effects finds it. The text tells the reader not to look in the
more common case. `CLUSTER_POPULATION` itself is right: it keeps "absent, which the data cannot show" apart from
"drawn too few times".

Fix: separate the two. With none, nothing in the data shows it. With one or two, the interval can still be too short, and
one clinic with a much larger effect than the others is a warning sign. Say to compare effects between clinics.

### 5. major. Paths of the last review, and two masks added by its fix, still have no test that fails
Mutations of a copy of `src/` that leave all 85 tests of test_cluster_population.py passing. No other test file that names
the condition or the count covers these paths, by grep; I did not run the mutations elsewhere.

| mutation | place |
| --- | --- |
| a continuous treatment counts clusters with no observed outcome | `_estimand_kinds.py` `point_arms_read` |
| the score assessment does the same | `effect_curves.py`, `score_assessment` |
| a policy over continuous nodes is masked by "followed" | `longitudinal/estimator.py` `_arms_read` |
| curve notes and band notes repeat the condition | `plotting/_curves.py` `_support_notes`, `_band_note` |
| the truncation curve drops the condition from `support_reason` | `sensitivity/positivity.py` |
| the quadrature relabel drops it | `estimators/tmle.py` (`condition.condition`) |
| the two-phase rebuild drops the count | `estimators/two_phase.py` `_rebuilt` |

I ran the two policy counts and a banded curve by hand, and they are right, so for those this is a test gap only. Review 1 finding 2 named the truncation,
quadrature, two-phase and longitudinal-policy paths, and progress.md calls it fixed.

Fix: add a shift fit with `delta`, a score assessment with missing outcomes, a censored shift plan (each expects 15 of 40),
a clustered `LTMLE` curve with a band (count 1), a truncation curve, and direct calls for the last two.

### 6. minor. "This is not a safe limit" can follow the wrong sentence
`_summary/_estimates.py` `cluster_population_note`. With `Static(1)` and a known `Rule` on 40 clusters, the note gives the
number for the first row, then the long unnumbered condition for the other two, then "This is not a safe limit. A more
common kind ...". "This" no longer points at the percentage. Fix: print the unnumbered group last, after the limit sentence.

### 7. minor. The table of counts leaves out estimates
`docs/technical-reference/inference.md`, the `J` table. A known covariate rule of a point treatment (`Rule`) and its contrasts
have no count, but the row says "a stochastic or learned rule". A longitudinal known rule does have one. The natural-course
estimates (PAR, PAF, `ey_obs`) and two-arm working models read the smallest arm and are not listed. Fix: "any point rule other
than a static arm", and add the natural-course family to the contrast row.

### 8. minor. Replicate-weight fits are not named as the exception
Technical reference: "on every record of a clustered interval". User guide: "every interval with clusters". scope-and-refusals.md:
"every interval of a clustered fit". A replicate-weight fit with `id=` carries no condition, by plan section 1, and no page
says so. Fix: one sentence in the technical reference with the reason (the survey design defines the population), and a clause
in the user guide.

### 9. minor. Four waivers are false or miss a sentence that is now incomplete
- `docs/user-guide/longitudinal-plans.md`: "does not discuss clusters or interval support". The page discusses the
  `supported` and `experimental` labels at lines 91-114, 253 and 327-341. The true reason is that no label changes.
- `docs/api/plotting.md`: "the page lists functions and arguments". Lines 14-21 say what `notes(fig)` returns and tell the
  reader to check it for outcome assumptions even when the interval is supported. The cluster condition belongs there,
  as it was added to `user-guide/plots.md`.
- `docs/user-guide/sensitivity.md` lines 11-15: "Keep the interval's outcome assumptions ... Read the outcome condition in
  the E-value summary notes". The E-value summary now prints the cluster condition too.
- `docs/technical-reference/validation-methods.md` lines 5776-5778: the same sentence about each replicate's `support_reason`.

Fix: correct the first reason, add a clause to the other three pages and drop their waivers.

### 10. minor. The roadmap gives the wrong kind of missing argument
`docs/roadmap.md:212` and `:2584` file the coverage claim under "arbitrary dependence", which line 190 defines as an argument for
a fixed number of dependent units. The clusters here are independent, and what is missing is coverage at a finite number of
them, uniform over the share of a kind. "Asymptotic" is closer. The same row says that every clustered interval states "the
size of a kind its cluster count can miss"; estimates without a count do not. Fix both.

### 11. minor. "the clinics that followed each plan"
`docs/user-guide/longitudinal.md`, "Clustered units and survey weights". Patients follow a plan, not clinics, and one patient is
enough for the clinic to count. "the sampled clinics hold every kind of clinic that matters" also omits the second condition, that
rare kinds are drawn often enough. Fix: "counts the clinics where at least one patient followed the plan to an observed outcome".
