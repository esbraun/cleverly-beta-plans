PRIORITY: fix study
# X426 mar_hidden
Place: Google. Draft blocked until declaration, design and finished-change reviews clear.
Bind SHA to the reviewed pushed codex/x426-mar declaration before dispatch.
One public clone per VM, worktree at SHA, git sparse-checkout add tests/canonical/mar_hidden
(cone, include source, tools and tests/studies). Check git rev-parse HEAD equals
upstream and SHA, LF, empty git status -s, locked uv sync --python 3.13 --locked
--extra dev. No other study data. Smoke all 16 groups before dispatch.

Preview python tools/study_vm.py x426-mar --shards 8 --indices 1 2 3 --hours 6
then append --launch. Repeat for 4 5 6 then 7 8 within quota. Record zone, wait
for each ready.txt, SSH via IAP. Source private env each shell block defining s
(assigned 1..8), O (empty external shard directory), bucket, locked Python on
PATH, PYTHONPATH=src:., OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS,
VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS all 1. nproc --all, one job.
All groups, blocks b mod 8 = s-1. Keep session alive.
(python -m tests.studies.mar_hidden run "$O" "$s" && touch "$O.done") >"$O.log" 2>&1 &
pid=$!
python tools/wait_run.py --pid "$pid" --log "$O.log" --done-file "$O.done" --progress-cmd 'ls "$O" | wc -l' --checkpoint-cmd 'snapshot' --max-minutes 50
Stage plans wait tool externally. Timeout 3300000 ms, fallback 9 min/600000 ms,
report fallback. Repeat until exit. Env exports snapshot function per study-vm.md
141-155, tar completed j-b.csv only, unique label, SHA256 and create-only upload
at every part, hourly and before expiry. Operator verifies, extracts separately,
pushes git add -f --sparse from second tree to codex/x426-mar-ckpt. Delete VM
after verification. Resume only after deletion, fresh label, clean SHA, restore
verified CSV to O, same command skips complete blocks. No duplicate jobs.
Row merges python -m tests.studies.mar_hidden merge "$ROOT" over eight directories,
2560 CSV, 1536000 rows. Send one result or failure. Preserve red runs. Only declared
outputs to codex/x426-mar-results and results PR. No edits or retries for color.
Clean snapshots and scratch after receipt.

Smoke took 24.09 CPU seconds for 96 paired draws. Allow about 17.84 CPU hours
before merge, 2.23 per shard plus overhead. Run tests.studies.mar_hidden smoke
and tests/unit/test_mar_hidden_design.py on the reviewed declaration first.
Follow tests/studies/mar_hidden.md. The merge checks 14,886 ordinary hits,
14,809 thin hits and strictly fewer in the specified omission controls.
Failure holds the stress claim. Preserve red output and investigate before any
fresh declaration. Groups 9 through 13 report only. Include coverage by observed
focal outcomes in group 13, paired width in group 9, and width with the RR
slope floor in group 11. Caution subsets are unavailable before X413.

For small12 check only the difference. Cell 14 must cover at least 14,809
of 16,000 times and cell 15 strictly fewer. Cell 15 disables empty-prefix
sampling noise for means and differences alone. Report all six outputs
in each group. The 44 checks have joint power above .99999999999 at the
declared alternatives. Failure of either new gate holds the claim.
