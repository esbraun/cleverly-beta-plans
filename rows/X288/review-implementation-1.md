Merge after fixes

Blockers 0, majors 0, minors 1, nits 0.

X288 rev 1, static implementation review of cleverly-tmle 6a08da3dad9..dbbcf4f142d.

## Verified, no finding

- The seven in tests/studies/default_bands.py:57–59,345–365 run through default_band_properties.py:187–198. The other ten run through canonical_tmle.py:43–49,246–253 with splitting off. canonical_cvtmle.py:137,177,213 disables bands. The method evidence page at lines 32,98–99,120–121 supports the distinction in both inference guides. Ten folds describe the experiment. The row matches stacked splitting.
- estimators/tmle.py:5577–5640 constructs the band first. With ey_obs added at 10,000 draws, matching keys carry eight names into _support.py:6516–6575. The extra name makes only the joint record experimental. At seven in reverse order the set matches and the old option, draw, status and member checks still apply. A missing rr after filtering fails even on a seven-member request. Missing metadata, unmatched counts, duplicate names and a different alpha cannot authorize coverage. Combined reasons survive. Only _support_rows.py:663 sets the restriction. No change to masks, folds, transforms, curves, identification, remainders or refusals.
- The two frame paths share inference/multiplier.py:553–625. Point and standalone band summaries now state the nominal goal and reason. The shared standalone formatter applies to experimental bands from any engine. The fit-level longitudinal, blip and structural callers keep their existing table path. Dose-response uses its own note. Projection and longitudinal support calls lack this row requirement. study.py:4397–4432 already downgrades a recomputed narrower family. No new plot kind, assessment route, matrix exemption or support key.
- Shared edits are necessary and non-gaming. test_band_cell_mapping.py pins both sources, the level, family and floor. test_support_surfaces.py replaces the superseded generic sentence with checks for nominal language, no promise and the actual reason. tests/tiers.py keeps the study-importing fixture on every interpreter, enforced by test_test_tiers.py. No threshold drops or skipped cases. test_binary_band_family.py compares nonzero endpoint changes on identical folds, uses absolute tolerance with zero relative tolerance for shared marginals, and challenges the checks with a shifted vector and deleted member. It isolates each option, the draw boundary and level. No new version-dependent API.
- The only learner construction in the diff reproduces the study fixture. No learner shipping, tracking, endorsement or validation gate. The label follows band computation and changes no study statistic. Neither fix nor invalidation under docs/development/method-benchmarking.md:673–680 applies. No rerun or recorded-before entry.

## Finding

Minor · src/cleverly/inference/multiplier.py:453–458. The public SimultaneousBands.support description lists the inputs to a fit's joint record but omits the returned family and alpha. Two T02.binary fits with identical settings and supported members can now differ solely by the addition of ey_obs. Mention that where a row requires a particular family and confidence level, both must match after exclusions.

## Outstanding verification

No compute in this review. The red witness, targeted tests including mutation controls, sweep and plot gates, saved notebook regeneration and final docs impact with draft body remain with the row thread. No waivers or runtime results were available to certify.

## Resolution

Minor 1 resolved at 109c1d350d5. The support parameter now describes the family after
exclusions and the required confidence level. Only the docstring changed. Targeted Ruff
format and lint passed. No theory or statistical claim changed.
