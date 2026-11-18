# X106 part K1c implementation review

Reviewed: `git diff 5d34744c..7148fc44` in `/tmp/claude-0/wt/k1c` (branch
`claude/x106-k1c-main`, one commit `7148fc44 Draw the Mammen band's words straight from PCG64`, on
`origin/main` `5d34744c`), against comparison-plan.md rev 3 (K1c sections), design reviews 1-2
and the K1c section of acceptance.md. Independent review, 2026-11-18. No code edited.

## Verdict

**READY.** The equivalence holds on every gate branch, on every NumPy from the dependency floor
(1.24) to the one CI resolves (2.5.4), and the witnesses catch a wrong half order, a missing or
wrong state sync, and a dropped parity, buffer or type gate. Add the roadmap sentence (1) when
the PR is assembled. Finding 2 is a cheap witness for the two gates no current test exercises.
Findings 3-5 are nits.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 2 |
| nit | 3 |

## What was checked

- **The NumPy mechanism.** For `integers(0, 2**32, dtype=np.uint32)` the range is `0xFFFFFFFF`,
  and NumPy's bounded fill then returns `off + next_uint32()` per element with no rejection. For
  PCG64, `next_uint32` returns the buffered `uinteger` and clears `has_uint32` if the flag is
  set. Otherwise it draws one 64-bit output, stores the high half in `uinteger`, sets
  `has_uint32 = 1` and returns the low half. So from `has_uint32 == 0` an even count `2k`
  consumes exactly `k` outputs, returns low, high, low, high, and ends with `has_uint32 == 0`
  and `uinteger` equal to the high half of the last output. `random_raw(k)` advances by the same
  `k` outputs, leaves both slots alone, and its little-endian `uint32` view is low then high.
  Writing `uinteger = words[-1]` is therefore the exact sync. I checked the claim directly:
  after `integers(..., size=4)` on seed 0 the state reads `has_uint32 0, uinteger 1158725112`,
  which is `random_raw(2)[-1] >> 32`.
- **Every branch, on five NumPy versions.** A probe ran the function source against
  `integers` for PCG64, PCG64DXSM, MT19937, Philox and SFC64, seeds 0-3, a prefix draw of 0-3
  words (so both `has_uint32` states occur), and shapes `(0,)`, `(1,)`, `(2,)`, `(3,)`, `(4, 7)`,
  `(3, 3)`, `(5, 0)`, `(256, 1001)` and `(2, 2, 2)`. It compared bytes, shape, the whole state
  dict, and the next `uint32` and `random` draws. Zero mismatches on NumPy 1.24.4 (Python 3.11),
  1.26.4 and 2.0.2 and 2.2.6 (Python 3.12), and 2.5.4 (the project venv). The buffered-half
  mechanism and the state-dict layout (`has_uint32`, `uinteger`) are the same across that range,
  so floating library versions do not reach this code path.
- **Odd counts and zero size.** An odd count, or any count with a buffered half, falls back to
  `integers` itself, so it is equal by construction, including the buffered half that an odd
  draw leaves for the next block. Zero size passes the gates, `random_raw(0)` returns an empty
  array that reshapes to `(5, 0)`, and the `if size` guard skips the state write, matching
  `integers`, which also leaves the state untouched. Because both routes leave the same state,
  mixing them across blocks (even blocks fast, an odd last block on `integers`) keeps the byte
  stream block-independent, as the module docstring requires.
- **Byte order.** `random_raw` returns native `uint64`, so the low-then-high view holds only on
  little-endian hosts, which the `sys.byteorder` gate enforces. Big-endian falls back.
- **Gate misfires.** `type(generator) is np.random.PCG64` excludes PCG64 subclasses (which
  could override `random_raw` in Python while `integers` still uses the C `next_uint32`) and
  PCG64DXSM. Both fall back and match. `multiplier_critical_value` types `random_state` as
  `int | None` and always builds its generator with `np.random.default_rng`, so production calls
  only ever see a fresh, private PCG64. A `Generator` subclass that overrides `integers` is
  bypassed by the fast route, but none exists outside the spy test.
- **Mutation controls.** I ran `tests/unit/test_multiplier_words.py` against nine mutants of
  `_uint32_words` in a scratch copy:

  | mutant | result |
  | --- | --- |
  | halves swapped | 12 failed |
  | state write dropped | 6 failed |
  | `uinteger = words[-2]` | 6 failed |
  | `has_uint32` gate dropped | 1 failed (the buffered-half test) |
  | parity gate dropped | 6 failed |
  | type gate dropped | 1 failed (MT19937) |
  | fast route never taken | 1 failed (the spy) |
  | `isinstance` instead of exact type | all pass (finding 2) |
  | byte-order gate dropped | all pass (finding 2) |

  The `uinteger` slot is dead state while `has_uint32 == 0`, so no later draw sees it. The full
  state-dict comparison is the nonzero witness CLAUDE.md asks for, and it fails on both sync
  mutants. The spy test is not vacuous: `multiplier` calls `np.random.default_rng` through the
  module attribute the test patches, and the never-fast mutant fails it.
