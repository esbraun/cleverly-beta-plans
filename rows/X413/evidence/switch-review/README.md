Checks of the switch at `b37aa71d`. Run from a checkout of the library with `src` and the checkout on `PYTHONPATH`. The scripts write to `out/`.

- `dump.py SHARD 4`: fits the 253 kinds and keeps summary, repr, assessment, warnings and every reading. `stat.py` counts from it ([stat.txt](stat.txt)).
- `num.py SHARD 2 TAG`: point, interval, standard error, p-value, inner status, label, bootstrap, bands and a hash of the influence curve. Run on `4c56fd8f` and `b37aa71d`, 813 entries, none differs.
- `p1.py` (forest plots), `p2.py` (few non-events, truncation plot, refused bounds), `p3.py` (three named treatment levels).
- `cacheck.py`: a pytest plugin that records each object handed to a printer without the fields `cautions` and `assumptions`.
