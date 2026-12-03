# X139 PR A: implementation review A4 (ed99e875)

Verdict: READY (0 blockers, 0 majors, 2 minor, 2 nits; none blocks the handoff)

Scope: a narrow re-review of ed99e875 against `impl-review-A3.md`. It checks the A3 remediation
and the two GIL changes in `src/cleverly/survival/cox.py`: `_syrk_into` now uses
`info += block.T @ block`, and `_tail_rows` sums transposed rows in place. The review was
read-only. Scratch code is in `/tmp/claude-0/review-a4/`.

## A3 findings

| A3 | status | evidence |
| --- | --- | --- |
| 1 major, mypy shadowing | fixed | loop variable renamed `outcomes` (`_chunked.py:140-153`). `mypy src/cleverly/survival/_chunked.py src/cleverly/survival/cox.py` finds no issues. `ruff check` is clean and `ruff format --check` passes on src, tests and docs |
| 2 minor, stall test blind | fixed | `test_cox_entry.py:195-201` pins the fit within 1e-12 relative of a long-double Newton maximum. A mutation control asserts that the stalled fit is further away than that. The leftover `atol=1e-7` closeness check is redundant but harmless |
| 3 minor, failed-job frames held | fixed | `traceback.clear_frames(error.__traceback__)` at `_chunked.py:132`. It skips the still-running `run` frame itself, because `clear_frames` swallows that `RuntimeError`. Mutation: with `clear_frames` patched to a no-op, the new `test_one_batch_raises_the_earliest_failure_with_its_frames_cleared` fails. Unmutated, it passed 30 of 30 repeats. Later jobs still run after a failure. A3 allowed this ("any one"), and the guard now holds |
| 4 minor, docstring reason | fixed | the `for_blocks` docstring and the `engine.py:1600` comment now give the right reason |
| 5 minor, `batch` untested | fixed | both `for_blocks` tests are parametrized over `batch`, and an error case runs with `batch=count` |
| 6 minor, K5 evidence | fixed | the Cox-only control was run (1.35-1.64x before, 2.03-2.28x after). n_jobs 1 and 4 give bitwise-identical whole fits. K5 now meets its own acceptance (worst 2.53x), so no plan amendment is needed |
| 7 nit, stale `unresolved_step` | fixed | `cox.py:501` |
| 8 nit, doc wording, "10,000 events" | fixed | `continuous-time-survival.md:68`, `test_cox_blocks.py:547` |

## The two performance changes

### `_tail_rows` and `_reverse_running_sums` (`cox.py:189-221`)

- **Bitwise identity.** The new code matches the old axis-0 version byte for byte (`tobytes()`)
  in 144 combinations:
  - n in {0, 1, 2, 7, 100, 1001}, q in {0, 1, 3, 17}, and forced block sizes {1, 2, 3, 7, 64,
    1e6};
  - weights spread over e^±15 and columns scaled over 1e±5;
  - starts drawn up to n+3, plus explicit 0, n and n+5.

  The new code also matches a single-block reference. The default block size gives the same
  result at (300k, 40), (250k, 1) and (50k, 700), against both the old blocked code and a single
  block. The reason is structural:
  - the products are the same elementwise multiplications;
  - NumPy's `add.accumulate` is sequential on a 1-D row, as it is down axis 0, so every
    addition is the same.
- **Carry and picks.** `product[:, -1] += carry` is the old `product[-1] += carry` transposed.
  `carry = product[:, 0].copy()` is the old `running[0]`. `product[:, start - lo].T` is the old
  `running[start - lo]`. All three are correct.
- **Edge cases.**
  - Starts at or past the end are never picked (`start < hi <= n`), so their output stays 0
    (asserted).
  - q = 0 gives (0, m) blocks, an empty row loop and a (k, 0) output.
  - n = 0 skips the loop and returns zeros.
- **In-place cumsum.** `np.cumsum(backward, out=backward)` on the negative-stride view makes no
  temporary. The traced extra peak is 1 KB on a 2e6-element row, and the result matches
  `cumsum(row[::-1])[::-1]` bitwise.
- **Memory.** Peak memory stays at two blocks:
  - first the rows taken and the product;
  - after `del taken`, the product and the fancy-index pick `(q, k)`.

  Measured tracemalloc slope against block size: 2.00 with the test's sparse starts, and 2.06
  with dense starts (one start per row), under the test's 2.2 bound. Mutation of the guard test:
  dropping `del product` gives a slope of 3.00, so `test_the_running_sums_hold_two_blocks` still
  fails under its stated mutation.
- **GIL.** A microbenchmark on this 4-core box (memory-bound and noisy) agrees with the
  direction of the GIL claim. Axis-0 running sums ran at 0.71x on 4 threads, and the per-row
  version at 1.21x.

### `_syrk_into` (`cox.py:240-247`)

