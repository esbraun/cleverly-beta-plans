# X138 whole-fit witnesses

Place: Google. Run only after the reviewed library patch has a commit. Record its full SHA and substitute that pin for the earlier build throughout `brief-witnesses.md`. Verify HEAD before starting. No commit was created in the read-only build.

Follow that brief's setup, isolated execution and restart rules. Keep the three fixed inputs in `probes/p04_witnesses.py` unchanged. The shards are `--only point`, `--only ltmle` and `--only survival`, in that order, one at a time. Record each result once. No concurrent load.

Report each CPU comparison against the point within a factor of 1.5 and each wall comparison against the probe's bound. These check how well the priced subset describes a whole fit. Report misses as such. The missing forest can dominate. No result changes the accepted prices or closes X163-F10.
