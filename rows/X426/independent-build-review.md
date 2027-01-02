# X426: review of the finished change

2027-01-02. Library `codex/x426` at 6773ab0c against ea8a2941, build report at 94ed7947.

**Verdict: one repair before the study. 1 blocker with a tested repair, 0 majors, 4 minors.** The code does what plan rev 3 says. The fault is in the plan's rule, and my two plan readings missed it.

## Blocker: an empty group gives means and differences too short an interval

When nobody in a group responded, the move to risk 0 or 1 is a bound, not a random error. The truth can lie at the bound, and the sampling noise then comes on top. The plan adds the two for ratios (`(D + zS')² − z²S²`) but squares them separately for means and differences (`D²`). I found the same fault for ratios in my first plan reading and did not carry it over.

Coverage of the build on separate draws (smoke stream, or the laws of [mar.py](independent-plan-review/mar.py) on new keys):

| law | output | fits | as built | repaired | empty group only: as built | repaired |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `extrap`, in sample | `ey1` | 80 | 75 | 80 | 17 of 22 | 22 of 22 |
| `extrap`, 5 folds | `ey1` | 50 | 48 | 50 | 17 of 19 | 19 of 19 |
| `small12` | `ey1` | 300 | 242 | 284 | 190 of 248 | 232 of 248 |
| `small12` | `ate` | 300 | 265 | 286 | 215 of 248 | 236 of 248 |
| `small20` | `ate` | 200 | 170 | 195 | 141 of 170 | 166 of 170 |
| `small8` | `ate` | 200 | 173 | 181 | 150 of 173 | 158 of 173 |

On 350 fits of cells 2 and 8 the build covers `ey1` 325 times (.929). The gate asks for .9256 of 16,000, so the study would pass or fail by chance. All but one of the 25 misses are fits with an empty group.

**Repair.** On an empty cut use `(D + zS')² − z²S²` for every kind, and keep the slope floor as a minimum for means and differences.

- A mean on the range-logit scale: `D` is the logit move and `S'` the noise with the gradient `1/(x'(1−x'))` at the moved mean, both times `x(1−x)`. Where the guard rejects the logit move, use the linear move with `S' = S`, as now.
- A difference, and a mean on the linear scale: the linear move with `S' = S`.
- Cuts with responders stay as they are. Ratios stay as they are.

[trial.patch](evidence/review/trial.patch) is what I ran (`VV=md`), without the linear-scale means. It is a trial, not the code to merge. Section 2 of the plan already shows that the cross term vanishes in large samples.

Without the cross term at the moved mean (`S' = S` for a range-logit mean) `ey1` in `extrap` still misses 1 of 22, so take the moved gradient.

**What it costs.** Width against main, median and 95th percentile, 150 fits each:

| people, event rate, overlap | `ey1` | `ate` | `ate` without the repair of differences |
| --- | --- | --- | --- |
| 500, 10%, good | 1.00, 1.37 | 1.00, 1.34 | 1.00, 1.20 |
| 2,000, 2%, good | 1.08, 1.64 | 1.08, 1.46 | 1.04, 1.31 |
| 1,000, 10%, poor | 1.35, 2.26 | 1.30, 2.02 | 1.12, 1.75 |
| 2,000, 2%, poor | 2.92, 6.41 | 2.14, 3.24 | 2.03, 3.14 |

The last row is new to all readings: with rare events and poor overlap the whole rule, not the repair, triples the interval of a mean. I keep "widen everywhere", because nothing in the data speaks for the group, but users must see this row.

**Study.** Add two cells on `small12` (P(W=1) = .012, P(A=1) = .5, risks .05 in every group but .9 for A=W=1, response .9 but .02 there, n = 2,000):

- cell 14, as shipped: gate `ate` at 14,809, report the rest. I expect .952 (1,142 of 1,200). `ey1` came to .932 (1,118 of 1,200), too near the line to gate.
- cell 15, the cross term off for means and differences: `ate` must fall below 14,809. I expect .88.

Cells 9 to 13 keep their numbers. Adjust the count of groups, the joint power, the test and both briefs. All other cells stand.

**Test.** Extend the direct enumeration to the new rule, and add a mutation that drops the cross term for a mean and one for a difference.

## Minors

1. **Docs and release note.** Replace the width table by the one above (or the builder's own run), with the last row, and give the change of rule in `inference.md` ("For means and differences keep at least ..." and the two reaches).
2. **Few deciding clusters.** With few deciding units the interval uses a t quantile on the whole variance, the allowance included. In grouped `extrap` three of six fits have 1 degree of freedom, and the interval of a risk reads −3.1 to 3.2 (main: −.06 to .11). The allowance is a bound computed with z, and the t factor belongs to the estimated variance only: half-length `sqrt(t²V + z²A)`. The same holds for the older allowances and X428. It hides nothing, so it is not part of this repair. (Looked at as its own row afterwards and closed: the noise inside the allowance is estimated too, so the split would be too short with few clusters.)
3. **Six tests that draw a registered key** of `missingness_tilt_inference`. They were there before this change, and that study's result does not rest on them. New row, [X435](../X435/scope.md), not this pull request.
4. **Cost.** 10.7 s against 5.2 s for 100,000 rows and eight outputs is acceptable.

## What I checked

- Limits against my own calculation: 200 fits in six laws, in sample and with 5 folds, six outputs each: differences and ratios agree to 5e-13, and a mean is never below mine, which leaves out the logit move.
- Ordinary law (cell 0), 2,400 draws: .940 to .950, equal to main in every output. The gate needs .9304.
- Cells 1 to 4, 8 and 13 on 150 to 200 smoke draws. Apart from `ey1` in cells 2 and 8, every gated output is above .925. Cell 13: `ate` 119 and `rr` 121 of 150, as declared.
- 173 tests in four files pass. My three edits to the plan are in.
- Names of the scripts in [evidence/review](evidence/review/): `cells426` and `var426` (study cells), `small426` and `t426` (other laws), `lim426` (limits), `clu` (clusters).
