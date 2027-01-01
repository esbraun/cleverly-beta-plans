# Last reading of the joined build

This is a runner task only. The proposed pair extension stopped. The joined
build includes the hazard change and the transform fix. A later change to
the pair calculation needs a fresh protocol, including the prefixes below.

Allow 3 to 4 CPU-hours. Use the locked environment, the two complete study
directories and an untouched ed1d27b3 comparison tree. Record both revisions,
the joined patch digest, package versions and the job list. Keep one thread
each for BLAS, OpenMP, NumExpr and Polars and at most four processes, one
per core. Set SCRIPT to last.py beside this file. Work in a new output
directory outside both trees. Use Python without -O. Each invocation must
see just the indicated tree's src and root on PYTHONPATH, in that order.

Run the two December witnesses once on each tree. Keep stderr separately.
Use the joined tree for all commands after the first.

    PYTHONPATH="$BASE/src:$BASE" python "$SCRIPT" differences > base.json
    export PYTHONPATH="$JOINED/src:$JOINED"
    python "$SCRIPT" differences > joined.json
    python "$SCRIPT" list > jobs.txt
    python "$SCRIPT" "$CELL" "$OFFSET"
    python "$SCRIPT" reduce > readings.txt

Dispatch the CELL and OFFSET command once per line of jobs.txt. One writer per shard.
Reissue a stopped shard with its original arguments and environment. Keep
checksums and full logs. Check every 20 minutes. Stop for unexpected errors,
mismatched keys or incomplete files. Do not replace keys, edit artifacts or
change a gate. Gather every part before reduction. Preserve red readings.

For policy_pair 1955 record both public decisions and the level-disabled
interval, including the hidden and paid amounts. For the 1,000-row hazard
ladder 772 compare the rule difference at horizon 3 and band membership.
Report both intervals or a refusal for each moved key. These are checks
of unchanged direct decisions. No new bound is under study.

The five ratio cells have 17,284 remaining keys. The first five of four cells
use the verified no-hit rows. For shared_event use the archived proper-hit
mask through 2695 and score hits as losses. Prefix labels on lost rows are
placeholders for reporting only. No extra interval is granted. Keep paired
controls under the study's loss handling. Expect failures where withholding
removes coverage. The complete earlier cells are outside these five jobs.

Refit all 24,400 event keys across eight cells. An earlier two-key mask cannot
establish row coverage. Retain every horizon and arm and compare the exact key
sets, missing fits, point estimates and widths. Withheld intervals miss on all
arms. Check both complete and worst-case gates. Report changed keys and both
readings. Investigate every discrepancy, including any width difference from
the historical library, before attributing it to the patch.
