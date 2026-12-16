# X142 9y plan: the point MTP fit's classifier-ratio memory

Rev 3.1, 2026-12-16 (plan review 1: NOT READY, 2 majors, 7 minors, 3 nits; review 2: NOT READY, 1 major, 3 minors, 2 nits; review 3: READY with 2 minors and a nit; all taken). Owner: X142. Fix-table entry 9y (X143-C12). Comparison plan under the scaling
rules of `external-review/library-audit-2026-12-06/README.md` (time and memory lines, section 4).
Ordered before part 3 (the continuous-treatment memory budget), because part 3 models this fit's
peak and should calibrate on the peak this plan leaves.

## 1. The defect and where it comes from

X143's C12 cells found that a point modified-treatment-policy fit on the classifier density-ratio
route (continuous dose, two `Shift` policies, L0 learners) peaks at 4.94 designs above its frame
at 100k x 100 (1,406 MB), and its 30k-100k ladder reaches 14.2 GB at 1M x 100 against the 8 GB
line (`external-review/library-audit-2026-12-06/evidence/X143/evidence/part5/diag_fitmem.out`).
Here a design is `8 n w` bytes with `w = 356` encoded columns.

The pilot (`9y-pilot/ratio_breakdown.py`, `entry_snapshot.py`, tracemalloc, 30k x 100, main
69c0b783) splits the peak of 4.85 designs:

| what is live at the peak | designs |
| --- | --- |
| the policy frame: a pandas copy of `data.covariates` built for the policies (`lazy_frame(lambda: data.frame_like({...}))`, `interventions/policy.py` `evaluate_by_classifier`), held through every classifier fit | 1.00 |
| the stacked training design, `2 x 0.9 n` rows (`learners/density_ratio.py` `fit_on`) | 1.80 |
| the same design's blocks while `np.vstack([np.column_stack([part, h[keep]]) ...])` builds it | 1.80 |
| kept vectors, folds, the learner | about 0.25 |

(These are traced allocations inside the fit. TRACKER 9y's note that X136's point floor of about
3.1 copies is part of the 4.94 counts resident copies of the whole call against the frame; the
policy frame and the fold vectors are among those copies.)

So two copies are avoidable: the stacking temporaries and the frame copy. The stacked design
itself is the classifier's training matrix (the method: a learner needs it as one matrix).

## 2. The change (value-preserving)

**A. The stacked design in place.** `_stacked_design(parts, h, keep)` in `density_ratio.py`
allocates the `(k * len(parts), t + p)` design once (dtype `np.result_type(*parts, h)`, as
`vstack` gives) and fills it: each block's treatment columns from its part, and its history rows
from `h[keep[s:e]]` in row blocks of `max(1, _STACK_ELEMENTS // p)` rows, `_STACK_ELEMENTS =
1 << 22` (32 MB at most a block). The design is byte-identical to the `vstack` it replaces.
The steps path (`np.vstack(columns)` of the step columns) is untouched: those are a few columns.

**B. The policy frame without a copy.** `interventions/base.py`'s `_covariate_frame(data)`, already
the documented covariate frame (`longitudinal/data.py`, `longitudinal/regimen.py`), becomes the one
builder. On pandas it returns `pd.DataFrame(view, columns=covariate_names, copy=False)` over a
read-only view of `data.covariates` (the flag on the view; the base array stays writable): no
`n x p` copy, the same float64 values, column names and RangeIndex as the `frame_like` frame. On
polars `frame_like` already shares the F-order columns (immutable; about 2 MB RSS for an 800 MB
array, review 1), so it is kept. The twelve sites that build the same frame through
`lazy_frame(lambda: data.frame_like({name: data.covariates[:, j] ...}))` (six in
`interventions/policy.py`, and `estimators/_nuisance.py`, `estimators/_tuned_policies.py`,
`validation/_band_placebo.py`, `validation/refute.py` (two: lines near 3587 and 5959),
`sensitivity/_simulated_confounding_request.py`) call `_covariate_frame`, as do its existing
callers (`Rule.rule`, `Stochastic.density_fn`, the MSM `design` and `weights` callables,
`msm.py`, and `_band_placebo.py`); those direct callers now hold a source for the duration of
the call (`source = lazy_frame(partial(_covariate_frame, data)); self.rule(source())`), so they
get the same frame as every other callable (below). In `msm.py`, `_arm_design` and
`_arm_weights` take the source and call `source()` once per user-callable call, since one fit
calls them for every dose node. The four `frame_with(extra)` builders, all on the vector path,
keep their copy. No library code writes to the frame it receives (review 1 grepped every
consumer).

