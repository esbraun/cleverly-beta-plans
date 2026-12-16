# X142 9y plan: the point MTP fit's classifier-ratio memory

Rev 1, 2026-12-16. Owner: X142. Fix-table entry 9y (X143-C12). Comparison plan under the scaling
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

So two copies are avoidable: the stacking temporaries and the frame copy. The stacked design
itself is the classifier's training matrix (the method: a learner needs it as one matrix).

## 2. The change (value-preserving)

**A. The stacked design in place.** `_stacked_design(parts, h, keep)` in `density_ratio.py`
allocates the `(k * len(parts), t + p)` design once (dtype `np.result_type(*parts, h)`, as
`vstack` gives) and fills it: each block's treatment columns from its part, and its history rows
from `h[keep[s:e]]` in row blocks of `max(1, _STACK_ELEMENTS // p)` rows, `_STACK_ELEMENTS =
1 << 22` (32 MB at most a block). The design is byte-identical to the `vstack` it replaces.
The steps path (`np.vstack(columns)` of the step columns) is untouched: those are a few columns.

**B. The policy frame without a copy.** A new `CausalData.covariate_frame()` returns the
covariates as a dataframe in the data's backend. On pandas it is
`pd.DataFrame(view, columns=covariate_names, copy=False)` over a read-only view of
`data.covariates`: no `n x p` copy, the same float64 values, names and RangeIndex as the
`frame_like` frame it replaces. Other backends (polars) keep the `frame_like` copy. The twelve
sites that build the whole-covariate policy frame through
`lazy_frame(lambda: data.frame_like({name: data.covariates[:, j] ...}))` (six in
`interventions/policy.py`, and `_nuisance.py`, `_tuned_policies.py`, `_band_placebo.py`,
`refute.py` (two), `_simulated_confounding_request.py`), and the frame builder in
`interventions/base.py`, call it. The `frame_with(extra)` builders, which add vector components
and so need a new frame, keep their path.

The view is read-only: a policy callable that writes into the frame it is given now raises
numpy's read-only error on pandas below 3 (on pandas 3, copy-on-write copies on write, as
before). Such a callable already corrupted the frame every other policy read, since the frame is
built once and shared; a read-only view makes that visible instead. The docstring of
`covariate_frame` and the policy pages that describe the frame a callable receives say so.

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
the same diagnostic (`diag_fitmem.py 30000 vec`, C12d) is unchanged at 4.27 designs: its peak is
after the ratio fits (4.16 traced), in the vector route's whole counterfactual designs, which
`_point_memory_scope` already names. 9y covers only the point MTP; the vector peak is recorded
as a new fix-table entry for X142 (9ab), planned with part 3, since that is where vector
treatments are modelled.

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
| M-30, M-100 | X143 `diag_fitmem.py <n> mtp` | 30k, 100k | A, B, B, A | RSS designs, VmHWM, fit time |
| M-1M | the same | 1M | B once (A would need about 14 GB) | VmHWM in GB |
| V-30 | `diag_fitmem.py 30000 vec` | 30k | A, B | designs (non-regression) |
| Q-eq | X143's C12 fit (`diag_fitmem.py` law) at 30k with `LogisticRegression(max_iter=200)` on every column, saving `to_frame()` numbers | 30k | A, B | byte-identical estimates and SEs |
| S-eq | `_stacked_design` against the `vstack` reference | unit | test | bytes |

Acceptance:

- **Equivalence:** Q-eq numbers byte-identical (`tobytes()`), and the unit tests below.
- **Memory:** M-100 B at most 2.6 designs (A: 4.94); M-1M B VmHWM under 8 GB; V-30 B at most
  A + 0.05 designs.
- **Time:** M-30 and M-100 B no slower than A by more than 5% (ratio of means).

## 6. Tests

- `tests/unit/test_density_ratio_stack.py` (new): `_stacked_design` against
  `np.vstack([np.column_stack([part, h[keep]]) ...])` by `tobytes()`, dtype and shape, with
  `_STACK_ELEMENTS` monkeypatched so blocks are 1, 3 and 7 rows (asserting the block count), one
  and three parts, `keep` a strict subset, `k = 0` and 1, float32 parts, p = 1.
- A memory test: with 16-row blocks, the tracemalloc peak of `_stacked_design` is the design plus
  two blocks plus 1 KB; a second design-sized copy would fail it.
- `tests/unit/test_covariate_frame.py` (new): on pandas, `covariate_frame()` equals the
  `frame_like` frame (`pandas.testing.assert_frame_equal`, dtypes and index), shares memory with
  `data.covariates` (`np.shares_memory`), and rejects in-place writes to the array behind it; on
  polars it equals the `frame_like` frame. A policy whose callable reads covariates (a `Shift`
  with a callable cap, a callable `Support`) gives the same estimates through the classifier
  route as before (exact equality against a pinned run built with the old frame in the test).
- Mutation controls (one-off, recorded in the PR): a block seam off by one row in
  `_stacked_design`, and `covariate_frame` with `copy=True`, which the memory assertion of the
  covariate frame test must catch (`shares_memory` false).

## 7. Studies

No result moves (section 2), so no study is regenerated: study moved: none. The PR replays
nothing; the Q-eq cell is the end-to-end check.

## 8. Docs

The memory paragraph of `docs/technical-reference/point-treatment-tmle.md` that names "the
classifier density ratio's stacked training copies" is updated to one stacked design, and the
policy pages that say what frame a callable receives note that it is read-only.
