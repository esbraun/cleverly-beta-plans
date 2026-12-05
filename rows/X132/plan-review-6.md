# X132 Part A plan review 6

**Verdict: implement.** The minor findings below are text fixes. Fold them into the plan before
P0, or into the implementation PR's plan update.

Plan read: `rows/X132/plan.md` rev 6 at plans commit `40bf5f1f`. Diff read:
`git diff 51d6a683 40bf5f1f -- rows/X132/plan.md`. Code read at cleverly-tmle `475340fe`
(`sensitivity/balance.py:630-735`, `estimators/_nuisance.py:269-299`). This review is narrow. It
covers the review-5 fixes and the text they touched: 2.7's centre definition (two-arm ATE, `K` arms,
ATT/ATC, base weights, and the clustered reference now centred at the plug-in), the normal
references' p-value, band agreement and None fields, tests 26, 31(i) and 31(j), cell B2N with its
pass probabilities, red-cell reading and CPU lines. Earlier accepted items stand. Q1 and Q8 are with
Eric and are not answered here.

Counts: **0 blocker, 0 major, 4 minor, 2 nit.**

Script: `rows/X132/review6/pp6.py`, run with `/home/user/cleverly-tmle/.venv/bin/python -I`.

## Review-5 findings

| # | finding | status |
| --- | --- | --- |
| 1 | no check sees the fallback's centre | resolved. B2N and P0-h add a cell with a fixed bound of 0.05, and B2N adds a centred-at-0 control with a floor of 0.50. Test 31(i) runs the centre check on a fit whose plug-in centre is at least `0.5 se` from 0, with a mutation that centres at 0. The two-arm, ATE, fixed-bound witness is feasible at test size: review 5's `|centre|/se` of 4.06 at `n = 10^5` scales as `sqrt(n)` to about 0.57 at `n = 2000`, and grows with the bound |
| 2 | the fallback has no declared cell and no red-cell reading | resolved. B2N `balance_size_large` is declared, listed among the grid rows, given a red-cell reading and added to the CPU budget. The reading misses the clustered reference, which shares the centre (new minor 1). The design-test list leaves B2N out (new minor 2). How B2N forces the fallback is not stated (new minor 3) |
| 3 | the fallback gate's pass probability is low | resolved. R = 5,000 for each cell. I recomputed the stated probabilities (`pp6.py`): the largest passing count is 331, giving 0.9999 at 0.054, 0.9973 at 0.057 and 1.000 at 0.040. For the control, the smallest passing count is 2,583, giving 1.000 at 0.99. The product statements still hold: 0.94 × 0.997 ≈ 0.94, and 0.90 × 0.997 ≈ 0.90. The CPU lines add up: 0.6 + 0.7 + 2.5 + 1.5 = 5.3 against a budget of 8, and P0 at 1.7 against 3. The conservative-test-point sentence is in 2.7 |
| 4 | how the fallback reports itself is underspecified | resolved. `reference` takes values in {`randomization`, `normal_clustered`, `normal_large`, None}. `p = 2 Φ(−|SMD − centre|/se)`, and a finding is `|SMD − centre| > z se`. These agree with the band, because `2 Φ(−z_{1−0.05/(2m)}) = 0.05/m`, and a point on the band's edge is neither a finding nor strictly outside it. `draws`, `resolution` and `seed` are None and no seed is resolved, on both normal references. Test 31(i) asserts each of these. How the summary and the plot print None is not stated (new nit 6) |
| 5 | the centre is specified only for a two-arm ATE | resolved. The arm-expectation form is right in general, because each `ω_i(a)` depends only on `W_i` and `a`, so the first-order `H0` mean of each Hajek ratio is the ratio of the expected sums. I checked it against `balance.py:672-709`. For the ATE, `ω_i(a) = b_i / s̃_a` with the clipped score `s̃`. With no clip, both means reduce to `Σ b X / Σ b`. For the ATT on `K` arms, the contrast "arm vs reference" sets `ω_i(f) = b_i` and `ω_i(ref) = b_i s̃_f / s̃_ref`, and rows in the other arms fall in neither group. With no clip, both means reduce to `Σ s_f b X / Σ s_f b`. The spread (`balance.py:711-720`) is a raw per-arm variance, which depends on `A`, so holding `s_X` at its observed value is a first-order choice, as stated. A centre check against the `H0` law exists only for the two-arm ATE (new minor 4), and the score inside the expectation is not named as the unclipped one (new nit 5) |
| 6 | 31(j) leaves out two tags | resolved. `_COLLISION_TAG` and `_SIMULATION_SEED_TAG` are in 2.7 and 31(j). `BALANCE_TAG` is checked against every named tag and gets a comment |
| 7 | the docs would quote the wrong reference's rate above the cap | resolved. P0-h records the null-form normal family rate on its logistic fits, and section 7 quotes it, with a sentence, for calls above the cap |
| 8 | the roadmap Eligibility text omits the fallback | resolved (`:1088`) |
| 9 | two figures still say 0.021 | resolved in P0-h and B2L |

## New findings

### 1. minor: if B2N's fixed-bound cell goes red, the reading withdraws the fallback but leaves the clustered reference on the same centre

Evidence. Rev 6 puts both normal references on the private `_plug_in_centre` (section 3), and it
gives the clustered reference the sentence "already accounts for the clip" (2.7 "The clip", test 26).
The only evidence that this centre carries the clip shift is B2N's fixed-bound cell. B2C runs at the
automatic bound at `n = 2000`, where the centre is about 0. The B2N reading (`:932-935`) says only
"the fallback is withdrawn". If the fixed-bound cell fails because the centre is wrong, clustered
fits keep the same centre and keep saying that the band accounts for the clip.

