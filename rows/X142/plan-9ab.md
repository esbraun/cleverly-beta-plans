# X142 9ab plan: the vector point MTP fit's whole designs

Rev 2.1, 2026-12-16 (plan review 1: NOT READY, 1 major, 4 minors, 3 nits; review 2: READY WITH NITS, 2 minors, 3 nits; all taken). Owner: X142. Fix-table entry 9ab (X143-C12d, found by the 9y plan). Comparison
plan under the scaling rules of `external-review/library-audit-2026-12-06/README.md` section 4.
It builds on 9y (cleverly-tmle #1189): the two together bring the vector fit under the line.

## 1. The defect and where it comes from

X143's C12d cell (a binary and a continuous component, two `JointPolicy` shifts, L0 learners)
peaks at 4.31 designs above its frame at 100k x 100 (`diag_fitmem3.out`), about 12.3 GB at
1M x 100 against the 8 GB line. A design is `8 n w` bytes with `w = 357` encoded columns.

The pilot (`9ab-pilot/peak_snapshot.py`: a profile hook that snapshots tracemalloc each time
the traced memory passes its last high by 5%) at 5k x 100 on the 9y branch found, at the peak
(output in `9ab-pilot/snap5k.out`, which also holds the 9y + 9ab run: 4.80 designs traced
become 2.73):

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
is the intermediate as for a scalar (a vector with `missing_as=` is refused as before).
`observed_rows` computes the treatment block per kind and then shares the scalar's level code.
The vector design's column order is `[component block, W, (Z)]`, the order `RowDesign.rows`
builds, so `rows(index)` is byte for byte `counterfactual_design(...)[index]` and
`treatment_design(...)[index]` (review 1 checked binary + continuous, categorical + continuous,
two continuous components, atoms and an intermediate, for `None`, permuted, empty, boolean and
repeated indexes, `block()`, a pickle round trip and F-order covariates). Both methods then
always return a `RowDesign`: their annotations narrow to `-> RowDesign` and their Returns
sections and the `RowDesign` class docstring (the block may be a vector's component block) are
rewritten. Validation is unchanged: a value of the wrong shape (including one value for
everybody, which `component_design` refuses), NaN values, and an intermediate level with no
intermediate raise the same error at the same call; the size-1 broadcast branch is skipped for a
vector only so that `component_design`'s refusal is reached.

**The vector mechanism branch too.** `_point_mechanism_designs` (`_nuisance.py` near 2523) gives a
vector treatment `counterfactual_design` (whole arrays), with a comment citing
`counterfactual_rows`. A vector fit with `delta=` or `intermediate=` therefore holds the
mechanism design, one whole counterfactual design per policy component and a gather during the
missingness or intermediate cross-fit, about 4 designs. The branch is removed, so a vector takes
the scalar's `counterfactual_rows` line. `tests/unit/test_point_vector_coarsened.py`'s controls
mc1 and mc2 slice these designs (`value[:, 1:]`, `np.delete(value, 1, axis=1)`). After the
change `_mechanism_designs` returns a mixed dict (the `"observed"` key an array, the shifted keys
`RowDesign`s), so the mutated lines read every value through `_design_rows(value, None)`
(`_design_rows(value, None)[:, 1:]`, `np.delete(_design_rows(value, None), 1, axis=1)`), which
works on both and is already in `_nuisance`'s globals for the `mutate` recompilation; mc3, which matches the source line, follows the new line.

Consumers: only `_nuisance.py` calls the two methods (near 2520, 2527, 3292, 3328, 3333, 4122,
4125), and everything downstream goes through `_design_rows` or the prediction helpers, which
take any row source (review 1). Of these, 2527 (now also the vector branch), 3292, 3328 and 3333
see a vector; 2520, 4122 and 4125 never do (the foldwise DR-TMLE path refuses a vector first).
`joint_density` and the vector ratio build their own designs.

The memory guard (`_point_memory_scope`) still refuses a budget for a vector treatment; part 3
models what this leaves. Its docstring ("A vector treatment builds every counterfactual design
whole") is rewritten.

## 3. Expected result

| at 30k x 100, `9ab-pilot/vec30.out` (one run each; RSS above the frame) | designs |
| --- | --- |
| main f152f0ce | 4.24 |
| this change alone | 3.95 |
| 9y alone (5901e854) | 4.23 |
| 9y and this change | 2.53 (0.37 of it the 9y fill block, which shrinks with n) |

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
| V-30, V-100 | X143 `diag_fitmem.py <n> vec` (with base and absolute VmHWM, `9ab-pilot/diag_fitmem_abs.py`) | 30k, 100k | A, B x3 | `designs`, `hwm_MB`, fit time (medians) |
| V-1M | the same | 1M | B once | `hwm_MB`, base RSS, absolute VmHWM |
| M-30 | `diag_fitmem.py 30000 mtp` | 30k | A, B | non-regression of the scalar fit |
| Q-eq | the C12d law at 30k, `LogisticRegression(max_iter=200)` on every column | 30k | A, B | byte-identical estimates and SEs |

Acceptance: Q-eq byte-identical; V-100 B median at most 2.6 designs; V-1M `hwm_MB` under
8,000 MB, and the 30k-100k ladder's linear extrapolation to 1M reported beside it (as 9y did);
V-30 and V-100 time within 5% of A; M-30 B within A + 0.05 designs. One extra cell, VD-30: the
C12d law with `delta=` (a missing-outcome indicator) at 30k, A and B, peak `designs`
(non-regression, and the mechanism-branch change shown).

## 6. Tests

`tests/unit/test_counterfactual_row_designs.py` holds the existing `RowDesign` harness; its
`test_a_vector_treatment_gets_its_whole_observed_design` asserts the old array and is replaced.
The harness gains:

- vector cases (binary + continuous and categorical + continuous, with and without an
  intermediate) in `_row_cases`, `_observed_cases` and `_refusing_cases`. The counterfactual
  values differ from the observed components on every row (the continuous component shifted and
  the categorical or binary component set to another level on every row, so a swapped or wrong
  indicator block shows too), and the intermediate level differs from the observed `Z`, so a
  block built from the wrong source shows;
- a vector classifier-route MTP fit and a vector `delta=` + `intermediate=` fit in `FITS`, whose
  whole-fit results the harness compares bitwise with `_materialized` (the fast suite's
  end-to-end check);
- a vector fit in `_backend_fits`, so a process pool pickles the vector `RowDesign`;
- a committed route check that the vector mechanism branch is gone (the bitwise comparison is
  blind to it, since both routes would agree if the branch kept `counterfactual_design`): it spies
  on `_nuisance.cross_fit_predictions` during the vector `delta=` + `intermediate=` fit and asserts
  every shifted `predict_designs` value is a `RowDesign`; the vector fits also join
  `SECONDARY_ROUTES`;
- `test_a_dropped_intermediate_column_is_caught` parametrized over the vector intermediate fit,
  so that control is committed rather than one-off.

`tests/unit/test_point_vector_coarsened.py`'s mc1-mc3 are updated as in section 2.

Mutation controls (one-off, recorded in the PR): the observed component block placed in the
counterfactual `RowDesign`; the vector `level` dropped (now also caught by the committed
parametrized test above); the block order swapped; the vector mechanism branch restored (the
route check must fail).

Targeted runs: `test_counterfactual_row_designs.py`, `test_point_vector_coarsened.py`, every
vector, joint and component module (564 tests on the prototype), and the MTP and policy modules
9y ran.

## 7. Studies

No result moves: study moved: none.

## 8. Docs

`causal_data.py` docstrings of `counterfactual_rows`, `observed_rows` and `RowDesign`; the
`_nuisance.py` mechanism-branch comment (removed with the branch); the memory scope's docstring
in `tmle.py`. `docs/technical-reference/point-treatment-tmle.md`'s memory table does not claim
whole vector designs and needs no edit (review 1).
