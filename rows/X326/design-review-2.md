# Design review 2 of ovb-limit-plain (X326, Part B)

Code: cleverly-tmle 529f304b (main merged). Design: plan rev 7. Raw pilot: 4,000 draws of each of the ten fits.

**Verdict: queue after fixes.** One blocker, no should-fix, five nits. The blocker is a small harness fix. It changes the declared study module, and the pilot stands. The joint probability that every gate passes is at least **.980**.

## Cells

`joint.py` computes the table from the raw blocks and calls none of the study's functions. "Miss" is the summed probability that a gate of the fit fails: both coverage families, the controls, the old rule, refusals, scope, paired levels and the primary bias. The error of the pilot is integrated over.

| fit | draws | summed miss | lowest predicted coverage at .95 | at .975 | pilot draws with a refusal | lowest in-scope share |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| C5 | 60,000 | .0194 | .9311 | .9633 | 0 | 1.000 |
| C10 | 24,000 | < .0001 | .9390 | .9684 | 0 | 1.000 |
| B5 | 24,000 | < .0001 | .9394 | .9688 | 0 | .998 |
| B10 | 24,000 | < .0001 | .9383 | .9682 | 0 | .998 |
| B0 | 20,000 | < .0001 | .9463 | .9728 | 0 | .989 |
| LC10 | 20,000 | < .0001 | .9407 | .9693 | 0 | 1.000 |
| LB10 | 20,000 | < .0001 | .9428 | .9709 | 0 | 1.000 |
| LB0 | 20,000 | < .0001 | .9505 | .9753 | 0 | 1.000 |
| AC10 | 24,000 | < .0001 | .9426 | .9711 | 1 | .999 |
| AB10 | 24,000 | < .0001 | .9391 | .9693 | 2 | .998 |

The misses sum to .0195, so all gates pass together with probability at least .980, with the adaptive cells included. The sum is a valid bound under any dependence between cells.
One cell holds it down: `C5_atc_lower__measured`, with .0095 at .95 and .0099 at .975. The next is `B10_atc_upper__measured`, at .00002.
The design test passes (101 tests in its background run).

## Findings

### 1. Blocker: a draw with a negative nu^2 never reaches the refusal gate

- What happens: `read_estimand` gives such a draw a NaN `estimate` (`ovb_limit_plain.py`, the `withheld` ends). In the run, `fit_property_rows` passes each draw's rows through `invalid_rows` (`tests/studies/evidence/replication.py`). That check excuses a NaN `std_error` on a withheld row, but not a NaN `estimate`.
- Evidence: `neg.py` sends pilot draw 2892 of AC10 through `fit_property_rows`. It is recorded as a failed fit, `invalid_result: non-finite estimate for row (row 5)`. All 20 rows of the draw are lost, 16 of them valid, and no withheld row is kept.
- Effect on the gate: the refusal rate reads 0 whatever the number of these refusals, so the clause passes for the wrong reason. The declared reading "refusals: a defect suspect" can never fire for this cause. At the pilot's rates about 6 draws of AC10 and 12 of AB10 would go this way.
- Effect on the diagnosis: outside the driver a recorded failure stops the call, so one such draw makes `diagnose()` raise `RuntimeError`. With the correct nuisances such a draw is unlikely.
- Effect on the numbers: small. The losses stay far below the 1% bound (240 of 24,000), and no verdict is expected to move. But the run would publish failure files with the wrong class, and the refusal gate would be empty.
- Why the test misses it: `test_a_negative_second_moment_withholds_its_estimand_alone` calls `measured` and `rows_of` directly and skips the row check. The pilot skips it too.
- Smallest fix: give the withheld ends a finite `center`, the estimate itself (`result[estimand].psi`), and say in a comment that no verdict reads it. `fix.py` tried this on the same draw: both draws are kept, with 4 withheld rows. The other way is to let `invalid_rows` excuse a NaN `estimate` on a withheld row. The summary and the accounting rules give the same result with NaN or finite values there, but that edit touches code that every study shares.
- Add a test that sends such a draw through `properties._fit`, and update the assertion that the withheld `estimate` is NaN.
- It changes the declaration (the study module), so it must land before the declaration commit. It needs no new pilot.

### Nits

None of these changes the declared gates.

