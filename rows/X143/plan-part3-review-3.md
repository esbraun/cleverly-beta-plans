# X143 part 3 plan review, round 3 (adversarial)

Plan: `rows/X143/plan-part3.md` rev 3 (plans branch `claude/x143-part3-plan`, `65be955c200`). Code:
cleverly-tmle `claude/x143-part3` @ `cb1dea1f`, against main `5535a74b` (`scratchpad/p3base`).
Read-only. Probes in `scratchpad/review3/` and `scratchpad/review3r/`:

- `oracle3.py`: review 2's `oracle2.py` plus two-arm ATE/ATT/ATC and three-arm ATE/ATT fits with
  data weights. That is 15 fits x {bands, `draws=0`, `functions=`}, 45 cells.
- `gm3.py`: `_group_moments`, full and `means_only`, against the per-column `_weighted_moments`
  on degenerate inputs, with warnings recorded and with warnings raised.
- `refills3.py`: refills counted per call.
- `review3r/mem.py`: memory at 20,000 x 300 on the harness `point` law, read three ways.
- `p3proto/digest.py`: re-run on both commits.

Nothing above n = 20,000 was run.

**Verdict: REVISE** (2 major, 4 minor, 6 nit). The new code is bitwise sound. The two majors are
in the plan's text: the gate's second memory reading as written measures the fit, not the
call, and section 7 misstates C13 against an open audit major. Both are short fixes.

## (1) Bitwise soundness of the new items: holds

**Spreads cache (item 7).**

- The per-arm block of `_moments` reads only `treatment`, `lay.base` and `lay.matrix`:
  `weighted = np.where(treatment == arm, base, 0)`, then total, square, mean, deviation and
  product. Within one `null_form`, `design_form` or `influence` call these are fixed:
  - `treatment` is the argument;
  - `lay` is one object;
  - the matrix is restored bit for bit after each arm (the refill, verified in round 2).
- `contrast.focal` enters only `omega` and the group and rest means, never the spread block. The
  `design` of `design_form` enters only after `_moments` returns. So keying by arm alone is
  correct.
- The cached tuple holds fresh arrays (`mean` is computed before the in-place subtract). Every
  reader is read-only:
  - `_influence_at` uses `(x - arm_mean) ** 2` and `arm_variance * factor`;
  - the design `_terms` path (`_balance_bands.py:1163-1225`) only slices them, and
    `np.subtract(x, terms.arm_mean, out=scratch)` writes to `scratch`;
  - `_centre` reads `moments.spread`.

  Nothing mutates a cached array between contrasts.
- `null_form` and `design_form` skip a contrast whose spread arm has zero total, so nothing
  undefined is cached. In `influence` a zero total raises on first compute, as before.
- The over-time `null_form` (refill `None`) also gets the cache. That is still bitwise, since the
  values are identical by construction, and `test_balance_time_scale.py` passes.
- Measured refills per `covariate_balance` call:

  | fit | refills |
  | --- | ---: |
  | binary ATE | 2 |
  | three-arm ATE | 3 (was 9) |
  | binary ATT | 1 |
  | binary ATC | 1 |
  | three-arm ATT | 2 |
  | three-arm ATC | 1 |
  | replicate (`design_form`) | 2 |

  Review 2's MA1 said "1 for a three-arm ATT". That was wrong: the ATT's focal arm is each
  contrast's own arm (`focal = column[arm]`), so its two spread arms differ and 2 is the minimum.
  The ATC's focal is the reference, so it needs 1.

**`means_only`.**

- Means are bitwise the per-column means: the same weighted product and the same F-ordered
  `axis=0` sum divided by the same Python float. `gm3.py` checked:
  - NaN, +inf and -inf covariate columns;
  - a constant column;
  - one row;
  - NaN and inf weights;
  - zero columns;
  - a blocked run with a short last block at 20,000 rows.

  All are byte-equal, and the variances in full mode are too.
- NaN and inf totals do not raise in either version (`inf/inf` and `nan/nan` are `nan` for
  Python floats).
- Empty rows, all-zero weights and a signed exact-zero total raise `ZeroDivisionError` in both,
  but with one difference (mi1).

