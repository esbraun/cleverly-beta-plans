Verdict: **amend then implement**

# X239 plan review 1

Plan rev 1, plans commit `b70a7595`. Code read at main `4940e26b`, `x221ref` `16e88466` and
`origin/audit/x217` `7c274e03`. "Merged tree" is `git merge-tree` of the last two
(`228c3b37`, no conflict), exported to scratch. All runs used it.

Counts: blocker 1, major 3, minor 7, nit 1.

The design (one mechanism, a check per estimate, a study of every arm functional) is right. The
study's nuisances and the point where the check runs must change first.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Cited lines `_support_rows.py:2262`, `tmle.py:1402`, `_arm_leverage.py:787`, `evidence.md:385`, `scope-and-refusals.md:1323`, `data-design.md:322`, `point-treatment-tmle.md:271` | correct at main |
| X221 and X217 merge without a conflict | correct |
| The study scores two contrasts of the ordinary fit (`TMLE_NAMES`, `cleverly_rows`) | correct |
| All estimates experimental at n = 2,000, all 5 and 9 supported at 3,000 and above, `ratio()` and `contrast()` too | reproduced with `pilot/labels.py`: 0 of 20, then 20 of 20 |
| Request invariance; `ratio()` equals `rr` and `or`; `contrast()` rebuilds the ATE to 1e-12; relabelling moves 2e-8 | reproduced with `why.py` and `equiv.py`: 0, 0, 1.9e-12, 2.2e-8. The guarded relabelling moves 1.1e-7 |
| The codes are high 0, low 1, mid 2, so `mid vs high` is (2, 0) | correct (`data.arm_label`) |
| Influence curves, delta method, product remainder, "not of the linear-remainder form" | correct: `guard=()` fits no reduced regression |
| Pilot calibration at n = 3,000 | reproduced on fresh seeds, R = 1,500: coverage 0.945 to 0.960, SE ratio 0.987 to 1.017 |
| R = 6,000 passes jointly | reproduced on my draws: 1.00 calibrated, 0.9975 plug-in (R = 2,400: 0.83 and 0.61). It holds only for the saturated design (finding 1) |
| Cost about 25 CPU-minutes | agrees: 248 CPU-seconds for 3,000 replicate-laws, so about 22 minutes for 16,000 |
| "A check at the end would be erased by the restamp" | wrong in effect, finding 2 |
| "X221's existing declarations keep their form", no other row moves | the labels of `G11.nodes4` move, finding 4 |
| Guarded study: "every arm functional was scored" | wrong for `low vs mid`, finding 3 |
| Section 6, nothing added to plots or assessment | correct. The E-value (`evalue.py:1239`) combines the ATE's and the ratio's records, so it needs both supported, not the ratio's alone |

## Findings

### 1. Blocker: with saturated nuisances the targeting step does nothing, so the study cannot see it

W has three levels. A saturated outcome regression fitted on the same rows already solves the armwise
score, because the composite weight is constant in each (A, W) cell. The fluctuation is then zero,
apart from the `C=1e6` penalty. Every gated cell would pass with the fluctuation deleted. The study
would calibrate the nonparametric plug-in and declare the TMLE's targets from it.

Evidence, 20 draws a law at n = 3,000 (script A):

| nuisances | largest \|targeted - plug-in\| / SE, binary, three arms | largest \|epsilon\| |
| --- | --- | --- |
| saturated (the plan) | 0.012, 0.016 | 1.6e-4, 1.8e-4 |
| law tables (the parent study) | 1.84, 2.40 | 2.5e-2, 2.7e-2 |

No planned control removes the targeting. Section 4 test 6 checks it at one exact law, not its interval.

**Fix.**
- Gate an arm in which the fluctuation moves the estimate. The parent study's law tables work. So does
  a correctly specified regression that is not saturated.
- Add an `untargeted` control on the same draws. With law tables the plug-in's SE ratio is 4.9 to 11.2
  (script B, R = 1,500), so the control fails clearly.
- Have the design test assert that the median \|targeted - plug-in\| / SE exceeds a declared floor.
- Keep the saturated arm as a second arm if wanted. It answers "estimated nuisances".
- Pilot and size the new arm again. With law tables the three-arm contrasts read SE ratio 0.974 to 0.976
  at R = 1,500, lower than the saturated pilot, so the 1.00 pass probability does not carry over. The cost
  is about 0.02 CPU-seconds a replicate and law.

### 2. Major: the check does nothing on a record that is already experimental, so section 3.3 breaks its own tests

`qualify_target` returns at once unless the label is `supported` (`_support.py`, merged tree, first
branch). As the last step of `support_for`, it runs after the shown status and the conditions have made
the record experimental. Script C, `D10.tmle_outcome_treatment` patched to the difference only, target a level:

```
plain  : experimental | target reason: True  | row_record: True
sparse : experimental | target reason: False | row_record: False
restamp: experimental | target reason: False | equal to restamp without the check: True
```

