# X351 progress

## Current state

- State: the findings of both reviews and of the repeat are fixed at cleverly-tmle `d8f23eef187a`. The independent review's patch went in unchanged as `6fde924b`.
- Base: X333's `b1423a920444` (cleverly-tmle PR 1344), which holds main and lands first. Review `git diff b1423a920444 d8f23eef187a`.
- Branches: `claude/project-thread-w2yxc7` in both repos.
- Open PRs: none in cleverly-tmle. The body is drafted in [pr-body.md](pr-body.md).
- Running jobs: an A/B replay of the committed studies, 2 replicates each, base against `6fde924b`, with a counter on the new code. At `fc63822e`, before the patch, 240 of 241 studies were equal bit for bit, none reached the new code, and `deep-ltmle-stack` did not run because PyTorch is not installed.
- Open decisions: none.
- Next step: the short repeat of the independent review, then merge main after 1344, then the PR.

## Where the code differs from the plan

- `joint_rule_ratio(score, contributions, stop, stopping)` takes no Gram matrix. Its caller passes both arrays in a basis that is already whitened.
- The warning of an alternation that did not settle reads `converged` or `failure is None`, not `converged` alone. At the default
  `tol` of 1e-10 the rounding of a one-step solve can leave the last shift at a few times 1e-10, and 1 of 24 settled fits warned.
- `converged` of a fold fit under a free-basis walk is that every fold met its own test. The pooled relative score of the raw columns would read the coding again.
- The failure label of a walk that did not solve reads the whitened length of the coefficient, in the bounded and ruled solvers as in the one-step one.
- A row of tiny weight that carries a direction alone: the limit is higher than section 2 says. At a coding that also shifts the lone feature
  36 of 40 fits were solved at 1e-5 of the mean weight and 4 of 40 at 1e-6, against 40 and 40 at the plain coding. The docs state this limit. A pairwise sum and `math.fsum` gave the same results.
- A shift of the modifier by 1,000 SDs without an intercept in the same units is refused as collinear before the walk, so the tests shift the design by an invertible matrix.
- X333's follow-up test (an empty fold under `one_step`, equal headline at four codings) is only partly possible. X333 has not built its
  R1, so at 0/1 the fold's own report still raises. The test here uses two codings at which that report completes, and compares with the default solver. The rest goes with R1.

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-28: claimed, ranked S2, plan rev 1 with its trial runs in `evidence/`.
- 2026-12-28: review and repeat review; rev 2 and rev 3. `evidence/tol.py` checks the fix of the blocker.
- 2026-12-28: independent challenge checked; tried fixes and scripts in `evidence-review/`.
- 2026-12-28: independent challenge checked (3 majors, 6 minors); rev 4, with `evidence/tiny_weight.py` and `evidence/weighted_gram.py`.
- 2026-12-28: rev 5 after the checked repeat.
- 2026-12-28: claimed for implementation.
- 2026-12-28: built at `52d55c52100a`: the solvers, the longitudinal nodes, the hazard rule, the warning, two test modules and the docs. 3,200 existing tests that touch the change and the static tier pass.
- 2026-12-28: independent review of the finished change checked; `evidence-review/repair.patch` closes findings 1 to 3.
- 2026-12-28: [implementation review](implementation-review.md) (2 majors, both in tests) and its repeat (1 major, in a recorded diagnostic) answered at `d8f23eef187a`.
