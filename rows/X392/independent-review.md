# X392 independent review of the build

**Verdict: cleared for the study.** 0 blockers, 0 majors, 2 minors. No change to the library, tests or study is asked, so the study can run on the commit reviewed.

Read: cleverly-tmle `codex/x392` at `42b7b1aaa3fc46f9cb296ea175bdef5a6d8214f5` against `828d34e3`, with the [plan](plan.md) and the [build report](build-report.md). It merges with today's main (`83bee4ba`) without conflict. Scripts and outputs are in [independent-review/](independent-review).

## Checked, no finding

| what | how | result |
| --- | --- | --- |
| The rule | `bb.py`, `bb2.py`: base, build, and base with my own version of the rule, on the same draws. Mine finds each row's probability by its score, so it knows nothing of slices | About 30 kinds of fit, 12 draws each. Estimate, SE and limits agree within 3e-15 SE. With the score shifted by 100, 10,000 and 30,000 the projection agrees within 8e-12, 8e-8 and 5e-7, which is rounding of a nearly collinear basis. No status differs |
| Routes | The same scripts | Both routes, few events, varying probabilities, weights with zeros, clusters, strata with weights, five folds with pooled and fold targeting, folds with weights and clusters, repeats, bootstrap, JK1, swapped pair, three arms, nearly collinear modifiers |
| Points and labels | The same scripts | Equal to the base on every fit |
| Outside the change | Weights with a sample-law declaration | Equal to the base to the last bit. I did not repeat the builder's other excluded routes |
| New refusal | Shifts of the score by 100 to 1e8, and modifiers 1e-6 apart | It never fired. Every fit that fails also fails on the base with the same message |
| The tests | 11 changes of my own to the code (`mut.py`) | 10 are caught. The eleventh removes the sample-law check from the gate. No fit changes, because the mechanism in use is checked as well |
| The additions to the shared test file | Read | Four new test functions for the replacement run (five cases). No existing test, limit or list is changed |
| Memory, `ctmle.py` | Read | The reserve covers the new arrays. The collaborative estimator only passes the argument on |
| Static tier | Run in a full checkout | 12,353 passed. The builder's 16 failures came from its checkout |
| Documentation build with `-W` | Run | Succeeded |
| Nearest tests | New file 75 passed. Eight files on score assessment, projections, ledgers, provenance and this study | 1,234 passed, 1 failed: `test_the_magnitude_bounds_are_the_pilots`, by the last digit of .2769. It fails the same way on the base here, with pandas 3.0.5, and main's CI is green |

## The study

The declaration is the one cleared with the plan: 63 keys, 8,000 draws, the same seeds, gates and floors. The baseline check passes here (manifest `7254b9ab`, all inherited files). The code refuses a wrong commit, an unclean tree, other library versions, a missing or extra key, and rows from another run.

Largest key (`equal10`, 39 clusters), 150 draws: .18 CPU seconds per draw, no lost fit, .31 GB in use. That gives .41 CPU-hours for the key, and its rows take about .12 GB more. The plan's 27 CPU-hours hold, and 3 GB per worker is ample.

The gates test the floors, not the formula: today's wrong matrix passes them too. The formula rests on the exact derivative test, which fails without the repair.

## Minors, for the registration

1. `conditional-effects.md`, `evidence.md` and the study's page say that we expect coverage to fall by .5 to 1 point. Replace that with the result.
2. The text on lost intervals stands word for word in `conditional-effects.md` and `evidence.md`. Keep it in the first and link from the second.

## Not checked

`test_method_evidence.py` for this study and the grid was stopped by its time limit after about 97%, with no failure to that point. The full suite was not run. CI runs both before the merge. I did not run a whole key or the combining step.