Consequences:
- Test 3 asks for "both reasons shown" on a sparse fit. That cannot pass.
- `_sparse_support` has no `row_record` to keep, because it calls `support_for` with the sparse status.
- The mutation "skip the restamp" changes nothing: `score_verdict_support` restamps only after it adds a
  condition, which alone makes every estimate experimental. The mutation survives.
- Folding in X217's field loses behavior that X217 pins. Its reason sits inside `support_for`'s list,
  and `test_option_outcome_by_arm_witness.py:427` requires it on a sparse arm mean.

**Fix.** Inside `support_for`, build the record without the target reason first. When the target is
unmeasured, return the record with that reason added to the others, and store the first as `row_record`,
whatever its label. State that the longitudinal path keeps X221's order. Replace the "skip the restamp"
mutation with one on this path, such as dropping the target reason when a condition exists.

### 3. Major: leaving the guarded three-arm row undeclared misses an acceptance criterion

The scope binds validation "to estimator, functional and arm indices", in fits "with and without the
guard". The guarded study scored nine names, all against `high` (`laws.ESTIMANDS["l3"]`). Script C, a
guarded fit at `reference="mid"`, n = 4,000: `ate[low vs mid]`, `rr[low vs mid]` and `or[low vs mid]` all
read `supported` on `D10.three_arm`, and so does an arbitrary `contrast()`. No cell scored them.

The plan's reason, that the fit does not depend on arm names, holds for the ordinary fit too, and there
the plan scores the third pair for exactly this gap.

**Fix.** Declare `targets` on all three guarded rows from the committed artifacts. On `D10.three_arm` that
is the three levels and both pairs against code 0. To avoid the dependence on the alphabet, score the guarded
`low vs mid` difference and ratios in the new study at `reference="mid"`, as cells of their own. If they
are not scored, they read experimental. Keep the red high-arm row as X235 has it. If the arbitrary
contrast is left to X271, say so in the PR.

### 4. Major: accepting a reversed ratio changes longitudinal labels, and the plan does not say so

`MeasuredTarget.covers` is shared. `G11.nodes4` declares the risk and survival ratios of 1 vs 0 at visit 4.
Run on the merged tree, `MeasuredTarget("risk_ratio",("1","0"),(4,4)).covers(Target("risk_ratio",("0","1"),4),"wald")`
is `False`. After section 3.1 it is `True`, so `never / always` moves from experimental to supported.
`longitudinal-tmle.md:2301` says only a difference may be reversed. No planned test or page covers this.

The rule itself is sound: a reversal flips the sign of the log ratio and of its curve.

**Fix.** Keep it, list `G11.nodes4` as changed output, add a test of that row in both views, and update the table
in `longitudinal-tmle.md` and `reading-output.md:326`. Or restrict the reversal to targets with `visits=None`.

### 5. Minor: three planned tests cannot reach a declaring row

- "Apply the check to a band": no `D10` or `T53` row licenses `band`, so the band is experimental already.
- "A repeated fit", the median path of `ratio()`, and "both CV reports": the declaring rows are `in_sample`
  or `stacked`. X217's own test shows that `repeats=2` and `cv_evaluation=True` match no row.

**Fix.** Patch a row that licenses the kind, or whose key matches the repeated fit, and assert first that the
unpatched label is `supported`.

### 6. Minor: `support_for` callers that pass no name

These build a point label without `estimand` (merged tree): `tmle.py:4969` and `:8927` (linearized replicates),
`:5692` (jackknife), `:5780` (refit replicates), and `results.py:2227` (bootstrap). No label is wrong today: the
declaring rows are `iid` and license no bootstrap. For the next row to declare targets, "fails closed" would call
a measured target "not this estimate".

**Fix.** Pass the name at all five, or list them in the PR as owed by X287 and the replicate rows. Other callers
are safe: `riesz/engine.py:721`, `iptw.py:1828`, `base.py:453` and `tmle.py:9568` go through
`stamp_inference`, which X217 threads. The longitudinal, blip and structural callers use X221's path or
rows without targets.

### 7. Minor: the reason needs arm labels that the check does not have, and the summary deletes some

`qualify_target(record, target, interval)` receives codes only, and `Classification.targets` maps names to codes.
Section 3.6 promises the fit's labels but gives no source for them, also not for `ratio()` and `contrast()`.
`_summary/_estimates.py:103` then strips anything shaped like a row id:

```
plain_support_reason("Row D10.tmle_three_arm measured only the difference between arms A1 and B12, not this estimate.")
-> 'The validation study measured only the difference between arms and , not this estimate.'
```

**Fix.** Carry a code-to-label map beside the targets. Quote the labels and exempt quoted text from `_ID`.
Test with arms named `A1` and `B12`.

### 8. Minor: build a ratio's target from its two inputs, not from its name

On two arms `ratio("ey0", "ey1")` is named `rr[ey0 vs ey1]` (`base.py`, `_ratio_name`), and `name=` replaces the name.
Neither is in `arm_targets`, so a lookup by name would mark a measured reversal experimental.

**Fix.** Compose the target from the two level targets, as X221's `_ratio_target` does. Test the reversal and a custom name.

### 9. Minor: the study's declaration is incomplete

