# Reader review record: cross-fitting.ipynb

The rewrite is on cleverly-tmle branch `claude/project-thread-ejbx32`. The baseline review of the
old page is `reviews/x88/baseline/cross-fitting.md`. Each persona round used a fresh reviewer that
read only the rendered page (`scripts/render_for_reader_review.py`) and the packet, which held the
card, the tells table, and the quiz with this page's Q7. Each accuracy round read the code, the
technical reference, the stored outputs, and the probe logs.

| round | persona: blocking / tell / minor | accuracy | main-path words |
| --- | --- | --- | --- |
| 1 (e8e9559) | 25 / 15 / 19 | REVISE: 2 false main-path sentences (team-count rule below 10 teams; the robustness value read as "both strengths that large"), 14 smaller | 1,993 |
| 2 (07f6115) | 1 / 0 / 11 | REVISE: ruff lint, the shuffled-offer and negative-control checks merged, in-sample ESS unread, 5 smaller | 1,994 |
| 3 (a009f60) | 1 / 2 / 10 | REVISE: the surface-reading clause, the nu^2 label, key rows | 1,995 |
| 4 (fd6c20f) | 0 / 0 / 9: PASS | APPROVE, 2 optional nits (both taken) | 2,000 |

Round 1's persona flags drove the main changes: the headline answer now says it stands for the
score data, which record no teams, and that a network with shared teams declares the team column
on the same fit. The identification assumptions, the weights, and the q_bounds range get plain
readings. The refutation checks, which give no verdict for boosted fits, moved under "Go deeper".
Accuracy round 1 also found that the base page's team-count rule was wrong: from 3 to 9 teams the
fit shows a t interval marked experimental, and only below 3 a point estimate alone.

After three rounds without a pass, the thread asked Eric (decision card) whether to run a fourth;
round 4 ran on the recommended option and passed. Fits, seeds, and draws are unchanged throughout,
as each accuracy round checked against the stored outputs.

Follow-ups outside this change: the merged point-treatment page reads the robustness value as
"both strengths that large" (accuracy-1 finding 2); the coordinator has a fix in flight.

Remaining persona-4 minor flags not taken, with reasons:

- `protocol="fingerprint"` unexplained: the summary prints the description's ID, which
  protocol-heading explains.
- "These score data record no teams" recurs: each instance sits where a reader decides which
  interval to report (At a glance, estimate-reading, team section, conclusion).
- The q_bounds sentence is abstract, and the in-sample ESS sentence reads at first like a
  contradiction: both are accurate, and the page is at the 2,000-word limit.
- The repeated-bounds output's bias-adjusted bounds have no reading: they are at the default
  strengths of 0.03, which the reading names as defaults kept only to get the robustness value.