**Reuse of `by_arm`.**

- `plain_in = by_arm[spec.group]` is the same rows (`flatnonzero` gives the mask's ascending
  order), the same `base` and the same blocked reduction as main's `_weighted_moments(column[inside], base[inside])`.
- `plain_out = by_arm[spec.rest[0]]` when `len(spec.rest) == 1`:
  `isin(observed_arm, (r,))` is `observed_arm == r`. The case arises for the binary ATE and for
  every ATT and ATC contrast (`Contrast(column[arm], (column[reference],), focal, ...)`). A focal
  arm changes only `weighted_by`, never the plain moments, which use `base` as on main.
- `rest[0]` is always in `every = range(len(arms))`, because `observed_arm` and the contrasts both
  use propensity column indices.
- An arm with no recorded rows raises in `by_arm` exactly where main's `variances` loop raised.
  Main's loop also ran over every arm before any contrast.
- Error order now matches main: `check_clipped(probabilities)` is the same predicate on the same
  float64 array as `_checked_clip(lay)`. `layout` and `smd` raise nothing else before main's
  moment pass.

**Measured.**

- `oracle3.py`: 45 of 45 cells byte-identical between head and main. These include ATT and ATC
  with two and three arms with data weights, the missing-treatment, clustered, replicate,
  case-control and direct-Riesz fits, and `functions=`. `data.covariates` was unchanged after
  every call.
- `digest.py`: 16 of 16 identical.
- The fast modules pass on head (217 tests: `test_balance_point_scale`, `test_balance_time_scale`,
  `test_covariate_balance_bands`, `test_balance_bands_designs`). The new oracle module takes 15 s
  serial.

**Early look at the gate (20,000 x 300, not a gate reading).** Head 1.00 copies vs main 3.00
copies (binary). Head 1.01 vs main 3.00 (three-arm). Time: head 2.2-2.5 s vs main 3.7-3.8 s
(binary), and 5.3-5.7 s vs 7.0-8.2 s (three-arm). The 1.25-copy and time-no-worse marks look
reachable.

## Major

**MA1. The second memory reading, as written, reads the fit's high-water mark, not the call's.**

- Section 5 says: "a second reading in a fresh process per repeat (`ru_maxrss` minus the RSS
  before the call) agrees within 0.1 copies".
- In a fresh process the result must first be fit, or loaded, and that work sets the high-water
  mark. In `review3r/mem.py` at 20,000 x 300, `ru_maxrss` minus the pre-call RSS was already
  **5.0 table copies before the call started**, on both commits.
- So the second reading would report at least 5 copies against the sampler's 1.0. The
  0.1-copy agreement fails on the head, and on main the reading would be the fit's, not the
  call's. With "a miss is reported and fixed before the PR, not re-read under a new rule", the
  gate is unpassable as written.
- Fix: reset the high-water mark immediately before the call (`/proc/self/clear_refs` <- `"5"`)
  and read `VmHWM` from `/proc/self/status` after it. In the same run that gives 1.01/1.00 copies
  (head) and 3.00 (main), in agreement with psutil. Name that mechanism in section 5.
  `ru_maxrss` also reset here, but it can carry a value from an exited thread, so prefer `VmHWM`.

**MA2. Section 7's C13 disposition contradicts an open audit major.**

- The plan says `learners()` refit multipliers are "a count, not a copy; X143's criterion does
  not read it".
- The criterion is the audit's section 4 table, which has a refit line ("per-refit cost >
  1.3 x the fit's cost") and a usability rule.
- On exactly this route, audit finding **X179-F1** (major; `findings/X179-F1.md`) breaks both:
  - the swap set's default-library refits cost about 365 to 650 times the fit;
  - the plan states counts, not cost.
- The roster maps X179 to X142 and X143. Under README section 6, a major is a fix-table entry
  owned by the audit row's fix thread (`rows/X179/fixes/F1/`), so it probably need not be fixed
  inside X143.
- The C13 row must still cite X179-F1, say who owns the fix, and drop "the criterion does not
  read it". Otherwise X143 closes with an in-scope chokepoint recorded as passing while it has an
  open major.

