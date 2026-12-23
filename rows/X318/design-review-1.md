# X318 study design review 1 (`snmm-clustered-thin`), with the implementation delta

## Part A verdict: run after fixes

0 blockers, 4 should-fix, 2 nits. The laws, truths, controls, gates and accounting are sound. Before launch, fix the
checkpoint tool (S1) and the size of `dense40` (S2). S2 is the only finding that changes a declared size.

Reviewed at cleverly-tmle `e0643751`. Nothing in either repository was changed except this file.

## Pass probability and control power

"Pooled" joins the sizing pilot (4,000 fits a cell) with this review's fits on its own root (1,500 a cell, 3,000 for `packed`,
24,000 for `dense40`). `P` is at the pooled value. "Predictive" averages `P` over the Monte Carlo error of the pooled value.
Every SE-ratio gate passes with probability above 0.9998, also predictively (the spread is 0.64 to 0.82 over sqrt(R), as the design test assumes).

| gated estimate | fits | pooled coverage (MC SE) | pooled SE ratio | P(coverage) | predictive | fit-wide control: coverage, power |
| --- | --- | --- | --- | --- | --- | --- |
| `spread0` first | 60,000 | 0.9540 (0.0028) | 1.007 | > 0.9999 | > 0.9999 | 0.901, > 0.9999 |
| `spread0` modifier | 60,000 | 0.9551 (0.0028) | 1.006 | > 0.9999 | > 0.9999 | 0.900, > 0.9999 |
| `spread1` modifier | 60,000 | 0.9538 (0.0028) | 0.993 | > 0.9999 | 0.9999 | 0.898, > 0.9999 |
| `spread1` contrast | 60,000 | 0.9517 (0.0029) | 0.991 | > 0.9999 | 0.999 | 0.896, > 0.9999 |
| `spread1` level (1,1) | 60,000 | 0.9507 (0.0029) | 0.991 | > 0.9999 | 0.996 | 0.891, > 0.9999 |
| `sizes` first | 60,000 | 0.9540 (0.0028) | 1.018 | > 0.9999 | > 0.9999 | 0.902, > 0.9999 |
| `sizes` modifier | 60,000 | 0.9529 (0.0029) | 1.017 | > 0.9999 | 0.9997 | 0.900, > 0.9999 |
| `packed` first | 60,000 | 0.9569 (0.0024) | 0.976 | > 0.9999 | > 0.9999 | 0.853, > 0.9999; moment 0.911, > 0.9999 |
| `packed` modifier | 60,000 | 0.9556 (0.0025) | 0.977 | > 0.9999 | > 0.9999 | 0.859, > 0.9999; moment 0.910, > 0.9999 |
| `dense` first | 20,000 | 0.9462 (0.0030) | 0.994 | > 0.9999 | 0.974 | none |
| `dense` second | 20,000 | 0.9474 (0.0030) | 1.002 | > 0.9999 | 0.990 | none |
| `dense` modifier | 20,000 | 0.9445 (0.0031) | 1.000 | 0.999 | 0.926 | none |
| `dense` contrast | 20,000 | 0.9473 (0.0030) | 0.997 | > 0.9999 | 0.988 | none |
| `dense40` first | 60,000 | 0.948 (0.0014) | 0.995 | > 0.9999 | > 0.999 | none |
| `dense40` second | 60,000 | 0.949 (0.0014) | 0.992 | > 0.9999 | > 0.999 | none |
| **`dense40` modifier** | 60,000 | **0.9392 (0.0012)** | 0.985 | **0.954** | **0.857** | none |
| `dense40` contrast | 60,000 | 0.948 (0.0014) | 0.994 | > 0.9999 | > 0.999 | none |

- Each control's coverage lies at least 34 of its own standard errors below 0.95, so its interval is wholly below 0.95.
- The predictive column of `dense` carries the error of only 5,500 fits. The four estimates share one design (105 to 114 deciding
  clusters) and average 0.9464. At that value a gate passes with probability 0.99999, predictively 0.998. The joint below uses it.
- `dense40` modifier: the pooled figure also holds the plan's 11,541 prototype fits (39,541 in all). The study's own code alone gives 0.9390 (0.0014) on 28,000.
- Width: 12 gates. The ratio is exactly 1 in every fit of both pilots, so each passes with probability near 1.
- Withheld: no fit of either pilot was withheld or unclassified.
- Primary phase (24 rows, 2,000 fits): 1,835 covered fits are needed for the 0.90 floor. The mean SE over the SD is 0.90 on `packed` and
  about 0.92 on `spread0` and `spread1`, against a floor of 0.80 (at least 5.9 standard errors clear). The standardized bias is at most 0.06
  against 0.25. All 24 pass together with probability 0.999.

**All gates together**, as a product. Estimates of one cell share fits, so this is approximate; the bound by the sum of the misses gives the same digits.

