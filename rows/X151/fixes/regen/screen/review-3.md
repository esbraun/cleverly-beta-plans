# Design review 3: the re-run briefs (2026-12-22, Opus, medium)

Reviewed: the first drafts of `brief-rerun-gcp.md` (G) and `brief-rerun-cloud.md` (H). The run list, shard
split, cost and Google placement were found right.

| finding | answer |
| --- | --- |
| B1. H's checkpoint push is killed after 48 s by `wait_run.py`, over up to 2 million files, and can report ok with nothing pushed | `rerun/h_push.sh`: tar parts of new files only, its own loop, and success only when the remote head equals the local one |
| B2. H's relaunch is refused, because `--output` holds the primary files | `rerun/h_run.sh` empties it first; the sharded study keeps its own |
| M1. G's snapshot loop ends after a shard failure and collides on names | `g_start.sh` restarts both; names carry the time; each shard retries once; status shows the last good snapshot's age |
| M2. The resume smoke cannot tell a resume from a refit | `g_witness.py` marks a restored block and needs the mark in the result; the smoke uses the real scripts |
| M3. The manifest would name the wrong property commit | `g_merge.sh` sets `PROPERTY_RUN_COMMIT` to `RUN`, the one authorised edit |
| M4. Python is not pinned, so numpy and scipy can differ between machines | `--python 3.13` everywhere, and `stack_check.py` refuses and records the stack |
| M5. `learner_assessment_point` is at least 21 core-h, not 0 | table corrected; it runs last on H3 |
| M6. G's merge was not mechanical | `g_merge.sh` |
| M7. H4's two special rows did not work | handled in `h_env.sh`, `h_run.sh`, `h_push.sh` and `h_finish.sh` |
| minors 1-8 | separate `out` and `scratch` archives; rate bar 14; placement comparison stated; empty bucket and wrong commit stop the script; primary on Claude Cloud; laptop values listed; runner version left to the project instructions |

## Confirming review (2026-12-22, Opus, medium)

The answers above hold, except where this table says otherwise.

| finding | answer |
| --- | --- |
| B1. The smoke restored the newest snapshot, which often holds no unfinished key | one named snapshot at the second block, restored by name; a repeat takes a fresh label |
| M1. Full clones nearly fill the VM's 40 GB disk | one-commit fetches of both repositories, plans as the script folder only |
| M2. A backlog push of all checkpoints takes 20 minutes | `core.bigFileThreshold=1m` (about 3.5 minutes measured), and the hand push runs in the background |
| M3. The sharded study cannot restart a killed merge | `--fresh` on the merge only |
| minors 1-6 | `g_merge.sh` can be repeated; `continuous_time_longitudinal` leaves H4 unless X151 names it; snapshot lock; stack file per VM; swap test; merge loop written out |

## Final review of the launch briefs (Opus medium, 2026-12-22, at `4940e26b`)

| finding | answer |
| --- | --- |
| blocker: brief G did not say that the forecast leaves most of its keys red | G is on hold; the numbers are in `plan.md` section 0 |
| major: `drtmle_stratified` stays red under the change, so "fix" does not hold | dropped |
| major: a restart during the x26 diagnostic repeated the bound study | `--keep-cache` for that study |
| minor: likely reds not listed; the x26 draw count; the smoke never runs x26 | listed; corrected; the reviewer ran one x26 draw at each n at the run commit |

Checked and right: the study list, `--skip-reference` for `multi_arm_tmle3`, seeds and laws of
few-cluster-point-estimands (10,430 refitted rows match). `adaptive_iptw_pairing` is
expected to clear: 12 replicates of all 24 scenarios refitted at `RUN` against the committed drtmle
rows pass all 94 keys (largest exact-key standard-error gap 1.1e-7 against 1e-4). Not verified: real
Spot VMs and the Docker images.
