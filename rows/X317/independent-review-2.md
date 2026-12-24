_Independent review of the follow-up fix, 2026-12-24. cleverly-tmle commits `2239d9229ed9...388c1fc5897e`, branch `claude/project-thread-v4r7hq`. The answer below is unedited; the check follows it._

**Verdict — The statistical change is correct. One acceptance-test gap remains.**

**Counts — 0 blocker · 1 major · 0 minor**

## Finding 1 — Major — The clustered row lacks the required identity test

`tests/unit/test_structural_deciding_clusters.py:858–859`

**Failing state.** A cross-fitted `G42.clustered` fit with 200 equal clusters and the all-zero regimen.

The change checks that `ey_regimen[never]` and `ey_reference` have equal support records. It never applies the new exact-identity assertion to this seventh row.

The distinction matters because clustered inference constructs separate loading vectors for the reference and each regimen (`src/cleverly/longitudinal/structural.py:1029–1031`). An error affecting the zero regimen's reported standard error or degrees of freedom could leave both support records equal. For example, two different finite degrees of freedom can both qualify for `wald_t`.

Existing tests independently check loading reconstruction and cluster variance calculations, but they do not establish the complete reported identity on this supported row. The independent review explicitly requested that identity test on every row.

**Confidence — High.**

**Smallest fix.** Apply `_assert_zero_plan_is_the_reference(result, "never")` to the clustered fixtures at lines 831 and 846, including the parametrized cases. Include a clustered case where the zero mean itself receives a finite Student t reference.

## Checks with no finding

- **Theory.** The independent review is right and plan section 1 is wrong about the zero mean. With \(c(0)=0\), the added value, feature-averaging term and coefficient gradient all vanish. Consequently,
  \[
  L(0)=\mu_0,\qquad D_{L(0)}=D_{\mu_0}.
  \]
  This is an algebraic identity under the existing model, independent of the study law or chosen contrast reference.
- **Variance and intervals.** Equal curves and identical working-variance contributions imply equal variances, deciding-cluster counts, critical values and withholding decisions. No inference formula changed.
- **Evidence.** The committed primary and positive calibration records pass for `ey_reference` across the relevant ordinary, repeated and five-fold setups. The inventory correctly excludes the thin-cluster diagnostic `level_n` from gated evidence.
- **Target matching.** The seven declarations correctly add only the zero level. Signed dose zero, categorical reference codes, final visits, reversed differences and unmeasured contrasts retain the intended distinctions.
- **Support propagation.** No incorrect promotion found in the inspected split, median, derived-contrast, band, serialization or summary paths.
- **Documentation.** The changed descriptions and tutorial assertions agree with the corrected target inventory.

## Could not check

Runtime behavior, rendered plots and notebook execution were not independently reproduced. The review used local source, committed artifacts and hand calculations only, as requested. No files were changed and no tests or studies were run.

---

## Check of finding 1

Read at `388c1fc5` by a session that did not write the change. **Confirmed, minor: a missing test, no wrong result.** Fix it before the merge, because
[independent-review.md](independent-review.md) asked for the identity test on each of the seven rows.

- `_assert_zero_plan_is_the_reference` compares the curve, estimate, standard error, status, degrees of freedom and support. All its calls are in
  `tests/unit/test_structural_support.py`, on the six rows without clusters.
- On `G42.clustered`, `tests/unit/test_structural_deciding_clusters.py:858` compares the support records only. The support record does not hold the
  standard error or the degrees of freedom, so an error in either would pass there.
- `_reference_design` (`src/cleverly/longitudinal/structural.py:1005`) does build a separate loading for each level, so the path differs from the other rows.
- The identity itself holds: the first review reproduced it on a clustered fit with a t reference. This check ran no fit.
- **Fix.** Call the same assertion on the clustered fits of both tests, with one case where the zero mean has finite degrees of freedom.
