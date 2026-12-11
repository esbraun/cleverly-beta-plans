# X168 findings review 1 (2026-12-06)

A fresh subagent on the review model reran each repro, tried to refute each finding, deduped against
the findings folder, the codex triage and the 2026-12-03 scaling review, and read coverage.md.

| item | verdict | remediation |
| --- | --- | --- |
| positivity violation silent and `supported` | duplicate of X163-F4 (same root, `estimator.py:10046-10060`) | "also seen in X168" line on X163-F4, with two review points: the documented overlap plot does show the violation, and sklearn's L2 logistic floors the fitted probability at 0.0119, above the fixed 0.01 bound, so a bound-share check alone would miss the repro |
| string covariate raw `ValueError` | duplicate of X163-F1 (same cast, `frames.py:183` via `data.py:1786`) | also-seen line on X163-F1 |
| X168-F1 H13 refusal names `algorithm=` | confirmed, minor; scope wider: the point study route does the same | finding corrected (`algorithm=` is a `Targeting` field) and widened |
| X168-F2 dataset `dose=` unvalidated | confirmed, minor, owner X183 | none |
| drift correction has no correctness check | coverage major | coverage row now "partial", naming what is pinned elsewhere and what a witness would need (a declared study) |
| categorical of numeric strings marked pass | coverage major | now X163-F1 (also seen) |
| contrast loses its interval beside an arm with no event | new minor (docs) | filed X168-F3 |
| 1% treated warnings, reference swap, late entry, cross-fit row order, plots and matplotlib state, C5 under-claims | coverage minors | p20 run; coverage rows added |

Remediation complete; no blocker or major remains open in this row's own findings. The row's majors
are X163-F4 and X163-F1, owned by the X163 thread.

## Re-review (narrow, same day)

Clean of blockers and majors. Minors remediated: the drift row now carries plan verdicts (pass for the
witness, rerun; n/a with the registered study as owner for repeated sampling, worded to what that study
covers); X168-F3 rewritten as a nit, since the technical reference and roadmap F41 already state the
contrast's status and only the user-guide row omits it; the X163-F1 also-seen line now names the
numeric-string categorical case.

## Review 2 (X168-F5, X168-F6), 2026-12-07

A fresh reviewer (Opus, medium) checked every number against the harness records, the guard
source at 7fec4e78, the docs and the profiles. F5: confirmed major, not blocker. F6: confirmed
major, no duplicate. Corrections applied: F5 states the largest warm fit (not the median), 11 to
15 designs over the three 100k x 100 cells, the C7 source of the pooled chokepoint, exactly n x T
rows with three stacks held at once, the node-wise wall times, and the per-fit call count. F6
compares the peak above the plan-stage baseline (not process RSS) with the prediction, quotes
section 1's guard wording and the user guide's "arrays the fit itself holds", cites `fit_counts`,
labels extrapolations, and names the section 6 owner rule (module owner X163). The reviewer noted
the 20-interval refusals are outside the guard's calibrated range; an 8-interval pooled cell inside
it was added as the witness (2.62 times the prediction).

## Review of X168-F7 (date 2026-12-07)

Reviewer checked the finding against the seven `ladder-dr` records and `drtmle-R0`, the harness
`table` and `exponent` output, `drift.py` at bcaa3232 (`git diff 7fec4e78 bcaa3232 --
drift.py` is empty, as claimed), the guard and docs, and a rerun of p22 with `fit_coefficients`
wrapped as well (30k, 105 s, traced peak 483 MB, 19.9 designs: reproduces).

**(1) Numbers.** Every table cell matches `harness table`. Peak above data: 0.19, 0.50, 1.65, 4.73 GB
over the n ladder; `harness exponent --measure peak_above_data` gives n slope 0.946 (local 0.89,
0.98, 0.95) and p slope 0.060. Extrapolation from 300k: 4.73 x 10/3 = 15.8 GB linear, 14.7 GB at
the fitted slope, so "about 15 GB" holds. Overhead slopes 0.99 (n) and 0.31 (p) match. The 818 s
line is half of hazard one step's R1 learner time (1,635 s, `scale/R1-results.md`), a proxy: no
DRTMLE R1 cell ran, though the learner fits (400) are the same. Wording errors: the header says
"warm medians of 3", but `ladders.table` reports the largest warm fit for both peak columns
(the F5 review made the same correction). The R0 sentence compares 2.0 GB RSS with the 3 GB line,
which is a line on peak *above the input*: R0 is 1.65 GB above data (`drtmle-R0`, an independent
R0 cell, agrees: 1.65 GB, 20.4 designs, 308 s overhead; cite it).

**(2) Severity.** Major is right: 19.5 to 24 designs (8-copy rule) and the 15 GB 1M extrapolation
both cross. Not blocker at R0 (1.65 GB above data, no OOM). R1 was not run; the drift arrays do not
depend on the learner, so a >12 GB R1 is implausible at 100k, but the finding should say R1 was
not run. "On a 16 GB machine such a fit runs out of memory" is an extrapolation and must say
"would".

