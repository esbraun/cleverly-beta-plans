# X54 (k) design review 2: S-k `few-cluster-arm-means` after the fixes

Fix commit cleverly-tmle `09abd59f6` (`claude/project-thread-9wjk78`), against plan rev 2.5, the
first review (`design-review.md`: B1, S1 to S3) and the remediation table in `progress.md`.
Read-only. The design test passes (26 passed, `-n 4`, 102 s). No fits were run. Every figure
below comes from the committed pilot tables, S-a's committed 6,000-draw cells, and the
scripts in `/tmp/claude-0/x54-design2/` (`c1.py` to `c5.py`). S-j, S-k2 and unchanged S-k cells were
not re-reviewed.

## Verdict

**Queue after fixes.** Counts: blocker 1 (B2), should-fix 2 (S4, S5), nit 4.

B1's agreement rule works for the reds it was written for. A coverage (G1) red or a clause-1
control red that agrees with S-a reads chance. A real 0.02 drop is almost never held. But the rule
compares coverage, or the paired ratio, whatever condition failed. So a bias (G2) red or a
clause-2 control red is held as chance even when it is a real change. That makes B2 a gate that
passes for the wrong reason.

## Fixes

| finding | resolved? | evidence | changes the declaration |
| --- | --- | --- | --- |
| B1: agreeing transfer reds read chance | **partly**: G1 and clause-1 reds yes; G2, clause-2 and shown-draws reds no (B2) | Every in-sample and fold-evaluated transfer cell at or above its shipped floor has a 6,000-draw S-a counterpart, and all 60 stacked transfer cells have a published S-j counterpart (`c1.py`, `c2.py`). The test covers below, agree, differ, control, no counterpart and a mutation. The fold J8 control's 0.35 red chance is now fully held (`c3.py`: red 0.351, held 0.351). | yes, in code. Plan 1.4 and 5.4 still read "defect suspect" (S4) |
| S1: R sized from the anchor | **yes** | `sized = min(start, ANCHORS[family])`. All five families are at 6,000 (`pilot-sizing.csv`), 44.6 CPU-h projected against 80 declared (`pilot-timing.csv`). The LTMLE anchor is 20, so its counts 10 to 19 stay unsized, which is correct because a red there only stops a lowering. | yes, in code; the plan has no sizing paragraph to update |
| S2: primary at 3,000 | **yes**, per the rule | J10 plug-in 0.568 and J20 plug-in 0.987, so J20 is picked. `STUDY.replicates`, `n` and `SCENARIO` follow, and the test pins them. Its predictive G1 is 0.765 (J39's would be 0.948), and J20 is below the expected floor (S5). | yes, in code. Plan 5.2 still reads 1,000 replicates (S4) |
| S3: S-j first, stacked transfer against S-j | **yes** | `committed_name` maps both estimated stacked fits to S-j's configurations. `transfer_counterparts()` raises until S-j's `properties.csv` exists. `shipped_floor` reads the package constant at call time. The threshold pin in the test is circular (N5). | yes, in code; not in the plan (S4) |
| N3: shared-draw note | yes | `PILOT_SHORTFALLS` comment | no |

## Findings

### B2 (blocker): the agreement rule tests coverage for every positive red, so a bias red is held as chance

- `transfer_reading` calls `floor.agrees_with_committed(row, counterpart, control=...)`. For a
  positive that compares all-draw coverage only. For a control it compares the paired IID/cluster
  ratio only (`few_cluster_floor.py:1612-1639`). A transfer positive fails on G1 *or* G2, and a
  control fails on clause 1, clause 2 or the two-shown-draws condition. The comparison does not
  check the condition that failed.
- Coverage barely sees bias. For a nominal 95% interval, standardized bias 0.134 gives coverage
  0.9479 and 0.25 gives 0.9428 (`c3.py`). On the in-sample `unequal_informative` cells at J6 to
  J10, S-a's committed bias is 0.116 to 0.162. If `"auto"` really moved it to G2's margin of 0.25,
  G2 fails with 0.995, coverage drops by 0.004 to 0.006, and the red is held as chance with
  **0.94 to 0.98**. At 0.30 it is still 0.75 to 0.89 (`c5.py`). That is the defect the transfer check exists to catch. Truncating the
  propensity moves bias first.
- The pilot already shows this pattern. The relabelled `tmle_in_sample_estimated-ate__unequal_informative__j7`
  red is a G2 red (pilot bias 0.20, G2 pass 0.34), and it was held on coverage.
- No new false-red risk comes with the fix. Under no defect, G2 passes with about 1.0 at R 6,000 at
  every committed bias (≤ 0.162), so a G2 red in the run is itself strong evidence of change.
- **Smallest fix (S-k only; leave S-j's shared `agrees_with_committed` as it is):** in
  `transfer_reading`, hold a red as chance only when it agrees on every failing condition:
  - G1: coverage, as now.
  - G2: standardized bias, by the two-sample 99% interval with SE ≈ √(1/R + 1/R_c) in SD units.
    Add the committed `standardized_bias` to the counterpart.
  - Clause 1: the paired ratio, as now.
  - Clause 2: the positive's shown-only SE ratio against the committed one.
  - A two-shown-draws failure never reads chance.

  Add a constructed-row test of a G2 red whose coverage agrees, which must read
  `defect suspect`. Add a mutation that drops the bias comparison. Re-read the four pilot reds;
  the J7 G2 red still agrees on bias (0.20 against 0.134, which is inside the 0.133 half-width at
  400 draws).
- **Changes the declaration:** yes (`transfer_reading`, the reading table in plan 5.4, the design test).

### S4 (should-fix): plan rev 2.5 still declares what the code no longer does

- Plan 1.4 and the 5.4 S-k transfer row read: "a red at or above a shipped floor is a defect
  suspect … with no defect found the … entry returns to the default". The code now reads an
  agreeing red as chance.
- Plan 5.2's primary reads "1,000 replicates", against 3,000 in the code. The plan declares no
  S-j-before-S-k order and no stacked counterpart.
- The plan is the pre-run declaration that the post-run reading is judged against. A reader of rev
  2.5 would call the B1 chance reading a change after the result.
- **Fix:** rev 2.6. Amend 1.4, 5.2 (primary R, sizing from the anchor, the order) and 5.4 (the
  agreement rule, with B2's per-condition form), and add the remediation to section 10.
- **Changes the declaration:** yes (the document only).

### S5 (should-fix): the primary sits below the expected floor, and a red there has no declared reading

- The rule now picks `ey1` J20 on `equal10_arms`. Its plug-in G1 at 3,000 is 0.987 and its
  predictive (Jeffreys over the pilot's 370/400) is **0.765**. In-sample TMLE's per-count pass
  at J20 is 0.088 and its expected $F_m$ is 30 (`c4.py`), so J20 is a count the property phase
  expects to fail. The pilot dip at J20 is probably one shared-draw event (first review, S1), and
  if so the fresh-draw chance is higher.
- Plan 5.2 declares only "a primary red at or above its estimand's floor is a defect suspect".
  If $F_m$ lands at 30, a J20 primary red has no declared reading.
- **Fix:** declare it. A primary red below the registered $F_m$ is consistent with that floor:
  it is held under `X54-estimand-floor` and reported. Record the predictive 0.765 beside the
  pick. Keeping J20 is fine.
- **Changes the declaration:** yes (one reading and one recorded figure; no cell changes).

### Pass-probability question: the low family figures come from counts 10 to 20, not from the floor the run is expected to certify

Plug-in pass probability at R 6,000 per count, every gated arm-mean cell of the family (`c4.py`):

| family | J10 | J15 | J20 | all counts ≥ 30 | predictive, all counts ≥ 30 |
| --- | --- | --- | --- | --- | --- |
| in-sample | 0.416 | 0.998 | 0.088 | 0.993 | 0.474 |
| stacked | 0.036 | 1.000 | 0.239 | 0.970 | 0.391 |
| fold-evaluated | 1.000 | 1.000 | 0.503 | 1.000 | 0.828 |
| DR-TMLE | 0.998 | 0.998 | 0.747 | 0.991 | 0.710 |
| in-sample LTMLE | 0.871 (J12 0.0, J14 0.0, J16 0.067) | 0.998 | 0.256 | 0.993 | 0.595 |

- The reported family figures (0.00014, 0.0083, 0.43, 0.74, 0.25) multiply in exactly these
  J10 to J20 reds. In-sample's 0.00014 also multiplies in the pilot's transfer cells; against their
  committed counterparts those pass with 0.993 (first review, row question 1). Those reds raise $F_m$ to 30, which is the declared expectation.
- **The chance that noise pushes a floor above 30 is small.** The plug-in chance that all five
  families' counts from 30 up pass is 0.948 (any family at 39 or 40: about 5%). The predictive
  column overstates the risk. It treats 8 to 24 cells per count, each from 400 shared draws, as
  independent posteriors. The lowest pilot cells at 30 and above are one block
  (`unequal_informative` `ey1` J39 at 0.925 to 0.9275 in five fits). A red at R 6,000 needs a
  true coverage below about 0.915, where G1's threshold is 0.910. No fix is needed. A red at 30 or above is final
  (`arm_mean_floor` never reads chance), so see N6.
- **The chance that noise returns a contrast floor to 10 is about 2%.** That is the chance of a
  red that also disagrees with its counterpart, integrated over the committed cell's own sampling
  error: 0.011 over the positive transfer cells (J6 in-sample on both laws carries 0.005 each) and
  0.011 over the controls (fold J8 and J9, 0.005 each) (`c5.py`).
- **Power against a real coverage defect** (true coverage of the `"auto"` fit = committed − d,
  R 6,000, `c3.py`). At d = 0.02 a red is held as chance with ≤ 0.038 (in-sample J6, committed
  0.919) and 0.000 at every other cell. At d = 0.03 the held share is 0 everywhere. At J6, d = 0.01 to 0.015 is
  held 0.26 to 0.39, but that true coverage (0.904 to 0.909) still clears G1's 0.90 floor (N7).
  For a clause-1 control, a ratio rise of 0.02 is held with ≤ 0.026 (fold J8) and 0.003 (J9). The
  rule cannot hold a coverage or ratio defect of 0.02 as chance. B2 is the gap that remains.

### Nits

- **N5 (S3):** `test_the_transfer_counterparts_are_the_committed_cells` asserts
  `shipped_floor("tmle_stacked") == CLUSTER_INTERVAL_FLOORS["tmle_stacked"]`, which is true by
  construction. When S-k reads its transfer rows, also assert that S-j's registered stacked floor
  (its route) equals the package constant. Then a registration whose constant change landed
  separately cannot leave a stale threshold of 10. No declaration change.
- **N6:** say in the plan and on the evidence page that a family floor at 39 or 40 has about a
  1 to 3% plug-in chance per family by noise (0.7%, 3.0%, 0%, 0.9%, 0.7%) and is final.
  Optional. Declaring a confirmation rerun for a red at 30 or above would change the declaration.
- **N7:** record the agreement rule's detectable effect on the evidence page. About 80% power from
  a coverage drop of 0.016 at the J6 margin, and from 0.02 at every other cell. Docs only.
- **N8 (housekeeping, before queueing):** `tests/canonical/few_cluster_arm_means{,_ltmle}/` and
  `few_cluster_floor_stacked/` hold untracked `regenerate.py`, `README.md` and `__init__.py`
  (written 18:56, after the fix commit). The declared run's entry point must be committed. The
  arm-means README names the red owner `X54-cluster-floor`, while `RED_OWNER` is
  `X54-estimand-floor`.
