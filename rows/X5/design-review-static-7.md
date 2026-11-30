# mediation-static (X5): pre-run design review, static 7

**Verdict: fix-then-run, text only.** There are no blockers and no majors. There are 2 minors
and 4 nits.

- Every static-6 finding is fixed by f10df7304: B1, B2, M1, M2, m1 to m4, N2 and N3. N1 needed
  no change.
- The two minors are declaration text in the `mediation_static.py` docstring. A reading cannot
  change after the run, so make both edits in one docstring-only commit and push it. That
  commit needs no new pilot, smoke or design review, and it moves no threshold, R or seed.
- If the thread runs at f10df7304 as it stands, the run is still valid. The only cost is one
  undeclared reading, for an event with a chance of about 0.2%.

Scope: cleverly-tmle `claude/project-thread-6opwy9` at f10df7304 (HEAD equals its upstream, and
the tree is clean), diff 7968dcd82..f10df7304. I checked it against plan rev 8.9 (5.3, 5.5),
guide/studies.md ("The path of a study", "Runner briefs", "Red cells", "Comparator notes") and
design review static-6. I used the 16,000 stage-2 draws in `/home/user/x5-pilot/calibration`,
and the smoke outputs in the static-6 scratch (`smoke6/`).

Probes are in `rows/X5/scripts/design7/`. Together with the tests they used about 0.2 CPU-h:

- Targeted tests passed: `test_mediation_static_design.py`, `test_comparator_pending.py` and
  `test_canonical_runner_parity.py` (538 passed), and `test_study_provenance.py`,
  `test_declared_run.py` and `test_docker_hygiene.py` (267 passed).
- `ruff check` and `ruff format --check` are clean on the changed files.

## Static-6 findings

| finding | status | evidence |
| --- | --- | --- |
| B1, pending comparator with no `Reference` | fixed | see "B1" below |
| B2, `PRIMARY_N` | fixed | `mediation_static.py:442`. The smoke at f10df7304 runs the primary phase and writes the manifest (`smoke6/primary/`). |
| M1, `DIAGNOSED` mechanism | fixed | Every number checks against the 16,000 draws (table below). Nits N1 and N2 remain. |
| M2, declared readings | fixed, with a residue | The S iie rung and primary S iie chances are right. Minors m1 and m2 remain. |
| m1, rung-500 quote | fixed | In the f10df7304 message, and it matches `mediation_static_pilot_rung500.csv`. |
| m2, S g+b reading | fixed | `mediation_static.py:135-138` |
| m3, cost | fixed | 147,250 + 2,400 equivalents; 38 CPU-h at the plan rate; about 7 at the measured rate (`rate.txt`: 7.0 CPU-h for the property phase on this container) |
| m4, calibration run prediction | fixed | in the commit message |
| N2, N3 | fixed | `_S_LIMITATION`; commit message |

### B1: the placeholder comparator is an acceptable precedent

`tests/canonical/mediation_static/regenerate.py:24-30` declares
`Reference(image="cleverly-medoutcon:307b576", runner="medoutcon_runner.R", ...)`. The runner
(`tests/canonical/medoutcon/medoutcon_runner.R:6-10`) is a bare `stop()`. The Dockerfile has no
archive checksum and no dependencies.

**How it differs from `mtp_pricing_censored`.** That study's pending `Reference` names a real,
digest-pinned and checksummed image (`lmtp_crossfit/Dockerfile`) and a working runner that only
lacks the censoring columns. Here both files are inert placeholders. That is weaker, but it is
honest: the Dockerfile and the runner say so, and nothing can come out of them.

- The image cannot build as written, since medoutcon's dependencies are absent.
- If it did build, the runner refuses.
- `Reference.run` always rebuilds (`regenerate.py:209-211`), so a stale local image under the
  same tag is never reused silently.

**Effect on the run: none.**

- For a pending record, `main` sets `reference = None` (`regenerate.py:2339-2345`), so no image is
  built or inspected.
