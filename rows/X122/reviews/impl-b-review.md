# Review of X122 part (b) implementation, "Effects by group, with intervals"

Reviewer: independent implementation review, 2026-11-26. Branch `claude/x122-part-b` in
`/home/user/x122b`, four commits on `origin/main` (e05ac21ed, ca135ca98, 63d6d8fb2, 65af1baeb).
I checked the code and artifacts, not the PR body's claims. My probes are in the session scratch dir
(`revert/`, `intgrp.py`, `mc.py`, `probe.py`).

## Verdict: approve with changes

The code is sound. The D1 fix is correct and minimal. The tests fail without it, and integer-coded
groups behave exactly as before. The generator's truths hold under an independent Monte Carlo
check, and its controls bite. The seed is pinned by rule, the sweep reproduces, and every rate the
page quotes is in the committed log. All targeted checks pass.

Three one-sentence accuracy fixes are blocking: one relation on the index page that the sweep
contradicts, one support-label meaning that the owner row contradicts, and one misdefined
sensitivity strength. None needs a re-execution beyond the notebook prose and the index row.

## What I ran

| check | result |
| --- | --- |
| `test_curve_assessment.py` and `test_datasets_home_support.py` | 44 passed |
| the two new curve tests on a scratch copy with `_curve_assessment.py` reverted to `origin/main` | both **fail** with `DataError: the modifier column 'G' is not in the rows given` (`bases.py:103`) |
| integer-coded group (0, 1, 2), `Additive(Indicators, Linear)`: out-of-fold predictions, calibration and risk comparison, old code against new | identical to the last digit |
| `test_documentation_api.py`, `test_docs_map.py`, `test_documentation_links.py`, `test_documentation_prose.py` | 5,873 passed |
| `test_documentation_runtime.py -k subgroup-effects` | 9 passed; with `-m slow`, 1 passed |
| `python -m tests.docs_impact --worktree --body-file pr122b.md` | PASS (3 routed pages, all updated) |
| `python -m tests.prose` | no unjudged finding on the page |
| `scripts/render_for_reader_review.py` | PASS, 1,719 main-path words of 2,000 |
| `sweep.one(100)` and `sweep.one(150)` rerun against `sweep.csv`; `summarize.py` rerun against `summary.log` | identical rows; identical log |
| independent Monte Carlo of the law (n = 4,000,000, own draws of Z(a) and Y(a, z)), plus IPW on a drawn frame (n = 2,000,000) | every truth within MC error (below) |

Monte Carlo against `home_support_truth()`:

| group | total effect | E[Y(0)] | risk ratio | direct, visit 0 | direct, visit 1 |
| --- | --- | --- | --- | --- | --- |
| family | 0.0726 / 0.0730 | 0.3771 / 0.3775 | 1.1926 / 1.1934 | 0.0199 / 0.0200 | 0.0598 / 0.0600 |
| alone | 0.1933 / 0.1930 | 0.2969 / 0.2975 | 1.6512 / 1.6487 | 0.1398 / 0.1400 | 0.1802 / 0.1800 |
| paid carer | 0.1127 / 0.1130 | 0.3767 / 0.3775 | 1.2991 / 1.2993 | 0.0599 / 0.0600 | 0.1000 / 0.1000 |

The least-squares fit of Y(1) − Y(0) on (1, alone, carer, age) gives −0.1364, 0.1206, 0.0400 and
0.0030, against the truth's −0.137, 0.120, 0.040 and 0.003. The IPW group effects from drawn columns
are 0.0727, 0.1942 and 0.1122.

## Blocking findings

**B1. BLOCKING. The index row states a relation that the sweep contradicts.**
`docs/examples/index.md:32` says the simple comparison understates the gain "in every group, most
for patients who live alone". In `sweep.csv` the mean gaps are 0.062 (family), 0.063 (alone) and
0.058 (paid carer). Alone has the largest gap on only 42 of 100 draws. By the law the confounding
bias is about the same in each group. Only seed 100 happens to show alone largest (0.056 against
0.042 and 0.031). `docs/development/example-notebooks.md:277` requires a qualifier below 90%, and
this relation is not true in expectation at all. **Change:** end the row at "understates the gain
in every group". The notebook itself (cell `association-reading`) does not make the claim.

