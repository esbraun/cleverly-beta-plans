# X106 D follow-up: default-library allowance, revision 2

Branch `claude/x106-part-d` (cleverly-tmle 559826f) adds `LEARNER_ALLOWANCE = 3.8` bytes per
unit, node and squared bin to the guard's draw when a binned density's treatment learner is the
default library. It was fitted on the eight `gap` cells (`part_d/gap.jsonl`: n 1,000 to 5,000,
T 2, R 2, F 3, 28 to 80 bins) so the binding cell reads exactly MARGIN (1.35) on the traced peak.

The held-out traced cells and the resident-memory (RSS) runs of review M1 finished on 11-27
(`evidence/2026-11-26-guard-main/heldout-case-*.jsonl`, `rss-*.jsonl`, commits b969d0d, 3fd343f)
after the branch was written. Read against the branch:

| cell | traced, branch | RSS, branch |
| --- | --- | --- |
| held F 1, 80 bins | 1.02 | 0.64 |
| held F 10, 40 bins | 1.05 | 0.48 |
| held T 4, 40 bins | 1.92 | 0.95 |
| held 160 bins, n 500 / 1,000 | 1.60 / 1.60 | 1.13 / 1.22 |
| fitted cells | 1.35 to 1.51 | 0.54 to 1.04 |

So the branch fails its own held-out cells (F 1 and F 10 below MARGIN), and on RSS it
under-predicts nearly every cell. The guard's MARGIN rests on resident/traced at most 1.32 over
the calibration runs; the default library's resident/traced is 1.31 to 2.48 here (the forest and
boosting candidates allocate tree and histogram buffers in C, which tracemalloc does not see, and
the first default-library fit loads native state), so MARGIN alone cannot cover resident memory.

## Shape

- Folds: the learner copies the pooled design of the training rows, `n (F-1)/F` at F >= 2 and
  `n` at F 1. Per training row the needed traced allowance is 4.5 to 6.5 across F 1, 3, 10;
  per unit it is 3.0 to 5.9. Count training rows, not units.
- Nodes: per training row and squared bin the T 4 cell needs about 12 bytes when counted without
  T and 3.0 when counted with T (T 2 cells: 4.5 to 5.7 with T, 9 to 11.4 without). The learner
  holds one node's design at a time; drop T.
- Fixed part: resident rise minus traced peak is 15 to 20 MiB on the smallest cells. A constant
  per fit covers it.

Candidate: allowance `= LEARNER_FIXED + LEARNER_ALLOWANCE * n_train * bins^2`, inside
`draw_bytes` (so worker and bootstrap terms scale it like any draw).

## Fit and check

Fit the two non-negative constants by linear program on the eight fitted cells only: minimize the
sum over cells of predicted/traced + predicted/RSS subject to predicted >= MARGIN x traced and
predicted >= 1.0 x RSS rise on every fitted cell. Result: `LEARNER_FIXED` about 9.0e6 bytes,
`LEARNER_ALLOWANCE` about 19.4. Round both up (9.0 MB, 19.5).

Held-out (never used in the fit), with these constants: traced 2.09 to 2.40 (floor 1.35), RSS
1.00 to 1.79 (floor 1.0). Fitted cells: traced 1.97 to 2.71, RSS 1.00 to 1.54. The two-worker RSS
cell reads 1.33. Every reading stays under the refusal's stated 3.5 bound.

Alternatives tried and rejected: the branch form (`n T bins^2`, traced only) fails held-out F and
RSS; adding an `n_train bins` term fits the fitted cells tighter but held-out RSS falls to 0.86
to 0.97; `n_train T bins^2` with a constant reads 2.98 traced on T 4.

## Range

The cells span n 500 to 5,000, T 2 to 4, F 1 to 10, 28 to 160 bins, R 2, one worker (one
two-worker RSS cell). A default-library binned fit outside that box gets the existing
"outside the calibrated range" clause (new rule in `outside_range`, which names the default
library). Larger n is the common case, so the refusal says the allowance is an extrapolation
there rather than claiming cover.

## Code, tests, docs

- `_memory_guard.py`: `LEARNER_FIXED`, `LEARNER_ALLOWANCE`, training-row count, `outside_range`
  rule and `LEARNER_RANGE` bounds; `LEARNERS` sentence unchanged in substance.
- Copy the held-out and RSS records into `tests/diagnostics/x106_j2d_memory/part_d/`
  (`gap-heldout.jsonl`, `gap-rss.jsonl`) byte for byte.
- Tests: every fitted and held-out cell reads >= MARGIN traced and >= 1.0 RSS; the constants are
  pinned to the LP solution (rounded up, within 2%) so a refit of the records fails the pin;
  mutation controls: zero allowance, the branch's `n T bins^2` form at 3.8, and the units count
  in place of training rows each fail a held-out cell; T 4 held-out pins that T is not counted.
- Docs: the Memory section of `longitudinal-tmle.md` and the refusal row in `scope-and-refusals.md`
  quote the generated ranges (`generate.py`).
