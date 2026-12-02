# X2 S2 `replicate-weight-ltmle`: design review, round 2

Reviewer: independent design re-review (Opus), 2026-12-02. Read-only. The code reviewed is tmle
`claude/project-thread-fx9gox` at 73975dbc ("S2 design-review fixes"), against round 1
(`s2-design-review.md`, verdict "fix then pilot"). I read the whole of
`tests/studies/replicate_weight_ltmle.py`, the diff of the properties module, the laws comment,
the design test and the tier entry, and the package's `LTMLE._replicate_refit` and
`refit_estimates` status path.

## Verdict: ship to pilot

Every blocker and major from round 1 is resolved, or resolved well enough that what remains is
reporting text. The design tests pass (17 passed, 6.6 s). I fed round 1's off-stream rows
(4,000 (L) draws, and 400 draws with both (R) parts) through the new `pilot_reading` /
`control_reading` / `pilot_decision`. The reading is sensible, and the decision reads `declare`
with every predictive G0 pass at least 0.98 (table below).

One new Major (N1) is a bias in how the pilot reads the (R) BRR centre. The fix touches only
`pilot_reading`, which the post-pilot test recomputes from the committed rows, so it does not
hold up running the pilot. **Fix N1 before the pilot is read, not before it runs.** The minors
can land with N1 or with the post-pilot commit.

### The new pilot code on round 1's off-stream draws

(`s2review2/delta.py`. Draws on stream `"s2review"`, which neither the pilot nor the property
stream reads.)

| arm | draws | withheld / allowance | paired ratio ± SE | centre ± SE | predictive G0 pass |
| --- | --- | --- | --- | --- | --- |
| linearized_brr | 4,000 | 0 / 79 | | 0.9857 ± 0.0114 | 0.982 |
| linearized_jkn (identity, not sized) | 4,000 | 0 / 79 | | 0.9857 ± 0.0119 | 0.979 |
| refit_brr | 400 | 5 / 12 | 1.0088 ± 0.0009 | 0.9943 ± 0.0113 | 0.996 |
| refit_jkn | 400 | 0 / 12 | 1.0005 ± 0.0006 | 0.9862 ± 0.0112 | 0.984 |

Controls: IID 0.678, cluster 1.237, JK1 mutation 1.4028. Decision: `declare`. Kurtosis of the
estimate: 2.99. (R) BRR bias: −0.030 SD on the shown draws, −0.043 SD on all draws.

---

## Blocker

None.

## Major

### N1. The (R) centre assumes the denominator SD(psi) is common, but the withheld (R) BRR draws are selected on psi, so the declared run's (R) BRR centre will read about 1.7% higher than the pilot predicts

**Evidence.** `pilot_reading` sets each (R) centre to `base_centre × ratio`. Here `base_centre`
is mean SE / SD(psi) over all 4,000 (L) draws, and `ratio` is the paired mean-SE ratio on the
draws both arms show. The docstring justifies this with "the routes share the point estimate".
That premise holds draw by draw. It fails for the set of draws: the declared run's G0 for an (R)
arm reads mean SE / SD(psi) over that arm's *shown* draws, and the withheld (R) BRR draws are not
random. On round 1's 400 draws:

- The 5 withheld draws have psi z-scores of −1.58, −0.67, +1.71, −3.07 and −1.66. Their mean z²
  is 3.6, against 1 for random draws.
- SD(psi | all 400) / SD(psi | R BRR shown) = **1.017** (bootstrap SE 0.012). The drop is
  dominated by the z = −3.07 draw.
- The expected effect at share p, to first order, is a factor of 1 + p (E[z² | withheld] − 1) / 2.
  At p = 1.25% and E[z²] ≈ 3.6 that is about 1.016.