**(3) Root cause.** The drift loop is the largest phase (live + peak: 190 + 287 = 477 MB, against
259 for the mechanism and 251 for `fit_hazards`). But "about 14 MB per interval" mischaracterises
the growth: the target_drift peaks 55/106/185/287 MB at tau 5/10/15/20 have second differences
28 and 23 MB, i.e. quadratic in tau, with coefficient about 0.51 MB per tau^2. The arrays are
named by `fit_coefficients` (`drift.py:486`): `r` and `l_terms` are each a list of `tau` arrays of
shape (n, tau), 2 n tau^2 float64 = 0.48 MB per tau^2 at 30k (192 MB at tau 20), plus `a` and `c`.
The rerun shows `fit_coefficients` retains 212 MB at tau 20 (live at end minus start), i.e. the
42 arrays of `_Coefficients`, held for the whole targeting loop by `target_drift`; the rest is
`_Reductions` (`c_g`, `c_h`, `pi`, survival; 4 arrays of n x (tau+1)), the state copies, the
covariates (`h_r`, `h_l`, `z`, `pi`, `raw`, survival in `clever_covariates`) and the
`corrected_curve` temporaries. Both lists are triangular: `r[k]` is nonzero only in columns t > k
and `l_terms[t-1]` only in columns k < t, so half of the 192 MB is zeros. "About 60 arrays" is
right only at tau = 20; the finding must say the drift working set grows with tau^2, so the
ladder's fixed 20 intervals understate panels with more intervals (40 intervals: about 4x this
part).

Retention across horizons: the "132 -> 222 MB" does not measure growth across calls. 132 is the
first `paper_view`'s start and 222 the last `target_drift`'s end. The live bytes at the start of
the 8 `target_drift` calls are 167, 182, 186, 190, 199, 188, 192, 196 MB: flat within about 30 MB,
not cumulative. What is held is the previous call's `DriftFit` (the `fit` local in `run_drift`
stays bound while the next `target_drift` runs: state `g_r`, `h`, covariates `h_r`, `h_l`, `z`,
about 5 n x tau arrays) plus per-arm `view`, `base` and `initial_survival`, and a 30k n-vector
influence curve per stored `RegimenFit` (`unbounded`/`bounded` are shared across fits). This
adds about 6 MB to the overall peak; replace the bullet with that, or drop it.

**(4) Distinct from F5.** Keep separate. The excess is in `drift.py`'s own coefficient arrays,
a different code path and owner from F5's hazard nuisances and history rebuilds. It is major on
its own: the drift phase's peak above its start is 287 MB = 11.8 designs at 30k, over 8 copies even
if F5 were fixed, and that part alone extrapolates to about 9.6 GB at 1M (287 MB x 33), over 8 GB.
Add this sentence; it is the case for a separate entry.

**(5) Guard claims.** Correct. `_retention_guard = False` at `:1644` ("memory is its own (X106 J3)"),
`max_memory_bytes` refused at `:1715` with `memory_budget_refusal("SurvivalDRTMLE")`;
`longitudinal-tmle.md#memory` lists `SurvivalDRTMLE` as not covered and the user guide's
"Set a memory limit" says every other fit refuses the keyword. "Documented gap, not a broken
promise" is right.

**(6) Disposition.** Sensible, with sharper fixes: store `r` and `l_terms` triangularly (or as one
packed (n, tau(tau+1)/2) block each), which halves the dominant term with identical arithmetic;
release `fit` before the next `target_drift` call; and since the working set is closed-form
(about 2 n tau^2 + c n tau floats), a guard term needs no calibration ladder. Byte identity should
be checked the way `tests/unit/test_drift_retention.py` (X106 J3a) already does, against a verbatim
copy of the replaced code with a mutation control, not only the exact-law identity tests.

**Verdict: approve with changes.**

1. Say the peak columns are the largest warm fit, not medians.
2. Compare R0 as 1.65 GB above data (not 2.0 GB RSS) with the 3 GB line; cite `drtmle-R0`; note R1 was not run.
3. Replace "about 14 MB per interval" with growth in tau^2, naming `fit_coefficients`'s `r` and `l_terms` (2 n tau^2 floats, 192 MB of the 287 MB at 30k) and noting more intervals scale it quadratically.
4. Replace the 132 -> 222 MB bullet: live at call start is 167 to 196 MB, flat; only the previous `DriftFit` is held over.
5. Add that the drift phase alone is 11.8 designs and about 9.6 GB at 1M, so it is major independent of F5.
6. "would run out of memory" (extrapolation); label the 818 s line as a proxy from hazard one step's R1.
7. Disposition: triangular storage, release the previous `fit`, closed-form guard term, byte identity as in `test_drift_retention.py`.
