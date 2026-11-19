# Design review 3: `learned-rule-ep-declared` under the Fix-3 interval defaults (P1)

Reviewed at cleverly-tmle `f1f30e8c` (origin/main, branch `claude/project-thread-p7j75p`, clean),
after Fix-3 (#712 and its PR 2, the interval-default flip) and K5 (#714, EP sieve reuse) merged.
Read-only on both repos. Scripts are in the session scratchpad. Timings are single-thread on this
container.

## Verdict: fix then pilot (two small fixes, no design change)

The study is still correct under the new defaults. Every interval it gates on comes from
`reported_inference`, which reads the interval the package now reports. That interval is the
range-logit one on every fit the study makes. Every SE ratio, the pilot's R rule and every budget
read the standard error, and Fix-3 leaves the standard error unchanged. No cell, floor, band or
replicate count moves. The shipped `learned-rule-ep` verdicts still hold.

Before the pilot, two cheap changes are needed: a nonzero witness that pins the interval the rows
record (F1), and a fix to the stale "runs after Fix-3 PR 2" text (F4). F2 and F3 should land before
the declared run, and are easiest to fold into the same commit. Findings: 0 blockers, 3 should-fix,
1 stale-text fix, 4 nits, and 1 finding outside the study.

## Answers to the review questions

### 1. Which interval each gated cell reads

| reading | source | under Fix-3 |
| --- | --- | --- |
| `interval_calibration` coverage leg (`nonexc/misspec/optimal__S`, `nonexc/misspec__L`) | `covered` = truth inside `reported_inference(estimate)` endpoints (`learned_rule_ep_declared_properties.py:100-114`), i.e. `plugin_interval`, which is `ci` on an inferential estimate (`schema.py:46-76`) | range-logit interval. `calibration_verdicts` reads the Clopper-Pearson interval of `covered` (`property_verdicts.py:1286-1292`) |
| `interval_calibration` SE-ratio leg | `std_error` = `plugin_std_error` against SD of `estimate - truth` | unchanged: "The standard error, the point estimate and the influence curve do not change" (`docs/technical-reference/inference.md`, Small-sample scale) |
| `optimal__L` (diagnostic) | same row path | range-logit; no verdict |
| `nonexc_S__shrunken_se_control` | SE x 0.70; verdict reads only the SE ratio (`SE_CONTROL_SIDES`, `property_verdicts.py:1294-1297`) | unaffected. Its published `covered` is a symmetric Wald interval (N2) |
| `nonexc_L__validation_rule_control` | `covered` from `reported_inference` via `base.measured` | range-logit. The shipped control reads coverage 0.010 under logit against 0.008 committed, far below 0.92 |
| primaries (`{S,L}_{nonexc,misspec}_2k`) | `_row` (`learned_rule_ep_declared.py:484-502`): `ci_lower/ci_upper` from `reported_inference`, `covered` from them; `performance.py:_cell` reads `covered` for the floor and `std_error` for the SE sanity screen | range-logit coverage. Bias and SE sanity unchanged. `inference_scale="identity"` is the SE's scale, which `validate_replicates` requires for a varying truth (`schema.py:155-161`); correct, but undocumented (F1) |

Smoke at this commit (smoke streams, `check=True`): `interval_scale == "range_logit"` and
`supplies_inference` on `nonexc__S`, `misspec__S`, `optimal__S` (`ey_optimal_rule[learned rule]`
with `treatment_probabilities=`), `nonexc__L`, the validation-rule control, and a primary row.
Values sit at 0.55 to 0.61. The interval's asymmetry, `(hi - psi) - (psi - lo)`, is 0.02 to 0.05
SE at n = 2,000 and about 0.01 SE at n = 16,000. A primary row's endpoints equal
`estimate.plugin_interval`.

No sizing argument assumed a symmetric interval:

- **SE-ratio sizing** (pilot R via `repeated_sizing.calibration_replicates`, `BUDGETED_R` 7,200 at
  ratio 0.97) reads `std_error` and the error SD only. It does not depend on the interval's shape.
  Confirmed.
- **`PRIMARY_REPLICATES` = 2,000** (S6) is a binomial calculation at a true coverage of 0.930
  (`coverage_floor_pass_probability`), so it does not depend on shape either. The input 0.930 is
  an identity-Wald planning figure. Recomputing the shipped study's committed primaries (n =
  2,000, 2,000 reps) under the logit interval gives 0.9445 against 0.944 (`misspecified_limit`)
  and 0.9505 against 0.9505 (`non_exceptional`), a shift of at most +0.0005. The argument is
  steep: the joint pass of four is 0.944 at 0.930, 0.914 at 0.929 and 0.873 at 0.928. A 0.0005
  shift therefore matters little, and the shipped primaries sit 0.014 to 0.020 above the planning
  value. No change, but the comment should say this (N1).
