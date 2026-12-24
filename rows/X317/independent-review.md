# X317 independent review

**Verdict: one major finding, fix in this row. The merged change licenses nothing it should not.**
Reviewed 2026-12-24: cleverly-tmle PR #1309, `git diff b10cc1be8...08edf92f4`, and `plan.md` rev 1 at plans
`246c0e644`. The row's earlier reviews were not read first. One theory question decides the finding, so the plan
and the code are reviewed together.

Counts: 0 blocker, 1 major, 0 minor, 1 nit.

## Findings

### 1. Major: the mean under the all-zero plan reads `experimental` although the study scored it

`src/cleverly/_support_rows.py`, `_structural_rows`, the `targets` of all seven regimen rows. Plan section 1
decides it: "A separately requested all-zero regimen mean is a level and gets its own check, even when
numerically identical to ey_reference."

The two names report one statistic, on every fit and not only on the study laws. `_level_curve`
(`src/cleverly/longitudinal/structural.py:884`) computes L(a) = mu_0 + sum_t c(a_t)' Psi_t phibar_t(a). The coding
c(0) is the zero vector at a binary, a categorical and a dose node. Every added term of the value, the curve, the
gradient and the own term is then zero, and L(0) is `ey_reference` itself. No feature, weight, cluster or split
changes that.

The study scored that statistic. `ey_reference` has a passing primary check and a passing gated calibration cell
(`interval_calibration/<setup>_ey0__correctly_specified`) in each setup of all seven rows: `s2`, `h`, `p`, `m`,
`s3`, `k`, `c`, `s2w` and `s2c`, and again in the repeated study and its five-fold cells. The study's fits also held
the zero plan among their regimens.

Reproduced on nine cross-fitted fits that reach the seven rows (two nodes with and without features, the other
plan as reference, repeated 2 x 11, weighted, three-level, dose with a signed zero, three nodes, clustered with a t
reference and packed). In each one the estimate, standard error, influence curve, status and degrees of
freedom of `ey_regimen[<zero plan>]` equal those of `ey_reference` exactly, and the labels are `experimental` and
`supported`.

What is wrong for a reader:

- One table gives one number two labels.
- The reason says the row "measured only ... not this estimate". It did measure it.
- `docs/examples/model-based-over-time.ipynb` says the study "left the mean score under each plan unchecked", which
  is false for `never`. `structural-dynamic-effects.md` (after the target table), `longitudinal-estimators.md` and
  `reading-output.md` repeat the claim.
- `tests/structural_targets.py` leaves `ey_reference` out of the regimen scores, so the inventory pins the gap.

The error is in the cautious direction: nothing reads `supported` without evidence. It is major because the label
and its stated reason are false, on the plan most fits use as reference.

Smallest fix: declare the all-zero level, with its Wald interval, on the seven rows (`0`, or `dose=0.0`). Let the
inventory score each `ey_reference` check as that level where the setup declares regimens. Add a test that pins the
exact identity on each row, since the declaration rests on it, and correct the four pages. The other direction stays
as it is: a difference such as `01` against `00` equals one blip only when no baseline feature enters, so it is not
identical on every fit of the row and still needs its own check.

### 2. Nit: the second call of `_check_regimens` has no witness

`structural.py`, after `median_estimates`. With the per-split check in place, deleting the final call leaves the
targeted tests green (38 passed), because the combination of checked splits already carries the label. It is a
harmless safeguard. No change is needed.

## Verified, no finding

- **Declarations.** The levels and differences of the seven rows equal the regimen estimands of the study setups in
  `structural_nested_mean_laws.py`, apart from finding 1. All cleverly primaries (61, 29 and 24) and all positive
  properties pass in the three artifacts.
- **Theory.** A passing check of each blip does not license their loaded sum, because the covariances stay
  unchecked. A difference does not license a level, because it cancels the reference curve. Both statements are right,
  and no estimator, curve, variance or remainder changes, so there is no new linear-remainder case.
- **Clustered row.** `contrast` and `level_a` are the only regimen cells of `snmm-clustered-thin` that score an interval in
  that row. The width-only and diagnostic cells license nothing.
- **Target identity.** Plans match by resolved level code, not by name or raw label. The reference is the fit's own.
  Doses match exactly, and a signed zero matches zero.
- **Routes.** The check follows the cluster restamping, reaches each split and the median, and a custom contrast of
  two supported means still reads `experimental`.
- **Mutations.** Dropping the per-split check fails 10 tests, a fixed reference fails 7, and an unnormalized zero dose
  fails 1.
- **Rate sentence.** `kept_conditions` now keeps the structural rate condition on an unmeasured target.
- **Shared tests.** The removed exception set is replaced by an exact two-way check. The two added width entries are
  pinned to the support column. No threshold or floor moved.
- **Nuisance standard.** Nothing in the change reads a learner.

## Checks run

- `test_structural_support.py` and `test_structural_deciding_clusters.py`: 127 passed.
- `test_measured_target_inventory.py -k "structural or G42"`: 16 passed, with the three studies on disk.
