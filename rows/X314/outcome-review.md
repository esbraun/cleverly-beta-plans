Needs another review before solver acceptance. 0 blockers, 1 major, 1 minor, 0 nits.

## Verified with no finding

Static review of `2239d9229ed..f2b4c9f53e7` against rev 4, [solver scope](solver-scope.md) and [bound analysis](bound-analysis.md). Scope covers the reduction outcome and stopping code, the mechanism interfaces and the four requested unit test files. Mechanism internals and the empirical comparison are separate. No tests or studies ran in this review. The existing hold remains.

- In `src/cleverly/estimators/targeting.py:1876–1916` the solve sees the original options, blocked design and carries. Only production rows under the observation mask enter the score of the returned predictions. The scaled response, fitting form, logistic guard and unnormalised weights agree with iterative and one-step fits. Linear uses its own fitting weights and unrestricted predictions. Invalid sums fail explicitly.
- At 2225–2483 a Benkeser round with both guards uses (10) after (8), even after refitting and updating the mechanism. With Q alone it keeps (8). The default order ends at (8). Without Q no mechanism term enters. The same sum reaches the trace and the adjacent-round comparison. Tolerance precedes stall, the score comparator uses the prior minimum and declared rules retain their scaled ratio. Closing starts from the final Q, counts one single or stacked solve and leaves the outer exit intact. The separate convergence and failure tests are preserved.
- At 2646–2954 and 3074–3120 the missing-outcome loop masks only the outcome term. Each observation component uses delta and arm membership on all assigned rows, including missing outcomes. Treatment enters once. The loop retains its tolerance or cap exit without closing. Composite missing treatment follows the ordinary loop with separate arm responses even at two arms.
- The two interior ascent checks retain their assertions and tolerances. The new two-round test makes stale (8) and current (10) predict opposite exits in both directions. The added composite and randomized missingness checks distinguish recording masks and arm responses. No allowance, threshold, support status, learner choice or exemption changed.

## Findings

**O1 · Major · Independent stopping coverage is incomplete.** `tests/unit/test_reduction_alternation.py:279–347,408–465` checks endpoint sums for the rounds actually returned, then tests exit only on a two-round g-only Benkeser fixture. A stall comparison that omits a changing mechanism term while still writing the correct trace can survive those tests. A two-round witness also cannot distinguish the prior best from the last score. `tests/unit/test_stopping_rule_engines.py:742–743,779–797` replays only reported stalls using the recorded objective, so an incorrectly continued loop need never reach that check. The new matrix uses ordinary iterative and linear fits only.

Extend the round audit to predict the first exit from independently computed endpoint sums and restated scores, including the absolute bar, declared ratio where applicable, prior best and cap. Include a changing mechanism that flips the decision if omitted and a third round separating best from last. Exercise admitted best, step-bounded, one-step and declared-rule outcomes with this endpoint oracle. Keep the closing row outside the replay. This is an acceptance gap under solver scope, with no incorrect numerical decision found in the implementation.

**O2 · Minor · The returned field still promises ascent.** `src/cleverly/fluctuation/iterative.py:434–436` describes `Fluctuation.loglik` as a maximised quasi-log-likelihood that cannot decrease. The same record now carries minus half the weighted residual sum of squares on linear reduction fits and an endpoint value after shrinkage on logistic fits. Document those reduction-specific meanings and restrict any ascent statement to the applicable line search. Leave other solvers unchanged.

## Remediation

| Finding | Fix |
| --- | --- |
| O1 | Library bef4d0acaef and 1bb4914f9b2 replay the first exit and distinguish the mechanism contribution and best previous score over three rounds. Cover best versus last iterates and the alternate rules. |
| O2 | Library d6b7fc739c1 updates the field and technical reference, including the linear objective and limits of the ascent argument. |

Static checks only. No runtime checks under hold.