- **The 16,000-row coverage band** (0.92 to 0.98) moves by at most 0.0007 on the shipped cells
  (below).

### 2. Clustered or unclustered

No `id=` anywhere (`base.fit`, `optimal_estimator`, `paired_fit`). At n = 2,000 `n_clusters ==
n`, so `_range_scale` applies (`inference/influence.py:1372-1392`). The rule is the same for all
three laws, the optimal value, the paired limit-rule fit and the control. None of them behaves
differently. Binary Y means `outcome_family` is not gaussian, so the skew-widened t does not
apply. MOVER is not involved either, because every estimand is a level.

### 3. The shipped `learned-rule-ep` verdicts

The shipped study was not regenerated. `tests/canonical/interval-audit-screen.csv:86` screens it
`neutral`: 5 candidate groups, all 5 moved, max coverage change 0.000694, no flips, no crossings.
Its committed rows stay the record of the identity interval (`interval_audit.py` module
docstring). My recompute of every cell, reporting cells included, under the shipped logit rule
gives: positives at 16,000 change by at most 0.0007 (0.9506 to 0.9513, 0.9539 unchanged, 0.9468
to 0.9465), shrunken and noise controls by at most 0.0006, and `exceptional__n2000` (reporting)
by 0.0013. No verdict moves. The T51 SE ratios that this study's red-cell readings compare with do
not depend on the interval at all.

K5 changed both of the shipped study's recorded `src` hashes (`ep.py`, `_rule_learners.py`), and
no ledger row records it (X1). This is not a verdict problem: K5 claims bitwise equality, and
`tests/unit/test_ep_sieve_reuse.py` carries the witnesses.

### 4. Stale text

See F4. Elsewhere, the design test, the regenerate docstring and the reader docs
(`point-treatment-tmle.md:1807`, `roadmap.md:1679`) say nothing about Fix-3 and stay correct.

### 5. Seeds, harness, cost

- **Seeds.** `SEED` 20261491 and `RESAMPLING_SEED` 20261492 appear in no other study. Property,
  pilot and smoke streams are labelled apart, and the primary fold seed has its own label arity
  (`"fold_partition", "primary", cell, r`). The design test passes its disjointness check. Fix-3
  and K5 touch no seed.
- **Harness after K5.** K5 rewired `ep_fold_curve` (`FitState`, `SieveDesigns`) but left the
  `fit_fold_rule(..., fold=...)` call alone (`_rule_learners.py:722`), so the recorder still
  patches the function the fit calls. Verified replicates at n = 16,000 on the smoke stream
  (`nonexc__S` r=0, `nonexc__L` r=0) refit every fold's rule and matched on every row and grid
  point. Unverified replicates matched the recorded rule on every validation row. Both the fit
  and `verify` go through the post-K5 code, so the comparison stays meaningful.
- **Design tests.** `tests/unit/test_learned_rule_ep_declared_design.py`: 18 passed and 1 skipped
  (the pilot CSV does not exist yet) in 3.4 s.
- **Cost.** `run_cpu_hours()` = 211.0 and `pilot_cpu_hours()` = 48.9. Timings at this commit,
  n = 16,000: `S` 2.2 s unverified and 4.1 s verified (with the pair); `L` 25.7 s unverified and
  51.0 s verified. The pilot verifies every draw: 3 x 1,400 x 4.1 + 2 x 1,400 x 51 is about 44.5
  CPU-h, consistent with 48.9. The run comes to about 150 to 160 CPU-h at these timings, so 211
  is conservative (N3). The committed `SMOKE_TIMINGS` stay inside the 1.5x gate.

## Findings

