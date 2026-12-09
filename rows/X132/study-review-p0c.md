# Study design review: pilot P0-C (X132 Part C), at tmle c604abf4

**Verdict: queue after fixes.** There are 2 blockers, 5 should-fix findings and 3 nits. Both
blockers are changes to `summarize()` and the records. Neither changes a law or a seed, and
neither adds much run time. Without the fixes, two decisions can come out right on the gates and
still be wrong: the joint band rows can be shipped as `gated`, and the continuous-longitudinal
(CL) above-cap form can be shipped as `chi_square`.

What I read:

- Pilot code: `tests/studies/inverse_weight_calibration_families_pilot.py`,
  `tests/studies/_inverse_weight_families_laws.py` and
  `tests/unit/test_inverse_weight_calibration_families_design.py`.
- Shipped code: `validation/_weight_survival.py`, `_weight_cl.py`, `_weight_calibration.py`
  (`draw_plan`, `redraw_finding`), `survival/engine.py` (tie rule `:12-16`, retention `:1814-1827`,
  record docs `:325-380`), `sensitivity/_balance_time_ipcw.py`, `balance_time.py`, and the static
  mediation law's `h1`.
- Plans: plan C rev C5 sections 2.1-2.4 and 5.2, and impl-review-C.

The probes are in `/tmp/claude-0/p0c-review` and are deleted after this review. Every probe ran on
its own scratch seeds, never on `x132-p0c`.

## Gated cells

"Pass" is the probability that the cell passes when its reference is correct. "Power" is the
probability that it fails when the reference sits at 2 alpha or at 0.3 alpha. Exact binomial
sums over the Clopper-Pearson gates, `/tmp/.../gates.py`.

| gated cell | R | level / gate | pass | power at 2a / 0.3a | smallest cell |
| --- | --- | --- | --- | --- | --- |
| med-S family-wise (18 members) | 10,000 | upper <= 0.075 | 1.000 at 0.05 (0.94 at 0.065) | fails w.p. 0.67 at 0.07, 1.0 at >= 0.075 | n 2,000, df 10 per member |
| med-S `compatibility[0]` (the only compatibility member) | 10,000 | 0.0125, [0.4, 1.5] | 0.997 | 1.000 / 1.000 | df 10 |
| cs-ties family-wise (m = 4) | 10,000 | upper <= 0.075 | 1.000 | as med-S | ~117k pairs, df 10 |
| cs-ties `cumulative[control]`, `[treated]` | 10,000 each | 0.0125 (redraw size 25/2001) | 0.997 each, 0.994 both | 1.000 / 1.000 | df 10 |
| cs-heavy endpoint `cumulative[*]` (tail gate) | 12,500 each | 0.01 = 0.05/5 (size 20/2001) | 0.997 each, 0.994 both | 1.000 / 1.000 (0.990 at 1.5a) | ~166k pairs, df 10 |
| band-floor / band-censor family-wise per kind (3 kinds x 2 laws) | 10,000 | upper <= 0.075 | 1.000 | **joint: fails only above ~4.3x its share (B1)** | family 30: confounding 3, joint 9, censoring 18 rows |
| cl-ref endpoint quantile ratio | 200 fits x regimes | ratio in [0.9, 1.25] on >= 90% | ~1.0 (MC sd of the ratio 1.5-2.3%) | **CL_LOW = 0.9 passes 1.6-3.3x anti-conservative (B2)** | n 1,000, 30,000 draws |

If every reference is correct, the chance of at least one false red is about 1 - 0.997 x 0.994 x
0.994 ≈ **0.015**, taken over the compatibility gate, the cs-ties pair and the cs-heavy pair. The
family-wise cells contribute less than 1e-3. With the B1 fix's six added cells (two overall
family-wise gates and four per-kind ceilings, each 0.999 or better) it is about 0.02.

Expected reds, which are not false reds:

- **Censoring band rows.** Probe `probe_bandz.py` ran the oracle record through `_continuous` on
  120 draws of each law. The censoring kind's family-wise rate is 87/120 = 0.73 on `censor` and
  38/180 = 0.21 on `floor`. Its share is 0.03. So `band form, censoring rows` will come out
  `descriptive`.
- **CL endpoint.** The smoke measured a null mean 3-4x the exact redraw's, so the endpoint gate
  will fail `CL_HIGH`.

Both reds land in `stop` (see S1).

## Checks, in brief

