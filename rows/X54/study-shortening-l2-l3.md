# Shortening S-l2 and S-l3 (research notes, paused 2026-12-05)

Eric (2026-12-05): S-l2 (declared 1,520 CPU-h) and S-l3 (3,520 CPU-h) are too long; research a
redesign. Paused the same day under the usage hold. These are first findings, not a reviewed plan.

## Where the time goes (plan 5.2, 5.3)

- R = 8,000 draws for every cell (per-key family-wise target 1 - 0.5/K, K = 740).
- Full ladders: in-sample 6 to 20, 30, 39; cross-fitted 4 to 20, 30, 39.
- Two mechanisms (known; estimated at 1.15x) and two size laws, both gated.
- S-l3: three links, each its own fit, over 28 designs and both families (66% of the total).

## Lever 1: sequential replications with per-fit stopping (measured on S-l1)

Looks at 1,000, 2,000 and 4,000 draws; a cell stops once its coverage (against 0.90), bias
equivalence and control paired ratio (against 0.70) verdicts are decided at the look's z; a fit
configuration of a draw key stops once all its cells are decided. Replayed on S-l1's committed
summary (expected verdict at each look, from the final moments):

| z | stop whole key only | stop per fit configuration |
| --- | --- | --- |
| 2.58 | 0.68 of CPU | 0.51 of CPU |
| 3.29 | 0.72 of CPU | 0.56 of CPU |

At cell level 75% of cells decide by 1,000 draws; one boundary cell holds a whole key, so stopping
per fit configuration matters. Rough saving on S-l2 + S-l3: about 2,200 of 5,000 CPU-h.
Open points for the design review: (a) the 3,000-draw under-coverage rule (X6 shortening review,
2026-11-21, rejected a futility look for conflicting with it) must be kept or restated as a minimum
draw count for fails near the floor; (b) alpha spending across looks against the per-key target;
(c) the reported coverage after an early stop is slightly biased, so the published estimate must
say it is a stopped estimate, or continue to 3,000 for published cells; (d) the replay uses the
expected verdict, not simulated paths, so it is optimistic for cells near the bounds.

## Lever 2: per-fit overhead (not yet measured)

Fits are at 160 to 1,560 rows (0.04 to 0.09 s each), so Python and validation overhead may
dominate. Next step was to profile one in-sample and one cross-fitted `LTMLE` fit at 10 clusters
(`few_cluster_floor_ltmle.subject`); a 2x cut there halves both studies with no design change.

## Lever 3: smaller levers (not quantified)

- Coarse ladder first (4, 6, 8, 10, 12, 15, 20, 30, 39), then integers only between the last fail
  and the first pass; largely overlaps lever 1, since clear fails stop at 1,000.
- S-l3: the links cannot share targeting, but the estimated mechanism's treatment and censoring
  fits could be shared across the three links and S-l2's fit (about 13% of an estimated fit).
- Narrowing designs or mechanisms changes the claim; plan review 1 rejected it for S-l3.

## Next step when resumed

Profile the fits (lever 2), simulate lever 1 on per-draw paths from S-l1's audit block or part
(k)'s per-draw rows, then write a plan revision and send it to Opus design review.