- **Callers.** There are two callers (`cox.py:324`, `:328`). They accumulate into local
  `(q, q)` arrays, `info` and `gain`. `info -= gain` subtracts the full matrices, and
  `np.triu(info)` plus its mirror (`:330-331`) then reads only the upper triangle. Nothing reads
  the lower triangle before the mirror. A full symmetric add is equivalent for the upper
  triangle, which is what the old dsyrk updated.
- **Symmetry.** NumPy detects the transposed pair, calls `syrk` and fills the lower triangle.
  The result was exactly symmetric at q = 1, 40 and 700.
- **Thread safety.** The function mutates only per-call locals and allocates a `q x q`
  temporary, which is negligible. `thread_limit()` caps every BLAS pool, including NumPy's
  `scipy_openblas64`, which the old code did not use for this product.
- **Not bitwise.** The upper triangle matches the old dsyrk at q = 40, but differs at q = 1
  (2e-16 relative) and at q = 700 (9e-13 relative). The perf evidence and `progress.md` say so
  ("information moves at rounding level"). This is a rounding-level change, and the fast cox
  tests tolerate it.

## Findings

1. **minor: commit message ed99e875 (body, paragraph 1): "Both are bitwise the same running
   sums" reads as if the information update were bitwise unchanged too, and it is not.**
   - **Problem.** It is true of the tail sums only. As measured above, the new information's
     upper triangle differs from the old dsyrk's at q = 1 and q = 700.
   - **Why it matters.** A later reader deciding which studies a result-determining change can
     move (`CLAUDE.md`, method-benchmarking) could take this commit as result-neutral for the
     information, and so for the Newton path, `converged_` timing and the final coefficients at
     rounding. The evidence file and `progress.md` already state it correctly.
   - **Fix.** Reword the line when the branch is squashed or the PR body is written, for
     example: "The tail sums are bitwise unchanged; the information moves at rounding level
     (≤ 4e-13)." `plan.md:138-139` still names `scipy.linalg.blas.dsyrk`. Update it to "NumPy
     matmul (syrk path), upper triangle mirrored".
2. **minor: `tests/unit/test_cox_blocks.py:643-663`: the two-block guard test cannot see a
   kept `taken`.**
   - **Problem.** The test draws 2,000 starts over 40,000 rows, so the pick temporary
     `product[:, start[picked] - lo]` stays small.
   - **Failure scenario.** Mutation: delete `del taken` at `cox.py:214`. With the test's sparse
     starts the measured slope is 2.05, and the test passes. With dense starts it is 3.06. In
     real fits `start` has one entry per event time, so for a high event fraction the third
     block appears, beyond `_memory.COX_BLOCKS = 2`.
   - **History.** The old version had the same blind spot for its gather-after-`del product`.
     The new comment names only `del product` and a loop-name leak as mutations, so the claim
     is not false, only incomplete.
   - **Fix.** Use dense starts, for example
     `start = np.sort(rng.integers(0, n, size=n))`. The unmutated code measures 2.06 there,
     under the 2.2 bound. Alternatively, add a second dense case and name `del taken` in the
     comment.
3. **nit: `docs/technical-reference/continuous-time-survival.md:70` is 109 characters after
   the rewrap.** The neighbouring prose lines stay under 100. Nothing enforces this. Rewrap
   when next touched.
4. **nit: `cox.py:211-212`: the comment "NumPy releases the interpreter lock for those, not for
   a running sum down axis 0" states NumPy internals as fact.** It is supported by the K5
   measurement and the microbenchmark above. A version-hedged wording ("in NumPy 2.x") would
   age better. This is optional.

## Thread safety and docs sweep

- **Thread safety.** None of the changed code shares state between threads:
  - `_reverse_running_sums`, `_tail_rows` and `_syrk_into` touch only locals;
  - `clear_frames` runs on the worker's own finished frames.

  Determinism across n_jobs is unchanged, because each fit's BLAS calls run single-threaded
  under `thread_limit()`. `test_threads_change_no_bit` and the job-order tests pass.
- **Docs sweep.** Grepping `src/`, `docs/` (excluding `_build`) and `tests/` for `syrk`,
  `dsyrk`, `axis 0` and `axis-0` finds no stale statement. The only remaining mentions are the
  new docstring and comment, and `_tail`'s own axis-0 docstring (`cox.py:160`), which describes
  `_tail` and is still true. In `_tail_rows`, the "no `(n, q)` product exists" docstring and the
  block-size invariance claim still hold.

## Tests run

- `test_cox_blocks.py` and `test_cox_entry.py` in full: 115 passed. The 3 warnings are the
  expected monotone-likelihood warnings.
- `test_continuous_survival_blocks.py -k "for_blocks or block_order or one_batch or
  error_under_threads or job_order or threads_change or thread_limit"`: 29 passed.
- `test_continuous_survival_memory.py` in full: 40 passed.
- `mypy` on `_chunked.py` and `cox.py`, and `ruff check` / `format --check`: clean.