The mean SE moves by less than 0.1%: the withheld draws' (L) SEs average 0.94 of the mean, but
there are only 1.25% of them. So the pilot reads (R) BRR at about 0.994, while the run will
centre near 1.010. At today's share this costs nothing (the pass at 1.010 is still above 0.99).
But the gap grows with the withheld share, and the withheld rule lets that share reach
12/400 = 3%. With the same selection, a 3% share moves the centre by about 4%, to about 1.035.
The predictive pass there is about 0.76, while the pilot would still have read about 0.99 and
returned `declare`. The pilot is meant to catch exactly this regime, and it currently cannot.

**Fix** (in `pilot_reading` only; the rows are unchanged):
- For each (R) arm, compute the correction k = SD(psi, all its draws) / SD(psi, its shown draws)
  on its 400 draws, with a paired bootstrap SE. Report k.
- Use `centre = base_centre × ratio × k`, and add k's SE to the delta-method sum. At 400 draws
  this raises the (R) BRR centre SE from 0.011 to about 0.016. The predictive pass at about 1.01
  is still about 0.97, so the decision does not change today.
- Change the docstring: the routes share psi per draw, not the shown set. Add a synthetic design
  test in which the withheld draws are the extreme-|psi| ones. The corrected centre should then
  match the direct shown-set centre on a large synthetic sample, and the uncorrected one should
  not.

If the added SE is unwelcome, run `refit_brr` alone to 1,000 draws instead (about 0.2 CPU-h at
0.7 s per draw). That halves k's SE. (R) JKn withholds nothing, so k = 1 for it, and its reading
is unaffected.

## Minor

- **n2. The control check compares a point ratio with the threshold, so it has no power margin.**
  `pilot_decision` passes a control when its pilot point ratio is on the declared side of its
  threshold. The declared rule, however, reads the 99% end of the run's paired interval. At the
  new cluster floor of 1.10, a pilot point of 1.105 reads `declare`, yet the run's lower end
  would clear 1.10 only about half the time. The same holds for IID near 0.80. The measured
  margins (0.678 and 1.237) make this moot today. Still, require the point to clear the threshold
  by z₀.₉₉₅ times the run's paired SE (about 0.004 at R = 5,600, so roughly ±0.01). Plan-pr2 §6's
  lever values (IID 0.76, cluster 1.10, from size.py) differ from the code's 0.80. Make the code
  and the plan text (being updated) name the same numbers.
- **n3. The pilot reads neither G1 nor G2 into the decision.** The reading reports bias but no
  coverage, and `pilot_decision` checks only G0, withheld and the controls. With measured coverage
  of 0.946 × (1 − 0.0125) this does not matter, but a pilot with coverage of about 0.905 would
  read `declare` and then fail G1. Add `coverage_t31` per arm to the reading, plus a predictive G1
  check: the exact 99% lower end at 5,600 draws, counting withheld draws as misses, is at least
  0.90 at the pilot coverage. A G2 check, the bias within the equivalence margin at 5,600, can go
  in the same place. Both are cheap.
- **n4. M2 is resolved in its minimal form, and the docstring overclaims.** The witness
  (`test_the_refit_measures_its_own_variance`) shows that (R) BRR differs from (L) BRR by more
  than 1e-4 on one draw. Its mutation, which replaces `_replicate_refit` with the linearized
  operator, then makes the two equal to 1e-10. I checked that the mutation really runs (the test
  passes and the equality holds). The properties module reports each (R) arm's paired ratio over
  linearized_brr with its interval. Together these rule out a refit route that returns the
  linearized number. They do not rule out partial degeneration. A refit that keeps the full fit's
  nuisances and re-targets only would also differ from (L) by O(1/n) and pass both checks.
  Round 1's per-replicate witness with frozen learners was the stronger option. Either add it, or
  soften the properties docstring, which says the ratio "shows the refit measured its own variance
  rather than returning the linearized one". Keep the second clause and drop the first, and lean
  on T24's refit tests and S1's A31m for "the refit really refits" (round 1, option b).
- **n5. `CONFIGURATION["identities"]` lacks S1's `arithmetic_witnesses` and
  `constant_evidence`.** The identity rows and the reason are recorded, and the mutation is
  labelled an arithmetic witness in a comment above `CONTROLS`. The configuration, which the
  record publishes, does not say so, and does not say that the evidence for the constants is
  t1–t4 plus the design test. Copy S1's two keys. The mutation still pairs with `linearized_jkn`,
  the identity row. That is acceptable now that the comment states it.
