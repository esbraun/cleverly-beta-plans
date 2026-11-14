# X106 part F design review (comparison plan rev 1)

**Verdict: amend then implement.** Per component: F1a REVISE, F1b REVISE, F1c READY, F2 READY,
F3 READY, F4a READY, F4b READY (not pursued; rule accepted), F4c READY, F4d READY, F4e READY,
F4f REVISE. The cross-cutting findings X1 and X2 must be amended before acceptance runs. They do
not block E-component code.

Counts: 2 blockers, 5 majors, 7 minors, 3 nits.

Stage: design review (plan before implementation), Opus medium. Reviewed against
`rows/X106/F/comparison-plan.md` rev 1, `rows/X106/plan.md` rev 3 sections 2, 3.6 and 3.13, and
the review procedure. Code was read at cleverly-tmle `ace81996`. All checks ran on a read-only
extract (`git archive ace81996 src tests` into scratch) with `cleverly.__file__` asserted under that
extract, because the main checkout changed during the review (see "Process note").

## Process note

During this review the main checkout `/home/user/cleverly-tmle` gained uncommitted edits to
`plotting/_diagnostics.py`, `plotting/_overlap.py`, `plotting/_weights.py` and
`sensitivity/positivity.py` (`git diff --stat`: 4 files, +70 -33; `_concentration` now returns 4
values). So implementation started before this verdict, in the checkout the venv's editable
install points at, not in the worktrees that section 0 names. That is not a plan finding. Still,
the implementation must apply the amendments below, and acceptance must run from the declared
worktrees.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `_diagnostics.py:1777-1784` draws `count + 1` vertices (F1a) | true in substance. Those lines compute `fraction`, `share`, `top`; the `axis.plot` call is at 1789-1796 (nit N1) |
| `influence_row(...)` at `:1834-1837` is read only for `.kish` (F1c) | true |
| `influence_row` returns `kish_count(values)` with `values = cluster_sums(curve, cluster)` (`sparse.py:313, 333`); `_concentration` builds the same `values` (`_diagnostics.py`, `cluster_sums(curve, None if cluster is None else np.asarray(cluster))`) | true; same call on the same array, so it is bitwise. The zero-spread branch gives `inf` in both, since `kish_count` returns `inf` when the fourth-power sum is 0 |
| F1c threshold 1.25 is reachable at 100k and 1m | supported: in-process median-of-7 ratio 1.93 at 100k, 2.70 at 1m (command C1) |
| L1 arc length `s = fraction + share` rises from 0 to 2; the dropped-vertex bound is `2/(max_points-4)` (F1a) | the bound is correct. The vertical form needs the curve's concavity (squares sorted descending), which the plan does not state (N2). The endpoint "2" is not exact in floating point: blocker B1 |
| `_curves.py:2368`, `_rug` at `:2622-2645`, stride at `:2633-2634` (F2) | true |
| `_zipper.py:212-224` draws one segment per replication (F3) | true |
| calibration and learners share one cached report (F4a): `_diagnostics.py:234, 956, 995` → `diagnostics.nuisance_models()` → `_cached(...)` (`assessment.py:3277-3299`, `_assessment_cache.py:119-130`); curve facade delegates (`_curve_assessment.py:359-367`) | true. Deviation (2) is accepted |
| calibration plot reads the slope (F4b) | true (`_diagnostics.py:159, 271-309`) |
| `_overlap.py:348` calls `positivity_report` only for its refusals and discards it; `:387-393` repeats `_mirror`'s histograms (F4c) | true. Both divide by the same `weights.sum()`, so reusing the counts is bitwise |
| `_binary_/_multi_arm_positivity_report` and their helpers raise nothing themselves (F4c risk) | true by source (no `raise` in `positivity.py` lines 760-1100). Also true empirically: overlap's outcome was identical with the full report and with only the refusal block on all 25 matrix families and all 114 capability-sweep kinds (command C2) |
| F4c threshold 1.5 reachable at 100k | supported: ratio 2.08 at 100k from removing the report alone (C1) |
| `_shown_covariates` is O(P²A) (`_weights.py:591-624, 599-610`) (F4e) | true; also `len(set(kept))` per loop iteration (minor m7) |
| over-time soft cap `_balance_time.py:220` (F4f) | true; selection is per panel (`:211-222`) |
| `_forest.py:157` builds `summary()` for the Question (F4d) | true |
| no registered study calls a plot or `_shown_covariates`; `positivity.py` appears only as an ungated Python module hash (Studies) | true (`grep -rln plotting tests/studies` empty; 31 manifests list `positivity.py` as a module hash) |
| exported SVG/PDF bytes are deterministic, so "run twice, identical bytes" is a check (section 0) | false at default rcParams: major X1 |