1. `diagnose()` keeps no checkpoint and opens no failure record, so an interruption or one recorded failure loses 24,000 refits. Calling it inside `replication.checkpoints` and `replication.recording` avoids that. This would edit the study module only if it is done there; the caller can do it instead.
2. The brief's checkpoint script writes the archive straight into the tracked folder. If `wait_run.py` stops a slow push during `tar` (its limit is 4 minutes), a cut-off archive is committed later. The files are packed again, so nothing is lost, but the count in "Finish" step 1 is then wrong. Write to a scratch name and `mv` it. Changes the brief only.
3. The brief's restore line and "Finish" use `$RUN` and `$PLANS` without sourcing `x326-env.sh` first. With an empty `$RUN` the restore writes to the root folder. Changes the brief only.
4. `wait_run.py` also writes `x326-run.log.ckpt.log` and `x326-run.log.ckpt.stamp`, which the brief's scratch list leaves out. Changes the brief only.
5. The 300,000 checkpoint files average about 1 KB, so the checkpoint branch adds roughly 300 MB or more to the plans repo, whose `.git` is 564 MB here. Say in "What follows" that the row thread deletes the branch after the merge. Changes the brief only.

## The earlier findings

1. **C5's draws: fixed.** At 60,000 draws its miss is .019.
2. **The old rule's control: fixed.** `miss_probabilities` reads the plain share and its binomial error, and the docstring says why. My own reading of that share also gives a miss of 0.
3. **The diagnosis: fixed, except for the stop in finding 1.** `diagnose()` exists and is tested.

## What was checked and holds

1. **Adaptive arm.** The lowest predicted coverage is .9391 and .9693, both on AB10. No cell comes near .925 or .958, so no shortfall needs approval.
   The mean errors of the representer and of the outcome regression are .217 and .108 for AC10, and .216 and .043 for AB10, at n = 2,000. At 8,000 they are .114 and .060, and .115 and .027. sqrt(n) times their product falls from 1.05 to .62 and from .41 to .28, by the committed summary.
2. **Refused draws cannot bias the reading by much.** The 99% upper bounds of the refused share are .0019 (AC10) and .0023 (AB10). If every refused draw missed, the lowest coverages would still be about .937 and .967.
   The sign of nu^2 depends on the fitted propensity and the treatment, not on the outcome. Two of the refused draws have a representer error above 1 and the third has .97, against a mean of .22, so the learner is the cause. No parametric draw refused, in 32,000.
   The reported draws just short of a refusal do not hide a defect: the 23 with a representer error above .5 cover about .93 at .95 and .96 to .97 at .975.
3. **Primary phase.** `LimitRefused` is a recordable error, so a refusal costs that draw for all ten ends and is counted against the 1% bound (40 of 4,000). About 1 to 2 are expected per adaptive fit. This path is right as written, and finding 1 concerns the property phase alone.
4. **Diagnosis.** One draw of each adaptive cell from `diagnose()` equals my own refit exactly, from the declared sample seed and fold stream. It uses the same keys, counts and `summarize_properties`. Its errors are those of a parametric fit (.13 and .045; .12 and .027, over 12 draws).
5. **The merge of main.** It changes survival and data-frame code only. 25 pilot draws over all ten fits, refitted now, equal the stored blocks exactly, labels and refusals included (`replay.py`).
6. **Runner brief.** I ran a smoke of all eight shards at `--replicates 8` and merged them. Every shard was complete, a finished shard ended at once when run again, and the merge wrote its record without touching the repo.
   The checkpoint script, run for two runners against a local remote with a second push, kept every file. The restore gave back shards identical to the originals. The process id in the brief is the group leader, so its stop command addresses the whole run.
   The declared guards (clean pushed tree, thread variables) were read and not run. I did not test a kill in the middle of a shard, and nothing was pushed.
7. **Shard split.** A declared shard holds 32,500 keys, and shard 8 holds 72,500. By the pilot's block times the property phase costs about 88 CPU-hours, or 11 a shard, before the primary phase. The split of 3, 3 and 2 shards is balanced if the primary phase costs about 11 CPU-hours. Fill the blanks from the smoke.

The scripts `joint.py` (output in `joint.txt`), `neg.py`, `fix.py` and `replay.py` lie beside this file.
