# X2 S2 `replicate-weight-ltmle`: design review before the pilot

Reviewer: independent design review (Opus), 2026-12-02. Read-only. The code reviewed is on tmle
`claude/project-thread-fx9gox`: `tests/studies/replicate_weight_laws.py` (`S2Law`),
`tests/studies/replicate_weight_ltmle.py`, `tests/studies/replicate_weight_ltmle_properties.py`
and `tests/unit/test_replicate_weight_ltmle_design.py`. The plans read are plan.md 5.2,
plan-pr2.md sections 6, 10 and 11, size.py, s1-declaration.md, design-review*.md and
guide/studies.md.

## Verdict: fix then pilot

The law, the learner and the controls are sound. The truth is exact. Every node is correctly
specified on the designs LTMLE actually passes to the learner. The controls separate from the
thresholds by wide margins. G0, G1 and G2 have ample power at R = 5,600 at the centres I measured.

One defect stops the pilot from doing its job. The pilot's G0 gate cannot pass at the declared
400 pilot draws, even for an arm that is calibrated exactly (B1). The remaining findings concern
what the record claims and what the pilot decides: the identity arm, the (R) refit path, the
withheld share, and an uncodified pilot rule. All of them can be fixed before the pilot, cheaply.

### Measurements made for this review (off-stream, so no peek at the pilot or property streams)

All draws used `draw_seed("L31", r, "s2review")`, a stream that neither the pilot nor the
declared run reads. Scripts are in the session scratchpad (`s2review/`).

| measurement | draws | result |
| --- | --- | --- |
| (L) BRR SE-ratio centre | 4,000 | **0.986 ± 0.011** (c4(31) = 0.992); coverage at t(31) 0.946; bias −0.012 SD; kurtosis of psi 2.99, of SE 3.01 |
| (L) JKn | 4,000 | the same as (L) BRR to every digit (the identity) |
| paired IID / (L) BRR | 4,000 | 0.678 (per-draw range 0.46–1.32) |
| paired cluster / (L) BRR | 4,000 | 1.237 (per-draw range 0.89–2.39) |
| paired JKn-with-JK1 / (L) JKn | 4,000 | 1.4028 on every draw (exact) |
| paired (R) BRR / (L) BRR | 400 | 1.009 (per-draw SD 0.019) |
| paired (R) JKn / (L) BRR | 400 | 1.0005 (per-draw SD 0.012) |
| (R) BRR withheld | 400 | **5 / 400 = 1.25%**, 99% CP [0.27%, 3.5%]; each is one failed half-sample |
| (R) JKn withheld | 400 | 0 / 400 |
| (R) point estimate vs (L) | 400 | identical (max difference 0.0) |
| oracle effective df of BRR (Satterthwaite over strata) | 3,000 | 28.2 (c4 0.9912 against 0.9920 at 31); stratum shares of variance 0.56–1.57× the mean |
| oracle IID/strat and cluster/strat | 3,000 | 0.680, 1.239 (plan-pr2 §11: 0.677, 1.226) |
| wall time, 4 workers | | 4,000 (L) draws in 199 s; 400 draws with all three parts in 223 s, about 2.2 CPU-s per draw |

---

## Blocker

### B1. At 400 draws the pilot's G0 gate rejects even an arm that is calibrated exactly, and the gate departs from guide/studies.md

**Evidence.** `pilot_reading` (`replicate_weight_ltmle.py:559-598`) bootstraps each arm's centre
over the pilot draws and feeds `centre_se` into `g0_pass_at_pilot` → `s1.g0_pass_at`. That
function widens the predictive SD to `hypot(sd, centre_se)`. The module docstring
(`:37-40`) says that a positive whose predictive pass is below `ARM_TARGET = 0.90` *stops the
declaration*. At `PILOT_DRAWS = 400` the centre SE is about 0.036, which I computed with the
module's own functions:

| pilot draws | centre SE | predictive pass at c4(31) | at a centre of 0.975 |
| --- | --- | --- | --- |
| **400** | 0.036 | **0.766** | 0.678 |
| 1,000 | 0.023 | 0.919 | 0.792 |
| 2,000 | 0.016 | 0.975 | 0.861 |
| 4,000 | 0.011 | 0.994 | 0.914 |

