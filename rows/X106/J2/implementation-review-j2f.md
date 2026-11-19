# X106 J2f implementation review (a2 and a4 re-applied)

Stage: implementation review, before acceptance runs. Reviewer: independent Opus subagent,
2026-11-19. Candidate `claude/x106-part-j2f` at `42739ce` in `/tmp/claude-0/wt_a2a4`, against main
`2e52eb6`. Diff `2e52eb6..42739ce`: `ae8e95d` (a2), `1dcfbee` (a4), `89993af` (held store),
`42739ce` (tests). Rules: repository `CLAUDE.md`; plan rev 6; `implementation-review-j2a.md`.

## Verdict: REVISE (narrow: one missing witness)

| component | verdict | evidence |
| --- | --- | --- |
| diff composition | READY WITH CHANGES | exactly a2 + a4 + store + tests, but a2's commit cannot import alone (3) |
| a2 bitwise | READY | the same reviewed code; fill-then-join equals join-then-fill; keys complete |
| a2 witnesses | REVISE | the held-store controls rev 6 declares survive every test (1); the window key is unwitnessed (4) |
| a4 exactness | READY | exactly `_categorical_value_is_present` on every type class |
| docstrings | READY WITH CHANGES | `_fit_cache.py:14-20` misstates retained memory and the 100k figure (2) |

**Composition.** `git patch-id` of `ae8e95d` equals that of `8166496`, and `1dcfbee` equals
`175920a`. `_fit_cache.py`, `data.py` and all seven touched test files are byte-identical to
`9fd2f83`, the round-1 J2a head that `implementation-review-j2a.md` reviewed with its M1 docstring
fix. No other file changes. The profile's candidate `32e9813` has the same `src/`.

**a2 bitwise.** `_clean_blocks` (`data.py:3210-3231`) fills each block with the shipped
`nan_to_num(nan=0, posinf=0, neginf=0)` and copies it (`copy=True`), so the panel's own arrays are
never frozen. `np.hstack` then copies again, so a cached history never aliases a held block, even
with one non-empty block. The fill acts per cell. The layout argument from the J2a review still
holds (`order="K"` fill, `concatenate` layout from the inputs), and the J2a review checked F-order,
column views, strides, NaN and ±inf. Mixed block dtypes promote after the fill, which gives the
same values. Keys: `"history"` (panel, `time`), `"window"` (panel, `time`), and `"history_design"`
(panel, `(time, include_current)`), cached only for `treatment is None`. A plan design is never
cached. `LongitudinalData` is a frozen dataclass, and no `object.__setattr__` on it exists in
`src/`. The store holds `self`, so an id cannot be reused. Main moved since the J2a review. No
caller of the three readers was added in `70ccd44..2e52eb6`. No caller writes into the result
(`hazard.py:1400`, `sequential.py:2047-2060`, `:2549`, `baselines.py:463-476`, `structural.py`,
`pooled_hazards.py`, `policy_variance.py`). `sequential.py:2053` and `:2060` now pass one design
object as both training and prediction design. `cross_fit_predictions`
(`estimators/_nuisance.py:1028`) has no identity shortcut. J2e's `hazard_clever` bases and J2c's
per-horizon release share no code with a2. The designs are weak entries, so they retain nothing
across horizons.

**a4 exact.** `_present_objects` (`data.py:4289-4316`). Path 1 requires every type to be exactly
`float`, `float64`, `float32` or `float16` (`types <= _EXACT_FLOATS`, a set of types compared by
identity). Each converts exactly, and `isfinite` is the shipped float branch. Path 2 requires no
`NoneType`, no subclass of `float` or `np.floating` (this catches `longdouble` and float subclasses),
and no pandas `NAType`. These are the only cases where the shipped function returns `False`.
Everything else runs the shipped loop: `longdouble`, float subclasses, and Python `int` mixed with
absent values. An empty column gives `ones(0)`. `np.str_`, `np.datetime64('NaT')`, `pd.NaT` and
`bool` are present in both arms.

**Runs.** `test_longitudinal_fit_cache.py` on the candidate: 24 passed. `ruff check`, `ruff format
--check` and `mypy _fit_cache.py`: clean. Scratch mutations, each run on a copy, never the
worktree: dropping `include_current` fails the design test, widening a4's float test fails
`[values2]` (longdouble), narrowing path 2 to `None` fails `[values5]` (`pd.NA`), and dropping
`time` from `"history"` fails the cleaned-blocks test. Routing plan designs into the cache fails
`test_sequential_design.py`. The survivors are under 1 and 4.

## Findings

### 1. Blocking. The held-store controls rev 6 declares have no failing test

