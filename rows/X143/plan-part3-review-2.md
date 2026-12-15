# X143 part 3 plan review, round 2 (adversarial)

Plan: `rows/X143/plan-part3.md` rev 2 (plans branch `claude/x143-part3-plan`). Code: cleverly-tmle
`claude/x143-part3` @ 16289576, diffed against main `5535a74b` (`scratchpad/p3base`). Read-only.
Probes in `scratchpad/review3/`: `oracle2.py` (30 cells, head vs main digests, plus a mutant),
`align.py` (gemv alignment), `refillcost.py` and `mom3.py` (refill cost, n = 30,000 x 1,090
synthetic). Nothing above n = 30,000 was run.

**Verdict: REVISE** (2 major, 6 minor, 6 nit). The refill route is bitwise sound. The changes
below are about cost left on the table and the row's closure accounting, not correctness.

## (1) Bitwise soundness of the refill route: holds

- **Centre identity.** `covariate_balance` computes `centre = (base @ matrix) / total if total > 0
  else zeros` on the uncentred table, then `layout(..., owned=True)` evaluates the same
  expression on the same object. `np.asarray(base, float)` is a no-op on the float `base`, and
  `reshape` returns a view of the same bytes. Same operands, same gemv call, so the bits are the
  same. The identity depends on a duplicated formula, though, not on construction (minor mi1).
- **Readers of `lay.matrix`.** Only `_moments` mutates it: in `null_form`, `design_form` and
  `influence`. Every caller reads the matrix only after `_moments` returns: `_centre`,
  `_whole_block_total`, `_chunked_block_total`, `_residual_block`, `_influence_at`. No view is
  taken before the call and read after. `_Moments` holds fresh arrays only. `smd`,
  `_smd_null_draws` (the draw batches), `default_draws`, `forced_seconds` and `_band_omission`
  never call `_moments`. Nothing in `_balance_bands` or the point path runs threads on a layout.
  The layout is local to the call and is not stored in `Bands`.
- **In-place ufuncs.** `np.subtract(matrix, mean, out=matrix)` with an identical in/out operand is
  elementwise, with no temporary (numpy's exact-overlap rule), and equals `matrix - mean`.
  `np.square(out=)` matches as well.
- **gemv alignment** (`align.py`). `w @ B` with B copied at 8 byte offsets (0 to 56 mod 64)
  at 3,000 x 1,090, 20,000 x 1,090 and 100,000 x 300 differs from the unshifted product in 0
  elements, at 1 thread and at default threads (scipy-openblas 0.3.34, SkylakeX kernel). So the
  product over `matrix` does not depend on alignment, and neither did `deviation`'s. On other
  kernels, the in-process oracle would catch it.
- **Exceptions.** A zero arm total raises at `effective = total - square / total`, before the
  `try`, so the matrix is untouched. An error in subtract, square or the gemv is followed by a
  refill. A failing refill propagates out of a call whose layout is discarded.
- **Clustered and design paths, repeated calls.** Each `null_form` or `design_form` call
  restores the table after each arm, so repeats are idempotent. The over-time layouts
  (`_balance_time_bands.py:222`) and the studies' direct `layout()` calls pass no `refill` and
  run main's branch verbatim.
- **Measured.** `oracle2.py` covers 10 fits x {default, `draws=0`, `functions=`}: a
  missing-treatment and categorical fit, a clustered fit, three-arm ATE, ATT and ATC, a
  12,000-row three-arm fit, a replicate design, matched and unmatched case-control, and a direct
  Riesz fit. Head and main are byte-identical in all 30 cells, and `data.covariates` is unchanged
  after every call. A mutant refill that skips `- centre` changes all 16 band-carrying cells.
  The `draws=0` and band-omitted cells cannot see it, because no `null_form` runs there.

## Major

**MA1. The spread pass refills 9 times for a three-arm ATE where 3 give the same bits.**

- `_moments`' per-arm block (`weighted = np.where(treatment == arm, base, 0)`, then `total`,
  `square`, `mean` and `variance`) does not depend on the contrast. A three-arm ATE has three
  contrasts, each with `spread = every`, so each arm's mean and variance is computed three
  times. `mom3.py` checks that the three copies are byte-equal. A three-arm ATT recomputes the
  focal arm once per contrast (2 refills where 1 suffices).
- Computing each arm's moments once per `null_form` or `design_form` call reuses identical
  results, so it is bitwise by construction. It cuts the refills from 9 to 3, and also cuts the
  subtract, square and gemv passes by the same factor.
- Measured at n = 30,000 x 1,090 (`mom3.py`, `_moments` for the three contrasts): main's route
  0.85 s, the head's refill route 2.24 s. That is +1.4 s, about +4.6 s at 100k by linear
  scaling, and is exactly the "refill cost" risk section 6b names. Cached, the refill route
  costs about one third of that.