- **Tests and static checks.** `test_multiplier_words.py` and K6's `test_exact_hot_paths.py`
  pass together (62 passed, 7.4 s with `-n 4`); K6's state witness compares the full state dict
  and passes unchanged. `ruff check`, `ruff format --check` and `mypy` on both files are clean.
- **Speed of the kernel alone.** At a `(256, 100000)` block the word draw is 92 ms on
  `integers` and 52 ms on the fast route (1.76x), which agrees with the band-stage gains in
  acceptance.md.

## Findings

1. **Minor: the roadmap row is not updated yet.** `docs/roadmap.md` X106 row (k) records the
   two-pass Mammen fill as delivered but not the raw-word draw. Fix: when the PR is assembled,
   add one "Delivered" sentence, for example "the Mammen band reads its random words straight
   from the generator instead of through the bounded-integer path, with the same draws and the
   same generator state, so the band stage takes about 30% less time at 100,000 rows." Then run
   `python -m tests.prose` (judge, `--update`, record reasons) and `nox -s docs`.

2. **Minor: the byte-order and exact-type gates have no witness.** Both mutants above survive.
   On CI's little-endian runners the byte-order gate is always true, so dropping it changes
   nothing CI can see, yet on a big-endian host the fast route would return swapped halves.
   Loosening `type(...) is` to `isinstance` would let a PCG64 subclass that overrides
   `random_raw` take the fast route. Fix: add two short tests. (a) Monkeypatch
   `multiplier.sys.byteorder` to `"big"` (through the `monkeypatch` fixture), wrap
   `np.random.PCG64.random_raw` or use the `Counting` spy, and assert that an even PCG64 draw
   goes through `integers` and still equals it. (b) Define `class Sub(np.random.PCG64)` whose
   `random_raw` raises, and assert that `_uint32_words(np.random.Generator(Sub(1)), (4, 4))`
   returns the `integers` words without raising.

3. **Nit: the spy test's docstring says more than the test shows.** "The band's blocks are
   even-length PCG64 draws, so none falls back" is true for this band (1,000 rows, blocks of 256
   and 144). A band with an odd row count and an odd last block, such as the `n = 999`,
   `n_replicates = 7` case in the critical-value test, does fall back, correctly. Fix: "This
   band's blocks are even-length PCG64 draws, so none falls back; an odd last block would, and
   still matches (see the critical-value test)."

4. **Nit: the speed claim in the docstring is unqualified.** "In about half the time" holds for
   large draws (1.76x at `(256, 100000)`), but the state read and write cost about 4 µs per
   call, so at a `(4, 10)` block the fast route takes 7.5 µs against 4.2 µs. The absolute cost
   is negligible and no band uses blocks that small at a size where it matters. Fix: say "in
   about half the time for a band-sized draw", or drop the timing from the docstring and leave
   it to acceptance.md.

5. **Nit: `_frozen_critical_value` patches a module global by hand.** It assigns
   `multiplier._fill_multipliers` and restores it in `finally`. That is correct, and xdist runs
   each worker in its own process, but the `monkeypatch` fixture already used elsewhere in the
   file does the same with less code. Fix: pass `monkeypatch` into the helper and use
   `monkeypatch.setattr(multiplier, "_fill_multipliers", frozen)`.

## Not findings

- The test compares the whole state dict, `uinteger` included, where the plan's witness list
  compared the state without `uinteger` while `has_uint32 == 0`. The code syncs the slot, so the
  stronger check holds, and acceptance.md already claims "same full generator state". Nothing to
  change.
- The state read and write are not atomic with `random_raw`, so a second thread drawing from the
  same generator between them would have its advance undone. The generator is created inside
  `multiplier_critical_value` from an integer seed and never shared, so this cannot happen.
- `_uint32_words` has no Parameters or Returns section. It is private, never rendered, and the
  neighbouring private helpers (`_fill_multipliers`, `_multipliers`) follow the same style, so
  the numpydoc checks in `docs/conf.py` do not reach it.
- PCG64DXSM has the same buffered `next_uint32` and would be equivalent, but excluding it costs
  nothing because no production path builds one.
- The module docstring's timing table still names `rng.integers` as "the seeded draw itself".
  That row describes the Rademacher `uint8` draw, which K1c does not touch, so it stays accurate.
- The swapped-half mutation control builds its mutant inside the test rather than mutating
  `_uint32_words`. It still shows that the words witness is not blind to half order, and the
  swapped-halves mutant above fails 12 tests.
