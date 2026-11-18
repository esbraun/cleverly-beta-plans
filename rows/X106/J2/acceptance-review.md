# X106 J2 acceptance review (J2a, J2c)

Independent acceptance review (Opus subagent), 2026-11-18, of `acceptance.md` at `0290c92`
against the comparison plan (rev 2 and the `b3008aa` declarations), plan section 2 and the
procedure. Every cell was recomputed from the committed jsonl files, and the J2c path
comparison was re-run.

## Verdicts

| component | verdict | reason |
| --- | --- | --- |
| a1 shared arrays | READY, recheck the split head before the PR (F2) | M1 1.736 (limit 1.5), M2 lower 1.654 (1.2), M3 upper 0.771 (1.15), P1 ≤ 1.002, P2 upper ≤ 1.027, N1 and N2 pass, 31 configurations bitwise |
| a2 cleaned blocks and designs | REVISE | its only claim is T1. The lower bound is 1.079 against the declared 1.09, so the claim is not met (F1) |
| a3 shared regimen arm | READY, with the same condition as a1 (F2) | its retained-memory claim is in M1 and M2, and it is bitwise |
| a4 presence check | REVISE | its claim rests on T1 and T2 (F1). The declared `from_frame` kernel cell was not reported (F8) |
| c1 hazard state release | REVISE | memory passes (M1 1.941, M2 lower 1.978, M3 upper 1.009). But the bitwise cells miss changed routes (F3), and the N1 wall passes only on a floor whose count, applied correctly, exceeds 30 (F4) |
| c2 hazard budget and override | READY | constants kept, the band of changed outcomes is empty, and the attribute is the only digest difference (reproduced). Amend the H17 listing (F6) |

## Findings

