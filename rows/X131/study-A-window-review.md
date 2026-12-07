# Design review: X131 Part A on the fit window (bec76ed1..f437db05)

Reviewer scope: statistical design of `survival-calibration-continuous` after Fix-21. Read-only;
targeted checks only (22 design tests selected by `-k "knots or target_time or shares or switch or
true_curves or p0_confirms"` pass; 30 oracle keys recomputed, see F-6).

## Summary

| id | severity | finding |
| --- | --- | --- |
| B-1 | blocker | D1 (NPH at 0.7, median lambda 20.7) is under-powered once the large-sample lambda is mapped to fitted power the way the registered run mapped it. Estimated pass probability is about 0.75. P0's power confirmation, the declared safeguard, still reads the old laws and so passes on data from laws that no longer exist. |
| B-2 | blocker | The study docstring's "Rerun declaration" (2026-12-03) says nothing in the design moves, every key reproduces, and this is the only rerun. The change moves laws, sizes and target times without a new declaration. |
| S-1 | should-fix | Stale "median" knot text and old sizes in `tests/studies/evidence/descriptions.py` (D1, D3) and in the docs page's hand-written laws row and noncentrality sentence. |
| S-2 | should-fix | Part B (`claude/x131b-on21`) and Part C (`claude/x131c-on21`) carry the old laws module (`event_median`, SWITCH 0.9/1.6/1.3/1.3) plus their own edits to it. Part B inherits Part A's TARGET_TIME and SWITCH, so its NPH/CW readings change meaning on rebase. |
| N-1 | note | The knot rule is sound. Nothing better is clearly warranted. |
| N-2 | note | lambda(h) is very steep (about h^5 to h^6), so a 0.1 step overshoots by up to about 1.75x. That explains CW 30.2, CWc 32.8 and NPHc 26.2. |
| N-3 | note | The CW/CWc overshoot does not threaten the D3/D6 survival-run size readings. |
| N-4 | note | `last` is consistent between the oracle, fit and switch paths and the shipped reading. For continuous data it is a no-op. |
| N-5 | note | Size cells: O1-O3 reproduce the registered records exactly, which makes them a free witness. F1-F3, M1 and the primary move with the engine and should be declared as moving. |
| N-6 | note | Cosmetic: two reflowed docstring lines exceed 100 columns. |

## (a) Knot rule

The rule is well posed and non-circular. Each knot is computed on the proportional base law (C or
Cc), whose t80 does not depend on the switch. It is cached per `competing`, and `shares(base)`
adds no knots for a base law, so there is no recursion. Measured on each switch law's own window
(its own t80 = TARGET_TIME), the knot sits at 0.46 to 0.50 of the window and splits that law's own
broken-run occurrences 0.513 (NPH), 0.558 (NPHc), 0.510 (CW) and 0.512 (CWc). Both sides of every
switch are inside the window with roughly equal information, which is what a windowed Cox fit
needs in order to be averaged across the switch. The design test's `knot < 0.6 * TARGET_TIME`
holds with margin.

Is a better knot warranted? Not clearly. The search data show lambda growing roughly as h^5 to h^6
(NPHc: 2.0, 4.8, 8.7, 16.0, 26.2 for h = 0.7 to 1.1). That is consistent with the marginal PIT
being blind at first order to a switch linear in a roughly symmetric covariate: the high-L1 and
low-L1 miscalibrations cancel in the pooled PIT. The knot location changes only the higher-order
term, and the size search absorbs it. An optimised knot (a sweep maximising lambda at fixed h)
would lower the needed h. It would not change what the cells test, so it is not worth a redesign.

Remedy: none required. Optionally, say in the laws docstring that the split measured on each
switch law's own window is 0.51 to 0.56.

## (b) Can each D cell show its failure? Pass probabilities

Gate arithmetic: a Wilson lower limit of at least 0.75 at R = 1000 needs at least 777 rejections,
so the true power must be about 0.79 or more (true power 0.77 passes with probability 0.31, 0.78
with 0.61, 0.79 with 0.85, 0.80 with 0.97, 0.81 with 0.996).

Nominal (noncentral chi-square, alpha 0.05), at the median lambda:

| cell | lambda | df 9 power | df 7 power | nominal pass probability |
| --- | --- | --- | --- | --- |
| D1 NPH | 20.7 | 0.914 | 0.937 | about 1.00 |
| D4 NPHc | 26.2 | 0.970 | 0.980 | about 1.00 |
| D3 CW | 30.2 | 0.987 | 0.992 | about 1.00 |
| D6 CWc | 32.8 | 0.993 | 0.996 | about 1.00 |

The pass cliff is at lambda of about 15 (df 9) or about 14 (df 7).

The large-sample lambda overstates fitted power, and the registered run measures by how much.
Under the old design every law had a limit lambda of about 23.5 to 24.2. The fits read D1 0.884,
D4 0.941, D3 0.970 and D6 0.934, and P0 read NPH 0.87 and CW 0.96. The F cells read size 0.007 to
0.015 against O cells at about 0.05: the cross-fitted fit is conservative and deflates the
statistic. Converting each old realised power to an effective lambda gives these deflation
ratios: NPH 0.73, NPHc 0.93, CW 1.04, CWc 0.85. The realised df was about 7 for the broken runs.

Applied to the new lambdas:

- D1 NPH: effective lambda about 15.2 (median) or 14.4 (mean of pairs, 19.55), so realised power
  is about 0.80 to 0.83. That sits right on the cliff. The four pairs (15.0, 20.0, 21.5, 21.7)
  spread far more than the old NPH pairs (23.2 to 24.1). The 4-pair median has a standard error of
  about 1.6 to 2. Integrating over lambda ~ N(20, 1.8) and the old D1's binomial error gives a D1
  pass probability of about 0.75 (df 7: 0.76, df 9: 0.75). Without deflation it would be 0.99+.
- D4 NPHc: about 0.96. D3 CW: about 0.99. D6 CWc: about 0.99. Each passes with probability about
  1.

Caveat: the deflation ratios come from unwindowed fits on the old laws and may not transfer
exactly. But NPH was already the weakest cell and the one most deflated, and it now has the
smallest lambda. In the old run, lambda 23.8 gave 0.884, already below the plan's "lambda >= 20
means power >= 0.90".

The declared safeguard is `test_p0_confirms_the_switch_strengths_and_the_budget`. It requires P0's
200 confirmation fits to read 0.85 or more on NPH and CW. It still reads
`survival_calibration_continuous_p0.json` as committed at 53b8d11f: old knots, old sizes (NPH 0.9,
CW 1.3) and the unwindowed engine. It passes, but it confirms laws that no longer exist. NPHc and
CWc were never confirmed.

**B-1 (blocker).** Remedy:

1. Rerun P0's fit-NPH and fit-CW confirmation groups on the pilot stream at the new laws and
   engine, and add fit-NPHc and fit-CWc. Use 200 fits each at minimum; 400 for NPH is better,
   because the standard error is about 0.02 near 0.82. Recommit the P0 summary so the test reads
   current laws.
