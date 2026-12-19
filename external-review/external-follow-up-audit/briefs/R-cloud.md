# R remote execution check

Run the [deterministic probe](../probes/R/continuation_blip.py) from plans commit
`2ecef9f4e9869937502696c9da3a135e27986d5b` against library commit
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This checks the remote execution path
and preserves the separate Linux observation for review. The original Windows records stand.
This is a fixed-input probe with NumPy seed 19, generator and learner seeds 0, n = 4,000 and
nine comparisons. No coverage or timing inference, registered rerun or Monte Carlo study.

The coordinator runs `bash R-cloud.sh` once in a fresh directory using the
[study VM guide](../../../guide/study-vm.md). Use one eight-vCPU worker with 32 GiB,
one hour total including setup, ten minutes maximum for this short probe. The local workstreams
were stopped due to contention. Use the locked Linux environment and record its versions. The
operator monitors in the foreground and checks progress every few minutes. On interruption,
inspect any completed output before making a new allocation. Keep all completed observations.

Check for all nine labelled output lines and a clean library tree. Save the two text files in
`out/` as a checksum-verified private snapshot, transfer to `runs/R-cloud/`, and commit and
push the checkpoint to the audit branch. Remove the VM and confirm the disk is gone. Keep
access details and transport logs private. The operator makes no statistical judgement.