**B2. BLOCKING. The main path misstates what `supported` means for this fit.**
`docs/examples/subgroup-effects.ipynb:529` says that every row reads `supported`, "meaning a
simulation study checked these intervals on fits of this kind". The owner row says otherwise:
`src/cleverly/_support_rows.py:3479-3481` says that a basis other than the studied one
"(Indicators, Cosine, BSpline, Additive, Tensor) … reads supported and rests on the theory alone".
The page's own Go deeper says the same thing (`subgroup-effects.ipynb:911`, "No study fits group
indicators as the shape … the label rests on the method's theory"). So the main path and Go deeper
contradict each other, and the main path is the sentence most readers read. **Change:** for
example, "Every row reads `supported`: a simulation study checked these intervals for a straight-line
shape fitted the same way, and for group indicators the label rests on the method's theory (see How
we know the method works under Go deeper)."

**B3. BLOCKING. The outcome-side strength of the bound is defined wrongly.**
`subgroup-effects.ipynb:751-752` says: "One is the share of the outcome's variation that the
adjusted columns leave unexplained". That is the base the strength is a share *of*, not the
strength itself. The owning user-guide page defines `cf_y` as "the share of the outcome's
variation, left after adjusting for your covariates, that the confounder would explain"
(`docs/user-guide/sensitivity.md:105-106`). The code comment in cell `sensitivity` ("A strength is
a share: of the outcome's variation the adjusted columns leave unexplained …") is ambiguous for the
same reason. It was copied from `conditional-effects.ipynb:997-998`, so leave that page alone in
this PR. **Change:** "One is the share of the outcome's leftover variation, after the adjusted
columns, that the left-out cause would explain; the other is how much it would change the weights
the fit uses …", and the same in the comment.

## Non-blocking findings

**N1. NON-BLOCKING. The D1 fix is correct, minimal and exact, but it departs from the agreed
routing.** `src/cleverly/_curve_assessment.py:678-701`:
- `_frame` now adds each modifier column from `modifier_frame(data, columns)`. That is the same
  reader the fit uses to build its design (`effect_modification.py:593`, `estimators/ep.py:1566,
  1597, 1645, 1882`), applied to the same `CausalData`, so a refit's `predict` reads exactly the
  values the fit read.
- The encoded covariate columns stay in the frame. They are harmless, because `predict` reads only
  the modifier columns.
- A numeric modifier is overwritten with identical values. My integer-group probe confirms that
  nothing changes there, so no study moves.
- Both new tests fail on the reverted code. The witness has real teeth: the alone minus paid-carer
  gap is above 0.2, and the comparison runs against refits at the caller's raw rows. The mutation
  control rotates the rebuilt levels and must then disagree. It patches
  `effect_modification.modifier_frame`, which `_frame` imports at call time, so the patch reaches
  the code under test.

`plan-b.md:318` and the plan review (N6) both routed D1 to X123 as "not in-row: it changes `src/`
and needs its own review", and `scope.md` says that a code finding goes to X123 or X124. If the
maintainer agreed to fold it in, say so in the PR body, and mark D1 discharged in X123's row so it
is not done twice. No doc described the old crash: `docs/user-guide/conditional-effects.md:161`
already promised that a check that cannot run is listed with its reason. That stays true, and no
page needs a change for the fix.

**N2. NON-BLOCKING. The new test docstring cites a plan-internal ID.**
`tests/unit/test_curve_assessment.py:728` says "(defect D1 of X122)". X122 is in `docs/roadmap.md`,
but "D1" exists only in the beta-plans folder. Write "(X122 (b))" or describe the defect.

**N3. NON-BLOCKING. The generator test's module docstring is stale.**
`tests/unit/test_datasets_home_support.py:7` says "the share with a 7-day visit in each arm", but the
test weights by the true offer chance (`_visit_share_matches`). Line 13 says "Two mutated frames",
but the test has three. The controls themselves are meaningful:
- the three wrong truths sit 0.04, 0.053 and 0.08 away, against an MC SE near 2.5e-4;
- the shuffled group breaks the IPW alone effect;
- the offer-blind visit moves the weighted E[Z(1)] from 0.575 to 0.425;
- the unwired outcome keeps the total effect and moves the direct effect at visit 0 by 0.053, and
  the test asserts both halves.

**N4. NON-BLOCKING. The visit-yes coverage sentence mixes coefficients and group effects.**
`subgroup-effects.ipynb:1030-1032` explains the two misses (family's group effect and paid carer's
group effect) with "each coefficient's interval at this level covered … 0.95 to 0.96". Family's
effect is the intercept, but paid carer's effect is the intercept plus a difference, and the sweep
records no per-group coverage for it (`sweep.py:166-177` records only the coefficients and the
joint `direct1_points_cover`). Either add per-group coverage columns, or say "each coefficient's
interval" and "all three group intervals together (84 of 100)" without tying the paid-carer miss to
a coefficient rate.

**N5. NON-BLOCKING. "Score checks" is undefined on this page.** `subgroup-effects.ipynb:1037` says
that "the held-out curve checks and the score checks refuse on a direct effect". The page calls
`score_equations()` "the correction's equations", and on the direct fit that check **runs**
(`probe.py`: `ScoreCheck(passed, 4 equations)`). What refuses is `assess_score` and the targeting
curve (`docs/technical-reference/conditional-effects.md:836`; message "The held-out curve checks,
the score assessment and the targeting curve …"). A reader will take "score checks" to mean the
equations they just saw pass. Write "the held-out curve checks and the check of a priority score
refuse …".

**N6. NON-BLOCKING. Small reader fixes.**
- `subgroup-effects.ipynb:1181`: "No omitted-variable bound runs on a ratio coefficient, and the
  refutation checks do" reads as a slip. Write "but the refutation checks do run". I confirmed
  that the bound refuses and `refute` runs on `log_crr_projection[...]`.
- `subgroup-effects.ipynb:827`: randomizing "needs none of these conditions" overstates the point.
  Randomization removes the no-hidden-confounding and overlap conditions, but not the
  well-defined-treatment and no-interference conditions the page listed. Write "which removes the
  need for that condition".
- `subgroup-effects.ipynb:738`: "the checks … also run here" is true for four of the five checks.
  `modifier_stability` is unavailable on a one-modifier basis, as documented, so the sentence is
  acceptable as it stands.
- The stored summary output at `subgroup-effects.ipynb:330` prints "projection of the conditional
  average treatment effect … onto a declared basis", and no reading glosses "projection". One
  clause in `identify-reading` would do it ("the summary calls this a projection: the closest
  effect of the declared shape, here one value per group").
- `assessment-reading` says only "The correction solved its equations". Half a sentence on why
  that matters (the step that removes the bias finished) would help a cold reader.

## Cold reader review (persona: a data scientist who knows Python and regression)

I read the rendered page (`render_for_reader_review.py` output) as that reader, then checked each
number against the stored outputs.

- **Lead with the answer.** Yes. The At a glance section gives the three effects, the difference
  with its interval, the test, and the one condition the answer rests on.
- **Terms.** CATE, the reference level, the band, TMLE, out-of-fold, the heterogeneity test,
  overlap and the controlled direct effect are each defined at first use. Not defined:
  "projection" in the output and "score checks" (N5, N6).
- **Library vocabulary.** No "nuisance", "targeting", "rung" or "registry" appears. "Protocol"
  appears only as `StudyProtocol`, with a plain gloss.
- **Paragraphs.** None is over six sentences; the longest, `by-age-reading`, has six. No em dashes.
  No "the table below shows". One "X, not Y" form, which is acceptable.
- **Accuracy.** Every number in the prose matches its stored output. Every in-sample relation is
  worded "in this sample" or reads the draw directly. Every repeated-draw rate is in `summary.log`
  and asserted by the callback. The B3 reading of the direct effect is now right: the gaps of
  0.053 and 0.013 are printed from the generator, and "the differences between groups … do not run
  through the visit" follows from them. Apart from B2, the support labels match the code:
  coefficients and both bands are `supported`; the direct-effect band is `experimental`
  (`_support_rows.py` T49.intermediate); `strata=` and the log ratio are `supported`. The refusals
  quoted (E-value, simulated confounding, the ratio bound, the held-out checks on a direct effect)
  reproduce in `probe.py`.
- **Where a cold reader stalls.** First, "Every row reads supported" against the Go deeper table
  (B2). Second, the two-sided strength definition (B3), which reads as if the strength were the
  unexplained share itself. Third, "score checks" in the direct-effect section (N5).

## Seed and sweep

- Seed 100 is pinned by the rule "first seed of the swept range", stated in the data cell's comment
  (`subgroup-effects.ipynb`, cell `data`), the callback docstring and `sweep.py`'s docstring.
- `sweep.one(100)` reproduces `sweep.csv`'s row 100 exactly, and that row matches the page:
  naive family 0.031, p = 0.000296, rv 0.0451, seven of nine age points covered. Seed 150 also
  reproduces.
- The sweep fits the page's configuration (without the protocol, which does not change the
  estimate).
- Each relation the page states is backed by the log:
  - simple differences below the truth: 100 of 100;
  - pointwise intervals: 88; band over the groups: 96;
  - age slope interval excludes 0: 81, so the page says "in this sample";
  - nine-point misses on 21 draws, band misses on 2;
  - bound above 0: 97;
  - refutation relations: 100, 100 and 99;
  - direct effect at visit yes: coefficients 0.95, 0.96 and 0.95, joint 84; family coefficient at
    visit no: 100, so the page says "may be wider than it needs to be", per plan-review N5.
- There is no sign of cherry-picking.

## Declined or adjusted findings

- **N3, raw visit shares by arm: justified.** The plan review's suggestion was itself wrong. The
  offer and the visit both read discharge risk, so the raw arm means of `pcp_visit_7d` are not
  0.575 and 0.275. Weighting by the true offer chance is the right check, and the offer-blind
  mutation fails it.
- **N8, the `Tensor` cross-check only in the callback: justified.** `_check_strata` sums the
  interaction terms before comparing, at 1e-6, as the review asked. The page does not claim the
  equivalence.
- **Q3, no calibration line: justified.** With D1 fixed in this PR, the original reason ("would hit
  D1") is gone, but the check reads experimental for a projection (`_support_rows.py:3490`), and a
  calibration slope on a saturated three-level curve is a noisy and confusing reading. This draw
  gives 0.36 with two folds. The page says neutrally that the checks run and why they are not
  shown.
- **Dropped figures (the direct-effect differences 0.120 and 0.040): justified.** The page prints
  the per-group direct effects and the generator's gaps, so the reader can see the group
  differences without unprinted decimals. The forest figure follows plan-review N7: per-group
  effects from an intercept-free fit, with `truth=`, rather than the coefficients around 0. The
  callback checks that both fits give the same group effects.

## Docs, API and map

- `make_home_support`, `home_support_truth` and `home_support_effect` appear in
  `docs/api/datasets.md` (table and autosummary), `docs/api/object-index.rst` and the datasets
  `__all__`.
- `tests/docs_map.py` adds a "home-support data" area and routes the conditional-effects area to
  the new page.
- `test_documentation_api.py` and `test_docs_map.py` pass. The docstrings' examples run in the fast
  tier.
- The counts in `docs/README.md` and `docs/examples/index.md` agree with the 23 notebooks.
