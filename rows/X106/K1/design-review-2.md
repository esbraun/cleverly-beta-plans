# X106 part K1 design review 2

Stage: **plan review** (procedure "Review the plan before implementation"), second round.
Reviewed: `rows/X106/K1/comparison-plan.md` rev 2 against [design review 1](design-review.md)
(18 findings). Binding context: `rows/X106/plan.md` rev 3 sections 2 and 3.11, and
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Rev 2 has already been
implemented, so the implementation was read and run as well, to check the plan's claims against
it:

- candidate `claude/project-thread-bhbvsj` at `aa527e40` (`/tmp/claude-0/wt/cand`);
- the K1a-only arm `d463f38b` (`/tmp/claude-0/wt/k1a`), whose `src/` diff from the baseline
  matches the candidate's except for `inference/multiplier.py`;
- baseline `b2cc2573`.

Reviewer: Opus design review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim;
acceptance needs the cells' runs and the implementation review.

## Verdicts

| component | verdict | open findings (none gating) |
| --- | --- | --- |
| K1a counterfactual designs built per fold | READY | 19, 20, 21 before the pilot; 23 |
| K1c Mammen fill from raw words, multiply-and-add | READY | 22 before the pilot; 24, 25 |
| Stage-0 dispositions (shared nuisances, score accumulation, no CDE guard) | accepted | 22 (the plan.md and progress.md entries) |

Counts, new findings: **blocker 0, major 0, minor 4, nit 3.** Review 1: **18 resolved**, none
partly resolved or open.

## How the checks were made

Small checks only, on this container, with thread variables at 1. Each arm was imported through
`PYTHONPATH=<worktree>/src`, and `cleverly.__file__` was checked to point into that arm. No
number here counts toward a pilot. The scripts are in
`/tmp/claude-0/-home-user/8eb84957-f30d-5900-9383-86b38250bf65/scratchpad/k1/`.

- **Witness suites.** `tests/unit/test_counterfactual_row_designs.py` and
  `tests/unit/test_multiplier_words.py`: 53 passed. The existing tests the plan lists as staying
  green (`test_point_vector_mutations`, `test_point_vector_coarsened`, `test_causal_data`,
  `test_drtmle_crossfit`, `test_learned_rule_stacked`, `test_exact_lookups_and_curve_order`,
  `test_inference`, `test_band_scale`): 444 passed. In addition, `test_learned_rule_intermediate`
  and `test_dose_response` passed (171 tests).
- **The K1a fit witnesses are not vacuous.** I counted `RowDesign.rows` calls in the parent
  process and the key families each outcome call received, over the 13 fits in `FITS`:

  | fit | rows calls (of which whole) | what was checked |
  | --- | ---: | --- |
  | tuned cap | 9 | `probe:` keys were present |
  | dose response, single fold | 432 (432) | stacked path at `rows=None` |
  | dose response, stacked | 912 | stacked path |
  | learned rule | 8 (2) | rule companions arrive as ndarrays built once by `rows(None)` |
  | `AdaptiveIPTW` | 24 | `fit_fold_mechanisms` keys `arm@a` |
  | foldwise DR-TMLE | 16 | `arm{a}` predict keys and the companion slice |
  | intermediate | 18 | `(arm, level)` keys at both levels, plus intermediate mechanism keys |
  | process pool | 0 | rows are built in the workers, which the parent counter cannot see. The fit matched the materialized route |

  Every other fit made at least one call.
- **K1c exactness.** `_MAMMEN_HIGH + (_MAMMEN_LOW - _MAMMEN_HIGH) == _MAMMEN_LOW` holds (it is
  asserted at import). `np.multiply(bool_flags, step, out=float64_out)` writes `-0.0` for a
  cleared flag and exactly `step` for a set one. NumPy 2 treats the Python float as a weak
  scalar, so the result is float64. `-0.0 + high == high` and `step + high == low`, so the buffer
  holds the same two doubles as the old fill-then-masked-copy. The frozen-fill witnesses compare
  bytes on six shapes, three consecutive fills each, and they pass. `_state` drops `uinteger`
  only while `has_uint32 == 0`, which matches review 1's finding 3.
