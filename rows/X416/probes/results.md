# BASE against the serial prototype, Windows, 2027-01-01

From the parent of the repositories run python plans/rows/X416/probes/check.py and python plans/rows/X416/probes/compare.py sequentially. Use the supplied interpreter, PYTHONPATH pointing to tmle/src and tmle, one numerical thread, PYTHONDONTWRITEBYTECODE=1 and GIT_NO_LAZY_FETCH=1. The second script needs local Git objects for both parquet files. They were present despite sparse exclusion. No checkout change or draw. Each process verifies the import. Temporary roots live only for the check.

compare.py compares the complete direct BASE reading with the same functions after scoped fit_replicates audit requests, disk round trip, merge in reverse shard order, declared identity census and strict validation. Exact frame equality, including order, and raw byte equality with tests/studies/evidence/manifest.py:481 csv_text. No sort, float rounding or tolerance in those comparisons.

| BASE and prototype, identical bytes | Length | SHA-256 |
|---|---:|---|
| X395 rows (32,000) | 5264742 | ae98ff5e7a9f7c8ada83aeeaaf5bbf4e535a1dc65b3cc4b55f9dea6dc437d6b7 |
| X395 score (8) | 2552 | e4ca4879fc66fa18b84b2317a70e3f6e1efb2a5d7d7e496772af6732ecd3255a |
| X353 property rows (212,994) | 38797949 | 9c0054ae6d0c812c46d891dcaacec8097a42eb85123e83df709ecc9a1935b82a |
| X353 gates (37) | 3300 | e0d2bc13c54de60cb7c93adbc747782fa767fa71a90a85e9c22f5ff95d6e2d68 |

X395 static_arm_rr_interval.py:176 scores all four laws and both roles, one audit shard, 423 unshown. X353 thin_node_supplement_properties.py:74,120,155–165 and thin_node_supplement.py:586 use three property shards here, 5,992 withheld rows and 58 recorded failed fits × 7 outputs. Checked property_failures.py:270 and exact failure identities. Compared gate_table as generated, not the separate failure-accounting verdicts, bootstrap summaries or primary phase. These are block audits of saved rows, not fits. Each block keeps its actual indices. The reader checks every output against the independent declared range. Original study gates run unchanged after validation.

Separately, the keyed decisions reserialized from committed verdicts.csv and gates.csv match exactly (132 and 1,109 bytes). The whole archived CSV files do not equal local recomputation even directly at BASE. Two log_factor and one rr_factor differ by at most 2.22e-16, two value and one slack by at most 1.11e-16. No claim of reproducing archive compression or those historic float strings.

check.py killed its child by Windows TerminateProcess (os.kill with SIGTERM, exit 15) after flushing the second temporary header. One final, one temp, no receipt. Direct resume and snapshot restore each reused one. Both matched clean outcomes including one fitting_failure. A zero deadline paused without a receipt. Foreign run, commit, machine, declaration, rule, transplanted file, missing/repeated/extra shard, row and hit mutations and no shown control all refused. Linux delivers catchable SIGTERM, use SIGKILL to force death. POSIX allows renaming over open readers and directory fsync. Windows requires compatible sharing or closed handles. Neither platform's power-loss durability follows from this check.

Probe limits. Inline _pool, scoped pickle proxy, single owner, single label, fixed host token, no real checkout guard, lock, concurrent writers, retrying pool or directory sync. Production must use real workers and the explicit hook in plan.md. The prototype uses a single rule per audit and the original verdict functions. Synthetic controls exercise endpoint selection. No Linux run.
