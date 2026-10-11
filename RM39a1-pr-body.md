<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->
<!-- DRAFT for the orchestrator: title "Add resumable R reference runs to the study harness"; branch agent/beta-rm39a1 -->

## What this changes

RM39a1, part a1 of the RM39 row (plan rev 3.2): **an R reference phase now survives a killed
worker and a killed container.** Every error stays fatal. No summary, published table, schema or
verdict changes, and no study is regenerated.

Read `tests/canonical/study_harness.R` first (the block between the `RM39 shared resilience
functions` markers). Then read `tests/canonical/regenerate.py` (`_run_resumable`, `main`) and
`docs/development/testing-strategy.md#resume-a-study-run`.

| part | change |
| --- | --- |
| harness | every fit runs in a forked child (`study_fit_group`, which forks itself when called in the parent) and writes a checkpoint. `study_retry` fits a killed group again alone after it halves the workers. A second kill, or a pass with no progress, stops with exit 3. A rerun resumes (`study_startup`); a resumed run writes the uninterrupted run's bytes |
| memory | `study_calibrate` fits the first group of each scenario, and any declared group, in a fresh fork. It measures `peak_growth = VmHWM_end - VmRSS_start` and `private_after_gc`, and `per_worker` is their sum. `study_worker_plan` sets workers to `floor(0.85 * available / (1.25 * per_worker))`, clamped to the granted cores and an optional cap |
| streams | `study_stream` retries a kill inside its chunk while the chunk is resident, carries the halved worker count forward, and keeps no results in memory |
| off-harness runners | `ctmle3_oat`, `ctmle_selector` and `drtmle` keep their fits, wrappers and rows. Each carries a byte-identical copy of the block (`tests/unit/test_harness_drift.py`, with a one-character mutation control). `drtmle` moves from a prescheduled `mclapply` to chunked scheduling |
| driver | `regenerate.py` keys a persistent host scratch and a checkpoint leaf in the Docker volume `cleverly-cache` by a resume key. It holds a host lock (Windows liveness through `OpenProcess`/`GetExitCodeProcess`, no psutil) and a container-name lock. It runs a calibration container once per key, re-runs a container killed whole (137) once with `CLEVERLY_R_WORKER_CAP` at half the last workers, writes int32-safe seeds per leaf, and deletes a finished run's cache. A declared run keeps its cache for audit and accepts `--fresh`. A Python reference (zEpid) keeps the one-container path |
| RM19 | `count_rounds.R` sets `CLEVERLY_R_NO_RETRY=1`, so the first kill stops it and no draw is counted twice |
| tests | `test_canonical_resume.py` (resume key, leaf files, locks, exit table with a fake Docker, scope, cleanup, seeds), `test_harness_drift.py`, `test_harness_fixture.py` (the fast gate over the smoke evidence), widened `test_canonical_runner_parity.py` (6 root runners; 48 collectors for the harness contract) |
| roadmap | the RM39 section is rewritten to the rev-3.2 contract with one acceptance table per part. Part a1's rows read delivered; the section stays until a2 and b merge |

## Evidence

**Determinism gate** (`tests/canonical/harness_fixture/determinism.csv`):

| step | what ran | result |
| --- | --- | --- |
| 0.1 | `ctmle3_oat`, `ctmle_selector`, `drtmle` at `572501b8`, 3 replicates, 1 and 2 cores | identical bytes for all three |
| 0.2 | 55 runner and study pairs, new harness, replicate 0, `CLEVERLY_HARNESS_RNG_PROBE=1` | 21 untouched, 32 consumed, 2 probes fit outside the harness. No runner forks inside a fit |
| 0.3 | the 32 consumers plus `drtmle`, 3 replicates: old code and old harness at 1 and 2 cores; new code under two different seeds files | all 33 pairs wrote 4 identical tables |

The consumers are the `tmle3`, `ltmle` and `ctmle` families and every `lmtp`, `npcausal`,
categorical and stochastic stream runner, and X15's `known_node_mechanisms`. Their fits draw random numbers, but no draw reaches a
published column: 0.3 shows each table is the same under any seed.

**Smoke** (`python -m tests.canonical.harness_fixture.smoke`, `tmle3` image; committed
`smoke/results.json` and `fixture-manifest.json`):