1. **Law.**
   - I recomputed the crude censoring hazard independently: 2,000,000 latent pairs, `h` from
     `cs_law.rates`, the heavy law's `c`, and the engine's rule (event first; the event row leaves
     the censoring risk set). The empirical per-cell hazard against `lambda` gives z = -1.93,
     -1.39 and 1.69 at cells 1, 5 and 20.
   - Retention: `before = targets - 1` cells is `S_c(t_k^-)`, which matches `engine.py:1818`
     (`retention_before` shifts the inclusive cumprod by one). `HORIZONS` 0.46, 1.12 and 2.32 sit
     on exact cell multiples (23, 56, 116).
   - On all four laws and 4 draws each, the grid has no gaps, so each step's hazard is one
     cell's `lambda`.
   - Mediation: `h1` is the Bayes posterior of `g` and `M | A` (`_mediation_static_law.py:146-151`),
     so `E[h(a*|M,W)|W] = g(a*|W)` holds exactly.
   - Positivity: the smallest own-arm `pi` is 0.0027-0.009 on heavy and 0.003-0.019 on floor,
     while `pi S_c` is floored. Per-member df is 10 throughout.
   - The law is sound.
2. **Controls.** The reference and tail gates reject at 2 alpha and at 0.3 alpha with probability
   1.000, and at the 1.5x and 0.4x edges with probability 0.99. The weak controls are B1 and B2.
3. **Sizes.** n is 2,000 or 4,000, there are about 75k-170k pairs per fit, df is 10 on every
   member, and the band family is 30 rows. Nothing is short.
4. **Pass probability.** See the table.
5. **Something to measure.**
   - The floor binds in `band-floor`. Over 30 draws, the median of the largest joint floored
     share is 0.042, and 3% of draws exceed 0.05 (that row is then dropped).
   - `cs-heavy` exercises the endpoint path: dropping `omega` switches the reference to
     `endpoint_redraw` (checked).
   - The timing groups cannot cross the cap (S3).
6. **Decisions and seeds.**
   - Seeds: `sample_seed` and `fit_seed` have separate labels and include the stream and the
     group, and the smoke stream is separate.
   - `cs-heavy` reads `exact` and `endpoint` with the same seed, which pairs them (good).
   - The `cl-ref` and band rules have the flaws in B1 and B2. The `cs-heavy` rule and its fallback
     are sound.
7. **Declaration.** It is not yet complete (S1, S2).
8. **Nuisances.** No cell gates or labels a learner. `cl-ref` uses learned fits only to hold two
   reference forms side by side, and timing is recorded only.

## Blockers

### B1. The per-kind band gate at 0.075 cannot fail the joint rows until they run at about 4x their share, and no gate covers the whole band family

- **Where:** pilot `:664-680`. Each kind gets `_family_gate` (upper <= 0.075) on "any finding
  of this kind".
- **Why the gate is too loose:**
  - The band family has 30 rows: 3 confounding, 9 joint and 18 censoring (probe `probe_band.py`,
    12 draws on the `floor` and `censor` laws).
  - Under a correct reference, the joint kind's Bonferroni rate is at most 9/30 x 0.05 = 0.015.
  - The 0.075 gate passes a joint rate of 0.061 with probability 0.9994. That is 4x the joint
    share.
- **This is not hypothetical:**
  - On the `censor` law, oracle records over 180 draws gave a joint family-wise rate of
    11/180 = 0.061 (95% CI 0.031-0.107).
  - The per-row rate of `|z| > 3.14` at horizon 2.32 is 0.025 (n = 360).
  - The pilot as written would therefore very likely decide `band form, joint rows: gated`, on a
    law where those rows run at about 4x nominal.
  - On `floor` the joint rate is 3/180 = 0.017, close to its share.
- **No gate on the whole family:** no gate reads "any finding in the band family", which is the
  plan's family-wise unit (5.2: "family-wise over the band family"). Per-kind passes can add up
  to an overall family-wise rate of 0.1 or more unseen.
- **Smallest fix (changes the declaration):**
  - Add `"{group} family-wise all"` (any finding over all rows, upper <= 0.075).
  - Gate each of the joint and censoring kinds against its own Bonferroni share: upper <=
    1.5 x 0.05 x k_kind / m, with `k_kind` and `m` read from each record. Pass probability at the
    share is 0.9993 for joint (ceiling 0.0225) and 1.000 for censoring (0.045); power at 2x the
    share is 1.000.
  - Record confounding only. Its 3-row ceiling of 0.0075 passes only with probability 0.785 at
    its share, and it is Part A's exact redraw.
  - Record the family size per key so the share is computed per key.

### B2. `cl-ref` passes a reference that is 1.6-3.3x anti-conservative, and `chi_square` is the form the rule will reach

- **Where:** pilot `:517-520` (`CL_LOW = 0.9`, `CL_SHARE = 0.10`) and `:682-710`.
- **What a 0.9 ratio means:** at m = 16 (q = 1 - 0.003125), a candidate whose upper quantile is
  0.9 times the exact redraw's has size, relative to nominal:

  | df | size / nominal at ratio 0.9 |
  | --- | --- |
  | 1 | 1.62x |
  | 3 | 1.91x |
  | 5 | 2.12x |
  | 10 | about 2.5x |
  | 20 | 3.32x |

  A 1.5x size needs a ratio of 0.92-0.97.
