# X142 9ab plan: the vector point MTP fit's whole designs

Rev 1, 2026-12-16. Owner: X142. Fix-table entry 9ab (X143-C12d, found by the 9y plan). Comparison
plan under the scaling rules of `external-review/library-audit-2026-12-06/README.md` section 4.
It builds on 9y (cleverly-tmle #1189): the two together bring the vector fit under the line.

## 1. The defect and where it comes from

X143's C12d cell (a binary and a continuous component, two `JointPolicy` shifts, L0 learners)
peaks at 4.31 designs above its frame at 100k x 100 (`diag_fitmem3.out`), about 12.3 GB at
1M x 100 against the 8 GB line. A design is `8 n w` bytes with `w = 357` encoded columns.

The pilot (`9ab-pilot/peak_snapshot.py`: a profile hook that snapshots tracemalloc each time
the traced memory passes its last high by 5%) at 5k x 100 on the 9y branch found, at the peak:

| what is live | designs |
| --- | --- |
| the outcome regression's counterfactual designs, one whole `[component design, W]` copy per policy (`CausalData.counterfactual_rows`, `_nuisance.py` near 3333) | 2.0 |
| the whole observed design (`CausalData.observed_rows`, near 3292) | 1.0 |
| one fold's training gather of it (`_design_rows`) | 0.9 |

A scalar treatment gets a `RowDesign` from both calls, which holds the treatment block and a
reference to the covariates and builds the rows a fold asks for (X136). A vector treatment was
given the whole matrix instead (`causal_data.py`, "A vector treatment gets the full design
itself: its component block is checked against the whole sample, and its fits are small").
Neither reason holds now: the validation runs in `_counterfactual_blocks` before any design is
returned, whatever is returned, and C12d shows the fits are not small.

## 2. The change (value-preserving)

`counterfactual_rows` and `observed_rows` return a `RowDesign` for a vector treatment too:
`RowDesign(component block, covariates, level)`, where the component block is
`component_design(assigned)` (counterfactual) or `component_design()` (observed), and the level
is the intermediate as for a scalar (a vector with `missing_as=` is refused as before). The
vector design's column order is `[component block, W, (Z)]`, the order `RowDesign.rows` builds,
so `rows(index)` is byte for byte `counterfactual_design(...)[index]` and
`treatment_design(...)[index]` (the property `RowDesign` already guarantees for a scalar). The
docstrings that say a vector gets the full design are rewritten.

Consumers: every caller of the two methods (`_nuisance.py` near 2520, 2527, 3292, 3328, 3333,
4122, 4125) already takes a `Design` (array or row source) through `_design_rows` and the
companion predictor, which handle both. `longitudinal/sequential.py:4006` asserts an array but
builds its own design, not through these methods. A single value for everybody keeps the whole
`n x d` component block (no broadcast row, unlike a scalar's): it is `d` columns, not a design.

The memory guard (`_point_memory_scope`) still refuses a budget for a vector treatment; part 3
models what this leaves.

## 3. Expected result

| at 30k x 100, `diag_fitmem.py 30000 vec` (RSS above the frame) | designs |
| --- | --- |
| main | 4.24 |
| this change alone | 3.94 |
| 9y alone | 4.23 |
| 9y and this change | 2.55 (0.37 of it the 9y fill block, which shrinks with n) |

At 1M that is about 2.2 designs, about 6.3 GB, under the 8 GB line. The remaining peak is the
classifier ratio's stacked design (1.8 designs), which 9y leaves as the method's own matrix.

## 4. Alternatives considered

- Predict the counterfactual designs in chunks but keep them whole: the whole designs are the
  memory; chunking the prediction does not free them.
- Keep the full design and drop it after the outcome fit: the TMLE step and the band read the
  counterfactual predictions, not the designs, but the designs are held in the `designs` dict
  through the cross-fit, which is the peak; building rows on demand is the existing mechanism
  for exactly this.

## 5. Measurements and acceptance

On an idle 4-core machine; A = main at the PR's base with 9y merged (or the 9y branch if it has
not merged), B = this branch.

| cell | entry | n | runs | measure |
| --- | --- | --- | --- | --- |
| V-30, V-100 | X143 `diag_fitmem.py <n> vec` (with base and absolute VmHWM, `9y-measurements/diag_fitmem_abs.py`) | 30k, 100k | A, B x3 | `designs`, `hwm_MB`, fit time (medians) |
| V-1M | the same | 1M | B once | `hwm_MB`, base RSS, absolute VmHWM |
| M-30 | `diag_fitmem.py 30000 mtp` | 30k | A, B | non-regression of the scalar fit |
| Q-eq | the C12d law at 30k, `LogisticRegression(max_iter=200)` on every column | 30k | A, B | byte-identical estimates and SEs |

Acceptance: Q-eq byte-identical; V-100 B median at most 2.6 designs; V-1M `hwm_MB` under
8,000 MB; V-30 and V-100 time within 5% of A; M-30 B within A + 0.05 designs.

## 6. Tests

- In `tests/unit/test_counterfactual_rows.py` (or the existing `RowDesign` test module): for a
  vector treatment with a continuous component, with and without an intermediate, `rows(index)`
  of `counterfactual_rows(value)` and `observed_rows()` against `counterfactual_design(value)
  [index]` and `treatment_design()[index]` by `tobytes()`, dtype and shape, for `index` None, a
  permutation and an empty array; the return is a `RowDesign`, and it shares memory with
  `data.covariates` (no copy).
- A bad component value is refused at `counterfactual_rows` with the same error as before.
- Mutation control (one-off, in the PR): swap the order of the component and covariate blocks in
  the vector `RowDesign`; the bitwise test must fail.
- Targeted runs: every vector, joint and component test module (564 tests on the prototype),
  and the MTP and policy modules 9y ran.

## 7. Studies

No result moves: study moved: none.

## 8. Docs

`causal_data.py` docstrings of `counterfactual_rows` and `observed_rows`; the memory scope's
docstring in `tmle.py` ("A vector treatment builds every counterfactual design whole") and the
matching row of `docs/technical-reference/point-treatment-tmle.md`'s memory table, if it says so.
