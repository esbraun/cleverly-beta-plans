# X54 (l) S-l2/S-l3 property code: review detail (tmle 021bc0d7e4c)

Verdict: fix first. Probes: /tmp/p1.py .. p6.py, mutation runner /tmp/mut.

## Restart probes (/tmp/p4.py, the constructed five-look key of the unit tests)
- A: killed after look 2 with one licensing table, resumed with another: no error, one key holds decisions under both.
- B: state file missing, slices kept, licensing changed: 10 of 30 cells read at 3,000 with about 1,000 present
  draws and 2 to 4 lost, so 2,000 draws became G1 misses. No error in run_key.
- C: audit.parquet missing on resume: key finishes "done" without property-audit-rows.parquet; replay_differences = [].
- D: slice json present, parquet missing: FileNotFoundError (loud, but not the documented start-over).
- E: every fit lost: all cells fail at 3,000, files publish, replay clean. Correct.
- F: 2% of rows vanish with no lost record: run finishes; only the replay's final count check reports it.
- G: every slice repeats the first slice's data under new ids: replay_differences = [].
- H: repeated replicate ids: caught through differing looks (block assignment), not through rid1/rid2.

## Decision rule
- Mixed imputation against the code's vertices (/tmp/p3.py): 24 settings (log-normal SEs, one SE of 20x/100x/300x,
  n 1,000 to 8,000, k 3 to 80; normal errors), extremes and means mixed for error, SE, IID SE: excess 0 in every one.
- The mean-error vertex uses the kept mean, the registered rule the shown mean. Negligible while losses are <= 1%.

## Heavy SE tails: chance that clause 2 passes at a true ratio of 1.2 / 1.3 (/tmp/p2.py, 1,500 paths)
| SE law | fixed R | sequential |
| --- | --- | --- |
| log-normal sigma 1 | 0.007 / 0 | 0.007 / 0 |
| log-normal sigma 2 | 0.028 / 0.001 | 0.045 / 0.005 |
| 50x at 1/250 | 0.009 / 0 | 0.027 / 0.011 |
| 200x at 1/1000 | 0.038 / 0.001 | 0.369 / 0.293 |
| 1000x at 1/5000 | 0.185 / 0.199 | 0.834 / 0.764 |
In the 200x, true-1.3 case nearly all passing looks had kurtosis <= 20 (0.292 of 0.293): the rare SE had not appeared.
(The "lowkurt" zeros printed for the 1.2 rows of the rare laws are NaN kurtosis from constant samples, not marks.)

Real draws at the declared bounds (/tmp/p5.py, p6.py; probe stream, 1,115 to 4,000 draws, 15 estimates each):
k2_l2_censored_end j4 cross-fitted known; k2_l2_censored_end unequal j6 in-sample estimated; k3_l3_none_end j6
cross-fitted known; k2_l3_censored_end unequal j4 cross-fitted estimated. 1 of 60 cells above kurtosis 20, max/mean <= 9.
Plasmode pass rate at true 1.2 (12 cells, 1,000 paths): sequential 0.002 to 0.009, equal to fixed R within 0.002.

## Lost-fit allowance (/tmp/p1.py), chance of red by availability
| true lost share | fixed R | sequential |
| --- | --- | --- |
| 0.006 | 0.000005 | 0.0035 |
| 0.007 | 0.0009 | 0.027 |
| 0.008 | 0.022 | 0.118 |
| 0.009 | 0.157 | 0.339 |
At 0.011 the allowance holds at R = 8,000 with 0.21, and at one of the first three looks with 0.59.

## Sizing
1 - boundary_pass = 1.77e-9 per cell. S-l2: 448 keys, largest 1,672 cells, 0.00027 raises. S-l3: 180 keys (not 168),
largest 912, 0.00016. Total keys 752, not 740.

## Mutations that all 38 tests pass (/tmp/mut)
1. ratio imputation vertices replaced by constants; 2. G1 denominator = kept draws; 3. interim pass z 3.29;
4. fail z 2.0; 5. lost < allowance instead of <=; 6. covariance dropped in se_ratio; 7. covariance dropped in paired_ratio
(6 and 7 also pass test_few_cluster_moments.py; the S-l1 record tests were not run).
Caught: no G1 at fail looks, no lock, G2- imputation removed, boundary_pass unlicensed constant.

## Remediation (cleverly-tmle `1a3f6510`, plan rev 7.5)

| finding | disposition |
| --- | --- |
| B1 mixed restarts | Fixed: `stamp_of` in state, slices and finished keys, refused on a mismatch; slices also carry their fits and range; kept plus lost draws checked at every look; tests for each path. |
| M1 adverse removal not read by the driver | Fixed: the gates table; the regimen leaves the fit; cost projected on the gated cells. |
| M2 step latent | Conditional: threaded only if the step pilot licenses a key. Plan 5.9. |
| M3 heavy tails | Fixed: own kurtosis and a pilot flag defer a pass to the final look. Plan 5.8. |
| M4 weak tests | Fixed: threshold-straddling witnesses; each listed mutation now fails a test. |
| m1 availability | Fixed: exact bounds at interim looks. Plan 5.8. |
| m2 replay | Id sums and the audit file checked; an independent refit sample goes in the property brief. |
| m3, m4, m5, m6, m7 | Fixed (start over on a missing file; memory and I/O errors raise; flags validated; 752 keys; packing by expected draws). |
| m8 record-time items | Fixed at `b47e41b4` (own thread, two Opus medium reviews): clause rule, combine, floors, record check and module lists in `few_cluster_longitudinal_record.py`. `properties.csv` publishes the positive and control rows; the diagnostic arms stay in the moments. Looks and lost draws are Parquet in the record. A control row's `passed` reads clause 1 on every law, with the licence in `gated_decision` and the floors. `point-floors.csv` counts cells left undecided beside a red row, which the evidence page states. The combine takes the property stream only: the `rerun` stage of 5.0 is needed only if the design test lists a key at the cap. Left for registration: registry entry, `regenerate.py`, `MOMENT_RECORD_FILES`, `red_cells.py`, `document.py` and the page. |

## Re-review (2026-12-22, Opus medium) and its remediation (cleverly-tmle `72727724`)

Fixes confirmed, lost-share characteristic reproduced to 0.000005, neither rule anti-conservative,
and removing a regimen changes no other estimate (four designs, 1e-9). Verdict: fix first, for one
hole, then ready.

| finding | disposition |
| --- | --- |
| major: row checkpoints inside a first slice carried no stamp | Fixed: the declaration's digest is in the checkpoint's name; test. |
| minor: the driver's use of `exclude` untested | Fixed: driver test. |
| minor: the heavy-tail flag is weak at the largest counts | Pooled over size laws and mechanisms; the limit is stated in plan 5.8. |
| nit: two changed checkouts share a stamp | A property shard refuses a changed checkout. |
