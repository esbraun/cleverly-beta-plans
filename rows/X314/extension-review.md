Implement

Reviewed extension rev 1 at plans `ebc779517d07` against settled rev 2 §5. Blocker 0, major 0, minor 1, nit 0. This verdict covers extension implementation only. Dispatch and registration remain on hold.

| Claim | Verdict |
| --- | --- |
| Pilot order and scope | Verified. The pilot brief base precedes the checkpoint. The projections are development warnings. No registered red cell, defect classification, conservative reading or rerun follows from them. |
| D and W | Verified the trigger on both denominators. All original overlap draws were unlabelled. Both ratio intervals include unity and coverage intervals include nominal. A shared empirical SD can move both ratio estimates together. The summed miss bound is conservative and does not estimate the chance of a defect. |
| Laws and precision | Verified. D uses correctly specified empirical tables. W keeps the ordered but distorted treatment fit, correct outcome table and g guard. Distinct limiting outcome levels identify the cell in each arm. Neither control needs a new adaptive claim. The fixed block meets its precision aim. Even the W ATE log shifts exceed the nominal half-width only modestly. A null reading would not establish equivalence. |
| W exits | Verified against pilot library `b8036ff0f3dc:src/cleverly/estimators/targeting.py:2420–2575`. A cap or stall precedes closing at frozen reductions. The returned convergence flag uses the closing equations. Slow alternation is plausible, unproven. Keep the paired main-only diagnostic, absolute and relative scores, exit strata and all denominators. No draw-level score was independently verified here. |
| S exits | Verified the lower bound on converged stalls by inclusion-exclusion. Marginal counts cannot identify which solves failed or explain the SE tail. Cross-tabulate retained original scores, warnings and extremes before declaration as proposed. S and SW measure detection. An empty unlabelled group supports no calibration claim. |
| Other controls | No finding. No other plug-in cell falls below the trigger. Dnegative tests the scaled covariance, Dprimary the ordinary fit and L the bias limitation. Their existing gates stand. Perfect observed detection or yield is no guarantee of future success. |
| Streams and binding sizing | No finding. At library `42e467df5ab` the schedule in `tests/studies/drtmle_sparse_support.py` reserves bootstrap seeds before interleaving jobs. Freeze the old assignments before allocating new ones and freeze both before growing registration. Test collisions including pooled resampling. Adapt the uniform pilot validator in `drtmle_sparse_support_sizing.py` to require exact phase and count by law. Retain the selected original block for description only. |
| Decision | No finding. Apply guide/studies.md sizing with future sampling, pilot uncertainty and bootstrap endpoint variability distinct. Retain the worst admitted subset denominator and dependence-safe family and joint bounds. No fallback from a search ceiling or persistent departure alone. Require the reviewed predictive design test and all rev 2 audit gates before registration. |

### Evidence checks

Plans command `git merge-base --is-ancestor b3648179b6e4 11b74042d4ff` returned 0. Read only the aggregate via PowerShell.

~~~powershell
$s = git show 11b74042d4ff:rows/X314/pilot-data/pilot/summary.json | ConvertFrom-Json
$s.power.plugin.cells.PSObject.Properties | ForEach-Object { "$($_.Name) $($_.Value.pass_lower)" }
$s.power.at_target.calibration_lower
$s.power.at_target.joint_lower
~~~

Rounded all / final unlabelled bounds were D ATE .627 / .621, D EY1 .914 / .912, W ATE .360 / .353 and W EY1 .852 / .849. Remaining bounds exceeded .998. At-target calibration family and joint bounds were .974752 and .974714 respectively.

~~~powershell
foreach ($k in 'D','W','S','SW') {
    $v = $s.summaries.$k
    "$k $($v.exits) $($v.converged.count) $($v.warned.count)"
    foreach ($t in 'ATE','EY1') {
        $g = $v.$t.groups
        $f = $g.all.inference
        "$t $($g.final_unlabelled.share.count) $($g.all.coverage.ci) $($f.bootstrap.mean.ci) $($f.bootstrap.median.ci)"
    }
}
~~~

W had 386 caps, one stall, 13 tolerance exits, 400 convergences and no warnings. S had four caps, 204 stalls, 192 tolerance exits, 292 convergences and 207 warned draws. At least 204 + 292 − 400 = 96 stalls converged. D and W had 400 unlabelled per target, S and SW zero. S median intervals were [.770,.924] and [.745,.902] in target order.

~~~powershell
.8/[math]::Sqrt(6000); .8/[math]::Sqrt(6400); [math]::Sqrt(.95*.05/6400)
2.57583*.01; [math]::Log(1.031809); [math]::Log(1.030961)
.8*8000*.3*.25; .8*8000*.3*.25*.2
~~~

Outputs rounded in order were .010328, .010000, .002724, .025758, .031314, .030491, 480 and 96. The last two are expected inner counts.

### Findings

1. **Minor.** `pilot-diagnosis.md:13` calls the stress readings genuine immediately after the small-rung coverage observation. Under guide/studies.md “Coverage readings”, explicitly call that observation a preliminary signal pending the already planned independent ladder block. Retain the observed median deficit and all raw readings. No extra S pilot or gate change is needed.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Minor 1 | Adopted | pilot-diagnosis.md now identifies small-rung coverage as preliminary pending the independent ladder. No numerical change. |