## Deviations from plan.md 3.6

1. **F2 drops `random_state=`.** Accepted. Evenly spaced order statistics are deterministic,
   invariant to row order, and stratified by panel. They show the panel's distribution at a
   resolution of 1/(m-1) in rank. That meets the procedure's "selection rule/seed" disclosure
   without a seed, and the assessment's concern about row-order aliasing.
2. **F4a is met at baseline.** Accepted; verified above. The witness is the right deliverable.
3. **F4b is not pursued.** Accepted. A plot-only path would duplicate the slope and table work
   for the common plot-then-`summary()` sequence. The AUC share belongs to A3a. The post-A rule
   (at least 0.5 s and at least a third of the call) is a sensible trigger; see m4 for how the
   share is measured.
4. **F4c, which the assessment did not name.** Accepted as E, in scope as "shared preparation". It is
   the largest removable cost in `overlap`.

## Findings

### Blockers

**B1 (F1a): the stated vertex selector indexes past the end on about a third of inputs.**
`share[-1] = cumsum(squares)[-1] / squares.sum()` comes from a sequential sum over a pairwise sum, so
`s[-1]` can fall below 2. Then `searchsorted(s, 2, side="left")` returns `count + 1`, and
`fraction[idx]` raises `IndexError`.
Evidence (C3): over Student-t(5) curves, n in {50, 1,000, 100,000, 1,000,000} × 5 seeds,
`tried 20; s[-1] < 2: 6; out-of-range index: 6`.
Remediation: clip the indices (`np.minimum(idx, count)`), or target `linspace(0, s[-1], ...)`.
State it in the plan and add a witness on a curve with `s[-1] < 2`. With the clip, the bound holds:
the worst `gap / (2/(max_points-4))` was 0.24 over 17 cells (n up to 1m, the 90%-dominant curve, a
flat curve; `max_points` in {16, 17, 100, 2,000}), and the kept count was never above `max_points`
(C4).

**B2 (F4f): the display contract forces a false note on paged figures.** Section 0 requires the notes
to be "equal except for the one added display-limit note". `balance` already writes
"`{hidden}` covariates are not drawn. Every covariate above the threshold after weighting is drawn,
then those with the largest difference before or after." (`_weights.py:915-918`). The over-time
note at `_balance_time.py:341-344` says the same. On page 2, or on page 1 when more than
`max_covariates` are flagged, that sentence is false. Either the contract test fails, or it passes
only by keeping the false sentence.
Remediation: with `page` set, replace the soft-cap note with the page note and say so in the
contract. The F4f contract compares every other note. W-F4f also asserts that the soft-cap
sentence is absent when `page` is set.

### Majors

**M1 (F1a): the top-point mutation control may be unable to fail.** W-F1-mut gives no `max_points`.
On the plan's 90% fixture (n = 1,000, `top` = 10), the grid alone already contains `top` at
`max_points` = 100 and 1,000, and nothing is reduced at 2,000. Only at 16 or 500 does omitting
`top` remove it (C5).
Remediation: fix `max_points` for W-F1-gap, W-F1-exact and W-F1-mut (for example 16). Add an
assertion in the test that the unjoined grid misses `top`, so the control cannot pass vacuously.
W-F1-gap at n = 50 with `max_points` ≥ 51 reduces nothing; give it a reducing value.

**M2 (F1b): the decision rule can change the default figure and has no measurable criterion.**
The rule adopts rasterizing "as the line's setting when `max_points` reduces nothing", which
includes the default `None`. That changes the default call's exported SVG and PDF, against plan.md
2.1 D ("the default (`None`) draws what it draws today") and the plan's own W-F1-default promise.
"The zoomed raster is no worse than the F1a polyline bound at 100 dpi" names no metric.
Remediation: make F1b report-only, or adopt rasterizing only behind an explicit opt-in. If a
criterion stays, define it, for example the largest vertical deviation in axis units of the
rasterized line's pixel centres from the exact curve.

