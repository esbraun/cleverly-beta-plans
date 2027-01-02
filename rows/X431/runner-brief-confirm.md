# Optional confirmation of the stopped screen
Place: Google

No launch now. Reporting only, after independent design review and a pushed frozen copy of these probes. No change can ship from this run. Use clean origin/codex/x387 at 76cb648d296608edd49a70e1cfe37c2aa68a4b99 with the locked dev environment. Verify probe hashes against delivery. No canonical data required. No registered seeds.

One rare_mid cell at n=2000. Fixed indices 10000 through 69999 with the local screen root and disjoint indices. Retain the first 375 hidden visit 3 risks per residue modulo eight. The selection is on fit status, never coverage. Any failed eligible fit, incomplete shard, shortage or assertion stops interpretation. Report counts of exclusions. No substitution or extension. The sole question is whether existing two-sided coverage among those risks falls below .90. For 3000 hits of the status, exact two-sided 99% limits exclude .90 below at <=2656 covers and above at >=2743. Power exceeds .999 at .80 or .95 respectively (confirm.py). Otherwise inconclusive. Other columns exploratory. No calibration, comparator or new interval claim. Diagnose a contradiction before any new proposal.

200 selected fits in 209.16 CPU seconds for 1829 proposals. Project 1.91 CPU-hours, allow 3. Use eight Spot shards, one worker per VM, two hours each including setup, subject to fleet budget. Operator assigns j=0 through 7 once each. In the common parent set P to the frozen probes directory and O to a new persistent output directory for this shard. Save P,O,j in env and source it on each shell entry.

    . ./env
    export PYTHONPATH=tmle/src:tmle PYTHONDONTWRITEBYTECODE=1
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    tmle/.venv/bin/python -u "$P/screen.py" "$((10000+j))" 70000 8 >"$O/$j.part" 2>"$O.stderr" && mv "$O/$j.part" "$O/$j"

Stay active through completion. Snapshot hourly and at completion with SHA256, verify after download and delete VM immediately. After preemption restore verified completed shards, restart an incomplete residue from scratch in a fresh directory with identical index and split. Never concatenate partial outputs. After two preemptions report to owner. Operator collects only final files into one directory and runs with the same environment

    tmle/.venv/bin/python "$P/confirm.py" "$O"/{0..7}

Archive raw outputs, environment versions and verdict for review. Remove snapshots and scratch after verified handoff.
