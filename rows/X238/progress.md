# X238 progress

## Current state

- **State:** implementation. The library change (plan section 3) and its tests (section 4) are pushed.
  The study module, the docs and the implementation review are open.
- **Branches:** cleverly-tmle `claude/project-thread-kjbr9u`, from main 4940e26b.
- **Open PRs:** none in cleverly-tmle. None may open until the coordinator says the 0.2.12 release PR
  is in.
- **Running jobs:** none.
- **Open decisions:** none. Eric decided the label question on 2026-12-22: "Keep supported, state the
  limit". The size gate of plan section 3, "Switching the label rule", is not built.
- **Next step:** the study module, its design test and the design review (plan section 5), the docs
  (section 7), and the implementation review (`guide/step-prompts.md` section 5).

## Choices made while implementing

- `sampled_clusters` is a small record, the count with the group it counts, because the note words
  the group. A derived estimate has no count when any input's count is unknown.
- Stochastic and policy regimens on categorical nodes print the condition without a number.
- The score assessment adds the condition after its reference is restamped, and only where an interval
  is shown. The plan had an argument of `_score_support`.
- Summaries of numbered rows print the note in place of the condition text.
- The condition also joins exposure-ranking p-value claims, targeting curves and curve plots.
- `RARE_CLUSTER_READING` in `_summary/vocabulary.py` quotes 87%, a placeholder from pilot 2. After the
  study it is the lowest coverage over `ate` and `ey1` in the rare cells, and a test reads it from
  the artifact.

## Notes for the implementer

- Do not run a plain `git fetch origin` in a cloud clone: it stalls on every branch. Use
  `git fetch --no-tags origin main`.
- The site pilots run at 65 to 90 fits a second on 4 cores with one thread per process.
