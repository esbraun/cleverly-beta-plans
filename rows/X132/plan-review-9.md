# X132 Part A plan review 9

**Verdict: amend, then implement.** The redraw reference is the right fix for P0-d. It is exact on
a fixed score, holds the right things fixed, and is conservative on cross-fitted learned scores. The
P0 reading's numbers recompute exactly. Three major findings need plan text before implementation:
- the cost model and the work cap understate redraw time by 4 to 8 times, and the reading now runs
  inside the "cheap" validation battery;
- `nuisance_models(random_state=)` conflicts with the battery's argument-free contract and with its
  cache key;
- the chi-square fallbacks are gated only at 0.05, where rev 8's reference also passed, and the new
  printed sentence is false on those paths.

None of the three needs a new P0 measurement before the plan is fixed.

Plan read: `rows/X132/plan.md` rev 9 at plans commit `c6332c71`. Diff read:
`git diff a262c3de c6332c71 -- rows/X132/plan.md`, plus `p0-reading.md`, `prototype/gates.py` and
`prototype/iwref.py`. Records: cleverly-tmle `origin/claude/x132-p0` at `80155e05`
(`p0/p0-records.parquet`, 41,606 records, summarized by script and not printed). Code read on the row
branch `claude/project-thread-nzzhpp` (`12405ff5`): `validation/_weight_calibration.py`
(`groups`, `member`, `_wald`), `assessment.py:160-170, 4161-4202, 6230-6290`, `utils/random.py:71-83`,
and `tests/unit/test_assessment_cache_budget.py:830-900`. This is a narrow review. Earlier reviews'
accepted items and Eric's decisions (`guide/decisions.md`, 2026-12-03) stand.

Counts: **0 blocker, 3 major, 6 minor, 4 nit.**

Scripts are in `rows/X132/review9/`, run with `/home/user/cleverly-tmle/.venv/bin/python -I`:
- `recompute.py`: P0-a, b, c and e and the P0-d sizes, written independently of `gates.py`;
- `learned.py`: redraw against chi-square on cross-fitted logistic scores, and M1;
- `fallback.py`: both chi-square fallbacks through the shipped `member`;
- `cost.py`: timing of the redraw loop, on one thread.

## Task checks

**(1) The P0 reading's numbers.** All recompute (`recompute.py`, at floor 10):

| gate | reading's value | recomputed |
| --- | --- | --- |
| P0-a, rung 0.8 | mean slope 0.997, rule 0 | 0.9969, 0 of 500 |
| P0-b | gap 1.570; lowest group largest `\|z\|` in 0.998 | 1.5698; 0.9980 |
| P0-c (chi-square) | arm 1 0.996, arm 0 0.964, any finding 0.996 | 0.9960 (lower bound 0.983), 0.9640, 0.9960 |
| P0-e, `σ_b = 2` | dropped 0.203 (lower bound 0.183); 0.0545 (upper bound 0.0675); 0.009 at `0.0125` | 0.2035 (0.1829); 0.0545 (0.0675); 0.0090 |
| P0-d sizes | L0 0.0143 / 0.0134, L1 0.0160 / 0.0160, upper bound 0.0192 | identical, at both floors; LW 0.0165 (0.0244) |

The P0-d pass probabilities also recompute. At 10,000 draws with a ceiling of 0.01875, the largest
passing count is 156. That gives 0.9970 at the MC test's true rate of `25/2001`, and 0.9970 at
0.0125. S1N at R = 5,000 gives 0.99999 at 0.05 and 0.9997 at 0.055.

**(2) The redraw null.** In the shipped `member`, the groups come from `groups(s[inside], w[inside])`,
where `inside` means a score strictly between 0 and 1. The diagonal `V` is `Σ w²(1 − s)/s` per
group. Both are label-free, so holding them fixed across redraws is correct, and recomputing `V`
per draw would be wrong. The weights, the unclipped score and the rows read are fixed too. Those rows
are the recorded-treatment mask and the realised-arm score of the missingness and intermediate
members, and they condition on `A`, which comes before the redrawn indicator. Clipping enters only
the descriptive shares. With `K` arms each member redraws `1{A = a}` as a Bernoulli draw with
probability `s_a`. That is the right marginal law, and Bonferroni needs nothing joint.

