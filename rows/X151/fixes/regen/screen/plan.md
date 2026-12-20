# One consolidated study re-run for X151 and the external audit fixes

Rev 1, 2026-12-20. Owner: thread "Plan one consolidated study re-run". Plan only: no study
runs from this file until its design review passes and the steps below say so.

## 1. Decisions

- **Eric 2026-12-20 21:56Z (card), "Replay check only".** Studies leave the re-run only if their
  records replay unchanged at the new code. There is no verdict-envelope screen, and no stale
  record is kept on purpose.
- **Eric 2026-12-20 22:03Z.** Don't re-run X151's affected studies on their own. Check which of the
  new audit rows (X184–X309) also move studies, and re-run each study once, on spot instances
  with streamed checkpoints so that an interrupted run resumes.
- **Eric 2026-12-20 22:17Z (card), "After every study-moving fix lands".** One run, after X151's
  library PR and every audit fix that moves records have merged.
- X151's own plan (F18 plan step 8; `../inventory.md`) had one library-wide regeneration after
  0.2.12. That regeneration is now this run. 0.2.12 still ships with reruns-pending notes
  (Eric 21:44Z).

## 2. What must re-run whatever the replay shows

These are skipped by the replay (`screen_replay.py` `MUST`):

- studies holding `CLAIMS["X151-F5"]` red keys, which X151's 0.2.12 selection is chosen to move:
  few-cluster-point-estimands (919 core-h with its property record), few-cluster-arm-means,
  few-cluster-floor-tmle, few-cluster-floor-stacked, few-cluster-fold-variance,
  canonical-stratified-drtmle, both case-control-known-prevalence studies,
  clustered-unequal-cvtmle, ctmle-oat-per-arm-parametric, learner-assessment-point and
  learner-assessment-reassignment, stacked-mar-arm-indexed-cvtmle, adaptive-iptw-pairing;
- the four rows of `tests/canonical/reruns-pending.md` on main: two-phase-tmle,
  clustered-few-cluster-tmle (`ltmle_few_cluster`), adaptive-iptw-pairing,
  few-cluster-adaptive-learners (376 core-h);
- whatever X151's library PR adds to `reruns-pending.md`. The X151 thread sends the list when the
  PR merges.

That is about 1,700 of X151's roughly 2,100 core-h (zero-compute triage, 2026-12-20). The other
roughly 70 X151 directories (about 390 core-h) and every other registered study go through the
replay.

## 3. The selector: replay every other registered study at the consolidated commit

Tool: `screen_replay.py` (this folder). Primitives come from
`tests/canonical/replay_committed.py` (`equal_entries`, `source_meta`) and the study runners'
own `draw_and_fit` and `generate_property_rows` / `generate_property_artifacts`.

**Commit C.** This is cleverly-tmle main after X151's library PR and every M-class fix in
`audit-map.md` (plus each C-class row that chose a numerical remedy) has merged. The replay and
the whole re-run pin C. A fix that lands after C and moves records is out of this run, and its
row owns its own reruns.

**What runs.** For each registered study not in `MUST`, refit replicates 0 to K−1 (K = 2) of
every primary scenario and of every property cell, on the study's own seeds. The property stream
is limited by wrapping `replication.fit_properties` (filtering keys by `replicate_of`) in every
loaded module that imported it, so the stream's seeds, cells and code are the study's own. Each
study runs in a child process with a 30-minute wall limit.

**Comparison** (`screen_replay.py committed`) against the committed `replicates.parquet` and
`property-replicates.parquet`, restricted to replicates below K:

- The key sets must match exactly: scenario or property and cell, replicate, and the lost
  replicates.
- Every column the record holds must agree. That includes `ci_lower`, `ci_upper`, `covered`,
  `rejected` and any status column, not only the estimate and SE, because a df or label change
  can move an interval with no SE change.
- Numbers agree within rtol = 1e-9 of the column's largest magnitude. Committed rows come from
  other machines: on 2026-12-20 the main checkout replayed canonical-drtmle within 1e-13 absolute.
  X151's smallest known move (the 1.0076 multiplier) is about 4e-3, so the gap between the two is
  six orders of magnitude. Text and integer columns must be exactly equal.

**Classification.**

| replay result | class | action |
| --- | --- | --- |
| both streams equal | unchanged | drop from the re-run |
| any stream differs, or keys differ | moved | re-run at C |
| a stream raised, timed out, or is "not replayable" | unknown | re-run at C, unless an adapter added before the run makes it replayable |

**Controls** (run in the same job, and reported):

- Positive: canonical-drtmle must come out *moved* at C. On 2026-12-20, at X151 head `0492aac8`,
  its primary `std_error`, `ci_lower` and `ci_upper` and its property `std_error` and `rejected`
  differed.
- Negative: known-treatment-mechanism must come out *unchanged* (X151 `known_check.txt`: known-g
  fits do not move). It was equal on 2026-12-20 at `0492aac8`.
- If either control fails, the classification is void.