The 400-draw sample I ran shows the same spread: its (L) centre read 1.031 ± 0.040, while the
4,000-draw centre read 0.986 ± 0.011. A perfectly calibrated LTMLE therefore fails the gate at
400 draws about 23% of the time *as computed*, and it reads 0.77 < 0.90 *in expectation*. The
pilot would stop all four positives.

The gate also departs from `guide/studies.md` §Sizing. When pilots of a few hundred draws leave
the predictive SD near half the band, the guide says to "size each arm at target ... **extend the
pilot** of any arm whose plug-in pass probability is below 0.90, and diagnose a confirmed
departure". The guide's response is to extend the pilot, not to stop the declaration. S1 met the
same problem by reaching centre SEs of 0.004 to 0.006 with an oracle Monte Carlo and an extended
pilot (`s1-declaration.md:83-85`). S2 dropped that route (`G0_REPORTING_ONLY = {}`, `:253-255`)
but kept S1's predictive gate.

**Fix.** The (L) part costs 0.16 s per draw, so a precise centre is cheap:
1. Give the pilot a per-part plan, as S1's `PILOT_PLAN` does: **(L) to 4,000 draws** (about
   0.2 CPU-h) and **(R) BRR and (R) JKn to 400 draws** (about 0.25 CPU-h).
2. Read each (R) centre as **the (L) centre × the paired (R)/(L) mean-SE ratio** on the shared
   draws. This is valid because (R) and (L) share the point estimate on every draw, so the SD of
   psi in the denominator is common: I measured a maximum |psi difference| of 0.0. The paired
   ratio's SE at 400 draws is about 0.001 to 0.002 (per-draw SD 0.019 and 0.012), so each (R)
   centre is known almost as well as the (L) centre. Implement this in `pilot_reading` and give
   it a unit test.
3. State the rule from the guide: an arm whose *plug-in* pass is below 0.90 is extended. Only a
   departure confirmed after the extension stops the declaration for diagnosis.

At the centres measured here (0.986 for (L), about 0.995 for (R) BRR, about 0.986 for (R) JKn),
the predictive pass at a centre SE of 0.011 is 0.983 to 0.996.

---

## Major

### M1. The (L) JKn row is the (L) BRR number, but the record counts and registers it as a second measurement

**Evidence.** With two PSUs per stratum, (L) JKn equals (L) BRR (design test `:137-144`; in my
4,000 draws the two agree to every digit). plan-pr2 §11 says that "the record counts them as one
measurement", but the code does not:
- `CELLS["L31"]` gates both rows as separate positives (`replicate_weight_ltmle.py:240-251`);
- no S1-style `IDENTITY_ARMS` / `sized_arms` exists (S1: `replicate_weight_tmle.py:1013-1033`);
- `CONFIGURATION` has no `"identities"` block (S1: `:1959-1970`, review N1 and design-review-2
  N3);
- the mutation `jkn_with_jk1_constants` pairs with `linearized_jkn`, which is itself the
  identity.

plan-pr2 §6 registers `T60.linearized_in_sample_jkn`. That row would rest on a number that
contains no JKn-specific information at n_h ≠ 2.

**Fix.** Add `IDENTITY_ARMS = {"linearized_jkn": "linearized_brr"}` and a
`CONFIGURATION["identities"]` block that names the identity rows and the arithmetic witness, as
S1 does. Keep the row published, but out of the family count; the family-pass statement then
counts three distinct positives. On the evidence page and the T60 row, say what supports (L) JKn
for LTMLE: the identity at n_h = 2, the operator's constant tests (t1 to t4), and S1's S3 cell
(n_h = 3) for the shared (L) operator, which is the same code applied to LTMLE's stored curve.
Pair the mutation with `linearized_brr`, or state that it pairs with the identity.

### M2. No control in S2 fails if the (R) path silently returns the (L) variance

