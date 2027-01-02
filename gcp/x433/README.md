# X433 run on Google Cloud

Declaration `a0147fe7e7bd241bb5d44eae9f6a5ea352815a26`. One Spot `c3d-standard-8`, two shards at a time, 2027-01-02.
Smoke, all eight shards and the merge ended with exit code 0. CPU time 0.95 CPU-hours. No preemption.

- `run.log`: the output of the eight shards, then of the merge.
- `smoke.log`, `exits.txt`, `cpu.txt`, `outputs.txt` (sizes and SHA-256 of the results), `packages.txt`.

Home paths are replaced by `<redacted-vm-home>`. The results are on cleverly-tmle `codex/x433-results`, and the
blocks on `x433-study-ckpt`.
