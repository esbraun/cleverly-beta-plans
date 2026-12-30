# X366: independent review of the build

2026-12-30. Reviewed: cleverly-tmle `0a4e337e` (PR 1370) against `fcae02df`, with [plan rev 3](plan.md) and the [build report](build-report.md). The reviewer wrote neither the plan nor the code. Scripts: [evidence-build-review/](evidence-build-review/).

**Verdict: merge after the fixes in `cf5ca9e6` are read and CI is green.** 0 blockers, 0 majors, 3 minors. All three are fixed in `cf5ca9e6`. No repair run.

## Findings

| severity | finding | fix |
| --- | --- | --- |
| minor | three parts of the rule had no test that fails without them ([mutate.py](evidence-build-review/mutate.py)): R3 in `retarget` under fold targeting, the name of an arm whose share rounds to 0, and that an outcome-adaptive C-TMLE fit stays allowed when a selection fold has no weight | four test cases, or checks in existing ones |
| minor | `ctmle.py`, R4: "a declared split is shared by every repeat" is a branch that no fit reaches, since `selection_split=` with `repeats=` is refused | removed |
| minor | the PR body said that such a fit could report a number that rests on nothing (it was `nan`), that the fold report leaves only the fold out (it is omitted), and that no interval changes (plan section 1 names two finite results that do) | rewritten |

## The two open questions of the build

1. **Missing outcomes.** Section 2a's sentence is true for fold targeting only. With pooled targeting and `cv_evaluation=True`, a fold with weight but no observed outcome keeps its plug-in: the targeted predictions exist on all of its rows, and an ATT reads arm shares, not outcomes. So weight is the right criterion, and the build is right to let the fit run. [missing.py](evidence-build-review/missing.py) gives finite and equal results on both trees, and fold targeting refuses the design with its older `CapabilityError`. No code change.
2. **A count on the summary of a contrast.** Not needed. The plan asks that the derived bootstrap passes the count on, which it does; the contrast carries `n_failed` and the reason with the number, also after save and load. `n_unidentified` is treated the same way.

## Verified, no finding

- **The numbers.** [oracle.py](evidence-build-review/oracle.py) has its own out-of-fold fits, updates and curves. On 12 weighted samples with a weightless fold, ATE, ATT, ATC and PAR and every row of their influence curves agree to 6e-11.
- **Nothing finite is lost or moved.** [control.py](evidence-build-review/control.py): 1,056 configurations on both trees over routes that the plan's controls leave out: four C-TMLE selector strategies and the outcome-adaptive one, three arms, `conditional_form="known_score"`, `estimands="all"`, several targets, ratios, missing outcomes, controlled direct effects and `DRTMLE`. Every number is the same; every fit that is newly refused stopped or gave `nan` before.
- **Bootstrap.** With every refit lost, the estimate and interval equal those of a plain fit; the summaries, frames, plot refusal, support reason and saved file all work ([boot.py](evidence-build-review/boot.py)).
- **Refutations and sweeps** ([sweeps.py](evidence-build-review/sweeps.py)): the same numbers, and a named refusal where a bare `ValueError` stood.
- **Mutations.** The builder's 24 were run again and all are caught. Of 8 new ones, 4 were caught at once, 3 are caught since `cf5ca9e6`, and 1 changed only the dead branch.
- **Shared tests.** One expected wording changed, as the plan says. No threshold, seed, floor, label or exemption moved. No study is declared or needed.
- **Docs.** The five pages and the docstrings say what the code does, with their conditions.

## Seen beside the change, not part of it

`sensitivity.marginal_bounds()` stops with a bare `ZeroDivisionError` on a fit with many rows of weight 0, on both trees: the early-stopping split inside its default scikit-learn learner can draw only rows of weight 0. It is loud and gives no wrong number.
