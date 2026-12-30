# X353 independent plan review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Amend** — 1 blocker, 3 major, 2 minor.

### Blocker · B3 and X340 · §§1, 2a.2, 3, 4 T9, 7

`plan.md:32-42,166,214,279-281`, `longitudinal/estimator.py:6599-6606`, `inference/unseen_history.py:190-206,237-248`. High confidence.

The supplement can **restore an interval and change the support label**. X340 compares the unseen-history shift with half the finished analytic SE. At seed 123, visit 2, policy share .015, today's SE .0093756 gives `unseen_history_plugin` and `experimental`. Rev 6 gives .0108021, `influence_curve` and `supported`. Using today's variance just for that decision restored the withheld status (`threshold.py`). Preserve the old denominator for status decisions, including contrasts and replays, or explicitly justify and validate reclassification. Compare both arms' eligibility separately in §5.

`paths.py` also changes the interpretation of T9. At share .20 the original example already has 5 of 9 automatic band members. The diagnostic SE rises from .018139 to .073798. Both the risk and the difference remain withheld. At .005 the risk keeps inference, the difference still has none and band membership falls from 7 to 5. Constructing a contrast succeeds without guaranteeing an interval.

At both shares the full 9×9 covariance becomes a named refusal. The unaffected 1×1 selection works. An explicit mixed `simultaneous_bands()` call refuses the entire selection, while a clean selection works (`inference/multiplier.py:1575-1589`). The automatic band filters. Serialization preserved these results. Distinguish both band APIs and diagnostic contrasts in T9, the warning, guide and release note. Sections 1 and 7 now cover the default covariance loss.

### Major · X347 · §3 items 1–3, §8

`plan.md:189-191,288`, `longitudinal/hazard.py:5871-5907,5963-5973`. High confidence.

X347 has already merged. After the proposed per-regimen report, `_limit_cells` can replace its cells per cause and horizon. Its constructor at line 5906 lacks both new required fields. On the shuffled 400-row limit fixture (seed 42), main returns risk 0, `out_of_range_plugin`, diagnostic SE .0094714. The prototype raises `KeyError` looking up the replacement rows. Attaching whole-node order and mass to the replacement restored that result with 200 followers, mass 1 and reach .0182753 (`limits.py`). Build these fields while the reported state is available, preserve held cells and excluded-limit precedence, and keep the new empty-path logic inside supplement scope.

### Major · B1 · §2.2 and T5

`plan.md:70,80-90,100-102,210`, `longitudinal/sequential.py:5327-5339,5402-5406`. High confidence.

The cluster cut is implementable, but the proof overstates its scope. For independent sites, a no-event probability above .025 implies that site hazards sum to less than log(40). The proposed argument needs the rank m of the heaviest risky site to be large, since m times h(m) is strictly **below** log(40). Many sites overall do not suffice.

In `sites.py`, one site of 100 at hazard .90 and 100 sites of 26 at .012 fail together within site. No event has probability .029902. Error .044889 exceeds row reach .035865, cluster reach .036111 and today's 1.96 × SE .037603, which still dominates both. Halving the large site's size and doubling its row weights before normalization gives the same failure. Line 102 partly qualifies line 100. Apply that qualification consistently. Multiplying the largest normalized total by log(40) gave a conservative .136625.

The proof also requires the totals to represent the hidden mass. Select exactly 1% of sites uniformly within each size from 2,500 large and 47,500 single sites in T5. Bounding g=.01 at .05 gives today's .003515, row .007351 and cluster .014070 against error .051282. Unbounded totals restore .070351. Keep clipping outside the guarantee and remove the claim that row cuts carry the difference.

Use the sum of absolute coefficients explicitly, as main and the prototype do. Signed +1 and −1 sum to zero despite absolute mass 2. Actual within-level clever weights here are nonnegative. Signed gradients enter later through absolute values.

### Major · M1 · §5

`plan.md:234-245,254`, `probes/results.md:239-247`, `probes/joint6.py:8-18`. High confidence in the gate behavior, moderate in prospective power.

The static cell gates benefit only. At visit 2, 75 of 294 flagged estimates covered today and 294 under rev 6. At 2,400 draws, resampling those counts twice with seed 8 passed the floor, paired gain and negative control in 20,000/20,000 trials. Keeping today's rule passed 0/20,000 (`static.py`). This is conditional on the old pilot. Main already withholds seed 810038 for truncation among the first 40 draws. The pilot's zero withheld count cannot be assumed.

On the 13 flagged draws in those 40, today and one cut each covered 1, rev 6 covered 13, and multiplying the new loadings by ten also covered 13 with median SE 9.99 times rev 6 (`cost.py`). Even in the full pilot, widening cannot lose any of the 294 successes. The SE ratio .62 → 1.32 is published only. The existing always-treated SE ratio rises from 1.36 to 1.75 on a check already declared failing.

Add a static upper check against a prespecified reference. A ceiling of 2 on the median SE ratio to a fixed reference passed the rule and rejected the mutation. Refresh the pilot with main's statuses and publish the paired denominator.

### Minor · B1 · §2.2 and T5

`plan.md:84,210`, `inference/node_variance.py:174-180`. High confidence.

T5 conflates row reach .007351 with today's 1.96 × SE .017574. Singleton IDs disable only the extra cuts. Two singleton units with unit loadings at two nodes give variance 2 clustered and 1 independent (`sites.py`). Assert equality of cell reach and loadings, not the final multi-node variance.

