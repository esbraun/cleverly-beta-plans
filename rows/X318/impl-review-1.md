# X318 implementation review 1

**Verdict: merge after fixes.** No other review round is needed if the fixes stay within the lines named here.

Diff `6a08da3d...e3dfc2ad`, plan rev 4. Counts: 0 blockers, 3 majors, 3 minors, 1 nit.

All runs used an extracted copy of `e3dfc2ad` (and of `6a08da3d` as the base), one process, no full suite.

## Verified, no finding

- **Loadings.** Own script on the three-node weighted clustered fit. Gradients came from numerical differences of the plain
  functionals, own terms from their definitions. `H_i' x_i` equals the first-order curve to 3e-11 or better for all 15 estimates.
- **`d`.** A Bell-McCaffrey matrix computation from plan section 2 equals the shipped value to at least 10 digits for all 15 (blips,
  reference mean, levels, regimen contrasts), and the reported df follows the rule (40.65 and 40.77 read the normal reference).
- **Nonlinear contrast.** The ratio of two levels reads 29.8562 against 29.8562 by hand. With 11 splits it reads 8.6262, the
  smallest of the splits' hand-computed values (8.6262 to 8.6993), so each split uses its own gradient and record.
- **A split that is withheld alone.** With one of 11 split records forced to `d = 1`, the median contrast is withheld with no df, also
  under a log transform.
- **Bypasses.** `simultaneous_bands` refuses a thin estimate. `_bands` reads the restamped df. The result has no joint test on a t of
  its inputs, and replicate weights are refused at fit. A withheld input stays withheld even where the thin noise
  cancels. A loaded result keeps its record. `check_model` refuses on the fit's status and on a withheld tested contrast, and no
  longer on an untested blip.
- **Unchanged dense numbers.** The first 60 `calibration_s2c` draws, 480 study rows, are identical on base and branch. The smallest `d`
  over 120 draws is 161, so no `s2c` estimate can cross the switch there.
- **Mutations.** 12 run on the new test file, 11 fail it: level own term, split index, unweighted `Sigma`, no withholding in `contrast()`,
  design-only `D`, untransposed Jacobian, contrast sign, `check_model` skipping contrasts, no withholding in the stamp, repeated
  names, singleton gate. The survivor, the status guard in `smooth_contrast`, is redundant for the SNMM: a fit withheld as a whole has no
  record, and a withheld status is never replaced. The unmutated file passes (62 tests).
- **Decision (a)** is sound for the reference itself: a singleton-cluster fit keeps the unclustered skew-t. See M1 and m2 for its edges.
- **Decision (b)** is sound. The two callbacks of `median_derived` are exclusive and the other callers are untouched.
- **Decision (c)** is sound. The docstring states the condition, and the approximation is not claimed at a higher thin share.
- **Closed form.** Zero, subnormal (1e-320) and tiny shares, one cluster and no cluster behave as documented. m3 covers non-finite shares.
- **Dropped features.** Fits with an intercept-only node and with a node-1 feature give offsets and counts that are right.
- **Plots, assessment, refuters, save.** They behave as plan section 6 says, and no sweep or matrix exemption was added.
- **Nuisances.** The diff reads no learner class and does not depend on `learner_family`.
- **Python 3.11 to 3.13.** No finding. `itertools.pairwise` is in 3.10.

## Majors

**M1. The thin-cell warning describes a reference that a singleton-cluster fit does not use.**
`src/cleverly/longitudinal/structural.py:2098` (`clustered=prepared.cluster is not None`), text at `:4274`.
Input: 1,000 clusters of one row, eight thin rows, `id=` passed. The warning says that the intervals "read a t distribution sized by the
clusters that decide them". That fit has `reference_design is None` and `reference_df is None`, and reads the unclustered skew-t.
Decision (a) made the gate `n_clusters < n` and the warning was not given the same gate.
Fix: pass `clustered=parts[0].reference_design is not None`, and assert the sentence is absent in
`test_clusters_of_one_row_keep_the_reference_of_the_unclustered_fit`. No other reader of `cluster is not None` in the diff makes this claim.