Remediation. Split B2N's reading. If the cells at the automatic bound are red, withdraw the
fallback as written. If the fixed-bound cell is red, also withdraw the clip sentence on clustered
fits, or restore rev 5's clustered sentence ("a finding here can come from the bound"), until a fix
and a fresh declaration.

### 2. minor: the design test's list of recomputed cells leaves out B2N

Evidence. `:904-905` lists the cells recomputed at P0's measured rates as "B2, B2C and B2L at P0-h's
rates". B2N's row says "recomputed at P0-h's rates", but the sentence that defines the design test
does not name it, and it does not name the control's floor. B2N's reference rates come from 1,000,
600 and 300 data sets, so that recomputation matters.

Remediation. Change the list to "B2, B2C, B2N (its three size cells and the control's floor) and B2L
at P0-h's rates".

### 3. minor: B2N does not say how it forces the fallback

Evidence. All three B2N cells sit below the threshold. At `n = 10^5`, `n m^2` is `1.6 · 10^6` for
`m = 4` and `4 · 10^7` for `m = 20`, both under `5 · 10^7`. So the public call would run redraws,
and the cell must reach the fallback another way. The row says only "large-call normal fallback
forced". `draws=` forces redraws, not the fallback. If the study uses its own copy of the normal
formula, the grid row validates the copy, not the shipped path.

Remediation. Name the mechanism in B2N's row and in P0-h. For example: `covariate_balance` with
`_WORK_CAP` patched so that the call falls back, or a private `_smd_normal_reference` that the
public path also calls. Then have the study read the shipped `CovariateBalance` (`reference ==
"normal_large"`) so that the cell exercises the code that ships.

### 4. minor: for `K = 3` ATT and base-weighted fits, the centre is checked only against a hand copy of the formula, not against the `H0` law

Evidence. Test 31(i) compares the centre with "the hand arm-expectation form of 2.7". That checks the
code against the spec. B2N's witness checks the spec against the law, but only for a two-arm,
unweighted ATE. A spec misread in the tilted or base-weighted case, such as using `s_f` in place of
`s̃_f` in the tilt or dropping `b_i` from one sum, would appear in both the code and its hand copy.
The redraw path already produces draws from the `H0` law on the same fit at no extra cost.

Remediation. In 31(i), on each centre-witness fit (two-arm ATE, `K = 3` ATT, base-weighted), also
force redraws (`draws=`, a few thousand at small `n`). Assert that the mean of the drawn SMDs equals
the plug-in centre within a stated multiple of its Monte Carlo SE plus an `O(1/n)` allowance, while
the centre itself is at least `0.5 se` from 0.

### 5. nit: name the score inside the expectation as the unclipped score

`s_a(W_i)` in the centre (`:410`) has to be the unclipped score from which the redraws draw, and
`ω_i(a)` uses the clipped one. If both were clipped, the two-arm ATE centre would be exactly 0, which
is review 5's bug. The witness would catch it, but one word ("the unclipped `s_a`") prevents it.

### 6. nit: the summary's reference line and the plot footnote under a normal reference

2.7 (`:405`, `:452`) and section 3's rows for `_summary/_balance.py` ("the reference (draws or
normal)") and `plotting/_weights.py` ("reference, resolution and seed") still describe the redraw
line. State that under `normal_clustered` or `normal_large` the line names the reference and its
centre and prints no resolution or seed.

## Checks with no finding

- **p, finding and band** agree on both normal references (see review-5 row 4).
- **Clustered centre.** Re-centring the clustered reference at the plug-in leaves B2C's rate in
  place. At the automatic bound on LC at `n = 2000`, few rows are clipped, so the centre is about 0.
  B2C is recomputed at P0-h's rates in any case. Test 26 now expects one clip sentence on both
  references, consistently with 2.7.
- **Test 31(i).** Its fallback assertions (reference, note, None fields, no seed,
  `note_fresh_entropy()` not fired, p, finding equal to outside the band) are concrete and cheap. A
  fixed-bound witness of at least `0.5 se` is reachable at unit-test size.
- **Test 31(j)** is complete for the tags named in the code.
- **B2N's control** (floor 0.50, measured 0.99) cannot pass for the wrong reason: a centre near 0
  would make the control and the cell agree, and the control would go red.
- **Pass probabilities and CPU budget**: recomputed above and correct.

## Remediation (rev 7)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted: B2N's reading is split; if the fixed-bound cell is red, the fallback is withdrawn and the clustered clip note reverts to rev 5's sentence | 5.3 (red cells) | - |
| 2 | adopted: the design test's list names B2N's three size cells and the control's floor | 5.3 | - |
| 3 | adopted: B2N and P0-h reach the fallback through `covariate_balance` with `_WORK_CAP` patched, and assert `reference == "normal_large"` on the returned table | 5.2, 5.3 | - |
| 4 | adopted: in test 31(i), each centre-witness fit also forces redraws and checks that the mean of the drawn SMDs equals the plug-in centre (four Monte Carlo SEs plus `5/n`) | 4 | - |
| 5 | adopted: the centre names the unclipped `s_a` | 2.7 | - |
| 6 | adopted: under a normal reference, the reference line and the plot footnote name the reference and its centre and print no resolution or seed | 2.7, 3 | - |
