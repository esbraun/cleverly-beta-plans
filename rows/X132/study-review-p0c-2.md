# Study design review 2: pilot P0-C (X132 Part C), at tmle 24984088

**Verdict: queue after fixes.** There are 2 blockers, 3 should-fix findings and 4 nits. All
fixes from the first review hold except one. The B1 fix's new `family-wise all` stop gate is
vacuous. A new finding also voids the CL decision: every `cl-ref` candidate fails because of
the end-of-follow-up censoring step at day 30, and that step enters no weight. With it removed,
the endpoint redraw matches the exact redraw. Neither blocker changes a seed. Blocker 1 needs a
decision on the member's steps first, which may be a library change. Blocker 2 changes
`summarize()` only.

What I read: the diff c604abf4..24984088 of the pilot, the law module and the design test; plan C
rev C6 2.2-2.4, 5.2 and its remediation table; `survival/_step_runs.py`,
`survival/longitudinal.py:_step_runs`, `sensitivity/_balance_time_ipcw.py` (`usable`, the
family) and `_balance_time_bands.py` (family, `e_min`); and the smoke summary at 24984088
(`/tmp/claude-0/p0c-smoke/m`). The probes ran on scratch seeds 11 and 12, never on `x132-p0c`.
They are deleted after this review.

## First-review findings

| finding | fix in 24984088 | holds? |
| --- | --- | --- |
| B1 band gate too loose | per-kind ceiling `1.5 x 0.05 k/m` per key; confounding recorded; `all` stop gate over confounding plus gated kinds | **per-kind part holds; the `all` gate does not (blocker 2)** |
| B2 CL ratio band | size under the exact null, mean over regimes, in `[0.4, 1.5] x 0.05/m` | the gate form holds; **the cell it reads is dominated by the day-30 step (blocker 1)** |
| S1 stop list | `role` per gate; `stop` lists failed stop gates | holds: no stop gate is expected red; smoke shows `timing family size` [5] passing |
| S2 plan vs harness | rev C6 5.2 rewritten; `cs-heavy endpoint family-wise` added | holds: code and table agree on R, roles and fallbacks |
| S3 tied timing | `tied=False` for `time-*` | holds: 1.9e6 pairs at n 2,000, 4.76e7 at 10,000 (above the cap) |
| S4 max hazard | `max_hazard`, paired exact-endpoint p summary | holds (0.15-0.17 in smoke) |
| S5 vacuous family check | `timing family size` stop gate | holds |
| n1-n3 | docstring "median"; brief wording; `missing` per member | hold (see nit 1) |

Per-kind band gates (exact binomial sums, R = 10,000, 99% Clopper-Pearson upper bound against
the ceiling). The pass probability is shown for each true rate as a multiple of the share:

| kind | share | ceiling | at 0.6x | at 1x | at 1.5x | at 2x |
| --- | --- | --- | --- | --- | --- | --- |
| joint (9/30) | 0.015 | 0.0225 | 1.000 | 0.9993 | 0.009 | 0.000 |
| censoring (18/30) | 0.030 | 0.045 | 1.000 | 1.000 | 0.009 | 0.000 |
| confounding (3/30), recorded | 0.005 | 0.0075 | 1.000 | 0.785 | 0.009 | 0.000 |

The share is averaged over keys from each key's `tested` and `family`, so varying counts are
handled. Both gated kinds pass at their share and fail at 1.5x it. The power at 2x is 1.

## Blockers

### 1. The CL decision is made by the administrative-censoring step at the last target time, a step no weight uses

