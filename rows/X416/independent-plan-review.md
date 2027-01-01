# X416: independent review of plan rev 1

2027-01-01. **Verdict: amend, then implement.** Plan at plans `c87de917`. Code read and run at cleverly-tmle main `ab7b9df6` (the plan's base `30b94302` plus four new files of X412, none cited by the plan).

**1 blocker, 5 majors, 5 minors.** The design is sound: one plan, one reader, and the old drivers left alone. Each fix is a few sentences. The blocker and M2 change the reading rule, so the amendment gets one more reading. Scripts: [check.py](independent-plan-review/check.py) (seed 416, 30 seconds), [screen_rows.py](independent-plan-review/screen_rows.py), [screen_published.py](independent-plan-review/screen_published.py).

## Does a reader count missing coverage as a hit, and is a registered result wrong?

**The claim is right. No registered result on main that I could check is affected.**

- The fault: `_flags` at `tests/studies/evidence/properties.py:942` turns NaN and infinity into 1. `cell_summary` uses it for coverage and for rejection. The exact limits beside them (line 1037) use a sum that skips NaN, so one missing hit raises the published rate and counts as a miss in the limits that the gates read.
- **Saved rows.** I read the 541 committed parquet tables under `tests/` with a coverage, rejection or hit column: 889 columns, 149 million rows. In one property table the `covered` and `rejected` columns have gaps: `learned_regimen_fold_covariance`, cell R1, 7,259 of 64,000, all withheld. Its own summary never calls the shared one. It publishes .9403 = 53,354 / 56,741, the coverage among shown intervals, and is red with a named owner. Counting the gaps as hits would have given .9471. No saved hit lacks its limits, in any study table that has limits.
- **Side columns.** Sixteen other studies have gaps in secondary hit columns. Most are empty for a whole cell, where the column does not apply. The partly empty ones belong to `ovb_limit_default_level` and `ovb_limit_plain` (that reader refuses a gap), `policy_ratio_interval` (gaps read as misses) and `correlated_contrast_interval` (7 of 4,000 in the control `empty_side`, read as misses: a rate of .4663, or .4671 without them, against a limit of .92).
- **Published tables.** For 265,256 published coverage and rejection rates in `properties.csv` I recomputed the exact limits from the rate. A missing hit would make the two disagree. They agree everywhere but in R1, whose limits are right for its 56,741 shown intervals. Fifteen studies publish no such columns, and two files are empty. For those only the row screen speaks.
- Not covered: tables saved only as CSV or JSON, such as pilots, and a cast made before a row was saved in a table without limits.

## Claims checked

| claim | verdict |
| --- | --- |
| H/S lies in [H/N, (H+W)/N]; the endpoints suffice for a binomial bound | right, derived apart. H/S ≤ (H+W)/(S+W) because H ≤ S |
| a loss moves each coverage leg most when it is all hits or all misses | right for the coverage legs: an exact upper limit does not fall when a success and a trial are added. Wrong for the availability check (B1) |
| `split` gives delivered minimum and shown ceiling, as X405 | right, `asymmetric_wald_properties.py:591–594` |
| the BASE faults in `faults.md` | all reproduced |
| `probes/check.py` recovers after a kill; "no Linux run" | now run on Linux: passes |
| `probes/compare.py`: same bytes directly and through the tool | reproduced on Linux for both studies. The X353 gate table there has 3,301 bytes and another hash than on Windows (m3) |
| code anchors | about 30 opened, all right but one (m4) |
| no registered study moves | right, as the plan stands and with M4's fix |

## Blocker

**B1. A lost fit can make an availability gate pass.** §2 completes a loss with "N+k, W, H+j". W stays fixed, as if no lost fit could have been withheld. The coverage legs are safe, but `shown_only` rests on a separate availability check, and there each loss helps. With 980 kept fits, 20 withheld, 20 lost and a limit of 2%: .0204 fails on the kept fits, .0200 passes on the plan's completion, .0400 is the worst case. **Fix:** a completion has j hits and v withheld with j + v ≤ k. Availability is read at W+k of N+k, and `forbidden` fails on any loss. X353 already reads a lost draw at its worst in each gate (`thin_node_supplement.py:541–575`). Add the numbers above to `test_withheld`.

## Majors

**M1. A shard cannot move to a new machine, which is what snapshots are for.** §3 pins a started shard to one host, refuses a restore elsewhere, and puts the machine names in the plan's digest. Spot machines are deleted with their disk, and `guide/studies.md` says that a shard "resumes from its last verified checkpoint on a machine of the same type when that one is lost". In the prototype the restore on a new machine is refused. A plan that names the new machine refuses the snapshot and also the finished shard 1. Reusing the old token would pass, and would make the check empty. **Fix:** bind run, commit, declaration, index and total, and leave the host out of digest and header. Record each attempt's host, machine type and start in a side list that the restore extends. Keep the absent destination and the rule that the old worker is stopped. With slots in place of hosts the prototype restores and merges all 4. X338's fault (jobs of another audit group) stays refused through index and digest.

**M2. The rule for withheld intervals leaves out rejection rates, where the danger is reversed.** A withheld test is stored as no rejection, so withholding helps a size gate. 126 rejections, 1,400 shown of 2,000, ceiling .08: the upper limit is .0783 on all fits (passes) and .1115 on shown ones (fails). Gates of this form exist (`refuter_calibration_point_properties.py:313`). **Fix:** declare a rule for each gate on any indicator. For a size ceiling the upper leg is (R, S), or (R+W, N) for the worst case. For a power floor the lower leg is (R, N). Add one size example to `test_withheld`.

**M3. One failed fit makes a pilot, replay or audit unreadable.** §3 stops publication on any loss and gives no verdict. Yet §7 sends every new pilot through this runner, §2 explains how to judge losses, and scope asks that a loss count "as the study declared". Failures are often what a pilot measures: three committed `pilot-failures.csv` files hold 105, 136 and 135. Sharding makes it worse. A fit that fails as the only key of its label in a shard raises "every replicate failed", so that shard never seals, while the unsplit run records the same loss and goes on. **Fix:** the plan declares `losses = refuse` or `account`. Under `account` the merge returns rows and records, and verdicts use B1's completions. In a scoped run the two stops (first 20 failed, all failed) are judged at the merge over the whole label. A shard that meets one saves its outcomes, seals, and says so.

**M4. The fault itself stays in the code.** §3 says not to change `_flags`. Every existing study, and each new one that reaches the shared summary another way, keeps a reader that turns a gap into a hit. The rules ask for a defect to be fixed in the row that finds it, and the screens above show that nothing published needs the old behaviour. **Fix:** `_flags` raises when a value is not 0 or 1. I tried it: of 149 tests in `test_evidence_framework.py`, `test_per_replicate_truth.py` and `test_learned_regimen_fold_covariance.py`, one fails. That one, `test_a_cell_summary_is_the_summary_of_the_cells_records`, plants a NaN rejection and expects a 1. Give it a valid flag and add a refusal test. Label the PR `full-ci`, so every study's verdict is recomputed.

**M5. Waves cost up to half of the machine.** Each wave of `jobs` fits waits for its slowest one. With 4 workers, 160 fits of uneven length (log-normal, mean .13 s) take 11.6 s in waves and 5.4 s in one call. 1,500 fits of half a millisecond take 4.1 s and .27 s. **Fix, and simpler:** keep the single pool call and let its task generator stop yielding at the deadline. Admitted fits finish and the result is a clean prefix. `pre_dispatch="n_jobs"` keeps the overrun short: with fits of 1 s and a limit of 2.5 s it ended at 3.0 s, against 4.0 s by default. `_pool` then needs `zip` without `strict` in the scoped branch, and a count of what was admitted.

## Minors

- **m1.** `shown_upper` needs only one shown interval. On a raw ceiling, one shown miss with 999 withheld passes as a control. Ask each such gate to declare a least shown count.
- **m2.** The reader refuses a withheld row that carries a hit. `working_model_few_events` (51,994 rows) and `snmm_few_rows` (30,006) store there whether the hidden interval would have covered, which is evidence about the withholding rule. Name a separate column for it, and say so in the guide, so that it is not dropped when these studies move.
- **m3.** `test_identity` must compare the two routes on the same machine and pin no hash: the X353 gate table differs between Linux and Windows.
- **m4.** `tests/docs_map.py:862` is inside the area for survival laws, not beside the evidence modules. Name the area instead.
- **m5.** Accept Python and numpy booleans as hits, and refuse 1 − 1e-12, text and pandas NA. The prototype does this already; put these four in `test_hits`.

## The early-challenge questions

Section 2a answers all four. The feasibility check was rerun. Missing from its list of routes: a lost machine (M1), and a shard with a single key (M3). The checkpoint header is worth its lines, because a file copied between two live folders passes every folder check. No simpler form of the reader does as well. No estimate, interval or label that a user sees changes, so nothing here is Eric's choice. Zero studies to rerun is right.

## Second reading: rev 2 is clear, free to build

2027-01-01, plan rev 2 at plans `90a76d7d`, library main `ab7b9df6`. Read: the amendment and the sections it touched. **0 blockers, 0 majors, 3 notes for the build.**

- **B1, M2.** I compared all seven rows of the table of adverse completions with a full enumeration of every (j, v): N up to 8, every W and H, up to 3 losses, exact 99% limits. 4,528 comparisons, none wrong. The limits quoted in the X405 table and in the size mutation are right to the digits shown, .080004526 included.
- **M1.** Hosts are out of the digest, identity, receipts and headers. The attempt list keeps them private. The restore test moves a shard to another host and merges it.
- **M3.** Loss policies are declared, and the two stops are judged at the merge in unsplit order. A shard whose only fit fails now seals.
- **M4.** `_flags` refuses anything but 0 or 1, and the one test that planted a gap gets a valid flag.
- **M5.** One pool call, whose source stops. With `pre_dispatch="n_jobs"` and `batch_size=1`, 1,500 fits of half a millisecond take .63 s with 4 workers, against .26 s with joblib's own batches and about 4 s in waves. That is small beside any real fit.
- **m1 to m5** are in. On m2: I counted the 51,994 and 30,006 rows from the committed parquet files. The reading of what those rows mean (a decision beside the earlier interval, and counts of attempts) is right.

Notes:

- **n1. Do not wait for X405.** It is S3 and not built, while section 8 puts its parity first. Build `binary_pairs` here with the tests against the table. Whichever of the two rows merges second switches X405's arithmetic to it, with the unchanged-decision test.
- **n2. A broken study should still stop early.** With both stops at the merge, a shard whose every fit fails runs to its end. Where a shard holds the first 20 keys of a fit cell in unsplit order, and all 20 failed, it may stop at once: the merge would stop for the same reason.
- **n3.** `_flags` serves every study, so the strict version needs the `full-ci` run the plan asks for. A study that turns red there has a gap the screens missed. Report it, do not loosen the check.