- "Best on merits" requires this. Fold it into item 5 and the section 6b risk, and add an
  oracle cell that counts refills (3 for a three-arm ATE, 1 for a three-arm ATT, 2 for a binary
  ATE).

**MA2. Section 7 cannot close the row as written.**

- The scope's evidence list (`scope.md`: C1, C2, C3, C5, C6, C7, C9, C10, C11, C12, C13, C14)
  has two items with no row:
  - **C7** (`sample_limit` duplicate check). X172 measured it: 0.68 designs at R0, passes.
  - **C13** (`learners()` refit multipliers). It has no evidence and no disposition, not even
    "another row's".
- The C6 row ("refute noise and subset draws") still lacks what review 1 M4(b) and M4(c) asked
  for. It should cite X172 R0-rcc (3.10 vs 2.22 designs), X173 for plasmode and reassignment,
  and X174 for longitudinal. It should also state the decision at the motivating size: one copy
  of X per noise draw at 1M x 500, which the scope's own candidate fix would remove, kept
  because it is under the thresholds at the reference size.
- **C11 and C12 get "a 100k x 300 cell before the row closes"**, with no cell spec (which refuter
  calls, which draws, which learner level, which harness) and no pass rule. Section 5's own
  principle (fix the rule before measuring) applies. Name the cell and the thresholds now:
  X172's 8 designs / 3 GB at the reference size, and 8 GB at 1M, or whichever applies. Also say
  what happens on a miss: a part 5, or fixes inside this row.
- **One criterion for the row** (review 1 M4(a), still open). C2 is moved to part 4 on a 1M
  extrapolation against the 8 GB line. Apply the same yardstick to this part's head and state
  it:
  - Table at 1.25 copies: about 3.6 GB at 1M x 100 (passes), and about 10.9 GB at 1M x 300
    (fails).
  - Say which reading governs. If it is the p = 300 one, say that the last copy is the price of
    bitwise identity (a zero-copy, column-blocked route changes the gemv bits, section 3), and
    that a contract change is declined or deferred.
- The C2 disposition itself is right. 3.1 GB at 100k x 300 is over the 3 GB line, and streaming
  the plug-in stack is its own design with its own bitwise decision. But `plugin300.out` does
  not record n, p, the commit or the thread setting. Add them (nit).

## Minor

- **mi1. Make the refill's centre the layout's centre by construction.** Item 5 says "the
  `centre` the layout used", but the code recomputes it in `covariate_balance`. That costs an
  extra full gemv (about 0.1 to 0.2 s at 100k x 1,090) and duplicates the formula: an edit to
  `layout`'s centring would silently desynchronise the refill. Two ways to fix it:
  - `layout(..., owned=True, fill=...)` composes `fill(out); out -= centre` with its own centre;
  - or `BalanceLayout` stores `centre`.
  Then delete the copy in `balance.py`.
- **mi2. Item 4's error claim is inaccurate.** "The error raised is the same" is false in review
  1 n2's combined case: a zero-total arm and a zero clipped probability together. Main raised
  `ValueError` from `_checked_clip`; the head raises in the moment pass first. Either call the
  cheap `_checked_clip(lay)` check, or its predicate on `probabilities`, before the moment pass,
  which removes the difference, or state the difference precisely. Remediation row "n2" claims
  it is stated.
