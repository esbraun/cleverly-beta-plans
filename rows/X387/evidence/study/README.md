# X387 level_means, second run, 2027-01-02

Library `5a5e1d2122bdcfb9a37b8c12446b9defa7f61392`, head of `claude/project-thread-98a72d`. Parent `3433b5da7c470b6b4ce4ec959a94ca4052edcc85`. Brief read at plans `408baa88`.

- One Spot c3d-standard-8, AMD EPYC 9B14 (AMD Genoa). The package list is the same as in the first run, line for line.
- Size check, parent run and all eight shards: exit 0. Draws from 03:38:12 to 03:40:04 UTC in a fresh folder, no old rows copied in.
- 16,032 draws and `parent.json`. All 14,198 draws of the first run and its `parent.json` (`2d7adb3e`) are the same byte for byte (`compare.txt`).
- One merge after that comparison: exit 0 (`read.log`). It asserts that cell 0 equals the parent and prints nothing for it.
- The draws are on cleverly-tmle branch `claude/project-thread-98a72d-ckpt2`, `tests/canonical/level_means/ckpt`.

In `run.log.gz` and `packages.txt` the home path is replaced.