**Evidence.** Under the correct specification, (R) and (L) agree to O(1/n): I measured paired
ratios of 1.009 for BRR and 1.0005 for JKn. If the refit route degenerated to the linearized
operator (refits skipped, frozen, or read from the full fit), both (R) arms would pass G0, G1 and
G2 unchanged, and no S2 control would turn red. S1 set the bar here. Its A31m refit-path control
uses a misspecified cell where (L)/(R) is 1.39, and a deliberate-mutation witness with frozen
learners that turns it red (`s1-declaration.md:93-96, 107-110`, design review 3 S3). S2 has only
one weak check: `refit_jkn` SE differs from (L) BRR at `rel=1e-6` on one draw
(`test_replicate_weight_ltmle_design.py:144`). It has nothing for (R) BRR.

**Fix.** Do one of the following, and say on the evidence page which one S2 has:
- (a) Report the paired (R)/(L) ratio per type with its 99% interval, as S1 reports A31m's. Add a
  design-test witness on a fixed draw: the 32 BRR and 62 JKn per-replicate (R) estimates differ
  from the (L) replicate estimates (psi + the replicate operator applied to the curve) by more
  than a stated floor, with a mutation (learners frozen to the full fit) under which they collapse
  to it.
- (b) Lean explicitly on the shipped T24 refit tests and S1's A31m. State that S2's (R) rows show
  calibration but do not by themselves show that the refit happened.

I recommend (a). It costs one fit.

### M3. (R) BRR withholds about 1.2% of draws, not the "none of 60" or 0.5% the declaration states, and the mechanism is a feature of the law

**Evidence.** In 400 off-stream draws, 5 (R) BRR fits withheld their interval (1.25%), each
because exactly one half-sample failed with "GLM: the information matrix is singular". I
reproduced the failure on draws 47 and 177. The cause is quasi-separation in the always-arm
outcome regression (main effects on (W, V, S, L1), about 600 positively weighted followers). In
that half-sample, V = 1 occurs only in S = 1 strata, where P(Y = 1 | always) is about 0.97, and
every V = 1 follower has Y = 1. JKn never failed (it drops only one PSU). The figures stated
elsewhere are stale:
- `replicate_weight_laws.py:237` says "separated in none of 60 refit parts", and cites "plan-pr2
  section 10" where it means §11;
- plan-pr2 §11 says 2 of 400 parts (0.5%). Pooled with mine, the BRR share is 7 of 600, about
  1.2%.

The share is close to `WITHHELD_RATE = 0.015` (`:115`). G1 still passes easily: 0.946 × 0.988 ≈
0.935 against a floor of 0.90. But G0 reads only the shown draws, and the withheld draws are
selected, not random: they are the draws with few V = 1 PSUs in low strata.

**Fix.**
- Correct the comment and §11, and declare the expected (R) BRR share (about 1.2%) and its
  mechanism.
- Codify the pilot's withheld rule (S1's binomial-quantile rule, which allows 12 of 400 at 0.015)
  as a function the post-pilot test calls.
- Report the shown-versus-all-draws bias of psi for (R) BRR, so a reader can see that the
  exclusion moves nothing.
- Optional, if the pilot reads a share above about 1.5%: lower the outcome intercept (for
  example −0.3 → −0.8), which takes the V = 1, S = 1 cell off the boundary. Then recheck the
  control ratios on the oracle. Do not add a ridge or Firth penalty to the learner, because it
  must stay parametric and correctly specified.

### M4. The pilot's decisions are prose only: no rule function and no post-pilot test