| `dense40` fits | at the pooled values | predictive |
| --- | --- | --- |
| 60,000 (declared) | 0.953 | **0.846** |
| 120,000 | 0.999 | 0.947 |
| 160,000 | 0.999 | 0.964 |
| 60,000, without the modifier gate | 0.999 | 0.987 |

## Findings

### S1, should-fix: every checkpoint made during the run fails. Fix before launch. Does not change the declaration

`study/ckpt.py`, `pack`. The driver writes `<key>.started` before each fit and removes it after (`tests/studies/evidence/replication.py`, `_work`).
`pack` lists every file except `_lock` and `*.tmp`, so it lists the markers of the fits in flight and reads them seconds later, when they are gone.

Evidence: with the study's real worker running 700 smoke fits on two processes in a scratch HOME, four of four packs made during the run stopped with
`FileNotFoundError: ... .started`. The pack made after the run worked. `wait_run.py` would stop with `ckpt-failed` at each push, and no checkpoint
would leave the machine. A lost runner would then repeat the run from zero. `rows/X231/study/ckpt.py` has the same line.

Smallest fix: `not p.name.endswith((".tmp", ".started"))`. With it, four of four packs made during a run worked, and `restore` gave back all 400
checkpoints byte for byte.

### S2, should-fix: `dense40` is too small for its modifier. Changes the declaration (a size, which the plan lets the pilot change)

The plan and the design test size this gate at a true coverage of 0.940 (pass probability 0.993). The evidence now puts it near 0.939,
where 60,000 fits pass with probability 0.954, or 0.857 with the Monte Carlo error. The whole study then falls to 0.846, under the 0.90 rule.
A smoothed estimate, which reads the chance of coverage from each fit's SE and the SD of the 24,000 errors, gives 0.9385.

The plan also says to stop and diagnose when a dense coverage is below 0.945 by more than its Monte Carlo error. The pilot's 0.9400 (0.0037) is.
**Diagnosis, approved:** the modifier has 39.99 deciding clusters, rounds to 40 and keeps the normal reference. A t with 39 df read against the
normal covers 0.9428, and the SE ratio of 0.985 takes it to about 0.939. The fit-wide reading is identical, so this is today's behaviour just above the
switch and not a defect of the rule.

Smallest fix: `dense40` at 160,000 kept fits (100,000 more, about 2.5 to 3.5 CPU-hours, under an hour on 4 cores). At a true 0.9375 it still passes with
probability 0.935. 120,000 is the least that clears 0.90 predictively. Update the docstring table and size paragraph, the design test, the count
of 370,000, and the counts in the brief and `ckpt.py`. State the diagnosis, its owner, and the study's pass probability with and without this gate.
Do not move the band or drop the gate.

### S3, should-fix: no test computes the probability that the whole study passes. Changes the docstring only

`guide/studies.md`, "Sizing", asks the design test to compute it. `test_the_size_gives_the_gates_the_stated_power` sums the coverage misses at a common 0.945 and
checks one SE ratio at 0.95. It leaves out the pilot's values, the controls, the SE ratios as a family and the primary phase, and it evaluates the
`dense40` modifier at 0.940 outside the sum. So it did not show S2.

Smallest fix: a `PROJECTED` table of the pooled coverage and SE ratio of the 17 gated estimates, as in `test_snmm_near_floor_design.py`, and one assertion that
the product with the 11 controls and the 24 primary rows is at least 0.90, with and without the `dense40` modifier. State both numbers in the docstring.

### S4, should-fix: the design test does not pin the thin rows. Does not change the declaration

It compares the draws with `cell.thin` and `study.THIN_MASS` themselves. In an extracted copy, `packed` at (3, 3, 2, 2) in place of (4, 2, 2, 2) passes all 32
tests, and so does `THIN_MASS` at 0.001 in place of 0.000514. `packed` is the law that carries the site claim. Changes of `N_FOLDS` and `MOMENT_FLOOR` do fail.

Smallest fix: assert the literal `thin`, `rare`, `shared`, `weighted` and `skewed` of each cell, `LEAST_ROWS`, `THIN_MASS`, `LOG_WEIGHT_SD`, `REPORTED`, `PRIMARY_REPLICATES`
and the five seeds in `test_the_cells_sizes_and_bands_are_the_declared_ones`.

### N1, nit: the brief commits byte code

`git add -f tests/canonical/snmm_clustered_thin` also adds `__pycache__/*.pyc` (a dry run lists two files), because `-f` overrides `.gitignore`. No
study row data is ignored in cleverly-tmle, so drop the `-f`.

### N2, nit: the resume step does not fetch the checkpoint branch

Setup fetches only `main` in the plans repo, so on a new machine `claude/x318-clustered-thin-ckpt` is unknown. Add `git fetch origin claude/x318-clustered-thin-ckpt` and
the full `git worktree add` line to "Resume".

## Checks

