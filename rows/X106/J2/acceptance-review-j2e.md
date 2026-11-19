# X106 J2e acceptance review: one clever-weight base per regimen

Stage: implementation acceptance (independent reviewer, 2026-11-19). Reviewed:
[acceptance-j2e.md](acceptance-j2e.md) against plan rev 5, "Rev 5 changes after the design review"
and "Rev 5 note after the implementation review" in [comparison-plan.md](comparison-plan.md),
X106 `plan.md` 2.1, 2.2 and 2.4, the scaling review procedure, both J2e reviews, every file in
`evidence/2026-11-19-j2e/`, and `git diff 51e1f9a..61211aa` in `/tmp/claude-0/wt_j2e`. I
recomputed every number from the JSONL with my own script (scipy t and chi-square, same rule as
2.2), not with `stats.py`. Nothing in the code, evidence or packet was edited.

## Verdict: READY WITH CHANGES

Every declared cell is present, counted as declared, judged against its declared limit and
passes with margin. Pilots are not counted (label `pilot` against `accept`, separate pair
indices). All 5 + 5 pilot pairs, 7 + 8 acceptance pairs, the 1m pair and the 4 traced runs
completed with `isolation_ok`, the expected heads (`51e1f9a` / `61211aa`), imports under the arm
worktree, a differing J2e sentinel and equal normalised digests. Bitwise coverage is the plan's
12 existing cells plus the 3 rev 5 cells plus the 3 design-review cells (`node_bounds`,
`repeats=2`, weights): 18 of 18 equal at `61211aa` and at `8503079`, normalised counts equal and
positive (8 to 32). The descriptive savings match the plan's arithmetic to 0.1 MiB (M1: 85.45
measured against 85.5 MiB predicted; `hazard_competing`: 42.7 against 42.7; separable, four
level pairs: 17.1 against 17.1). The claim stays inside the evidence. The changes below are
packet edits: missing disclosures and template fields. None moves a verdict.

Code: the diff matches the plan (a base built once per regimen, or per level pair on separable,
frozen, each record keeping `base[:, :t]`; collaborative built narrow and frozen). The
single-node anchor `q[r][:, None] * inverse, 0.0)` stays once in `_cell_fits`. No existing test
changed. Implementation-review finding 1 is fixed in `9dfaa3b` (per-arm witness, lines 111-117),
and the anchor-preserving control fails only that test, by name. I re-ran the new file,
`test_boundary_node_variance.py`, `test_hazard_time_varying.py` and
`test_hazard_time_varying_multinode.py`: 179 passed. The write search reproduces: five keyword
producers, and no hit in `tests/studies` or `tests/canonical`.

## Findings

1. **should: disclose the uncaught mutation in the first block of `mutations.log`.** The
   pre-review block records `hazard_base_r0_multi: PASSES (NOT caught)`, then a caught line for
   the same control, so the multi-node witness was strengthened after a control failed. The
   procedure says to report all retries and failures. Also, in the final run this control is
   caught only by the new witness in `test_a_multi_node_*`, not by the existing iterated-mean
   value check (`test_hazard_time_varying_multinode.py`), which design finding 11 expected to
   fail. Required: one sentence in "Mutation controls" stating both facts.
2. **should: report whole-process peak RSS and absolute values (plan 2.2).** Plan 2.2 asks for
   incremental stage RSS reported beside whole-process peak. The packet gives neither the peak
   nor the absolute baseline and candidate values for P2, P3 and N1 RSS. Required: add them
   (table below: 100k peak 735.9 / 736.4 MiB, 10k 263.8 / 263.5 MiB, 1m 4,921.8 / 4,907.2 MiB;
   incremental 448.1 / 449.3 MiB and 16.4 / 16.1 MiB; wall 13.26 / 13.44 s).
3. **should: add the procedure template items the packet leaves out.** (a) Mode E, with the
   declared record change (`hazard_clever` goes from `(n, T)` to `(n, horizon)`), which is why the
   digest is "normalised". (b) Study impact: bitwise, so no study moves or regenerates (2.4). (c)
   Rollback, as the plan note amends it. The tests are in two commits (`8503079`, `9dfaa3b`), not
   one. A plain `git revert` of a producer commit does not remove its tests, so say that the
   revert must also delete that producer's `test_a_*` tests. (d) Remediation status of the REVISE
   implementation review: findings 1 to 8 are addressed in `9dfaa3b` and `61211aa`, and no
   separate re-review was written (this review covers the re-check). (e) Follow-ups with owner:
   the post-merge 100k rerun on main (2.5) and the a2/a4 profile (seed 113).
4. **minor: disclose the ordering facts git and file times show.** (a) Traced seed 104 is
   declared only in `runs1.sh`, which was committed at 02:24:25. The traced runs ended at
   02:25:36 after 69.1 s of run wall, so they started at about 02:24:27, after the commit. Seed
   104 sets only the arm order, which does not affect tracemalloc counts. (b) The passing
   self-test (02:21) ran after the base and `8503079` bitwise cells (02:13), not before them as
   design finding 3 says. Between those runs `f19cd4d8` changed only `selftest()` and
   `bitcompare.py`, so the self-test checks the normaliser that produced `bit-base.jsonl`. (c)
   The "Rev 5 note after the implementation review" was committed (02:24:15) after the mutation
   re-run (02:18 to 02:21) and the `61211aa` bitwise run (02:23:58) that it describes, and
   `9dfaa3b` was committed (02:20:28) while that re-run was in progress. (d) The declarations and
   `runs2.sh` were committed at 02:29:49. `accept-t8.log` ends at 02:33:42 after 230.4 s of run
   wall, which puts the start at about 02:29:51. That is consistent with commit-then-run but
   cannot exclude an overlap of a second or two. No acceptance result could exist before the
   commit, since the first run takes 17 s. Required: one short "Order of runs" paragraph.
