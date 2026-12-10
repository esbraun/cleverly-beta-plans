# X151-F5 D7 declaration: the ATT/ATC label floor (X151-F15)

Written 2026-12-10, before any draw of the `x151-f5-d7` stream, and amended the same day after
the Opus design review (plan rev 5.5). `RUN` is unset in [runner-brief.md](runner-brief.md) until
the confirming review. Eric chose "Fix ATT/ATC floor first": select an ATT/ATC-specific floor on a
fresh run, then run the registered study once with it.

## Question

The registered study's development reading found the cross-fitted ATT just above the floor short:
mix6_noid, ATT6_0.9_noid and SATT0.02_4 cover 2546/2732 = 0.932 at c_lab in [20, 40) (X151-F15).
D7 asks for the smallest floor `F_att` on the pooled ATT/ATC label count
c_lab = (n_t + S_c)^2 / (n_t + Q_c) at which every band above it meets E4 (0.935 per cell, 0.95
pooled, the pooled bar read as a non-inferiority null of 0.945, Eric's choice; see "Rules"). The
floor moves the label only. The interval, the count and every other estimand's floor are
unchanged.

## Library (cleverly-tmle 17bbd63c2b, its own commit)

- `ATT_ARM_FLOOR` in `_inference_status`, provisionally `2.0 * ARM_SUPPORT_FLOOR` = 40.
- `_arm_leverage.estimand_floor(name, cross_fit)` returns `max(sparse_arm_floor(cross_fit),
  ATT_ARM_FLOOR)` for `att` and `atc` (with or without a stratum suffix). In-sample fits keep
  F_is = 160, which is larger. Clustered ATT fits read the same floor; they are experimental on
  every estimand anyway (X151-F4). That clustered floor is inherited, not validated: D7 gates no
  clustered cell, and `docs/technical-reference/inference.md` says so (cleverly-tmle 9029c60e).
- **ATC by symmetry.** The ATC is the ATT with the arms swapped. Under symmetric propensity
  bounds, the ATC on arm-flipped data (a -> 1 - a, p1 -> 1 - p1) has the same factor count,
  label count and label as the ATT on the original data. cleverly-tmle 9029c60e witnesses it in
  `tests/unit/test_arm_leverage.py::test_the_atc_on_arm_flipped_data_reads_as_the_att`: the
  counts match, the unflipped ATC differs, and with the floor patched to F the ATC loses the
  label. D7 therefore measures ATT laws only, and the selected floor applies to both. The gated
  cells' estimands are ATT; an ATC in them would be read the same way.
- Tests pin the constant at 2F and add a mutation control: with the ATT floor at F, an ATT at
  c_lab = 30 loses the label. `docs/technical-reference/inference.md` says the floor is
  provisional and that a selection will choose it.

## Design

- **Cells** ([d7cells.py](d7cells.py), D5's laws and fit settings, truths from
  `../d5/truths.json`). Gated: the 12 cross-fitted unclustered cells whose ATT has D5 mass in
  c_lab [20, 80). Reported, never gated: SATT0.01_3 (X151-F16: 0.924 at c_lab 40-60, which no
  candidate up to 40 reaches), IS_L0.02_noid and IS_S0.03_3 (in-sample, F_is applies), and
  iid_equal100 (the clustered control). R is BASE_R = 2400 times a weight per gated cell (R 2400
  to 6000), 2000 to 4000 per reported cell, units of 400. 16 cells, 49,600 fits, 2.9 CPU-h, two
  shards ("Forecast" gives the sizing).
- **Fits** ([d7.py](d7.py)). Each replicate is fitted once at the library defaults. The call to
  `with_arm_leverage` is recorded, and each candidate F_att in (20, 24, 28, 32, 40) is formed by
  calling the library's own `with_arm_leverage` again with `ATT_ARM_FLOOR` set to it. Parity
  checks per row: the interval equals the shipped one at every candidate, the label at each
  candidate is set exactly where c_lab < max(floor, F_att) unless a withheld status outranks it,
  no other estimand's label moves, and candidate 40 equals the shipped label.
- **Seeds.** `d3.rep_seeds` with entropy crc32("x151-f5-d7"). The smoke stream is
  `x151-f5-d7-smoke`.

## Rules ([d7_select.py](d7_select.py))

These follow D5's rules 1' and 2' (`../d5/d5_select.py`) at each candidate. "Supported" means an
unerrored fit with no sparse-arm label at that candidate and no outranking withheld status.
"Covered" means the truth lies in the shipped corrected interval. A supported fit without an
interval counts as not covered. The supported share of the gated ATT/ATC rows is reported per
candidate.

1. **Rule 1' (per cell).** Each gated cell-estimand has the bands [F_att, 2F_att),
   [2F_att, 4F_att), [4F_att, inf) and [F_att, 4F_att/3) on c_lab. Every band with at least 200
   fits is tested with binom.cdf(x, n, 0.935), Holm at 0.01 over the candidate's bands.
2. **Rule 2' (pooled).** The gated cells are pooled per band, merging top-down any band under
   1000. Holm at 0.01 over binom.cdf(x, n, POOL_NULL), and every merged band's CP99 lower end must
   be at least 0.92. `POOL_NULL` = 0.945: a non-inferiority margin of 0.005 under E4's 0.95.
   Eric chose it on 2026-12-10 at 17:53Z (card cmsg_01SGEzGjUnRawkmyRzYxJfL9GoQZKRHr6HH27NDKXTHu46,
   "Use 0.945 (within 0.005)"), keeping Holm at 0.01, the per-cell 0.935 and CP99 >= 0.92.
   `d7_select.py --pool-null` refuses any other value except with `--smoke`.
3. **Selection (monotone).** The selected floor is the smallest candidate that passes together
   with every larger candidate. A floor that passes while a larger one fails is not selected,
   since the claim is that every band above the floor meets E4. If 40 fails, no candidate is
   selected: that is rule 6', the provisional 40 stays, and the decision goes to Eric.
4. **Validity.** The verdict JSON (`result/select-<key>.json`) carries `valid` and
   `invalid_reasons`, and stores every control. An invalid verdict selects nothing. It is invalid
   if any of these holds:
   - The raw control does not fail. It is the uncorrected interval read through the same rules
     at the selected candidate (at 40 under rule 6'). It is the negative control: it shows the
     rules can see a known undercoverage. No candidate is required to fail; the earlier "F_att =
     20 is the negative control" is withdrawn, because 20 may truly pass.
   - An in-sample flag fires: a reported in-sample band of at least 200 fits whose CP99 lower end
     is under 0.92. The flag can fire by chance on a band that meets the bar. In D5 the one
     in-sample band this rule can test, IS_S0.03_3 at c_lab >= 320, read 1814 fits at 0.9476;
     at that size and coverage the exact chance that its CP99 lower end falls under 0.92 is about
     1.8%. Its [160, 320) band held 151 fits in D5, under 200, so it is not tested. An invalid
     verdict from this flag alone is therefore about a 2% event under the plausible truth, and it
     is reported as such, not re-run.
   - The error flag fires: more than 0.005 of the gated ATT/ATC rows carry an error, or lack an
     interval without an outranking status.
   The label parity is checked per row by d7.py, and the selection refuses any row with a
   violation.
5. **Rule 4' (filing, reporting only).** Every cell-estimand, whole and per band, at the selected
   floor (40 under rule 6'): binom.cdf against 0.95, one Holm family at 0.05.

**Deviations from D5.**

- The pooled merge bar is 1000, not 400. At 400 a band covering exactly 0.95 has a CP99 lower end
  near 0.918, so the CP bar fails it about 40% of the time. The null scenario at F_att = 24 showed
  this before the change.
- The pooled null is 0.945, not 0.95 (rule 2', Eric's choice).
- The SE-ratio reading is not gated. Only the label moves, and the registered study reports the
  ratio.

## Forecast ([precheck.py](precheck.py), [precheck-output.txt](precheck-output.txt))

The forecast is built on D5's units: 2000 fits per cell, the same laws, another stream. A c_lab
bin with fewer than 200 D5 fits takes its cell's pooled count. Four scenarios, 400 simulations
each at the declared R, rule 2' at 0.945:

- **predictive:** per-bin coverage drawn from Jeffreys posteriors of D5's counts. This is the
  forecast.
- **plausible:** D5's point coverage per bin, raised to 0.935 where it is under it (the
  max(bar, c_hat) of the project's R rule). This is the sizing truth.
- **design (a stress test, not a gate):** 0.932 on [20, 40) and 0.950 elsewhere. No outcome of
  it is required.
- **null:** 0.950 everywhere.

**Sizing.** The plausible true candidate is F* = 28. It is the smallest candidate whose D5 pooled
boundary band [F, 2F) meets 0.945 (0.9457 against 0.9437 at 24), and the predictive scenario's
most frequent selection. The project's R rule takes the smallest multiple of 400, BASE_R, at which
the family pass at F* (28, 32 and 40 all pass) is at least 0.95 in the plausible scenario.
The family pass is not monotone in R: a pooled top band that just crosses 1000 fits stands
alone with few fits and fails the CP bar. So the rule takes the smallest BASE_R from which the
pass stays at least 0.95 over the grid to 6000. That is 2400 (0.985; 2000 reads 0.945, and 400
and 800 pass only because their bands are too small to test).

**Budget shift.** The weights move replicates from mix6_noid and ATT6_0.9_noid (10000 each, 1.5x
now) to SATT0.02_4 (2.5x) and the two ATT15 laws (2x). SATT0.02_4 holds 0.85 of its ATT in
c_lab [20, 40), against about 0.17 for mix6 and ATT6, and ATT15 carries the residual below. Under
the old weights the same rule gives BASE_R 3200 (59,600 fits; exploratory, 300 simulations); the
new ones give 49,600 fits.

| scenario | P(pass) at 20 / 24 / 28 / 32 / 40 | P(family pass) at the same | P(selected) at the same | P(rule 6') |
| --- | --- | --- | --- | --- |
| predictive | 0.26 / 0.41 / 0.70 / 0.85 / 0.80 | 0.19 / 0.32 / 0.57 / 0.73 / 0.80 | 0.19 / 0.13 / 0.26 / 0.16 / 0.07 | 0.21 |
| plausible | 0.89 / 0.96 / 0.995 / 0.998 / 0.99 | 0.88 / 0.95 / 0.985 / 0.99 / 0.99 | 0.88 / 0.07 / 0.03 / 0.005 / 0.00 | 0.01 |
| design (stress) | 0.01 / 0.46 / 0.93 / 0.995 / 1.00 | the same | 0.01 / 0.46 / 0.47 / 0.07 / 0.005 | 0.00 |
| null | 1.00 at every candidate | 1.00 | 1.00 at 20 | 0.00 |

The raw control fails in at least 0.998 of predictive draws at every candidate. The pooled
boundary band holds an expected 9,000 to 22,000 supported fits.

What the forecast says: a selection is likely (0.79), and spread over 20 to 40. The predictive
selects 20 in 0.19 of draws, although D5's pooled [20, 40) reads 0.942: at this R the rules
cannot always tell a true 0.942 from the bar. The design stress test shows the same limit at 24,
whose band mixes the 0.932 stretch with 0.95 above it. Under a pooled null of 0.95 instead, the
predictive rule 6' rate would be 0.65 at this R ([precheck-output.txt](precheck-output.txt), last
block). That block is kept as a labelled sensitivity reading, not a contingency: the null is
0.945.

## Law-specific findings (reported, not gated)

- **X151-F16, the steep tail.** SATT0.01_3 covers 0.924 at c_lab 40-60, which no candidate
  reaches. It is reported.
- **ATT15, a residual of about 0.005 (filed with F16 as a law-specific finding).** In D5,
  ATT15_0.8_noid covers 1832/1948 = 0.9405 at c_lab >= 40, and ATT15_0.85_noid 1430/1519 = 0.9414:
  about 0.005 under the pooled bar of 0.945 across the whole range, not near a floor. No floor
  fixes it. Both cells stay gated (at 0.935 per cell they pass), D7 reports their whole-cell
  coverage under rule 4', and the X151 findings list it next to F16.

## After the run

- **Valid, a candidate selected.** Set `ATT_ARM_FLOOR` in cleverly-tmle `_inference_status` to
  the selected floor (written as a constant with the D7 key in its comment). Update the
  arm-leverage tests' pin and mutation control, and the `inference.md` floor sentence, which then
  names the selection. Re-pin the registered `sparse-arm-support` study at that commit. Its ATT
  pooled reading must test against the same bar as D7's rule 2' (POOL_NULL = 0.945), so the
  registered claim and the selection read one E4. Then run it once. The joint regeneration's
  `RUN` moves to the same commit.
- **Valid, rule 6'.** The provisional 40 stays. The ATT/ATC below 40 stays labelled and
  unclaimed. Eric decides between a larger candidate grid, a law-specific claim, or keeping 40 as
  the shipped floor with the finding filed.
- **Invalid.** Nothing is selected and nothing in the library changes. The reason (raw control,
  in-sample flag, error flag) is diagnosed and reported to Eric. D7 is not re-run on the same
  stream to change the result; a fix needs a new declaration and stream.

## Questions settled by the design review

The Opus review of rev 5.4 answered the six questions as follows.

1. **The pooled bar.** Option (b): the pooled reading is a non-inferiority margin, `POOL_NULL` =
   0.945. Eric chose it (2026-12-10, 17:53Z), so the E4 pooled bar for the ATT/ATC is read as
   non-inferiority to 0.95 with a 0.005 margin, here and in the registered study's ATT reading.
2. **Whether R should shrink.** The F=20 negative control is withdrawn, so R serves only the
   family pass at the plausible true candidate. The precheck re-sizes it: `BASE_R` = 2400, with
   budget moved from mix6 and ATT6 to SATT0.02_4 and ATT15 (see "Forecast").
3. **The in-sample analogue.** It stays reported, not gated. An in-sample band with at least 200
   fits whose CP99 lower end is under 0.92 makes the verdict invalid.
4. **SATT0.01_3 (X151-F16).** It stays reported and is filed under "Law-specific findings", with
   the ATT15 residual.
5. **Clustered ATT.** Unchanged: only iid_equal100 is reported. The docs say the clustered ATT
   floor is inherited and unvalidated (cleverly-tmle 9029c60e).
6. **The registered study.** "After the run" gives the constant change and the re-pin.
