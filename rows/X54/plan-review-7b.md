# X54 plan review 7b (repeat review of rev 7.1)

**Verdict: amend then implement.** The boundaries, the operating characteristic, the budget
arithmetic, the fractions and the 5.6 guard check out. Two of the fixes create new problems:

- M4's clause construction (a normal bound from the bootstrap SE) changes the registered summary
  that 5.0 and 5.7 still call unchanged, and the per-look moments record of M5 cannot replay it.
- M3's loss-allowance sentence can be read as a red that a 1,000-draw exceedance decides.

Neither change touches a law, a design or 5.0's error levels.

- Plans commit read: `origin/main` `63d5e4942db3` (rev 7.1 commit `413b299a300c`). Diff reviewed:
  `git diff 466bda09 63d5e494 -- rows/X54/` (plan.md, progress.md, `diag/l-seq/`), with
  `plan-review-7.md`'s remediation table.
- cleverly-tmle read at `fbfcb1369` (`origin/main`, unchanged after a fetch), plus `9029c60edc`
  (S-l1's `property_run_commit`) for one timing check. #1236 (`679efc10`) is not in `origin/main`.
- Counts: **blocker 0, major 2, minor 2, nit 3.**
- Scope: only the rev 7.1 fixes and the text they touched (5.2 and 5.3 budgets, 5.6 timing, 5.8,
  test 18, `diag/l-seq/`). n2 was rejected under guide/process.md and is not re-raised.

## Remediations checked

| finding | verdict |
| --- | --- |
| B1 (budgets) | Arithmetic verified: 1,434 × 1.3 × 0.80 = 1,491; fixed R 1,864. Adding the pilot gives 1,491 + 94 (= 65 / 0.9 × 1.3) + 3 = 1,588 → 1,590, and × 1.25 = 1,988 → 1,990. For S-l3: 3,344 × 1.3 × 0.61 = 2,652; fixed R 4,347; 2,652 + 217 (= 150 / 0.9 × 1.3) = 2,869 → 2,870, and × 1.25 = 3,588 → 3,590. The 1.55 calibration applies to today's code: S-l1 ran at `9029c60e` (2026-12-10), and that tree fits the LTMLE subject no faster than `fbfcb1369` (table below), so the 69f2ff1e7 → fbfcb1369 slowdown is already in S-l1's 901 CPU-h and does not compound. The 0.85 for #1236 is not supported (m-a) |
| M1 (boundary) | **No finding.** With interim 3.89 and fail at 3.29 from 3,000, the final z is 2.584 (level 0.00488). The total pass error at the threshold is 0.00498 at grid 0.001 and 0.00500 at grid 0.002, and the futility boundary leaves it unchanged. Exact Clopper-Pearson recursion at p = 0.90 gives 0.004492 (fixed R alone 0.00492). G1's power lies within 0.21 points of fixed R at every drift (the plan's table gives 0.19) |
| M2 (fractions) | **No finding.** S-l2 at 0.80 matches the 0.798 replay at 30.8 cells per configuration (S-l2 has about 36, and correlation pulls the other way). S-l3 at 0.61 is above S-l1's 0.587 at 6.8 cells per configuration, and S-l3 has 5.6. `replay_sl1.txt` holds 0.587, 0.563 and 0.533 |
| M3 (lost fits) | Adopted, but its red sentence is ambiguous (M-b) |
| M4 (clause bounds) | The construction is now declared, but it conflicts with 5.0, 5.7 and M5 (M-a) |
| M5 (per-look record) | Blocks and record test declared. It holds for G1 and G2. For clauses 1 and 2 it fails through M-a |
| M6 (witnesses) | **No finding** on constructibility. A G1 witness exists at 8,000: 7,269 hits pass at 0.005 and fail at z 2.584 (7,270 is the first count that passes). The 0.95 witness reads a CP lower bound of 0.9178 at z 3.89 on 950/1,000 |
| M7, m1, m2, m5 | **No finding.** The text matches the remediation |
| M8 (5.6 guard) | **No finding.** The guard names X187, X238 and F5 0.2.12, it is unconditional, and it records X184 as already in `fbfcb1369`. X185 is also in `fbfcb1369` (#1233). No other M or C row of the audit map (`5835d960`, unchanged since 2026-12-20) names a module that LTMLE reads for its interval. X231 names `longitudinal/structural.py`, which `longitudinal/estimator.py` does not import. X237 names `_support.py` with an in-sample ATE scope. The wall times are 1,590 / 32 = 49.7 h and 2,870 / 32 = 89.7 h, as stated |
| m3, m4 | Fixed. One stale README line remains (n-a) |

Timing check, on one machine with one BLAS thread: `time_fits.py base`, two alternating runs per
tree. The `9029c60e` tree came from `git archive 9029c60edc src tests`, and `cleverly.__file__`
resolved to each tree.

| J, fit | `9029c60e` (S-l1 run) | `fbfcb1369` |
| --- | --- | --- |
| 10 cross-fitted | 0.0687, 0.0517 | 0.0532, 0.0506 |
| 10 in sample | 0.0388, 0.0283 | 0.0252, 0.0247 |
| 39 cross-fitted | 0.0872, 0.0720 | 0.0775, 0.0726 |
| 39 in sample | 0.0434, 0.0394 | 0.0375, 0.0385 |

## Findings

### M-a (major). The clause construction changes the registered summary, and the per-look record cannot replay it

Evidence:
- 5.8 (l.1731-1736) makes clauses 1 and 2 a "normal bound on the log ratio from the registered
  bootstrap's SE of the log ratio (B = 10,000)" at every look, the final look included.
- The registered rule is still a percentile bootstrap. `few_cluster_rule` is in
  `tests/studies/evidence/property_verdicts.py:3376-3413`, and `paired_se_ratio_clause` and
  `paired_positive_se_clause` read it, as `few_cluster_floor.py:45` and `:787` show.
- The plan still says nothing changed. 5.7 (l.1601-1602): "Rev 6.1 keeps the registered rules and
  code unchanged". 5.7 (l.1710): "Not changed. … every rule". 5.8 (l.1712-1714) keeps "every gate
  of 5.0". 5.0 was not edited. The S-l2 and S-l3 modules therefore need a new clause form and a
  new `PROPERTY_RULES` entry that the plan does not declare. Step 6 has no instruction for this.
  5.8's "Code" bullet says it "runs the registered summary and verdict code".
- M5's record test "replays the sequential rule over every look of every gated cell from the
  committed per-look moments". Moments cannot reproduce a bootstrap SE, which needs the per-draw
  rows that a moments record does not commit. What moments do give is the log-scale delta-method
  SE (`few_cluster_moments.se_ratio` and `paired_ratio`, `few_cluster_moments.py:254-303`).
  The plan accepts that this SE disagrees with the bootstrap:
  - test 17 check 2 tolerates 0.005 only at 8,000 draws, and the gap reaches 0.010 at 400
    (5.7 l.1657-1658);
  - S-l1 carries 148 + 1 declared exceptions, heavy-tailed cells
    (`test_few_cluster_point_estimands_record.py:18-30`).
- So, for clauses 1 and 2, the record test can do one of two things. It can trust a stored SE,
  which is the same "pass for the wrong reason" that M5 closed. Or it can recompute a different
  statistic and disagree at looks 1 to 4.
- Test 17 check 2 also compares the delta ends with "the committed bootstrap ends". Under rev 7.1
  those ends are no longer percentile ends.
- The bootstrap also runs again at every look for every open cell. 5.2 and 5.3 do not price
  this. S-l1's single summary at 8,000 cost about 35 CPU-h (l.1420-1422), and the looks add up to
  (1 + 2 + 3 + 5) / 8 of that per open cell.

Remediation, all in this row:
- Declare clauses 1 and 2 of S-l2 and S-l3 as the normal bound on the log ratio with the
  **delta-method SE from the moments** (`few_cluster_moments.se_ratio` and `paired_ratio`) at
  every look. The record test can recompute this from the per-look blocks. It needs no bootstrap
  at the looks, and it matches the Brownian calibration.
- Keep 5.7's heavy-tailed-SE mark ("control clause readings unreliable") on those cells.
- State the change in 5.0 and 5.7. Name the clause form the modules register. Replace test 17
  check 2 for these studies with an exact recomputation.
- If the bootstrap SE is kept instead, then:
  - store each look's SE in `property-looks.csv`;
  - declare in the record test that it checks those SEs only against the delta method, within a
    stated per-look tolerance and with exceptions;
  - price the per-look bootstraps in 5.2 and 5.3;
  - and still amend 5.0 and 5.7.

### M-b (major). The loss-allowance red can be read as decided by a 1,000-draw exceedance

Evidence:
- 5.8 (l.1737-1741) says: "A configuration past its allowance at a look is red from the 3,000
  look on, never before". Test 18(b) says: "a configuration past its loss allowance is red from
  3,000 and not before". Both read naturally as "past at look 1 or 2 ⇒ red at 3,000", and so did
  review 7's remediation ("exhausted at any look").
- Under that reading the 3,000-draw rule is evaded: an early exceedance decides the red. It also
  adds chance reds that the sizing of 5.0 does not count. A configuration with a true lost share
  of 0.008 exceeds `floor(0.01 n)` with probability 0.183 at 1,000 and 0.131 at 2,000. Its
  probability at 8,000 is 0.022 (`binom.sf(10,1000,.008)`, `binom.sf(20,2000,.008)`,
  `binom.sf(80,8000,.008)`). At a share of 0.005 the figures are 0.0135, 0.0015 and 0.0.
- Under the other reading, a red is decided at a fail look by that look's allowance. That reading
  keeps the registered accounting.

Remediation: state that at a fail look k (n_k ≥ 3,000) a configuration is red when the accounting
at n_k fails. An exceedance at 1,000 or 2,000 alone decides nothing. Add the witness: 11 losses at
1,000 and 25 at 3,000 do not read red at 3,000.

### m-a (minor). The #1236 factor 0.85 is not what its evidence shows

The plan says (5.2 l.1542-1545) "about 10% to 25% off a fit". The committed
`time_fits_cache.txt` gives these medians of three runs, as ratios of #1236 to `fbfcb1369`:

| J, fit | median ratio | mean ratio |
| --- | --- | --- |
| 10 cross-fitted | 0.925 | 1.017 |
| 10 in sample | 0.783 | 0.758 |
| 39 cross-fitted | 0.901 | 0.839 |
| 39 in sample | **1.125**, slower | 0.959 |

Weighted by S-l2's cross-fitted and in-sample CPU (977 and 456), the median ratio is 0.926. That
gives a factor of 1.55 × 0.926 = 1.44, not 1.3: S-l2 property 1,646 and S-l3 2,928, against 1,491
and 2,652. #1236 is also unmerged, and without it the factor is 1.55 (1,778 and 3,162). The
smoke's re-projection and the 1.25 return margin absorb the gap, so the impact is low.

Remediation: use 1.45, or state 1.3 as conditional on #1236 with a measured median. Reword the
claim to the median figures.

### n-a (nit). Stale README line

`diag/l-seq/README.md` still describes `boundaries.py` as "interim z 3.29 … 2.678". Mark it as
superseded by rev 7.1's 3.89 and 2.584.

### n-b (nit). The progress note's ratio

`progress.md` l.8 says rev 6.1's figures were "priced 1.5 times too low". The fixed-R totals at the
plan's factor give about 1.3: (1,864 + 97) / 1,520 = 1.29, and (4,347 + 217) / 3,520 = 1.30.

### n-c (nit). Pin the final z with a tolerance

The total at z 2.584 reads 0.0050025 at grid 0.002 and 0.0049811 at grid 0.001: the grid is
discrete in z. Test 18(a) should state the grid and compare the total to 0.005 within about 5e-5,
not to a figure with six decimals.

## Commands and outputs

The scratch scripts in `/tmp/x54-rev71-review` were deleted after this review. Their logic:

- **Final z and OC** (`bnd.py`): a density recursion on the B-scale grid (h = 0.002, FFT
  convolution) at looks t = (1, 2, 3, 5, 8)/8. Pass when Z ≥ 3.89 at looks 1 to 4 or Z ≥ c at the
  final look. Fail when Z ≤ −3.29 at looks 3 and 4. `brentq` finds the c that gives a total of
  0.005.
  - Output: `fail 3.29 from 3000 final z 2.584 one-sided level 0.00488 total at 2.584 0.005003`;
    `no futility final z 2.584 …`; `fail 3.89 from 3000 final z 2.584`.
  - At h = 0.001: `total at 2.584 0.0049811`.
  - OC with the drift's SD at 0.90:
    `0.905 fixed 0.138941 seq 0.137914; 0.91 fixed 0.657491 seq 0.655367; 0.915 fixed 0.971042 seq 0.970628`.
    The two fail boundaries give identical columns.
- **Exact CP** (`cp.py`): a binomial convolution over the looks at p = 0.90. A look passes when
  `beta.ppf(a, x, n−x+1) ≥ 0.90`, and fails from 3,000 when `beta.ppf(0.9995, x+1, n−x) < 0.90`.
  Output: `levels 5.01e-05 0.004883`;
  `exact CP total pass at p=0.90, rev7.1 rule: 0.004492`; `fixed R=8000 CP 0.005: 0.00492`.
- **G1 witness**: `n=8000`, counts that pass `beta.ppf(0.005,…) ≥ 0.9` but not at
  `norm.sf(2.584)` → `[7269]`. The 0.95 witness: `950 /1000 CP lower at z 3.89: 0.9178`.
- **Run-commit timing**:
  `PYTHONPATH=$root/src:$root OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -c "sys.argv=['x','base'];exec(time_fits.py)"`,
  alternating between the two trees (table above). `manifest.json` gives
  `configuration.property_run_commit 9029c60edc…`, and
  `git log -1 9029c60edc` → `2026-12-10 17:20:42`.
- **#1236 ratios**: parsed from `time_fits_cache.txt`, giving `xfit 0.913 insample 0.954
  S-l2-weighted 0.926 factor 1.55*r 1.435`. Budgets for factors 1.3, 1.435 and 1.55: S-l2
  1491, 1646 and 1778; S-l3 2652, 2928 and 3162.
- **Audit map**: the last commit of `861e276f:rows/X151/fixes/regen/screen/audit-map.md` →
  `5835d960 2026-12-21 00:39`. Each M or C row's `scope.md` was grepped for `src/cleverly/…py`,
  giving X231 `longitudinal/structural.py`, X237 `_support.py`, X238 `_support_rows.py` and X290
  `estimators/dose_response.py`; the others name no file. A grep of
  `longitudinal/estimator.py` imports for structural or msm finds `..msm` and `.msm` only.
- **Clause code**: `property_verdicts.py:3376-3413`, `few_cluster_floor.py:45,765-787`,
  `few_cluster_moments.py:247-303`, and `test_few_cluster_point_estimands_record.py:11-30,297-337`.

## Remediation (rev 7.2, 2026-12-21)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M-a | yes | 5.0, 5.7, 5.8, test 18 | delta-method SE from the moments at every look; declared clause form; exact recomputation replaces test 17 check 2 for S-l2/S-l3; heavy-tail mark kept; no per-look bootstrap to price |
| M-b | yes | 5.8, test 18 | red only by a fail look's own accounting; 11/25 and 31-loss witnesses |
| m-a | yes | 5.2, 5.3, 5.6 | factor 1.45; S-l2 1,770, S-l3 3,200 CPU-h |
| nits | yes | README, progress, test 18 | boundaries text, "1.45 times", tolerances 0.002 and 0.0002 |
