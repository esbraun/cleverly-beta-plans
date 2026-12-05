# X132 Part A plan review 5

**Verdict: amend then implement.**

Plan read: `rows/X132/plan.md` rev 5 at plans commit `51d6a683`. Diff read:
`git diff e5ba8408 51d6a683 -- rows/X132/plan.md`, plus `rows/X132/prototype/bignormal.py`. Code
read at cleverly-tmle `475340fe`. This review is narrow. It covers the review-4 fixes and the text
they touched: 2.7's cost, cap and fallback paragraph, the integer rule, `BALANCE_TAG` and test
31(j), tests 31(f, h, i), P0-h, the reworded learned-score claim, and sections 1.1 item 4, 3, 5.3
CPU, 7 and Q8. Earlier reviews' accepted items stand. Q1 and Q8 are with Eric and are not answered
here.

Counts: **0 blocker, 2 major, 5 minor, 2 nit.**

The scripts are in `rows/X132/review5/`. Each was run with
`/home/user/cleverly-tmle/.venv/bin/python -I <script>`. `clipnormal.py` is `prototype/bignormal.py`
with an optional fixed bound (`argv[5]`). It also prints the largest `|centre|/se` and the clipped
share. `pp5.py` computes the pass probabilities.

## Review-4 findings

| # | finding | status |
| --- | --- | --- |
| 1 | the work cap turns the balance test off on large data | resolved in substance. Above `_WORK_CAP` the call falls back to the null-form normal reference, centred at the plug-in `H0` mean, records `reference = "normal"`, and prints a note. `draws=` forces redraws. P0-h measures the fallback, and the docs and section 3 carry it. The centring is right in theory but no check sees it (new major 1). The fallback has no declared cell (new major 2). The P0 gate's pass probability is low (new minor 3). How the fallback is reported is underspecified (new minor 4) |
| 2 | cost counts contrasts twice | resolved. The cost is `6 · B · n · m` with `m` the rows of the call, and the contrast counts match `balance.py:671-707` |
| 3 | `k_max` and the finding rule use two arithmetics | resolved. I checked `k_max = ceil((B + 1)/(40 m)) − 2` by hand: it is the largest `k` with `40 m (1 + k) < B + 1`, whether or not `(B + 1)/(40 m)` is an integer. For `m = 11`, `B = 3079` it gives `k_max = 5`. Test 31(f) carries that case |
| 4 | test 31(i) runs at the 30 s cap | resolved. `_WORK_CAP` is monkeypatched in 31(i), and 31(h) calls `_smd_null_draws` on arrays with `draws = 40 m` |
| 5 | `BALANCE_TAG` unspecified; 0 aliases the data stream | resolved. The tag is `0x42414C31` ("BAL1"), and test 31(j) is the aliasing test. Its list leaves out two existing four-byte tags (new minor 6) |
| 6 | "conservative" overstates the learned-score measurements | resolved in 1.1 item 4, 2.7, section 7 and Q8. Two prototype figures still say 0.021 (new nit 9) |

## New findings

### 1. major: no check can see the fallback's centre, because at the automatic bound it is about zero

Evidence.

- With no clip, the plug-in centre is exactly zero. For the ATE, replacing `A_i` by `s_i` in
  `Σ (b_i/s_i) A_i X_i / Σ (b_i/s_i) A_i` gives `Σ b_i X_i / Σ b_i`, and the rest's sum gives the
  same value. The ATT's tilted weights cancel the same way. So the centre differs from 0 only through
  the clip. That is the reason it was chosen: 2.7 says the fallback "carries the clip shift", and
  that claim is what licenses the redraw sentence of the clip note.
- On L0 at `n = 10^5` the automatic bound is `5/(sqrt(n) log n) = 0.00137`. A score falls below it
  only when `W1 + W2 < −7`, so no row is clipped. In `review5/clipnormal.py`, the largest `|centre|/se`
  over 300 data sets was 0.006. Centring at the plug-in and centring at 0 both gave 0.0467. P0-h's
  fallback cells, and the prototype figures 2.7 quotes, therefore cannot tell a correct centre from
  a centre of 0.
