# The held rerun of `few_cluster_point_estimands`

> **Released 2026-12-24.** The check at the end of this file passes at cleverly-tmle `726e3575ee8`. [brief.md](brief.md) holds the new `RUN`.

**The check.** [forecast_fit.py](forecast_fit.py) refits 30 audit draws of each of the 143 draw keys that hold an over-wide red control, and [forecast.py](forecast.py) reads them (1.7 core-hours). Every point estimate is the committed one to the bit.

| reading | former rule | this rule |
| --- | --- | --- |
| over-wide control cells that clear 1.20 | 0 of 5,248 | 5,075 (97%) |
| configuration, option and estimand keys at 9 clusters or more, every cell clear | 0 of 299 | 265 |
| standard error against the committed one, median by count | 1 | 0.69 at 6 clusters to 0.83 at 39 |
| coverage on the same draws, by count | 0.965 to 0.974 | 0.933 to 0.955 |

- **What stays red.** 161 of the 173 cells are declared `DRTMLE` at 8 to 15 clusters: a few very large standard errors carry the mean, and its projection estimates take no arm rule (ratio 1).
- **What may turn red.** The fold-evaluated fits cover 0.90 to 0.93 at 8 to 10 clusters, against the positive rule's 0.90. A few of their cells may fall short, and the recomputed floors may move. That is a result to publish, not a fault.
- The 30 draws are shared by all the cells of a key, so the coverage figures are noisier than their cell counts suggest.

The rest of this file is the record of the hold.

Moved from X151 when it closed (2026-12-23). `brief.md` is the runner brief and `scripts/` holds its
scripts. The compute design behind the brief is section 5 of
`861e276f:rows/X151/fixes/regen/screen/plan.md`.

**The largest study is on hold.** `few_cluster_point_estimands` is 901 of the 1,350 core-h. Projecting
its committed 99% upper ends by the new over old standard error (2 or 3 refitted draws a cell, a
sample of laws and counts, 60 keys) turns 1,386 red cells into 266, but a key passes only when all its
cells do: 17 of 60 keys would clear, and 31 of the other 43 stay above 1.25 against a bound of 1.20. The held
forecast draws give the same share, 16 of 56. The study would come back red, and a later fix for
the remaining keys would need it again. These are rescalings, not a rerun.

- **Decision:** hold it (the project coordinator, 2026-12-22, not Eric; he can reverse it at any
  time). Its row in `reruns-pending.md` and its "Rerun pending" note stay.
- **What triggers the run:** a library fix that narrows clustered intervals at 9 to 20 clusters, where
  the remaining failures sit. X313 is the candidate. No one has checked that its rule reaches these
  cells.
- **X187 part B does not release it** (checked 2026-12-23 at cleverly-tmle `6a08da3d`, #1285). Part B
  had to land first, because it moves this study's `stratum_*` keys, but it widens their standard
  errors: by 0.8% on average over the refitted draws common to both commits. Every other key's
  standard error is unchanged to the bit on those draws. On the
  same draws the projected red cells go from 243 to 252, and still 43 of the 60 sampled keys stay red,
  31 of them above 1.25. 26 of the 43 are not stratum keys, so part B cannot reach them.
- **Check before launching:** repeat the projection at that fix's commit, with at least 30 of the
  committed audit draws per key (about 4 core-h). Launch when it forecasts that the keys clear, and
  re-pin `RUN` in `brief.md`.
