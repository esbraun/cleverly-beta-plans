# X399 rev 3 — stopped

**B1 remains open. No build or study.** The Google comparison in `runner-brief-tilt.md` is blocked. Rev 2 had already been handed over. Rev 3 records a failed check, with no implementation authorized.

**Rule tested.** Replace the initial fitted risk on each qualifying cut by q after zeros, 1−q after ones, or both endpoints if empty. Apply the arm tilt to the missing part and recompute both means using X424 rev 2’s formula. Keep the largest ratio, slope and endpoint reach before credit, dropping only the invalid ratio candidate when the moved denominator is nonpositive or within the rounding guard.

**Decision.** In `ref_p2` the replacement covered **174/386 restored PAF intervals** (exact 99% interval .3852–.5176), the same as rev 1. Rev 2 covered 386/386 with median length 1.386 versus .428 for rev 3. All 212 misses occurred in empty groups. Draw 5 misses even with the true risk and positive moved denominators. A denominator fallback cannot fix it.

The two-success witness passed. In tilted `extrap` both revisions covered 408/412 restored PAF intervals and 991/1000 overall. The six-law table is in §2a. Zero and negative denominators, adjacent rounding, reversed weights and repeated fits are checked there.

**User effect and owner choice.** Keep today’s withholding and warnings. I recommend considering PAR alone after X424, subject to review. That would restore 387 reference-law PAR intervals with 385 hits while leaving 386 PAF intervals withheld. Returning to rev 2 for tilted PAF would depart from the shared rule and needs an owner decision. No label change.

**Studies.** No historical reruns for a stopped change. The blocked nine-cell design projects 2.466 CPU-hours from 90 smoke fits. No registered keys drawn. X424’s production helper does not exist yet, so the check used an in-memory prototype. Missing canonical replicate files prevented individual historical recounts. External X352 links were unavailable.

**Commands and last results**  
Start `date -u` was Fri Jan  1 20:56:16 UTC 2027. No sites reached this turn.
- `python probes/repro.py` ended with “higher.” Both +2 intervals were withheld.
- `python probes/known.py` ended with PAF .573678, SE .090058, limits .385074 and .751300.
- `python probes/replay.py ref_p2:1000 extrap:1000` ended with extrap PAR mixed 0/5. Extending the reference replay through 2000 and pairing against saved rev 2 ended with shown PAR 1613/1613.
- `python probes/replay.py ratio_p2:1000 ratio_p1:1000 ratio_m1:1000 few:1000` ended with few PAR mixed 260/282. Paired former-rule extrap ended with shown PAF 583/588.
- `python probes/witness.py` ended with repeated PAF limits .305119 and .824522.
- `python probes/count.py` ended with `property-replicates.parquet False`.
- `python probes/study.py smoke` ended with `2.466254333777779`. Synthetic merge ended with extrap_slope PAR restored 800/800, report only.
- `git diff --check` for X399, library status and X424 saved-copy comparison were clean.
End `date -u` was Fri Jan  1 21:06:58 UTC 2027.