- The resume key (`run_key`) does not read the `Reference`.
- The declared form refuses `--reference-only`.
- The smoke ran on a machine where Docker is installed, and it touched no container.

**Effect on provenance gating: none.**

- A pending manifest puts these bytes under `comparator.declared_sources_sha256` and leaves
  `reference_sha256` empty (`tests/studies/evidence/manifest.py:419-431`).
- `manifest.py:333-338` and `test_canonical_runner_parity.py:313` state that no test gates the
  declared digests. `test_the_manifest_hashes_every_published_result` reads `reference_sha256`
  only.
- So the comparator change can replace both files without a ledger entry or a regeneration.
- `comparator_findings` returns `[]` on the probe manifest (`driver_props.txt`), and the
  manifest lists exactly the two files.

The `--reference-only` run of the comparator change will hash the bytes that actually ran.

## M1: the `DIAGNOSED` text checked against the 16,000 draws

Each figure in `mediation_static.py:367-396` against `design6/se_decomp.txt` and `se2.txt`:

| row | SD/eff | mean SE/eff | RMS SE/SD | CV | median | cov own / mean / RMS SE | low-SE half |
| --- | --- | --- | --- | --- | --- | --- | --- |
| iie, text | 1.016 | 0.983 | 1.000 | 0.26 | 0.928 | 0.937 / 0.943 / 0.951 | 0.910 |
| iie, data | 1.0161 | 0.9835 | 0.9997 | 0.259 | 0.928 | 0.9373 / 0.9429 / 0.9507 | 0.9100 |
| iie_rr, text | 1.016 | 0.982 | 0.994 | 0.24 | 0.935 | 0.938 / 0.942 / 0.948 | 0.923 |
| iie_rr, data | 1.0155 | 0.9816 | 0.9936 | 0.238 | 0.935 | 0.9377 / 0.9421 / 0.9476 | 0.9230 |
| θ(1,0), text | 1.013 | 0.992 | 0.997 | 0.19 | 0.952 | 0.942 / 0.946 / 0.949 | 0.918 |
| θ(1,0), data | 1.0132 | 0.9922 | 0.9971 | 0.192 | 0.952 | 0.9423 / 0.9464 / 0.9494 | 0.9180 |

All of them match. The rest of the text also holds:

- The kurtosis figures are now labelled as the grid IC's, and they match `diagnosis.md:66`.
- The static-1 shortfall is attributed to the pooled submodel. The text drops "no code defect" as
  a finding, says the mechanism is not established, and says no code defect is known.
- "About half the gap is the low mean and half the dispersion" holds for iie: 0.008 and 0.006.

Nits N1 and N2 below are about which source a number is cited from. Neither changes a reading.

## M2 and the primary phase: designed pass chances

`passprob.py` resamples whole draws from the 16,000 stage-2 draws of S and S0. Those are the
truth cell at n = 2000 with the run's learners, which is the cell that the primary phase and the
n = 2000 rung fit. It applies every leg of each gate, 20,000 resamples:

- the rung (`property_verdicts.py:378-382`): the 99% Clopper-Pearson coverage lower end at least
  0.90, the SE ratio within (0.8, 1.2), and bias equivalence at 0.25 SD;
- the primary phase (`performance.py:195-198`): the same coverage and bias legs, with the 99%
  bootstrap SE-ratio interval within (0.8, 1.2).

| gate | declared | resampled |
| --- | --- | --- |
| rung n = 2000, S iie | 0.949 | 0.948 |
| rung n = 2000, S ide / ite | 0.998 / 0.999 | 0.9985 / 0.9989 |
| rung n = 2000, ide, iie and ite jointly | 0.946 | 0.946 |
| primary, S iie | 0.983 | 0.984 |
| primary, S θ(1,0) | not stated | 0.998 |
| primary, the S rows jointly | not stated | 0.980 |
| primary, the S0 rows jointly | not stated | 1.000 |

The bias and SE-ratio legs pass in every resample: bias P = 1.000, and the extreme SE ratio
0.913. Coverage is the only binding leg, as M2 assumed. The declared numbers are right.

