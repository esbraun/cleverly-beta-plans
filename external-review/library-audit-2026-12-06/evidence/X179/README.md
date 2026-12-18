# X179 evidence kept after the row closed

Row X179 (nuisance validation tools: `learners()` / `LearnerAssessment`, inverse-weight calibration, censored PIT and risk calibration, the density checks) closed on 2026-12-17. These files outlive it because findings X179-F1 to F7, and X142's evidence and part 1 plan, cite them.

- `coverage.md`: the plan's section 2 and 3 checklist with a verdict per item.
- `promises.md`: the promises the audit checked (P1-P26).
- `probes/`: the probes the coverage file and the findings name.
- `results/`: probe outputs (p05 and p08 at 100k x 100 feed X142).
- `scale/`: the R0/R1 scale brief, cell specs and records. `a/` is R1-default, which timed out at 5 h. `b/` holds R1-glm, R0-glm and R1-history. `local/` is the R0 LTMLE history cell.
- `fixes/F1/`: the F1 fix plan (rev 3) and the PR body (cleverly-tmle #1169).

Fixes:

- F1: #1169.
- F2, F6 and the learner half of F3: #1157.
- F3's censored PIT half: X131 Part C, #1173.
- F4 and F7: X142 part 1, #1184. Eric accepted F7's remaining redraw time as a stated, bounded cost.
- F5: fixed on main by `with_article`.

The row's progress and scope are in git history from before the close.