| case | result |
| --- | --- |
| kill, preschedule kill, killed in the loop, halved workers, stream retry, torn checkpoint, resumed error | exit 0, table equals the no-kill table |
| every fit forks | at 1 worker, 4 workers, one chunk, a solo second attempt and a one-core runner `mclapply` |
| killed twice / no progress | exit 3, message names the group and the memory line |
| `CLEVERLY_R_NO_RETRY=1` / an error | exit 1 with the message; checkpoints kept; a resume clears `_fatal` |
| resume after a parent kill (fitter; stream across a chunk boundary), random-drawing fixture | exit 137, then a resume writes the uninterrupted bytes; stale markers cleared without counting as kills; 1 core equals 2 cores |
| old harness (`572501b8`) vs new | identical bytes, fitter and stream |
| whole-container kill through the driver | `PARENT_KILL=1`: re-run with a worker cap, completes with the no-kill table. `PARENT_KILL=2`: "container killed twice, rerun to resume" |

Memory calibration (both terms; workers from `study_worker_plan(16, per_worker)` under `-m 6g`):

| parent heap | peak_growth MB | private_after_gc MB | per_worker MB | workers |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 2.2 | 46.0 | 48.1 | 16 |
| 500 MB | 2.3 | 553.0 | 555.3 | 7 |
| 1500 MB | 2.1 | 1611.7 | 1613.9 | 2 |

A fit that allocates 400 MB and frees it before returning shows `peak_growth` 800.8 MB and
`private_after_gc` 45.6 MB, so `per_worker` is 846.3 MB. A metric that reads only private memory
after collection would report 46 MB. Under a 2 GB cgroup limit, 500 MB a worker binds at 2 workers
(reason `memory`).

**Fork cost and chunk default.** One fork per fit costs 0.054 s at a 0 MB parent heap and 0.053 s
at 1.5 GB. The cost does not grow with the heap, so the default chunk stays
`ceiling(n_groups / (workers * 8))`, and no runner overrides it.

## Provenance

No study is regenerated. `tests/canonical/provenance-revisions.md` declares four result-neutral rows:
`study_harness.R` (`63defdd8`, 48 manifests), `run_ctmle3_oat.R` (`13621c43`), `run_ctmle.R`
(`d8567c5d`) and `run_drtmle.R` (`d3e38140`). Each row cites `determinism.csv` and the smoke. The
two Dockerfiles do not change. Rebuilding the `ctmle` images bakes in the new runners.

## Checks

- ruff format and ruff check over the tree: clean. mypy: clean.
- `python -m tests.prose`, `--update`: no undecided finding. `nox -s docs`: passed.
- `pytest -q -n auto --dist loadgroup` (after merging #276 and #274): 17628 passed, 284 skipped.

## Notes for the reviewer

- Plan rev 3.2 (section 11 of `RM39-plan.md`) folds M16 and n14-n21 and lists five
  implementer decisions: two keys (the host scratch cannot hash samples it has not drawn), probes
  that fit inline get no calibration run, `study_stream` refuses an archive out of replicate order,
  resumable containers run with `--init`, and fixture kill controls take group ids.
- The smoke's first run found two gaps, which were fixed before the committed run: the run log
  lacked the chunk size when no retry pass ran, and the 2 GB plan case did not bind on memory.
- The step-0 tool's first probe cut the samples but not `truth.csv`, so 19 stream runners
  correctly refused a short table. The tool now cuts both; the recorded rows come from the
  corrected run.
- `determinism.py` executed `ctmle_logistic_plugin/regenerate.py` once as `__main__`, which
  rewrote that fixture's `image_id` (the image was rebuilt with the new runner). That change is
  reverted, and the tool now skips a script that drives no shared driver.
- X15 (#276) merged three runners that source the harness and record its `572501b8` hash. They
  are in the gate: two untouched, and `known_node_mechanisms` identical in the full check. A runner
  added after `572501b8` runs its current bytes with the old harness.
- After merge, delete the scratch. The smoke's driver cases deleted their key directories, so
  `cleverly-cache` holds only an empty `/cache/harness-fixture-smoke`.
  `%LOCALAPPDATA%/Temp/rm39a1det` and `rm39a1smoke` hold the step-0 and smoke inputs.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
