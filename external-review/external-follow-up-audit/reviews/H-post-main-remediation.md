# H2 post-fit main remediation review

**GO for the exact synthetic GCP check only, subject to coordinator release. HOLD live inventory, acceptance, price, ordering and timing.** Static review at plans `1949e4a20ac1063f6b825ec1d1e62f44c8f02665`, read-only library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Compared the [design](../briefs/H-post-main-design.md), [design review](H-post-main-design.md), [prior implementation findings](H-post-main-implementation.md), [amended brief](../briefs/H-post-main.md), dispatcher, supervisor, planner, driver, controls and frozen verifier. No scripts, controls or studies ran. No live receipt or resource availability was certified.

## Check release

Use a fresh private attempt on one dedicated 8-vCPU, 32-GiB GCE Spot worker after fleet, budget, pin, expiry and prior-attempt checks. Allow one hour. From the clean audit directory use the three syntax checks in the mechanical brief on that worker first. Set REV to the full reviewed plans pin above and LIMIT to remaining lifetime at dispatch less 120 seconds, including setup. Require a fresh suffix a and private prefix. The sole reviewed dispatcher invocation is

```bash
bash briefs/short.sh scale-post-main-check "$REV" "$LIMIT" a check
```

[short.sh](../briefs/short.sh) already places this arm before the pilot wildcard. The [supervisor](../briefs/H-post-main.sh) now binds job to mode, requires five arguments here and exits after main-check. The common setup and environment upload still need external expiry and foreground monitoring. The [driver](../probes/H2/post_main.py) checks GCE, affinity, ancestor quotas, memory and the H1 point environment. The [controls](../probes/H2/post_main_checks.py) use temporary directories for synthetic pairs and attempts. Their in-memory price scenarios select unresolved routes before any H1 fit proxy lookup. No live H2 inventory, estimator or work action is required.

Require matching environment, main-check and main-exit archive checksums, empty check stderr, host plus 544 unique ordered keys plus passing footer (546 lines), and the exact manifest partition in the brief. Require these three boundary lines in order

```text
post-transfer remaining=3499 exit=75
post-transfer remaining=3500 exit=0
post-transfer remaining=3500 exit=67
```

Require phase done, exit zero, outer dispatcher completion, private storage reconciliation and worker cleanup. Stop on any discrepancy. The clock, transfer and no-start writer in these shell controls are substitutes. They cannot establish real transfer duration or durability.

## Prior findings and remaining gates

1. Inventory now indexes attempt evidence by label and folder, validates order and decision identity, checks marker digests and snapshot prefixes and rejects contradictory no-start evidence. The temporary fixtures exercise orphan markers, lost gate, changed prerequisite, interrupted admission, invalid starts and a complete second attempt after a valid no-start. Unrestored private evidence remains outside this check. Reconcile every prefix, process, partial and original pair before live use.
2. The [planner](../probes/H2/post_main_plan.py) charges 3,300 seconds for the eight flagged unresolved operations and the driver refuses an order containing an affected conditional successor pending receipt review. The controls cover balance, nuisance calibration and tipping search. Admission still uses the separate elapsed and peak gates. Review route evidence for every selected operation, including those marked pilot_fixture, before trusting a scheduling slope. A lease estimate cannot establish a comparable work regime.
3. The shared gate function tests post-transfer equality, one second short and transfer failure. Python exercises order, decision, no-start, start marker and verification without entering the fitting path. Require actual check evidence before moving on. Independently reconcile the five smoke and 66 original pilot records, warnings, member outcomes, counts and resource evidence. Review each deferred R1 price and subsequent result separately. Require a reviewed route reader and design controls before timing, plus exact subset, measured transfer allowance, approved digest, lease, command and coordinator release for each batch.

These fixed-input controls support no inferential verdict. Preserve the one cold and three warm measurements, prediction-only access and serial block model-fit attribution limits. Withhold method slopes across unresolved or changed routes and where fewer than three comparable positive points remain. No pilot replacement, timing retry or downstream release follows from this review.