## Minors

### m1. The primary reading covers S iie only, but S θ(1,0) is gated there too

`mediation_static.py:167-169`. The primary phase gates six identity-scale S rows (smoke
`performance-tests.csv`). θ(1,0) is one of the three `DIAGNOSED` rows. Its primary row is red with
chance 0.2%, and red while S iie is green with chance 0.14% (`passprob.txt`). Its reading is
not declared: the docstring routes only "a red S iie primary row". The primary family's designed
pass, 0.980, is also not stated.

**Fix.** Make the sentence read: "...it passes with 0.983 for S iie and 0.998 for θ(1,0), and the
primary family passes with about 0.980. A red S iie or θ(1,0) primary row is read as the n = 2000
rung above, against that row's calibration reading." Repeat it in the commit message.

### m2. The reading names an "iie_rr rung", which does not exist

`mediation_static.py:161` says "A red S iie or iie_rr rung at n = 2000". The commit message says
the same. The rate ladder is ide, iie and ite at n = 500, 2000 and 8000 only
(`PROPERTY_CELLS["root_n_and_efficiency"]`). No ratio rung exists, and the primary phase gates no
ratio row either. Declared text that names a cell that does not exist is a defect in the reading.

**Fix.** Say "A red S iie rung at n = 2000". Under m1, the primary sentence then carries θ(1,0).

## Nits

- **N1. The pure-IC figure is iie's, but all three rows cite it.** `_s_diagnosis`
  (`mediation_static.py:355-357`) puts "the pure-IC Wald interval sampling the same tail covers
  0.948" into the iie_rr and θ(1,0) entries too. θ(1,0)'s own pure-IC coverage is 0.953
  (`diagnosis-review.md` section 1), and iie_rr's was not computed. **Fix:** pass the figure per
  row ("0.948 for iie", "0.953 for θ(1,0)", "not computed; iie's is 0.948").
- **N2. "The weighted submodel fixed it" cites the wrong evidence.** `_S_LIMITATION`
  (`mediation_static.py:343-346`) rests the claim on static-2's RMS SE/SD. Static-2 also changed
  the u and v class (rev 8.6), so that match alone does not single out the submodel. The paired
  evidence is `pilots/static-1/remedy.md` (oracle h and r, same fits: S iie coverage 0.910 to
  0.948). **Fix:** cite remedy.md for the fix, and static-2 for "the IC variance is unbiased".
- **N3. The placeholder runner's name escapes the sourced-files gate.** `RUNNERS`
  (`test_canonical_runner_parity.py:70`) collects `*/run_*.R` and a fixed list of root runners.
  `medoutcon/medoutcon_runner.R` is in neither, so
  `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest` will never cover the real
  runner. This does not touch this run. **Fix,** in the comparator change (or now, since the
  declared bytes are ungated): name it `medoutcon/run_medoutcon.R`, and add the `sha256sum -c`
  line and the dependencies to the Dockerfile, as `lmtp_crossfit/Dockerfile:6-11` does.
- **N4. "Which the declaration commit quotes"** (`mediation_static.py:156`). The quote is in
  f10df7304's message, not in the declaration commit 7968dcd82. Say "the commit message of
  f10df7304" or "the run commit".

## Smokes

- **Primary smoke, at f10df7304:** `smoke6/primary.log`, 2 replicates. It runs the primary phase
  and writes `summary.csv`, `performance-tests.csv`, `replicates.parquet`, `equivalence.csv`,
  placeholder property files and `manifest.json`. The manifest has `cleverly_commit` f10df7304,
  `worktree_clean: true`, the pending comparator block and empty `reference_sha256`. It then
  stops on the primary gates, as a 2-replicate run must.
- **Property smoke:** `smoke6/properties/`. `generate_property_rows(budget=2)` gave 126 draws and
  542 rows, which summarize to 277 rows across all 10 families. A budgeted run relaxes the
  cell-completeness check. I re-ran the strict check (`found == expected` for every family) on
  those rows, and it passes.