- **n6. The extend route has no extension size or cap.** `pilot_decision` returns `extend`, but
  nothing states how far the pilot extends, which part is extended, or what happens after a
  second short reading. The (R) centre SE is dominated by the (L) base SE, so the (L) part is the
  one to extend. State it in the docstring, for example: "extend the `linearized` part to 8,000
  draws, and each refit part whose withheld count or k drives the SE; a second short reading
  diagnoses". The rule itself is sound. It extends whenever the most favourable centre in the 99%
  interval passes at an exactly known centre, and it diagnoses a departure the pilot has already
  confirmed. This sits within guide/studies.md: it extends at least as often as the guide's
  plug-in rule, and it skips the extension only when the departure is confirmed. Clipping 1.0 into
  the interval is the right "most favourable" point, because `Margins().calibration_se_ratio` is
  symmetric about 1 and the run's SD does not depend on the centre.
- **n7. The post-pilot test does not check that the committed pilot is the declared one.**
  `test_the_committed_pilot_recomputes_and_licenses_the_run` recomputes the three reading files
  and, under `PILOT_READ`, requires `declare`. It would accept a pilot run with `--draws 400`, or
  one on a stream other than `"pilot"`. Assert each arm's draw count against `pilot_plan()`, as the
  reading's `draws` column records it.
- **n8. The (L) BRR row recomputes its own centre.** `pilot_reading` bootstraps `linearized_brr`
  twice: once for `base_centre` / `base_se`, and again inside the loop for the row it reports.
  The two SEs differ slightly (on the review rows the (R) delta used one value and the row shows
  0.01136). Reuse `base_centre` and `base_se` for that row, so that the reported (L) SE is the one
  the (R) centres were built from.
- **n9. `cpu_seconds` is per key, but the reading sums it per arm.** Each key's CPU is stamped on
  its first row, so `linearized_jkn` and the controls read 0, and `linearized_brr` carries the
  whole linearized part. Report CPU per part instead. This is cosmetic, but the budget update
  reads it.
- **n10. Leftover text.** The S2Law docstring (`replicate_weight_laws.py:233, 253`) and the study
  docstring (`:6, :35, :107`) still cite "plan rev 6 section 5.2" / "plan 5.2" as the declared
  law and R. Point them to plan-pr2 §11 (round 1, m7). Plan 5.2 and plan-pr2 §§6 and 11 still give
  the old law and the 0.5% share. I noted that, but that is plans text, being updated separately.
- **n11. The band stream is missing from the seed-disjointness test.** The band now uses
  `stream_seed(STUDY, "band", draw_seed)`, which is disjoint by construction (hashed labels
  `"band", <int>` against `stream, "L31", r`). `test_seed_streams_are_disjoint` does not include
  it, so add one line. The change moves no committed artifact: nothing is committed yet.

---

## Confirmed resolved

