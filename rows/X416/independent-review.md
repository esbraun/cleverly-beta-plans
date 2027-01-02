# X416: independent review of the build

2027-01-01. Branch `codex/x416` at `69cd14d4`, base `f53face3`, plan rev 2. **Verdict: one repair run, then a short reading of it. 0 blockers, 4 majors, 5 minors.**

The reading rule is right, the runner works with the real guards and real workers, and nothing outside the change moves. Two defects stop a real run from being read at all. Neither gives a wrong number: both refuse. Scripts: [check.py](independent-review/check.py), [mutate.py](independent-review/mutate.py).

## Verified, no finding

- The `split` rule against my own formula for every N up to 6, W below N, every H and up to 2 losses: 231 cases, none wrong. The table of the plan was checked by enumeration in the plan review, and `binary_pairs` follows it.
- 197 tests pass in a full checkout: the two new modules, `test_evidence_framework.py` and `test_replication.py`, with the X395 and X353 identities and the three-worker cases that the report left out.
- Two shards run, sealed and merged in a clean checkout with the real HEAD and version checks and real workers.
- Ordinary loops: the code path without a scope is the old one, line for line. No threshold, seed, gate or label moved. The changed fixture in `test_evidence_framework.py` is the one the plan names.
- `_flags`: only `cell_summary` calls it. The screens of the plan review found no gap in a column that reaches it. `full-ci` confirms this on every study.
- The departures in the report are right, except M4. X405 and X416 both add the pair helper: whichever merges second takes the other's.

## Majors

**M1. After an interrupted fit, a recorded loss makes the whole run unreadable.** `reading.read` asks each failure record for attempt 1 (`reading.py`, the call of `check_failure` with `.get("attempt", 1)`). A host that dies leaves one kill count for each fit in flight. If one of those fits then fails on the resumed run, its record rightly says attempt 2. `audit` and `merge` accept it, and `read` raises "Invalid failure at a/c/r000000001." The shard is sealed, so nothing can repair it. Spot machines make this ordinary. **Fix:** `read` accepts any whole attempt of at least 1, since `merge` has already checked it against the kill count. A request may still declare an exact attempt. Test: start, leave a marker, resume, fail, merge, read.

**M2. Only the machine type that ran the fits can merge them.** `merge` calls `verify`, which compares `machine_type()` with the declaration. A merge fits nothing, and its owner is usually another machine: "Invalid plan at machine." One declared type also rules out a study split over cloud runners and Google, which `guide/studies.md` allows. The only way round is to set `CLEVERLY_MACHINE_TYPE` to something untrue. **Fix:** no machine check in `merge`. For `run` and `restore`, compare with the type of the shard's own first attempt, which the history holds, and let the declaration list the allowed types. Keep the version check. Test: merge under another type; two shards on two allowed types; a restore on a wrong type refused.

**M3. The tests do not guard the two rules that the plan review added, nor the checkpoint header.** Of nine wrong versions of the code, these survive the two new test modules:

| wrong version | why it survives |
| --- | --- |
| a lost fit is never counted as withheld (blocker B1 of the plan) | the example 20 of 980 fails already without a loss. Use 1,000 kept and 20 withheld: passes at .02, and with one more fit lost it must fail |
| `forbidden` ignores losses | the example has no hit, so its floor fails anyway. Use 10 hits of 10 with one loss |
| a checkpoint header is not compared | the transplant test copies into a sealed root, where the receipt catches it. Copy into an unsealed root, then `run` |
| a cell with no survivor is accepted | no test has one cell lost beside one that lived |
| an availability gate on another population is accepted | no test |

The code is right in all five; my witnesses for the first two behave as they should. The version that drops the observed check also survives, but is harmless: for these one-sided legs the completions are at least as strict. Merging in shard order is caught only by the X353 identity, so add a small plan whose shards interleave.

**M4. The studies guide does not have its text.** The report cites plans `guide/studies.md:344`, but plans main has no mention of the new plan, runner or reader. Scope makes it part of acceptance. **Fix:** deliver the paragraph of plan section 8, with `would_cover`.

## Minors

- **m1.** `_flags` now walks each value in Python: .82 s for two million flags, against .006 s. `cell_summary` was built from columns to avoid that cost. For bool, integer and float arrays test `((a == 0) | (a == 1)).all()` at once (.009 s), and walk only the other types.
- **m2.** `run` on a sealed shard rewrites `attempts.json`. If it dies in that write, the leftover temporary file makes the sealed shard refused for good. Return before recording.
- **m3.** `snapshot` takes no lock and drops markers. After a worker's death it loses the kill, so the restored fit starts again as attempt 1. Take the lock, and clean the markers first, as `run` does.
- **m4.** The page says to use `snapshot` "under the writer's lock", but `run` holds that lock until it returns. During a live run from another process, 3 of 106 snapshots failed because a marker vanished while the folder was listed. Say how it is meant: run for a part of the time, snapshot, run again.
- **m5.** Building a plan of 50,000 fits takes 5 s, and each `plan.spec` decodes the whole declaration again. Keep the decoded form.

## Next

One repair run by the builder on M1 to M4 and the minors, then I read only the repair. The pull request takes the label `full-ci`. No study runs.

## Second reading: the repair is clear

2027-01-01, `codex/x416` at `2ec9914f`, one commit on `69cd14d4`. Read: the repair, its tests, and the guide text on `codex/x416-repair-report` at `5959fc9c`. **0 blockers, 0 majors, 0 minors.** The build may merge after the join below.

- **Tests.** 211 pass in a full checkout (the four changed or affected modules, with both artifact identities).
- **Wrong versions.** All nine are caught now. I added five for the repair itself, and all are caught: the reader demands attempt 1 again, no machine check on resume, machines in the digest, a snapshot that leaves markers uncounted, and no check in the fast flag path.
- **M1.** My interrupted run now reads: five fits kept, one loss, attempt 2.
- **M2.** Merge works on another machine type and still checks commit, versions and inputs. Each shard keeps the type of its first attempt.
- **M4.** The guide text says what the code does. It lands when the change merges, not before.
- **m1, m5.** Two million flags take .013 s. A plan of 50,000 fits still takes 4 s to build, once, which is fine; looking up its keys fell from .19 to .04 s. A fit that closes over its plan still reaches a real worker, although the cached declaration is now read-only.
- **m2.** A sealed shard is no longer written to. A temporary file planted there by hand is still refused, which is right.

**Left before the merge:** X405 ([PR 1404](https://github.com/esbraun/cleverly-tmle/pull/1404)) merges first. The builder then joins main, removes X405's copy of the pair arithmetic and uses `binary_pairs` in both. That touches X405's verdicts, so I read the join. The pull request opens on the joined commit, with `full-ci`, so that CI runs once.

## Reading of the join with X405

2027-01-02, `codex/x416` at `016fb3ab`, main `fc3b85b9` merged into `2ec9914f`. **Clear: 0 findings.** Git merged every file without a conflict, and one commit follows, which makes X405's two places use `binary_pairs`.

- **X405's loss clause** before and after, on 1,500 random counts of my own (up to 2,000 fits, none to all withheld, no hit to all hits, up to 5 losses): 5,272 candidates, all the same, labels and slacks included.
- **The choice of v = 0** is right there: its floor does not depend on v, and its shown ceiling is largest when every lost fit is shown and hits.
- The static tier passes in a full checkout (12,519). That covers the two ledger tests that the builder's checkout could not run.
- `ruff`, `mypy` and `docs_impact` pass. Main has since gained X419, which touches no file of this change.

Pull request: [1415](https://github.com/esbraun/cleverly-tmle/pull/1415), with `full-ci`.
