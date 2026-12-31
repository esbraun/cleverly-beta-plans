# X338: second independent reading of the repaired study

Scripts and outputs: [study-reading-2](study-reading-2/). The report calls that folder `scratch`.

**No. Do not start the pilot at `05dc4009`.**

**2 blockers, 4 majors, 3 minors.** Collection can declare after losing evidence of an ordinary stop. It can also reject sound blocks from machines with the same code digest.

## 1. Closure of the ten findings

| First reading | Result |
|---|---|
| B1 Invalid rows | **Open, blocker.** Missing coefficient codes can erase losses. Contradictory reference hits can pass. |
| B2 Lost evidence | **Open, blocker.** Prefix clipping and some exact interval readings are still lost. |
| M1 Identity and completeness | **Closed for collection and declared merge.** No finding for wrong stream, shifted or repeated IDs, foreign blocks, smoke, mixed phases or short streams. Resume is covered under M3. |
| M2 E2 exposure | **Closed on the supplied record.** IDs 2000–5999 are documented as phase 0. The probe checks phase 0 and the pilot uses 1. `design-review.md:186`, `build_probes.py:60–79`, `msm_cumulative_bound.py:48–50`. |
| M3 Recovery | **Partial, major.** Resume trusts a failure list that collection rejects. The new record boundary allows replay before commit. |
| M4 Dispatch and limits | **Partial, major.** No finding on eight disjoint shards of 850 blocks. Limit enforcement still fails. |
| Minor 1 Citation | **Pending, minor.** The pinned comparison is cited in `build-report.md:65`. The study page is still promised at `study-answers.md:13`. |
| Minor 2 Seed reduction | **Retained, minor.** E2 pilot 2361 and C3 declared 3101 still share both 32-bit seeds and have distinct data identities. `msm_cumulative_bound.py:754`, `extra.out`. |
| Minor 3 No successful fit | **Partial, minor.** An empty stream gets zero probability. An entirely empty collection still raises. |
| Minor 4 Exact loss | **Closed, no finding.** Leads of 180 and 181 in 6,000 respectively did and did not reopen. `msm_cumulative_bound_pilot.py:291–294`, `edges.out`. |

The other two majors are in section 2. Study filenames below are under `tests/studies/`. Each named script has matching `.out` evidence.

**B1.** In O, 320 losses of W intervals among 16,000 draws stopped collection with exit 1. Blanking just those `terms` gave exit 0 and `declare`, with 15,680 draws for every coefficient. Both grouping and counting skip nulls. An invalid eligibility character also hid the losses. In C4, replacing just the open rows changed stop to declare with 5,100 reference hits in the codes and 5,700 in the gate. Require a code on every bounded row, validate its alphabet and compare its reference bit to the paired row. `msm_cumulative_bound.py:244–267,293–315,414–426`. `faults.py`, `collect.py`, `extra.py`.

**No finding** for missing coverage, ratio, reach, identity, target, truth, primary limits or required shown limits. The reader refused a code showing `never` while the gated row said it was withheld. Missing status on shown or open rows and some missing interval names still passed. `faults.out` lists every column by arm. Pairing and phase checks are at `msm_cumulative_bound.py:212–241,279–292` and `msm_cumulative_bound_properties.py:51–62,182–219`. A complete C4 alone gets cell verdicts. The whole-run check is separate at `tests/canonical/sharded_run.py:280–325`. `check.py`, `extra.py`, `recovery.py`.

## 2. Can sound draws stop?

**Major.** Exact equality to a locally recomputed truth rejected sound 50-pair Parquet blocks for C8, I8, C9, S4 and O. Single-threaded Nehalem and Haswell OpenBLAS kernels produced the same code digest. C8 read .08953206460046204 versus .08953206460046202. C4 passed both. Freeze common truths or bound numerical tolerance and check coverage against the stored truth. `_msm_cumulative_bound_law.py:266–302`, `msm_cumulative_bound.py:228–230`. `cross.py`, `edges.py`.

**Major.** A passing C4 stream with two identical shown estimates raised `ZeroDivisionError` building readings. Report an undefined SE ratio when spread is zero. `msm_cumulative_bound.py:343–363`, `msm_cumulative_bound_pilot.py:326–335`. `extra.py`, `collect.py`.

