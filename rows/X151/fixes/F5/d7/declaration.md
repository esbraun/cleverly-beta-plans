# X151-F5 D7 declaration: the ATT/ATC label floor (X151-F15)

Written 2026-12-10, before any draw of the `x151-f5-d7` stream. `RUN` is unset in
[runner-brief.md](runner-brief.md) until the design review. Eric chose "Fix ATT/ATC floor first":
select an ATT/ATC-specific floor on a fresh run, then run the registered study once with it.

## Question

The registered study's development reading found the cross-fitted ATT just above the floor short:
mix6_noid, ATT6_0.9_noid and SATT0.02_4 cover 2546/2732 = 0.932 at c_lab in [20, 40) (X151-F15).
D7 asks for the smallest floor `F_att` on the pooled ATT/ATC label count
c_lab = (n_t + S_c)^2 / (n_t + Q_c) at which every band above it meets E4 (0.935 per cell, 0.95
pooled). The floor moves the label only. The interval, the count and every other estimand's floor
are unchanged.

## Library (cleverly-tmle 17bbd63c2b, its own commit)

- `ATT_ARM_FLOOR` in `_inference_status`, provisionally `2.0 * ARM_SUPPORT_FLOOR` = 40.
- `_arm_leverage.estimand_floor(name, cross_fit)` returns `max(sparse_arm_floor(cross_fit),
  ATT_ARM_FLOOR)` for `att` and `atc` (with or without a stratum suffix). In-sample fits keep
  F_is = 160, which is larger. Clustered ATT fits read the same floor; they are experimental on
  every estimand anyway (X151-F4).
- Tests pin the constant at 2F and add a mutation control: with the ATT floor at F, an ATT at
  c_lab = 30 loses the label. `docs/technical-reference/inference.md` says the floor is
  provisional and that a selection will choose it.

## Design

- **Cells** ([d7cells.py](d7cells.py), D5's laws and fit settings, truths from
  `../d5/truths.json`). Gated: the 12 cross-fitted unclustered cells whose ATT has D5 mass in
  c_lab [20, 80). Reported, never gated: SATT0.01_3 (X151-F16: 0.924 at c_lab 40-60, which no
  candidate up to 40 reaches), IS_L0.02_noid and IS_S0.03_3 (in-sample, F_is applies), and
  iid_equal100 (the clustered control). 16 cells, 72,000 fits, 4.3 CPU-h, two shards.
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
unerrored fit with an interval, no sparse-arm label at that candidate, and no outranking withheld
status. "Covered" means the truth lies in the shipped corrected interval.

1. **Rule 1' (per cell).** Each gated cell-estimand has the bands [F_att, 2F_att),
   [2F_att, 4F_att), [4F_att, inf) and [F_att, 4F_att/3) on c_lab. Every band with at least 200
   fits is tested with binom.cdf(x, n, 0.935), Holm at 0.01 over the candidate's bands.
2. **Rule 2' (pooled).** The gated cells are pooled per band, merging top-down any band under
   1000. Holm at 0.01 over binom.cdf(x, n, 0.95), and every merged band's CP99 lower end must be at
   least 0.92.
3. **Selection.** The selected floor is the first candidate, in ascending order, that neither rule
   rejects. If no candidate passes, that is rule 6': the provisional 40 stays and the decision goes
   to Eric.
4. **Controls.**
   - The uncorrected interval read through the same rules at the selected candidate must fail.
   - F_att = 20 is the negative control. The forecast below says whether the rules see it.
5. **Rule 4' (filing, reporting only).** Every cell-estimand, whole and per band, at the selected
   floor: binom.cdf against 0.95, one Holm family at 0.05. Reported in-sample bands of at least
   200 fits with a CP99 lower end under 0.92 are flagged for rule 6'.

**Deviations from D5.**

- The pooled merge bar is 1000, not 400. At 400 a band covering exactly 0.95 has a CP99 lower end
  near 0.918, so the CP bar fails it about 40% of the time. The null scenario at F_att = 24 showed
  this before the change.
