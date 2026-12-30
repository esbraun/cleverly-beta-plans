# X353: closing reading of the six floors

Scripts and outputs: [independent-review-4](independent-review-4/). The report calls that folder `scratch`.

**Both parts are clear for this measurement. Lift the hold.** All 912 required cells pass. The six floors stay **6, 12, 5, 5, 5, 5**.

**0 blockers · 0 majors · 3 minors**

## Part A

**1. Seven repairs and four faults.** Five closed, two incomplete. The original four fault trials all behaved safely on copies (`faults.py`, `faults.out:2–13`).

| Third-review finding | Result |
|---|---|
| Replicate identity | **Minor, partial.** Replacing 100, 104, 105 with 101, 102, 106 preserved all three ID totals and was refused for kept rows. An estimate with no kept rows can escape the check. See 2. |
| Mixed checkpoint | No finding. Swapping in the same key’s pilot file broke the digest. An unsealed checkpoint was discarded before draw zero (`measure_six.py:143–168,356–367`). |
| Frozen verdict | No finding. Refused before reading (`measure_six.py:465–470`). |
| Checks before sealing | **Minor, partial.** Pilot reconciliation and property replay now precede sealing. Range validation still runs only on read. Removing a range before sealing produced a seal the reader refused. An inserted zero-length range passed. Validate contiguous, strictly increasing ranges before publication too (`measure_six.py:82–83,132–140,168,217–218,366–367`, `ranges.out:2–4`). |
| Entire key lost | No finding. Empty moments now reach the failure decision (`measure_six.py:414–415`, `check_measure.out:31`). |
| Interrupted seal | No finding for interruption. Atomic rename leaves a partial file that triggers restart. An already truncated final `seal.json` stops safely on both read and restart. The recovery statement in `independent-review-3-check.md:12` applies to `seal.partial` (`measure_six.py:75–79,360–363`). |
| Fault accounting | No finding. Setup failures, pilot differences and look differences count toward failure (`check_measure.py:24–45,137–139,314–330`). |

**2. Numerical changes — no finding.** The diff changes validation, restart and comparison behavior. It changes no estimate, bound, look or cell on a sound run. The earlier comparison reports 3,096 pilot cells and 314 looks across 39 keys (`check_measure.out:43–48`, `plan.md:297`).

**Replicate edge case.** `measure_six.py:90–106` iterates surviving cells. When siblings survive but the adverse regimen is entirely lost, the same substitution in its mean’s loss IDs passed both checks with **8,000 records and 7,997 distinct IDs**. The cell still failed at 3,000 (`edge.py:9–27`, `edge2.out:2–4`). Conversely, a fit represented entirely by individual losses is refused even if complete. The study raises when no regimen remains and records a whole-fit loss instead (`few_cluster_longitudinal_designs.py:311–316,968–972`). Check every declared, nonexcluded estimate against kept and both kinds of lost IDs. All four actual losses were whole-fit losses, and every actual range matched the prescribed slices (`record.out:4–11`).

## Part B

**3. Replay — no finding.** After empty-folder extraction, the documented command reproduced `six-floors.out` byte for byte. It prints verdicts only. Selecting the 912 required terminal rows, sorting by cell, rounding to five decimals and formatting to four reproduced `six-cells.csv` byte for byte. Direct four-place rounding differs (`six-floors.md:25–29`, `measure_six.py:475–489`, `export.out:2–3`).

**4. Independent judgment — no finding.** From stored moments I recomputed 1,385 looks through first decision, including exact coverage and loss bounds, standardized bias, both log-ratio bounds, heavy-tail restrictions and adverse loss imputations. All decisions agree. Maximum absolute terminal bound difference was below 2 × 10⁻¹⁵ (`judge.py:8–92`, `judge.out:2–5`, `few_cluster_sequential.py:47–67,278–325,404–436`).

| Gated quantity | Least favorable terminal bound | Limit |
|---|---:|---:|
| Coverage | 0.900156 | ≥ 0.90 |
| Bias, lower and upper | −0.203902, 0.204293 | within ±0.25 |
| Licensed paired ratio | 0.678163 | < 0.80 |
| Shown SE ratio | 1.188085 | ≤ 1.20 |

