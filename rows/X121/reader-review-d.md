# X121 part (d): reader review record for `dose-response`

## Answer key

- Q1. What share of subscribers due to renew would renew if all got the same discount, for 5% to
  30% off, averaged over nearby discounts (`title`, `plan`).
- Q2. At bandwidth 5 the share rises from 0.403 at 5% off to 0.582 at 20%; the band, which holds
  for all estimates at once, separates them (0.351-0.455 against 0.543-0.621), so the rise is real
  in this sample; the rise in points (about 18; true 15) has no interval of its own; above 20% the
  data cannot say (`title`, `compare-reading`, `interpret`).
- Q3. The engine gives the biggest discounts to the least active subscribers, who renew less anyway
  (`association-reading`).
- Q4. Usage and tenure capture everything the engine read that drives renewal (cannot be checked);
  well-defined treatment and no interference (judgment); overlap (checked in part, on fitted
  models); both models reasonably accurate (outcome model partly checked out of fold; discount
  model not) (`study-reading`, `assessment-reading`, `interpret`).
- Q5. The `frame = ...` load, the true-curve lines (drop), the declaration's doses, bandwidths and
  range, the learners (comments in `data`, `association`, `declare`, `study`, `estimate`).
- Q6. Not the share at one exact discount; not that deeper discounts beyond 20% help; not a
  property of the method from one draw; not that the overlap check proves overlap (`interpret`,
  `assessment-reading`, `overlap-lesson`).
- Q7. The overlap check and effective counts read the fitted discount model; where the engine
  rarely gives some subscribers a small discount, the few such rows carry huge weights a 4,000-row
  sample seldom holds, so standard errors are too small; treat intervals at that end with care or
  randomize part of the discounts (`overlap-lesson`, `estimate-reading`).

## Claim ledger (page at main `e671bb7c` -> branch)

| cell | claim | fate |
| --- | --- | --- |
| title | estimates 0.433/0.536/0.566 vs truth; band separates 5% from 20% | kept, new numbers on the redrawn engine; band endpoints added |
| title | 30% and wide-window 25% estimates flagged | dropped: no pair is below the floor on the redrawn draw; the floor rule stays in `support-reading` |
| data-reading | true curve rises steeply then flattens | kept (truth unchanged; 30% now 0.575 from a 10^6-row population) |
| association-reading | raw share falls with the discount | simplified: the 30-40% band renews least (0.995 of redrawn draws, `cause-summary.log`) |
| declare | `nodes_per_piece=8`, "default 4" | dropped: no longer true (default is 8) |
| study-reading | conditions and their checkability | kept; protocol sentence added |
| estimate-reading | every interval and band covers | corrected: every band; every interval but the two at 20%, near-miss read as sampling variation (0.950/0.940 sweep) |
| estimate-reading | 30% intervals useless | dropped: not true on the redrawn draw |
| plot-reading | multiplier and series shape | kept, new numbers |
| compare-reading | band separation at both bandwidths; read after choosing a bandwidth | kept |
| compare-reading | wider window wider at 25% because of fewer effective rows | dropped: not true on the redrawn engine (wide narrower on 99.5% of draws) |
| support-reading | weights, Kish, floor, status, labels, quadrature move | kept; floor stated as a rule |
| support-reading | 3 flagged pairs | dropped with the redraw; tail flag frequency (about one in four draws) stated |
| refute | refutation does not run | moved to one sentence in `interpret` |
| interpret | 13-point rise, band supports it, randomize deeper discounts, F39, one draw | kept with new numbers; no interval for the difference (X95 (d)) added |
| method-evidence | fast tests, registered study, npcausal 3/6 | npcausal tally dropped from the notebook (copied verdicts go stale); linked |
| weights | boundary weights at 15, 30, 32 | kept; dose 5 added |
| (new) assessment-reading | validate() lines, outcome-model AUC and slope | new |
| (new) overlap-lesson | old engine under-coverage and its cause | new, every decimal from committed probe logs |
