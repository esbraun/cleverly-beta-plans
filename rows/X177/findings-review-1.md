# X177 findings review (positivity, truncation curve, balance, node weights, run_all)

Reviewer: fresh subagent, cleverly-tmle main 4e57880a (clean tree), venv python, BLAS/OpenMP 1 thread.
Scratch scripts: /tmp/claude-0/rev/*.py (not committed anywhere).

## 1. Verdicts per finding

| finding | rerun | verdict | severity |
| --- | --- | --- | --- |
| F1 point curve rejects a (lower, upper) pair with raw TypeError | reproduced (p04 row and /tmp/claude-0/rev/f12.py) | confirmed, one sub-claim refuted | minor (keep) |
| F2 empty grid -> columnless curve, summary() KeyError | reproduced | confirmed, and wider than filed | minor (keep) |
| F3 balance summary prints calibration-test sentences | reproduced (p01 note [7]) | confirmed as a wording defect; the promise-break claim is refuted | minor; nit is also defensible |
| F4 point balance redraws at the work cap: 60 s against a documented 30 s | rechecked from the code, plus new timings | confirmed and **understated**. The m = 11 cell is the most favourable case, not the worst | major (keep, with stronger evidence) |
| F5 ATT/ATC fit checks its PositivityWarning against the ATE bound | reproduced (p08: 12.5% / 12.8% capped at the bound used, no warning) | confirmed | minor (keep) |

### F1
- Reproduced: `truncation_curve(bounds=[0.02, (0.05, 0.9)])` raises `TypeError: float() argument ... not 'tuple'`.
- The facade docstring (`assessment.py:4509`) says a point result takes "lower bounds to evaluate". But the type hint `Sequence[float] | Sequence[CumulativeGBounds]` allows pairs, and the Raises section says "either family refuses an explicit bound pair that the fit itself refuses". That reads as if the point family accepts pairs. So the input is likely, and a raw TypeError is the minor described in the severity table.
- **Refuted sub-claim:** the finding says `mechanism=True, bounds=[0.6]` is refused although `(0.6, 1)` is valid. It is not valid. The estimator refuses `nuisance_bound` outside (0, 0.5) (`estimators/tmle.py:2024`), so the curve's refusal matches what a fit would accept. Drop this sentence from the finding and from the disposition's validation rule: on the observation axis the rule is `0 < lower < 0.5`, not `upper <= 1` with any lower bound.
- Also seen, not filed: a duplicated explicit bound (`[0.01, 0.01]`) is evaluated twice and gives duplicate rows. The default grid deduplicates. Nit.

### F2
- Reproduced: `bounds=[]` gives a 0-row frame with no columns, and `summary()` raises `KeyError: 'estimand'`.
- **Additional symptom:** `curve.plot()` on the same object raises `CapabilityError: "this truncation curve is from a longitudinal fit ..."` (`plotting/_sensitivity.py:168`, which reads a missing `bound` column as the longitudinal family). That error is false. The planned up-front `ValueError` fixes both symptoms; add `plot()` to the regression test.
- The longitudinal path documents "an explicit, non-empty sequence". The point path documents nothing about an empty grid, so an empty grid counts as a likely input. Minor is right.

### F3
- Reproduced: note [7] prints "The test reads the calibration of the fitted score within groups of that score, summed over folds ...".
- **Refutation of the promise-break claim:**
  - `_IW_CANNOT_SHOW` is documented as "What every inverse-weight reading *and every balance table with bands* prints" (`validation/_weight_calibration.py:200`). Its third sentence names "the balance bands" explicitly.
  - The docs line ("the shared sentences of `iw_cannot_show` ... and its own reference sentence, none of the inverse-weight ones") reads naturally as excluding the inverse-weight *reference* sentences (`IW_REDRAW`, `IW_CLUSTERED`, the large-call note). The code honours that.
  - So the code does what the docs say. The real defect is narrower: one shared sentence describes a within-groups calibration test that the balance table does not run.
- Several of the other clauses do apply to the bands: cancellation across folds, a coarsened calibrated score, noisy out-of-fold predictions.
- Severity: keep minor (a wrong sentence in printed output) or lower to nit. In either case reword the finding: "a shared sentence describes the calibration test", not "breaks validation-methods.md".

### F4 (major, confirmed, understated)

**Code check.**
- `_balance_bands.py:64-75`: `_WORK_CAP = 6e10`, `_WORK_PER_DRAW = 6`, `_WORK_RATE = 2e9`, `B = max(2000, 800 m)`.
- At n = 100k and m = 11 the work is 8800 x 6 x 1e5 x 11 = 5.8e10. That is uncapped and just under the cap, so "at the cap" holds, and the documented time is 29 s.
- The count assumes the cost is proportional to `6 B n m`. Per draw, though, `smd()` and its callers do O(B n) work that does not depend on m:
  - `rng.random((B, n))` and the int8 comparisons in `_drawn_treatments`
  - the `_own_score` gather
  - `_weights`
  - one `np.where(treatment == arm, ...)` per spread arm and per contrast, each followed by a (B, n) @ (n, m) product, which is memory-bound at small m
- So the real cost is about c x B x n with c roughly constant in m, and the ratio of real to counted cost grows as m falls.

**Measured** (one thread, `/tmp/claude-0/rev/f4.py`, `f4b.py`, `f4k.py`). The "net" ns per B x n element subtracts the `draws=0` call:

| config (L0, n = 50k, forced draws) | ns per B x n | real / counted |
| --- | --- | --- |
| binary, m = 1 | 49 | 16.3 |
| binary, m = 4 | 91 | 7.6 |
| binary, m = 11 | 69 | 2.1 (matches the finding) |
| binary, m = 20 | 87 | 1.4 |
| 3 arms, p = 2 (m = 6 rows) | 126 | 7.0 |
| 5 arms, p = 2 (m = 10 rows) | 142 | 4.8 |

**New verdict cell (default call, on the n ladder):** n = 300,000, binary, 6 covariates, L0, fit 19.6 s.
- `covariate_balance(res)` used the redraw reference with B = 4,800.
- It took **105.1 s** on one thread. The documented cost for that call is 25.9 s.
- That is 1.75x the 60 s line, from a single run. I ran it once, by the CPU rule, so there is no median of 3. It is not near the line.
- Repro: `cd /home/user/cleverly-tmle && .venv/bin/python /tmp/claude-0/rev/f4b.py 300000 6`

**Model.** At the cap, B x n = 1e10 / m, so T is about 700 / m s for a binary call and about 1300 / m s for three arms, whatever n is. Below the cap, T grows linearly in n. Examples:
- binary m = 6 at 300k: about 100 s (measured 105 s)
- 3 arms, p = 2, at 300k: predicted about 180 s
- binary m = 1 at the largest n before the large-call switch (n = 5e6): about 700 s

None of these approaches 30 min, so the finding is not a blocker. It is clearly major (class time), and the documented "about 30 seconds" is wrong by 2x to 16x. `forced_seconds` and the large-call note ("pass draws= ... (about N s)") use the same `_WORK_RATE` and understate by the same factor.

**Was 60.3 s against 60 s fairly a major?**
- Literally yes: the threshold is "> max(60 s, 0.5 x fit)", and the verdict figure is the one-thread warm median.
- On its own merits it was weak: the dispersion of 59.2 to 61.5 s straddles the line, and the default threads gave 50 s.
- The doc error alone would be a minor stale sentence. The new cells remove the doubt.

**Proposed fix ("same draws, faster pass"): result-neutral, but insufficient.**
- *Neutral:*
  - `rng.random` fills row-major, so the uniform stream does not depend on how draws are batched or how rows are blocked.
  - Only floating-point summation order changes. The SMD draws and the band ends move by about 1e-16.
  - An integer tail count can flip only if a drawn SMD lands within rounding of the observed one: negligible, but not impossible. So "exact on the tail counts of a fixed seed" holds for the witness seed, not as a general claim.
- *Insufficient:* a hand-written minimal binary pass (uniforms, mask, ATE weights, four products, two row sums; `/tmp/claude-0/rev/mb.py`) costs about 32 ns per element, against about 70 ns in the library.
  - That roughly halves the time, which lands the m = 11 cell near 30 s and the n = 300k, m = 6 cell near 46 s.
  - It cannot reach the counted 6m multiply-adds per element at small m. Drawing the uniforms alone costs 6.8 ns per element, while at m = 1 the count allows 3 ns per element.
- **Recommendation:** make the finding's fallback the primary fix.
  - Count the work as (c0 x arms + 6 m) x n x B, with c0 measured, and re-cap. Either way, also fix the documented time and `forced_seconds`.
  - That moves B, or switches to the normal reference, on calls near the cap. It is result-moving, so the inverse-weight calibration study cells that reach the cap must be checked, and the PR states `study moved`.
  - The faster pass is still worth doing as a separate, neutral step.
- Root-cause text: replace "memory-bound passes ... not the 6 B n m the cap counts" with "the work count omits per-draw O(n x arms) costs that do not scale with m".

### F5
- Reproduced with p08: ATT-only fit, 12.5% of units outside (0.025, 0.975), 1.7% outside the auto bound, no `PositivityWarning`, label `supported`. ATC: 12.8%. ATE: 1.9%, so its silence is correct.
- Code: `tmle.py:7182-7190` counts against `config.g_bounds` only, while `resolve_g_bounds(..., for_att=True)` gives 0.025 (`utils/bounds.py:144`).
- p06 re-run: the ATT-only law there caps 4.7%, which is under the 5% line. p06 illustrates the summary's headline mismatch only, and p08 carries the warning claim. The finding text is consistent with this but could say so.
- Also on an ATT-only fit, the overlap summary's "Weights by arm" table reports Kish ESS of the ATE inverse-arm weights (treated arm effective rows 2,223 of 6,660), weights the ATT estimate never used. Fold this into F5's summary-headline fix.
- Related, not duplicate: X182-F5, the truncation label. Check whether its `measured_truncation` reads `g_bounds_conditional` for ATT groups; the same family of defect may be there.

### Dedupe
- Grepped `findings/` by root-cause file. `_balance_bands`, `positivity.py`, `_truncation_summary`, `_summary/_balance.py` and `_warn_on_positivity` have no other finding.
- X163-F4, X168-F4 (longitudinal and hazard positivity) and X172-F9 (refit warning spam) touch the same theme with different roots, so they are not duplicates.
- X181-F4 (balance over time chokepoint), which X177 cites in place of filing its own, is **not on the checked-out branch** (`rows/X181/progress.md` says "audit not started"). It exists in commit 46326dd6 ("X181: findings F3-F4"). The dedupe is valid once that commit merges. Until then the reference dangles; confirm it lands before the review closes.

## 2. Coverage gaps

1. **C6 reasoning is wrong.**
   - What coverage says: "R1 and the n ladder: not run ... the cells are far from every threshold except the two above, whose cost is set by B and the strata, not n alone."
   - Why that is wrong: the redraw cost below the cap is linear in n, and at the cap it scales as 1/m. The worst default cells are therefore small m at the top of the ladder, and multi-arm calls, not the m = 11 cell.
   - Needed: an (n, m, arms) sweep of the default `covariate_balance` call. My cells above are a start.
2. **Multi-arm redraw cost: not measured.** About 2x per element compared with binary.
3. **Exact ATT/ATC SMD by hand: not checked.** p04 only ran it. I checked it (`/tmp/claude-0/rev/att.py`): unweighted and sampling-weighted, ATT and ATC, conditional bound, treated- or control-arm reliability SD. Matches to 1e-10, so pass.
4. **Symbols of `## X177` not exercised:**
   - `DEFAULT_GAMMA_GRID` collides with another constant of the same name. See new finding N1.
   - `LINEAR_ESTIMANDS`: not checked. Its comment says it lists the targets "for which ... this bound is defined", but the bound also covers `AXIS_ESTIMANDS` (regime, shift, MSM), so the public constant under-describes the bound. Nit. The owner is arguably X175.
   - `BalanceRow`, `TimeBalanceRow`: only through `to_frame`. The field-level docstrings were not checked against the frame columns.
   - `_positivity_summary.py`: read through the summaries only. Its grading bands ("1% to 5% of units capped") were not tested at their edges.
   - `_summaries.py`, `_objects.py`: not addressed in coverage at all.
5. **`longitudinal/ratio_trim.py`: not in coverage.** I probed it (`/tmp/claude-0/rev/rt.py`): `node_weights` reflects the trim (`used == 1/cumulative`, max weight 3.9 against 17.9 untrimmed); `support()` prints a `trimmed` column; the curve replays the fitted pair exactly with `ratio_trim=0.8`. No defect. The type-7 quantile rule against `lmtp` was not checked.
6. **`keep_learners` / `max_memory_bytes`:** marked not applicable. That is acceptable for the descriptive tables. The 256 MB draw budget (B11) is checked only indirectly.
7. **Empty curve `plot()` message:** missed (see F2).
8. **Truncation-curve inputs not tried:** duplicate explicit bounds (duplicate rows, nit), a one-shot iterator (works), unsorted grids (sorted silently, fine).

## 3. New defects

**N1 (minor, api/docs): `cleverly.sensitivity.DEFAULT_GAMMA_GRID` is the missingness-tilt grid, not the marginal-sensitivity grid the technical reference names.**
- Two module constants share the name:
  - `sensitivity/missingness.py:128`, `(-2.0, ..., 2.0)` on the logit scale
  - `sensitivity/marginal.py:144`, `(1.0, 1.5, 2.0)` for Γ
- The package exports the missingness one (`sensitivity/__init__.py:14`).
- `validation-methods.md:3346` says "Γ ∈ {1, 1.5, 2} (`DEFAULT_GAMMA_GRID` in `sensitivity/marginal.py`)".
- `marginal_sensitivity_bounds(r, gamma=cleverly.sensitivity.DEFAULT_GAMMA_GRID)` is refused cleanly ("every gamma must be a finite number of at least 1"), so this is not a wrong number.
- Repro: `/home/user/cleverly-tmle/.venv/bin/python /tmp/claude-0/rev/gg.py`
- Fix: rename one of them (for example `DEFAULT_TILT_GRID`) and update the docs.

**N2 (nit):** duplicate explicit bounds on the point curve give duplicate rows. Repro: f12.py, `bounds=[0.01, 0.01]` gives 10 rows for 5 estimands.

**F2 addendum (fold into F2):** `plot()` on the empty curve gives the false "from a longitudinal fit" refusal.

**F4 new cells (fold into F4):**
- n = 300k, binary, m = 6, default call: 105.1 s, one thread (documented 25.9 s)
- per-element costs in the table above
