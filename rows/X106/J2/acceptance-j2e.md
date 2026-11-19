# X106 J2e acceptance packet: one clever-weight base per regimen

Plan: [comparison-plan.md](comparison-plan.md), rev 5 and its two notes. Design review:
[design-review-j2e.md](design-review-j2e.md). Implementation review:
[implementation-review-j2e.md](implementation-review-j2e.md). Baseline main `51e1f9a`;
candidate `claude/x106-part-j2e` head `61211aa`. Evidence: `evidence/2026-11-19-j2e/`.
Machine: the cloud class of J2 (4 cores, 15 GiB, thread variables at 1).

## Declarations (written before the acceptance pairs)

Pilots (`pilot.jsonl`, all pairs bitwise on the normalised digest, isolation ok):

| cell | pilot (5 pairs) | count rule | pairs, seed |
| --- | --- | --- | --- |
| J2e-P2 `hazard_t8` 100k incremental RSS, c/b | 0.999 [0.995, 1.004] | 7 against 1.05 | 7, seed 109 (shared with P3) |
| J2e-P3 `hazard_t8` 100k wall, c/b | 0.979 [0.935, 1.026] | 7 against 1.15 | 7, seed 109 |
| J2e-N1 `hazard` 10k RSS, c/b | 0.985 [0.970, 1.000] | 7 against 1.05 | 8, seed 111 (shared with wall) |
| J2e-N1 `hazard` 10k wall, median of 5 fits, c/b | 0.993 [0.860, 1.146] | 51 on the ratio against 1.10; 8 on differences against the 0.05 s floor (mean −0.001 s, upper 80% SD 0.030 s, halved gap 0.026 s) | 8, seed 111, judged on the floor |

Acceptance pairs and descriptive cells run from `runs2.sh`, committed with this section. The
descriptive cells: retained traced bytes at 20k for `hazard_separable`, `hazard_backward`,
`survival_drtmle` and `survival_ctmle`, and at 100k for `hazard_competing` (two causes), one
run per arm (`bitcells.py --retained`); `hazard_t8` at 1m, one pair, seed 115.

## Claim

J2e cuts what a hazard survival fit retains: at 100k an eight-horizon fit keeps 158.0 MiB in
place of 243.5 MiB (1.54x), with identical results (normalised digest) on 18 configurations and
no regression in peak memory or wall time. The traced peak and the stage RSS do not move,
because the clever weights are built after the per-horizon targeting states are released (J2c).

## Results

| cell | runs | baseline | candidate | ratio [95%] | limit | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| J2e-M1 `hazard_t8` 100k retained traced, b/c | 2 per arm (`traced.jsonl`) | 243.48 MiB | 158.02 MiB | 1.541 | at least 1.4 (B = 243.5 MiB ≤ 299) | pass |
| J2e-P1 `hazard_t8` 100k traced peak, c/b | 2 per arm | 443.38 MiB | 443.38 MiB | 1.000 | at most 1.01 | pass |
| J2e-P2 `hazard_t8` 100k incremental RSS, c/b | 7 (`accept.jsonl`, seed 109) | | | 1.003 [0.999, 1.006] | upper at most 1.05 | pass |
| J2e-P3 `hazard_t8` 100k wall, c/b | 7 | | | 1.015 [0.973, 1.058] | upper at most 1.15 | pass |
| J2e-N1 `hazard` 10k wall, median of 5 fits, c/b | 8 (seed 111) | 0.184 s | 0.185 s | 1.010, upper 1.061; difference upper 0.011 s | 1.10 or 0.05 s floor | pass |
| J2e-N1 `hazard` 10k incremental RSS, c/b | 8 | | | 0.976 [0.968, 0.985] | upper at most 1.05 | pass |

The repeated traced runs agree to 4 KiB on retained bytes (158.024 and 158.020 MiB; 243.477 and
243.475 MiB) and to 8 KiB on the peak; the plan asked for equality, and the spread is
allocator noise three orders below the effect. Every timed pair was bitwise on the normalised
digest with isolation checks passing (sentinel `J2e`, the code hash of `hazard._cell_fits`,
`sentinels-J2e.json`).

