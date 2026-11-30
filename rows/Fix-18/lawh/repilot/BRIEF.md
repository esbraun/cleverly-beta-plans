# Runner brief: Fix-18 law H re-run pilot (resume)

**Placement.** Cloud, one runner on 4 cores. About 8.6 CPU-h remain (about 2.5 hours on 4 lanes).
Measured rate: 313 CPU-s a fit at n = 8,000 for H1 and H4, against 85 s at 2,000 (the remedy pilot).

**Declaration.** The section "Re-run pilot on the grouped harness" in `rows/Fix-18/lawh-study.md`.
Code: cleverly-tmle `claude/fix18-lawh` at **afa87bdbd** exactly, checked out detached. Do not
change code, seeds, arms or files outside this directory.

**Resume.** The jsonl files here hold 23 replicates in each of four lanes (H1 and H4 at 8,000,
two lanes each). The runner skips replicates already in a file, so rerunning the same commands
finishes them.

From the cleverly-tmle root, with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`
and `O=<plans checkout>/rows/Fix-18/lawh/repilot`, run these jobs four at a time (for example
with `xargs -P 4`), heaviest first:

    for n in 8000 2000; do for arm in H4 H1 H2; do for lane in 0 1; do
      python -m tests.studies.mtp_ratio_second_order_run run $arm repilot $n $lane 2 50 $O/${arm}_n${n}_${lane}.jsonl
    done; done; done
    for n in 8000 2000; do for arm in H3 H5; do
      python -m tests.studies.mtp_ratio_second_order_run run $arm repilot $n 0 1 50 $O/${arm}_n${n}_0.jsonl
    done; done

**Done when** every arm has 50 lines at each size: H1, H2 and H4 as two 25-line lane files, H3
and H5 as one 50-line file. Then run, and save the output as `reading.json` in this directory:

    python -m tests.studies.mtp_ratio_second_order_read remedy $O $O afa87bdbd afa87bdbd repilot

Commit the jsonl files and `reading.json` to plans branch `claude/project-thread-x2kb3b`, push,
and report to the Fix-18 thread. Do not interpret the reading.

**Stop** and report if any fit raises, or if a line's `commit` is not afa87bdbd.
