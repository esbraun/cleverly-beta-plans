# Batch F progress

## Current state

- Rows X191, X195, X262, X263, X265, X283, X291 and X304 are implemented on cleverly-tmle
  `claude/project-thread-gm5ola`, one commit per row, from main `4b1b2f40`. Head at the review:
  `d69d29c4`.
- Plan: [plan.md](plan.md), rev 3, reviewed three times.
- Four implementation reviews; the last ([review 4](implementation-review-4.md)) found nothing on
  `bb847087`.
- PR #1245 of cleverly-tmle is open from [pr-body.md](pr-body.md). Next: green CI, a merge commit,
  and one plans PR that closes the eight rows.
- No study is affected. The comparison with the base commit is in the PR body.
- The suite `test_refute_sampled.py`, `test_refuter_draw_replay.py`, `test_structural_*` and
  `test_continuous_survival_refute.py` hit a 15-minute limit in the cloud session near its end with no
  failure. CI runs it whole.