**Each caller gets its own shallow frame.** `lazy_frame` (`interventions/policy.py`) caches one
frame per source, and policies share it. On pandas, each call of a source returns
`cache[0].copy(deep=False)` (detected by `type(frame).__module__.startswith("pandas")`, so a
polars-only install imports no pandas; polars frames are immutable and are returned as cached).
`lazy_frame` has 22 call sites, including the longitudinal `policy_frame` sources and the
g-formula, so longitudinal callables gain the same isolation on pandas 3 (section 8). Their
`policy_frame` is a writable copy, not the read-only view, so below pandas 3 a longitudinal
callable's in-place value writes still reach the shared frame, as before; only column replacement
and dropping are isolated there. The vector path's `GuardedSource` keeps its single `_frame`,
whose accumulated violations depend on it, and is not changed; no caller relies on getting the
same object from repeated calls (review 2 grepped). Each call returns a new frame over the same
read-only block, so a callable's column replacement or `drop(inplace=True)` no longer leaks into
the frame the next policy reads (before, the shared frame carried it). On pandas 3, copy-on-write
then copies on any write (review 1 checked `.loc`, column replace and `fillna(inplace=True)` on
the shallow copy: all succeed, and neither the base array nor the cached frame changes), so well-
behaved and misbehaving callables both behave as before, without the cross-policy leak. (The
shallow copy is what makes this work: pandas 3 copies before a write only while the parent
`cache[0]` is alive; a frame over the read-only view with no live parent raises on a write.) The
metadata per call is O(p). A callable that writes now costs one block copy (about one design,
freed after the call) on each call, where it used to write in place into the shared frame; the
acceptance cells use non-writing policies. Below pandas 3, an in-place write to existing values
(`.loc`/`.iloc` setitem, `fillna(inplace=True)`, writes through a column Series, `.values` or
`to_numpy()`) raises numpy's read-only error, where before it silently corrupted the shared frame.
That change is stated in `_covariate_frame`'s docstring and on the pages that say what a callable
receives (section 8).

The layout differs in one case: covariates from `subset()` (fancy indexing) are C-order, so the
view's columns are strided where `frame_like`'s were contiguous. Values and every reduction a
callable might take are the same (review 1 checked dot, means, std, var, cumsum, quantile,
einsum: byte-identical).

Every estimate, standard error and saved result is unchanged bit for bit: A copies the same
float64 entries into the same positions, and B hands the callables the same values.

## 3. What stays, and the expected result

After the change the peak is the stacked design (1.8 designs) plus the kept vectors and one
block: the prototype (`9y-pilot/prototype.diff`) measured, at 30k x 100,

| | main | prototype |
| --- | --- | --- |
| tracemalloc peak, designs | 4.85 | 2.33 (0.37 of it is the 32 MB block, which shrinks with n) |
| RSS peak (X143 `diag_fitmem.py 30000 mtp`), designs | 4.83 | 2.24 |
| fit time, s | 5.7 | 4.5 |

At 1M x 100 that is about 2.0 designs, about 5.7 GB, under the 8 GB line. The vector cell of
the same diagnostic (`diag_fitmem.py 30000 vec`, C12d) is unchanged at 4.27 designs (4.31 at
100k, about 12.3 GB at 1M): its peak comes after the ratio fits (4.16 traced), in the vector
route's whole counterfactual prediction designs. That is a different mechanism whose fix
(chunked prediction) needs its own value-preservation argument, so it is a new fix-table entry,
9ab, owned by X142 with its own plan (done line: the vector point MTP fit under 8 GB at
1M x 100, results equal, merged). Part 3 (the budget) then models whatever peak 9ab leaves.

## 4. Alternatives considered

- Fill the history columns with `np.take(h, keep, axis=0, out=...)`: the out slice is not
  contiguous, and with the default `mode="raise"` numpy buffers it (review 2 of part 2), so a
  whole block copy appears anyway; the row-block copy bounds it explicitly.
- Release the policy frame before the classifier fits: the step columns (`_policy_steps`) and a
  callable support's bounds read it inside `classifier_ratio`, per fold, so it must stay.
- Build the frame from only the columns the policies read: a callable's columns are not
  declared, so this cannot be known.

## 5. Measurements and acceptance

Fixed before the runs. Each on an idle 4-core machine, no other CPU work; A = main at the PR's
base, B = the branch.