- **B1 (pilot G0 at 400 draws).** `pilot_plan` gives `linearized` (0, 4,000) and each refit
  part (0, 400). `run_pilot` passes the plan to the shared runner, and the properties module's
  `_aligned` reads a cross-part pair on the shorter range. The (R) centre reading is valid with
  its (R) draws limited to 400 and paired with the first 400 (L) draws. Psi agrees on the paired
  draws (I checked: the first 400 psi of the (L) file equal the (R) file's psi exactly). The
  product estimates the (R) arm's run centre, apart from N1. The paired ratio's SE is
  0.0006–0.0009, so the centre SE is the (L) SE (about 0.011). The design test covers declare,
  extend at 400 (L) draws, diagnose on a centre off by 0.08, and diagnose on 40 withheld draws.
- **The delta-method SE** `hypot(ratio·base_se, base_centre·ratio_se)` ignores the covariance
  between the 4,000-draw centre and the 400-draw ratio, because the 400 draws are a subset. That
  is immaterial. The ratio term is about 0.001 against 0.011, so even perfect correlation would
  move the SE from 0.0115 to at most 0.0123. The ratio fluctuates with SE_R − SE_L, which is
  nearly independent of the SE level and of psi.
- **The extend rule's logic.** It returns `extend` only when every failed check is a sized arm's
  G0, and only when each short arm passes at its most favourable 99% centre with the centre known
  exactly. Otherwise it returns `diagnose`. A failed withheld or control check always diagnoses.
  The identity arm is not G0-checked. See n6 for the missing extension size.
- **M1.** `IDENTITY_ARMS`, `identical_to` (which also requires two PSUs per stratum), `sized_arms`,
  `CONFIGURATION["identities"]` and `["sized_arms"]` are all in place, and the reading carries
  `identity_of`. Each is tested. See n5 for the missing configuration keys.
- **M2.** Resolved in its minimal form (see n4). The paired (R)/linearized_brr ratio is reported
  per (R) arm in the declared run with its interval. The design test pins (R) BRR ≠ (L) BRR, and
  the mutation makes the two equal.
- **M3.** `EXPECTED_WITHHELD_SHARE = {refit_brr: 0.0125, refit_jkn: 0}` is declared with its
  cause, and the laws comment is corrected and cites §11. The withheld rule is
  `withheld_allowance` = `s1.withheld_allowance(draws, 0.015)`, which allows 12 of 400. At a true
  rate of 1.25%, P(more than 12) = 0.002. S2 counts only `withheld` rows where S1 also counts
  `failed_refits > 0`. The two are equivalent for LTMLE: `refit_estimates` sets
  `replicate_refit_plugin` on any failed replicate (`inference/replicate.py:983`), and
  `_replicate_refit` drops none. The reading reports bias over the shown draws and over all
  draws.
- **Where `withheld_allowance` applies.** It applies only in the pilot's decision, as in S1, where
  the rule decides whether an (R) type stays a declared positive. In the declared run a withheld
  draw is a G1 miss and is left out of G0. The properties module reports the share and its exact
  99% upper end but does not gate on it. This is consistent with S1 and correct: G1 already
  prices the share. N1 is the one place the selection of withheld draws still matters.
- **M4.** `pilot_decision` codifies the declare, extend and diagnose routes. `write_pilot_reading`
  writes `pilot-reading.csv`, `pilot-controls.csv` and `pilot-decision.csv`. The post-pilot test
  recomputes all three from `PILOT_DIR/pilot-rows.csv.gz`, requires `declare` under `PILOT_READ`,
  and requires `PILOT_READ` to be false while no pilot is committed. See n7 for the missing check
  of the committed pilot's shape.
- **m1.** `kurtosis` is the Pearson kurtosis of the (L) estimates, and `g0_pass_at_pilot`'s
  docstring says so. `bootstrap=False` is right: the MC term is for S1's bootstrap-replicate
  arms, and S2 has none.
- **m2.** The budget is 6 CPU-h: 5,600 × (0.16 + 0.7 + 1.4) s = 3.5 CPU-h, plus the primary and
  the pilot, with margin. The pilot is 0.5 CPU-h, against an estimate of 0.41 CPU-h (0.18 for
  (L) and 0.23 for (R)).
- **m3.** The mutation is labelled an arithmetic witness in the `CONTROLS` comment (see n5).
- **m4.** `CLUSTER_WITNESS_FLOOR = 1.10`, above the band. The measured 1.237 clears it.
- **m5.** The band has its own stream (see n11).
- **m6.** The width spy now requires every fractional fit to be (width 3, `interactions` 3). A
  Q1 pooled over A1 (width 4, fractional) would fail. A 0/1 target falls to `interactions = 1` by
  construction, so the other half of round 1's suggestion would be a tautology.
- **m8.** The G2 / G0 sharing and the identity are stated in the properties docstring.
- **Tier.** `replicate_weight_ltmle_design` has joined `ONCE` in `tests/tiers.py`.
