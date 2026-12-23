# The held rerun of `few_cluster_point_estimands`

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