**Rare-event gap.** A change that touches only rare replicates can pass a K = 2 replay. Two
examples: a sparse-arm label that a study harness refuses as a failed replicate, and a
floor-dependent label stored in a status column. Before the classification is accepted, every
*unchanged* study gets a code audit of its runner and property module:

- grep for status gates: `status`, `DataError`, `influence_curve`, `sparse_arm`,
  `failed_replicates`, and admitted-status sets;
- check whether any record column carries a label.

A study that gates on status, or records one, is replayed again at K = 20 on the cells whose
laws have arms or regimes under 60 rows. If it still comes out unchanged it stays dropped;
otherwise it re-runs. The audit list goes in `result.md`.

## 4. Dry pass now, at current main (cheap; before C exists)

Run the replay once at K = 1 on current main (`fce36a9b` or later) for every registered study
not in `MUST`. It answers three questions the final replay depends on:

1. **Which streams are not replayable.** These need an adapter. On a static count, 61 of 207
   property modules were not obviously on `fit_properties`. The smoke showed that `run_cells` and
   the artifact hooks are covered (canonical-tmle, canonical-ctmle-selector and
   refuter-calibration-point replayed equal). continuous-time-longitudinal was not covered.
2. **Which records are already stale on main.** These are records that differ from main's own
   code before any X151 or audit fix. That is a bug in itself (bugs first). Each one goes to the
   coordinator for an owner and joins this run.
3. **Per-study replay time**, used to size the final replay and its shards.

Cost: a few core-h. It runs on a Claude cloud runner, Sonnet medium, with a run-only brief.

## 5. The re-run

**Scope** is `MUST` plus every study the replay classes *moved* or *unknown*. Each one re-runs
once, completely, at C, with its declared driver (`declared_run.py` or `regenerate.py`) and its
own seeds and counts. No targeted reruns: X151's change moves every fit of an
estimated-propensity TMLE/DR-TMLE study.

**Compute** follows the cost policy in `guide/study-vm.md`, as Eric asked: Spot `c3d-standard-8`
through `tools/study_vm.py` only, at most four VMs at once.

- **Budget.** 300 VM-hours (about 2,400 vCPU-hours) per Pacific month. The run is about
  1,700–2,100 core-h plus whatever the audit fixes add, about 215–265 VM-hours or more. It may need
  two Pacific months, or a split with Claude cloud runners. The cloud runners cost no GCP budget;
  `guide/studies.md` puts cloud first, and Eric (12-18) prefers it where the wall time allows.
  The brief assigns each study to a place by its measured rate, with the long pole first:
  few-cluster-point-estimands' 96 property shards and few-cluster-adaptive-learners.
- **Streaming and resume.** Every driver checkpoints each replicate in its scratch
  (`regenerate.py` "Resume a study run"; the declared drivers' `--resume` key includes HEAD, so
  pinning C keeps checkpoints valid). Each VM snapshots its scratch and partial artifacts to the
  artifact bucket every 30 minutes (every run here is longer than six hours) and on the Spot
  preemption notice. A preempted shard resumes from its latest verified snapshot on a fresh
  attempt label. A shard preempted twice is split further. Partial results are pushed to the
  brief's results branch at least hourly (project rule).
- **R-reference studies** (about 15 directories with Docker references, about 333 core-h in X151's
  inventory) need their R images. These do not build in Claude cloud (CRAN blocked). The brief
  checks whether the VM template can build them. If not, they go to the local queue, or reuse the
  committed reference rows where the driver allows `--skip-reference` and the reference code is
  unchanged.
- **Design review before any compute.** An Opus medium review of the brief checks the shard
  plan, the per-shard caps, snapshot and resume, and the budget preview.

**Registration** goes back to the owners. X151 registers its moved records and removes its
`reruns-pending.md` rows. Each audit row registers the studies its fix moved, from the same run's
outputs. One results PR is opened per owner, in dependency order. X236, X241 and X258 refresh
their published numbers after this registration, not before.

## 6. Steps

| # | step | who | compute |
| --- | --- | --- | --- |
| 1 | this plan and `audit-map.md`; Opus medium design review; plans PR | this thread | 0 |
| 2 | dry pass at main (section 4); adapters for unreplayable streams; stale-on-main findings routed | Sonnet runner, then this thread | a few core-h |
| 3 | wait for C: X151 library PR, the M rows, and the C rows that chose a numerical remedy (the audit rows' threads report their class when their plan settles it) | coordinator, row threads | 0 |
| 4 | final replay at C with its controls and the rare-event audit; `result.md` with the classified list | Sonnet runner, then this thread | ~2× step 2 |
| 5 | re-run brief (GCP spot plus cloud split), design review, budget preview | this thread | 0 |
| 6 | re-run waves | Sonnet runners (GCP-equipped where needed) | ~1,700–2,100+ core-h |
| 7 | registration by owners; pending notes removed | X151, audit rows | 0 |

## 7. Open

- `audit-map.md` is a first pass from the scope files. Each audit row's plan confirms its class.
- Not covered: notebooks (`scripts/execute_notebook.py`) and the `tests/canonical` fixtures that
  have no registered study. The release thread and the row owners handle those.