- **K1c speed, my own quick measurement.** Each arm ran in a fresh subprocess.
  - `multiplier_critical_value` at 100k, 7 columns, 10,000 replicates, three interleaved pairs:
    9.77/4.08, 9.44/3.91 and 9.84/4.00 s (K1a-only arm, then candidate). The ratio was
    **2.40 to 2.46**, and the critical value was identical (`2.6801672007651405`).
  - The full seven-target fit (`ate, att, atc, ey0, ey1, rr, or`, bands on), two pairs at 100k:
    10.45/4.55 and 10.01/4.49 s, ratio **2.23 to 2.30**.
  - The same fit at 10k: 1.00/0.53 and 0.97/0.45 s, ratio **1.9 to 2.1**.
  - The `repr(summary())` digests matched within each n.

  The stage-0 kernel record (`records.jsonl`: masked `copyto` 25.4 ms against multiply-and-add
  4.6 ms per 40 x 100k block) explains why. Rev 1's kernel reached 1.12x because the masked copy,
  not the draw, dominated the fill.
- **Thresholds.** K1c-A requires a lower bound of at least 1.5, and the band ratio is about
  2.4. K1c-F requires at least 1.3, and the fit ratio is about 2.25. With the review 1 pilot SD
  of about 0.01, the plan 2.2 formula gives the minimum of 7 pairs for both. The margins are wide
  enough that the assessment machine's noise will not decide the verdict.
- **Sentinels** (`evidence/2026-11-15/sentinels.json`): the K1a hash differs between main and
  the K1a-only arm and is equal between the K1a-only arm and the candidate. The K1c hash is equal
  between main and the K1a-only arm and differs in the candidate. So each component's comparison
  reads back a sentinel that differs, as plan 2.2 B1 requires.

## Review 1 findings

