# X121 (f) implementation review: `trial-with-external-data`

**Verdict: merge after fixes.** Blocker 0, major 3, minor 5, nit 2.

Reviewed `git diff e671bb7c...HEAD` on `claude/project-thread-v8m49a` (b5ff988d) against plan-f revs
1 to 3, both plan reviews, `pr-body-f.md`, ETD-S1 to ETD-P1 and TR-P1. Probe and mutation scripts:
`/tmp/claude-0/-home-user/944f13d8-216b-5ca2-a989-8980b96e5fcb/scratchpad/implreview/`
(`probe1.py` re-runs the notebook and dumps `assess()`, the nuisance and corrections reports;
`probe2.py` mutates the generator; `mutplug.py` mutates C1/C2).

## Verified, no finding

- **Plan conformance.** Every plan item 1 to 11 and the Other-pages items are built: generator
  offset constant 3, seed 11; `plan` and `association-reading` mechanism (ETD-S2) and `index.md`
  row; protocol step with the five changed fields and the hypothetical death strategy (ETD-M1);
  "for your own data" comments (M9); `summary()` printed and read, `q_bounds` sentence (M3, S3);
  `assess()`, score ratio, corrections, per-fold bias columns, overlap figure with companion values
  and notes (M2, M4, M7); method-evidence table with gap sentences and the ETD-P1 link (M8); Go
  deeper options lesson with forest and truth (TR-P1, M5, M10), binary lesson, flexible lesson
  (M6); user-guide sentence; ETD-P1 section. All six user-guide Options rows run. Outside the plan:
  `docs/user-guide/assessment.md` (one sentence, reasoned in the PR body; see minor 4) and the two
  prose-ledger rows dropped because their sentences were rewritten. Nothing else.
- **C1/C2 correctness and tests.** Labels reach both the checks table and "Rows in full"; three
  vs four models follows the learner roles; Study section only under `detail="full"`. Mutations
  (delete `AdaptiveTMLECorrections.check_label`; nuisance property ignores missingness; delete the
  property; `_protocol_section` always given `None`) each fail exactly one of the two new tests.
- **Numbers.** Every number in every reading matches a stored output (re-executed: identical);
  the narration tests agree. Seed-11 figures match `probes/f/seed11_lawB.out`.
- **Protocol fields vs generator.** `changed_fields` equals the five fields named in
  `protocol-reading`; outcome "on the simulation's own scale" matches the generator.
- **Statistical claims.** Pooled-gap mechanism: offset contribution 3 x (1203/1465 - 1237/1535)
  = 0.05 of the 7.58 gap. Missing-score condition (pilot only) matches `adaptive-tmle.md:52,264`.
  The `force_arm` and controls-only width claims match the plan's 60-draw sweep (min ratio 0.996,
  0.991) and the exact-law 1.00; "in this sample" kept on controls-only. "No more precise than the
  trial alone" matches the reported contrasts 1.022, 1.056. Binary truth is right: the randomized
  pilot difference on the 2,000,000-row draw is 0.2631 against the page's 0.2611 (MC SE about
  0.0015). No single-draw property claim. Paragraphs at most six sentences.
- **Method-evidence table and ETD-P1 section** match the Evidence section and the implementation
  matrix (h2_pooled, a4, a5, f1a/f1b, b1y reported, S6/K6 reporting, no property cell, R pairing
  for the pooled form declared not run, CV form no comparator). Links resolve.
- **Runs.** `test_documentation_runtime.py -k "trial-with-external-data or narrated or
  refit_cells"` 54 passed; `test_atmle_workflow.py` and `test_documentation_links.py` 5,536
  passed; links `-k "trial or adaptive or assessment or index"` 275 passed;
  `test_documentation_api.py` 306 passed; `test_documentation_prose.py` 25 passed; `tests.prose
  --path` on each changed doc: no unjudged finding on the changed text; main path 1,860 of 2,000
  words; `ruff format --check` clean; mypy clean on the two estimator modules.
- **Callback.** Each assertion maps to a reading and can fail; `HARDWARE_SENSITIVE_CELLS`
  names only the booster cell with its reason; tolerances for the SE relations (10%) and the 0.6
  SE ratio (actual 0.54) are sane.

## Findings

### 1. major: `ruff check` fails on the C2 import

`src/cleverly/estimators/_atmle_summary.py:23-24`. `ruff check` reports I001: `_setup` is imported
before `_learners`. The CI lint job fails, and the PR body ticks "`ruff check` ... on the changed
files". Fix: `ruff check --fix` on the file (swap the two lines).

### 2. major: `tests.docs_impact` fails on the draft body

`/home/user/cleverly-beta-plans/rows/X121/pr-body-f.md`, the two `Docs-waiver:` lines.
`python -m tests.docs_impact --worktree --body-file pr-body-f.md` exits 1: "the waiver for
docs/user-guide/reading-output.md is stale: no finding names it" (same for
`results-assessment.md`); both are only "worth a look" rows. The body ticks "docs_impact passes".
Fix: delete both waiver lines (optionally mention in prose that the two pages name no changed
label).