- Test 31(i) checks "centre equal to the hand plug-in" on "a small fit". On a fit whose bound does
  not bind, the hand plug-in is 0, so the check passes even if the code centres at 0. This is the
  kind of term that vanishes at the truth, which `CLAUDE.md` ("Scientific changes") requires a
  nonzero witness for.
- Where the bound binds, the centre decides the result. With a fixed user bound on L0 at
  `n = 10^5`, `m = 4` (`clipnormal.py`, 300 data sets each):

  | bound | clipped share | largest `|centre|/se` | rate, centred at the plug-in | rate, centred at 0 |
  | --- | --- | --- | --- | --- |
  | automatic (0.00137) | 0.0000 | 0.006 | 0.047 | 0.047 |
  | 0.02 | 0.0053 | 0.63 | 0.047 | 0.060 |
  | 0.05 | 0.0431 | 4.06 | 0.040 | 0.990 |

  The centring is right. Nothing in the plan would show it if the code got it wrong.

Remediation. Add a cell to P0-h (or to the declared cell of major 2): L0 oracle at `n = 10^5`,
`m = 4`, with a fixed bound of 0.05. Its size is gated like the other fallback cells. Add a
centred-at-0 mutation control that must reject in at least 50% of data sets (0.99 here). In test
31(i), run the fallback on a fit with a bound that binds, where the hand plug-in centre is nonzero
by a stated margin. Add a mutation that centres at 0 and changes the band, in the style of 31(d).

### 2. major: the fallback ships under the balance-band grid row with no declared cell and no red-cell reading

Evidence. 5.3 registers grid rows "for point balance bands (B1, B2, B2C, B2L, B3)". Every one of
those cells reads either the redraw reference or the clustered reference at `n = 2000`. The fallback
is a third reference, and it is a shipped path. Its only evidence is the P0-h gate, a pilot read
once before the declaration. The fast suite does not recompute a validation-grid verdict from it.
Review 3's finding 2 was the same gap for the clustered reference, and it was closed with the
declared cell B2C and a red-cell line. The red-cell list has no line for the fallback. The fallback
needs no TMLE fit and costs `O(n m)` per data set, so a declared cell is cheap.

Remediation. Declare `B2N balance_size_large` in 5.3: L0 oracle, statistic alone, at `n = 10^5`.
Gate `m = 4` and `m = 20` (16 null covariates), each with an upper bound ≤ 0.075. Add the binding-bound
witness and its control from major 1. Set R from minor 3. The design test computes its pass
probability from P0-h's rates. Its red-cell reading: the fallback is withdrawn, calls above the cap
get empty band columns with the cost note, and the docs quote the rate and the threshold. Add B2N
to the grid-row list and to the CPU budget.

### 3. minor: the fallback gate fails with probability about 0.27 at the prototype's own rates

Evidence. `review5/pp5.py` uses one-sided 99% Clopper-Pearson with a ceiling of 0.075. At R = 2,000
the largest passing count is 122. The pass probability is 0.92 at 0.054 (the prototype's `m = 4`
rate) and 0.80 at 0.057 (its `m = 20` rate), so the two cells pass together with probability 0.73.
The rule in 5.3, that each size cell passes with probability at least 0.90 at its reference rate,
is not applied to this gate, and the plan does not state a pass probability for it. When the gate
fails, review 4's major returns: no bands on large data. With larger R, at rates 0.054, 0.057 and
0.06:

| R | pass probability |
| --- | --- |
| 3,200 | 0.994, 0.959, 0.843 |
| 5,000 | 0.9999, 0.997, 0.968 |

Remediation. Use R = 5,000 for each fallback cell (statistic only; about 1.5 CPU-hours for the three cells with
the prototype code, see the CPU check below), and
state its pass probability. Also say that `n = 10^5` at `m = 4` lies below the regime where the
fallback runs (`n ≥ 3.1 · 10^6`), so it is a conservative test point.

### 4. minor: how a fallback table reports its reference, p-value, draws, resolution and seed is underspecified

Evidence.