**1. Major. T1 is not met, and the 9-pair run was sized for the wrong limit.** Pilot: geomean
1.137, lower 1.0912. Acceptance (`accept-t1`, 9 pairs, seed 85): 1.109 [1.079, 1.140].
Declaration 1 applies the plan text ("the pilot fixes T1 at the measured lower bound if that is
higher"), so the limit is 1.09. But the 2.2 count against 1.09 from this pilot is **26** pairs;
the 9 in the pilot table is the count against 1.05 (`stats.py` with 1.05 gives 9, with 1.09
gives 26). The run was underpowered for its own limit and fails it. Restating the claim at the
measured 1.079 (packet option a) moves a threshold after the data, which the procedure forbids.

The fallback sentence covers only a *pilot* T1 below 1.05, which did not happen. An acceptance
failure above 1.05 falls under the general rules: 2.2 is not met, so a2 and a4 are REVISE, and
plan 2.5 opens the PR only with them split out. The outcome matches the fallback; the authority
is 2.2 and 2.5. J2a may ship a1 and a3 and claim S8 100k retained memory 1.74x and incremental
RSS 1.66x with wall no worse, plus nonregression on E8, D8, I8 and I32. It makes no wall-time
claim; the descriptive ratios are not claims. To re-open a2 and a4: a new plan revision before any
run that reports this failed run, a fresh pilot, and the count against the declared limit. Address
batch drift: the 7 P2 pairs of the same fixture give 1.194 against T1's 1.109, more than the
within-batch SD (0.036) implies.

**2. Major. The shipped J2a head will not be the measured head.** Every J2a cell ran on
`9fd2f83`, with a2 and a4 included. a2 reverts cleanly (`1d8eb55`). Before the PR, re-run on the
a1+a3 head: the 31 untimed bitwise cells, the M1 and P1 traced runs, and M2, M3, P2, N1 and N2 at
their declared counts (N1 wall at 14, F4).

**3. Major (c1). The J2c bitwise cells miss routes that c1 changed.** `bit-j2c.jsonl` holds
four hazard configurations and one LTMLE survival configuration. The J2c diff changes
`target_hazard_msm` (`hazard.py` hunk at 4313) and `target_mtp` through `_target`
(`test_hazard_mtp.py` changed). It also adds `_path_inputs(capped=False)` on the truncation and
refuter replay. None has an untimed bitwise cell; the implementation review used exact-law
suites (blind to terms that vanish at the truth). Add 10k cells, base against J2c, for hazard MSM, hazard MTP, hazard with two causes, hazard with `step_bound`, and a hazard
post-fit cell (`truncation_curve`, `run_all`, refuter).

**4. Major (c1), minor (J2a). Declaration 2's count is wrong.** The text says "The count formula
applied to differences gives 7". The 2.2 formula on the pilot differences, with s80 and the halved
gap `(0.05 − mean)/2`, gives **14** for long_tmle and **32** for hazard. The figure 7 comes only
when the s80 bound and the halving are dropped. J2a-N1 wall still passes on its ratio (upper
0.987 ≤ 1.10), and a short count only widens a passing interval. J2c-N1 wall passes only on the
floor (ratio upper 1.102; difference upper 0.0218 s, which I reproduce). A count of 32 > 30 is
REVISE under M10. Redesign the measurement before running it again, for example as the median of
several fits per child, declared first. Correct the declaration's arithmetic in the packet; do
not rewrite `b3008aa`.

**5. Minor. "Before any acceptance pair" is not literally true.** `b3008aa` already holds S8
100k acceptance pair 0 (`parent_t` 10161 to 10172; last pilot ended 10091), so the commit came
seconds into the acceptance batch. That pair bears on no declaration; T1, N1, N2 and all J2c runs
(from 12330) followed the commit. The declarations are legitimate and reasoned: 3 rests on
identical 10k refusals in both arms (singular GLM), 4 on the path comparison, which I reproduce.
Reword the packet, and record the 20k and 30k S8 refusals (no failure removed silently).

**6. Minor (c2). The H17 listing is incomplete.** `canonical_hazard_multinode.RATE_SIZES =
(1_600, 2_000, 8_000)`, and the ladder fits `base` at 8,000. The prediction is linear in n
(12,805 B per row), about 98 MiB, far below 2 GiB, but "Studies" asks for every cell. Add the
1,600 and 8,000 rungs, and list the unit fixtures beyond the `PEAKS` rows.

**7. Minor. Some cells ran fewer pairs than declared, and some evidence is missing.**
- Sampler drop-outs (`samples: 0`): J2c-M2 cand pair 1, J2c-N1 cand pair 5 and the pilot
  hazard_t8 base pair 1 leave 6 of 7 and 8 of 9 RSS pairs. Accepted: disclosed, wide margins.
  Fix the poll loop, which ends on any `psutil.Error`.
- `traced-j2a.jsonl` has one run per arm, so the "re-run equal" is not in evidence.
- The `pathdiff` outputs were not committed. My re-run (hazard_t8, n = 3,000) gives 2,042 and
  2,043 paths, differing only at `r.estimator.max_memory_bytes`.
- The bitwise cells record the import path but not HEAD.

**8. Minor. Declared cells were not run or are overstated.** The `from_frame` kernel cell (a4)
is missing, and so is the `SurvivalCTMLE` traced peak, which the packet admits. T2's interval
[0.854, 1.041] includes 1, and all 3 pairs ran the no-a2 arm first (seed 89 draws CCC). "About
half of T1" is a point estimate only.

**9. Nit.** J2c's two traced runs differ by 0.003 MiB: close, not equal.

## Checks that pass

Recomputed statistics, counts and arm means match the packet; arm orders reproduce the declared
seeds. Isolation holds on every run but T2 (explained). Every timed
pair and all 31 J2a configurations are bitwise. M1 and P1 match `traced-j2a.jsonl`.
`bfa58c5..9fd2f83` is docstring only. The J2a untimed list and the read-only search satisfy
"Semantics and witnesses" and "Studies".

## Re-review (packet rev 2, rev 4 declarations)

Reviewed at `7684a1e`: the rev 4 declarations (`436f9dc`), the J2c-N1 count note (`c1ec453`),
J2a head `e96e173` and J2c head `f87e193` (unchanged). I recomputed every rev 4 cell from
`r4-*.jsonl` and `bit-r4-*.jsonl`, and ran `test_longitudinal_fit_cache.py` on `e96e173` (12
passed).

| component | verdict | reason |
| --- | --- | --- |
| a1 | READY | measured on `e96e173`: M1 1.736, M2 lower 1.655, M3 upper 0.928, P1 at most 0.986 (E8 to I32), P2 upper at most 1.015, N1 wall upper 0.973 (14 pairs), N2 passes; 31 configurations bitwise |
| a3 | READY | same cells; bitwise |
| a2, a4 | withdrawn | reverted on `e96e173`. Re-entry needs a new plan revision (declaration 1) |
| c1 | READY | 10 bitwise cells including hazard MSM, MTP, two causes, `step_bound` and post-fit. N1 wall (median of 5 fits, 25 pairs) has difference upper 0.0128 s and ratio upper 1.066, so it passes on either route |
| c2 | READY | H17 now lists the 1,600 and 8,000 rungs (19.5 and 97.7 MiB) |

### Required changes from the first round

1. **T1 and the a2/a4 claim:** done. The claim is withdrawn and no wall gain is claimed. The
   packet adds that round 1's wall gain was partly a2: S8 100k is now 0.90 c/b, against 0.75 in
   round 1.
2. **Re-run on the shipped head:** done. Every J2a timed and traced row records HEAD `e96e173`.
   The sentinel was regenerated, and isolation is true on all 112 timed and 20 traced runs.
   Seeds 93, 95, 97 and 99 reproduce the arm orders. Every pair is bitwise. The traced runs are
   repeated and equal to 0.02 MiB.
3. **J2c bitwise cells:** done. HEAD is now recorded in every bit record. One gap remains (R1).
4. **Count arithmetic:** done. The laps pilot (seed 101) reproduces: ratio count 355,
   difference count 25 (s80 0.0479 s, mean 0.0100 s, halved gap). Seed 103 reproduces the
   acceptance order.
5. **Declaration timing and refusals:** done. `436f9dc` (20:07) precedes every rev 4 evidence
   file, and `s8-refusals.log` records 10k, 20k and 30k (R3).
6. **H17 listing and harness:** done. The sampler continues past a `psutil` error, and no rev 4
   run has a fit stage without samples. `pd_base.json` and `pd_cand.json` are committed.

### J2a branch diff (`70ccd44..e96e173`)

The diff holds `_fit_cache.py`, a1's `cached` call sites, a3 in `fluctuation/iterative.py`,
the decorator, docstrings and the test file. Nothing from a2 or a4 is left:
- no held store, no `covariate_history`, `window_covariates` or `history_design` call site, no
  `_check_presence` change;
- no a2/a4 test or retargeted test (the reverts restore the markov-order and mixed-node tests);
- no docs page change.

Every `_fit_cache` export is still used, and the read-only wording names only a1's arrays.

### Remaining findings

**R1. Minor (c1).** `hazard_postfit` fits `point_survival`, a single treatment node. The
`_path_inputs(capped=False)` rebuild is reached only by multi-node designs, so the multi-node
replay still has no 10k bitwise cell. The route changes only whether the cap applies, and
the implementation review found `truncation_curve` identical on a multi-node fit at n = 3,000,
so I do not hold c1. A `hazard_multi_coin_iter` cell with `_after` would close it.

**R2. Minor.** The pattern repeats: `c1ec453` commits the J2c-N1 count note together with the
first acceptance line of `r4-accept-j2c.jsonl` (one baseline run). The count comes from the
pilot alone, so this is harmless, but "before its acceptance pairs" needs that qualification.

**R3. Nit.** `s8-refusals.log` shows only the baseline arm, while declaration 3 says both arms
refuse.

**R4. Nit.** The `_fit_cache.py` module docstring still opens "Built afresh at each read they
cost time". It leans on the withdrawn wall claim.
