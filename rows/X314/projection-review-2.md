Merge after fixes. P1 is resolved. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 predictive repeat review

Reviewed only the test changes in library `0dafdaecabe..fc4b3f216c0` against the [previous review and remediation](projection-review.md) and [sizing rev 2](sizing.md#gate-inventory). This was a static review without tests, studies or extension data. Passing runtime checks and complete-record verification remain prerequisites to using fresh D for sizing.

## Verified, no finding

- **P1 resolved.** The CLI test at `tests/unit/test_drtmle_sparse_predictive.py:474-551` hashes the exact indented bytes including CRLF. A mismatched pin must exit before search or output. The search stub checks the complete selected inputs, distinguishing fresh D and W from the 400 and 6,800 blocks. The test reads back both digests, all eight diagnostic flags and the fresh seeds, then checks that a prior file survives a second valid call. These checks exercise `drtmle_sparse_support_predictive.py:582-659` through the entry point.
- **New design equivalence test.** At `tests/unit/test_drtmle_sparse_primary.py:142-201` the paired fixture reconstructs the 8,000 observations independently and checks both actual fit inputs. Draw 20 skips the bypass. Both settings use the same table law, truths and unmodified table predictions in `drtmle_sparse_support_laws.py:49-84,122-186`. The test checks ten folds, the fold seed, foldwise univariate reduction and both guards, then compares actual assignments, propensities, both estimates, level SEs and delivered intervals. The common seeds are confined to the fixture.
- **New reporting equivalence test.** The two target cases at `tests/unit/test_drtmle_sparse_primary.py:204-244` pass synthetic reports through `primary_rows` and compare `evidence/performance.py:171-228` with `drtmle_sparse_support_metrics.py:153-285`. Inclusive endpoint hits and two directional misses give 30/32 coverage. Reconstructing symmetric Wald limits would give 32/32. The nonzero mean error and skewed SEs distinguish the original bias and mean SE/SD from competing summaries. EY1 also distinguishes the logit calculation. Both bootstrap paths pair estimates and SEs over the same 32 rows with the same seed, 10,000 resamples and 99% percentile limits.
- Only the two unit files changed. No threshold, exemption, registration, study stream or implementation changed.

## Findings

None.
