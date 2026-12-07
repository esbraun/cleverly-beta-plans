# X150-F6 plan review 1 (Opus, medium)

Verdict: criterion right (score_check relabels no ordinary fit; cost 1-8 ms at n = 100k).
- B1: per-draw re-judging in retarget makes median_estimates raise on repeats > 1 and
  contradicts the inheritance claim. Fixed in rev 2: retarget inherits, no per-draw verdict.
- M1: retarget's fluctuation-only criterion differs from the fit's. Fixed: one verdict per fit.
- M2: re-stamping after the band and bootstrap is fragile and misses cv_targeting,
  repeats.projection and bootstrap supports. Fixed: verdict before the band and bootstrap,
  re-stamp through support_for.
- M3: the band doubled every condition sentence (already on F5). Fixed on #1010
  (band_support drops the conditions from its own kind when estimates carry them).
- Minors: fluctuation-failure clause decided; rationale reworded; two-phase outer rows judged;
  advice names max_outer and excludes identity rows; tests and docs added. All in rev 2.