- `reference` takes values in {`randomization`, `normal`, None}. The clustered reference and the
  large-call fallback both record `normal`, but they differ in centre (0 against the plug-in) and in
  the clip sentence. The plot footnote and any code that reads `reference` cannot tell them apart.
- The p-value of a normal reference is never defined. The redraw formula is the only one in 2.7.
  `smd_weighted_p` and `findings` need one, and so does the agreement between a finding and the band.
- The summary's reference line prints the resolution `1/(B + 1)` and the seed. A fallback runs no
  draws, and the plan does not say whether `draws` and `resolution` are None.
- `resolve_assessment_seed` on an unseeded fit calls `note_fresh_entropy()` (2.7, Seed). If the
  fallback still resolves a seed, it marks the result non-reproducible although nothing random ran.

Remediation. Record the reference as `normal_clustered` or `normal_large` (or add a `centre`
field). Define `p = 2 Φ(−|SMD − centre|/se)`, with a finding when `|SMD − centre| > z se`, so that
it agrees with the band. Under the fallback, set `draws`, `resolution` and `seed` to None and resolve
no seed. Test 31(i) asserts each of these. Optionally, centre the clustered reference at the same
plug-in. That costs nothing and would let the clustered clip sentence match the fallback's.

### 5. minor: the centre is specified only for a two-arm ATE without base weights

Evidence. "The plug-in with each `A_i` replaced by `s_i` in the Hajek sums" is unambiguous only for
that case. The prototype has neither base weights nor tilted weights. Three cases are left open:

- For `K` arms, the indicator `1{A_i = a}` is replaced by `s_a(W_i)`.
- For the ATT or ATC, the tilted weights contain the clipped target-arm score, which must stay as it
  is; only the indicators are replaced.
- Base weights (LW) stay in both sums. `s_X` is held at its observed value, which is the prototype's
  choice and is correct to first order.

Remediation. Write the centre as each Hajek mean's numerator and denominator in expectation over
the arms under `H0`: `Σ_i Σ_a s_a(W_i) ω_i(a) G_i(a) X_i` over the same sum without `X_i`, with
`ω_i(a)` the clipped weight row `i` would have at arm `a`. Add a `K = 3` ATT case and a base-weighted
case to test 31(i)'s centre check.

### 6. minor: test 31(j) leaves out two four-byte tags that the coupling convention lists

Evidence. `COUPLING_SEED_TAG`'s comment (`_simulated_confounding_survival.py:36-38`) sets it apart
from the latent tag, the refute tags, `_COLLISION_TAG = 0x434F5645` (`validation/_seeds.py:11`) and
`_SIMULATION_SEED_TAG = 0x47464D31` (`longitudinal/estimator.py:958`). 2.7 and test 31(j) name only
tags 1 to 5 and the coupling and latent seeds. `0x42414C31` collides with none of these tags. But
the test, which is the guard against future collisions, does not cover the last two.

Remediation. Add `_COLLISION_TAG` and `_SIMULATION_SEED_TAG` to 2.7's list and to 31(j). Assert
that `BALANCE_TAG` differs from every named tag, and give `BALANCE_TAG` a comment in the same style.

### 7. minor: on learned scores above the cap, the docs would quote a rate for the other reference

Evidence. Section 7 quotes B2L's measured rate on learned scores, and B2L reads the redraw reference
at `n = 2000`. A learned-score call above the cap uses the normal reference. 2.7 reports that
reference at about 0.045 against 0.029 for the redraw reference on the same fits. No cell measures
it, and the docs text does not separate the two.

Remediation. Have P0-h record the null-form normal family rate on its 500 logistic fits (2.7 already
quotes about 0.045). In section 7, quote that rate as the one that applies above the cap, with one
sentence saying so.

### 8. nit: the roadmap Eligibility text omits the fallback

Section 7's roadmap text (`:1058-1059`) still says "(a normal reference with the null variance on
clustered fits)". 1.1 item 4 now adds "and on calls above the work cap". Add the same words.

### 9. nit: two prototype figures still say 0.021

