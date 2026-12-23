# One consolidated study re-run for X151 and the external audit fixes

Rev 4, 2026-12-21: rescoped to Eric's rerun rule (22:02Z). Rev 3 answered design review 1
(`review-1.md`) and confirming review 2 (`review-2.md`). Owner: thread "Plan one consolidated
study re-run". Plan only: no study runs from this file until the brief's design review passes.

## 0. Rev 4: the rerun rule replaces the replay selector

Eric 2026-12-21 22:02Z (plans `guide/studies.md` "When a study reruns", #1884; cleverly-tmle
#1238): a registered study reruns only when a change is meant to fix it, or when there is strong
reason to believe its passing result is false. A change that can move a study, or a byte that
differs on replay, is no reason; such a study stands with a "Recorded before" row. The
classification of this run is `rows/X151/fixes/regen/screen/rerun-rule-scope.md` (#1887). So:

- **Run list** = the `CLAIMS["X151-F5"]` red-key studies of section 2 (about 1,260 core-h), plus
  `two_phase_tmle` and `ltmle_few_cluster`, plus any X151 F1-only few-cluster study or
  `continuous_time_longitudinal` that X151's library PR names as fixed, plus any study X151
  promotes with a first-order move or a projected fail, plus the studies each audit row's own PR
  classes as rerun. About 1,300-1,500 core-h.
- **Stand, with "Recorded before" rows (written by their owners):** the OVB pair, the Riesz
  studies, `few_cluster_adaptive_learners` (reporting; licenses no label), the other about 60 X151 directories, and the about 57 studies stale
  at main (`dry/stale-at-main.md`).
- **Dropped:** the final replay at C (section 3, section 4's selector role, step 4), the `hunks`
  audit, the A/A replay and the mutation controls, and the wait for every M-class audit row
  (section 7). `screen_replay.py` and the dry pass stay on record; the replay can still serve an
  owner as a witness, never as a selector.
- **Start:** once X151's library PR merges (its merge commit is C). Audit rows that land later
  with a reason to rerun own their own reruns or join a later wave.
- Sections 1-4 and 7 below are rev 3 history except where this section keeps them. Section 5
  (spot compute, frozen environment, streaming and resume, resume smoke, R references, design
  review, registration by owners) still holds, with the smaller scope.

**Fixed 2026-12-22.** C is `4940e26bc9fcdb626c9f03544899c95fdf31a680` (cleverly-tmle #1257). The run list is its `reruns-pending.md`: the 14
red-key studies, `two_phase_tmle`, `ltmle_few_cluster`, `multi_arm_tmle3` and
`omitted_variable_bound_plugin` (with the `x26_crossfit_bias` diagnostic), about 1,350 core-h. The
X151 F1-only LTMLE studies stand.

- The strict expected failures in the arm-means and stacked design tests need a new witness draw. The
  draw is read by the tests alone, so it does not hold the run; X151-F5 picks it at registration.
- X313 (a softer degrees-of-freedom rule at the count floor) may later move the clustered studies.
  The run does not wait for it: X313 is S3 with no owner and no derivation yet, and the rerun rule
  asks its own PR to classify these studies.

**`drtmle_stratified` is out** (final review, 2026-12-22). The change does not fix it: see the brief.
X151 moves its ledger row to `recorded-before.md`, with its red owned as today.

**The largest study is on hold.** `few_cluster_point_estimands` is 901 of the 1,350 core-h. Projecting
its committed 99% upper ends by the new over old standard error (2 or 3 refitted draws a cell, a
sample of laws and counts, 60 keys) turns 1,386 red cells into 266, but a key passes only when all its
cells do: 17 of 60 keys would clear, and 31 of the other 43 stay above 1.25 against a bound of 1.20. The held
forecast draws give the same share, 16 of 56. The study would come back red, and a later fix for
the remaining keys would need it again. These are rescalings, not a rerun.

- **Decision:** hold it (the project coordinator, 2026-12-22, not Eric; he can reverse it at any
  time). Its row in `reruns-pending.md` and its "Rerun pending" note stay.
- **What triggers the run:** a library fix that narrows clustered intervals at 9 to 20 clusters, where
  the remaining failures sit. X313 is the candidate. No one has checked that its rule reaches these
  cells.
- **X187 part B does not release it** (checked 2026-12-23 at cleverly-tmle `6a08da3d`, #1285). Part B
  had to land first, because it moves this study's `stratum_*` keys, but it widens their standard
  errors: by 0.8% on average over the refitted draws common to both commits. Every other key's
  standard error is unchanged to the bit on those draws. On the
  same draws the projected red cells go from 243 to 252, and still 43 of the 60 sampled keys stay red,
  31 of them above 1.25. 26 of the 43 are not stratum keys, so part B cannot reach them.
- **Check before launching:** repeat the projection at that fix's commit, with at least 30 of the
  committed audit draws per key (about 4 core-h). Launch when it forecasts that the keys clear, and
  re-pin `RUN` in `brief-rerun-gcp.md`.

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
- the two omitted-variable-bound studies and riesz-weak-overlap, which X151's inventory runs
  unconditionally (`../inventory.md` B1, M6). Their limits read the leverage df, yet a K = 2 replay
  of the OVB studies was equal. That is direct evidence that a short replay can be blind there
  (review 1, M4);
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

**What runs.** For each registered study not in `MUST`, the tool refits replicates 0 to K−1
(K = 2) of every primary scenario and of every property cell, on the study's own seeds.

- The property stream is limited by wrapping `replication.fit_properties` (filtering keys by
  `replicate_of`) in every loaded module that imported it, so the stream's seeds, cells and code
  are the study's own.
- The runner's full rows are kept. So are the per-replicate extra artifacts that the runner's
  `extra_artifacts(rows)` builds from runner-only columns, the property extras that
  `generate_property_artifacts` returns, and the property failure records (review 1, B1).
- Each study runs in its own process group, with a 30-minute wall limit that kills the whole
  group.
- The final replay runs with `--trace` and one job per study (`sys.monitoring` line events over
  `src/cleverly` and `tests/studies`), so that `hunks` sees every executed line. Sharding across
  studies gives the parallelism.
- The environment is `uv sync --frozen` from C's `uv.lock`, and the same one is used for every
  shard.

**Comparison** (`committed`) runs against the committed `replicates.parquet`,
`property-replicates.parquet`, extra artifacts and `property-failures.csv`, restricted to
replicates below K:

- Key sets must match exactly. That covers scenario or property and cell, estimand, replicate,
  and lost replicates.
- Every column the record holds must agree, not just the estimate and SE: `ci_lower`,
  `ci_upper`, `covered`, `rejected`, status, warning and exit columns too. A df or label change
  can move an interval or a status with no SE change.
- Floats agree per entry, within 1e-9 of the larger of the two entries, plus an absolute floor of
  1e-12 × the column's median magnitude for entries near zero. Integers, booleans and text must
  agree exactly (review 1, M1). The tolerance is per entry, not per column maximum, so a 4e-3
  move on a small entry is caught even in a column whose largest entry is 1e7.
- Committed rows come from other machines. On 2026-12-20 the main checkout replayed
  canonical-drtmle within 1e-13 absolute.

**Classification.** A study is *unchanged* only when every stream, extra and failure comparison
reads literally `equal` and `hunks` lists nothing for it. Everything else re-runs at C:

- any difference or key mismatch;
- "not replayable";
- an extra that aggregates over replicates (it cannot be compared at K);
- a raise or a timeout;
- absence from the replay, because `committed` walks the whole registry minus `MUST`
  (review 1, B2).

Shards are one-based (`--shard 1/4` … `4/4`), and a resumed `--out` must name the same source
and settings or `run` refuses it. Studies with "not replayable" streams re-run. An adapter can
make a stream replayable before the run, but a code audit alone never clears one, because the
owner's rule is replay only.

**Changed code the replay did not exercise (`hunks`, review 1, M2).**

- A K = 2 replay can miss a change that touches only rare replicates, for example a
  sparse-arm label below a floor or a tie branch.
- `hunks OUT --base D` takes every changed line of `src/cleverly` and `tests/studies` between D
  (the dry-pass commit, at which the records were shown equal) and C. A changed module-level
  constant counts through every line that reads its name.
- It lists the executable lines that sit in a function the study entered but that the study
  never ran. A study that never entered the function is not reached by that change.
- A study with no such line, and equal streams, is unchanged.
- A study with such lines needs an audit, grouped by function so that one reading covers every
  study that shares it. Each untaken line is either:
  - **design-determined**: the branch condition is fixed by the study's declaration (estimator
    class, a known or estimated mechanism, clusters, weights, estimand, fold scheme), so no
    replicate of this study can take it. The audit cites the condition and the declaration
    line; or
  - **data-dependent**: the branch turns on counts, floors, ties, solver paths or any other
    property of a draw. The study re-runs.
- An unresolved line counts as data-dependent. The audit table goes in `result.md`, and the
  step 4 review checks it.
- `hunks` also follows names: when the study never fully ran a changed function, or a changed
  constant, class body or signature, every untaken line that names it inside an entered function
  is listed. This catches a rare call into changed code from an unchanged branch (review 2, M2).
  Generic names defined more than twice (`key`, `__init__`) are not followed. They are listed in
  `unfollowed_names` and audited by hand. A pure deletion inside an entered function is always
  listed.
- Driver files changed under `tests/canonical` (and `replication.py`) are listed for a mandatory
  audit, since the replay never runs the drivers' checkpoint paths.
- The trace records every worker process or subprocess a study starts. Lines run there escape the
  trace, so such a study re-runs (review 2, M3).
- **What the step 4 review checks in the audit** (review 2):
  1. each cited condition's inputs trace to declaration constants, with no data flow (watch for
     binary detection, arm or cluster counts present in a draw, CV-chosen learners, fallbacks
     after truncation);
  2. the condition holds for every scenario and every property cell;
  3. exception paths, solver and convergence branches, and anything keyed to `n` count as
     data-dependent;
  4. branches on execution settings (`n_jobs`, checkpoint root, environment) re-run, unless a
     committed invariance test covers them;
  5. every claim cites both the condition line and the declaration line;
  6. the reviewer re-derives a sample from each function group, and every claim for a function
     that an audit fix changed.
- Smoke, 2026-12-20, at X151 head `0492aac8` against base `fce36a9b`: known-treatment-mechanism
  replayed equal but entered 25 changed functions with untaken lines. For example, `calibrate`
  and `_calibrated_arm` return early for a known propensity. So it needs this audit and is not
  dropped automatically. A study that reaches none of the changed code is dropped with no audit.
- `tests/studies/evidence/` is in the diff, so a change to summary or verdict code that a study
  calls is caught there too.

**Controls.** These run in the same job, and every one must hold, or the classification is void
(review 1, M3):

- *Positive, real:* canonical-drtmle must come out moved. On 2026-12-20, at X151 head
  `0492aac8`, its primary `std_error`, `ci_lower` and `ci_upper` and its property `std_error` and
  `rejected` differed.
- *Mutations* (`controls`, run on copies of the replayed outputs). Each must come out moved:
  - a ×1.004 SE on the smallest SE entry of a wide-range study (mtp-density-tails);
  - a flipped text status in a study that records one;
  - a 4e-3 change in a runner-only column of asymmetric-wald, rebuilt through its
    `extra_artifacts` into `primary-shipped.csv`;
  - an entered-but-untaken changed branch in the `hunks` rule.
- Each mutation control needs an unmutated baseline that reads equal. Otherwise it reports
  "vacuous" and does not hold.
- *The `hunks` rule itself:* on a scratch commit on top of C that edits a rare branch, in a
  function an equal study enters, `hunks` must list that branch for the study.
- *Negative:* an A/A replay of the first shard's studies, run twice at C on the same machine,
  must be exactly equal (`compare`).
- **Gate.** `committed OUT --expect-head C --base D --audit AUDIT.json --aa AA/compare.json`
  classes a study unchanged only if all of the following hold:
  - the run's head is C and it ran with `--trace`;
  - the study's trace is complete;
  - every line `hunks` lists for it is audited design-determined;
  - every control holds;
  - the A/A replay is equal;
  - its streams, extras and failure records are equal.

  Without these flags (the dry pass), `committed` only compares records (review 2, M5).

**Smoke of the tool** (2026-12-20, K = 2, `--trace`, X151 head `0492aac8`, 4 studies). The
`hunks` part of the smoke was rerun after review 2's fixes. Against base `fce36a9b`, it lists
237-296 lines per study. All four studies are on the TMLE path that X151 changes, so they re-run
or need the audit, as expected.

- canonical-drtmle, canonical-tmle and asymmetric-wald came out moved:
  - canonical-drtmle in its primary rows, in `fit-diagnostics.csv` and in its property rows;
  - asymmetric-wald also in `primary-shipped.csv` and in property `failed_replicates`.
- known-treatment-mechanism came out equal on every stream.
- The two mutation controls that this set could exercise both read moved: the runner-only
  column feeding an extra, and the untaken branch. The SE-entry and status controls need
  mtp-density-tails and a status-recording study, which the dry pass includes.

## 4. Dry pass now, at current main (cheap; before C exists)

Run the replay once at K = 2 (the K of the final replay, so the same replicates are shown equal
at both ends) on D = current main `e42b72ba` for every registered study
not in `MUST`. It answers three questions the final replay depends on:

1. **Which streams are not replayable.** These need an adapter. On a static count, 61 of 207
   property modules were not obviously on `fit_properties`. The smoke showed that `run_cells` and
   the artifact hooks are covered (canonical-tmle, canonical-ctmle-selector and
   refuter-calibration-point replayed equal). continuous-time-longitudinal was not covered.
2. **Which records are already stale on main.** These are records that differ from main's own
   code before any X151 or audit fix. That is a bug in itself (bugs first). Each one goes to the
   coordinator for an owner and joins this run.
3. **Per-study replay time**, used to size the final replay and its shards.

It also fixes D, the base of `hunks` at C. A study that is equal at D on K replicates and whose
changed code at C is all exercised can be trusted to be unchanged.

Cost: unmeasured, about 3-8 hours per shard on two 4-core runners (`brief-dry-pass.md`). It runs on a Claude cloud runner, Sonnet medium, with a run-only brief. This
review covers the dry pass's design. The brief itself (commands, checkpoints, where outputs go)
gets a short Opus medium check before it launches, as does the brief for step 4.

## 5. The re-run

**Scope** is `MUST` plus every study the replay classes *moved* or *unknown*. Each one re-runs
once, completely, at C, with its declared driver (`declared_run.py` or `regenerate.py`) and its
own seeds and counts. No targeted reruns: X151's change moves every fit of an
estimated-propensity TMLE/DR-TMLE study.

**Compute** follows the cost policy in `guide/study-vm.md`, as Eric asked: Spot `c3d-standard-8`
through `tools/study_vm.py` only, at most three VMs at once (the region's limit, seen 2026-12-21).

- **One environment.** Every shard and every attempt installs from C's `uv.lock` with
  `uv sync --frozen`. The resume key includes the Python and package versions, and floating
  versions would break resume or mix environments (review 1, M5). A study never splits between
  Claude cloud and GCP.
- **Budget.** 300 VM-hours (about 2,400 vCPU-hours) per Pacific month. The run is about
  1,700–2,100 core-h plus whatever the audit fixes add, about 215–265 VM-hours or more. It may need
  two Pacific months, or a split with Claude cloud runners. The cloud runners cost no GCP budget;
  `guide/studies.md` puts cloud first, and Eric (12-18) prefers it where the wall time allows.
  Each reservation adds about an hour of setup, and preempted hours stay charged. The plan
  therefore carries 15–25% headroom, keeps reservations at 6 hours or less (that bounds what one
  preemption loses; replaced in `brief-rerun-gcp.md` by 12-hour reservations with 30-minute
  snapshots), plans waves by Pacific month, and needs coordinator sign-off on the share of
  the monthly cap, which other rows share.
  The brief assigns each study to a place by its measured rate, with the long pole first:
  few-cluster-point-estimands' property record.
- **Streaming and resume.** Every driver checkpoints each replicate in its scratch
  (`regenerate.py` "Resume a study run"; the declared drivers' `--resume` key includes HEAD, so
  pinning C keeps checkpoints valid). Each VM snapshots its scratch and partial artifacts to the
  artifact bucket every 30 minutes (every run here is longer than six hours) and on the Spot
  preemption notice. A preempted shard resumes from its latest verified snapshot on a fresh
  attempt label. A shard preempted twice is split further. Partial results are pushed to the
  brief's results branch at least hourly (project rule).
- **Resume smoke before step 6.** Run one cheap study on a Spot VM, kill the VM mid-run,
  restore the snapshot on a fresh VM, and finish. The result must be byte-identical to an
  uninterrupted run of the same study.
- **R-reference studies** (about 15 directories with Docker references, about 333 core-h in X151's
  inventory) need their R images. These do not build in Claude cloud (CRAN blocked). The brief
  checks whether the VM template can build them. If not, they go to the local queue.
  `--skip-reference` is no fallback for most of them: it refuses every study with extra artifacts
  and does not exist on the declared drivers. Where draws move, both sides of a paired comparison
  re-run (testing-strategy.md, "dependent fits").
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
| 3 | wait for C = X151's library PR merge commit and its list of fixed or promoted studies; collect the audit rows' own rerun classes that have landed | X151, coordinator | 0 |
| 4 | (rev 4: dropped; no final replay) | | 0 |
| 5 | re-run briefs (`brief-rerun-gcp.md`, `brief-rerun-cloud.md`, drafted 2026-12-22) for the section 0 run list (GCP spot plus cloud split), design review, budget preview, resume smoke | this thread | a few core-h |
| 6 | re-run waves | Sonnet runners (GCP-equipped where needed) | ~1,300–1,500 core-h |
| 7 | registration by owners; pending notes removed | X151, audit rows | 0 |

## 7. Rows that land after C

An L-class or D-class audit row whose change touches a fit path and merges after C must carry,
in its PR, a `replay_committed compare` witness showing that the studies it reaches are unchanged.
Without one, the row owns its own reruns (review 1, audit-map). Each audit row's plan states its
class from `audit-map.md` and tells this plan's owner if it changes.

## 8. Open

- **Rare branches between a record's own head and D** are not checked: the dry pass shows equality
  only on K replicates. This is a pre-existing gap in every record, not one this plan opens. A
  record that the dry pass shows stale goes to the coordinator.

- `audit-map.md` is a first pass from the scope files. Each audit row's plan confirms its class.
- Not covered: notebooks (`scripts/execute_notebook.py`) and the `tests/canonical` fixtures that
  have no registered study. The release thread and the row owners handle those.
