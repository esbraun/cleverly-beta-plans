# X411: first independent review, of draft 1

2026-12-31, in a fresh context, with the library runnable. Condensed from the report by the row's author; numbers unchanged. Answers are in [section 10 of the proposal](proposal.md#10-what-the-first-review-changed).

**Verdict: amend, then put to the owner.** The direction is right, and dropping "no study matched" as a reason is sound. 1 blocker, 7 majors, 6 minors.

## Blocker

**B1. The command printed in every caution fails on a yes/no outcome, and its default gives a false pass.** 1,000 rows, 77 treated, 2 events among them, a fit that reads `supported` today. `refute(tests=("plasmode",))` raises `CapabilityError`. With `BernoulliAdjustmentOutcome()`, 400 draws, it passes with coverage .948, at risks near .4 to .6. With an intercept and effect set by hand to resemble the data it fails, coverage .882 [.847, .912]. The defaults are fixed (`validation/outcome_processes.py:551`), the coverage band is .88 to .99, and the tool refuses weighted fits, learned rules, mediation, dose curves, continuous time, two-phase and case-control data, adaptive TMLE and fits made with `TMLE(...).fit()`. Fix: a process matched to the fit, before any caution ships.

## Majors

- **M1. One threshold is not enough for longitudinal fits.** 620 positive cells without learned rules at 20 to 39 clusters cover under .90, and 619 are longitudinal. On law `k3_l3_none_end` at 39 clusters, among 169 of 300 draws where no caution would fire, coverage is .787. Fix: 40 for longitudinal fits.
- **M2. The rows that decide a contrast or coefficient are not counted.** X396 (.86) has thousands of followers and events, and 20 deciding rows with 2 events: nothing fires. X384 fires for `paf` only. X357 needs a count per level. X361 is not seen, because splines count as Donsker. X391 at exactly 5 rows a fold covers .875 to .889 silently. X395 is silent in about 28% of samples of one law. Fix: count deciding rows, at 24; thin folds under 10.
- **M3. The experimental list omits DR-TMLE with an estimated mechanism and Benjamini-Hochberg p-values, and a mark on the method line is lost in tables, exports and plots.** Fix: a caution for open theory, on the estimate.
- **M4. The numbers are not those of the code.** 20 rows would replace 160 in sample, 24 for ATT, ATC and coefficients, 60 for doses and 49 followers in continuous time; 20 clusters would replace 15 design degrees of freedom. Fix: keep them or show data.
- **M5. Some reasons of today have no home**, measured failures among them. Its table is the base of [mapping.md](mapping.md).
- **M6. The replay misses a refusal that reads the status.** Marginal bounds are refused at 8 clusters and given at 9 (`sensitivity/marginal.py:534`). No interval, degrees of freedom or standard error was found that reads the label or a row. Fix: compare refusals, warnings and verdicts too.
- **M7. The study rule would have passed the recent S1 faults** (X352, X384, X395, X396), which are small-sample faults of covered parts. Fix: a short committed screen for a new quantity or pairing.

## Minors

Counts of rows in sections 1 and 7 differed. The five shortfalls read .912 to .956, and `T11.in_sample` reads .866 to .885 at 26 unequal clusters. X314 does not fire and covers .929 to .944. X410 is a wrong number and not a label. X211 to X259 move work and do not remove it. `floors.py` leaves out 12,934 of 166,553 cells.

## Found sound

The counts of statuses, support rows, floors and lines; the tables of sections 2.1 and 2.4; the closing of X364, X383, X348 part 2, X316, X54, X386, X401, X387 and X399; 20 clusters for point estimates (1 of 7,404 cells fails).
