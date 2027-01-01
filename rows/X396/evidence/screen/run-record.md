# Run record of the screen

- Code: cleverly-tmle `a78ef73501f0477ff30416eb85f7a0fbf7696566`, detached, `git status -s` empty before and after.
- Python 3.13.14 on a four-core cloud machine; packages in [versions.txt](versions.txt).
- One addition to the brief's setup: `pip install "pyarrow>=15"` (27.0.0). The brief installs `[all]`, and `tests.studies` imports pyarrow, which is in the `dev` extra. The first launch stopped at that import in all twelve sets and wrote no draw. Nothing else was changed before the relaunch.
- First stage: 2027-01-01 01:18:58 to 01:46:44 UTC, twelve sets of 1,000 draws, four at once. Confirmation: 01:47:09 to 02:19:31 UTC, set `0 0` only (the one with an `inconclusive` among `coverage`, `ratio`, `main` at laws 0 and 2), draws 1000 to 3999.
- CPU time, taken as the sum of each set's elapsed time from its file's birth and last write: first stage 1.69 hours, confirmation 0.54 hours.
- Draws with an error: none in any set.
- Readings: [read-first.txt](read-first.txt), [read-confirm.txt](read-confirm.txt) (this one also repeats the first-stage lines). Sets: `draws.tar.gz`.
