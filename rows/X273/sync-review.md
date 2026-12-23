Verdict — Merge after required checks. No fixes requested.

Blockers 0, majors 0, minors 0, nits 0.

Reviewed X273 sync `24f843ac2b4d3596ae68d35d6af5a7300ba94b4d` against both parents, X273 `ed802e1ff0e7ce5dea81fea7d621bfe78ae95669` and main `8777b6397e22e3f2413f61c51c3ed5bbd32ccd17`. Scope covers conflict resolution and interactions with X221, X187 and X219 under the X273 plan and guide/step-prompts sections 0, 5 and 10.

## Verified, no finding

- X221. The combined diff resolves the field declaration and documentation in `src/cleverly/_support.py` together. `SupportRow` keeps main's `measured_bands` position and empty default. The appended `derivative_target` defaults to None. Registry replacement preserves the C10 keyword. Exact joint sets can still use records before target qualification in `band_support`. C10 has no such sets, and a band cannot restore a rejected C10 comparison.
- X187. The derivative resolver uses the merged `TMLE._reference_arm` after key lookup. For labels (-1, 0), explicit 0 selects the second arm and cannot qualify the reversed ATE. Default selects the first. With three arms, only the second versus first alias qualifies, even for labels containing “vs”. The native identity test covers relabeling, cache reuse and alternate references.
- X219. T54 keeps its ordinary TMLE engine, in-sample means and stacked ATE-only interval restriction. A mixed ratio request cannot enter the derivative-only family projection. The leverage completion path requires a derivative row. The C10 mixed report still checks each estimate and retains the sparse-arm gate.
- The merged reading guide distinguishes C10 from the longitudinal changes. Main's edits to the three changed waiver pages concern longitudinal targets and restricted adjustment. The seven waiver reasons remain applicable. No new exemption, threshold, learner-selection change or study claim came from the resolution.

## Checks and limits

`python -m tests.docs_impact --worktree --body-file ../efa-orch-dec22p/rows/X273/pr-body.md` passed with exit 0. Static sync review only. No tests, mutations, studies, lint or type checks were run locally for this review. Earlier branch checks do not establish a pass on the merged SHA.

## Findings

None.
