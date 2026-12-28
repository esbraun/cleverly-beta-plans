# X360 independent review

| # | severity | finding | in the patch |
|---|---|---|---|
| 1 | minor | A regimen that holds both a stochastic and a modified policy gets R-G6 from the class and R-G3 from the study route. | yes |
| 2 | minor | A fit with `msm=` calls the user's design function before R-G4, so a wrong design must be corrected before the user learns that `msm=` is refused. No test covers this step. | yes |
| 3 | minor | The release note says that every known policy ended in `KeyError`. A known policy that puts all probability on one treatment fitted before and is refused now. | no, text below |
| 4 | minor | A fitted policy with `msm=` or `repeats=2` gets the advice of `LTMLE`, and following it leads to a second refusal (R-G6). | no, accept |
| 5 | minor | The docs check does not read the four waivers while they stand inside a code fence. | no, see below |

There is no blocker and no major finding. The reviewed commit is 74f09c2fd79c against main 7780ae27300.

## The shared check in `longitudinal/estimator.py`

The departure from the plan is sound. Without it, a direct call would run the user's fitting function before the refusal, and the new test for this fails when the switch is removed.

Only `RieszLTMLE` turns the switch off. For every other estimator the order of the checks is the same as before. The two edits outside the switch, an earlier read of the tuned caps and a flag in place of the plans, do not change a result.

I ran `LTMLE`, `SDR` and `ParametricGFormula` on main and on this commit with a fitted policy, a population cap, a fold-average cap and two regimens. Each ran plain, with `msm=`, with a bootstrap, with two repeats and with one fold. All 60 outcomes agree exactly: estimates, influence curves, error texts, and the number of calls of the fitting function. I did not run survival or blip fits on both versions. They use the same unchanged branch.

## `fit_regimen_riesz` called alone

The check is right. The only caller in the package is `RieszLTMLE` itself, which has already checked the regimen, so no valid caller breaks. The registered study `riesz_regimen` uses static regimens and a fixed rule, and its design tests pass.

## Refusals

I tried 38 regimen and setting combinations, two of them supported, with both representers, for the fit and for the planned fit count. No refused case fitted a learner, and none crashed.

- `msm=` gives R-G4, a learned regimen R-G7, a tilt with declared probabilities R-X1, and a modified, tuned or fitted policy R-G6.
- A known policy at the first, the last or both visits gives R-G3, also beside a static regimen in the same call.
- A tilt with an estimated treatment model keeps the message of `LTMLE`, which the plan allows.
- A static value or a rule at a continuous or mixed visit was already refused by `LTMLE` before any learner. No further refusal is needed there.
- A modified policy on a continuous outcome without `q_bounds` first gets the refusal about `q_bounds`, as before.

Static regimens, a fixed rule, clusters, sampling weights and two repeats give the same estimates and influence curves on both versions, to the last bit. The study route gives the same answer for every regimen tried.

## The findings

**1. Order of R-G3 and R-G6.** The plan asked for R-G6 first because `declares_policy` might also hold for a modified policy. It does not: it reads `Stochastic` nodes only. The catalog of the study route reads R-G3 first. The patch uses that order and adds a test.

**2. The design function.** The code evaluates the working model to keep the design errors of `LTMLE`. These errors do not help a user whose model is refused in any case. Removing the step leaves all tests green. The patch removes it, and the `msm=` test now fails if the design function runs.

**3. Release note.** A known policy that assigns one treatment with probability 1 gave the same numbers as the static regimen. The refusal is right, because the study route refuses it too. I suggest this sentence: "Known, modified and fitted policies, and an odds tilt with declared treatment probabilities, ended in `KeyError`, except a known policy that assigns one treatment with probability 1. That policy fitted before and is now refused; declare the static regimen or the rule instead."

**4. Advice in inherited refusals.** The documentation says that the checks of `LTMLE` run first. A special case would add code for a rare combination.

**5. Waivers.** With the fence, the docs check fails on four pages. Without the fence, it passes. Put the lines in the pull request body as plain lines.

The four waivers are true. The capabilities page describes the study route only and links to the refusal records. The other three pages do not mention the Riesz estimator, and the behavior they describe is unchanged.

## Tests

Each new refusal has a test that fails when its line is removed. The same holds for the check in `fit_regimen_riesz` and for the switch in the shared code. The step of finding 2 was the only one that no test noticed.

On the reviewed commit, 1,625 related tests passed and one failed as expected by its marker. With the patch, 419 tests of the affected modules passed. Ruff and mypy pass on both. I did not run the full suite or build the documentation site.

## Recommendation

Merge after applying the patch, correcting the release note and moving the waivers out of the code fence.
