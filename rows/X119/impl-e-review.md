# X119 (e) implementation review: `model-based-over-time`

Branch `claude/project-thread-kyxq9c`, `git diff 86e18339...HEAD` (commits `21d351a4`, `fb6f8596`,
`c77cc15b`) plus the uncommitted re-execution of the notebook. Plan: `rows/X119/plan-e.md` rev 1 and
"Rev 2". Reviewer: adversarial implementation review (statistics, code, callback, page rules,
writing). Scratch files: `/tmp/claude-0/-home-user/cef53a9f-1b1e-59af-b9be-77f1cf407f6f/scratchpad/review2/`.

**Verdict: merge after fixes.**

Counts: blocker 0, major 0, minor 4, nit 9.

## Checks run

| check | result |
| --- | --- |
| `pytest -n 0 tests/unit/test_datasets_recovery.py` | 30 passed |
| doctests of `src/cleverly/datasets/recovery.py` | 4 passed |
| forest regression test on the fixed code | 3 passed (`-k forest_truth`) |
| forest regression test on the **old** `_forest.py` (`git show 86e18339:...` exec'd over the module by a pytest plugin, `oldplug.py`) | `test_forest_truth_follows_each_row_when_panels_regroup_the_rows` FAILS: `'second difference': 0.62 != 0.13`, `'mean if treated': 0.13 != 0.62`. The test is a real witness |
| the 8 static `test_documentation_runtime.py` cases for this notebook (narration, section scope, companion, stamp, context, version, reader measures, memory address) and `test_the_derived_refit_cells_are_the_reviewed_ones` | 9 passed |
| `tests/unit/test_documentation_api.py` | 307 passed |
| `tests/unit/test_documentation_prose.py`, `test_documentation_links.py` | 5509 passed |
| `scripts/render_for_reader_review.py ... --budget 2600` | `PASS; 2571 main-path words of 2600` |
| `mypy` on `recovery.py`, `_forest.py`; `ruff check` and `ruff format --check` on every touched file | clean |
| sweep: old csv against new, every shared column | no point estimate moved by more than 1e-9; 14 coverage flags moved (1+3+4+1+1+2+1+1), matching the log diff |
| sweep numbers quoted on the page, recomputed from `sweep.csv` | 0.4285 (0.43), 0.9630 (0.96), 380 draws above 1.165, 23 rejections, 1.659 (1.66) all hold; every count in a reading equals `sweep.log` |
| cell times from the stored metadata | `refute` 13.2 s (refit cell), `bootstrap` 21.7 s, every other cell under 2 s |
| uncommitted notebook diff | execution timestamps only; no output text changed |

Not run (machine limits or out of scope for this review): the notebook's semantic and refit tests
at documented size, `nox -s docs`, `python -m tests.docs_impact --worktree`. Run them before the PR.

## Plan conformance

Every rev-1 item and every Rev 2 remediation is done, with these notes:

- Rev 2 #1: offers estimated by LTMLE on `offers_made` with the first two rules, gain per offer
  dropped, share by `fit.contrast(lambda pair: pair[0] / pair[1], [TARGETED, GAIN])` on the
  three-plan fit, both pinned. Done.
- Rev 2 #2, #9: rule-applying Monte Carlo draw independent of the truth code, mutation control,
  column test, booleans, refusals, `Stochastic` refusal. Done. The mutation is on the score only
  (nit 9).
- Rev 2 #6: all new counts (380, 376, 380, 383, and 381, 385 for the shares) lie inside 371 to 388.
- Rev 2 #11: the "3 rows" band note was to go to the coordinator for X124; not verifiable from
  the branch. Confirm in the thread.
- Plan-review "Checks with no finding" asked the forest test to also assert the difference panel's
  axis limits include the truth; not done (nit 7).

## Statistics and claims: verified

- Offer count identification: under the rule, offers = `lives_alone` + S2^g + S3^g, S3 is
  recorded before the day-20 offer, so the counterfactual of `lives_alone + symptoms_day10 +
  symptoms_day20` under the first two rules equals the offers the full rule makes. LTMLE on that
  outcome with treatments (`offer_discharge`, `offer_day10`) and `q_bounds=(0, 3)` identifies its
  mean under the same sequential exchangeability and overlap as the page. By hand:
  0.35 + 0.265 + 0.20775 = 0.82275, equal to `recovery_offer_count(*RULES)`.
- `recovery.py` finite sum: day-20 symptom law reads only `lives_alone` and the day-10 offer
  (`_symptoms_day20`), and the rule's day-10 offer is evaluated per `s1` branch before `p2`, so the
  sum is exact for a rule of the binary history. Targeted gain 6.0765 holds.
- LTMLE reading: every offer logit in `make_recovery_score` is main terms in the history (o2: risk,
  alone, s1, o1; o3: risk, alone, s2, o2), so "its offer models are right" holds; its score
  regressions miss the `offer x lives_alone` term of the day-20 flag, which double robustness
  covers. `experimental` reason: `_support_rows.py:4624-4631`, G08 binary outcome, three levels;
  no TMLE-engine long row has a continuous outcome (only SDR/g-comp rows use `BOUNDED`), so the
  method-evidence sentence "No study covers LTMLE with a continuous score" holds.
- Targeted label reading: `parametric-gformula.md` accuracy table has the rule cell only on G1
  (binary outcome) and continuous laws G2 and G5 with fixed plans. True.
- LTMLE study row: `ordinary-categorical-longitudinal-tmle.md` "three constant plans, one mixed
  plan, and one dynamic plan", binary outcome, two nodes. True.
- Bootstrap heading: `parametric-gformula.md:189-191` (McGrath et al. 2020, `gfoRmula` report the
  bootstrap). True.
- Overlap lesson: `class_probabilities[t][:, 0]` is the probability of the non-reference level
  (offer = 1) (`structural.py:1108-1112`); medians 0.163, 0.557, 0.539 match the offer rates. The
  fit refuses below `min_eigenvalue` (`structural.py:1996-2012`). True.
- Interpret: 0.55 and 0.82 declared in `NARRATION_SOURCES`; 1.66 = 12.3236 - 10.6644.

## Findings

### 1. (minor) The bootstrap cell recomputes the library's interval by hand and reads its label by regex

Evidence: cell `bootstrap` imports `re` and `numpy`, computes `np.percentile(replicates, [2.5,
97.5])` and `replicates.std(ddof=1)`, and extracts the experimental note with
`re.search(r"No validation study covers ...", " ".join(booted.summary().split()))[0]`. The
library already attaches these to the estimate: `ParameterEstimate.bootstrap` is a
`BootstrapSummary` with `std_error`, `ci` (the `np.quantile` percentile limits) and `support`
(`inference/influence.py:2277-2330`). The reader is taught to parse summary text, and the regex
returns `None[0]` (a `TypeError`) the day the note's wording changes. The reading's "as the last
line says" refers to the library's interval while the cell prints its own copy.

Fix: replace the body after the fit with

```python
boot = booted[GAIN].bootstrap
derived = result[GAIN]
print(
    f"derived:   standard error {derived.std_error:.2f}, "
    f"interval {derived.ci[0]:.2f} to {derived.ci[1]:.2f}"
)
print(f"bootstrap: standard error {boot.std_error:.2f}, interval {boot.ci[0]:.2f} to {boot.ci[1]:.2f}")
print("bootstrap interval:", boot.support.label, "-", boot.support.reason)
```

drop `import re` and `import numpy as np`, and in `_check_bootstrap` read `boot` (`n_replicates
== 100`, the same rounded literals, `boot.support.label == "experimental"`). Check that
`support.reason` prints one short sentence; otherwise print the label only and keep the reading's
sentence. Re-execute the notebook.

### 2. (minor) "Eigenvalue" is glossed incompletely, and the 1 at the third decision is unexplained

Evidence: `blip-overlap-reading`: "The smallest eigenvalue, 0.2758 at the first decision, measures
how much the offers still vary among patients with the same record, and the fit refuses when it is
too small." The quantity is the smallest eigenvalue of the standardized Jacobian block
(`structural.py:1096-1099`, `:1241-1248`); it also falls when a named blip column is nearly
collinear with the rest given the history (`structural.py:2004-2010`). The output prints `1` at
time 3, which is exactly 1 because that decision has a single effect (a 1x1 block standardized to
unit diagonal). A reader reads 1 as "perfect".
The page also repeats "near 0 or 1" twice in its first sentence.

Fix: replace the cell with
"No fitted chance comes near 0 or 1: the smallest is 0.075, at the discharge offer. The smallest
eigenvalue is a score of at most 1 that falls toward 0 when the offers barely vary among patients
with the same record, or when the columns named for the effects nearly repeat each other; the fit
refuses below a floor. It is 0.2758 at the first decision, and exactly 1 at the third, which has a
single effect. These numbers describe the blip fit's offer models, so they cannot show a lack of
overlap that a wrong offer model hides."

### 3. (minor) A technical page now misdescribes the comparison

Evidence: `docs/technical-reference/structural-dynamic-effects.md:49-51`: the tutorial "compares
its regimen levels with the parametric g-formula, and reads `check_model()`". The `compare` cell
now compares the gain of `always` over `never` only (four fits, plus LTMLE), and no cell sets the
blip model's plan means beside the g-formula's.

Fix: "...fits this estimator on three binary nodes with a baseline feature in the first two blips,
compares its gain of `always` over `never` with the parametric g-formula and longitudinal TMLE,
and reads `check_model()`." Optionally add to `parametric-gformula.md:46-49` "and a known
history-dependent rule, cross-checked by longitudinal TMLE". Then rerun `tests.docs_impact`.

### 4. (minor) "LTMLE" is used in the prose before it is defined

Evidence: `compare-heading` "tests the blip model's linear effects against LTMLE" is the first prose
use of the abbreviation; `title` and `identify-reading` say "longitudinal TMLE" and only the
`compare` code comment expands it. The base page defined it in prose ("longitudinal TMLE
(LTMLE)"). `writing-for-readers.md`: define each term where it first appears.

Fix: in `identify-reading`, "For the gain alone, longitudinal TMLE (LTMLE, method `tmle`) needs
only all its offer models or all its score models right, and no form for the effects."

### 5. (nit) "Both answers" now follows three methods

`title`: "Both answers depend on their models." comes after the g-formula, LTMLE and the blip
model. Fix: "Each answer depends on its models." and, in the next paragraph, "Every answer is also
causal only if...".

### 6. (nit) The offers interval is not attributed

`targeted-reading`: "(0.49 to 0.61 by the g-formula) for 0.82 offers per patient (0.79 to 0.85)".
Fix: "for 0.82 offers per patient (0.79 to 0.85 by LTMLE) instead of 3."
The label sentence is hard to parse; optional replacement: "The g-formula's `supported` comes from
its study's fixed plans on a continuous score, because `cleverly` groups a known rule with fixed
plans; that study checks a rule only with a 0-or-1 outcome."

### 7. (nit) Forest test does not cover the axis-limit half of the fix

`_panel(..., truths=mine)` sets the axis limits from the same per-row truths. Add to the new test:
`assert all(ax.get_xlim()[0] <= x <= ax.get_xlim()[1] for ax in fig.axes for x, _ in _truth_marks(ax))`.

### 8. (nit) Page narration and a pooled companion

`targeted-heading` "The cell fits the rule with the g-formula and with LTMLE, and then estimates how
many offers it makes." narrates the cell; drop it or start "Below, ...". The overlap companion
prints pooled quantiles while the figure splits patients by the offer they got; printing the
quantiles per group (offered, not offered) would pair the companion with what the figure compares.

### 9. (nit) Small code and docs details

- `recovery.py` `_offer`: `hasattr(offer, "density_kind")` also catches `Static` and `Rule`
  intervention objects (`interventions/base.py:105`) and calls them "a stochastic policy node".
  Test `isinstance(offer, Stochastic)` or word the message "an intervention object".
- `test_datasets_recovery.py`: the mutation control covers the score only; the offer count shares
  the loop, so a count-only mutation (drop `a3` from `offers +=`) is caught only by the Monte Carlo
  test. Acceptable; a one-line control would close it.
- `docs/api/datasets.md`: "a known rule of the symptom record" -> "a known rule of living alone and
  the symptom flags".
- `_check_compare` pins "G08" and "outcome" in the LTMLE reason; the reading also claims the
  treatment differs. Add `"treatment" in gain.support.reason`.
- Commit the re-executed notebook (timestamps only) before the PR.

## Checks with no finding

- Callback: every narrated decimal is pinned by `check()`/`check_refits()` or printed; the static
  narration and section-scope tests pass; `NARRATION_SOURCES` (`interpret`: 0.55, 0.82 from
  `targeted`) and `UNPRINTED_DECIMALS` are complete and not stale. Sweep counts are built into
  phrases in `_check_prose_phrases`, and the first sweep row is tied to the page's fits to 1e-9.
- `REFIT_CELLS = ("refute",)`: later cells bind `fit`, `low`, `high`, `check_run` is not reused;
  `test_the_derived_refit_cells_are_the_reviewed_ones` passes. `check_refits` reads the g-formula
  `result`.
- Page rules: main path 2,571 of 2,600; one level-two "Go deeper" after `interpret`; both figures
  have printed companions (forest: the four gains table; overlap: quantiles of the plotted
  chances); `assessment-reading` and `blip-overlap-reading` name the fitted model and what it
  cannot see; the unsourced "few percent" threshold is gone.
- Sweep claims in every dropdown and reading match the new `sweep.log`/`sweep.csv`.
- Numpydoc of `recovery_score_truth` and `recovery_offer_count`: `name : type`, Raises, See Also
  with descriptions, runnable Examples.
- TMLE-first: LTMLE appears in At a glance, the comparison, the targeted plan and its cost, and
  the interpret cell, and `sequential-offers` is linked as the LTMLE page. Adequate for this page.