- **Evidence:**
  - `cl-ref` records `max_hazard` 0.992-0.998 per regime in the smoke.
  - I patched `RunRecorder._steps` to log every kept step with `lambda > 0.9` (`clh2.py`, seed
    11). All 131 such steps sit at grid time 30.0, and all have exit code 0.
  - Law CT-day ends follow-up on day 30 with no censoring drawn there
    (`continuous_time_longitudinal_law.py:25`). Every unit still at risk is censored at 30, so the
    learned censoring hazard jumps to about 1 there.
  - Day 30 is also the last target time (`TIMES = (10, 20, 30)`). A weight at 30 uses
    `S_c(30-)`, so this step enters no weight.
  - The true daily censoring hazard is about 0.008 x exp(...), and the other steps' median is
    0.008-0.010.
- **What it does to the cell:** `clh3.py` ran `cl_nulls` on the same two fits (m = 16, level
  0.003125, 30,000 draws), first as shipped and then with the steps at the last grid time removed.

  | steps | max hazard | endpoint size under exact null | chi-square size | endpoint / exact null mean |
  | --- | --- | --- | --- | --- |
  | as shipped | 0.987-1.000 | 0.0000 (6/6 regimes) | 0.0020-0.0209 | 2.4-913 |
  | day-30 steps removed | 0.019-0.023 | 0.0025-0.0041 | 0.0028-0.0040 | 1.00-1.01 |