- **The driver's property phase,** which a smoke skips (`regenerate.py:1086-1097`). `driver_props.py`
  sets `PRIMARY_REPLICATES = 2` and feeds the smoke's property rows to the real `main`. It runs the
  driver path: `recording`, `stamp`, `exhausted`, `set_aside`, `reconcile`, `write_rows`,
  `summarize_properties`, `property_accounting` and `write_manifest`. It writes all 7 artefacts,
  `root_n_rate` included, the manifest records `property_failure_bound`, and
  `comparator_findings` is empty.
- **The declared run does run the property phase.** `declared_run.run` passes no `--replicates`
  (`declared_run.py:217-220`), so `_arguments` defaults it to `PRIMARY_REPLICATES` (1,200,
  `regenerate.py:990`), and the skip at `:1086` does not fire. `CONSISTENT_REPLICATES = 2_000`, so
  `replicates_of` does not refuse.
- **At scale** (`size.py`), the smoke rows scaled to the declared counts give 1,067,000 rows. As
  the list of dicts that `fit_properties` returns, the parent peaks at about 1.8 GB. The parquet
  is about 16 MB, well under `COMPACT_BYTES` (90 MB), and `summarize_properties` takes 57 s.
  Bootstrap intervals are batched at 1,000 (`inference.py:104-121`), so the R = 8,000
  calibration rows need about 64 MB a batch. The container has 15 GB.
- **Resume.** Every property fit is checkpointed under the run scratch
  (`replication.py:526-540`), and the primary phase is cached. The scratch is
  `~/.cache/cleverly/runs/mediation-static/<key>/`. Its key holds the git state and the library
  versions (`run_key`, `regenerate.py:433-443`), so a resume reuses checkpoints only in the same
  environment at the same commit. 145,000 checkpoint files fit easily on disk (47 GB free).

## Verified run command (4-core container)

Before the run:

```text
cd <clone of esbraun/cleverly-tmle>
git checkout claude/project-thread-6opwy9 && git pull --ff-only
git status -s                  # must print nothing
git rev-parse HEAD @{u}        # two equal lines: the commit the brief names
nproc --all                    # 4
```

The run:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 .venv/bin/python -m tests.canonical.mediation_static.regenerate \
    --output /root/x5-run/out-1 --jobs 4
```

- **Use `.venv/bin/python`, not `python`.** The `python` on PATH here has no `cleverly`
  (`ModuleNotFoundError`). With `.venv/bin/python`, `refusals(False)` and `thread_refusals()`
  both return `[]` at f10df7304. Static-6's command, which used a bare `python`, would fail at
  import.
- **Pass `--jobs 4`.** It equals `nproc --all` on this container, as the guide asks.
- `--output` must be empty or absent, and outside the repository.
- **Expected cost:** about 7.1 CPU-h measured on this container (0.16 to 0.35 CPU-s a fit), so
  about 2 h wall on 4 cores. The parent process peaks at about 2 GB.
- **Watch for** the log lines `comparator medoutcon is pending ... no reference process runs` and
  `run scratch: ~/.cache/cleverly/runs/mediation-static/<12 hex>`. Record that path in
  `progress.md`.

**Resume after a stop or restart.** Run the same command in the same container and venv, at the
same commit, with a new empty `--output` (`/root/x5-run/out-2`, and so on). Never pass `--fresh`.
The log should print `reusing N checkpointed replicates`. A new container, or new library
versions, give a new key, and the run starts over.

**The end of the run.** The driver copies its files into `tests/canonical/mediation_static/` and
prints `copied N files`. A non-zero exit after that line is a gate verdict, not a crash. The
designed red chances are about 5% for the rung family, about 2% for the primary family and about
3.5% for calibration. Do not rerun: the copy has dirtied the tree, and a rerun would change a
result. Commit the copied files as the brief says.

If m1 and m2 land first, substitute that commit for f10df7304 throughout. A docstring change
moves the study-module hashes (they are recorded but not gated) and gives the run a new cache
key. No run has started, so neither matters.