**Bitwise.** `bit-base.jsonl` against `bit-cand.jsonl` (head `61211aa`): 18 of 18 equal on the
full digest, the summary and the warnings, with equal and positive normalised counts (8 to 32
records). The first candidate run at `8503079` (before the review's test and comment changes) is
kept as `bit-cand-8503079.jsonl` and was also 18 of 18. The normaliser self-test passes on both
arms (`selftest-base.json`, `selftest-cand.json`): a nonzero baseline tail, a candidate field
one column too wide and a writable candidate field each trip it, and a change in the last kept
column changes the digest.

**Mutation controls** (`mutations.log`, the run after the implementation review): all eight
fail tests in `tests/unit/test_hazard_clever_views.py`, each by name; the single-node
`r = 0` mutation keeps the source anchor of `test_boundary_node_variance.py` and is caught by the
new per-arm value witness.

**Descriptive** (one run per arm, `desc-*.jsonl`, digests equal in both arms):

| fixture | n | retained, base to cand | traced peak, base to cand |
| --- | --- | --- | --- |
| `hazard_separable` (four regimens, two causes) | 20k | 77.6 to 60.5 MiB | 338.0 to 338.0 MiB |
| `hazard_backward` | 20k | 23.3 to 19.7 MiB | 63.7 to 61.9 MiB |
| `survival_drtmle` | 20k | 32.9 to 29.2 MiB | 61.0 to 57.9 MiB |
| `survival_ctmle` | 20k | 42.2 to 40.4 MiB | 174.1 to 172.3 MiB |
| `hazard_competing` (two causes) | 100k | 162.4 to 119.7 MiB | 369.8 to 369.8 MiB |
| `hazard_t8` incremental RSS, one pair (seed 115) | 1m | 4,404 to 4,389 MiB (0.997) | |

At 1m the stage peak does not move, as at 100k; the retained field falls by the arithmetic of
the plan (eight records of 61 MiB each per regimen fall to one).

**Write search** (design review finding 12): `grep -rnE "hazard_clever\s*(\[[^]]*\])?\s*(=[^=]|\+=|-=|\*=|/=)" src tests` matches only the five producers' `hazard_clever=clever` keyword arguments, no write; `grep -rn "hazard_clever" tests/studies tests/canonical` finds no use.

**Checks:** the targeted test files (hazard, separable, collaborative, drift, point survival,
repeats, node bounds, boundary node: 1,262 passed plus `test_drift_retention.py` 29 passed and
the new file 10 passed), ruff, mypy (258 files clean), `python -m tests.prose` (ledger
unchanged), `tests/unit/test_documentation_prose.py`, and the Sphinx build with `-W` (clean).
The full suite is left to CI.

## After the acceptance review

[acceptance-review-j2e.md](acceptance-review-j2e.md) is READY WITH CHANGES; every finding is
adopted here.

1. **Mutation history.** The first mutation run (before the implementation review) did not catch
   the multi-node "base from r = 0" mutation; the multi-node test then gained its witness (the
   static arm weights only the rows that followed it, the coin also weights rows that did not).
   In the final run only that witness catches it; `test_hazard_time_varying_multinode.py`'s value
   check, which the design review expected to fail, does not, because it covers the backward
   pass, not `_cell_fits`.
2. **Absolute values** (means over the acceptance pairs; plan 2.2 reports whole-process peaks):

   | | baseline | candidate |
   | --- | --- | --- |
   | whole-process peak RSS, `hazard_t8` 100k | 735.9 MiB | 736.4 MiB |
   | whole-process peak RSS, `hazard` 10k | 263.8 MiB | 263.5 MiB |
   | whole-process peak RSS, `hazard_t8` 1m | 4,921.8 MiB | 4,907.2 MiB |
   | incremental RSS, `hazard_t8` 100k | 448.1 MiB | 449.3 MiB |
   | incremental RSS, `hazard` 10k | 16.4 MiB | 16.1 MiB |
   | wall, `hazard_t8` 100k | 13.26 s | 13.44 s |

3. **Template items.** Mode E for every derived value; the record's field narrows from `(n, T)`
   to `(n, horizon)` (declared in rev 5). Studies: none move or regenerate, since every derived
   value is bitwise. Rollback: revert a producer commit and delete that producer's test in
   `tests/unit/test_hazard_clever_views.py` (the tests sit in `8503079` and `9dfaa3b`). The
   implementation review's REVISE finding and the others are resolved in `9dfaa3b` and
   `61211aa` (rev 5 note after the implementation review); this acceptance review read the
   result in place of a separate re-review. Follow-ups: the post-merge `hazard_t8` 100k check on
   main, then the a2/a4 profile (rev 5).
4. **Run order.** Traced seed 104 is declared in `runs1.sh` only and sets only the arm order. The
   passing self-test (02:21Z) ran after the baseline bitwise cells (02:13Z); only `selftest()`
   changed between, so it checks the same normaliser. The rev 5 note after the implementation
   review was committed after the mutation re-run and the `61211aa` bitwise run it describes.
   The acceptance pairs started about 2 s after the declaration commit; the first fit takes
   17 s, so no result predates it.
5. **1m.** Nothing was traced at 1m; the retained figure there is the plan's arithmetic, not a
   measurement.
6. **Loaded copies.** A loaded result's field is unshared but not writable (unpickling gives a
   read-only array); the field comment now says "unshared copies" (head `4390ed4`, a comment,
   test and roadmap change after `61211aa`; the roadmap now states the 243 to 158 MiB figure).
   Rev 5 change 8's "writable" is wrong in the same way.

## Post-merge check

#722 merged as `2e52eb6` (main) on green CI, after one rerun of a 3.11 shard that lost its
runner at 49 minutes with no log. `postmerge.jsonl` (`postmerge.sh`, seeds 117 and 119), main
against its parent `51e1f9a` at `hazard_t8` 100k: retained traced 243.47 to 158.02 MiB (1.541,
as before merge), incremental RSS 448.4/451.5/448.7 against 449.5/447.5/447.7 MiB over 3 pairs
(unchanged), every run bitwise on the normalised digest with isolation passing.