- **The consequence:**
  - As written, the pilot decides `longitudinal above the cap: no_p_value`. The cause is one
    deterministic step outside every weight, not the endpoint form itself. The form matches the
    exact redraw in the regime it was derived for (review C2's limit).
  - The gate fails for the wrong reason. Once the member's step set is settled, `cl-ref`
    (200 fits) has to be rerun.
  - The exact null itself also moves: `exact_q` is 42.9 against 26.7 in one regime.
- **Survival:** the survival member has the same rule in `_censoring_steps` ("steps up to the
  last target time", a censored row's last step at `C_i`). Real data with administrative end at
  the last horizon will carry the same near-1 step. The survival laws here have no administrative
  end, so no `cs-*` gate is affected.
- **Smallest fix (changes the declaration, and plan 2.2/2.4):**
  - The row decides whether a censoring step at or after the last target time belongs to the
    cumulative member. I think it does not: it enters no weight, and with
    `lambda = 1 - 1/(at risk)` it carries no test.
  - Then fix `StepRecorder` and `RunRecorder` in the library (with a nonzero witness: a law with
    an administrative end at the horizon) before queueing.
  - If the row keeps the step, `cl-ref` must instead record the tails both with and without it,
    and 5.2 must say which one decides. Otherwise the CL row decides a property of CT-day's
    follow-up end.

### 2. The band `family-wise all` stop gate is vacuous, and it reads a level that never ships

- **Where:** `_band_gates`, the last loop. Per key it computes
  `any(p["any"][k] for k in ("confounding", *gated))` against 0.075.
- **Implied by the per-kind gates:**
  - A kind enters `gated` only after its rate's upper bound is at most 1.5x its share. The
    confounding share is 0.005 and its true rate is about that (exact redraw).
  - So the `all` rate is at most about 0.005 + 0.0225 + 0.045 = 0.0725 before the bound's
    width. It can fail only when both kinds sit just under their ceilings at once (pass 0.63 at
    1.4x each).
  - In the expected outcome, both kinds `descriptive` (first review's probes: censoring 0.73 and
    0.21, joint 0.061 on `censor`), the gate covers the 3 confounding rows at a share of 0.005
    against 0.075. That passes with probability 1.000 even at 3x the share.
  - The confounding rows ship whatever the decision, and nothing gates them.
- **The wrong level:**
  - The pilot reads `row.finding` at `0.05/30`. In the shipped library, a `descriptive` kind
    leaves the pool (`_balance_time_ipcw.py:388-395`, `extra=(len(pool), ...)`). The shipped
    family is then m' = 3, 12 or 21, and findings are at `0.05/m'`.
  - So the gate's nominal rate over the included rows is `0.05 x m'/30` (0.005 for confounding
    alone), not 0.05, against a 0.075 ceiling. This is the B1 looseness again, on the whole
    family.
- **Smallest fix (changes the declaration; `summarize()` only, no rerun, since each row's `p`
  is stored):** per key, let `m'` be the tested rows of confounding plus the gated kinds, and
  let the finding be `any(row p < 0.05/m')` over those rows. Gate that at 0.075 as the stop gate.
  - Its nominal rate is then 0.05 in every outcome, and with confounding alone it is a real
    gate on the rows that ship.
  - Note in 5.2 that `e_min` depends on the family size, so the shipped eligible set can differ
    slightly. It is recomputed from the stored `p`, not refit.
  - Add a planted-record test in which both kinds fall back and confounding runs at 3x its
    share: the stop gate must fail.

## Should-fix

- **S1. The CL gate averages size over regimes, so one bad regime can hide.** As shipped, the
  chi-square size ranges from 0.0020 to 0.0209 over 6 regimes (6.7x nominal in `rule`, seed 11),
  and the mean is what is gated.
  - Fix: record `_spread(tail / level)` per form. Also gate (declaration) that at most 10% of
    regimes exceed `1.5 x` level.
  - Precision is not the issue: about 600 regimes x 30,000 draws puts the Monte Carlo sd of the
    mean near 0.5% of the level. The exact redraw on the learned fit is the right conditional
    null for a candidate's size.
  - Under blocker 1's fix this probably passes. Without it, it is moot.
- **S2. The timing fits do not record their step hazards.** `cs-heavy` reads the endpoint at a
  largest step hazard of 0.15-0.17, harder than an above-cap fit. The time-10000 fits are the
  only real above-cap fits in the pilot.
  - Fix: add `steps.max_hazard` to `timing_record`, plus its 99th percentile if cheap. Then the
    `cs-heavy` decision can be read against the regime it would ship to.
  - Recorded only, so the declaration is unchanged.
- **S3. The per-kind band gate is held to the Bonferroni bound, not to the kind's null
  family-wise rate.** If the rows of a kind are strongly correlated, for example joint rows at
  nested horizons, the true null rate sits below `0.05 k/m`. A per-row inflation larger than
  1.5x can then pass.
  - Fix: record per row the rate at `0.05/m` (now only at 0.05, `_row_rates`) and the kind's
    rate against its share.
  - Recorded only. Declaration unchanged.

## Nits

1. `cs-heavy` chi-square counts a `None` p-value as no rejection (`p["chi_square"][name] is not
   None and ...`). `_member_rate` counts it as a rejection. Make them agree, and record the
   `missing` count there too.
2. `decisions["survival skip redraw"]` is derived from stop gates, and plan 5.2's table has no
   such decision row. Either drop it, or name it as the stop gates' summary.
3. The design test plants only `band-censor`. Add a two-law case in which a kind passes on one
   law and fails on the other (it must be `descriptive`), plus blocker 2's stop-path test.
4. Run the `timing` part before `survival`, so a failing `timing family size` (`cs-heavy`'s
   level) is seen before 12,500 `cs-heavy` keys are spent. The smoke shows [5] at both n.

## Decision logic against plan 5.2 rev C6

`summarize` matches the table and the role paragraph:

- the compatibility reference is a candidate, and the mediation family-wise gate is a stop gate;
- `cs-ties` family-wise and the cumulative members are stop gates;
- the `cs-heavy` endpoint (per member plus family-wise), then the chi-square (per member), then
  `no_p_value`;
- band kinds are pooled over both laws ("gated" only if both pass);
- CL: endpoint, then chi-square, then `no_p_value`;
- `timing family size` is a stop gate.

Every candidate failure leads to a declared fallback, and every stop failure halts. No expected
red is a stop gate. The two mismatches are not with the plan but with what ships: blocker 1
(which steps the member holds) and blocker 2 (the family after fallback).

Probes: `/tmp/claude-0/p0c-review2/gates.py` (binomial gates), `clh.py`, `clh2.py` and `clh3.py`
(CL step hazards and the day-30 removal). These are deleted after this review.