Learned scores were measured on F1's law (L0, main-terms logistic, ten folds, B = 2000, `m = 4`,
1,000 fits per row):

| n | redraw, arm 1 at `0.0125` | arm 0 | family | arm 1 at 0.05 | chi-square, arm 1 / family |
| --- | --- | --- | --- | --- | --- |
| 2000 | 0.002 | 0.002 | 0.003 | 0.021 | 0.003 / 0.005 |
| 500 | 0.006 | 0.002 | 0.007 | 0.023 | 0.005 / 0.006 |

The redraw is conservative on a correctly specified learned score, like the chi-square, and as 2.4
predicts. The fallbacks are major finding 3.

**(3) Eq. (1) and the family.** `CAL_hat` and `CAL_null` (2.6) do not depend on the reference, and
neither is tested, so nothing changes. `p = (1 + k)/(B + 1)` with ties counted is super-uniform on a
fixed score. The integer predicate `20 m (1 + k) < B + 1` is exactly `p < 0.05/m`. A Bonferroni
family that mixes MC, chi-square and normal members needs only each member's marginal validity, so it
is valid. `B` depends on `m`, which is label-free, so this holds.

**(4) Keeping P0-a, b, e and f-h.** Valid:
- P0-a reads the slope.
- P0-b reads the per-group `z`, which uses `V` and not the reference.
- P0-e is the clustered path, which keeps the chi-square reference.
- P0-f to P0-h are balance gates.

Rerunning P0-c and P0-d is sufficient. One caveat: the reading quotes the clustered member-level
rate only at the chosen rung. Major finding 3 covers this.

**(5) M1 can fail, and it is a real witness.** On F1's law the mismatch mutation gave a finding in
1.000 of 1,000 fits, at both `n = 2000` and `n = 500`. A correct implementation therefore passes M1.
M1 goes red if the observed statistic is compared in the wrong direction (counting `W* ≤ W`), because
the mutated `W` is huge. It also goes red if the draws use the observed path's moment. S1, S2 and S4
cannot see a reversed comparison, because a reversed p-value is still uniform under `H0`. M1 can be
run only through a seam, which minor finding 1 covers.

**(6) Seed tags.** `IW_TAG = 0x49575431` differs from every tag in `src/`:
- `BALANCE_TAG`, `COUPLING_SEED_TAG`, `_COLLISION_TAG` and `_SIMULATION_SEED_TAG`;
- refute's tags 1 to 5 and `_LATENT_SEED_TAG = 3`;
- `0x5EED` (`longitudinal/structural.py:879`), which 2.7 does not name;
- the `[seed, fold]` streams of `_rule_learners.py:105`.

Minor finding 4 covers the open points: the order of members within the one stream, and the
cache-budget registry.

**(7) Cost per call.** Major finding 1.

## Major

**M-1. The cost model and the work cap understate redraw time by 4 to 8 times. The redraw now runs
in the cheap validation battery.**

*Evidence.* 2.3 counts `2 n` multiply-adds per draw and shares balance's `_WORK_CAP = 6 · 10^10`,
which 2.7 calibrated to about 30 s of balance's multiply-adds. A redraw is dominated by drawing `n`
uniforms per draw per member, and a matrix product with the `n × G` group code costs `G n`, not `2 n`.
`cost.py` on one thread, B = 2000, one member:

| n | uniforms only | dense one-hot product | sorted `reduceat` | the plan's count `2Bn` |
| --- | --- | --- | --- | --- |
| 2,000 | 0.05 s | 0.07 s | 0.06 s | 8e6 |
| 10^5 | 0.71 s | 1.35 s | 1.08 s | 4e8 |
| 10^6 | 8.1 s | 16.7 s | 10.9 s | 4e9 |

