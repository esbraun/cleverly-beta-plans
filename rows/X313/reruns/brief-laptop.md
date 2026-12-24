# Laptop brief: the X313 rerun of `ltmle_few_cluster`

> **`RUN` = `837c744627adf2f3361137192ec8e125d960ee1b`** on cleverly-tmle. It may start when the local queue has room. It ranks below any run that a release waits on.

**Reason (rule: fix).** The study `clustered-few-cluster-tmle` holds one over-wide red under `X313-few-cluster-width`
(`few_cluster_reference/drtmle_crossfit__equal10__j10__iid_t_control`), and X313 changes the interval of every clustered arm estimate.
It is on the laptop because its comparator builds the R `ltmle` image. About 12 core-hours, so an hour or so on 16 cores.

Run-only, Sonnet at medium effort. Do not change code, seeds, thresholds, tests or replicate counts, and do not rerun to change a result.

1. In a worktree of `RUN` with its study data (`git sparse-checkout add 'tests/canonical/ltmle_few_cluster/**'`), set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1.
2. Smoke, never into the repository: `python -m tests.canonical.ltmle_few_cluster.regenerate --replicates 2 --output <empty scratch>/smoke --jobs 4`. It passes when a `manifest.json` is written there. `git status -s` must print nothing.
3. Run: `python -m tests.canonical.ltmle_few_cluster.regenerate --output <empty scratch>/out --jobs <free cores>`. After a stop, repeat the same command: finished replicates are reused. Never pass `--fresh`.
4. A non-zero exit with a manifest is a red verdict, not a fault. Commit `tests/canonical/ltmle_few_cluster/` as it is, with the message `Regenerate ltmle_few_cluster at 837c744627ad (X313: fix)`, on the cleverly-tmle branch
   `claude/x313-rerun-ltmle_few_cluster`, and push. Open no pull request. Without a manifest, commit nothing and report the end of the log.

**Report** to the X313 row thread: the branch and commit, the verdict lines of `run.log`, core count and wall time.