Rev 6 lists "the held store keyed without the panel identity; the cleaned block reused across two
panels". With `held("clean_blocks", (), ...)` in `data.py:3225-3230`, all 24 tests pass, because no
test reads two panels inside one cache. `test_the_covariate_blocks_are_cleaned_once_per_panel`
(`test_longitudinal_fit_cache.py:289-309`) uses one panel.
Required: inside one `fit_cache()`, build two panels with different covariates (a second
`from_frame` on a perturbed frame, or `data.subset(...)`). Check that each panel's
`covariate_history(t)` equals its own `_covariate_history(t)` computed outside the cache, and that
`len(cache.strong) == 2`. Rerun both controls and record the failing test's name.

### 2. Should. The `_fit_cache` memory paragraph is wrong on today's main

`_fit_cache.py:14-20`: "Retained memory and the peak can each rise by at most about the held blocks
where nothing is shared (measured at under 2.5 per cent ... at n = 5,000, and under 0.3 per cent at
n = 100,000)."
- Retained memory cannot rise by the held blocks. `cache.strong.clear()` runs when the draw
  returns, and the `_FitCache` becomes unreachable. Retained memory rises only by the sources of
  a kept value, which is the bound main's text gave and J2f dropped. R1 (at most 1.01) rests on
  exactly this.
- Both figures compare against `70ccd44`, a baseline without a1's savings. Against today's main,
  which has a1 and a3, a2's own rise at 100k is 1.5 to 1.7 per cent of the traced peak: round 1
  against rev 4 in `acceptance.md`, D8 399.1 to 406.0, I8 440.3 to 447.2, I32 1729.4 to
  1754.5 MiB.
Fix: "Retained memory can rise only by the sources of a value a record keeps. The peak can rise
by those and by the held blocks, the panel's covariate size per panel object read in the draw."
Take the percentage from J2f's own P1 cells once they run. "Two things can therefore live longer"
(`:14`): "therefore" does not follow from the previous sentence, so drop it.

### 3. Should. Commit layout: a2 cannot import alone, and its tests sit apart

`ae8e95d` adds `from ._fit_cache import active, cached, held` (`data.py:126`), but `held` arrives
only in `89993af`, so `cleverly.longitudinal` cannot import at `ae8e95d`. On the J2a branch the
store came with a1 (`40c836d`). Rollback "the held store goes with a2" and the T2/T3 arms (design
review 1) need clean single reverts. Squash `89993af` into `ae8e95d`. Move each component's tests
into its commit, following the J2e precedent: the a2 design and block tests, the learner refusal
test and the `cache.strong` assertion go with a2, and the presence tests go with a4.
`implementation-review-j2a.md` n4 flagged the same coupling.

### 4. Should. No witness for the `"window"` key

Dropping `time` from `cached("window", (self,), time, ...)` (`data.py:3319`) passes the fit-cache
file and also `test_longitudinal_markov_order.py` and `test_option_markov_order_{design,witness}.py`
(140 passed). A weak window entry dies before the next read, so fits cannot see the key. Add a unit
witness: under `with_markov_order(1)`, hold `window_covariates(2)` and `window_covariates(3)` in one
cache, and check that each equals its uncached `_window_covariates`. Add the control to rev 6's list.

### 5. Minor. Tests that are blind or platform-bound

- The cleaned-blocks test uses an end-of-study panel with no NaN (`_panel(..., survival=False)`),
  so the fill it claims to compare is a no-op. Its reference also omits `posinf`/`neginf`. Use the
  survival panel, which is NaN after the event, and the shipped fill arguments, so that the test
  witnesses fill-then-join on cells that change.
- `[values2]` (`:327`) assumes an extended `longdouble`. On macOS arm64 and on Windows,
  `np.longdouble("1e400")` is `inf`, and `per_cell == expected` fails. CI is Ubuntu only, but
  contributors are not. Mark it `skipif(np.finfo(np.longdouble).max < 1e400)`.
- `test_an_object_column_of_floats_is_not_read_one_cell_at_a_time` (`:354`) calls `_present_objects`
  directly. `design-review.md` 11 asked for zero per-cell calls through `from_frame`. Add one
  `from_frame` call with the same monkeypatch.
- Add fit-level guards for the plan's size and lifetime claims. After each of the four `FITS`
  there is one held entry of `8 n (p_0 + Σ p_t)` bytes (verified: 19,200 bytes, one panel, on all
  four), and a weakref to a held block is dead after `fit()`.

### 6. Minor. Public docstrings do not say the matrices may be read-only

`covariate_history`, `window_covariates` and `history_design` are public on `LongitudinalData`.
Inside a fit they now return shared read-only arrays, and user learners receive them as `X`.
`test_a_learner_that_writes_into_its_design_is_refused_by_numpy` pins this. Add one sentence to
each: "Inside a fit the matrix may be shared and read-only; copy before writing." `RegimenFit`
and `SequentialStep` already say this. `held`'s docstring (`_fit_cache.py:199`), "bounded by the
panel's own", should say "per panel object read in the fit".
