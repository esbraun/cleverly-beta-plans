# G4 evidence notes

- 2026-11-20, sentinel correction. The first `child.py` hashed `repr()` of code constants, and a
  set literal (`kind in {"par", "paf"}` in `targeted_tilt_estimates`) is a frozenset whose repr
  order follows string hashing, which PYTHONHASHSEED randomizes per process. The candidate G4a
  sentinel therefore alternated between `a4897d67...` and `fa564ed8...` across processes (the
  baseline's happened to repeat `b5c5c0f3...` in the runs seen). `child.py` now hashes a sorted
  repr of frozenset constants; the stable values are in `sentinels.json` (G4a base `1fb75688...`,
  cand `361c660c...`; G4b unchanged). The pilot cell `tip 10000 pilot` started under the old hash,
  so its rows' `isolation_ok` flags are not meaningful; `stats.py` re-checks every row's imported
  path and accepts, for rows of that cell only, the old per-arm values listed here
  (`isolation_recheck`). Later cells use the stable hash.
- 2026-11-20: the first accept.sh launch was stopped within a minute (no completed pair; its partial rows removed) to raise the tiprep budget to 1,800 s, since three draws at 100k take about 3 x 200 s on the baseline.

## Second acceptance launch superseded (2026-11-20 08:25Z)

The second `accept.sh` launch ran on candidate `ed663efc`. It was stopped during the first
tip 100k pair for two reasons. The implementation review then asked for changes to the G4b
code (thread-backend guard, module-named replay, Gamma = 1 kept serial), so the marginal
cells had to be rerun at the final head. And two test runs overlapped its timing pairs on this
4-core machine: the reviewer's targeted suite (`-n 2`) and one of mine (`-n 4`). Its 43 rows
are in `superseded-accept-launch2.jsonl` and its log in `superseded-accept-launch2.log`. Every
pair in it was bitwise. They are kept for the record and are not read by the acceptance
verdict. The third launch ran at the final head with nothing else running on the machine.

Final candidate head: `797f8057` (review fixes). Its G4a sentinel is unchanged
(`361c660c…`); its G4b sentinel is `97fe32b4decb33a75243a4ac3fa595e8ebc0db11d2423d99e5f42794122a8dea`,
now in `sentinels.json`. Digests at the final head: `eq3-g4-cand-2k.txt` (tilt, against
`eq2-g4-base-2k.txt`), `eq3-marginal-4k.txt` (baseline `n_jobs=1`, candidate `n_jobs=1` and `3`)
and `warn3-g4-cand.txt`.