## Minor

- **mi1. `means_only` drops the RuntimeWarning that precedes the raise.**
  - On a zero total, main (and full mode) divides the mean first. That emits "invalid value" or
    "divide by zero", then raises `ZeroDivisionError` at the spread. `means_only` raises before
    any mean is formed (`gm3.py`).
  - In production the user loses a warning. Under the repo's `filterwarnings =
    ["error::RuntimeWarning"]`, main raises `RuntimeWarning` and `means_only` raises
    `ZeroDivisionError`. The test sidesteps this with `np.errstate(all="ignore")`.
  - It is unreachable through `covariate_balance`, because `by_arm` raises first, except through
    the representer's signed weights summing to exactly 0.0.
  - Either move the check after the first block's mean division (then it is identical, as full
    mode is), or state the difference in item 8 and the docstring.
  - Separately, the warning count changes from one per column to one per block. That is benign;
    say so.
- **mi2. The three-arm cell's construction is wrong.**
  - Section 5 offers `data.make("point", ..., arms=3)`, and otherwise a hand-coded treatment.
  - The harness has `treatment="multi"` (`harness/data.py:273`, arms 0, 1, 2), and `arms=` would
    raise `TypeError`.
  - Name `treatment="multi"`. I ran it at 20k: the ATE identifies and fits with L0.
- **mi3. The part 5 rule needs per-cell detail.**
  - **C11 time line.** The pre-treatment negative-control check is a diagnostic, not an
    estimator refit. Its time line is "a diagnostic ... with no refit: > max(60 s, 0.5 x the
    fit's wall time)", not "per-refit cost 1.3x". State which line each cell is judged by.
  - **C12 call sites.** C12 names five call sites: `refute.py:3326` and `:5550`,
    `_band_placebo.py:329` and `:576`, `_simulated_confounding_request.py:965`. "A policy refuter
    on a modified-treatment-policy fit" covers one. Name the calls, with the
    `refute(tests=...)` argument and the fit's learners, or say why one cell bounds the rest.
  - **C11 route.** Say whether the X172 route's battery includes the pre-treatment check, or
    which explicit call runs it.
- **mi4. The plan's test list is behind the code.**
  - Section 4 does not name the refill-count test that the code has
    (`test_spreads_are_computed_once_per_arm`, three-arm ATE only).
  - Name it and give the true counts: 2 binary ATE, 3 three-arm ATE, 2 three-arm ATT,
    1 three-arm ATC. This is the only witness for item 7, since a correct cache cannot move a
    value.
  - Section 4 lists "data weights" among the oracle's fits, but the code's `_FITS` has no
    `weights=` fit. Only the replicate and case-control fits carry non-unit weights. `oracle3.py`
    shows such fits are identical. Add one two-arm ATT and one three-arm fit with `weights=`.

## Nits

- **Item order.** Section 2 is numbered 1, 2, 3, 4, 5, 7, 8, 6. Renumber.
- **Prototype history.** The header names only `93ed4090` and `16289576`. Add `972f31a5` and
  `cb1dea1f` and the current digest (16 fits) and oracle (45 cells) readings.
- **`plugin300.out`** still records neither n, p, commit nor threads (review 2's nit). The plan
  text now states them, but the evidence file should carry its own header.
- **The `replace` caveat** (a `replace` of a layout's matrix keeps a stale `refill`) is in the
  plan, not in the `BalanceLayout.refill` field docstring.
- **`assert lay.centre is not None`** in library code is a typing aid and vanishes under `-O`.
  Harmless, since `layout` always sets it, but a local `centre = lay.centre` with a cast reads
  better.
- **Section 4's tier line** names the list and group but gives no runtime. It is about 15 s
  serial on this box, and the fits above 8,192 rows dominate.
- **Review 2's remediation table** omits mi5, mi6 and the nits. They are done in the text:
  - mi5: section 4 has the direct `_refill` test;
  - mi6: section 6 lists `_inverse_weight_laws.py`, the pilot and the notebooks;
  - nits: the frozen folder has two modules; item 1 is in sync.

  Add the rows. Review 1's m4 declared-function-input witness is still not stated. It is moot
  in the code (the declared values are fresh arrays held in `source`, never centred), so say
  that instead.

## Criterion and gate

- The single criterion (the section 4 lines, with the 8 GB line at 1M x 100) is now stated, and
  this part is judged by it consistently with C2.
- The head at 1.25 copies extrapolates to about 3.6 GB at 1M x 100. The plan makes the p = 300
  cells wide-p evidence rather than judging the 1M x 300 figure, and names the last copy as the
  price of identical bits. That answers review 2 MA2's question. Optionally write the
  1M x 300 figure (about 10.9 GB at 1.25 copies) once, with "not judged: the line is at p = 100".
- The gate is fixed before measurement and has the right cells, and the digest covers every
  field.
- Apart from MA1, the gate is sound. "Ten times one 100k cell" is a one-point extrapolation where
  part 5 uses a 30k-100k ladder. That is fine with the margin here (about 3.6 vs 8 GB), but say
  it is an extrapolation.

## Review 2 remediation, row by row

| # | done? |
| --- | --- |
| MA1 | Yes. Cache coded and bitwise; refills 9 to 3 for a three-arm ATE. Review 2's "1 for a three-arm ATT" was wrong (2 is the minimum); plan should state the counts (mi4). |
| MA2 | Mostly. One criterion stated; C6, C7 cited; C11/C12 cells with a rule (needs per-cell detail, mi3); last copy named. C13's row is wrong (MA2 here). |
| mi1 | Yes: `BalanceLayout.centre`, duplicate product removed. |
| mi2 | Yes: `check_clipped` first; error order now main's. |
| mi3 | Partly. The digest covers every field. The second reading is defective (MA1 here). The three-arm construction is wrong (mi2 here). |
| mi4 | Yes: arm reuse and `means_only`, bitwise. One warning difference (mi1 here). |
| mi5 | Yes (section 4; test present), though missing from the table. |
| mi6 | Yes for studies and notebooks; the declared-input witness is moot, so say so. |
| nits | Frozen folder, item 1: yes. Field docstring, `plugin300.out` header, runtime: not done. |

## What to change for round 4

1. Section 5: reset and read `VmHWM` around the call for the second reading (MA1), and use
   `treatment="multi"` for the three-arm cell (mi2).
2. Section 7: C13 cites X179-F1 and its owner (MA2). Part 5 cells name each call and their time
   line (mi3).
3. Item 8 and the docstring: the warning order, or reorder the check (mi1). Section 4: the
   refill-count test with the true counts, and a `weights=` fit (mi4).
4. Nits.

## Remediation (rev 4; code `d66d2c42`)

| # | change |
| --- | --- |
| MA1 | Section 5: the second reading resets `VmHWM` (`5` to `/proc/self/clear_refs`) just before the call and reads it after; probe `evidence/part3/p3_gate.py` loads a pickled fit in a fresh process per call. |
| MA2 | Section 7's C13 row cites X179-F1, names X179's fix entry as owner, and records the chokepoint as open, not passing. |
| mi1 | Code: the means-only spread division moved after the means, so a zero total warns and then raises as main did; a warnings-as-errors witness added; item 7 and the docstring state it, and the once-per-block warning count. |
| mi2 | Section 5: three arms from `treatment="multi"`. |
| mi3 | Section 7: C11 names the call, the double check and the diagnostic time line; C12 maps each site to its public call first, one cell per distinct call, with its time line. |
| mi4 | Section 4 names the refill-count test with the true counts (test now covers seven fits); two `weights=` fits added to the oracle. |
| nits | Items renumbered 1-8; prototype history names `972f31a5`, `cb1dea1f`, `d66d2c42` and the digest and oracle readings; `plugin300.out` header; `replace` caveat in the field docstring; the `assert` replaced by an explicit check; tier line gives the runtime and corrects the tier mechanism (not in `ONCE`); declared-input witness stated as moot; review 2's table already had mi5 and mi6. Review probes copied to `evidence/part3/review3/`. |