That is 2 to 4 ns per unit of the plan's work count, against about 0.5 ns for balance. So a call just
under the IW cap takes minutes, not 30 s. For example, a binary fit at `m = 4` has two members, and
its cap falls at `n = 7.5 · 10^6`, which is about 240 to 500 s. At `n = 10^6` every
`nuisance_diagnostics` call gains about 16 to 33 s.

`validate_result` (`assessment.py:6230`) is documented as "cheap, cache-only checks", and it runs
`nuisance_models()` argument-free. So does every `run_all` and every `learners()` check, which means
the redraws run by default on large fits.

The declared-study budget (5.3) was not updated for redraws. That matters wherever a cell at
`n = 10^5` computes the nuisance reading, at about 2.5 s per fit for two members.

*Remediation.*
- Give the inverse-weight member its own work count in drawn row-indicators, `B · n · members`, with
  its own cap calibrated by timing. For example, about `5 · 10^9` gives about 30 s.
- Or keep `_WORK_CAP` and weight the IW count by the measured ratio. Either way, state the B-reduction
  step that 2.7 has (reduce B down to `200 m` before falling back), or say why IW has none.
- State the draw kernel. Sorting by group with `reduceat`, or a per-draw `bincount`, beats the dense
  one-hot product.
- State the validation-battery cost at `n = 10^5` and `10^6`, and either accept it in writing or give
  `validate_result` the fallback at a lower cap.
- Update 5.3's budget, or state that the `n = 10^5` balance cells do not compute the nuisance
  reading.

**M-2. `nuisance_models(random_state=)` conflicts with the validation battery's contract and with the
facade cache.**

*Evidence.* Section 3 (`assessment.py` row) adds `random_state=None` to `nuisance_models` and says
"`run_all` passes its own resolved seed where it has one". Three parts of the code do not allow this
as written:
- `VALIDATION_OPERATIONS` (`assessment.py:160-170`) lists `nuisance_models` as an operation that
  "takes none" (no parameters). `assess_result` (`:6271-6290`) refuses a caller argument for any owned
  operation that accepts arguments, and the battery's row comes from `validate_result`, which calls
  it argument-free. So `run_all`'s seed never reaches the nuisance row. Once the method has a
  parameter, `assess(arguments={"nuisance_models": {"random_state": 1}})` changes from a `TypeError`
  to a `CapabilityError`.
- The facade caches under `_cached(self._result, "diagnostics.nuisance_models", (), {}, compute)`
  (`:4202`). Unless `random_state` enters the key, a second call with another seed returns the first
  call's reading.
- The capability rows carry `accepts_random_state` (`:306-403`), and "no new capability row" leaves
  unsaid whether the `nuisance_models` rows change.

*Remediation.* Pick one design and write it into section 3, with a test for each part:
- (a) The battery's nuisance row uses the fit's seed (argument-free). `run_all` does not pass a seed.
  `nuisance_models(random_state=)` puts the seed in the cache key, and the comment at `:160-169` is
  updated, because `nuisance_models` now has a parameter.
- (b) Or drop `random_state=` from `nuisance_models`. It then always resolves the fit's seed, or
  fresh entropy, and records it, and only `inverse_weight_calibration(result, random_state=)` takes a
  seed.

Either way, state that `nuisance_diagnostics` and `inverse_weight_calibration` give the same `p` for
the same seed.

**M-3. The chi-square fallbacks are gated only at 0.05, where the tail problem is invisible, and the
new printed sentence claims redraws on those paths.**

