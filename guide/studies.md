# Studies

How a registered study is designed, reviewed, run and read. The cleverly-tmle pages
`docs/development/method-benchmarking.md` and `docs/development/testing-strategy.md` hold the
harness rules; this file holds the project's working rules on top of them. The model for each
step is in [rules.md](rules.md#models-and-effort).

## When a study is needed

For a new formula, default or critical value. A new combination of tested parts needs a screen or a test
([cautions](cautions.md#4-when-a-study-is-needed)). No study or rerun starts only to restore a label or lower a floor.

## The path of a study

1. **Declare.** The row thread writes the study, its design test and the declaration commit.
   Decide before the first run whether the study is `reporting` or gated, and declare the red-cell
   reading (below).
2. **Design review.** A review checks the design before any run or rerun: the law,
   whether each control can show its failure, the ladder and cell sizes, replication counts and
   pass probability, and whether every check has something to measure. Fix findings first, and
   repeat the review until it is clean ([process](process.md#repeating-a-review)).
   `step-prompts.md` section 7 is the review template.
3. **Smoke.** Smoke the shared driver on cheap cells before briefing a runner, with at least two
   replicates per group. When a long study may well fail, pilot it first and read the pilot before
   committing the full run.
4. **Place and brief.** For a [statistical row](early-challenge.md), first
   close the independent review of the finished change. The row thread decides where the run goes
   ([below](#where-a-study-runs)), writes a mechanical runner brief, and asks the coordinator to
   start the assigned runner threads or files a local queue item (`queue/<n>.md`).
5. **Run.** A runner thread runs exactly the brief. It may commit the files the
   declared run writes, push them to the named branch and open a results PR, without a further OK.
   It never changes code, thresholds, seeds, tests or artifacts, and never reruns to change a
   result.
6. **Read and register.** The runner sends the row thread one message, when its run finishes or
   fails, and nothing before that. The row thread reads the gates, routes red cells, fixes defects
   and registers the result. A support row can cite only a registered study, not the study behind
   a decision file, so run a cell that must license a row as a registered study. With several shards it acts once the last shard reports, and ends its
   turn without a reply on the earlier reports.

## Runner briefs

A brief is mechanical: a runner follows it without design judgment. It gives:

- the branch and the exact commit (the run guard needs HEAD equal to a pushed upstream and a clean
  tree), in a worktree of the machine's one clone, with the `git sparse-checkout add` line for this
  study and for each other study the run reads
  ([checkouts](environment.md#checkouts-and-disk-space)). On the local machine, a run that commits
  more than about 100 MB, checkpoints included, uses a
  [throwaway clone](environment.md#throwaway-clones-for-bulk-data) instead;
- the cells, the exact commands, and `nproc --all` for the job count;
- `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
  `NUMEXPR_NUM_THREADS` set to 1;
- checkpoints, how to relaunch after a stop, and where results go;
- the output directory: a declared or sharded run refuses an `--output` that is not empty, so
  the brief sends stdout and any `nohup` log outside it (for example to `$O.stdout.log` beside it),
  never into `$O`; every runner of the X99 declared run hit this;
- for a Google VM, copy the [VM instructions](study-vm.md) needed for that shard, including
  the time limit, assigned index and total, snapshot and recovery steps, merge owner and cleanup.
  Include only placeholders for private settings and never paste cloud identifiers or credentials;
- the header "PRIORITY: fix study" when it is a fix row's study;
- the keepalive rule: cloud runner machines restart when a session sits idle, killing background
  jobs, so the runner keeps its session active for the whole run, never ends its turn mid-run, and
  resumes from checkpoints after a restart. Each check is one call of
  `python /home/user/cleverly-beta-plans/tools/wait_run.py` with the Bash timeout at `3300000` and
  `--max-minutes 50`: it blocks on the run, pushes checkpoints itself (`--checkpoint-cmd`) and
  prints one status line, so a check costs one model turn an hour instead of one every few
  minutes. The brief spells the exact call (`--pid`, `--log`, `--done-file`, `--progress-cmd`,
  `--checkpoint-cmd`). Every runner turn re-reads the whole conversation, so turns, not wall time,
  set a runner's token cost. If the long timeout is refused, or the session paused during a long
  check, the runner uses `--max-minutes 9` with timeout `600000` instead and says so in its
  report;
- an env file that every command block starts by sourcing, because shell variables do not carry
  from one Bash call to the next;
- checkpoint pushes: the runner pushes the driver's checkpoints and each finished part or cell's
  files as the run goes, at least hourly and after each finished part, so a successor can resume
  from them if the runner's session stops. It pushes them to the checkpoint branch the brief names
  (`<run branch>-ckpt`), from a second worktree, never into the running tree, whose hash the run
  key reads. The brief says where each checkpoint file is and how a successor restores it before
  relaunching. This repo's `.gitignore` drops `*.gz`, `*.parquet` and `*.npz`, so a checkpoint
  push into a plans branch stages them with `git add -f --sparse` (`--sparse` for a lean
  checkout); without `-f` the push silently carries nothing. Give the push at least 5 minutes: a
  50-second limit cut off a checkpoint of 190 MB (X237). The runner does not message the row thread about checkpoints: whoever needs them
  reads the checkpoint branch. Each message wakes the row thread, which re-reads its whole context;
- the relaunch trap: a regenerate run writes primary artifacts into `tests/canonical/<study>/`
  before its property phase ends, and the run key hashes the tree. Before relaunching, move those
  untracked files out of the tree, check `git status -s` is empty, and confirm the log reuses the
  cached phase;
- the runner's authority: it may commit the files the declared run writes, push them to the named
  branch, and open or update the results PR. It never changes code, thresholds, seeds, tests or
  artifacts, and never reruns to change a result;
- a `Scratch:` line naming every folder the run writes outside the repo (`--output`, `--cache`,
  the driver's run scratch, logs) and its snapshots in cloud storage, and a last step that deletes
  each one once the run is finished ([scratch and caches](#scratch-and-caches));
- the push fallback: when `git push` fails server-side ("commit_refs"), push the files through
  the REST git data API ([environment](environment.md#cloud-sessions)).

## Where a study runs

The row thread chooses the machine when writing the brief. Put the placement, measured rate,
estimated time to a pushed result and any fallback reason at the top. Include queue, setup,
checkpoint and merge time.

**Take whichever of the first two places reaches a pushed result soonest.** When they finish within two hours of each
other, take cloud runners. The local machine is no alternative to them (Eric, 2027-01-01: Google "instead of the
laptop"). This holds for every row, wherever it was built.

1. **Cloud runners**, for any Python study whose driver shards. Up to eight shards for one study by default. No
   shard over about 12 hours, and none that needs more memory than the runner has.
2. **Google Compute Engine (Spot)**, for R phases, long or memory-heavy shards, studies that cannot be split but
   finish within about 11 hours, or when no cloud runner is free. Use the
   [VM guide](study-vm.md) and its [cost policy](study-vm.md#cost-policy) for private access, the shared monthly
   limit, wave sizing, artifact review and cleanup. The coordinator assigns one operator to reserve the wave and one
   runner per shard. Never launch from public CI. Over the monthly cap, use a cloud runner or ask Eric.
3. **Local machine**, only for a check that must run on Windows. Work that neither other place can run goes to
   Eric as a question. Leave started assignments in place.

Independent shards of one study may be split over places when that finishes soonest and the driver's merge accepts
it. **Once a shard has started anywhere, its index and split stay fixed through every retry.** It stays on its machine,
or resumes from its last verified checkpoint on a machine of the same type when that one is lost. Only work that has
provably not started may be split anew.

- **R phases run on Google**, in the study's own Docker image ([setup](study-vm.md#r-phases)). Cloud runners
  cannot download R packages. R phases never block a merge, so they queue behind every Python item that gates one.
- **Measure throughput, not cores.** Convert the smoke into replicates (or cells) per hour on each
  machine. Core counts mislead: item 62 ran at about 5 replicates an hour while Windows held it on
  the E-cores and about 25 to 30 an hour once unthrottled, and its pilot's CPU-hours were a
  quarter of the laptop's measured cost. Use the latest rate recorded there for a
  comparable study, or smoke a few replicates there first.
- **Codex Cloud and Claude Cloud estimates.** For balanced shards divide the work by the sum of
  the runners' measured rates. For uneven shards use the slowest finish. Allow about an hour
  per runner to set up, register and push. A driver with `--shard` (for example
  `continuous-time-longitudinal`) splits across runners, one shard each: up to eight by default, and
  more when the coordinator agrees. A runner whose own share would take over 12 hours is too exposed to
  restarts and session limits. Shard it further or evaluate the fallback routes above.
- **Google estimate:** the wait for an operator, plus the slowest shard's work divided by one
  VM's measured rate, plus an hour per VM for boot, setup and upload. At most eight VMs run at
  once, so later waves add their own time. Without a Google smoke, use the Claude Cloud rate
  for eight cores as a conservative stand-in.
- **Budget from a smoke, not from `run.log`.** The wall time in a committed `run.log` can come from
  a resumed run and then omits the phase it reused (look for "resumed" or "reused"). Time a few
  property trials and multiply by the trial count.
- **Check at the first checkpoint.** The runner or the queue thread compares its measured rate
  with the brief's. When the run is on track to finish more than 50% later than estimated
  (throttling, a sleeping laptop, repeated restarts), it tells the row thread, which re-estimates.
  Only shards that have not started move ([the rule](#where-a-study-runs)).

## The local Study queue

Since 2027-01-01 the queue takes only checks that must run on Windows, and the items that had already started.
The rules for Python and R phases below are for those.

The local thread owns the local queue. A local item is a file,
`queue/<n>.md`, with: row and study; branch and commit; the full command with
`--output` (a new empty directory outside the repo) and `--jobs` (a sharded driver's declared run refuses other flags such as `--cache` and `--reference-jobs`); the CPU-hour budget; where the declared reading lives;
and the status (`queued`, `running <PID> <start>`, `done <artifact commit>`, `failed <reason>`).
Python phases that gate a merge run before R comparator phases. An R comparator item reads
`pending (not blocking)` until it runs. The PR that registers an item's result
deletes its file and adds a line to its row's log.

Docker hygiene on the local machine. Study drivers run their containers with `--rm`; a brief
that calls `docker run` itself does the same, and a reference image is tagged
`cleverly-<reference>:<pinned version>` so its tag says which study needs it. After each queue
job, and at least weekly, run `python -m tests.canonical.docker_hygiene` (cleverly-tmle PR #681) from a checkout of
cleverly-tmle `main`, read the plan, then rerun it with `--apply`. It removes stopped containers
of `cleverly-*` or deleted images, dangling images, `cleverly-*` tags no file under `tests/`
names, and build cache unused for a week. It never removes volumes (`cleverly-cache` holds the R
runs' checkpoints), running containers, images a study names, or other projects' images; those
are left for Eric. Docker Desktop does not shrink its disk file by itself, so freed space shows
in `docker system df` before it shows on the host disk.

## Scratch and caches

Scratch is anything a run, review or probe writes that the result does not need once it is
committed: checkpoints, `--output` and `--cache` folders, the driver's run scratch
(`%LOCALAPPDATA%/cleverly/runs` locally, `~/.cache/cleverly/runs` in the cloud), cleverly-tmle's
`.evidence-cache/` and `.tmp/`, logs, extra worktrees. Cleanup happens at fixed points, not when
someone notices a full disk.

- **Never in `/mnt/project-files`.** That folder is shared, capped at 50,000 files, and outlives
  every thread; X41 and X39 checkpoints filled it in 2026-12. Checkpoints go to the brief's
  checkpoint branch (`<run branch>-ckpt`), scratch to the machine's own disk. Only finished
  deliverables go there.
- **Name it.** Each brief, and the "Running jobs" line of `progress.md`, carries a
  `Scratch: <path>, <path>` line for every folder outside the repo the job writes, on whichever
  machine. A runner that picks a folder at run time adds it to its report.
- **Delete when the run is finished.** Eric, 2026-12-29: "always delete leftover run files when
  finished". A run is finished when its results are merged and checked, and nothing still reads its
  files. The row thread says so, and whoever ran the job then deletes its `Scratch:` folders and its
  snapshots in cloud storage, without asking again. If that thread has closed, the row thread
  deletes them, the local queue thread those on the local machine, and the VM operator the
  snapshots. Delete by exact name, only what this run wrote, and list what is left afterwards. If a
  permission check blocks the deletion, report it and ask Eric; do not record it as done. A subagent
  deletes its `{SCRATCH}` before it returns,
  unless its report cites a file there. A throwaway clone goes later, when the run is registered,
  and only after [its checks](environment.md#throwaway-clones-for-bulk-data).
- **Delete at row close.** `tools/plans.py close-row` prints every `Scratch:` line in the row's
  files before deleting them; the closing thread deletes each folder that still exists (or asks
  the local queue thread to, for the local machine) and its worktrees. A throwaway clone goes only
  after [its checks](environment.md#throwaway-clones-for-bulk-data).
- **Keep on purpose.** To hold scratch past those points (an audit Eric asked for, a red cell
  under diagnosis), put a `.keep-scratch` file in the folder that says why and until when.
- **Weekly sweep.** `python tools/scratch.py <folder>...` lists each top-level entry: entries named
  for a closed row (`x41/`, `X54-l-shard2/`) are deleted, open rows' are kept, and others idle 14
  days are listed (deleted too with `--delete-idle`, for folders that hold only run scratch). It
  deletes only with `--apply`. Every Monday the coordinator's weekly hygiene check runs it on
  `/mnt/project-files/` (without `--delete-idle`), reads the plan, then reruns with `--apply`.
  The local machine sweeps itself (below). Cloud containers are reclaimed when idle, so cloud
  scratch needs only the end-of-job step.

### The local machine's weekly sweep

Eric asked on 2026-12-13 for regular, organized cleanup of eudaimonia, after the disk fell to
about 28 GB free. `tools/local_sweep.py` does it in one pass, and the Windows scheduled task
"cleverly local sweep" runs it with `--apply` every Monday at 06:00 (or at the next logon after
a missed run), from a detached checkout of `origin/main` at `~/local-queue/plans-main` that it
refreshes first. It writes `~/local-queue/logs/sweep-<date>.log`.

| step | deletes | keeps |
| --- | --- | --- |
| run scratch (`%LOCALAPPDATA%/cleverly/runs/<study>/<key>`) | a run key with no change anywhere inside for 14 days | live keys of the same study; a study folder or key with `.keep-scratch` or in the keep list |
| outputs roots (`~/x151-regen`) | top-level folders (smoke and `--output` copies) unchanged for 14 days | folders holding a git worktree at any depth (next step); a `<name>-out` folder while its worktree `<name>` exists; files; marked or listed folders |
| worktrees of cleverly-tmle and the plans repo | a worktree unchanged for 14 days whose `git status --ignored` shows only tool caches (`.venv`, `__pycache__` and the like) and whose HEAD is on a remote branch, through `git worktree remove` only | the main checkouts, locked worktrees, sessions' `.claude/worktrees`, the sweep's own checkouts, listed ones, anything modified, untracked, ignored but not a cache, or unpushed, and anything git cannot check (each listed with the reason) |
| Docker | `tests.canonical.docker_hygiene --apply` from `~/local-queue/tmle-main` at `origin/main` | volumes, running containers, images a study names |
| caches | `uv cache prune` | archives over 100 MB are listed only |
| checkouts | nothing | lists full checkouts, second clones, and untracked entries over 100 MB in the main clones |

- **Keep list.** `~/local-queue/keep.txt` holds `<path>  # why, until when` lines. Use it for a git
  worktree a queued job still needs (a `.keep-scratch` file there would dirty the tree the run
  checks); use `.keep-scratch` for anything else. The local queue thread adds an entry when it
  queues a job that resumes from a checkout or scratch, and removes it when the job's results are
  pushed.
- **Hold.** `~/local-queue/HOLD` (one line: why, until when) skips the sweep. A timing run such as
  the X138 calibration writes it before launch and removes it at the end.
- **End of job still comes first.** The sweep is the backstop for the end-of-job and row-close
  steps above, not a replacement: the local queue thread still deletes a job's worktree, scratch
  and outputs once its results are pushed and reported, and superseded runs' leftovers at once.
- **Reading the log.** The local queue thread reads each Monday's log, deals with every `keep ...
  (uncommitted changes)` and `(HEAD is on no remote branch)` line older than a month (push, or
  ask the owner), and mentions the freed space in its next report. It also clears the
  "checkouts" list: makes each full checkout lean, leaves a live job's
  [throwaway clone](environment.md#throwaway-clones-for-bulk-data), deletes a finished job's after its
  checks, moves any other second clone's work to a worktree, and
  deletes the scratch of closed rows ([checkouts](environment.md#checkouts-and-disk-space)). Run it by hand with
  `python tools/local_sweep.py` (a dry run) before any large first sweep.

## Red cells

- Diagnose every red cell first. If it shows a genuine problem (an algorithm defect, an
  inconsistent estimator, or a test or design bug that makes the cell measure the wrong thing),
  fix it and rerun under a fresh declaration that records what changed and why.
- Never game: no change whose effect is to make a test less meaningful or easier to pass (moving
  margins, buying replications, weakening the law, dropping or relabelling cells, substituting an
  oracle). A registry floor or threshold changes only when a review finds it wrong on its own
  terms, never to pass a draw.
- A red calibration row is a finite-sample red only when the 99% interval of its SE ratio
  contains 1, the upper end of its coverage interval is at or above 0.95 (over-coverage alone is
  no defect), and the diagnosis finds no defect. It then goes to `reporting` with an owner in the
  roadmap's Red-cell owners table. An unfixed defect never ends as an owner row. Declare this
  reading before the run.
- A declaration may also give its calibration cells a conservative reading, before the run and
  only when a pilot diagnosis places a departure on the conservative side with no defect found.
  A row reads *conservative* when the 99% interval of its SE ratio lies wholly above 1 with its
  lower end at or below the band's upper edge (1.07), and the lower end of its exact 99% coverage
  interval is at or above the band's coverage floor (0.92). The rule only fails to reject, so the
  row publishes as "conservative, by up to about 10%", never as calibrated: it registers a
  conservative-SE shortfall row with an owner in the Red-cell owners table and adds no green
  calibration row. The declaration states the designed chance of each reading at its R and the
  pilot's dispersion, how often its R reads a true ratio of 1.10 as conservative, and applies the
  reading to every calibration cell of the arm alike (Eric, 2026-11-29, for X94 S-a; the rule is
  Fix-7's, with the coverage clauses added).
- Any other red row is a defect suspect: an SE-ratio interval wholly above 1.07, one wholly below
  1 (the anti-conservative side keeps the full band test), or a conservative interval whose
  coverage is below the floor.
- Be choosy about reruns of a red cell. One red row in a family of about 20 gated rows has a
  designed chance of a few percent. Before rerunning, state the designed chance of a red row,
  run a cheap targeted diagnosis (paired arms on fresh seeds), and rerun at most the affected
  cell, only when the diagnosis points at a code defect.

## When a study reruns

A registered study keeps its result until there is a reason to rerun it. cleverly-tmle `docs/development/method-benchmarking.md`, "When a study
reruns", holds the rule; in short there are two reasons, and only two:

1. **Fix.** The change is meant to fix the study: a red cell, an owner row, a failed comparator
   check, or an interval that is withheld and that the rerun's evidence would bring back. Lifting a label is no reason.
2. **Invalidated.** Strong reason to believe a passing result is false for the code that ships now:
   a defect in what the study measured that its verdict could depend on, a change whose effect on
   the gated statistic is comparable to the verdict's margin (argued from theory), or a paired
   probe (a few hundred replicates, about 2 core-h at most, base against head) that projects a
   failed verdict.

"The change can move it" is not a reason, and neither is a byte that differs on replay. A study the
change moves without a reason stands: it gets a row in cleverly-tmle
`tests/canonical/recorded-before.md` and a **Recorded before** note, and its labels do not change.
A refused or withheld route is not measured again: its support rows drop the claim. With no evidence
either way, the result stands.

- The row that makes the change classifies each registered study on its changed path as *rerun*
  (with the reason), *stands* (with the judgement) or *unaffected*, in its plan and in its PR body.
  The implementation review checks every classification and may ask for a probe.
- A screen of the registered studies says for each study which cells it fitted, and names every cell that a
  gate or a shipped floor rests on that it did not fit. A study whose runner the screen cannot call is not
  *unaffected* (X337's screen missed a study that way; X398 found it).
- A rerun's declaration commit, its brief header and its registration PR name the reason.
- Only `rerun pending` rows (cleverly-tmle `tests/canonical/reruns-pending.md`) enter a run or a
  consolidated re-run. A `stands` row never does.

## Sizing

- **Calibration cells.** The SE-ratio rule needs the 99% bootstrap interval of the SE ratio inside
  [0.93, 1.07]. A perfectly calibrated cell passes with probability about 0.16 at R = 800, 0.80 at
  R = 1,600 and 0.95 at R = 2,400. Size R so the pass probability under perfect calibration is at
  least 0.90, computed in the design test. Never copy R from a sibling study.
- **The whole study passes at least 90% of the time** (Eric, 2026-12-22). When the method is right,
  all gated cells together must pass with probability at least 0.90: calibration, coverage, power,
  controls and primaries, at every rung. At 0.90 per cell, 20 independent cells would show a false
  red 88% of the time; they need about 0.995 each. The design test computes it: the product of the
  cell probabilities when cells share no draws, and otherwise a joint simulation or the bound that
  the misses sum to at most 0.10. A power or control cell passes when it clears its gate.
  A cell whose pilot predicts a real finite-sample shortfall stays gated: the design review must
  approve its diagnosis and owner, and the declaration gives the probability with it and without
  it; the one without must reach 0.90.
  Reach the target with more replications or a sequential rule whose false-pass rate, computed
  over all its looks, is no higher than the fixed-size rule's. Redundant cells may be dropped before the declaration if no claim loses its
  evidence. Never loosen a threshold. The per-cell and per-family targets here are minimums under
  this one. It binds every study whose declaration was not committed by 2026-12-22; a rerun of a
  registered study keeps its declared sizes.
- **Calibration budgets across arms.** Use the arm-pooled predictive rule: the smallest multiple
  of 400 with a family-wise pass probability of at least 0.95. It applies when the pilots are
  large enough that the predictive SD of each arm's SE ratio is well inside the band. When pilots of
  a few hundred draws leave that SD near half the band, the rule cannot size the family at any R;
  then size each arm at target (pass probability at SE ratio 1 and nominal coverage, family product
  at least 0.95), extend the pilot of any arm whose plug-in pass probability is below 0.90, and
  diagnose a confirmed departure before the declaration (Eric, 2026-11-13; Fix-5 plan 6.6).
- **Power cells.** Compute each power or rejection cell's exact-law power from the declared
  contrast, efficiency SD and n in the design test, and reach the declared floor before the
  declaration commit.
- **Primaries.** Size primaries at 1,000 replications or more. A study record holds one n for all
  rows.
- **Coverage readings.** One 500-seed block can read 0.92 by chance, even for an oracle. Confirm
  an under-coverage reading on at least 3,000 disjoint draws before narrating it.
- Read calibration cells at the declared size before queuing. Binary W saturates regressions.

## Design rules

- Before drawing for a new study, freeze the ordered fit keys, outputs, shard assignments,
  gates and loss policies in `tests.studies.evidence.shards.Plan`. Derive both selectors
  from `Plan.keys` and `Plan.checkpoints`. Use the shared runner even for a one-shard pilot,
  audit or replay. Keep the registered driver and its guards. Test exact key coverage,
  interruption and resume in a smoke run, and refusal of a bad merge. Migrate existing
  studies at their next substantive edit and compare rows and decisions byte for byte.
- Give the run brief a fresh run ID, commits, plan digest, allowed machine types, time
  reserve, snapshot location and merge owner. Each shard keeps its first machine type
  through resume and restore. Different shards may use different allowed types. Reserve
  time to drain work, check, export and shut down. Run for part of the available time,
  snapshot after the writer stops, then run again. Stop old workers before restoring
  to an absent directory. Merge only complete sets of sealed shards. The merge owner
  may use another machine type with the declared versions.
- Use `reading.read` on untouched rows and failures before summarizing. Check every
  declared output exactly once, including children of losses. Merge checks attempts
  against kill counts. Read positive integer attempts and enforce any exact attempt
  in the request. Validate status and indicators before coercion. Keep reference limits
  and a separate `would_cover` for hidden intervals, never counting that diagnostic
  as a delivered hit. Preserve the `working_model_few_events` today evidence this way.
  For `snmm_few_rows`, keep attempt counts, former readings and kept readings separate.
  Never infer final withholding from an attempt count.
- Studies use distinct named seed streams. Check and control cases get their own cells with
  distinct seeds, or the method cannot get a validation-grid row.
- `SeedSequence` pads its entropy with zeros, so `[a, b]` seeds exactly as `[a, b, 0, 0]`. A
  stream key must never equal another stream's key followed by zeros (X151-F18 design review 2,
  n-4): give every key of a study the same length, and never use a root of 0.
- Declared smoke and exactness gates must be read by code, not by eye.
- Influence-curve centring must match the comparator.
- Any R comparator `stop()` sits inside `study_stage`. Match the package's prediction bounds (lmtp
  LTMLE uses [1e-5, 1 − 1e-5]).
- Commit every file a declared run writes; `declared_run` copies `property_artifacts` too. Commit
  or stash between two studies' runs.
- Run a long regeneration once, last, after every row that gives it a reason to rerun has landed.
- Refitting inherited phases after source changes can shift floats by about 1e-15; use a
  tolerance.
- Near-zero comparisons never use `atol=0`; use a small named absolute floor and keep mutation
  controls above it.
- A refactor is not a reason to regenerate (cleverly-tmle `CLAUDE.md`, "Tests and tooling").
- A bare `HistGradientBoostingClassifier` propensity or density is miscalibrated below 10,000
  rows. Use a shallow regularized booster or a degree-2 logistic mechanism.

## Nuisances in estimator studies

A study validates an estimator, never a nuisance learner
([the nuisance standard](science.md#the-nuisance-standard)).

- Fit a correctly specified arm. It isolates the estimator, and its cells gate.
- Where the claim covers adaptive fits, add an adaptive arm. Its job is to show the estimator in
  the rate regime, so declare a learner that reaches the rate on the study's law, and report its
  nuisance error there (as R1 does), so a learner miss can be told apart from an estimator defect.
  The default library is one such choice, not a requirement. A row that already declared a
  default-library arm keeps it.
- No arm's learner reaches a support key, a row's learner fields or a label. A row's `limits` name
  the learners its study fitted, as information.
- A learner's own defaults, a learner study or a learner-pinned row are out of scope. A tool that
  helps users validate their learners (X130) is validated like an estimator: on a law where a
  learner is known to fail, the tool must flag it, with a mutation control.

## Comparator notes

- R `ltmle`: use `gcomp=TRUE` as the reference. `stremr`: interact the node Qform with `Aprev`.
- Read R `write.csv` output with `float_precision="round_trip"`.
- `npcausal` 0.1.0: `nsplits=1` trains on an empty set.
- `survtmle` CRAN 1.1.1: call `method="mean"` once per arm with `trtOfInterest`.
- KernSmooth binning ties can differ by one bit between R and Python.
- R package downloads are blocked on cloud runners, so R runs go to [Google](study-vm.md#r-phases).
- A pending comparator sets `pending_reference=` and `pending_reason=` on the `StudyRecord`; the
  fast tier asserts the pending state. Until its run lands, docs call the evidence "Python
  property evidence, comparator runs pending".