`judge.out:6–40` gives all bounds for the five smallest margins across G1/G2/C1/C2, the five largest C2 readings, ten random cells (seed 353) and all five tied at one loss. The CSV reports complete-case bounds. The adverse imputations also pass. At `six-cells.csv:142`, C2 rises from 1.075470 to 1.077193.

**5. Completeness — no finding.** Both mechanisms and both scaled laws apply at each count. I derived the flags from committed pilot cells and fresh pilot moments. The union has zero missing, extra or differently flagged cells (`gates.py:20–79`, `gates.out:9–21`, `few_cluster_longitudinal_pilot.py:237–246,287–302,362–392`).

| Design and fit | Counts | Derivation |
|---|---|---|
| `k1_l2_none_end`, in-sample | 6–20, 30, 39 | Always versus never gives 17 × 4 = 68. The two means from 12 give 11 × 4 × 2 = 88. |
| `k2_l2_censored_end`, cross-fitted | 5–20, 30, 39 | Each scaled estimand gives 18 × 4 = 72. Always versus never adds both step laws for 144 total. Always and never means give 144. Rule and adverse versus each of always and never give 288 plus 36 equal-step rule versus never = 324. Rule and adverse means give 144. |

The plan selects supported labels and makes no hardest-design claim (`plan.md:273–284`). Other end designs have higher historical arm-mean floors, including 30 cross-fitted and 39 in-sample (`point-floors.csv:88,312`).

**6. Provenance — no finding within the record.** Both record blobs match `ea9f0340`. The tool blob matches `5555df3d` there and at the reviewed checkout. All 216 seals agree with `run.json:2–9` and library `71d6b412`. Seed 20261230 is keyed by stream, design, size, count and replicate. The streams are pilot, step, property and property-step (`few_cluster_longitudinal_designs.py:714–743,950–954,1351`). Only committed flags enter from the old study (`measure_six.py:293–313`). All ranges start from zero per fit. Six earlier log hashes match successive prefixes. No restart, retry or job error appears (`record.out:2–12`).

**7. Published claims — minor.** In `six-floors.md:14`, change **8,000 draws to 1,000** for the 1.1881 bound. The estimated-mechanism rule mean locked at 1,000. Rule versus always kept that fit running to 8,000 (`six-cells.csv:363`, `k2_l2_censored_end__unequal40__j11/property-looks.csv:13`, `looks-state.json:1`). The next ratios 1.1746 and 1.1709, minimum coverage 0.9002 and maximum loss of one agree (`six-cells.csv:264,257,667`, `judge.out:30–34`).

No finding on the table, look counts or work (`six-floors.md:7–16`). The five counts are 722, 92, 5, 1 and 92. There were 72 pilot, 38 step and 106 property keys, including 18 added to 88. Phase times total 254.9 minutes. “No error” holds for job completion. Four handled overflow exceptions were counted as losses (`six-floors.log:72–74,111–113,218–219`, `record.out:4–12`).

## Limits and commands

The archive lacks raw draws, per-draw seeds, an executing-tool digest and a hardware inventory. It supports the declared execution but cannot independently prove the exact executable, four physical cores or absence of any earlier computation. Earlier checkpoint contents were unavailable. No new measurement was drawn. Both worktrees stayed clean.

PowerShell commands below use the checked interpreter wrapper with source paths first, bytecode disabled and one numerical thread. `repeat.py:5–14` runs the documented `read --commit` command and captures terminal rows.

```powershell
git -C plans diff ff246d6b 5555df3d -- rows/X353/probes/floors/
git -C plans diff 5555df3d HEAD -- rows/X353/plan.md
git -C plans ls-tree ea9f0340:rows/X353/run
git hash-object record/six-floors.tar.gz record/six-floors.log
git -C plans log -7 --format="%h %p %ci %s" ea9f0340
foreach ($h in '5555df3d','ea9f0340','HEAD') {
  git -C plans ls-tree $h rows/X353/probes/floors/measure_six.py
}
. ./scratch/checked.ps1
foreach ($s in 'unpack','repeat','export','faults','edge','ranges','gates','judge','record') {
  Invoke-CheckedPython "scratch/$s.py"
}
git -C plans status --short
git -C tmle status --short
```