**Evidence.** `run_pilot` (`:775-800`) writes `pilot-reading.csv` and `pilot-controls.csv`, and
`PILOT_READ` blocks the run (`:112`, `properties.py:236-241`). Nothing codifies what the pilot
decides:
- the control-ratio rule that would raise c_V or c_S (plan-pr2 §6: "stays unless the pilot's
  ratios fall outside size.py's pessimistic values", that is IID 0.76 and cluster 1.10);
- the withheld rule (M3);
- the G0 extend-or-diagnose route (B1);
- the budget update.

No design-test function reads the committed pilot. S1 had both `PILOT_ROUTE` and
`_check_the_committed_pilot`, which recomputes the reading from committed rows (design-review-2
N2).

**Fix.** Add `pilot_route(reading, controls) -> {arm: "proceed" | "extend" | "diagnose"}` and a
lever rule, stated as numbers before the pilot runs. Add a design-test case that, once
`PILOT_READ` is true, recomputes `pilot_reading` and `control_reading` from the committed
`pilot-rows.csv.gz` and checks the declared route and R against them.

---

## Minor

- **m1. The pilot uses the wrong kurtosis.** `pilot_reading` passes `stats.kurtosis(se)`
  (`:581`), but the `(kurt − 1)/4` term of `se_ratio_sd` is the kurtosis of the *estimate*: it
  is the sampling variance of SD(psi). S1 reads the estimate (`replicate_weight_tmle.py:1148`,
  `_pilot.py:179`). The two are about 3.0 here, so nothing moves today, but fix the input and the
  docstring (`:552-553`).
- **m2. The budget is stale.** `BUDGET_CPU_HOURS = 60` and its comment (`:119-120`) assume
  0.3 s per fit. The measured cost is about 2.2 CPU-s per draw over all parts, so 5,600 draws
  take about 3.5 CPU-h, and with the primary (1,000 × 0.16 s), a 0.5 CPU-h pilot (B1) and a 25%
  margin the total is about 5 CPU-h. Update the constant and `PILOT_CPU_HOURS`, and the placement
  under guide/studies.md.
- **m3. The mutation control is an arithmetic witness.** `jkn_with_jk1_constants` reads exactly
  √(2·61/62) = 1.4028 on every draw (design test `:147-151`; 4,000 draws here). It cannot fail at
  study scale unless the code changes. Label it as an arithmetic witness in the configuration
  (with M1), and say that the evidence for the constants is t1 to t4 and the design test, as S1
  does (design-review-2 N3).
- **m4. The cluster witness's floor is weaker than the G0 band.** A floor of 1.05 sits inside
  [0.93, 1.07], so a witness reading 1.06 would pass its rule while the same variance would also
  pass G0. That does not change its stated purpose ("not the cluster IC relabelled",
  plan.md:924), and S1 used the same floor, but at the measured 1.237 the floor could be raised
  to 1.10 (the predictive pass is still about 1). Then the witness also shows that G0 would
  reject the stratum-blind variance. This is the reviewer's suggestion and is not required.
- **m5. The band reuses the data seed.** `_estimate_row` passes the draw seed to
  `simultaneous_bands(random_state=seed)` (`:461`, `:435`), the same integer that
  `LAW.draw` seeds `default_rng` with. The multiplier draws then reuse the bit stream that drew
  the sample. The band is reporting-only, but give it its own label, for example
  `stream_seed(STUDY, "band", cell, replicate)`.
- **m6. The width spy does not tie the saturated fits to their nodes.**
  `test_ltmle_hands_the_learner_the_designs_the_specification_reads` (`:100-115`) checks only
  that the widths are a subset of {3, 4, 5}. I spied on the fits: g1 is (2,480 × 3), g2 is pooled
  (2,480 × 5), the outcome regressions are followers-only width 4 (1,244 and 392 rows), and the
  first sequential regressions are width 3 with a fractional target and `interactions=3` (1,536
  and 944 rows). Every node is correctly specified. Assert the pairing so that a regression which
  pools Q1 over A1 (width 4, fractional, which falls to main effects and is misspecified) fails:
  every fractional fit has width 3 and `interactions == 3`, and every 0/1 fit has
  `interactions == 1`.
- **m7. Stale text.** plan.md 5.2 still gives (2.0, 1.0), m = 20, a 60 CPU-h budget, and fits
  with up to 16 saturated cells. The S2 docstring still says "plan rev 6 section 5.2"
  (`replicate_weight_laws.py:252`). Point both to plan-pr2 §11 as the declared law.
- **m8. G2 and the G0 denominators are shared.** All four positives share psi, so G2 is one
  measurement read four times, and the SD(psi) in every G0 ratio is common. Say so beside the
  family pass probability: the effective family is (L), (R) BRR, (R) JKn, all correlated through
  SD(psi).

---

## Checked and found correct

- **The truth is exact.** `S2Law.truths` enumerates the equal-share strata, V given the stratum,
  and W ~ Bern(0.5). The design test checks it against a 2,000,000-unit interventional Monte Carlo
  within 5 SE, with an S-dropping mutation (`:37-54`). Selection reads only W, which every node
  conditions on, so each node's conditional law is the population's. The weights
  1/(n_h m p_i) give each stratum an equal share (about 200 per stratum).
- **The stratification lever works.** Oracle IID/strat is 0.680 and cluster/strat 1.239. On
  fitted nuisances the paired ratios are 0.678 and 1.237 (4,000 draws). Both controls clear their
  thresholds by 0.12 and 0.19. The paired-interval half-width at R = 5,600 is about 0.004 (about
  0.013 even at 400 pilot draws), so the power of each control is about 1.
- **The effective df is close to 31.** The oracle effective df is 28.2, the c4 shift is 0.0008,
  and the CV of the SE is 0.134 against 0.128 for χ²₃₁. Reading G0 against c4(31) and G1 at t(31)
  is therefore appropriate. The measured (L) centre of 0.986 ± 0.011 is consistent with c4.
- **R = 5,600 is enough.** At the measured centres (L 0.986, R BRR about 0.995, R JKn about
  0.986) and kurtosis 3.0, each arm's G0 plug-in pass is at least 0.999, and the family pass is
  above 0.997. G1: the measured coverage of 0.946 × (1 − 0.012) gives a 99% CP lower end far
  above 0.90. G2: the measured bias is −0.012 SD (−0.045 at 400 draws), against an equivalence
  half-width of about 0.034 SD at R = 5,600 and a margin of 0.25. The same holds at size.py's
  kurtosis of 3.5.
- **Every node is correctly specified.** I traced the designs LTMLE passes to the learner (m6).
  g1 and g2 are main-effects logistic in the law's own terms (g2 has no S and is pooled with A1).
  The outcome regressions on the followers have their A columns constant, so the A·V and A·S
  terms become main effects in V and S. Each Q1 is the 8-cell saturated fit of a fractional
  target. The 1,000,000-row node test with its omit-S mutation is right. A cell with zero
  replicate weight in a fractional saturated fit is aliased, not separated, which is correct for
  a refit because those rows carry zero replicate weight.
- **Positivity.** The smallest regimen probability is about 0.08 (the never arm). No full-sample
  (L) fit failed in 4,000 draws.
- **The identity is right.** (L) BRR equals (L) JKn to 1e-10 at n_h = 2, the design test pins it,
  and (R) JKn differs from it. Only the record's accounting needs the fix in M1.
- **The df.** Every arm reports 31, checked against the package (`:129-134`). The mutation's
  `degf` is 31.
- **Seed streams.** `stream_seed(STUDY, stream, cell, replicate)` for draws, `replicate_seed` for
  the primary, and `stream_seed(record, FAMILY, cell)` for verdict bootstraps are disjoint (design
  test `:176-184`). The parts of one draw read the same sample, by design. The pilot cannot read
  the property stream (`properties.py:234-235`).
- **The run gate.** A declared run and the declared primary both refuse until `PILOT_READ`
  (`:187-192`).
- **The withheld accounting.** A withheld or lost (R) draw counts as a G1 miss and is excluded
  from G0, as in S1. Controls are read only on the paired draws where both are shown.
- **Timing** agrees with plan-pr2 §11.

## What the pilot must decide before the declared run

1. Each positive's centre: (L) directly from 4,000 draws, each (R) as the (L) centre × the
   paired ratio. The route (proceed, extend or diagnose) follows the guide (B1, M4).
2. The paired control ratios on the pilot draws against the declared lever rule: proceed if IID
   is at most 0.76 and cluster at least 1.10, otherwise raise c_S (M4).
3. The (R) BRR and (R) JKn withheld shares against the codified rule, and the separation
   mechanism confirmed (M3).
4. The kurtosis of the estimate (m1), then the confirmation that R = 5,600 holds at the pilot
   centres. Do not move R upward to pass a gate: guide/studies.md forbids buying replications.
5. The measured CPU, so the budget and placement can be updated (m2).
6. Committed artifacts that the post-pilot design test recomputes (M4).