**M3 (F4f): pagination of the over-time route is undefined.** The over-time route ranks and cuts
each panel (exposure, contrast) separately, and panels can hold different covariate counts
(`_balance_time.py:211-222`). The plan does not say how many pages there are (the largest panel's
count, or per panel), what a page past one panel's end draws, what the error names, or how
W-F4f-cover ("every covariate once") is read across panels.
Remediation: define the over-time page across panels (for example: page count = the largest
panel's; a panel past its end draws empty with a note). Otherwise, refuse `page=` on the over-time
route with a reason and a roadmap id, and update the option table.

**X1 (section 0, D claims): exported SVG and PDF bytes are not deterministic.** Matplotlib writes a
creation date into both formats and random ids into SVG. The run-twice determinism check therefore
fails, and the byte comparisons between arms compare noise.
Evidence (C6): two saves of one figure, `default rc: {'svg': False, 'pdf': False}`. With
`SOURCE_DATE_EPOCH=0`: `{'svg': False, 'pdf': True}`. Two processes gave SVG sha `0748083feec9` and
`3fa5c9c30048`.
Remediation: in the harness, set `rcParams["svg.hashsalt"]` to a fixed string and save with
`metadata={"Date": None}` for SVG and `{"CreationDate": None}` for PDF, or set `SOURCE_DATE_EPOCH`
together with the hash salt. Record the settings in the stage record. Byte sizes (not hashes) can
stay as the reported benefit.

**X2 (option table / LIMITED): the matrix test passes when an option is ignored.** The LIMITED test
requires only that the limited call's `outcome()` equals the plain call's (`draws` or the same
refusal). An implementation that ignores `max_points`, `max_rug_points` or `page` on a family where
the table says it applies passes. So the "pinned by: matrix limited call" column pins only the
absence of new refusals. Zipper's "OTHER_INPUTS limited call" has no call to attach to:
`OTHER_INPUTS` is a dict of reasons (`test_plotting_result_matrix.py:91-99`).
Remediation: for each family that draws, the LIMITED test also asserts the table's behavior. Where
the option applies and reduces: drawn count ≤ limit and the display note present. Where it applies
and does not reduce, or the table says no effect (the other `curve` routes): drawn arrays and notes
equal to the plain call's. Pin zipper in the new module and correct its row.

### Minors

**m1 (F2): the default note needs declaring and a precise trigger.** The note on the default call is
a justified disclosure, but it changes default output. List it under the procedure's "permitted
regressions" field. Say it appears only when the stride is above 1 (size > 20,000). Say how
`{size}`/`{k}` read when `by=` panels differ in size: one figure-level note cannot hold one
number. Run `test_plotting_curves.py` and the docs runtime for notes that tests pin.

**m2 (F3, F4f): validation is unspecified.** F3 gives `m >= 2` but no error for bool, below-2 or
non-int input; F4f gives no bool rule for `page`. Match F1a and F2 (`ValueError` naming the
argument, bool refused) and pin it.

**m3 (F4a): the "count two" control is not valid on every listed fixture.** On continuous survival,
calibration refuses (matrix: `CapabilityError: calibration() draws a nuisance report's`). On
`ltmle_repeats`, learners refuses. Whether the report is built before the refusal decides the
count. State the expected count per fixture, or run the control on the point fixture only.

**m4 (F4b): the post-A share has no defined measurement.** "The share spent on fields the plot does
not read", from one run, would come from a profile, and the procedure says cumulative profile times
are not additive. Define it before the run, for example as the median of 3 unprofiled timings of
`nuisance_diagnostics` minus the median of 3 timings of building only the bins and slope.

**m5 (F4c): widen the directed test to the sweep and compare warnings.** The F4c risk is real only
for families the matrix does not hold. Run the directed outcome comparison over
`_capability_sweep_support.KINDS` as well (C2 shows all 114 agree today). Record warnings with
`catch_warnings(record=True)` in W-F4c-refuse, since an E mode must keep warnings too. Also say
whether the 1.5 threshold binds on the three-arm 1m cell or that cell is reported only.

**m6 (section 0): no memory limit at the acceptance cells.** Only the 10k incremental-RSS limit is
declared. The procedure asks for limits on other metrics. Add, for E cells, that the incremental
`construction` RSS ratio is at most 1.05 with a 20 MiB floor at 100k and 1m, or state why memory is
not at risk.

**m7 (F4e): name the remaining O(P²) term and the unprofiled cell.** The `len(set(kept))` call on each
loop iteration is O(P·|kept|). The plan should name it with `covariates.index`. P = 5,000 is
extrapolated from P = 1,000 (0.048 s, quadratic → about 1.2 s) and the public call there was not
profiled. Record the stage-0 baseline of `balance(prepared)` at P = 5,000 before the pilot.

### Nits

- **N1**: the F1a locator for the draw is `_diagnostics.py:1789-1796`, not `1777-1784`.
- **N2**: the F1a derivation should say the vertical bound uses concavity: the curve lies above
  every chord, so the gap is at most `y_k - y_i ≤ s_k - s_i`.
- **N3**: F2 "to 1/m in rank" should be 1/(m-1). `m = 0` and `m = 1` (no rug, the minimum only)
  should have their note text stated.

## Checks that pass (no finding)

- Procedure fields: every component fills entry point, configurations, baseline, bottleneck with
  locator and profile, change, mode, cost model, library alternatives (section 0), fixtures,
  dimensions, paired counts and sizing (section 0, pilot at each cell), measurement boundary
  (`construction`), budgets, tolerances (bitwise for E), thresholds, permitted regressions
  (section 0), witnesses, study impact, owner and rollback. The gaps are m1, m4 and m6 only.
- E components are bitwise (check 3). F1c: same function on the same array, including clustered,
  string-coded and zero-spread input. F4c: the refusal block is moved verbatim and keeps its order,
  and the body raises nothing on any matrix family or sweep kind. F4e: the `max` first-maximum
  rule, stable sort, 0.0 default and first-appearance order are kept, and the mutation control
  (last maximum) can fail. F4c's histogram reuse divides by the same total.
- F3 selection does not misrepresent coverage. The subtitle, below/above counts and `n_failed` use
  every replication, and the note gives drawn and total misses. The W-F3-share bound held in 3,000
  random arrangements (blocks, interleaved, both ends; B up to 100,000; m in {2, 3, 7, 50, 500}):
  0 violations, worst error/(runs/m) 0.665 (C7).
- F4f's ranking puts every flagged covariate before any unflagged one, and the note counts flagged
  covariates over all pages. The subtitle's "largest after weighting" uses all rows.
- Scope (check 7): every plan.md 3.6 item and every F row of 3.13 is placed (F1a/b/c, F2, F3,
  F4a, F4c histogram reuse, F4d, F4e, F4f; row-chunked bins dropped as 3.13 says). No component is
  a changed analysis.
- Studies: no study moves; E components are bitwise; plotting modules are ungated module hashes.

## Commands (run on the scratch extract of `ace81996`)

- **C1** `ratio_probe.py`: in one process, median of 7 calls of `influence(make_estimate(...,
  standard_t(5)))` with `sparse.influence_row` as shipped or replaced by
  `kish_count(cluster_sums(...))`, and of `overlap(point fit)` with `positivity_report` as shipped
  or a no-op. These are exploratory, not acceptance evidence. Output:
  `F1c n=10000 ratio 1.23; n=100000 base 0.0256/0.0202 cand 0.0105 ratio 1.93; n=1000000 base
  0.1806/0.1541 cand 0.0570 ratio 2.70`;
  `F4c n=10000 ratio 1.14; n=100000 base 0.0860/0.0989 no-report 0.0414 ratio 2.08`.
- **C2** `f4c_refusals.py {matrix,sweep}`: builds every `test_plotting_result_matrix.FAMILIES` fit and
  every `_capability_sweep_support.KINDS` fit, then calls `overlap` with the full report and with a
  stub that runs only the four refusal checks. Output: matrix 25 SAME / 0 DIFF; sweep 110 SAME and 4
  DIFF (`shift`, `shift+missing`, `policy_means`, `reconfigured_unbounded_scale`). Each DIFF was the
  stub's own `TypeError` from building its `DataError` without `alternative=`. The full report
  raised the continuous-treatment `DataError`, which the extracted block raises verbatim.
- **C3** `_concentration` on Student-t(5) curves, `searchsorted(fraction + share,
  linspace(0, 2, 1997), side="left")`. Output: `tried 20; s[-1] < 2: 6; out-of-range index: 6`;
  for example n = 50: `share[-1] = 1.0`; n = 100,000: `share[-1] = 1.0000000000000215`.
- **C4** the same selector with `np.minimum(idx, count)` joined with `{0, top, count}`, gap by
  `np.interp`: worst `gap/bound` 0.24; kept ≤ `max_points` in every cell.
- **C5** 90% fixture (`dom[0] = sqrt(9 * sum(dom[1:]**2))`, n = 1,000, `share[1] = 0.8994`,
  `top = 10`): `top` on the unjoined grid at `max_points` 16 False, 100 True, 500 False, 1,000 True;
  2,000 does not reduce.
- **C6** `fig.savefig(BytesIO, format=...)` twice, 1.1 s apart: `{'svg': False, 'pdf': False}`;
  with `SOURCE_DATE_EPOCH=0`: `{'svg': False, 'pdf': True}`.
- **C7** systematic selection `round(linspace(0, B-1, m))` over 3,000 arrangements: `violations of
  err <= runs/m: 0 worst err/(runs/m): 0.665`.