- **The rule will reach `chi_square`:** the smoke shows the endpoint quantile far above the exact
  one, so endpoint fails `CL_HIGH` and the decision passes to `chi_square`. Review B2 measured
  the chi-square at 1.76x nominal at 0.0025, which is exactly the region this band lets through.
  `CL_SHARE` also lets 10% of regimes sit anywhere.
- **The ratio's noise is small:** the Monte Carlo sd of the ratio is 1.5% at df 10 and 2.3% at
  df 3 (400 regimes, 30,000 draws each, `clnoise.py`). So the band, not the noise, is what is
  loose.
- **Smallest fix (changes the declaration):**
  - In `cl_nulls`, also record `exact_tail_at[form] = mean(exact_drawn >= form_q)`: the size the
    candidate would have under the exact null.
  - Gate the mean over the tested regimes against the tail gate's bounds, [0.4, 1.5] x
    0.05/m. With about 400 regimes x 30,000 draws, each with about 94 expected exceedances, this
    is precise.
  - Keep the ratio recorded.
- **Also missing:** the plan's CL row is "tail gate; family-wise, R = 2000 m". The pilot replaces
  it with this conditional comparison and has no CL family-wise cell. Declare that deviation in
  plan C 5.2 (see S2).

## Should-fix

- **S1. `stop` is guaranteed non-empty and means nothing.**
  - `:720` lists every failed gate. The CL endpoint gate (expected to fail), the censoring
    per-kind gates (0.73 and 0.21 in the probes) and the survival endpoint gates (on fallback)
    all land there, even when the decision falls back as designed.
  - Fix (declaration): split the gates in two.
    - *Candidate gates* decide a form. Their failure is a decision.
    - *Stop gates* are med-S family-wise, cs-ties family-wise and members, and the new band
      `all` gates. Their failure halts the declared study.
  - Write in the P0-C brief what each outcome does before the run. No P0-C brief exists yet
    in `rows/X132/`.
- **S2. Plan 5.2 differs from the harness and the plan has not been revised.**
  - `cs-heavy` uses R = 2,500 m, not 2,000 m.
  - The CL row's gate is a reference comparison on 200 learned fits, not a tail gate (B2).
  - `cs-heavy` has no family-wise gate, though 5.2 lists "tail gate; family-wise". Fix: add
    `cs-heavy family-wise` from the endpoint reading's members (`any` over `endpoint`) as a
    candidate gate for `endpoint`.
  - Fix: plan rev C6, or the brief, names these deviations. This changes the declaration.
- **S3. The timing groups cannot measure the share above `PAIR_CAP`.**
  - `time-*` draws law `ties`, whose times sit on 116 cells, so pairs are at most about
    116 n: 1.2e6 at n = 10,000, far below the cap of 1e7. "Share above the cap" is 0 by
    construction, and the above-cap timing is never taken.
  - Fix: time on untied times (law CS's continuous times, or `CELL` -> 0 for those groups).
    The cost is 6 fits. Recorded only, so the declaration is unchanged.
- **S4. `cs-heavy` does not record the largest step hazard**, which plan 2.2 requires ("with the
  maximum step hazard recorded").
  - Probe: `max_hazard` is 0.14-0.19 per draw on `heavy` (n = 4,000, 4 draws). That is the
    regime where review C2 measured a variance ratio of 1.085, harder than the real above-cap
    regime of about 1/n step hazards.
  - Fix: add `steps.max_hazard` to the payload, and a paired exact-vs-endpoint p-value summary
    (both are stored).
  - Without it, a pass or fail cannot be read against the hazard. Declaration unchanged.
- **S5. The `cs-heavy` family check is vacuous.**
  - `families == [CS_FAMILY]` (`:641`) is always true, because the reading is built with
    `slopes = CS_FAMILY - 4`.
  - The learned family's size `CS_FAMILY = 5` is checked only as a recorded list of the timing
    fits.
  - Fix: gate (or at least assert in `summarize`) that `recorded["timing family sizes"] == [5]`,
    since the tail level 0.01 rests on it. Declaration: one line.

## Nits

- **n1.** The heavy law's 99th-percentile weight was 45.6, 58.4, 43.0, 72.0, 74.8, 47.6, 51.9 and
  86.8 over 8 draws. It is "over 50" only in the median (the design test checks the median of 5).
  Either say "median above 50" in the docstring, or move `omega` or `alpha` slightly.
- **n2.** The context says `cs-heavy` uses learned fits. The code uses the oracle record with the
  learned family's size (`:208-211`). The docstring is right; fix the brief's wording.
- **n3.** In `_member_rate`, a `None` p-value counts as a rejection (`:556`). That is fine, but
  record the count of `None` per member so a nonzero count is visible.

## Smoke and cost

Cost is unchanged by the fixes, apart from about 6 extra timing fits (S3). B2's fix adds one
comparison per form to `cl_nulls` and no draws.