| # | finding | resolution in rev 2 | status |
| --- | --- | --- | --- |
| 1 | K1a witnesses miss callers | key-family and read-site table; fits added for learned rule, tuned cap (probes), `AdaptiveIPTW` (`fit_fold_mechanisms`), foldwise DR-TMLE (companion slice), dose response stacked and single-fold. Rule companions and companion data stay whole. `_preflight_memory` is left unchanged under R2, and part D is to be told | resolved (the continuous MSM is argued to be covered by the dose-node and row witnesses, which I accept; nit 25 covers the learned rule with an intermediate) |
| 2 | Layout | "Why bitwise, layout included" rewritten. The row witness compares C/F flags, dtype, shape and bytes against today's arrays on `from_frame` data, including `rows(None)`. The switch calls `counterfactual_design` itself | resolved |
| 3 | K1c state witness | contract restated; `_state` drops `uinteger` only while `has_uint32 == 0`; the next `uint32`, `random` and `uint8` draws are compared | resolved |
| 4 | Fast route unproven | a `Generator` subclass spy on a default band asserts no `integers` call. The buffered-half and other-generator witnesses cover the reverse case | resolved (see nit 24 on the mutation test) |
| 5 | Gain near the threshold | kernel changed and remeasured, thresholds raised to 1.5 and 1.3, withdrawal rule recorded | resolved |
| 6 | Refusal order | the same call sites now call `counterfactual_rows`; the same class and message are compared. The diff confirms each call site is unchanged | resolved |
| 7 | Vector treatments and source-text mutation tests | vector treatments stay whole, and the MC3 line is kept on the vector branch; the tests are listed and pass | resolved |
| 8 | CI guard on a recorded number | both routes are measured in one process | resolved |
| 9 | No timing cell where work is added | rule companions are built once (the same bytes today's fit held); K1a-T3 is a single-fold descriptive cell | resolved |
| 10 | Memory metric and run rule | stated, with RSS reported beside it; largest candidate peak against smallest baseline peak | resolved |
| 11 | Reason for dropping the CDE guard | the binary-level bound is cited, and the deviation is to be recorded in `plan.md` 3.11 | resolved in the comparison plan; the `plan.md` entry is not yet made (finding 22) |
| 12 | Stage-0 records and score threshold | `records.jsonl`, `environment.json` and `fill_kernels.py` added; threshold set at 10% of the public fit | resolved (finding 22 lists what is still missing) |
| 13 | Harness wrappers and arm isolation | patchable wrappers named; K1a-only arm used as K1c's baseline | resolved |
| 14 | Entry points and consumers | listed, with exclusions | resolved |
| 15-18 | nits | exact type and byte order; "every block of a default band"; no process-pool claim; cold runs only | resolved |

## New findings

### 19. Minor (K1a). The M3 prediction counts bytes K1a does not remove

A `RowDesign` keeps its encoded treatment block, `n x (K-1)` per key, and only the covariate and
level columns are removed. K1a-M3's limit is `0.8 x K x n x width x 8`. With four arms at p = 20
(width 23), the expected removal is `K x n x 20 x 8`, which is 0.87 of the stated prediction.
That clears 0.8, but with less margin than the plan suggests, and the margin shrinks as p falls.
`_counterfactual_blocks` also builds an `(n, 1)` level column per key at construction and then
discards it, which is a transient cost only.

Remediation: compute the prediction as `keys x n x (width - treatment-block width) x 8` and keep
the 0.8 factor. Make the same change to M4's formula.

### 20. Minor (K1a). The fit witnesses do not assert that the new route ran

`test_fits_are_bitwise_the_materialized_fits` would pass without testing anything for a fit that
never builds a `RowDesign`. My counts show that every fit builds one today, but a later refactor
could reroute a path silently.

Remediation: in each fit, also count `CausalData.counterfactual_rows` calls that return a
`RowDesign`, or `RowDesign.rows` calls, and assert the count is positive. Count construction in
the parent for the process-pool fit, because its rows are built in workers.

### 21. Minor (K1a). The `RowDesign.rows` docstring contradicts the layout rule

The docstring says it returns "a new C-ordered array". `rows(None)` with F-ordered covariates
returns an F-contiguous array, as it must to match `counterfactual_design`. Review 1's finding 2
was about exactly this kind of wording leading an implementer to force C order.

Remediation: say "C-ordered for an index; for `None`, the same memory order as
`counterfactual_design`".

### 22. Minor (records). Promised entries are not yet made

- `plan.md` 3.11 still asks for the 2.1 guard. The deviation the comparison plan records is not
  there yet.
- `progress.md` has no note for part D about `_preflight_memory`.
- `records.jsonl` lacks the `simultaneous` field on its fit rows. That field is what tells the
  120 s seven-target row from the 4.74 s one. It also lacks the "11.29 s against 4.77 s, identical
  digests" fit that the K1c section cites. The 4.74 s rerun of the 4.51 s table figure is within
  the plan's 10% rule.

Remediation: make the `plan.md` and `progress.md` entries before the PR opens. Add the missing
fields and the cited fit record to `records.jsonl` before the first pilot, or remove the claim
from the plan.

### 23. Nit (K1c). The docstring points to the wrong test file

`_uint32_words` says `tests/unit/test_inference.py` pins the equality. The pins are in
`tests/unit/test_multiplier_words.py`.

### 24. Nit (K1c). The mutation control does not mutate the code

`test_swapped_half_words_are_caught` builds swapped words by hand and checks that the result
differs from the frozen fill. That shows the witness can tell the two apart, but it does not
patch `_uint32_words` and watch a witness fail. The other witnesses would catch both mutations
review 1 named: the frozen-fill and words tests catch swapped halves, and the buffered-half test
catches a dropped `has_uint32` check. So the gap is in how the test is written, not in coverage.

Optional: monkeypatch `_uint32_words` with a swapped version and assert that
`test_the_fill_is_the_frozen_fill`'s comparison fails.

### 25. Nit (K1a). The learned rule with an intermediate is covered only indirectly

The rule-companion fit has no intermediate. The `(arm, level)` rule keys are built whole by
`rows(None)`, which the intermediate-level row witness covers. The existing
`test_learned_rule_intermediate.py` also passes on the candidate. Adding an intermediate variant
to `FITS` would make the coverage direct.

## Checks with no finding

- The call sites in the diff of `fit_nuisances`, `_mechanism_designs` and `fit_inner_designs`
  replace `counterfactual_design` with `counterfactual_rows` one for one. Validation runs in the
  shared `_counterfactual_blocks`, so refusals keep their point and their text.
- `_companion_matrix` routes a `RowDesign` before the per-fold sequence branch. The rule
  companions arrive as ndarrays in any case.
- `RowDesign` uses `__slots__` and pickles under protocol 2 or higher, and the process-pool fit
  matched the materialized route.
- The K1c whole-band induction holds as written. The fast route needs `has_uint32 == 0` and an
  even count, and in that case it leaves `has_uint32 == 0`. The fallback is `integers` itself.
- Raising the K1c thresholds after a stage-0 measurement of the new kernel is consistent with the
  procedure. No acceptance or pilot run had happened, and the plan records the reason.
- Study impact, the library decision and rollback are unchanged and complete for a bitwise E
  part.
