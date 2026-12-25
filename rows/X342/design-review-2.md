# X342 design review 2, before the run

**Verdict: queue as is.** The two should-fix findings are fixed, and no law, cell, size, seed, threshold or row changed. There are 0 blockers, 0 should-fix findings and 3 new nits. No nit needs a change before the run.

Reviewed: cleverly-tmle `26c1458e` against `e2bcbdb6`. S1 is `band-t-reference-stochastic`. S2 is `in-sample-design-width-clusters`. The probes are `probe.py` and `rep.py` in `/tmp/x342-design-review2/`.

## The six findings

| finding | first severity | state | evidence |
| --- | --- | --- | --- |
| 1. The declared truth of the ratio cells was on the wrong scale | should-fix | Resolved | `_truth_findings` on 40 smoke replicates of each S2 design (1,440 rows) returns no finding. With the old `truth()` put back, it returns 10 |
| 2. `NARROW_CEILING` was a number | should-fix | Resolved | It is now `{"j68_wide": 0.95}`. The verdict and the failure rule both read it. With the ceiling set to 0.70, both turn red. The shared test indexes it by cell in the same way |
| 3. No code led from the summary to `studied_clusters` | nit | Resolved | `design_verdicts` does this. See the next section |
| 4. The wide control differs from `j68` in more than width | nit | Answered | The law module has a comment. Its wording is slightly wrong, as new nit 2 says |
| 5. The design tests left out some clauses | nit | Resolved | The S1 sum has the pointwise control. The S2 primary has the SE-ratio clause. Each added term is 0.000. The S1 primary SE-ratio clause stays out of the sum, and a comment gives the reason. The S2 sum is still 0.005 |
| 6. The S1 declaration differs from the plan in two places | nit | Not checked here | It is recorded in the plans repository, which I did not read |

## What the fixes touched

| check | result |
| --- | --- |
| Reading of one red cell | I turned each of the 36 cells red in turn and read the table back from CSV. All 36 give the pair that `regenerate.py` declares. The five `label_supported` cells do not move the pair |
| Reading of red designs | All 64 patterns of the five designs and the wide control agree with my own code of the rule |
| Test of the truths | It fails when the old `truth()` is put back |
| Test of the ceiling | It fails for a ceiling of 0.90, for a missing cell and for an extra cell |
| Tests of `design_verdicts` | I tried four wrong versions: no shrunken control, the ATE alone, positive cells alone, and the wide control ignored. At least one test fails for each |
| Both design modules | 65 tests passed. Ruff check and format are clean on the files that I checked |

## What did not change

- The commit touches five files. The only S1 file is its design test, so the S1 pilot and declaration are untouched.
- I loaded the old and new S2 modules side by side. The designs, the replication keys, and every declared cell's size, replicates, seed, role and target are equal.
- The property rows of 8 replicates of each of the six designs are identical in the old and new code. So are the estimates and truths that the pilot reads, on 8 pilot draws of each design.
- I reran all 4,000 pilot draws of `j50`. The five rows repeat the committed CSV in every digit. I did not rerun the other pilots.

## New findings

### 1. Nit. `design_verdicts` must read the corrected summary, and its docstring does not say so

The shared driver turns a cell red for lost replicates after `summarize_properties` returns (`correct_properties` in `tests/canonical/regenerate.py`). I dropped 61 of 6,000 `j50` replicates, which is past the bound of 60. On the uncorrected summary the reading is still 40 clusters. The published `properties.csv` holds the corrected verdicts, so the reading is right when it uses that file. I confirmed the order of the two steps by reading the driver, not by a run. The docstring could say "the published `properties.csv`".

### 2. Nit. The comment on the wide control overstates one probe

The comment in `_design_width_clusters_law.py` says that 3 columns read .96 to .98 "under both" the constant propensity and the single draw. Only the .96 reading (1,500 draws) had both. The .98 reading (4,500 draws) had the constant propensity with redraws. The conclusion that width causes the low ratio still holds.

### 3. Nit. No design test evaluates the ceiling inside the failure rule

The design tests check that a rule exists for `narrow_past_limit`. They do not run its judge. I ran it, and it is right. An error there would show only if `j68_wide` lost a replicate. One test at two ceilings would close this.

## Limits

I did not run the full suite, the shared evidence tests on registered copies, or either study at size. For part of the work, up to about four of my processes ran at once and some probes took longer than a minute, which is over the limits that I was given.

## Remediation

All three nits are adopted at cleverly-tmle `2a4b6a21`: two docstrings and one test. The loop ends here.
