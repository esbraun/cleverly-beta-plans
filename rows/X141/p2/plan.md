# X141 part 2 plan: the direct Riesz representer at large n

Rev 1, 2026-12-18. Code cited at cleverly-tmle main `f1be1d38`. Scope chokepoint 2 of
`../scope.md` (the Riesz direct representer's tensor-cosine dictionary) and the X155 evidence in
`../audit-evidence-X155.md`. A comparison plan under the review procedure.

## 1. The problem, measured on main

Point design, binary treatment and outcome, three continuous covariates, default
`RieszTMLEMethod` (direct representer, default dictionary `1 + L J^{d}` with
`J = floor(n_train^{1/5})`), logistic outcome learner, 4-core cloud machine, 15 GB:

| n | J | columns per stage | wall | max RSS |
| --- | --- | --- | --- | --- |
| 2,000 | 4 | 129 | 1.2 s | 0.25 GB |
| 8,000 | 5 | 251 | 4.6 s | 0.31 GB |
| 30,000 | 7 | 687 | 50 s | 0.73 GB |
| 100,000 | 9 | 1,459 | 372 s | 3.41 GB |
| 400,000 | 12 | 3,457 | killed by the kernel (out of memory) | > 14 GB |

(Columns: `1 + 2 J^3`; the exact count is the fit's `StageDictionary.n_columns`, to be recorded
by the C2 harness.) The 400k fit passes R-D4 (3,457 <= 4,096) and is admitted, then needs about
11 GB for each dense `n x p` copy of the dictionary. R-D4 has no `n` term, so the default route
admits fits it cannot hold. The scoped 1M-row figure (J = 15, 6,751 columns with two arms) is
refused by R-D4; between about 300k and 1M rows with three continuous columns, the default is
admitted and fails.

Where the copies are (`riesz/direct.py:fit_point`, `riesz/min_distance.py:fit_direct`,
`_path`, `moments`; the longitudinal route `riesz/longitudinal.py:317` the same):

- `_columns(dictionary, history, level, None)` evaluates the dictionary on all `n` rows, then
  `[rows]` copies the training rows; the same at the intervention state: about 4 `n x p`.
- `fit_direct` indexes `b[train]`, `bs[train]` on each inner fold (2 more), `_path` divides by
  the scales (`bt`, `bst`, 2 more), and `moments` forms `b * w[:, None]` (1 more).
- `_evaluate` evaluates the dictionary on all `n` rows again per fold to predict.

Time at 30,000 rows (cProfile, 50 s): `fit_direct` own time 13.9 s (the row-index copies and the
held-out losses), `moments` 7.0 s, dictionary evaluation 12.5 s, `einsum` 5.4 s. Each outer fold
forms the Gram of each of its five inner training sets and of the whole fold: six Grams of about
0.8 n rows, about 4.8 n p^2 flops per outer fold, where the inner folds' own Grams sum to
n p^2.

## 2. Theory: everything the solver reads is a weighted moment

On a training set `T` with mean-one weights `w`:

- the scales `s_k = sqrt(sum_T w b_k^2 / sum_T w)` (`column_scales`);
- `G = D^{-1} (sum_T w b b' / sum_T w) D^{-1}` and `M = D^{-1} (sum_T w b* / sum_T w)` with
  `D = diag(s)` (`moments` of the scaled columns);
- the held-out loss `sum_H w [(b' rho / s)^2 - 2 b*' rho / s]` = `rho_s' (sum_H w b b') rho_s -
  2 (sum_H w b*)' rho_s` with `rho_s = rho / s` (`riesz_loss`);
- the boundedness check and coordinate descent read `G`, `M` and the penalties only.

So with each inner fold `f` of an outer training fold contributing `S_f = sum_f w b b'`,
`m_f = sum_f w b*`, `q_f = sum_f w b^2` (the diagonal of `S_f`) and `W_f = sum_f w`, every inner
training set's problem and every held-out loss is a sum over folds, and the outer fold's own
problem is the sum over all its inner folds. This is the stage B identity of X141 F2 without the
centring (the Riesz columns are never centred: D18). The dictionary is a deterministic function
of the raw history (`StageDictionary.evaluate`), so it can be evaluated a block of rows at a
time and never held whole.

The one exception is the appendix tuning (`tuning="appendix"`): its loadings
`D_k = sqrt(sum w (b_k alpha - b*_k)^2 / sum w)` with `alpha = b' rho` depend on each row's
`alpha`, so each loading pass is one more streamed pass over the training rows (evaluate a
block, compute `alpha`, accumulate the three sums). Its start `b^low` is a fixed prefix of the
columns (`low_size`), so its moments are a sub-block of the same sums.

Exactness: the computed values change only by summation order (block sums, and scaling the
Gram after accumulation, `D^{-1} S D^{-1}`, rather than accumulating scaled columns). The
penalty choice is an argmin over losses and can flip on an exact tie; the C1 equivalence check
(section 5) measures that.

## 3. Code

- `riesz/min_distance.py`: a `FoldMoments`-like record (per inner fold `S_f` packed upper
  triangle, `m_f`, `W_f`; the outer fold's problem is their sum) and `fit_direct_streamed(source,
  ...)`, where `source` yields `(rows, observed_block, intervened_block)` blocks of a fixed row
  count. `_path`, `moments`, `column_scales` and `riesz_loss` gain moment forms; the dense forms
  stay for the unit tests' references only if a test needs them, else are removed (no backward
  compatibility).
- `riesz/direct.py` and `riesz/longitudinal.py`: the fits pass a block source built from the
  dictionary and the history instead of `_columns(...)[rows]`; `_evaluate` predicts a block at a
  time. Block size from bytes (about 64 MiB of columns), not rows.
- R-D4 gains a byte term: before any learner, the fit predicts its peak (packed Grams of the
  inner folds, `(K + 1) * 4 p^2` bytes, the solver's `p x p` working arrays, one block of both
  states) and refuses above `max_memory_bytes`, or free memory when unset, with the same R-D4
  alternatives. `RieszTMLEMethod` then reads `Runtime.max_memory_bytes` (today it refuses the
  keyword: `run-time-and-memory.md`); its refusal table and the settings page change with it.
- No change to the default dictionary, the grid, the tuning or `DICTIONARY_LIMIT` (Eric
  2026-12-17: exact speedups only, document the remaining times).

## 4. Tests

- Moment identity: on random dictionaries with clusters, weights and empty cells, the streamed
  inner-fold sums equal the dense `moments`/`column_scales`/`riesz_loss` of each training and
  held-out set to 1e-12 relative, at block sizes 1, 7 and the default (crossing block edges).
- `fit_direct` streamed against dense on the theorem and appendix tunings, both penalty forms
  (`"cv"`, fixed), with a mutation control per accumulated term (drop a fold's `S_f` from a
  union, skip a block, unscaled loss).
- Memory witness: tracemalloc peak of one stage fit at n = 60,000 with about 700 columns under a
  stated multiple of `p^2` plus one block, against the dense reference's `n x p` copies.
- R-D4 byte refusal: refuses before any learner at a budget below the prediction, admits above,
  `planned_fits` refuses the same; the prediction bounds the measured peak on three fixtures.
- Existing Riesz suites (`test_riesz_*`) unchanged except where they pin the removed dense
  helpers or the refused `max_memory_bytes`.

## 5. Studies and comparison

- C1 equivalence (as X141 F2): rerun `riesz_direct`, `riesz_point`, `riesz_regimen` and
  `riesz_weak_overlap` (the four canonical Riesz studies) with a hook comparing each stage fit's
  chosen penalty, coefficients and representer against the dense code; expected: identical
  penalties, coefficients within 1e-10 relative, every replicate within 1e-10 standard errors of
  the committed parquet. Any key outside is attributed (main drift versus this change) before
  registering "study moved: none". Sizing and shards in a runner brief after design review.
- C2 times and peaks: the table of section 1 rerun, plus 1,000,000 rows with two continuous
  columns (`J = 15`, `1 + 2 * 225` columns), on the same machine. Bars: no admitted default fit
  runs out of memory (a fit either fits in its prediction or is refused before any learner);
  400k x 3 completes under 8 GB; 100k x 3 time at most half of 372 s.

## 6. Docs

`docs/technical-reference/riesz-*.md` (the solver's moments, R-D4's byte term, measured times),
`docs/user-guide/run-time-and-memory.md` (Riesz reads `max_memory_bytes`), `settings.md`.

## 7. Order

1. Plan review (Opus medium).
2. Streamed moments and solver, tests (section 4), C2 on the cells above.
3. R-D4 byte term and `max_memory_bytes`.
4. Implementation reviews; C1 design review and runner brief; C1; PR.
