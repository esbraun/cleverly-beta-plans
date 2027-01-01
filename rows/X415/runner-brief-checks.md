# X415 remaining checks

Place: Google

Use the library patch on ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. From its root, run
`bash runner.sh N` with evidence/build/runner.sh and one shard number per job.
Keep the tests' fixed random states and one numerical thread. No study or registered draw.

Use locked 3.13 for shards 0–6. Shards 0 and 1 cover continuous time, 2 covers Riesz,
3 longitudinal, 4 point, 5 the remaining memory checks and 6 the four closest related suites.
Use a torch-enabled job for the joint guard in 3. Check 7 on the supported CI matrix
including 3.11, 3.12 and newest dependencies on 3.13. Locked 3.13 already passed 7 locally.

Return the interpreter and dependency versions, exit code, item outcomes and timings.
Shard 7 must pass with exactly the five strict cases in the report and no XPASS.
A failure in another shard that passes at BASE blocks handoff. Recheck only those failures at BASE.
A failure on both trees belongs in the comparison record. These checks decide test portability
and regression status only. They do not authorize any change to a threshold or a support label.