### 3. major: the binary truth's "independent" check is not independent of `simulate`

`tests/unit/tutorial_semantics/trial_with_external_data.py:191-204` (`_check_binary`). The
callback re-types the score formula (`50 + 3r + 2age + N(0, 8)`, `+5 + 2r`) and Monte-Carlos it, so
it checks the normal-law arithmetic of cell `binary-outcome`, not that the truth follows the
generator. Mutation: change `simulate`'s noise to `rng.normal(0, 10, n)` (or `2 * age` to
`4 * age`) in cell `data`; the page's truth stays 0.261 while the true effect becomes 0.221
(0.246), and `abs(simulated - truth) < 0.003` still holds. The plan (rev 2, finding 9) asked for
"a potential-outcome Monte Carlo of `simulate`'s law". Fix: use the pilot's randomization on the
large draw, which reads `simulate` itself:
`p = large[large.in_pilot == 1]; y = p.transition_score > 55;
d = y[p.transition_navigation == 1].mean() - y[p.transition_navigation == 0].mean()`,
assert `abs(d - truth) < 0.006` (about 4 MC SE; today 0.0020).

### 4. minor: `assessment-reading` misdescribes the twelve rows not run

Cell `assessment-reading`. "The other twelve, the refutation tests and every sensitivity
analysis, do not run on this kind of fit, for the printed reason." The twelve are the truncation
curve ("cap on extreme weights"), the refutation tests and ten sensitivity analyses
(`probe1.py` output), and the printed reason is the refutation row's only; the sensitivity rows
say "no bound is derived". Fix: "The other twelve, the cap on extreme weights, the refutation tests
and every sensitivity analysis, do not run on this kind of fit; the printed reason is the
refutation tests', and the others have no bound derived for this fit."

### 5. minor: `overlap-reading` names the plotted chance as the fit's trial-membership model

Cell `overlap-reading` (and the "before the fit's update moves them" clause). The lower panel draws
`fit.source_probability`, which is `raw_pibar`, a separate covariates-only fit of P(S = 1 | W)
(`src/cleverly/estimators/atmle.py:1653-1656, 2606`; "nothing downstream of the targeting reads
them", `atmle.py:1630`). The fit's own trial-membership model, which the targeting updates, reads
the covariates and the arm (`atmle.py:1650-1652`). So "from a logistic regression on the three
covariates" is right for the panel but not for the model the summary header names, and the update
moves the other model. Fix: "from a logistic regression on the three covariates, fitted for this
display; the fit's own trial-membership model also reads the arm, and its chances are the ones the
update moves". The library note at `plotting/_overlap_time.py:685` carries the same loose wording
(out of scope; mention for the plotting owner).

### 6. minor: `_check_flexible` compares rounded standard errors in a hardware-sensitive cell

`tests/unit/tutorial_semantics/trial_with_external_data.py:211`
`round(boosted.se, 2) == round(borrowed.se, 2)`: today 0.3635 against 0.3596, so the boosted SE is
0.0015 from printing 0.37, in the one cell declared hardware-sensitive and on a library that
floats. A rounding flip fails the fast tier for no real change. Fix: assert
`abs(boosted.se - borrowed.se) < 0.02`, and in cell `flexible-reading` write "about the same
standard error, 0.36".

### 7. minor: `assessment.md` now contradicts itself on `corrections()`

`docs/user-guide/assessment.md:363-366`: "`corrections()` applies only to a `DRTMLE` fit ... An
adaptive TMLE fit ... also answers it". Fix: "`corrections()` applies to a `DRTMLE` fit ... and to
an adaptive TMLE fit of a trial with external data, which reports its own updates; ordinary and
collaborative TMLE report it as `not_applicable`."

### 8. minor: ETD-P1 (b) gives one reason for three refusals

`docs/technical-reference/adaptive-tmle.md:434-436`: "No refutation, sensitivity bound or
truncation curve is derived ... because a refit selects its own working model". That is the
code's reason for refutation and truncation; for the sensitivity bounds the code says the estimand
is a projection onto a selected working model, and the page's own Refusals row says "their bounds
assume a point-treatment fit". Fix: "No refutation or truncation curve is derived, because a refit
selects its own working model, and no sensitivity bound, because the bounds assume a
point-treatment fit and not a projection onto a selected working model ([Refusals](#refusals))."

### 9. nit: "external arm" is undefined on the page

Cell `options-heading` ("gives each external arm a free shift") and `options-reading`. The page
otherwise says "the records". Fix: "gives the records' offered and other patients each a free
shift".

### 10. nit: the missing-score fit's refused tilt checks are not asserted

Cell `options-reading` says the missing-score fit refuses the missing-outcome tilt checks. Fix
(optional): in `_check_options`, assert the `missingness` and `tipping_gamma` rows of
`options["missing scores"].assess().to_frame()` are `unavailable`.
