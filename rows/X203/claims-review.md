Verdict — merge after fixes
0 blockers, 0 majors, 3 minors, 0 nits

## Verified, no finding

Static statistical and documentation review of 6a08da3dad96...981e89f256c against X203 and the draft PR body. No test or docs-impact command run in this review. The coordinator retains the executable checks with the final body.

- The first included positive competitor partitions the independent prior. Proposal mass times acceptance cancels the envelope exactly, leaving the prior times the winner share divided by B. For a nonempty set the ratio is at least the reciprocal of its size. The geometric tail and expectation follow under independent trials. The empty group and one-competitor cutoff agree. No external inference result, new nuisance claim or study is required.
- The independent Decimal enumeration, integrated trial, boundary and mutation checks address winner weighting, suffix selection and index mapping. Scaled sums, matching CDFs, half-open positions, collapsed-interval refusal, retry isolation and the 53-bit seed agree with the tests. This is an exact probability argument under the declared random law, subject to ordinary numerical representability.
- The original tables each needed 8 × 200 × 2^23 bytes, or 12.5 GiB. The six prediction terms, dimensions, exclusions, strict budget comparison and ordering before replay fitting agree with the code. The 24-cause, live-array, repeated-grid and budget cases exercise those claims. Expected work combines linear scans with sorting and at most d trials in expectation per positive support of size d.
- The anchor still needs preparation. A successful 3 by 3 surface containing one anchor has eight estimator refits. The links and the continuous survival reference match the seed, preflight and budget paths. The docs map covers both areas. Read the waived exact-times guide in full. Its stress-test call and fit-storage guidance remain accurate. The linked example, API listing and competing-events guide need no change. No map, support, learner, exemption or threshold changes.

## Findings

1. Minor — docs/technical-reference/validation-methods.md:3292. For a fixed number of causes and many events of one type, counts and the indices from flatnonzero in _tied_sets (lines 588–592) grow with the winner group, even beyond the rectangular arrays. Say O(J) per-unit proposal scratch plus O(n) scan vectors, already included in the prediction.
2. Minor — docs/technical-reference/validation-methods.md:3295 and docs/user-guide/sensitivity.md:703. A fit with n_bootstrap positive drops the bootstrap via survival/engine.py:1344–1352. Replace “full estimator refit” and “whole analysis” with an estimate refit that skips the bootstrap. Qualify successful replay where counting refits, since a failed preflight skips them. In the guide specify that only the latent censoring time is held fixed for unchanged treatment. A shifted event can change recorded censoring status even then.
3. Minor — docs/technical-reference/validation-methods.md:3354–3355. The closing cost summary still says J + 1 Cox fits unconditionally, contradicting the new paragraph for uncensored or administrative-only data. Say J plus one only for censoring before the last observed time, or remove the duplicate cost sentence.

| Finding | Decision | Change at c146f11ffe7 |
| --- | --- | --- |
| 1 | Adopted | Distinguish scan vectors from proposal scratch. |
| 2 | Adopted | State the preflight condition, omitted bootstrap and latent censoring distinction. |
| 3 | Adopted | Correct the censoring model count. |