2. Pre-declare the consequence before looking: if a law's confirmation reads below 0.85, step its
   size up by 0.1 (the search's own step) and reconfirm. Alternatively, raise NPH to 0.8 now. With
   lambda proportional to h^4 to h^6, that is lambda of about 35 to 45, a realised power of about
   0.97 or more, and it costs nothing in interpretation.
3. Optionally raise PAIRS from 4 to 8 or more for the final size, or record the pair mean, so the
   NPH lambda is not set by two central pairs.

## (c) CW 30.2 and CWc 32.8 against the D3/D6 size readings

There is no material risk. The size reading in D3/D6 is the survival run. The event hazard is
correctly specified Cox and censoring stays conditionally independent under CW, so the survival
PIT is valid whatever b is. The record's survival curves come from the walk's initial hazards, so
a wrong censoring model does not leak into them through targeting.

The limit search confirms it. The survival-run lambda at CW 1.1 is 0.4 to 0.5 and at CWc 1.2 is 0.5
to 0.7. That is the limit-fit noise floor (about df * N / LIMIT_N = 0.6), not a signal.

The new sizes (1.1, 1.2) are also smaller than the old 1.3, under which D3 and D6 survival read
0.020 and 0.006. A Wilson lower limit above 0.075 needs at least 91 of 1000 rejections. Given the
fitted test's conservatism (F cells at about 0.01), that is out of reach.

The overshoot only makes D3 and D6 easy, power about 0.99. That is acceptable: CW is at its stated
size (1.1 is STATED_SWITCH), and the search is declared one-directional.

**N-2/N-3.** Remedy: none for the size readings. In the docs, report the realised lambda per law
rather than implying about 0.90 power everywhere. If finer sizing is ever wanted, use STEP = 0.05,
because each 0.1 step multiplies lambda by 1.5 to 1.75.

## (d) `last` consistency

- Shipped reading (`diagnostics._reading`): `last = _last(result)` = max(horizons, restricted
  horizons) = t80. The fit path passes the same `_last(result)`, so it is identical.
- The engine's `grid_end` is the largest observed time at or before t80, as is the oracle's
  `grid_end` (`oracle_arrays`). For continuous data no observed time equals the 6-decimal
  TARGET_TIME, so `grid_end < last` almost surely. In that case `at_cut = through` and `coarse`
  adds no rows to `past`, because every row at or past `last` is already past `grid_end`. In both
  the fit and oracle paths `last` changes nothing. The fit's `through` past `u_M` is
  `Ŝc(u_M) = Ŝc(t80-)`, since the windowed Cox censoring fit has no jump in `(u_M, t80)`. The
  oracle's true G is continuous. So the two agree with the shipped semantics.
- Switch search: `grid_end = cut = last = t80` exactly, so `at_cut = before` = the limit curve at
  t80, which equals G(t80-) because the windowed limit censoring fit has no event at or after t80.
  This is consistent. The search uses exact `laws.t80(spec)` while the study uses the 6-decimal
  TARGET_TIME. The difference is immaterial.
- Verified: 30 oracle keys (O1-O3, every 300th replicate) recomputed at f437db05 reproduce the
  registered records' statistics, df and grid_end exactly.

**N-4.** Remedy: none. Optionally, say in the study docstring that `last` binds only on ties at
the target time. Importing the private `survival_diagnostics._last` into a study is acceptable, but
`TARGET_TIME[law]` would be equivalent and would not couple the study to a private name.

## (e) Stale text and values

- **B-2 (blocker).** `tests/studies/survival_calibration_continuous.py`, the "Rerun declaration
  (2026-12-03)" paragraph. It says "Nothing in the design moves: cells, laws, switch sizes, seeds
  ...", "every key other than D4's 36 lost fits must reproduce the void run's per-fit record
  exactly", and "This is the only rerun". All of this is now false. Laws, knots, sizes and four
  target times moved, and F, D, M1 and the primary records will change.
  Remedy: add a dated declaration (for example, "Window redesign, Fix-21"). It should state:
  - the cause: an engine fix, not a seen verdict;
  - what moved: knots, sizes, TARGET_TIME, EVENT_SHARE and CENSORED_SHARE of the four switch laws;
  - that the search rule and target are unchanged;
  - what must reproduce exactly (O1-O3 per-fit records, see N-5);
  - what is expected to move (F1-F3, D1-D6, M1, the primary);
  - the P0 re-confirmation result (B-1).

  Then retire or rescope the "only rerun" sentence. Also check the line that says no switch size
  moves after a verdict is seen. The sizes moved after the registered verdicts, so the declaration
  must say why that does not violate it: the laws changed, so the old verdicts do not describe
  these laws.
- **S-1.** `tests/studies/evidence/descriptions.py` lines 16779 and 16782 still say "changes sign
  at the event time's median" and "at the censoring time's median". The docs page
  `docs/technical-reference/method-evidence/survival-calibration-continuous.md` line 27 still says
  NPH 0.2 ± 0.9 "before the median event time of C", CW ±1.3 "before the median censoring time of
  C", and "NPHc switch at 1.6". Lines 38-42 say the sizes give power "at least 0.90", which the old
  run already contradicted for NPH.
  Remedy: describe the window-median knots (0.533/0.447 events, 0.546/0.440 censorings) and the
  sizes 0.7/1.1/1.1/1.2. Run `python -m tests.docs_impact --worktree`. The generated tables and
  `manifest.json` refresh with the run.
- Clean: the laws module, the switch module and the design test no longer mention the old medians
  or old values, and no remaining code calls `event_median` or `censoring_median` on this branch.
- **N-6.** Two reflowed docstring lines run past 100 columns: `survival_calibration_continuous.py`
  line 16 (155 columns) and `survival_calibration_continuous_switch.py` line 10 (145 columns). E501
  is ignored under tests, so this is cosmetic. Rewrap them.

## (f) Size cells under the window change

- **O1-O3**: the laws C, Cc and Ch and their TARGET_TIME are unchanged, and `last` is a no-op (see
  (d)). The oracle records are bit-identical to the registered run, checked on 30 keys. Declare
  that every O-cell per-fit record must reproduce exactly: a free regression witness for the
  `_pit` changes.
- **F1-F3, M1, primary**: the engine now fits the hazards and censoring on the window, so these
  fits change. There is no validity concern. A main-terms Cox partial likelihood on
  administratively truncated follow-up is still correct, and the PIT reads `Ŝc(u_M) = Ŝc(t80-)`
  past the cut, which is the right coarsening. There is also no gate risk: F read 0.007 to 0.015
  against a 0.075 ceiling, and M1 read 1.0.
  Remedy: declare them as expected to move (part of B-2). Keep F3's gated role, which rested on
  O3/P0 oracle evidence that the change does not touch.
- P0's `fit-C/Cc/Ch` merge shares and seconds also predate the window. They only feed the budget
  and merge-exercise tests. Refresh them alongside B-1 if P0 reruns, otherwise note them as
  pre-window.

## Laws reused elsewhere (Part B, Part C)

- `claude/x131b-on21` and `claude/x131c-on21` both contain bec76ed1 but not f437db05. They carry
  the old `event_median()`/`censoring_median()` and SWITCH, plus their own edits to the same
  module: `interaction_law`, `gamma`, censoring interaction, and the changed lines next to the
  `event_median()` call sites in `cumulative_hazards` and `draw`. Expect textual conflicts on
  rebase.
- Part B's `survival_calibration_local.py` imports Part A's TARGET_TIME for NPH and CW and
  `laws.SWITCH` for its D6 (NPH) and D7 (CW) cells. After rebase those cells silently read the new
  laws: smaller sizes, earlier knots, new target times. They are ungated readings, so no gate
  breaks. But any Part B declaration, P0 output or committed artifact recorded against the old
  NPH/CW is stale, and the readings now measure a different alternative.
  Remedy (S-2): rebase Part B/C onto f437db05, resolve the laws module by keeping the knot
  functions and the `law.interaction` edits. Recompute any Part B design-test values that read
  NPH/CW (target times, shares) and rerun any Part B pilot that read NPH/CW. In Part B's
  declaration, state that D6/D7 use Part A's window-median knots and sizes.
- `shares()` now adds knots only for `nph`/`cw` laws. That stays correct for Part B's `int`-kind
  censoring laws (CINT, CINTc).

## Remediation (2026-12-07, cleverly-tmle `claude/x131a-window`)

| finding | action |
| --- | --- |
| B-1 D1 under-powered; P0 confirmation stale | P0 gained a `switch` part (`win-NPH`, `win-NPHc`, `win-CW`, `win-CWc`, 400 windowed fits each on the pilot stream) and a declared switch rule (broken-run rate at m = 10 at least 0.85, else step up 0.1 and rerun that law). Round 1: NPH 0.7 read 0.7725, NPHc 1.1 read 0.8125, CW 1.1 0.8675, CWc 1.2 0.8725. Round 2: NPH 0.8 and NPHc 1.2 read 0.9425 each. Committed as `survival_calibration_continuous_p0_switch.json` (round 1 under `earlier_rounds`); the design test checks it and that each step above the search's size was forced by the rule. |
| B-2 rerun declaration contradicts the change | "Second rerun declaration (2026-12-07)" in the driver docstring and `regenerate.py`: what moved and why, O1-O3 must reproduce, fitted cells and the primary expected to move, run declared in full. `DECLARATION_PENDING` was set until the switch part confirmed the sizes, then cleared. |
| S-1 stale knot text | `descriptions.py` D1/D3 and the method-evidence page's wrong-laws row and power sentence updated (the rest of the page regenerates at registration). |
| S-2 Parts B and C carry the old laws | Part B merged Part A's branch (`claude/x131b-on21`); it merges again before its P0 re-check. Part C has its own laws module and does not use these laws. |
| (f) size cells | declared as above. |
| cosmetic long lines | left; ruff passes. |

Smoke at 8e4cda89 (`--replicates 3`, 2 jobs) ran every cell to the end; the primary's gate is red at 3 replicates, as expected of a smoke.