| cell | entry | n | runs | measure |
| --- | --- | --- | --- | --- |
| M-30, M-100 | X143 `diag_fitmem.py <n> mtp` | 30k, 100k | A, B, A, B, A, B | `designs`, `hwm_MB`, fit time (medians, min and max) |
| M-1M | the same | 1M | B once (A would need about 14 GB above the frame) | `hwm_MB`, plus the pre-fit RSS and the absolute peak |
| V-30 | `diag_fitmem.py 30000 vec` | 30k | A, B | `designs` (non-regression) |
| Q-eq | the C12 law of `diag_fitmem.py` at 30k, `LogisticRegression(max_iter=200)` on every column, saving the `to_frame()` numbers | 30k | A, B | byte-identical estimates and SEs |

Acceptance:

- **Equivalence:** Q-eq numbers byte-identical (`tobytes()`), and the unit tests below.
- **Memory:** M-100 B median `designs` at most 2.6 (A: 4.94). M-1M B `hwm_MB` (VmHWM above the
  pre-fit RSS, as `diag_fitmem.py` prints, the "peak memory above the input" of the threshold)
  under 8,000 MB; its pre-fit RSS and absolute peak are recorded (expected about 4-4.5 GB
  resident plus about 6 GB from the fit, on a 15 GB machine). The 30k-100k ladder's 1M
  extrapolation, as X143 computed it, is reported too. V-30 B at most A + 0.05 designs.
- **Time:** M-30 and M-100 B median no slower than A's by more than 5%.
- **Pandas floor:** the new tests and one callable-cap MTP fit run once in scratch venvs with
  pandas 2.2 and 1.5 (the 1.5 venv on Python 3.11 with numpy below 2: pandas 1.5 has no 3.13
  wheels) (CI runs only the locked 3.1.1 and latest); the PR records the result.

## 6. Tests

- In the existing `tests/unit/test_density_ratio*.py` family: `_stacked_design` against
  `np.vstack([np.column_stack([part, h[keep]]) ...])` by `tobytes()`, dtype and shape, with
  `_STACK_ELEMENTS` monkeypatched so blocks are 1, 3 and 7 rows (asserting the block count), one
  and three parts, `keep` a strict subset, `k = 0` and 1, float32 parts, p = 1. A memory test:
  with 16-row blocks, the tracemalloc peak of `_stacked_design` is the design plus two blocks
  plus 1 KB; a second design-sized copy would fail it.
- `tests/unit/test_covariate_frame.py` (new), on an F-order (`from_frame`) and a C-order
  (`subset()`) data:
  - equal to the `frame_like` frame with `assert_frame_equal(check_exact=True)` and
    `to_numpy().tobytes()`, dtypes, index and columns; on polars equal to it too;
  - shares memory with `data.covariates` (`np.shares_memory`);
  - (a) on `_covariate_frame(data)` used directly (no source), `frame.iloc[0, 0] = 1.0` raises
    `ValueError` on every pandas version, and `data.covariates` is byte-unchanged afterwards and
    still writable; (b) through a cached source, the write succeeds on pandas 3 with the base and
    the cached frame unchanged, and raises below pandas 3;
  - a `Rule` whose callable writes `.loc` behaves as (b);
  - two calls of the cached policy source give distinct frames: a column replaced in one is
    absent from the next.
  - A witness callable that reads by label alignment (`h.index`) and by position
    (`h.iloc[:, 0]`), as a `Shift` cap and a `Support` bound, gives the expected per-row values
    on both layouts; a `Rule` and an MSM design function receive the view (`shares_memory`).
- Mutation controls (one-off, recorded in the PR): a block seam off by one row in
  `_stacked_design`; `copy=True` in `_covariate_frame` (caught by `shares_memory`); and the
  `writeable = False` line removed, which write test (a) must catch (without the flag the base
  changes; test (b) cannot, since pandas 3 copies before the write while the parent lives).

## 7. Studies

No result moves (section 2), so no study is regenerated: study moved: none. The PR replays
nothing; the Q-eq cell is the end-to-end check.

## 8. Docs

- `docs/technical-reference/point-treatment-tmle.md`: the memory paragraph that names "the
  classifier density ratio's stacked training copies" says one stacked design.
- The frame a callable receives (a separate shallow frame per call over a read-only view: on
  pandas 3 a write copies first, as before; below pandas 3 a write to existing values raises):
  `docs/user-guide/estimands.md` and `policies.md` where they describe callables, the
  longitudinal policy pages that describe `policy_frame` callables (isolated on pandas 3; below
  it, value writes still reach the shared frame), and the docstrings of `Shift` (callable caps), `Support`, `Rule`, `Stochastic` and
  the MSM `design`/`weights` arguments.
