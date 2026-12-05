# X136 Covariate-matrix copies, memory preflight and saved size on point-treatment routes

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [infrastructure.md](../../external-review/scaling-review-2026-12-03/infrastructure.md) 2, 3, 9, 10, 11, 12, 13; [point.md](../../external-review/scaling-review-2026-12-03/point.md) C1, C6, C9, C10; [diagnostics.md](../../external-review/scaling-review-2026-12-03/diagnostics.md) C8. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- Point TMLE holds about 3.1 copies of X plus the user's frame (about 16 GB at 1e6 x 500 with no-op learners; 5.5-6.8 copies with the library GLM): `check_covariates` copies even when nothing is dropped, `_encode_covariates` copies twice, the observed `[A, W]` design is a persistent hstack (`estimators/_nuisance.py:3106`), and each fold gathers `design[rows]`.
- No byte preflight on point estimators: an oversize fit dies mid-run.
- Mediation holds about twice point TMLE's copies and predicts every row in every fold (`_mediation_nuisance.py:214-290`).
- Exposure ranking keeps a full data and fit per candidate at the default `keep_fits=True` (about 2 X per candidate).
- `n_jobs > 1` memmaps designs to `/dev/shm` (2 X) and adds about one training copy per worker, with no wall-time gain for cheap learners.
- `provenance.fingerprint_array` makes an X-sized `.tobytes()` copy twice per fit and per checkpoint; hashing a `memoryview` gives the same digest with no copy.
- `result.save()` writes X twice (`result.data` and the study's `_source` frame): about 8.2 GB file, 17 GB load peak at 1e6 x 500.
- `CausalData.to_frame` per tuned-policy fit (about 2 X transient).

## Candidate fixes (to assess)

- Return the matrix when `keep.all()`, blocked finiteness check, one preallocated buffer at construction; C-ordered covariates.
- One `[A | W]` backing array with the mechanism design as a view; build fold training rows directly from blocks (the `RowDesign` idea for the observed design).
- `max_memory_bytes=` and a preflight refusal on point estimators, sharing `utils.memory`.
- Mediation: held-out prediction where other views are unused; release per fold.
- Exposure ranking: release candidate data by default (keep summaries), share one covariate matrix.
- Thread backend or shared memmap plus fold indices for `n_jobs`.
- Digest via `memoryview` (byte-identical, so cache keys and provenance are unchanged).
- Protocol-5 out-of-band buffers; decide whether a saved result keeps the study's source frame (changes saved contents: Eric's call).

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).
