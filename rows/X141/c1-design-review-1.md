# X141 C1 study design review 1

Verdict: **amend** (do not start the run yet)

- Read: plans `claude/project-thread-dy0om6`: `rows/X141/plan.md` section 5 (C1 and "If C1
  mismatches"), `rows/X141/brief-c1.md`, `guide/studies.md`. Code `claude/project-thread-dy0om6`
  at `27483ded`, read-only: `tests/canonical/atmle_equivalence.py`, `tests/studies/adaptive_tmle_trial.py`,
  `adaptive_tmle_selective.py`, both `*_properties.py`, `_atmle_laws.py`, both `regenerate.py`,
  `tests/canonical/declared_run.py`, `tests/canonical/regenerate.py` (`main`, `run_key`,
  `_claim_scratch`, `_python_phase`), `tests/studies/evidence/replication.py` (`_work`, `_run`,
  `fit_primary`), `tests/diagnostics/rm18_shared.py` (`refusals`), `atmle.py` (`_fit_kept`,
  `_select`, `select_working_model`, `_RLoss.path`, `_lasso`), `_working_basis.py`
  (`WorkingDictionary.fit`, `phi`, `psi`), the two dense references, and
  `git diff bcf54f01 27483ded -- src/`.
- Counts: **blocker 2, major 7, minor 7**.
- Probes (scratch `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/`):
  - `probe_dep.py`: the dense `bcf54f01` screen on one draw of each study law, with 3 seeds, at
    4/5 of n.
  - `probe_gap.py`: 14 unhooked trial replicates, 2 each of a0, a2c, e1, b1y, a4, h2_trial and
    f1b, with the CV risk of all 124 selections recorded.
  - A check that the reference functions are byte-identical to `bcf54f01` (an AST
    segment diff): all 12 are identical.
  - Each probe ran in seconds to a minute. Nothing was committed, and nothing in the repository
    changed except this file.

## What C1 covers, in short

The hook covers every call that the two studies make, with the two exceptions in findings B1 and
M1:

- The property phases of both studies are empty (`generate_property_rows` returns nothing).
- The selective study runs `base.draw_and_fit`, so it goes through the patched trial `_primary`.
- Every control runs inside `_primary` → `fit_cell` → `_control`. K2 and the K4 ladder replace
  `select_working_model` through `_atmle_laws.mutated`, which saves the hooked function and
  restores it afterwards, so only their dictionary calls are compared. The docstring says so.
- The library has no other `WorkingDictionary.fit` call and no other `select_working_model`
  call: `selection_budget` fits only bases, and `_fit_kept` with frozen models is not used here.
- The two reference modules are verbatim copies of `bcf54f01`, with imports adapted.

The design has two kinds of gap:

- **The match rule:** refusals by the candidate are not compared (B1), the dictionary values
  are not compared (M1), and nothing checks that every replicate was recorded (M2).
- **The brief:** run as written, the second study cannot start (B2).

The per-call rule itself is sound. Exactly dependent dictionary columns are not a realistic
source of false mismatches in these laws. The realistic source is a rounding-level near-tie in
the cross-validated risk (Q2). The plan's "regenerate and explain" covers it, given the
additions in M5.

## Blockers

### B1. A refusal by the candidate is never compared, and the match rule ignores failed replicates

- **Where:** `atmle_equivalence.py`, `install().select` and `Dictionary.fit`, which call
  `candidate = shipped_...(...)` before the `try`. Also `_write`, where `match` is
  `all(call["match"] ...)`, and `summarize`. Plan section 5, the match rule.
- **Failure scenario:** the candidate raises a `CapabilityError` in a call where `bcf54f01`
  returns a selection. The case is real:
  - `_RLoss.path` now refuses any fold-path solution that misses the tolerance (`atmle.py:489-492`,
    "X141"). The `bcf54f01` fold paths compute no KKT residual at all.
  - The memory checks `check_selection_budget` and `check_memory_budget` on the units are new
    refusals that run outside any compared call.

  The exception propagates before the reference runs, so the call leaves no record. `fit_cell`
  turns the error into a `DataError`, the replicate becomes a recorded failure in the study's
  artifacts, and the jsonl line carries `error` but `match: true`, because its list of calls is
  complete or empty. `summarize` reports `replicates_mismatched: 0`, the declared rule reads
  "study moved: none", and the run's own artifacts, the only place the failure shows, are
  discarded.

  The reverse case is a reference refusal on a call where the candidate succeeds. That case is
  recorded.
- **Evidence:**
  - Neither committed record has a `failures.csv` (`ls tests/canonical/adaptive_tmle_*`), so any
    failure in the C1 run is a moved result.
  - `summarize` counts `replicates_failed` but leaves it out of the rule.
- **Remediation:**
  1. In both wrappers, catch the candidate's exception, run the reference anyway, record
     `{"candidate_error": repr, "reference_error" or reference result, "match": both raised the
     same class}`, then re-raise the candidate's exception.
  2. Declare in plan section 5 that a replicate matches only if its `error` is `None` and every
     call matches, and that the run matches only if `replicates_failed == 0` and `$O` holds no
     `failures.csv`. Any failure is a moved result, whatever its cause.

### B2. The brief cannot reach the selective run, and it does not say that exit code 1 is expected

- **Where:** `brief-c1.md`, under "What runs" ("Then the same with selective") and "Where
  results go" (`git checkout -- tests/canonical/`).
- **Failure scenarios:**
  1. The trial run's declared copy (`publish_run`) overwrites the tracked files in
     `tests/canonical/adaptive_tmle_trial/`. `refusals()` runs `git status --porcelain` (which
     includes untracked files) and requires an empty tree, so the selective launch is refused at
     once. The brief puts the cleanup in a later section, with no order relative to the
     selective run. `git checkout -- tests/canonical/` also leaves any untracked file the copy
     added, such as `failures.csv` or `failure-accounting.csv` if a fit failed.
  2. The selective study exits with code 1. Its committed declared run did too (`run.log`:
     "exit code: 1"): `s6_cv` fails the bias leg and is accepted by
     `red_cells.ACCEPTED_BY_EXCEPTION`, and the driver copies the record and then raises. A
     runner who is not told this reports the run as failed, or reruns it. A rerun reuses the
     cached Python phase, so no hook call runs and the summary does not change.
- **Remediation:**
  1. Put an explicit sequence in the brief: trial run → summarize → push the trial's results →
     `git checkout -- tests/canonical/` → `git clean -fd tests/canonical/adaptive_tmle_trial` →
     `git status --porcelain`, which must print nothing → selective run.
  2. State: "selective ends with exit code 1 and a `control verdicts` or `s6_cv` performance
     failure after `copied N files`. This is expected, so do not rerun. Any other error is a
     failure to report."
  3. Take `run.log` and `manifest.json` from `$O`, where they are written as well, rather than
     from the checkout.

## Majors

### M1. The dictionary comparison does not see the column values, so both selections run on the candidate's matrix

- **Where:** `compare_dictionaries`, which compares only `phi_keep` and `psi_keep`. The `select`
  wrapper passes `np.asarray(basis)` of the candidate's streamed `_Columns`, which is built by
  the candidate's `dictionary.phi` and `dictionary.psi`.
- **Failure scenario:** the row rewrote the value path of the dictionary:
  - `phi()` and `psi()` are now streamed block by block and write the `A`-carrying columns
    through a `source/carries` map;
  - `_unit` calls `phi(w, effect.selected)` and `psi(w, a, bias.selected)` through a new
    `columns=` path;
  - the fitted basis now comes from `selection_budget`, and `WorkingDictionary.fit` is passed it
    as `fitted=`.

  Suppose any of these produces wrong values but the same indices: a wrong column order in
  `psi`, `A` applied to the wrong columns, or a basis fitted on other rows. Both the candidate
  and the reference selection then solve the same wrong problem and agree, and the kept-index
  sets agree too. The working units, `projection_truth` and the K2 lstsq all read the same
  values, which the hook never checks. A moved result would pass as "none".
- **Evidence:** `probe_dep.py` ran the `bcf54f01` screen on every study law (a0 to b1y, e1 with
  `MainTerms`, s6), 3 seeds each:
  - `phi_keep` is always the full width (22, 14 for b1y, 4 for K2).
  - The pivoted-QR screen drops no column in any law: the smallest kept pivot is 0.008, against
    a tolerance of 1e-10.
  - Only the support screen drops columns: `psi_keep` is 42 of 44 for e1 and 26 of 44 for a4.

  So `phi_equal` is vacuous in these studies, and `psi_equal` measures only the support counts.
  The comparison has nothing to measure for the values.
- **Remediation:**
  1. In `Dictionary.fit`, also record
     `max|candidate.phi(w) - reference.phi(w)|`, the same for `psi(w, a)`, `psi(w, 0)` and
     `psi(w, 1)` on the selection rows, and `phi(w, cols)` against `phi(w)[:, cols]` for one
     subset of columns. Require exact equality or 1e-12 relative, and also compare
     `names`, `phi_dropped` and `psi_dropped`. This costs a few dense `n x 44` builds per call.
  2. Add the free end-to-end check in M4/m5 (a diff of the run's `replicates.parquet` against
     the committed one) as a second net.

### M2. Nothing checks that every replicate was recorded, and cached replicates bypass the hook

- **Where:** `summarize`, which has no expected count; brief, "Checkpoints and restarts";
  `regenerate.run_key` (declaration, git `HEAD`, versions) and `_python_phase`.
- **Failure scenario:** a replicate loaded from a checkpoint, or a reused Python phase, never
  calls `_primary`, so it writes no record. This happens in three ways:
  - a plain declared run of the same study at the same commit and stack exists in
    `%LOCALAPPDATA%\cleverly\runs\<slug>\<key12>` (declared runs keep it, `--keep-cache`);
  - the runner relaunches with a new `$R`;
  - a relaunch follows a completed Python phase.

  The summary then covers fewer replicates. Its rule ("all replicates match") still reads
  "none".
- **Remediation:**
  1. Give `summarize` an expected count: 2,800 × 17 = 47,600 for trial and 2,400 × 2 = 4,800
     for selective (from `STUDY.replicates × len(STUDY.scenarios)`), and print
     `"complete": replicates == expected`.
  2. Declare that an incomplete record is no result.
  3. In the brief, make the first launch `--fresh` and every relaunch the same command without
     it, as two labelled command lines. Then check that the first `run scratch:` line is
     followed by no "resumed from" note.

### M3. The provenance note is lost, and the plan's claim about the manifest is untrue

- **Where:** `_run.noted` appends to `declared_run.RUN_NOTES` and then calls
  `regenerate.main`, which runs `RUN_NOTES.clear()` first (`regenerate.py:2408`). Plan section
  5: "the study's manifest records the hook module's hash under the comparison note".
- **Failure scenario:**
  - The note never reaches `run.log`.
  - `write_manifest` writes no notes at all.
  - The manifest's `study_module_sha256` lists `STUDY.modules`, which include neither
    `atmle_equivalence.py` nor the two dense references.

  If the study is regenerated from this run (the mismatch branch), the committed `run.log` and
  manifest describe a plain declared run, although the run was hooked. Its `fit_seconds`,
  `cell_seconds` and `reported.csv`'s `mean_fit_seconds` also include the reference's time,
  about 10% on the smoke.
- **Remediation:**
  - Append the note after `shipped(...)` returns or raises, in a `finally`, since `publish_run`
    reads `RUN_NOTES` after `regenerate` returns. Include the sha256 of both reference modules,
    and have the note state the reference seconds.
  - Change the plan sentence to "run.log records ...".
  - If the study is regenerated, its document states that the timing columns include the
    hook.

### M4. The plan says the run checks hooked and unhooked first replicates, but nothing does

- **Where:** plan section 5 ("the run checks that the hooked and unhooked first replicate of
  each scenario give identical artifacts"). Neither `atmle_equivalence.py` nor the brief does
  it.
- **Assessment:** the hook is read-only for every value. It calls the candidate first and
  returns its object. The reference is pure:
  - it uses no `np.random`;
  - `seed_unset` never mutates its argument, and `clone` refits a copy;
  - `np.asarray(inner, int64)` does not write to `inner`;
  - no thread or global settings are touched, and its exceptions are caught.

  It is not read-only for timing: the reference's seconds fall inside `fit_seconds` and
  `cell_seconds`. "Identical artifacts" is therefore false as written. Row values excluding
  `*_seconds` are what can be identical. Test 9
  (`test_a_public_fit_is_unchanged_when_the_reference_selects`) already covers the arithmetic
  on n = 600 fits.
- **Remediation:** either drop the claim and cite the code and test 9, or do the check in the
  row thread before the run, not in the runner's brief. It is about 10 minutes of compute:

  ```bash
  python tests/canonical/adaptive_tmle_trial/regenerate.py --replicates 1 --output $U --jobs 4 --fresh
  python -m tests.canonical.atmle_equivalence run trial --record $R1 --replicates 1 --output $H --jobs 4 --fresh
  python -c "import pandas as pd,sys; a,b=(pd.read_parquet(p+'/replicates.parquet') for p in sys.argv[1:]); \
  t=[c for c in a if c.endswith('_seconds')]; pd.testing.assert_frame_equal(a.drop(columns=t), b.drop(columns=t), check_exact=True); print('identical')" $U $H
  python -m tests.canonical.atmle_equivalence summarize $R1   # replicates must be 17
  ```

  Use `--fresh` on both, because the two smokes share one run key and the second would
  otherwise reuse the first's checkpoints. Do the same for `selective`, where `replicates`
  must be 2.

### M5. The mismatch branch is not mechanical, and its first step is the wrong one for the likeliest mismatch

- **Where:** plan section 5, "If C1 mismatches ... the LARS warm start is switched off first and
  the mismatching replicates are rerun"; the hook records no inputs.
- **Likelihood (Q2):**
  - **Dictionaries:** by M1's probe, the kept sets are decided by integer support counts with a
    pivot margin of 10^8, so a false dictionary mismatch has probability about 0.
  - **Penalty index:** the index is the first argmin of a risk that the two codes compute with
    different arithmetic. Over the 124 selections in `probe_gap.py`, the relative gap between
    the minimum risk and the nearest other value has a minimum of 7.3e-9, a 5% quantile of
    1.2e-6 and a median of 1.6e-5. There were no exact ties and no inexact solutions.
  - **Size of the disagreement:** the smoke's coefficient gap is 1.2e-12, so the two risks
    differ at about 1e-12 relative.
  - **Run size:** the smoke averages 8.5 selection calls per replicate, so the run has about
    400k trial and 58k selective selections.
  - **Estimate:** extrapolated from the 5% quantile, the expected number of index flips is
    about 0.02. Taking the 7e-9 point as the tail, it is about 0.5. So there is a chance of
    roughly a few percent up to about 40% that the run reports a mismatch that is a rounding
    near-tie and no defect.

  Such a flip does move the artifact, so the rule correctly calls it a moved result, and
  regenerating from the run is the right response. But to explain it you need the two risks at
  the two indices, and "switch off LARS first" would explain nothing.
- **Remediation:**
  1. On a mismatching call, the hook saves the inputs to `$R/mismatch/<scenario>-<replicate>-<call>.npz`:
     the dense basis, multiplier, response, `n_unpenalized`, inner and the `lars_columns` limit,
     about 1.4 MB each at n = 4,000 and q = 44. It also records both codes' risks at both
     indices and both grids. A one-call replay script (candidate, candidate with
     `lars_columns=0`, reference) then explains a mismatch in seconds, with no refit.
  2. Declare the order of diagnosis: first, near-tie (both risks within 1e-10 relative and both
     solutions KKT-valid), then the replay with LARS off, then the Newton path.
  3. Name the consequence for selective in the plan. Regenerating it changes
     `replicates.parquet`, and `test_the_exception_covers_only_the_accepted_run`
     (`tests/unit/test_red_cell_ledger.py:160`) pins `52ef091a…`. The `s6_cv` exception must
     then be removed and Eric's acceptance renewed, or the cell re-routed. Without this the
     mismatch branch blocks the PR on an owner decision that nobody has scheduled.

### M6. The brief does not pin the interpreter, the checkout or `HEAD` across restarts

- **Where:** `brief-c1.md`, "What runs" and "Checkpoints and restarts".
- **Failure scenarios:**
  1. The brief names no checkout path and no interpreter. The committed runs used
     `C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x90\.venv\Scripts\python.exe`. The
     guard refuses unless `cleverly` is imported from this checkout's `src`, and an editable
     install that points at another checkout fails it.
  2. Restarts: a runner who repeats the "fetch; checkout; reset --hard" line after a crash picks
     up any commit pushed since. The run key holds `git`, so the new run starts from zero in a
     new scratch, and `$R` then mixes records from two commits. A runner who fetches without
     resetting fails the guard (`HEAD != @{u}`).
- **Remediation:**
  - Name the checkout directory and `.\.venv\Scripts\python.exe`, with
    `python -c "import cleverly; print(cleverly.__file__)"` as a check. Keep the same venv as
    the committed runs (see m5).
  - Push a run branch at the final commit (for example `claude/x141-c1-run`), which the row
    thread never moves, and have the runner use it.
  - The relaunch instruction says: no fetch and no reset; `git rev-parse HEAD` must still print
    the final commit.

### M7. Nothing has shown that the hook can detect a mismatch

- **Where:** no test references `tests/canonical/atmle_equivalence.py`. The smoke's "0
  mismatches" is equally consistent with a comparison that compares nothing: for example a
  wrapper the engine never calls, or `match` computed on the wrong objects.
- **Rule:** CLAUDE.md, "add a nonzero witness or a deliberate-mutation control".
- **Remediation:** add a fast test, `tests/unit/test_atmle_equivalence_hook.py`, which joins a
  tier and `tests/docs_map.py`. It installs the hook and fits one small public adaptive TMLE
  inside `HookedPrimary`, and asserts:
  1. every call is recorded and matches;
  2. with the shipped `select_working_model` monkeypatched to drop the last selected column, the
     record has `match: false`;
  3. with the shipped `WorkingDictionary.phi` perturbed, the record has `match: false`, which
     needs M1;
  4. with the shipped select raising `CapabilityError`, the call is recorded and the replicate
     does not match, which needs B1;
  5. `summarize` dedups a replicate that is written twice, and reports `complete`.

## Minors

1. **`records()` keeps the last line by file order, not by time** (`sorted(directory.glob)`,
   by pid name). A replicate that is written twice, for example once with `MemoryError` before
   `os._exit` and again after its solo rerun, may keep the stale line. Add a monotonic timestamp
   to each line, keep the latest, and report duplicates that disagree.
2. **`compare_selections` shortcomings:**
   - it compares grid sizes but not the grid values;
   - a coefficient-shape mismatch raises inside the `try` and is recorded as `reference_error`;
   - it records no risk gap at the minimum.

   Add `grid_relative`, report a shape mismatch as its own reason, and record
   `risk[index]` of both codes at both indices (M5).
3. **C1 is not evidence for every new solver path, and should not be cited as such.**
   - By M1's probe, the TSQR collinearity screen never drops a column in these studies.
   - Whether LARS starts, `_newton` or `_refine` run at all is unrecorded.

   Count them per call: `_lars_starts`, `_newton` and `_refine` are module globals called through
   the module, so the hook can wrap them as counters. The C1 result can then state its coverage,
   and the TSQR, arm-dependent and controls-only claims rest on tests 7 and 9.
4. **Brief mechanics:**
   - In Windows PowerShell 5.1, `> trial-summary.json` writes UTF-16 with a BOM. Use
     `| Out-File -Encoding utf8`, or give `summarize` an `--output` argument.
   - Give literal commands for:
     - the gzip: `python -c "import gzip,shutil,sys; shutil.copyfileobj(open(sys.argv[1],'rb'), gzip.open(sys.argv[1]+'.gz','wb'))" f`;
     - the last 200 lines: `Get-Content <log> -Tail 200`;
     - the rate check: `(Get-ChildItem $R\*.jsonl | Get-Content | Measure-Object -Line).Lines`
       every 30 minutes against the 105 per minute.
   - Add the `Scratch:` line that `guide/studies.md` requires (`$R`, `$O`,
     `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-*\<key12>`), where the plans checkout lives,
     and a sleep or power setting for a run of about 33 hours.
   - The records are about 3 KB per replicate, so about 140 MB for trial before gzip.
5. **The committed artifacts predate `bcf54f01`'s lasso.**
   - The manifests' `atmle.py` sha256 (`5f05aaea…`, the same in both) matches no `atmle.py` in
     `bcf54f01`'s history, as LF or as CRLF.
   - The studies were registered in #950 (2026-11-30). The atmle fallback then changed on
     2026-12-02 (`486de7bb`, `206dfaae`, `8cfe49c9`) and again later, with no regeneration
     and no entry in `provenance-revisions.md`.
   - C1's "none" therefore means "unchanged from `bcf54f01`". The plan's statement that the
     run's artifacts differ from the committed ones "only by library-version drift" is
     unverified.

   A free check: the brief keeps the venv of the committed runs (installed-distributions sha256
   `a7b2289e…` in `run.log`). After the run, the row thread diffs `replicates.parquet` against
   the committed file per key, on `estimate`, `std_error`, `ci_lower` and `ci_upper`. If the
   stack is the same and the values are equal, that is end-to-end evidence covering M1's gap.
   If they differ while every C1 call matches, the change predates this row and is reported,
   not attributed to X141.
6. **The reference takes `KKT_TOLERANCE`, `_N_LAMBDA` and `_RANK_TOLERANCE` from the candidate
   module.** They equal `bcf54f01`'s today (checked). A later change to them would move both
   sides together. Pin the literals in the reference, or assert them in a fast test.
7. **Placement and run time are fine.**
   - Local is right: the drivers have no `--shard`, and the cloud shares exceed 24 h.
   - `probe_gap.py` fit 14 unhooked trial replicates in 63 s sequentially, about 4.5 s each,
     against 8.3 CPU-s per replicate in the committed `run.log`. The smoke's 17.9 CPU-s per
     replicate is mostly start-up.
   - About 7.5 h plus 25 h, plus about 10% for the reference, stands. The first-checkpoint rate
     check covers the rest.

## Answers to the brief's questions, in one line each

1. **Detection:** every call is reached, but refusals (B1) and dictionary values (M1) are not
   compared, and completeness is not checked (M2). There is no mutation control (M7).
2. **Match rule:** right and strict, and declared before the run. A dependent-column false
   mismatch is about 0 here. A rounding near-tie in the penalty index has a chance of a few
   percent to about 40% (M5). "Regenerate and explain" is adequate once M5 is added.
3. **Read-only:** true for values and false for timing columns. The hooked/unhooked check is not
   in the code. Either drop the claim or run M4's two `--fresh` smokes in the row thread.
4. **Brief:** placement is fine. As written, the sequence fails at the selective guard, and the
   expected exit code 1 is unstated (B2). Interpreter, `HEAD` and restart need pinning (M6),
   plus the mechanics in minor 4.
5. **Other waste:** a stale cache or a new `$R` gives an incomplete record (M2), and a hooked
   regeneration with no provenance note (M3).

## Remediation summary

| finding | change | where |
| --- | --- | --- |
| B1 | compare and record candidate refusals; failures count as mismatches | `atmle_equivalence.py`, plan 5 |
| B2 | explicit sequence with clean-tree check; expected selective exit 1 | brief |
| M1 | compare `phi`/`psi` values, the `columns=` path, names and dropped sets | `atmle_equivalence.py` |
| M2 | expected counts and `complete`; `--fresh` first launch only | `atmle_equivalence.py`, brief |
| M3 | note appended after `main` clears; plan sentence; timing caveat | `atmle_equivalence.py`, plan 5 |
| M4 | drop the claim, or two `--fresh` smokes compared without `*_seconds` | plan 5, row thread |
| M5 | dump mismatch inputs, record both risks, declare diagnosis order, selective exception | `atmle_equivalence.py`, plan 5 |
| M6 | named checkout and venv, frozen run branch, no fetch on relaunch | brief |
| M7 | fast test with mutation controls for the hook | new test module |
| minors 1-7 | as listed | hook, brief, plan |

Re-review: the hook diff and the amended brief and plan, with no run needed. The M4 smokes
(about 10 minutes) and the M7 test are the evidence.
