# Batch L • independent review of the finished change • 2026-12-28

Rows X226, X236, X241, X242, X260 and X261. Read at cleverly-tmle `46a42108` (`codex/batch-l`),
one commit `1a3bc52e` on main `f8088a90`, against [the plan](../batch-l-plan.md).

**No blocker, two majors, five minors.** Every generated number is right. Both majors are text that
lost its meaning when a neighbouring paragraph went. [batch-l-fixes.patch](batch-l-fixes.patch)
fixes both majors and three minors. Apply it to `46a42108` before the PR opens.

## Scope

The commit changes no file under `src/`, `tests/canonical/` or `tests/diagnostics/`. No estimate,
interval, support label, threshold or verdict changes. In `tests/studies/` it changes docstrings,
comments, cell labels and the page generator. X242 needs no change, as the plan says.

## Findings

| # | severity | finding | in the patch |
| --- | --- | --- | --- |
| 1 | major | `stratified-dr-tmle.md` no longer says why the paired comparison in stratum 2 is underpowered, or in which direction. Its last paragraph also now credits `X8-drtmle-small-stratum` with "these readings", which are the bias readings that `X8-drtmle-one-sided-bias` owns | yes |
| 2 | major | `multi-arm-dr-tmle.md` says "these three cells" after a list of four failures. It and `selector-based-multi-arm-c-tmle.md` say "that comparison" and "the endpoint move" about a paragraph that is gone. A reader cannot tell what was re-read or what moved | yes |
| 3 | minor | Four pages say "with a correct treatment model" for the cells where the outcome model is wrong. It reads as if the pooled fit fails when both models are right. The patch says "only the treatment model correct" | yes |
| 4 | minor | `dr-tmle-one-inconsistent-nuisance.md` says the growth interval compares signed biases. The biases fall from -0.65 to -1.16 while the interval is 0.38 to 0.66, because the study signs growth in the predicted direction | yes |
| 5 | minor | `canonical-dr-tmle.md` no longer says that the failing coverage check at n = 1,500 passes at 3,000 and 6,000, so the failure looks general | yes |
| 6 | minor | The generator fixes which limit it quotes for a failed check. `_case_control` always gives the upper SE-ratio limit, for example. That is right today, but a later failure on coverage would get the wrong reason | no |
| 7 | minor | For 11 of the 15 studies the new test compares the page with the generator, plus the pass counts. A generator that read the wrong cell would pass. `keyed_figures.py` made that check once, for this review | no |

Findings 6 and 7 can wait for the next change to `document.py`.

## The three removed explanations

| explanation | does a reader need it? |
| --- | --- |
| notes on earlier runs | No. Git holds the history. The text that pointed at those notes had to change (finding 2) |
| the reason for the near-misses on the multi-arm page | Partly. The old reason, that each miss is smaller than its last printed digit, was false: the gaps are 0.0019, 0.0012 and 0.0035. The useful part is that small budgets left three intervals just across a limit, and fresh draws put all three inside. The patch says so and names the three |
| R's variance has no arm leverage factor | Yes. Without it, a reader may take "underpowered" as a sign that the package's interval is too narrow. It is the wider of the two (SE ratio 1.0166 against 0.9727). The roadmap entry of `X8-drtmle-small-stratum` gives the same reason |

## Checks

| check | result |
| --- | --- |
| pass counts of all 15 studies, recounted from the CSVs (`recount.py`) | all match |
| every decimal in the 15 result blocks | each is a CSV value, a declared margin or a gap that I recomputed |
| the quoted figures of ten studies, looked up by explicit key (`keyed_figures.py`) | all match. I compared the other five by eye with their CSV rows |
| coverage of every cell that has rows at its verdict budget, recomputed from the committed rows (`recompute_from_rows.py`) | equal in all 15 studies. SE ratios agree too, except in primary tables that hold ratio estimands, which use the log scale and which this script does not transform |
| the nine commits that the pages, comments and plan cite | all exist |
| `test_method_evidence.py` for the 15 studies, all rows present | 1,019 passed, 204 skipped as not applicable |
| the new tests on the old pages | all 21 cases fail. 20 fail because the old pages have no generated block |
| the new tests with seven stale readings put inside the new blocks | all seven are caught (9 failures) |

With the patch applied:

| check | result |
| --- | --- |
| second render of the 15 pages | no change |
| the 21 new test cases | pass |
| `test_method_evidence.py` for the studies whose blocks changed | 435 passed, 86 skipped |
| `static` tier, lean checkout | 11,803 passed, 2 failed. The two failures read `continuous-time-longitudinal`, whose rows were absent. Both pass in a full checkout without the patch, which does not touch that study |
| `sphinx-build -W`, ruff check and format | clean |

The patch changes no number that was already printed. No repeat review is needed if it is applied
as it stands.