- **Learner marker.** The pilot subclasses `Pipeline` with `cleverly_learner_family='donsker'`. Without it a
  saturated pipeline reads experimental as "outside the Donsker classes" (script C). The plan does not mention
  it. Declare the marker and why it is true. It is a theory condition, so the nuisance standard allows it.
- **Red cells.** `guide/studies.md`, "Red cells", requires a diagnosis first, and an unfixed defect never ends as an
  owner row. The plan gives every red cell an owner row. Declare the guide's three conditions.
- **Controls.** The size of the added noise is not given. The other two are strong: a one-SD shift and the 0.70
  standard error both give coverage 0.830, and each passes the 0.92 floor at R = 6,000 with probability below 1e-100.
- **`common_shift`.** Its difference equals the calibrated difference exactly, so "the difference must pass" adds
  no evidence. Present it as an illustration.
- **Primaries.** They are not the constraint. At R = 2,000 the 0.90 coverage floor passes with probability above
  0.9999 at a true coverage of 0.94.

### 10. Minor: more X217 assertions change than the plan lists

Besides lines 268 and 402, `test_option_outcome_by_arm_witness.py:414-417` pins a withheld record with no name as
`supported`, which section 3.5 makes experimental, and `:427` pins the sparse reason. The test also builds a
`Classification` by hand, without the new map.
`test_measured_target_inventory.py:865` asserts that no row outside the longitudinal table declares targets.

**Fix.** List all four edits.

### 11. Minor: pages missing from section 7

- `docs/technical-reference/dr-tmle/supported-estimands.md:94`: names the composite TMLE's supported functionals.
- `docs/technical-reference/longitudinal-tmle.md:2301`: finding 4, and "on a curve fit the row also states the targets".
- `docs/technical-reference/scope-and-refusals.md:448`: the T53 cell, for the withheld arm means.

### 12. Nit: pilot scripts read files that are not in the folder

`why.py` opens `/tmp/x239/pilot2.py`, and `sizing.py` opens `/tmp/x239/pilot2_4000.csv`. Make the paths arguments.

## Checks with no finding

- **Theory (2):** no finding.
- **Plots and assessment (7):** no finding, apart from the E-value wording in the table.
- **Nuisance standard (10):** no finding. No learner reaches a key, row or label. Finding 9 asks only for the marker
  to be declared.
- **Study time (3):** no choice trades statistical quality for time. The fix for finding 1 is cheap.

## Open questions

1. **Guarded rows undeclared?** No. Declare them (finding 3).
2. **Fold X217's field into `targets`?** Yes, after finding 2 is fixed. Without that fix the fold drops a reason
   that X217 ships.

## Commands

Run from the merged tree with `PYTHONPATH=src:. OMP_NUM_THREADS=1` and the library's `.venv/bin/python`.

- **Script A:** `fit(..., "sat")` from `pilot/pilot.py` and `fit_cleverly(guard=())`, seeds 500 to 519, n = 3,000;
  compares each `ey` and `ate` with `initial_estimates` and reads `repeats[0].fluctuations["mean"].epsilon`.
- **Script B:** `fit_cleverly(guard=(), simultaneous=False)`, seeds 88110000 and up, n = 3,000, R = 1,500; the mean
  SE over the SD of the targeted and of the initial estimate.
- **Script C:** `registered_rows` patched so that the row declares one difference (`visits=(1, 1)`), then
  `qualify_target(support_for(classification, status), level, "wald")` for `influence_curve`, `SPARSE_ARM_STATUS`
  and a classification from `with_score_condition`. Then real fits at n = 4,000, seed 5.
- **Pilot rerun:** `pilot.py 3000 1500 3` with the seed base changed to 77110000, then `sizing.py` on its output.
- **Not recomputed:** the effective arm counts of 120 to 144, and the pilot at n = 4,000.

## Remediation (plan rev 2)

| finding | adopted | where |
| --- | --- | --- |
| 1 | yes | Section 5: arms `tables` and `drift`, where targeting moves the estimate, gate beside `saturated`. `untargeted` control on all 17 targets, a floor on the median movement, new pilots and sizing |
| 2 | yes | Section 3.3: the target reason joins the others inside `support_for`, and `row_record` is kept whatever its label. The restamp mutation is replaced |
| 3 | yes | Sections 1.3 and 3.7: guarded rows declare their targets. The study scores the guarded `low vs mid` pair |
| 4 | yes, kept for all rows | Sections 1, 3.1, 4.3 and 7: `G11.nodes4` listed as changed output, tested and documented |
| 5 | yes | Section 4.3: patched rows, with the unpatched label asserted first |
| 6 | yes | Section 3.3: all five callers pass the name |
| 7 | yes | Sections 3.2, 3.6 and 4.3: labels travel with the targets, are quoted, and the summary leaves quoted text alone |
| 8 | yes | Section 3.4 |
| 9 | yes | Section 5: marker, red-cell reading, noise size, `common_shift` as an illustration |
| 10 | yes | Section 4, last paragraph |
| 11 | yes | Section 7 |
| 12 | yes | `pilot/` scripts take their paths as arguments |
