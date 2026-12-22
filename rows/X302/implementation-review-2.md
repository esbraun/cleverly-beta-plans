# Implementation review 2: the split of audit batch B

2026-12-22, fresh-context review of the seven rows moved off X151's branch onto main (X214, X215,
X225, X227, X233, X284, X305), before cleverly-tmle PR #1252. No blocker, 1 major, 2 minor, nits.
All fixed in `9fca8f75a`.

| # | row | finding | fix |
| --- | --- | --- | --- |
| S1 (major) | X284 | `cv-tmle.md` attributed the floor reading to the wrong study | names the right study |
| S2 (minor) | X227 | near ties of arm counts still read alike in main's `_arm_leverage.py` | uses `distinct_texts` |
| S3 (minor) | X284 | a stale sentence in `few-cluster-floor-tmle.md` | corrected |

CI then found one failure, fixed in `62de0d9b4`: X233's structural refusal must list only
attributes in `alternative`, so its advice moved to the reason.