1. **Law: no finding.** Exact rational enumeration over the share and W, written apart from the study, gives all six truths (1.4, 0.4, 0.6, 2.4, 0.7, 3.1). In 400 draws
   a cell, the arm shares, the noise SD, the cluster sizes and the thin counts match plan section 5: six to nine scattered rows, 10 in four clusters, 13 in five, 20 and 10. A
   skipped cluster of a packed cell stays available for a later, smaller count, as the docstring says.
2. **Controls: no finding.** `fit_wide` equals the library before this row: against `6a08da3d`, on four draws of each of the 11 cells, all 264 estimates agree in value, SE, interval
   and df with a difference of exactly 0. Both controls have power above 0.9999.
3. **Pass probability:** S2 and S3.
4. **Something to measure: no finding.** The width gate reads 1 because no dense estimate comes near the switch. It turns red when a count is misread as under 40 in about one fit in six,
   since the t at 39 widens an interval by 3%. It cannot see a misreading that stays above 40. The smallest counts are 94 in `sizes` and `dense` and 166 elsewhere,
   and `references.csv` publishes them. Read the gate as "the t does not reach dense estimates", not as a check of the count's value.
5. **Accounting: no finding in the study.** Property, smoke, pilot and primary roots differ, stream keys have one length, and a key alone decides its draws. A refused
   attempt is redrawn and counted, an undeclared error stops the run, and a missing cell raises. The verdict of a gated row is the conjunction of its gates, and each gate fails on its
   own defect in the design test. For the checkpoint tool see S1.
6. **Declaration:** the red reading and the `gated` policy are declared. See S3 and S4.
7. **Nuisances: no finding.** One correctly specified `GLM` arm, and no cell gates or labels a learner.
8. **Brief:** the paths, the 32 tests, the 382,000 checkpoints and the `gates.csv` columns are right today (S2 changes the counts). The design test also passes without any Parquet
   file, so a lean checkout can run it. For the cost slot: about 0.09 to 0.14 CPU-seconds a fit here, so 370,000 property fits are 10 to 13 CPU-hours. See S1, N1 and N2.

# Part B: the implementation delta `e3dfc2ad..e0643751`

**Verdict: sound. No finding above nit.** The two touched test files, the memory-guard file and the new `s2c` test pass (87 tests).

| finding | fixed? | evidence |
| --- | --- | --- |
| M1 | yes | the warning reads `reference_design is not None`. Putting the old condition back fails the singleton test |
| M2 | yes | the text says that one or two clusters carry most of what identifies the estimate. The (5, 5, 1) panel is withheld in a test |
| M3 | yes | 20 `calibration_s2c` draws keep the committed estimates and coverage flags, with a normal reference. A mutant that divides the count by ten fails it |
| m1 | yes | class Notes and the `contrast()` docstring state the count, its own df and the withholding |
| m2 | yes, as documentation | the comment stands where the rule is applied, and describes the behaviour correctly |
| m3 | yes | a non-finite share raises `ValueError`, tested for `nan` and `inf` |
| n1 | yes | `pytest.approx(rel=1e-10)` on the count and on the interval |

**Memory-guard refit: sound.**

- The records go from 80 to 86: 6 added, 16 rerun with the same counts, 64 untouched. Every clustered record is new or rerun, and the untouched ones are unclustered, where the
  kept columns did not change.
- An independent run of the linear programs gives the shipped `DRAW`, `BAND`, margin 1.35 and worker share 6.75 exactly.
- `BUILT` drops only band readings whose fit allocated at most 0.03% of its buffer term. Every other band reading is above 60% of it, so 0.25 does not sit near any reading. The dropped
  readings stay covered by 1.9 to 3.1 times, and the whole peak of every record is still covered (the least ratio is 1.03).
- Without the filter the band constants degenerate (a fixed term of 58 MB, a buffer constant of 0.01) and the factor would be 4.27. The filter is therefore right for the fit, and
  it hides no under-prediction.
- `STRUCTURAL_FACTOR` 2.0 is the largest reading, 1.835 (`giant-n20000`, a fit that builds no band), rounded up to a quarter. The next largest is 1.64, so the change comes from one
  record. The code and both docs pages agree on 2.

Nit: the remediation note says that the filter skips three "giant" cells. It skips four.

## Remediation (row thread, 2026-12-23, cleverly-tmle `e7b32838`)

| finding | answer |
| --- | --- |
| S1 | fixed in `study/ckpt.py`: `.started` markers are skipped |
| S2 | `dense40` takes 160,000 fits, so the property phase has 470,000. The docstring states the diagnosis (the switch at 40, shared by every clustered estimate, roadmap F28) and the size's reason |
| S3 | `PROJECTED` and `test_the_whole_study_passes_together_with_the_stated_probability`: above 0.99 with the `dense40` modifier and without it. The primary SE-ratio gate is read on its interval, which this review's 5.9 standard errors left out; `packed` clears it by 3.2 |
| S4 | `test_the_laws_and_seeds_are_the_declared_ones` pins the thin rows, the levels, the SDs, the flags and the seeds |
| N1, N2 | fixed in the brief |
