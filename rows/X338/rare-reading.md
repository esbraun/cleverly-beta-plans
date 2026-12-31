**Yes. The stopped shards may resume under the amended rule with their existing checkpoints.**

0 blockers · 0 majors · 2 minors

## 1. The rule — no finding

Sound for this exception. The classifier uses generated outcomes, so it depends on the data. It uses no fitted estimate, interval or gate. Three failures were already known when the list was fixed.

`rare_separated.py:14–28` maximizes the sum of nonnegative signed margins. A positive sum means at least one strict improvement in logistic likelihood with none worse, including quasi-separation. Scaling into the box loses no direction. Phase 2 reproduced exactly the 21 IDs in `rare-failures.md:16` and `run_shard.py:45–70`. All 21 raised the singular-information DataError for always at node 2 here. Rare pairs 149, 151, 500, 502, 2515, 2518 and 3499 completed. No coverage or gate was inspected.

Rare has one fold and four static plans. The reference runs first, then bounded and plans-only (`_msm_cumulative_bound_law.py:39–43,302–344`, `msm_cumulative_bound.py:819–831`). The node 2 design on followers is 1, W, L2 (`sequential.py:4213–4228,4262–4315`). Across 4,000 draws the two Y classes' W ranges strictly overlap at L2=1 in every plan. This forces the W slope and the margin there to zero. Only always has pure L2=0 strata, exactly 21, all Y=1. These are quasi-separated. Another 181 ordered lower strata cannot separate with that common slope. Both treatments also have W overlap within every prior discrete history. Node 1 regresses a carried fractional prediction on 1,W. Interior targets require zero directional change, so the binary test does not apply there or to targeting (`glm.py:12–22`, `sequential.py:5253–5275`). This is no guarantee against other numerical failures. They still stop.

## 2. Gate isolation — no finding

The 20 gated streams total 412,000 pairs. Rare has zero pilot draws and no gates or quotas. It contributes its own readings and terms. Pairing and summaries filter by stream, the ordinary stop reads O alone, and the primary uses C4 (`msm_cumulative_bound.py:53–77,129–132,311,350–357,406–418,443–445,485`, `msm_cumulative_bound_pilot.py:68,291–328`, `canonical_msm_cumulative_bound.py:35–40`). Both Rare cells are diagnostic. Failure accounting skips them and gated clauses read only their own two arms (`msm_cumulative_bound_properties.py:34–48,199–231,288–308`, `property_failures.py:3154–3166`). No other decision or narrative dependency found in the available sources.

With an allowed failure present, identical GLM failures in all 20 gated streams returned 4. Primary, wrong ID, wrong node, wrong plan and comparison-message records each returned 4 before launch, during polling and on final scan. Both expected forms were accepted. A forced `_check` mismatch raised AssertionError, was unrecordable and the simulated child exit 1 propagated (`msm_cumulative_bound.py:567–588`, `_failures.py:31–42,85–88`, `replication.py:400–433`, `run_shard.py:109–134,177–181,211–232`).

## 3. Disclosure — one minor

Chronology and counting — no finding. `rare-failures.md:3,16–18,40` dates the amendment 2026-12-31 after launch, reports seeing failure lines 501, 2516 and 2517 only, and replaces the 15-singular-fits-per-shard rule. For F actual failures and H hits per arm, report H/(4000−F) and [H/4000, (H+F)/4000]. At F=21 the range spans 0.525 percentage points.

**Minor 1.** Carry the timeline onto the study page. “Named beforehand” in `plan.md:289` can suggest pre-launch registration. The page commitment in `rare-failures.md:18` covers counts, bounds and exceptions but omits the chronology and superseded rule. Include them or link the amendment, identify the data-dependent missingness, and label fitted-only summaries including the separate plan contrast (`plan.md:250`). The page named at `canonical_msm_cumulative_bound.py:56` is absent. The readings compute fitted means only (`msm_cumulative_bound.py:379–389,409–414`).

## 4. Earlier shards — no finding on available versions

Compared with 0299c979, the capped wrapper at 2cbfd6c2 and the current wrapper change failure handling and logging. The child command, seeds, partition and checkpoint writer are unchanged (`run_shard.py:177–199`, `msm_cumulative_bound_properties.py:51–88`). Completed records, including failures, reload unchanged. Interrupted unfinished work can accrue an attempt (`replication.py:363–375,452–483,645–650`). Resume rescans old records. Apply that same scan to completed older shards too, since the old cap could admit a different singular failure and merge checks keys and completeness without enforcing the new exception (`sharded_run.py:276–325`).

## 5. Other checks — one minor

**Minor 2.** `run_shard.py:109–116` matches fragments. On Rare 501 the stand-in accepted “regimen 'always' at node 2: GLM: different failure. The usual cause is separation” and returned 0 despite `rare-failures.md:11,22`. Match the two specific DataError forms at `glm.py:417–422,734–741`. No third matching source found in the pinned GLM. Its separate extreme-probability error at `glm.py:436–442` correctly stops.

## Limits and commands

Verified both requested HEADs and Python 3.13.7 loading `cleverly` from the library source. No study run. Could not verify prior viewing, actual shard contents, the missing 71f85742 wrapper blob, unpublished page or phase 3 fit claims. Windows stand-ins replaced Linux locks, sysconf, `/proc` accounting, process groups and child execution. Linux resource limits were untested.

PowerShell with absolute library source and root first on PYTHONPATH, bytecode disabled, one numerical thread and lazy fetching disabled. Used `Resolve-Path`, `Get-ChildItem`, `Get-Content`, `Select-Object`, `Select-String`, `ForEach-Object`, `Measure-Object`, `Set-Content`, `Add-Content`, `Tee-Object`, `rg`, read-only Git `rev-parse`, `log`, `show`, `diff`, `rev-list --objects --missing=print`, `ls-files -t` and Python `-c` checks, `rare_separated.py 2 4000`, `fits.py`, `overlap.py` and `standin.py`.
