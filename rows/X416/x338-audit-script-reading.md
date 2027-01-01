# X338: independent reading of the audit script

This reading ran without the installed library. The scripts it names stayed in its own workspace.

**STOP the running audit. Preserve all four live ledgers before restarting.**

**3 blockers · 4 major · 1 minor**

The review found ways to lose checkpointed work, undercount CPU expenditure and leave requested comparisons unfinished. I cannot establish whether the live runs have already suffered these failures.

## 1. Ledger integrity

| Severity | Finding | Reference |
|---|---|---|
| No finding | A committed draw has a unique `(family, number, side)` key. An interrupted, uncommitted fit runs again on resume. It is counted once. | `registered_audit.py:843,945–949,998–1002` |
| No finding | SQLite excludes uncommitted inserts from a concurrent save. Restore refuses an existing ledger, including a newer one. | `audit_checkpoint.py:17,28–29` |
| **Blocker B1** | Checkpoints have no group, machine lineage, sequence validation or revision consistency check. Restore silently ignores conflicting jobs and digests, accepts foreign jobs and takes CPU seconds from the last chunk. Missing chunks break the rowid cursor and can cause subsequent saves to overwrite surviving chunks. | `audit_checkpoint.py:14–25,33–40` |
| **Major M1** | Jobs, versions and costs are read separately. A checkpoint can combine different committed instants. The gzip file is written directly to its final name, so interruption can leave an unreadable checkpoint. | `audit_checkpoint.py:16–25` |

The runner checks source digests separately for each side, but restore can discard conflicting digests before that check. The digest also excludes shared study dependencies outside `tests/studies`. See `registered_audit.py:865–876`.

## 2. Group and request coverage

**No finding on the four-way partition.** I enumerated the pinned study requests and compared the brief against `FAMILIES`.

| Group | Entries | Change jobs | CPU-hour cap |
|---|---:|---:|---:|
| A | 1 | 66,600 | 30 |
| B | 1 | 62,000 | 30 |
| C | 3 | 46,910 | 25 |
| D | 12 | 125,400 | 15 |
| **Total** | **17** | **300,910** | **100** |

The 17 entries comprise 16 registered families and the supplemental `three` experiment. The counts exclude proof-cleared requests. No duplicate generated job tuples were found within a family.

References: `audit-brief.md:21–37`, `registered_audit.py:51,274–409,904–923`.

- **No finding on normal side selection.** Change screens first. Base runs only clipped requests and requires the corresponding change record. `registered_audit.py:950–957`.
- **Major M2 — Missing-family detection.** A family absent from all four commands receives no jobs, requested-count file or delta entry. Inventory can still label it `audit`. There is no reconciliation against the complete expected assignment. The pinned registry returned 249 registrations, with 54 static-review candidates. `registered_audit.py:109–124,891–919`, `registry.py:610,1022`.
- **Major M3 — Confirmed unstable request identity.** `lmtp_ltmle_msm` property keys contain function objects. JSON conversion includes their process-specific memory addresses. A clipped request can consequently fail base matching and abandon the rest of that family. Reproduced in two processes. `crossfit_longitudinal_msm_properties.py:770–790`, `registered_audit.py:60–65,985–988,1028–1029`.

## 3. CPU budget and reporting

**The audit can exceed 100 CPU-hours.**