- The SE-ratio reading is not gated. Only the label moves, and the registered study reports the
  ratio.

## Forecast ([precheck.py](precheck.py), [precheck-output.txt](precheck-output.txt))

The forecast is built on D5's units: 2000 fits per cell, the same laws, another stream. The
predictive scenario draws per-bin coverage from Jeffreys posteriors. The design scenario sets
coverage to 0.932 on [20, 40) and 0.950 elsewhere. The null scenario sets 0.950 everywhere. Each
ran 400 simulations at the declared R.

| scenario | P(pass) at 20 / 24 / 28 / 32 / 40 | P(no candidate passes) |
| --- | --- | --- |
| predictive | about 0.02 / 0.06 / 0.07 / 0.30 / 0.44 | about 0.5 |
| design | 0.00 / 0.00 / 0.08 / 0.49 / 0.99 | 0.00 |
| null | 0.99 / 1.00 / 1.00 / 1.00 / 0.99 | 0.00 |

The pooled boundary band [F_att, 2F_att) holds an expected 12,000 to 31,000 supported fits, far
above the target of 1000. The raw control fails in every simulation.

**The forecast misses the target of a family pass of at least 0.95 at the true-pass candidate.**
D5 shows why. Pooled over the gated cells, the cross-fitted ATT covers 0.942 at c_lab [20, 40),
0.944 at [24, 48), 0.946 at [28, 56), 0.947 at [32, 64), 0.948 at [40, 80) and 0.949 at 48 and
above. That is a smooth gradient, not a step a floor can cut. At these pooled sizes, Holm at 0.01
against 0.95 rejects a true 0.946 to 0.948 often. Halving R moves the failure to the negative
control: at R x 0.5, P(F_att = 20 passes) rises to 0.10 and P(no candidate passes) is still 0.33.
At R x 0.25 they are 0.35 and 0.14. Sizing cannot meet both targets under the pooled rule as
declared.

Exploratory alternatives, which change E4's reading and are not declared:

- **Pooled null at 0.945, a margin of 0.005.** At R x 1, P(pass) at 20 / 32 / 40 is 0.21 / 0.80 /
  0.86, and P(none) is 0.04.
- **Rule 1' alone, with no pooled test.** At R x 1, P(F_att = 20 passes) is 0.52, so the rules do
  not discriminate.

## Questions for the design review

1. **The pooled bar.** The cross-fitted ATT's shortfall against 0.95 is about 0.3 points even far
   above any candidate floor, so no floor makes the pooled 0.95 test pass reliably at these sizes.
   Options:
   - (a) Keep E4 and accept a forecast rule 6' rate of about 0.5.
   - (b) Make the pooled reading a non-inferiority margin, such as 0.945. This changes Eric's E4
     card and needs his decision.
   - (c) Read the pooled bands relative to the bulk band, [4F_att, inf), so the gate tests only
     what a floor can fix, and file the global ATT shortfall as its own finding.

   Recommendation: (c), or (b) with Eric. Either one beats tuning R until the test stops seeing
   the shortfall.
2. **Whether R should shrink.** The declared R serves the negative control. Under (b) or (c) it
   may be reduced. The precheck re-sizes with `--scale`.
3. **The in-sample analogue.** The D5 in-sample ATT covers 0.956 at [160, 320) and 0.945 at 320
   and above. D7 reports it and does not gate it. No ATT analogue of F_is is proposed.
4. **SATT0.01_3 (X151-F16).** It is short at c_lab 40-60. No candidate fixes it, so it is
   reported, not gated. Should the steep-tail family be excluded from the ATT claim instead?
5. **Clustered ATT.** No near-floor clustered ATT cell is gated, because the clustered ATT is
   experimental by X151-F4. Only iid_equal100 is reported.
6. **The registered study.** Its `RUN` (cleverly-tmle d1832abbdb) predates `ATT_ARM_FLOOR`. After
   D7, the library constant is set to the selected floor, and the registered study is re-pinned
   and runs once. The provisional 40 already changes ATT labels on the branch.