### F1 (should-fix, before the pilot): no witness pins the interval the rows record

The study was held for Fix-3 because `covered` should read the range-logit interval. Nothing in
the design test checks that it does. If a later default change or a row-path edit reverted it,
the run would gate on a different interval without any failure. The rerun of `learned-rule-arms`
under the shipped interval carries exactly this witness (`tests/unit/test_learned_rule_arms_harness.py:364-374`).

Fix: add to `tests/unit/test_learned_rule_ep_declared_design.py`, in the
`learned_rule_ep_declared_fit` xdist group and reusing `small_fit()`:

```python
@pytest.mark.xdist_group("learned_rule_ep_declared_fit")
def test_the_rows_record_the_range_logit_interval() -> None:
    """Fix-3: coverage reads the package's logit interval of this bounded mean; SE unchanged."""
    frame, seed, fitted = small_fit()
    estimate = fitted.result.estimates[study.ESTIMAND]
    assert estimate.interval_scale == "range_logit" and estimate.supplies_inference
    row = properties._base_row("nonexc__S", "positive", 0, 1, len(frame), fitted.truth.truth, estimate)
    low, high = estimate.plugin_interval
    assert row["std_error"] == estimate.plugin_std_error
    # A nonzero witness: the identity interval would be symmetric about the estimate.
    assert high - estimate.psi != pytest.approx(estimate.psi - low, rel=1e-6)
    primary = study._row("S_nonexc_2k", 0, len(frame), fitted.truth.truth, estimate)
    assert (primary["ci_lower"], primary["ci_upper"]) == (low, high)
    assert primary["inference_scale"] == "identity"
```

Add one fast assertion on the optimal path as well: `optimal_estimator(...)` at n = 2,000 gives
`interval_scale == "range_logit"`. That path costs about 1 s. Show the test failing by mutation:
patch `reported_inference` to return `psi +/- 1.96 se`.

Also add the comment `learned_rule_arms.py:331-335` carries to `_row` at
`learned_rule_ep_declared.py:498`: `inference_scale` is the scale of `std_error` and
`inference_estimate`; the package forms this bounded mean's interval on the logit scale
(`interval_scale == "range_logit"`), and `ci_lower`, `ci_upper` and `covered` record that
interval.

### F2 (should-fix, before the declared run): a withheld interval would count as uncovered

`measured` stops on a non-finite `psi` or SE (`learned_rule_ep_declared.py:387-388`), but not on
a withheld interval. Since Fix-3, a bounded mean whose arm cell holds one outcome value, or whose
estimate is on or outside (0, 1), takes `constant_arm_cell_plugin` or `out_of_range_plugin`. Its
`plugin_interval` is then `(nan, nan)` while `plugin_std_error` stays finite. On a property row,
`int(low <= truth <= high)` becomes 0 and nothing validates it, so the replicate would be counted
silently as a miss. On a primary row, `validate_replicates` would reject the whole file at the end
of the run (`ci_lower <= ci_upper` is False on NaN). At these laws and sizes the chance is
negligible, with values near 0.57 and about 800 rows per arm cell even at n = 2,000. The guard is
one line, and rule L4 already states the principle.

Fix: in `measured` (`learned_rule_ep_declared.py:386-388`) and after `study.control(...)` in
`_replicate` (`learned_rule_ep_declared_properties.py:121-131`), raise as rule L4 does:

```python
low, high = estimate.plugin_interval
if not (estimate.supplies_inference and np.isfinite(low) and np.isfinite(high)):
    raise RuntimeError(f"a withheld interval ({estimate.inference}) (rule L4): {estimate}")
```

`estimate.inference` holds the estimate's status (`ParameterEstimate.supplies_inference` reads it,
`inference/influence.py:1856-1862`).

### F3 (should-fix, before the declared run): the record omits the module that forms `covered`

`STUDY.modules` (`learned_rule_ep_declared.py:178-194`) lists `estimators/ep.py` and
`estimators/tmle.py`, but not `src/cleverly/inference/influence.py`, which holds `_range_scale`
and the logit interval. Every gated coverage reads that interval, and the module has just changed
in a way that determines results. `test_study_provenance` gates only `tests/` modules, so nothing
fails. Projection-compositions added the same file under its N4.

