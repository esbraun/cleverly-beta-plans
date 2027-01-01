# X416 repair

## Open questions

None. All nine findings reproduced on BASE `69cd14d4`. The seven surviving mutations included the redundant observed check for one-sided legs. A judge that needs a minimum denominator distinguishes it.

## Findings

Source references use `tests/studies/evidence/` and test references use `tests/unit/`. Evidence is in `evidence/repair/`.

- **M1** — `reading.py:212` and `shards.py:148`. BASE merged attempt 2 after a kill, then refused the record. The reader now requires a positive integer and enforces any declared exact attempt. Merge still compares against kills. The resumed fit in `test_study_shards.py:624` failed, merged and read with one loss. The explicit attempt 1 case in `test_study_reading.py:144` still rejects 2.
- **M2** — `shards.py:230,262,315,326,590,761`. BASE refused merge on another type. The declaration lists allowed types in `machines`, outside the digest. Run and restore check the shard's first type. Two types merged on a third, while wrong-type resume and restore and changed versions failed in `test_study_shards.py:653`.
- **M3** — `test_study_reading.py:203,230,250` and `test_study_shards.py:682,694`. BASE let seven mutations through. The controls now distinguish 20 withheld in 1,000 from the same count plus a loss, ban a loss after 10 hits in 10, require the observed denominator, reject an exhausted cell beside survivors and reject availability on another population. A foreign header enters an unsealed root and the next run refuses it. Alternating shard assignments expose shard-order merge.
- **M4** — `guide/studies.md:346`. Design rules lacked the runner and reader. Added ordered declarations, both selectors, smoke and bad-merge checks, brief, recovery, migration, strict reading and separate `would_cover` with reference limits. `studies-guide.diff` passed reverse application and whitespace checks.
- **m1** — `properties.py:942` and `test_evidence_framework.py:1488`. Numeric flag arrays now validate in bulk. Other inputs retain scalar checks. Two million flags took 0.7144 s on BASE and 0.0173 s in the isolated repair probe, including equality checks.
- **m2** — `shards.py:766` and `test_study_shards.py:701`. BASE rewrote sealed history. A verified sealed run now returns without writing. A deliberately planted temporary file still fails inventory checks.
- **m3** — `shards.py:552` and `test_study_shards.py:708`. BASE exported while owned and restored no kill. Snapshot now takes the lock and cleans markers before copying. The competing export failed and the restored failure recorded attempt 2.
- **m4** — `docs/development/method-benchmarking.md:561–583`. Replaced the live-lock instruction with timed runs separated by snapshots after workers stop. Documented machine placement, sealed verification and attempt checks.
- **m5** — `shards.py:161,181,248–275` and `test_study_shards.py:727`. Cache the decoded declaration as read-only nested values. Three lookups went from three decodes to zero. The same 50,000-fit probe went from 3.9273 to 3.4021 s for construction and 0.1318 to 0.0278 s for keys and paths. Timings are single runs, without time gates.

## Commands and outcomes

Run from the library root with its own source on `PYTHONPATH`. Script names below refer to `evidence/repair/`.

- `python check.py` on BASE ended with `keys 0.2`. `python recheck.py` uses the machine list and stubs only repository state and versions. It ended with `keys 0.03`. Both runs agreed on all 231 split cases.
- `python probe.py` ended with `repeat decodes 3` on BASE and `repeat decodes 0` after repair. See `base-probe.txt` and `isolated.txt`.
- `python mutate.py` caught 2 of 9 on BASE and **9 of 9** after repair. Both runs ended with `receipt not compared CAUGHT` in `test_seal`. The original completion and receipt guards still caught their mutations. See `base-mutations.txt` and `mutations.txt`.
- `pytest -q -n auto --dist loadgroup tests/unit/test_{study_shards,study_reading,evidence_framework,replication}.py` — 211 passed in 74.76s (0:01:14). Both artifact identities ran.
- `CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit` — 2 failed, 12420 passed, 1 skipped in 99.53s (0:01:39). The skip needs a full checkout.
- On BASE, `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup` with only the two failed node IDs from `static.txt` — 2 failed in 20.65s. Both ledger tests failed in both trees on the absent `continuous_time_longitudinal/longitudinal-rows.csv.gz`. No extra study data fetched. Tracebacks omit local prefixes.
- After paragraph breaks, `CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit/test_documentation_{links,prose}.py` — 8753 passed in 25.89s.
- `ruff check .` — All checks passed!
- `ruff format --check .` — 4149 files already formatted
- `mypy` — Success: no issues found in 418 source files
- `python -m tests.prose --path docs/development/method-benchmarking.md` —   Split one only where it carries more than one idea.
- `git diff --check` and the guide reverse check returned zero.

## Limits

Lean checkout, locked Python 3.13 environment, five test workers, one numerical thread each. No study draws or changes to scientific settings. The full suite and full-checkout CI remain outside this run. The documentation build would install the project and fetch external inventories, outside the network allowance. Use `full-ci` for review.