### Minor · B3 · §3 items 7–8 and §7

`plan.md:195-196,279-281`, `longitudinal/estimator.py:2898-2931`, `inference/influence.py:515,4092`, `_summary/vocabulary.py:700-703`. High confidence.

The public covariance docstring promises the one-name variance and lists only the policy-weighted refusal. The bootstrap note and summary still say resamples preserve a node's one observed value. An empty path has none. Add the selection refusal and explain that row resampling cannot recover missing followers.

### Checks that passed

- **B1 example — no finding.** With 25 sites of 20 and 475 singles, .070351 exceeds .051282. Across seeds 0–399, all 22 flagged fits covered versus 0 with today's loadings. Without clustering, switching cluster cuts on and off gave the same SE .01032836 at seed 9.
- **B3 readers — no finding** on carrying loadings. At .005 the visit-two risk minus the visit-one reference retained inference, SE .007208 → .007427, and left the band. Both affected one-name covariance selections, risk and same-visit difference, refused. The bootstrap diagnostic switched on. All persisted after saving and loading (`readers.py`).
- **E1 — no finding** (§2.2, `plan.md:94,190,210`). At seed 1 the original zero-mass fit kept risk .1035 and SE .01117. One nonfollowing row, a zero-weight row and an empty cell also matched main. With mass .05 and one follower the reach was .04875 and SE .01057 → .02701. With positive demand and no positive-weight recipient at visit one both versions gave the same preflight refusal (`zero.py`, `readers.py`).

### Section 3 at 3447345d

Library references are relative to `src/cleverly/`. The first two modules and `estimator.py` below are in `longitudinal/`.

| Item | Current location | Meaning and order |
|---|---|---|
| 1 | `sequential.py:841` | `BoundaryCell` still stores a mask, value and term count. Include the X347 constructor. |
| 2 | `hazard.py:640,741,1039,1063,1094,2264,5465,5543-5546` | `HazardInputs.follows` gives positive-weight followers. `constant_nodes`, `boundary_cells` and `_multinode_boundary_cells` still read held keys. `hazard_inputs` precedes `target_regimens` clearing columns and attaching limits. |
| 2 | `sequential.py:492`, `estimator.py:4851,4976-4978` | `cumulative_with_unbounded` returns raw then bounded, subject to trimming. Retain raw columns before deletion. |
| 3 | `hazard.py:5684-5690,5709-5723,5910,5963-5973,6198` | Build `_Report` cells before state deletion. `_cell_fits` now applies X347 and can reset the node list. The third builder serves working models. |
| 4 | `sequential.py:5257,5292,5327` | `constant_nodes`, `boundary_cells` and `boundary_coefficient` retain the iterated target, trained rows and weighted clever coefficient. Hazard cells still have the assertion. |
| 5–6 | `inference/node_variance.py:69,108,124,153`, `sequential.py:5342` | `hazard_bound` requires positive m. `cell_reach` is new. `boundary_loadings` builds `BoundaryNode` records and `NodeLoadings.bound` combines them as described. X340 reads the resulting variance. |
| 7–8 | `estimator.py:7395,7427`, `_inference_status.py:1178,1979-2019` | `_warn_boundary_nodes` and `boundary_node_parameters` still read node presence. Distinguish the band note from the outside-scope status and update the reader text above. |

**Status order.** `estimator.py:6387-6398,6427-6439,6502-6514,6550,7116-7147,12691` retains the reach gate. Floor status feeds the constant-node check outside scope, then separation where applicable, range and truncation checks. X340 judges each finished estimate last. Withheld statuses win first, then table order applies. Unseen history precedes truncation, constant node, separation and out-of-range in that order (_inference_status.py:1472,1545,1979,2235,2268,2698). X347 excludes infeasible limits before supplementation. **X343 — no finding.** Working models take `_msm_estimates` separately (`estimator.py:11364-11383`).

### Limits and commands

The requested Git diff and historical library comparison lacked local objects. I used the checked-out rev 6, both independent reviews, their evidence, and main at `3447345d2c14550a38615519bbf6ad4a63f2a50f`. The plan blob differs from the one listed at `78f36550`. No implementation or pilot replicate table was available. I used `proto6.py`, paired fits and published counts. The bootstrap check used synthetic draws to test reporting. I did not rerun the full study.

```powershell
git -C plans diff af877fed 78f36550 -- rows/X353/plan.md rows/X353/probes/results.md
git -C plans ls-tree 78f36550 rows/X353/plan.md rows/X353/probes/results.md
git -C plans ls-files -s rows/X353/plan.md rows/X353/probes/results.md
git -C tmle rev-parse HEAD
git -C tmle log --oneline -7
git -C tmle diff --stat e5b8b2c1 HEAD -- src/cleverly/longitudinal src/cleverly/inference
# Source inspection used Get-Content, Select-Object and rg -n.
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$PWD\tmle\src;$PWD\tmle"
$env:TMP=$env:TEMP="$PWD\tmp"
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS='1'
foreach ($name in 'threshold','paths','limits','sites','static','cost','zero','readers') {
    & env/Scripts/python.exe -u "scratch/$name.py"
}
```

Each script has a matching `.out` file. `base.py` loads the evidence helpers with the rev 6 prototype.