*Evidence.* Rev 8's chi-square reference passed at 0.05 (0.049 to 0.055) and failed only at the
member level `0.0125`. Rev 9 keeps that reference for clustered fits and above the cap, but gates
both paths only at 0.05 (S3, S1N). It only records the member-level rate (P0-d's `n = 10^5` arm).
S1N also runs on L0, the law without the low-score tail. Measured through the shipped `member`
(`fallback.py`, `recompute.py`):

| path | law | member rate at `0.0125` (99% upper bound) | at 0.05 |
| --- | --- | --- | --- |
| clustered | LC `σ_b = 2` (P0) | 0.0090 (0.0152) | 0.0545 |
| clustered | LC `σ_b = 2.5` (P0) | 0.0140 (0.0214) | 0.0490 |
| clustered | LC `σ_b = 3` (P0) | 0.0125 (0.0196) | 0.0470 |
| clustered | L1-type, `σ_b = 2`, 200 × 10, 20,000 draws | 0.0130 (arm 0 0.0133) | 0.049 |
| large, no draws | L1 oracle, `n = 10^5`, 3,000 draws | 0.0140 (0.0198) | 0.041 |

The excess is small and partly within Monte Carlo error. Even so, two of the clustered rungs and the
large L1 cell have 99% upper bounds above the 0.01875 that P0-d applies to the redraw. The reading
quotes only the `σ_b = 2` value. On the L1-type clustered law, 23 of 14,000 members (0.16%) were
`IW_NOT_PSD`. P0-e saw none on LC.

The new `IW_CANNOT_SHOW` line ("The p-values redraw each indicator from the score...") is printed on
every reading. On a clustered fit, or above the cap, it is false. Unlike balance's `normal_large`
note, no note says the call is above the cap.

The red-cell text offers "a forced `draws=`" for inverse weights, but neither
`inverse_weight_calibration` nor `nuisance_models` has a `draws=` parameter (section 6).

*Remediation.*
- Gate the large-call fallback at the member level on L1. This is a statistic-only cell, about 0.08 s
  per draw at `n = 10^5`. For example, R = 10,000 with a ceiling of 0.01875 passes with probability
  0.92 at a true 0.014. Or declare that path descriptive at the member level and print its measured
  rate.
- For the clustered path, a member-level gate at S3's R = 3,200 passes with probability only 0.66 at
  an exact 0.0125. So record the member-level rate in C4 for LC, and quote it in the docs and in the
  printed note.
- Make the redraw sentence conditional on `reference`.
- Add a `chi_square_large` note in the style of 2.7's `normal_large` note.
- Either add `draws=` to `inverse_weight_calibration` or remove the red-cell remedy.
- Quote all three LC rungs in `p0-reading.md`.

## Minor

1. **M1 needs a named seam.** The mismatch form mutates the observed statistic and leaves the shipped
   draws alone. If `_member_draws` computes `W` and every `W*` with one routine, as it naturally
   would, a monkeypatch cannot mutate one without the other. Recomputing the reference in study code
   would test the study, not the shipped path. *Remediation:* name the seam in section 3 and in M1's
   row, for example a private `_observed_moment` that is called only for the observed statistic, or
   `_member_draws` returning `W*` for the study.
2. **`member` does not know `m`.** On the row branch, `member` is built before the family size is
   known, and `members` sets the finding. With `B = max(2000, 400 m)` the draws must run after `m` is
   fixed. P0-d's "through the shipped `member` ... at its default B (`m = 4`)" needs `member` to take
   `m` or `B`. *Remediation:* give `member` a `draws` argument, set by `members`, and say so in
   section 3.
3. **The P0 and declared budgets omit redraw time.** P0-d's rerun is 20,000 draws × 2 members × about
   0.06 s, about 0.7 CPU-hours. The declared study's 14,600 fits each add about 0.1 to 0.15 s at
   `n = 2000`, plus M-1's `n = 10^5` cases. *Remediation:* restate both budgets.
4. **The stream and member order, and the RNG-site registry.**
   - One stream, `SeedSequence([seed, IW_TAG])`, serves every member in sequence. So a member's `p`
     depends on the member order and on each earlier member's B. *Remediation:* spawn one child per
     member in a fixed order (`SeedSequence([seed, IW_TAG]).spawn(len(members))`), or state the order.
   - `tests/unit/test_assessment_cache_budget.py` keeps an allowlist of RNG sites (`_SAFE`, `:830-900`;
     balance's site is at `:898`). Add the new site to section 3 and section 4.
   - Name `0x5EED` in 2.7's tag list.
5. **No unseeded-fit marks in the battery.** An unseeded fit now calls `note_fresh_entropy()` from
   `validate_result`, which used to be deterministic. *Remediation:* state the effect on
   `recording_marks()` and on saved results. Test 32(c) covers only the direct call.
6. **The learned-score size claim has no number.** 2.3 says the size "is measured on out-of-fold
   learned scores, as for the balance bands", but no P0 or C cell records the member-level redraw rate
   on F1's fits. *Remediation:* record C4's member rate on F1 as well, and quote it. Review 9's
   reading: 0.002 at `n = 2000`, 0.006 at `n = 500`.

## Nit

1. 2.4, last paragraph: "the only approximation is the chi-square" is stale on oracle scores, where
   the redraw is exact.
2. Section 3 still names the table column "chi-square" (`_nuisance_summary.py` row) and the values
   `_iw_chi2` (`_learner_assessment.py` row), while the line text says "Wald ... by 2,000 redraws".
3. 2.3 says "above the cap, `n` exceeds about a million at `m = 6`". At `m = 6`, B = 2,400, so the cap
   is `6 · 10^10 / (4,800 · members)`, which is `n ≥ 2.1 · 10^6` even with six members. After M-1's
   recalibration the statement changes anyway.
4. 2.3's cost line: a product with the group-coded matrix is `G n` multiply-adds, not `2 n`, and
   drawing the uniforms dominates (M-1).

## Remediation (rev 10)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| M-1 | adopted: the cost model counts drawn indicators, timed at about 5.5 ns each; the kernel is `reduceat` on rows sorted by group; the cap is its own `_IW_DRAW_CAP = 2 · 10^9` (about 11 s), with the `B` reduction to `200 m` before the fallback; the battery cost (about 2.2 s at `10^5`, 11 s at `10^6`, cached once per result) is accepted in writing; the budgets are restated, and B2N's fits are stated not to compute the reading | 2.3, 3, 5.3 | - |
| M-2 | adopted, option (b): `nuisance_models()` stays argument-free and records the fit's seed or fresh entropy; only `inverse_weight_calibration` takes `random_state=`; the cache key and capability rows are unchanged; the same seed gives the same `p` (test 32(c)) | 2.3, 3, 4, 6 | - |
| M-3 | adopted: S1N becomes a member-level gate on L1 (R = 10,000, ceiling 0.01875); the clustered member-level rate is disclosed in C4, the note and the docs, with all three LC rungs quoted; the redraw sentence is conditional on `reference`; a `chi_square_large` note is added; `draws=` is added to `inverse_weight_calibration`, so the red-cell remedy is real | 2.3, 2.12, 3, 4, 5.2, 5.3, p0-reading.md | - |
| minor 1 | adopted: the seam is `_observed_moment`, called only for the observed statistic | 2.3, 3, 4 | - |
| minor 2 | adopted: `member(..., draws=None)`, set by `members` once `m` is fixed | 2.3, 3 | - |
| minor 3 | adopted: the P0 and declared budgets include redraw time | 5.3 | - |
| minor 4 | adopted: one child stream per member, in a fixed order; the `_SAFE` allowlist entry; `0x5EED` named | 2.3, 2.7, 3, 4 | - |
| minor 5 | adopted: the effect on `recording_marks()` and on saved results is stated and tested | 2.3, 4 | - |
| minor 6 | adopted: C4 records the member-level redraw rate on F1, and the docs quote it | 5.3 | - |
| nits 1-4 | adopted: 2.4's last paragraph, the column and value names (`Wald`, `_iw_wald`), the cap statement and the cost line are fixed | 2.3, 2.4, 3 | - |