P0-h's prototype list (`:840`, "the main-terms logistic at `m = 4`, 0.021 over 800 fits") and B2L's
row in 5.3 ("prototype, randomization reference: 0.021 over 800 fits") predate review 4's pooled
0.029 over 1,700 fits, which 2.7 now quotes. Replace both with 0.029.

## Checks with no finding

- **Threshold arithmetic.** `B < 200 m` under the cap is equivalent to `n · m² > 5 · 10^7`. The
  examples are right: `n = 10^5` with `m ≥ 23` (`m = 22` gives `4.84 · 10^7`), `n = 10^6` with `m ≥ 8`,
  125,000 at `m = 20` and `3.125 · 10^6` at `m = 4`.
- **Variance of the fallback.** It uses the null-form `se` of 2.7, from the IF with clipped weights,
  which B1 validates. With a binding bound and the plug-in centre, the size stayed at 0.040-0.047
  (table above).
- **The clustered path.** It runs no draws, so the cap does not reach it, and nothing changes there.
  A clustered fit at any `n` keeps its existing reference.
- **The cap is deterministic.** `_WORK_CAP` counts work, not time, so a recorded seed replays the
  same table on any machine. `draws=` overrides the default, the cap and the fallback.
- **The integer rule and the band's order statistics** (review-4 finding 3): consistent, checked above.
- **`BALANCE_TAG = 0x42414C31`** collides with no tag present at `475340fe`.
- **Tests 31(h) and 31(i)** are cheap as specified.
- **The CPU budget** at R = 2,000 is plausible. With `clipnormal.py`, a data set at `n = 10^5`
  takes about 0.65 CPU-s at `m = 20` (20 data sets: 4.3 s wall, 13 s CPU) and less at `m = 4`. So
  4,000 data sets are about 0.5 CPU-hours, within the 1.5 that P0 states. At minor 3's R = 5,000,
  the three cells (two sizes and the binding-bound witness) need about 1.5 CPU-hours. That belongs
  in B2N's line of the budget, or it raises P0's budget.

## Remediation (rev 6)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted: a binding-bound witness (fixed bound 0.05) in B2N and P0-h, with a centred-at-0 mutation control (lower bound ≥ 0.50; review 5 measured 0.99); test 31(i) runs the centre check on a fit whose bound binds (plug-in centre at least `0.5 se` from 0) and includes a centred-at-0 mutation | 2.7, 4 (test 31(i)), 5.2, 5.3 | - |
| 2 | adopted: declared cell B2N `balance_size_large` (`n = 10^5`, `m = 4`, `m = 20`, bound 0.05, each gated, plus the control), with a red-cell reading; added to the grid-row list and the CPU budget | 2.7, 5.3 | - |
| 3 | adopted: R = 5,000 for each B2N cell, with pass probabilities stated (0.9999, 0.997, 1.000); `n = 10^5` at `m = 4` noted as a conservative test point | 2.7, 5.3 | - |
| 4 | adopted, including the optional part: `reference` is `normal_clustered` or `normal_large`; `p = 2 Φ(−|SMD − centre|/se)`, so a finding agrees with the band; `draws`, `resolution` and `seed` are None and no seed is resolved; the clustered reference also centres at the plug-in, which costs nothing and keeps a binding bound from producing findings, so one clip sentence serves every reference | 2.7, 3, 4 (tests 26, 31(i)) | - |
| 5 | adopted: the centre is written as the arm-expectation form (`K` arms, ATT/ATC with the tilted weights kept, base weights, `s_X` held at its observed value); `K = 3` ATT and base-weighted cases added to 31(i) | 2.7, 4 | - |
| 6 | adopted: `_COLLISION_TAG` and `_SIMULATION_SEED_TAG` added to 2.7 and 31(j); `BALANCE_TAG` gets a comment and is checked against every named tag | 2.7, 3, 4 | - |
| 7 | adopted: P0-h records the null-form normal family rate on its logistic fits, and section 7 quotes it for learned-score calls above the cap | 5.2, 7 | - |
| 8 | adopted | 7 (roadmap Eligibility) | - |
| 9 | adopted: 0.029 over 1,700 fits replaces 0.021 in P0-h and in B2L | 5.2, 5.3 | - |