**No finding** for either inclusive endpoint, withheld public intervals, near-cut R and H through Parquet, or coefficients absent by design. E2 accepted nine names with four known truths and refused a missing required name. `_msm_cumulative_bound_law.py:230–263`, `msm_cumulative_bound.py:229–236,249–257,767–781`. `edges.py`, `extra.py`.

## 3. Failures and collection

**No finding for a recorded fit failure in a complete collection.** One exception replaces both rows with one failed ID. Gates use successful pairs only. One failed C4 pair left 5,999, a failed block left 5,950, and both forced exit 1. Shared declared accounting turned both gated cells red even with passing gate counts. Standalone summary accepted inconsistent failure metadata. `msm_cumulative_bound_pilot.py:146–153,235–244,279–321`, `msm_cumulative_bound_properties.py:223–231,294–310`. `recovery.py`, `collect.py`, `edges.py`, `check.py`.

**No universal exit guarantee.** Collection fitted nothing and returned 1 for every completed stop and 0 for each computed declaration, including B1’s false pass. With no successes, concatenation raises before a decision. With another stream present, failed C4 got probability 0 but whole predictive probability omitted it and stayed near 1. The whole decision stopped. `msm_cumulative_bound_pilot.py:243,251–254,285–321,352–359`. `collect.py`, `edges.py`.

## 4. Limits and restart

**M3.** Removing six failures from a record left its row digest valid. Resume reported completion with zero failures. Collection refused the missing IDs. Validate the same partition before reuse. Interrupting just before JSON replacement replayed IDs 0–2 including the failure. After replacement none repeated. This matches the block boundary in `plan.md:289`, without exactly-once fitting. `msm_cumulative_bound_pilot.py:123–141,154–177,232–240`. `recovery.py`.

**M4.** Six failures on the last block returned shard exit 0 twice. At 21 recorded CPU-hours resume dispatched another block. CPU counts completed block work, excluding interrupted work and startup. Memory sums the largest block peaks without worker identity. Simulated workers peaking at 7 and 1 GB stopped because the first reported 7 twice. Native Windows import fails on `resource`. `msm_cumulative_bound_pilot.py:35,143–165,179–216,348–351`, `pilot-brief.md:11,26`. `recovery.py`, `limits.py`, `native.py`.

**No finding** for completed blocks across timed stops. Five starts fitted IDs 0–4 once each and retained failure 1. CPU and failure totals above their limits prevented further dispatch. Wall time and memory history reset per invocation. `limits.out`, `recovery.out`.

## 5. Saved readings and design

**B2.** One private-seed C7 fit clipped 8,039 of 12,000 prefix retention values. The bounded row counted 5,248 node clips and `detail` contained only node histories. The verifier reads prefix retention but the writer drops it. Two trial public limits on opposite sides of a non-target reference truth also produced identical seven-digit detail. Save prefix diagnostics and exact coverage bits or lossless limits. `plan.md:222–224,254–257,284`, `msm_cumulative_bound.py:575–584,680–712,806–852,891–911`. `evidence.py`.

**No finding** for gated public versus plug-in hits, I8 centres, paired counts, reach splits or storage of O and Rare plan comparisons. Complements are derivable. Keep the blocks or checkpoints because collected rows drop detail. `msm_cumulative_bound.py:295–316,349–388,721–749,849–852`, `msm_cumulative_bound_pilot.py:242`, `msm_cumulative_bound_properties.py:104–106`.

**No gate, law, size, seed or cell moved.** The diff adds identity and naming helpers and replaces target lookup. `_msm_cumulative_bound_law.py:104–124,244–263`, `msm_cumulative_bound.py:40–160,694–708`.

## Scope and commands

No pilot or study run. I used synthetic blocks, single-stream collection fixtures, simulated workers and one C7 pair. I could not verify historical E2 files, absent large artifacts, the future page, live machine limits or the CPU forecast. Windows tests used a memory stand-in after checking native import. All three worktrees were clean.

I used `git show 05dc4009`, `git diff --check e7f08e4c 05dc4009`, `git rev-parse HEAD`, `git status --short`, `Get-Content` and `Select-String`. `replay.ps1` reproduces the individual `env/Scripts/python.exe -B` commands with the import assertion, single-thread settings and kernel selection. `check.py` is the fault portion of the copied first-reading script.