5. **minor: the 1m retained sentence is arithmetic.** "The retained field falls by the
   arithmetic of the plan" is correct (1e6 x 8 x 8 B = 61 MiB per record, eight per regimen down
   to one), but nothing was traced at 1m. Required: say "not measured at 1m".
6. **minor (code, may follow up): the save test does not assert writability.** The field
   comment says a loaded result holds "writable, unshared copies". The test checks values,
   widths and no sharing, not `flags.writeable`. Add the assertion or drop "writable".

Checked and sound: the traced repeats are not byte-equal (retained within 1.5 KiB in the
baseline and 4.1 KiB in the candidate, peaks within 7.5 KiB across all four runs). The packet
discloses this, and the M1 and P1 verdicts hold for any choice of run. N1 wall was sized and
judged on the 0.05 s floor (pilot n = 8 there, against 51 on the ratio), as rev 4 declaration 3
allows, and it also passes on the ratio. Arm order is seeded at random per pair, not ABAB. The
procedure allows that, and the earlier J2 rounds used the same harness.

## Recomputed numbers

| cell | pairs / runs | baseline | candidate | recomputed | packet | limit, verdict |
| --- | --- | --- | --- | --- | --- | --- |
| P2 pilot, RSS c/b | 5 | 449.0 MiB | 448.6 MiB | 0.999 [0.995, 1.004], n = 7 | same | sizing only |
| P3 pilot, wall c/b | 5 | 13.81 s | 13.52 s | 0.979 [0.935, 1.026], n = 7 | same | sizing only |
| N1 pilot, RSS c/b | 5 | 16.3 MiB | 16.1 MiB | 0.985 [0.970, 1.000], n = 7 | same | sizing only |
| N1 pilot, wall c/b | 5 | 0.181 s | 0.180 s | 0.993 [0.860, 1.146]; ratio n = 51; diff mean -0.0011 s, s80 0.0304, gap 0.0255, n = 8 | same | sizing only |
| M1 retained, b/c | 2 per arm | 243.477 / 243.475 MiB | 158.024 / 158.020 MiB | 1.541 | 1.541 | at least 1.4, pass |
| P1 traced peak, c/b | 2 per arm | 443.381 / 443.379 MiB | 443.378 / 443.374 MiB | 1.000 | 1.000 | at most 1.01, pass |
| P2 incremental RSS, c/b | 7 | 448.1 MiB | 449.3 MiB | 1.0025 [0.9988, 1.0063] | 1.003 [0.999, 1.006] | 1.05, pass |
| P3 wall, c/b | 7 | 13.26 s | 13.44 s | 1.0146 [0.9732, 1.0576] | 1.015 [0.973, 1.058] | 1.15, pass |
| 100k whole-process peak | 7 | 735.9 MiB | 736.4 MiB | not in packet | none | none |
| N1 wall, c/b | 8 | 0.1840 s | 0.1855 s | 1.0101, upper 1.0610; diff upper 0.0105 s | 1.010, 1.061; 0.011 s | 1.10 or 0.05 s, pass |
| N1 incremental RSS, c/b | 8 | 16.4 MiB | 16.1 MiB | 0.9762 [0.9679, 0.9845] | 0.976 [0.968, 0.985] | 1.05, pass |
| 10k whole-process peak | 8 | 263.8 MiB | 263.5 MiB | not in packet | none | none |
| 1m incremental RSS | 1 | 4,403.9 MiB | 4,389.2 MiB | 0.9967 (peak 4,921.8 / 4,907.2 MiB) | 4,404 to 4,389 (0.997) | descriptive |
| `hazard_separable` 20k | 1 per arm | 77.6 / 338.0 MiB | 60.5 / 338.0 MiB | retained / peak | same | descriptive |
| `hazard_backward` 20k | 1 per arm | 23.3 / 63.7 MiB | 19.7 / 61.9 MiB | retained / peak | same | descriptive |
| `survival_drtmle` 20k | 1 per arm | 32.9 / 61.0 MiB | 29.2 / 57.9 MiB | retained / peak | same | descriptive |
| `survival_ctmle` 20k | 1 per arm | 42.2 / 174.1 MiB | 40.4 / 172.3 MiB | retained / peak | same | descriptive |
| `hazard_competing` 100k | 1 per arm | 162.4 / 369.8 MiB | 119.7 / 369.8 MiB | retained / peak | same | descriptive |
| bitwise, 10k | 18 cells | `51e1f9a` | `61211aa`, `8503079` | 18 / 18 equal, normalised 8 to 32, equal per cell | same | pass |
| self-test | both arms | 6 / 6 true | 6 / 6 true | all four checks plus two clean passes | same | pass |