| Severity | Finding | Reference |
|---|---|---|
| No finding | Correctly configured group caps sum to 100 hours. Both sides share accumulated ledger costs. An intact restore carries the saved cumulative seconds forward once. | `registered_audit.py:50,845–849`, `audit_checkpoint.py:38–40` |
| **Blocker B2** | Work since the last surviving checkpoint disappears from the restored meter. Repeating that work consumes additional CPU. Restore also omits `over-budget.txt`, allowing a previously stopped projection to resume. | `audit_checkpoint.py:18–23,38–40`, `registered_audit.py:839–847,1022–1027` |
| **Blocker B3** | The projection prices only the current family's remaining requests and estimated pairs. It omits later families and pending pairs from earlier families. It uses average change-job cost for base work and never reprojects during base. The four printed values therefore cannot establish the required whole-audit forecast. | `registered_audit.py:924–931,1007–1027`, `plan.md:306` |
| **Major M4** | The watchdog can terminate a running fit, but `os._exit(3)` bypasses final reporting. Delta reads completed change rows only. Entire unstarted families and missing screens can disappear from the report, while earlier delta files can remain stale. | `registered_audit.py:852–863,665–679,1030–1035` |
| **Minor m1** | The cap defaults to 100 hours per process and accepts nonfinite values. A missing environment variable or `NaN` can defeat the intended allocation. | `registered_audit.py:50` |

The watchdog polls every half-second with a 60-CPU-second reserve. That is useful protection, but scheduling delays, blocked database writes and failure of the daemon thread prevent a strict guarantee.

## 4. Synthetic ledger test

I exercised the actual checkpoint script and runner control flow with synthetic fits.

| Operation | Observed result |
|---|---|
| Commit change IDs 0 and 1, insert ID 2 without committing, save | 2 jobs saved |
| Roll back ID 2, resume through ID 2 | Only ID 2 fitted |
| Restore older checkpoint over populated ledger | `restore needs an empty folder` |
| Restore into empty ledger and resume | IDs 0 and 1 retained, only ID 2 refitted |
| Append ID 3, save and restore | All four change IDs retained |
| Run base with synthetic clips on 0 and 2 | Exactly two base jobs |
| Append foreign chunk with conflicting digest and result | Foreign family accepted, first digest and result retained, CPU total reduced to 0.50 seconds |
| Remove middle chunk, restore, resume and save | Missing ID refitted, next checkpoint wrote **zero jobs** and overwrote an existing chunk |
| Force watchdog threshold during second fit | Exit 3, only first draw committed, no `delta.json` |
| Pair identical real property keys in separate processes | `ValueError unmatched IDs`, one pair left outstanding |

The last test also demonstrated that a family-level exception can leave the process reporting successful completion.

## 5. Scope and limitations

The runner diff changes only `registered_audit.py:50`. The checkpoint implementation is new. The projection, reporting and unstable-key defects are inherited, but they affect the running audit.

I verified both requested commit hashes. Missing Python dependencies were mocked for registration enumeration and synthetic control-flow tests. I installed nothing. I did not run real statistical fits, reproduce historical verdicts, independently certify every numerical proof, inspect live machine ledgers or measure their actual CPU expenditure.

**Before resuming**, reconcile all four ledgers and their checkpoint histories, establish cumulative CPU expenditure including lost work, validate complete request coverage, and correct the checkpoint lineage and whole-audit projection failures.

## Commands and tools

The complete 176-line command transcript, including the Python test harnesses and unsuccessful dependency checks, is preserved in `commands.sh`. I syntax-checked it with `bash -n`. The working directory is represented by `$REVIEW`.

One persistent Bash session was used throughout.

- **Repository operations:** `mkdir`, `cd`, `git clone`, `git sparse-checkout set`, `git checkout`, `git diff`, `git log`, `git rev-parse`.
- **Inspection:** `export`, `ls`, `test`, `nl`, `sed`, `grep`, `head`, `tail`, `cut`, `paste`, `wc`, `awk`, `diff`, `ps`, `jobs`, `wait`.
- **Tests and recording:** `python`, `cat`, `printf`, `history`, `fc`, `bash -n`. Python exercised SQLite, gzip, JSON, subprocesses, temporary ledgers, mocked dependencies and the runner's real checkpoint and resume paths.
- **Test harnesses:** `load.py`, `groups.py`, `test.py`, `inspect_jobs.py` with two hash seeds, `cap.py`, and `pair.py` with separate change and base invocations.

No pushes, installations, sign-ins, browser interactions or repository source edits.