**M2. The status text states a cause that can be false.**
`src/cleverly/_inference_status.py`, `plain_reason` of `few_deciding_clusters_plugin`: "The rows that identify it sit in one or two clusters".
The rule is `K_e < 3`, an effective count, so uneven clusters withhold an estimate that three or more clusters inform. Input: 60
clusters of 50 rows with thin rows (5, 5, 1) in three clusters. Both thin blips are withheld at `d` of 1.55 to 1.59, and the summary tells the
user that their rows sit in one or two clusters.
Fix: "One or two clusters carry most of what identifies it", and add the (5, 5, 1) fit to the withholding tests. The long `reason` and the
`inference.md` row are correct ("decide", "such as").

**M3. The planned "unchanged" test on `s2c` draws is missing.**
Plan section 4 asks that 20 committed `s2c` draws give every number bit for bit. Plan section 5 rests on it for not rerunning
`structural-nested-mean`. `test_a_dense_fit_keeps_every_number` uses another law, and its reference is the new code with
`deciding_clusters_df` patched to `inf`, so it cannot see a change outside that function.
The claim itself is true (see the base comparison above). The literal test cannot pass, because the committed standard errors
predate X231: they differ from today's by up to 4e-5, on base and branch alike. The estimates and coverage flags are equal.
Fix: on 20 `calibration_s2c` draws, assert that every estimate has `reference_df is None` and a deciding count of 40 or more, and that `estimate`
and `covered` equal the committed rows with a rounding tolerance. State the standard-error exception in the test.

## Minors

**m1. `contrast()` documents the old behaviour.** `structural.py:4732`: "with the inference status of the selected estimates". A contrast of two
shown levels can now be withheld on its own (the branch's own test shows it), and it reads its own df. The class Notes near `:1803` describe the
reference of an unclustered binary fit and say nothing of the clustered one. Fix: one sentence in each. The same pattern in
`smooth_contrast` is already qualified by its `reference_of` paragraph.

**m2. A zero-weight row is not inert at the singleton boundary.** `structural.py:3119` compares `n_clusters` with `n`, which count
zero-weight rows. Input: 1,000 singleton clusters, plus a copy of row 1 at weight 0 with the same `id`. The first blip's interval goes
from (0.806, 3.196) to (1.080, 3.127), because the fit then reads as clustered. Plan section 2 says that such a row stays inert.
`ParameterEstimate` reads the same `n_clusters < n` comparison (`influence.py:2311, 2332`), so the break predates this row in kind.
Fix: state the exception where decision (a) is documented. Changing the estimate's own rule belongs to another row.

**m3. A non-finite share fails open.** `cluster.py`, `deciding_clusters_df`: `[nan, 1, 1, 1, 1]` returns 3.0, because `values > 0` drops the NaN,
and `[inf, 1, 1]` returns `nan`. `ClusterReference` reads a non-finite count as "use the design", so a `nan` gives the normal reference.
No fit was found that reaches this, because the data are validated as finite. The function is public. Fix: raise `ValueError` on a
non-finite share, with a one-line test.

## Nit

**n1.** `test_a_repeated_fit_reads_the_smallest_count_of_its_splits_and_survives_a_save` compares recomputed values after a load with `==`
(`deciding_df` and `ci`). Array alignment can move the last bit of a BLAS or SIMD sum. Use `pytest.approx(rel=1e-12)`.

## Remediation (row thread, 2026-12-23)

| finding | answer |
| --- | --- |
| M1 | fixed: the warning reads `parts[0].reference_design is not None`, asserted in the singleton test |
| M2 | fixed with the reviewer's wording. The (5, 5, 1) panel is `test_three_uneven_clusters_can_count_as_fewer_than_three` |
| M3 | fixed: `test_the_clustered_cells_keep_their_committed_numbers` in `test_structural_nested_mean_design.py`: 20 draws, normal reference, a count above 100, the committed estimates and coverage flags, and standard errors within 1e-4 |
| m1 | fixed in the class Notes and the `contrast()` docstring |
| m2 | documented where the rule is applied. The estimate's own comparison is older than this row |
| m3 | fixed: a non-finite share raises `ValueError` |
| n1 | fixed: `pytest.approx(rel=1e-10)` |

The memory guard was refitted after this review: 13 traced and 3 resident clustered records rerun, 6 records added. The fit
now skips a band reading where the fit built no band (three "giant" cells), because those readings set the ratio
that the linear program minimizes. `STRUCTURAL_FACTOR` moves from 1.75 to 2.0. The study's design review checks this delta.
