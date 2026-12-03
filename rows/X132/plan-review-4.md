# X132 Part A plan review 4

**Verdict: amend then implement.**

Plan read: `rows/X132/plan.md` rev 4 at plans commit `e5ba8408`. Diff read:
`git diff c651fbef e5ba8408 -- rows/X132/plan.md`. Code read at cleverly-tmle `475340fe`. This review
is narrow. It covers the rewritten 2.7 (the null and the clip, the band, draws, cost and memory, the
seed, learned scores), tests 25-27 and 31, P0-f and P0-h, B1, B2C, the red cells, and the other lines
the diff touched (1.1 item 4, 2.12, sections 3, 6, 7, the roadmap Eligibility text, Q8's wording).
Earlier reviews' accepted items and confirmed claims stand. Q8 (null band against "an interval") and
Q1 (CTMLE) are with Eric and are not answered here.

Counts: **0 blocker, 1 major, 5 minor, 0 nit.**

The scripts behind the new numbers are in `rows/X132/review4/`. Each was run with
`/home/user/cleverly-tmle/.venv/bin/python -I <script>`. The planner's
`rows/X132/prototype/learned_ref.py` was rerun on fresh seeds (commands under minor 6).

## Review-3 findings

| # | finding | status |
| --- | --- | --- |
| 1 | "exact null law" holds only for a fixed score | resolved. `H0` is stated for a fixed score (2.7 `:333-344`), exact for a declared mechanism and the oracle; on out-of-fold learned scores the redraw law takes the fitted scores as fixed and its size is measured (B2L, C3b, C5). 1.1 item 4, 2.12, section 7, the roadmap Eligibility text and Q8 carry it. The added word "conservative" claims more than the measurements show on non-term functions (new minor 6) |
| 2 | clustered reference has no declared cell | resolved. B2C reads S3's 3,200 LC oracle fits at `m = 2` and `m = 4`, each gated at 0.075; P0-h's LC draws cover both; the grid-row list and the red cells name it. Pass probability recomputed (below): 0.9998 each at 0.05, as stated |
| 3 | cost grows as `n · m² · contrasts`; no memory bound | resolved in part. The memory budget, `draws=0`, the printed resolution and `plotting.balance` reusing a passed table are sound. The work cap introduces new major 1 (bands empty by default on large data), the cost formula counts contrasts twice (new minor 2), and test 31(i) runs a call at the cap (new minor 4) |
| 4 | seed rule broken on unseeded fits | resolved. `random_state=` goes through `resolve_assessment_seed` (`utils/random.py:71-83`), the seed is recorded on `CovariateBalance.seed` and printed, and test 31(c) covers the three cases. The tag's value is unspecified, and one value aliases the study's data stream (new minor 5) |
| 5 | clip note says the opposite of the reference | resolved. The note is split by reference (2.7 `:347-360`), and test 26 checks both sentences |
| 6 | band and p-value not defined to agree; edge cases | resolved in substance. The band is the order statistic at `k_max + 1`, empty-arm draws rank as extreme in both tails, whiskers run from `smd_null_low` to `smd_null_high`, and non-finite SMDs leave the family (tests 27, 31(f, g)). I checked the agreement by hand: with ties counted in `k`, `SMD > smd_null_high` holds exactly when `k_hi ≤ k_max`, and likewise for the low tail. A zero score for the realised arm gives a non-finite SMD only without a bound, so it falls under the non-finite rule. `k_max` and the finding rule are written in two arithmetics that disagree on reachable `(B, m)` (new minor 3) |
| 7 | `K`-arm draws assume the simplex | resolved (the flag or a row-sum check gives empty bands with a reason, no renormalizing; test 26) |
| 8 | B1 gates a scale the redraw band does not use | resolved (B1 restated as the printed scale and the clustered diagonal; a red B1 withdraws only those) |
| 9 | bound convention unstated; B3 power from a normal approximation | resolved (one-sided 99% Clopper-Pearson stated with its `beta.ppf` form in 5.3 and the design test; P0-f measures the redraw power on 300 L2 fits for B3) |

## New findings

### 1. major: the work cap turns the balance test off by default on large data sets, where a cheap and accurate reference exists

Evidence.

- 2.7 (`:397-402`): if the default work exceeds `6 · 10^10` and the largest `B` within the cap is
  below `200 m`, the band columns are empty with a cost note. With 2.7's per-draw cost `6 n m`
  (rows of the call already include contrasts, minor 2), the bands go empty when
  `1200 · n · m² > 6 · 10^10`, that is `n · m² > 5 · 10^7`. Examples: `n = 10^5` with 23 or more
  rows, `n = 5 · 10^4` with 32 rows, `n = 10^6` with 8 rows. Registry and claims data sets of
  `10^5`-`10^6` rows and 20-50 covariate rows (categorical levels count) are the normal case
  there, not an edge case.
- So the default call returns no test, `passed` is None and `findings` is empty, on exactly the
  data sets where users most need a balance check. It is not silent, because the note names the
  cost and `draws=`. But the remedy it offers (`draws=` at the full default) costs the same 30 s
  to many minutes that the cap exists to avoid.
- The plan rejected the normal reference because of its tail error at `n = 2000` (0.054-0.061 at
  `m = 4`) and 0.055 at `n = 8000`. Under a fixed score that error is a skewness term of order
  `n^{-1/2}`. At the cap boundary `n ≥ 5 · 10^7 / m²`, so `n ≥ 1.25 · 10^5` at `m = 20` and
  `n ≥ 3 · 10^6` at `m = 4`. That is 15 to 1,500 times the study's `n`, and the skewness is 4 to
  40 times smaller. The null-form scale already exists (B1 validates it), and it costs `O(n m)`.
- The clustered path already ships the normal reference at every `n` with no cap. An unclustered
  fit at `n = 10^6` gets no band, while the same fit with `cluster=` gets one. That is an
  inconsistency, not a design.
- A time budget is not a better cap: bands would then depend on the machine, and a recorded seed
  would not replay the same table on another computer. A deterministic work cap is right. Only what
  happens above it is in question.

Remediation. Above the cap, fall back to the null-form normal reference instead of empty columns.
Centre it at the first-order `H0` mean of the clipped SMD: the plug-in with each `A_i` replaced by
`s_i` in the Hajek sums. That centre carries the clip shift, so the redraw sentence of the clip note
still holds. Record `reference = "normal"` and print it on the reference line. Keep `draws=` as the
user's way to force the redraw at any cost. Back the fallback with one P0 measurement on the
statistic alone (no TMLE fit; the normal reference needs no draws): L0 oracle at `n = 10^5`,
`m = 4` and `m = 20`, 2,000 data sets, with the 99% upper bound at most 0.075. If it fails, keep the
empty columns and quote the rate. Add the fallback to test 31(i) and to section 7's cost
paragraph. If this is rejected, the docs must state the `n · m² > 5 · 10^7` threshold and give the
time a forced `draws=` takes there.

### 2. minor: the cost formula multiplies by the contrasts twice, and `c` is defined wrongly

Evidence. 2.7 (`:392-394`) gives `6 · B · n · m · c` with `c` "`K` for a `K`-arm ATE, 1 for the ATT
or ATC". `m` counts every row of the call (2.7 `:498`), and a `BalanceRow` is "one covariate in one
contrast" (`balance.py:43`), so `m` already includes the contrasts. The contrasts are
(`balance.py:671-707`): one for a two-arm ATE (`c` would be 2 by the plan's rule), `K` for a `K`-arm
ATE ("each arm against the rest"), and `K − 1` for the ATT or ATC (not 1). One draw costs about
`6 n m` in all. `review3/cost.py`'s `smd()` computes every row in one pass, which matches `6 n m`.
As written, the cap fires `c` times too early on multi-arm ATE fits.

Remediation. State the call's cost as `6 · B · n · m`, with `m` the rows of the call. Drop `c`, or
define it as `len(comparisons)` and use it only to explain how `m` grows. Apply the same formula
to the cap and to the cost note's `T`.

### 3. minor: `k_max` and the finding rule are computed in two arithmetics that disagree when `(B + 1)/(40 m)` is an integer

Evidence. A finding is `p < 0.05/m`, with `p = 2(1 + k)/(B + 1)` in floating point. The band uses
`k_max = ceil((B + 1) · 0.05/(2m)) − 2`. `review4/kmax.py` compares them for `m = 1..60` and `B` from
`40 m` to `5000 m`: 107 disagreements, for example `m = 11`, `B = 3079`, where `k_max = 5` but the
float rule calls `k = 6` a finding (`2 · 7/3080` and `0.05/11` are equal in exact arithmetic and
differ in floating point). The default `B = max(2000, 800 m)` never hits this, because
`(800 m + 1)/(40 m)` and `2001/(40 m)` are not integers. A `B` reduced under the cap or set with
`draws=` can hit it. Test 31(f) ("many fixed draw sets") need not sample such a `B`.

Remediation. Since `0.05 = 1/20`, write both rules in integers. A row is a finding when
`40 m (1 + k) < B + 1`, and `k_max = ceil((B + 1)/(40 m)) − 2`. Derive the band from that same
predicate, and add a case at `m = 11`, `B = 3079` to test 31(f).

### 4. minor: test 31(i) runs a call at the 30 s cap in the fast suite

Evidence. For a default call to exceed the cap, `4800 · n · m² > 6 · 10^10` must hold. The reduced
call then runs at the cap, about 30 s of draws (2.7's own figure), plus a TMLE fit at `n ≈ 10^5`.
Test 31(i)'s first case therefore costs about 30 s by construction, in a library-tier module that
runs on every interpreter within `tests/ci-budget.json`. Test 31(h) is cheap only if `draws=` is
small, which it does not state.

Remediation. Make the cap a module constant (`_WORK_CAP`). Test 31(i) monkeypatches it to a small
value on a small fit, and checks that the reduced `B` equals the formula's value and that the
fallback or empty band appears. Test 31(h) states a small `draws=` (for example `40 m`) and calls
`_smd_null_draws` on arrays, with no fit.

### 5. minor: `BALANCE_TAG` is unspecified, and the value 0 aliases the stream the studies draw their data from

Evidence. 2.7 (`:413-414`) calls `BALANCE_TAG` "a fixed integer constant". `SeedSequence` pads
entropy with zeros, so `SeedSequence([s, 0])` is the same stream as `SeedSequence(s)` and
`default_rng(s)` (`review4/alias.py`). The sibling study draws each replication's data with
`default_rng(seed)` and fits with `random_state=seed` (`tests/studies/calibration_slope_warning.py:210`,
`:315`). X132's study follows it, so with tag 0 the redraws would reuse the uniforms that generated
the observed data, which breaks the independence of the draws from `A` that B2 and B2C read as
exact. Small tags (1-5) are already taken by refute's child streams and the latent stream
(`refute.py:878-884`, `simulated_confounding.py:1030`). For those, the project has an aliasing test
(`test_simulated_confounding_survival.py:850-859`, "the coupling stream aliases no other child
stream"), and its convention is a four-byte mnemonic (`COUPLING_SEED_TAG = 0x43504C31`). The study
seed-root test (`test_study_seed_roots.py`) covers study roots only, not library tags.

Remediation. Set `BALANCE_TAG` to a nonzero mnemonic (for example `0x42414C31`, "BAL1"). Add a unit
test that the balance stream for a few roots differs from `default_rng(root)`, from refute's
`_generated_child_seeds` for every tag, and from the latent and coupling seeds, in the same style as
the coupling test.

### 6. minor: "conservative for a correct parametric learner" overstates the measurements on the functions the learner does not fit

Evidence. 1.1 item 4 and 2.7's heading (`:466`) claim conservatism for a correct parametric learner
in general. The measurement shows it on the learner's own terms (`W1`, `W2` near 0) and at the
family level. On the non-term functions the per-row rates are at or above the nominal 0.0125.
Reruns of `prototype/learned_ref.py` on fresh seeds (`L0 200 91`, `L0 500 101`, `L0 500 102`,
`L0 500 103`), pooled over 1,700 fits:

```
redraw per-row W1 0.000, W2 0.0012, W1*W2 0.0129, W1^2 0.0176 (nominal 0.0125); any finding 0.0288
null-form normal: any finding about 0.045
```

That is consistent with theory: holding the fitted score fixed overstates the variance only in the
directions of the learner's tangent space. The family rate (0.029, standard error 0.004) is also
higher than the plan's 0.0175 over 800 fits, and above the rev 3 figure of 0.021. B2L's gate is
unaffected: its pass probability at 0.03 is 1.000. The detection comparison does reproduce. At
`c = 0.2` over 750 fits (`L2 150 92 0.2`, `L2 600 104 0.2`), the rates were 0.964 for the redraw and
0.965 for the normal reference; at `c = 0.3` both were 1.000 over 150 fits. "Detection is the same
within noise" stands.

Remediation. Say "conservative on the functions the learner fits as terms, and near nominal on other
functions" in 1.1 item 4, 2.7, section 7 and the docstring (the docstring line at `:979` already has
it right). Quote the family rate as measured by P0-h and B2L rather than 0.0175. Have P0-h record
the per-row rates of its 500 logistic fits for the docs.

## Checks with no finding

- **B2C pass probability** (`review4/pp4.py`, one-sided 99% Clopper-Pearson, R = 3,200, ceiling 0.075;
  largest passing count 205): 0.99981 at 0.05, 0.99995 at 0.0487, 1.0000 at 0.0467, 0.9875 at
  0.055, 0.843 at 0.06. The plan's 0.9998 is right. The two gates on the same fits pass jointly
  with probability at least 0.9996 at 0.05 (computed as if independent, which is the worst case for
  two positively correlated pass events), so the stated product of about 0.94 is unchanged. B2C
  rests on a normal approximation, not an exact law. A true rate of 0.06 would put it at 0.84,
  which the design test catches at P0-h's LC rate.
- **Band agreement and order statistics**: with exact integer arithmetic (minor 3), the band's
  endpoints are the `(k_max + 1)`-th extreme draws, a finding holds exactly when the SMD lies
  strictly outside the band, and empty-arm draws stay consistent with the p rule. If the empty-arm
  draws number at least `k_max + 1`, the band is unbounded and no finding is possible, which is
  consistent.
- **Minimum `B`**: `draws` other than 0 below `40 m` raises (test 25); at `B = 40 m`, `k_max = 0`.
  Right.
- **Reduced `B` under the cap**: the p-value is valid at any `B` on a fixed score. At `B = 200 m`,
  `k_max ≈ 3`, so about 5 draws sit in each tail, as stated. No gated cell reaches the cap (the
  largest study call, LH at `n = 2000`, `m = 20`, is `3.8 · 10^9`).
- **Memory budget**: four `batch × n` float64 arrays under `2^28` bytes is right, and the fixed
  covariate matrix sits outside the budget. Test 31(h) measures a margin above the baseline.
- **Clip note** under each reference: right. The redraw draws from the unclipped score and
  recomputes the clipped weights, so on a fixed score its law contains the clip's shift.
- **Seed rule**: the resolution order matches `resolve_assessment_seed`. `note_fresh_entropy()` marks
  only inside `recording_marks()`, so test 31(c) has to observe it there. `plotting.balance(result)`
  on an unseeded fit draws a new seed on each call and prints it, and the docs route users to
  passing the table.
- **B1 and the red cells**: consistent with the restated roles.
- **P0-f confirmation**: 300 L2 fits are enough to place the redraw power within about ±0.03 of
  0.95, and B3's floor of 0.80 at R = 1,000 is then near certain.

## Remediation (rev 5)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted. Above the deterministic `_WORK_CAP` (when `n · m^2 > 5 · 10^7`) the call falls back to the null-form normal reference, centred at the plug-in `H0` mean (`A_i → s_i`), with `reference = "normal"` recorded and a note; `draws=` forces redraws. Prototype on L0 oracle scores (`prototype/bignormal.py`): 0.054 at `n = 10^5`, `m = 4` (1,000 data sets), 0.057 at `m = 20` (600), 0.052 at `n = 2000`, `m = 4` (4,000). P0-h gates it at `n = 10^5` (`m = 4` and `m = 20`, 2,000 data sets, 99% upper bound ≤ 0.075); if it fails, calls above the cap get empty columns and the docs state the threshold and the forced-draw time. I found no better option: a time budget would make the bands depend on the machine | 1.1 item 4, 2.7 (clip, cost), 3, 4 (test 31(i)), 5.2 (P0-h), 5.3 (CPU), 7 (docs, docstring) | - |
| 2 | adopted: the cost is `6 · B · n · m`, with `m` the rows of the call, which already counts the contrasts; `c` is dropped | 2.7 | - |
| 3 | adopted: the finding and `k_max = ceil((B + 1)/(40 m)) − 2` use the integer predicate `40 m (1 + k) < B + 1`; test 31(f) includes `m = 11`, `B = 3079` | 2.7, 4 | - |
| 4 | adopted: `_WORK_CAP` is a module constant, monkeypatched in test 31(i); test 31(h) calls `_smd_null_draws` on arrays with `draws = 40 m` | 2.7, 3, 4 | - |
| 5 | adopted: `BALANCE_TAG = 0x42414C31`; new test 31(j) is the aliasing test against `default_rng(root)`, refute's child streams and the latent and coupling seeds | 2.7, 3, 4 | - |
| 6 | adopted: the wording is now "conservative on the functions the learner fits as terms, near nominal on other functions"; review 4's pooled rates (0.029 family, 0.0129 and 0.0176 per row) replace 0.0175; P0-h records the per-row rates | 1.1 item 4, 2.7, 5.2, 7, 9 (Q8) | - |

New prototype script: `rows/X132/prototype/bignormal.py`.
