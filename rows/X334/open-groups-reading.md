# X334: the 88 groups above 3 core-hours

Read on 2026-12-31 at 11:20 UTC, before PR 1361 was merged. Plan section 5 refits every replicate behind a gate on the SE, and a `supported` row that turns red stops the merge.

- **No verdict changes.** 86 groups pass before and after. Two were red in the committed run and stay red: `longitudinal-incremental-dropout` `competing_contrast_x2_h3` and `mtp-boundaries` `p4_sdr`.
- With the smaller groups read by the build, all 168 groups of the ten studies are settled.
- The four sets that the plan calls close pass. The nearest is `mix vs mixlast` at five visits: 10% to 12% of the fits are flagged, the mean factor is 1.042 to 1.049, and the coverage goes from .955 to .960 (`LTMLE`) and from .961 to .972 (`SDR`).
- **One set does not replay its committed rows:** `cross_fitted_policy_ltmle` of `stochastic-categorical-ltmle`. The estimate differs by up to .0002 and the SE by up to .00005. Its row in `recorded-before.md` names the outcome floor (X337) as a change that moves this study. The added part is zero on all 40,000 draws, and the reading applies the ratio of the two new SEs to the committed SE.
- The fits ran at cleverly-tmle `61b1a14a`. The later repair changed labels and no number. The verdicts were read with the gates of `10cacb8e`.

The tables are `read-<study>.csv` in [evidence/open-groups](evidence/open-groups/read-long-horizon-sdr.csv), written by the build's `verdicts.py`. The fits and run records are on the branches `claude/x334-open-*`. The **Recorded before** notes of the ten studies missed PR 1361 and follow in a docs-only PR.
