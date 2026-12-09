# X157 findings review 1 (2026-12-07)

Independent reviewer: a fresh agent on the review model at medium effort, asked to refute each
finding at cleverly-tmle `4e57880a` (repros rerun below 100k rows; F6 and F7 checked against the
records and a direct `predict()` call).

| finding | verdict | severity | note |
| --- | --- | --- | --- |
| F1 | confirmed | major | `_identify_point` is at `study.py:6547`; plot crash at `plotting/_core.py:364-366` |
| F2 | confirmed | major, not blocker | the documented point input is a positional array; the DataFrame is undocumented but accepted and misread (X146-F2/F8 class) |
| F3 | confirmed | **blocker** | no study measures a per-tilt ratio above 4; G33/G34 added to the rows; smoke alarm real (5 MC SE) but context only |
| F4 | confirmed | minor | |
| F5 | confirmed | nit | also `Incremental({True: 2.0})` is named "odds True x2" |
| F6 | confirmed | major | records match; disposition to X137 right; related to X168-F5, not a duplicate |
| F7 | confirmed | major | IPSI 10-fold worker share 1.39 is out of line with its 5- and 20-fold points; refusal offers `n_jobs=1` |
| F8 | confirmed | minor | every point incremental path uses the untruncated mechanism; 1%-treated reads 78.8% |

Missed in passing, now handled: the degenerate-mechanism collapse with no diagnostic (filed as
F9, minor), and the p10 dropout probe's own law recorded covariates after censoring (fixed in
`probes/_longlaw.py`; IPSI with dropout fits, see coverage.md C3).

Corrections were applied to the finding files. F3 went to the coordinator as a blocker.