- **mi3. Gate mechanics (review 1 m7 is only partly done).**
  - Rev 2 dropped the second memory reading: `tracemalloc` peak, or `ru_maxrss` in a fresh
    subprocess, run separately from the timed runs. The 0.05 s sampler can miss a short
    transient, and a miss favours the head. Name the second reading in the pass rule.
  - Specify the digest as every field of the `CovariateBalance` dataclass, recursively (as
    `oracle2.py`'s `bits`). The long-path digest in `p03_scale.py` lists fields by name, and the
    point table's band fields differ.
  - Say how the harness produces three arms (`data.make("point")` takes no arm count today).
- **mi4. Redundant group passes (best on merits, bitwise).**
  - `plain_in` is `_group_moments(matrix, arm_rows[spec.group], base)`, the same call as the
    arm pass `variances[spec.group]`.
  - For a binary contrast, `plain_out` is likewise the other arm's pass.
  - For the four contrast groups only the means are read, yet `_block_moments` also computes
    and discards a variance.
  - Reusing the arm passes and adding a means-only reduction removes about 2 of the binary
    ATE's 6 passes and half the work of the rest, with identical bits.
- **mi5. The subset refill branch is unreachable through a band-carrying fit.** A missing
  treatment needs `cross_fit=False`, and an in-sample fit's bands are omitted (`IW_IN_SAMPLE`).
  So `rows.all()` is always True when `refill` runs. The oracle's missing-rows fit will not
  reach `column[rows]` in `_refill`. Cover it with the direct refill test, on a layout built
  from a subset of `recorded`, and say so.
- **mi6. Section 6 is still incomplete (review 1 m5).**
  - It omits `tests/studies/_inverse_weight_laws.py` and
    `inverse_weight_calibration_pilot.py`, which call `layout` and `null_form` directly on the
    `refill=None` branch: main's code, unchanged.
  - It omits the notebooks (`docs/examples/*.ipynb` call `covariate_balance`; no refit is
    needed, for the oracle's reason).
  - The m4 witness should also cover a declared function's input, as review 1 asked.

## Nits

- The frozen folder needs only `balance.py` and `_balance_bands.py` from `5535a74b`. A frozen
  `balance_time.py` is never reached by a point fit, and it would import the live
  `_balance_time_bands`, which imports the live `_balance_bands`: a mixed copy. Drop it or say
  why it is there.
- Item 1 is out of step with the code.
  - The covariate path calls `_table_source` and `_fill_table`, not `_table_columns`.
  - `_covariate_columns` survives for `_declared_columns` and
    `test_covariate_balance_bands.py:1030`, not for "the over-time helper": `balance_time`
    does not use it.
- `refill` survives a `dataclasses.replace(lay, matrix=...)`. No code does that today, but a
  future one would refill the wrong shape or rows. Say so in the field's docstring, or check the
  shape in `_moments`.
- Review 1 n3 is still not done: name the `tests/tiers.py` list and the `ci-budget.json` group,
  with an estimate of the oracle's runtime (it includes fits above 8,192 rows).
- Optional: a row-blocked fill (512 rows x all columns) halves the fill from a C-ordered source
  (0.53 to 0.26 s at 30k x 1,090) and changes nothing for an F-ordered one (`refillcost.py`).
  The output bytes are the same either way.
- Review 1's remediation table marks M4 and m7 as done in full; they are partial (MA2, mi3).

## Review 1 remediation, row by row

| # | done? |
| --- | --- |
| M1 | Route adopted and coded, and bitwise (above). No three-arm number given, and the 9-refill cost is avoidable (MA1). |
| M2 | Yes: 1.25 copies, two cells, time no worse, fixed before a head measurement; yardstick reconciled. |
| M3 | Yes, with nit 1 (balance_time). |
| M4 | (a) C2 measured and routed to part 4: yes. The single criterion is still open (MA2). (b) C11/C12 deferred to cells with no rule, and X172/X174 not cited. (c) Not done. |
| m1 | Planned (not yet coded): fine. |
| m2 | Yes. |
| m3 | Yes. |
| m4 | `data.covariates` witness yes; declared-function input no (mi6). |
| m5 | Partial (mi6). |
| m6 | Yes. |
| m7 | Digest and arm count yes; second memory reading no (mi3). |
| n1 | Left, with a reason: acceptable. |
| n2 | Stated incorrectly (mi2). |
| n3 | Not done (nit). |

## What to change for round 3

1. Cache the per-arm spread moments per `null_form`/`design_form` call, and restate item 5's
   cost (MA1).
2. Complete section 7: C7, C13, C6's citations and decision, a cell spec and rule for C11/C12,
   and one stated 1M criterion including this part's own head (MA2).
3. Make the refill's centre come from the layout; fix the error claim; finish the gate
   mechanics (mi1 to mi3).
4. Fold in mi4 to mi6 and the nits.

## Remediation (rev 3; code `cb1dea1f`)

| # | change |
| --- | --- |
| MA1 | Item 7: spread moments once per arm per call (`spreads` in `_moments`, kept by `null_form`, `design_form`, `influence`). |
| MA2 | One criterion for the row (the audit's section 4 lines, incl. 8 GB at 1M x 100) stated in the header; C6, C7, C13 rows with citations; C11 and C12 cells with spec and pass rule fixed now (part 5); the last copy named as the price of identical bits; `plugin300.out` commit and threads stated in section 7. |
| mi1 | Centre stored on the layout (`centre`), the duplicate product removed. |
| mi2 | `check_clipped` runs before the moment pass. |
| mi3 | Fresh-process `ru_maxrss` second reading; digest over every field; three-arm construction stated. |
| mi4 | Item 8: arm moments reused, means-only passes. |
| mi5 | Direct `_refill` test with partial rows. |
| mi6 | Section 6 lists the other callers and the notebooks. |
| nits | Frozen `balance_time.py` dropped; item 1 matches the code; `refill` and `replace` noted; tier and budget named; row-block fill left (a time-only gain, not needed for the gate); review 1 remediation rows M4 and m7 completed here. |