Fix: add `"src/cleverly/inference/influence.py"` to `modules`.

### F4 (stale text, before the pilot): "runs after Fix-3 PR 2 merges"

`learned_rule_ep_declared.py:24` reads "The study runs after Fix-3 PR 2 merges (plan section 7)."
Fix-3 PR 2 and PR 3 are on main. Replace it with: "Fix-3 PR 2 is on main: the package forms the
interval of every value this study estimates, an unclustered mean of a binary outcome, on the
logit scale (`interval_scale == "range_logit"`), and `covered` reads that interval. The standard
error, and with it every SE ratio and the pilot's R, does not depend on the interval." In the
plan, update 5.2's last paragraph and 5.3's "after Fix-3 PR 2" in the same way, and the last
`progress.md` line ("Next: ... after Fix-3's interval-default PR").

### N1 (nit): `PRIMARY_REPLICATES` comment

`learned_rule_ep_declared.py:77-79`: add that 0.930 is an identity-Wald planning coverage. The
logit interval moves the shipped primaries' coverage by at most +0.0005 (0.944 to 0.9445; 0.9505
unchanged). The joint pass is steep below 0.930 (0.873 at 0.928), and the shipped primaries read
0.944 and 0.9505. No number changes.

### N2 (nit): the shrunken control publishes a Wald `covered`

`learned_rule_ep_declared_properties.py:178-187` rebuilds `covered` as `|error| <= z * 0.7 se`, a
symmetric interval, while the positives record the logit interval. The verdict reads only the SE
ratio, and the shared `calibration_controls` does the same (`property_verdicts.py:1154-1161`), so
nothing is gated on it. Add a one-line comment saying the control's coverage is the Wald interval
at the shrunken SE and is not read. Alternatively, build it on the logit scale with
`expit(logit(psi) +/- z * 0.7 se / (psi (1 - psi)))` if the evidence page will quote it.

### N3 (nit): `run_cpu_hours` counts verification twice

`SECONDS` comes from a three-draw smoke whose first draw is verified, so the verified share is
already 1/3. `run_cpu_hours` adds `(0.3|0.5)/25` on top (`learned_rule_ep_declared.py:569-572`).
With unverified seconds measured at this commit (S 2.2, L 25.7; verified 4.1 and 51.0), the run
comes to about 150 to 160 CPU-h, not 211. The figure errs high, so queueing is safe. Optionally
refresh `SMOKE_TIMINGS` with `--property-smoke 3 --write-timings` at the declaration commit,
since K5 has landed.

### N4 (nit, registration checklist): the screen and the evidence page

When the study registers, `interval-audit-screen.csv` needs its row
(`python -m tests.studies.evidence.interval_audit --screen`). Its rows already carry the shipped
interval, so it should screen `neutral` with no moved groups. The method-evidence page should say
that coverage reads the logit interval, and that the shipped `learned-rule-ep` rows, which this
study is compared with, were written under the identity interval and screen neutral (max coverage
change 0.0007).

### X1 (outside this study): K5 left no ledger row for the shipped EP studies

K5 changed `src/cleverly/estimators/ep.py` and `src/cleverly/interventions/_rule_learners.py`.
Both are recorded in `tests/canonical/learned_rule_ep/manifest.json` (and `ep.py` in `ep-cate`'s).
`tests/canonical/provenance-revisions.md` has no K5 entry. CLAUDE.md asks for a result-neutral
declaration there rather than a silent hash drift. Owner: K5/X106. Fix: add the
`learned-rule-ep` and `ep-cate` rows (recorded hash, current hash, "result-neutral: X106 K5
reuses the sieve family's design and debiasing inputs across sizes; bitwise witnesses in
`tests/unit/test_ep_sieve_reuse.py`"). Nothing about this study depends on it.

## What does not need to change

Laws, cells, arms, bands, the coverage floor, `BUDGETED_R`, the pilot draws (1,400), the pilot's
R rule at family pass 0.975 per arm, `PRIMARY_REPLICATES`, `DIAGNOSTIC_REPLICATES`, the red-cell
readings, the streams and `VERIFY_EVERY`. The pilot can run as soon as F1 and F4 land. F2 and F3
can go in the same commit and must be in before the declaration commit.
