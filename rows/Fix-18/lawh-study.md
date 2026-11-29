# Fix-18 law H: the `mtp-ratio-second-order` study declaration

Rev 6, 2026-11-29: the decision is re-scoped to the plan's rev 3 (Eric, 02:01Z; below, **Decision
(rev 6)**). Rev 5 answered `lawh-design-review.md` (round 1: queue after fixes; 2 blockers, 4
should-fix, 2 nits, 1 decision finding), `lawh-design-review-r2.md` (round 2: 1 blocker, 6
should-fix, 6 nits), `lawh-design-review-r3.md` (round 3, partial: 2 should-fix, 5 nits) and
`lawh-design-review-r4.md` (round 4: queue as is; 1 should-fix, 5 nits). Rev 6 answers
`lawh-design-review-r5.md` (round 5, on rev 6: queue after fixes; 5 should-fix, 5 nits). The pilot
runs at `b87dbcd`; the reader and the sizing rule below are at `572bb65`, which changes nothing the
pilot's fits compute. Implements `default-change-plan.md` (rev 3), "Law H". Code: cleverly-tmle
branch `claude/fix18-lawh` (on `claude/fix18-default` b28b848), commit `572bb65` (pilot fits at
`b87dbcd`):

| file | what |
| --- | --- |
| `tests/studies/mtp_ratio_second_order_law.py` | the law, truth, exact EIF, oracle learners |
| `tests/studies/mtp_ratio_second_order_run.py` | the arms H1 to H5, one LTMLE fit per draw, resumable lanes |
| `tests/studies/mtp_ratio_second_order_read.py` | the declared readings, the decision, the pilot rule |
| `tests/unit/test_mtp_ratio_second_order_law.py` | 25 fast tests (about 30 s on 4 cores) |

`lawh/matched_constants.py` computes the sizing rule's matched-law constants from the Stage 2, 3
and 4 artifacts; the reader holds them as `MATCHED`.

## Law

As the plan states. W1 ~ Bernoulli(1/2), W2 ~ N(0, 1), W3 ~ U(0, 1). At node t the dose is the
mixture pi N(mu1, sd1²) + (1 - pi) N(mu2, 0.6²), truncated as a whole to [0, 6], with
pi = expit(0.5 W1 - 0.8 W3), mu1 = 2.0 + 0.8 sin(W2) (+ 0.5 A1 at node 2),
sd1 = exp(-0.2 + 0.3 W3), mu2 = 3.5 + 0.3 W2² (+ 0.3 A1 at node 2). L2 and Y are the continuous
law's forms plus 0.3 W2 - 0.4 W3. The node-2 dose does not read L2. Plans act at node 2 only:
`natural`, `up` (+0.5, held past 5.5), `scale` (x 1.25, held past 5.5).

Node-2 dose: 57% of the mass at or below 4.4 (where `scale` moves), 21% above 5.0 (where `up`
holds), 7% above 5.5. The true node-2 ratio reaches 10.1 (`up`) and 45 (`scale`) on 10⁶ draws.

**Truths** (`TRUTH`): E[Y] = 0.502351200636 (natural), 0.521168747630 (up), 0.524790518979
(scale); contrasts +0.01882 and +0.02244. Doubling every order moves them by 5e-12. W2 uses a
composite Gauss-Legendre rule on the normal density over [-8.5, 8.5], not Gauss-Hermite:
Hermite at 80 nodes was still 1.4e-8 off, since mu2 = 3.5 + 0.3 W2² leaves [0, 6] near |W2| = 2.9.
A 10⁷-draw simulation (the sampler's inverse CDFs, independent of the quadrature's density)
agrees within 4 SE.

**Witnesses.** On the moving region of `scale`, the best per-history quadratic in the dose leaves
an RMS residual of 0.036 to 0.136 in the true log ratio (0 on the continuous law). The ratio
satisfies E[r f(A) | h] = E[f(d(A)) | h] to 1e-10 at four histories, and dropping the Jacobian
(scale) or the hold (up) breaks it by more than 1e-3.

**EIF.** Theorem 2 of Díaz et al. (2023) on the exact nuisances; r1 = 1, so
D = m2(d(A2), H2) - psi + r2 (Y - m2(A2, H2)). var(D0) per draw is the row variance of the exact
contrast EIF on the draw's frame; efficiency uses its mean over draws.

## Arms and settings

LTMLE, all three plans in one fit, five outer folds, two learner folds,
g_bounds (0.001, 1), simultaneous=False, random_state=0, max_iter 100, tol 1e-10.

| arm | outcome regressions | treatment learner |
| --- | --- | --- |
| H1 | `CorrectOutcomeH`, `OraclePseudoH` | explicit `SuperLearner(default_library("classification"), n_folds=2, clip (0, 1), n_jobs=1)`, ratio="classifier"; refuses to run if the library names change |
| H2 | same | None, ratio=None (the new default; the run asserts the classifier route) |
| H3 | same | `OracleLogOddsH`, ratio="classifier" |
| H4 | `QuasiBinomialGLM`, `LinearRegression` | None, ratio=None |
| H5 | same | `OracleLogOddsH` |

Departures from the plan's wording, for the review to accept or reject:

- **Oracles serve all plans in one fit.** `OracleLogOddsH` is a logistic regression on the exact
  log ratios of both `up` and `scale` (truth: intercept 0, own coefficient 1, other 0), and
  `OraclePseudoH` least squares on the exact first regressions of all three plans. Each holds the
  truth in a 3- or 4-parameter model, so the oracle arms' remainder stays O(1/n).
- **"Correct outcomes"** are `CorrectOutcomeH` (the outcome's exact log-odds terms) and
  `OraclePseudoH`; law H's first regression has no polynomial form like `RichPseudo`'s.

**Seeds.** `SeedSequence([2026112823, phase, n, replicate])`, phase 1 = pilot and 2 = full, so
every arm at a given phase, n and replicate fits the same frame (the readings pair by draw), and
no full-run draw is seen before the freeze.

**Ensembles.** Every fit records each node-2 ratio ensemble's members, weights and CV risks
(`node2_ensembles`), and refuses to record an H2 or H4 fit whose node-2 ensembles lack the
`dose_second_order` candidates, or an H1 fit whose ensembles hold them (review S3).

**Cost** (one draw, 1 core). n = 2,000: H1 85 s, H2 86 s, H4 85 s, H3 1 s, H5 0.2 s.
n = 8,000: H1 297 s, H2 303 s. At R = 400 per size, H1, H2 and H4 cost about 128 CPU-h; each extra
400 draws of H1 and H2 at 2,000 adds about 19 CPU-h. The pilot (both sizes) costs about 5.4 CPU-h.

## Draws of H2 and H4 made before the freeze (review D1)

The plan says no H2 or H4 draw comes before the freeze. These were made, all on frames the full
run never sees (pilot replicate 0, or probe seeds outside the `SeedSequence` tree):

- the rev-1 timing check: H2 and H4 on pilot replicate 0 at 2,000, and H2 on pilot replicate 0
  at 8,000 (timing only). curve / var(D0) on `scale`: H1 0.896, H2 0.922, H3 1.136, H4 0.922;
- the round-1 design review's probes: 4 H2 draws at 2,000 and 1 at 8,000 on seeds
  `7_770_000 + ...`. At 2,000 the node-2 ensemble gave the grouped lasso weight 1.0 in 7 of 10
  fits, the dose candidates' CV log loss sat 0.002 to 0.005 above the lasso's, and H2's curves
  sat within 0.01 of H1's. At 8,000 the candidates took 0.34 to 0.77 of the weight.

So at 2,000 the new default (b28b848) is close to the old one on law H. The law is not redesigned
for this: the pilot's only redesign trigger is that H1 fails to show the defect. Two pre-freeze
probes of changes to the candidate (Riesz-loss weights, isotonic calibration), on the matched law
and a lognormal proxy only, failed their screen (`stage5/calread.log`), so the commit stays
b28b848; no further H2 or H4 draw is made on law H before the freeze.

## Oracle stop (round 1 S1, round 2 S3)

Stage 4's check 0 on H3 and H5 at each size and contrast: Var(R)/V <= 0.03 and |mean R| / sqrt(V)
<= 0.05. Their SE-ratio 99% interval is reported, not gated: H3 and H5 correlate at 0.999, so it
would stop a correct oracle 3 to 6% of the time. If the stop fires, nothing is read; the oracle
is diagnosed and the finding goes to Eric before any rerun. The review's probes put H3 at
0.013 / 0.003 and |mean R| / sqrt(V) at most 0.022.

## Readings (changes to the plan's list)

The reader (`mtp_ratio_second_order_read.py`, docstring) implements the plan's readings 1 to 6
with these changes:

- **Reading 5, net (round 1 B1, round 2 S1).** `|net(H2) - net(H3)| - |net(H1) - net(H3)| <= 0.02`,
  margin unchanged: H2 no farther from the oracle's `net` than the old default, the form the
  plan already uses for the SE-ratio part of reading 5. The plan's `net(H2) - net(H1) <= 0.02`
  fails the remedy Stage 4 accepted, because the old default's `net` sits below the oracle's
  (Cov(P_n D0, R) < 0): on the matched law net(H1) = -0.075 at 2,000 against the oracle's 0.025
  (pass probability 0.001). Rev 2's `net(H2) - max(net(H1), net(H3))` was reading 1 again with a
  0.02 margin and alone set R = 1,200 at 2,000 (about +38 CPU-h); an excess over the oracle is
  reading 1's job. A run where H2 equals H1 still fails the decision through reading 3 at 8,000
  (if the old default misses it there; the pilot checks this, below), not at 2,000.
- **Guards and detectors (round 1 S4).** Readings 1 and 4 have no power against the old default
  on either law; they guard against a remedy that adds variance. Reading 1 stays one-sided.
  Reading 3 at 8,000 (curve and SE interval) and reading 2 are the gated detectors.
- **Scope (plan rev 3).** Reading 3 at 2,000, curve and SE interval, is reported on H2 and H4.
  Reading 1 gates H2 at both sizes and H4 at 8,000; H4's net at 2,000 is reported (this settles
  the earlier H4 card). Readings 2 and 5 are unchanged. No margin changes.
- **Reported:** the median dose-candidate weight in the moving plans' node-2 ensembles of H1, H2
  and H4 (the natural plan's ensemble, which has nothing to learn, is left out).
- Every bootstrap has its own seed offset (round 1 N2).

**Decision (rev 6).** Gated: on H2, reading 1 at both sizes, reading 2, readings 3 and 4 at
8,000, reading 5 at both sizes; on H4, readings 1, 3 and 4 at 8,000. Everything else is reported.
All gated readings pass: the default change goes ahead. A failure is written up and returned to
Eric, not rerun.

**Disclosure.** This scope was set after H2 draws were seen. At 2,000 the round-1 review's probes
found that the new default's node-2 ensemble mostly picks the grouped lasso (weight 1.0 in 7 of 10
fits), so H2 sits within 0.01 of H1's curve; under rev 5, reading 3 at 2,000 was expected to fail
(an inference from about five draws). At 8,000 the one H2 probe showed the dose candidates taking
0.34 to 0.77 of the weight: the gate is kept where the remedy was seen to switch on. The timing
check's H2 fit at 8,000 was read for its time only. No H2 curve or SE at 8,000 was printed or read,
and no H2 reading at 8,000 has been computed. No draw of the full run exists. Of the pilot, only
replicate 0 at 2,000 has been seen (the timing check's curves above); the pilot as a whole has not
been read. The plan's rev 3 gives the reason: the default change claims help at large n and no harm
at small n, and reading 5 tests the second at 2,000.

## Records and refusals (round 2 S4 to S6)

Each line records the cleverly-tmle commit and the candidate levels (`DOSE_SECOND_ORDER_C`, or
null if the constant is gone). The reader takes the commit on its command line and refuses a line
written at another; it also refuses two paired arms whose replicate was fitted on different
frames (their `P_n D0` and var(D0) differ). The candidate check reads the library the route
resolved, members whose fit raised included (`failed` is recorded), so one failed candidate fit
does not stop a lane on every resume.

## Sizing the full run (round 1 B2, round 2 B1 and S2; replaces the plan's "raise R if the family is under 0.90")

Rev 5's family product could never reach 0.90: its eight SE-ratio intervals alone capped it at
0.99⁸ = 0.92 (four gate now). The rule now, read by `size()` from the pilot:

1. **Noise.** Each margin reading's X-minus-O SD at R = 400 is the matched law's, from its 400
   pairs (`MATCHED`: net 0.0242 / 0.0133, curve 0.0121 / 0.0077 at 2,000 / 8,000, efficiency
   0.0138 at 8,000, reading 5's net 0.0294 / 0.0197, H4's net 0.0224). Each is multiplied by
   law H's noise ratio at that size, floored at 1: the pilot's bootstrap SD of H1 minus H3 over
   its 50 pairs, divided by the mean of the same SD over the matched law's 8 disjoint 50-draw
   blocks (Stage 2 against 4g at 2,000: net 0.0909, curve 0.0322, efficiency 0.0727; Stage 3
   against 4e at 8,000: 0.0780, 0.0138, 0.0728). One block's SD varies by 15 to 30% around the
   mean, so a single block as the denominator misses the target in 6 of 8 cases; the floor keeps
   a pilot that happens to look quiet from shrinking R. `up` is predicted as `scale`.
2. **Gaps.** The matched law's Stage 4 gaps (net -0.0067 / -0.0085, curve -0.019 / +0.005,
   efficiency -0.009, H4 net +0.0325). Reading 5's statistic |u| - |v| (u = net(X) - net(O),
   v = net(H1) - net(O)) is folded, so its pass probability is simulated (200,000 draws), not
   read off a normal (round 4 S1): u is normal at the matched gap with the matched noise, v
   normal at D with the pilot analogue's H1-minus-O noise rescaled from 50 draws to R, the two
   independent. D is the pilot's lower bound on |net(H1) - net(H3)|: the estimate less one
   bootstrap SD, at least 0, the smaller of the two contrasts' (round 3 S1). The pass
   probability rises with D, so D = 0 sizes as if the old default sat at the oracle's net
   (1,600 at 2,000 at the matched noise).
3. **Target.** Every margin reading of an arm pair (H1-H3, H4-H5) and size passes with probability
   at least 0.95. Sized readings (rev 6): H1-H3 at 2,000, reading 1's net and reading 5's net; at
   8,000, readings 1, 3's curve, 4 and 5's net; H4-H5 at 8,000, readings 1, 3's curve and 4. H4-H5
   at 2,000 has no gated reading and runs at 400. The fixed-level parts are not sized, since their
   false-fail rate does not move with R: the four gated SE-ratio intervals (H2 and H4 at 8,000, two
   contrasts each; together at most about 4%), and reading 5's SE-distance bound and coverage part
   (both sizes). Reading 2 is not sized
   (matched-law ratio 3.8 against a floor of 2).
4. **R** per arm pair and size is the smallest of 400, 800, 1,200 and 1,600 that meets the
   target. At the matched law's own noise, with D = 0.08 at 2,000 and 0.02 at 8,000 (below the
   matched law's own distances, 0.10 and 0.03), it gives H1-H3 400 at both sizes, and
   H4-H5 400 at 2,000 (nothing gated) and 800 at 8,000 (H4's net 0.905 at 400, with 4c's
   +0.0325 gap carried to 8,000). If 1,600 is not enough, the pilot result goes to Eric.

## Pilot (declared)

50 draws each of H1 and H3 at n = 2,000 and at n = 8,000, phase `pilot` (the 8,000 draws measure
the noise ratio there, round 2 S2). Read by
`python -m tests.studies.mtp_ratio_second_order_read pilot DIR COMMIT`:

- **Sees the defect (rev 6, review r5 S1).** Reading 3 gates at 8,000 only, so the law sees the
  defect when the old default would fail reading 3's curve there with power at least 0.90: for
  `up` or `scale`, |curve(H1) - curve(H3)| at 8,000, less one pilot bootstrap SD, exceeds 0.05
  by 1.28 full-run SDs (the pilot SD times sqrt(50 / R), R the size for H1-H3 at 8,000, 1,600 if
  none). At the matched pilot noise that is a gap of about 0.07 at R = 400; the matched law's
  own is 0.19. Reported: rev 5's check (the `scale` gap at 2,000 at least 0.08), H1's SE-ratio
  interval and its remainder rate ratio (too noisy at 50 draws to gate), and H3's check 0.
- **Size** the full run by the rule above.
- If the law does not see the defect, it is redesigned once (a stronger scale or a sharper
  mixture) and re-piloted; Eric can override. The law is then frozen; no H2 or H4 draw comes
  before.

Cost: about 5.4 CPU-h (H1 50 x 85 s and 50 x 297 s; H3 seconds), about 1.5 hours on 4 cores.

## Round 1 answers

| finding | answer |
| --- | --- |
| B1 reading 5's net fails a working remedy | fixed as above; synthetic test with H1's net below the oracle's |
| B2 the sizing rule cannot pass | replaced by the per-reading rule above; test that it sizes the matched law at its own noise |
| D1 the new default is the old one at 2,000 | recorded above; sent to the Fix-18 thread, which owns the candidate |
| S1 oracle stop | added, with a test |
| S2 phase and completeness | the reader refuses another phase, arm or size, a duplicate and a set other than 0..R-1; the driver refuses to resume into a file of another arm, phase or size; tests |
| S3 candidates unchecked | recorded per draw and asserted in `fit` |
| S4 reading 1 one-sided | kept one-sided; declared as a guard |
| N1 cost placeholders | filled |
| N2 shared bootstrap seeds | each reading has its own offset |

## Round 2 answers

| finding | answer |
| --- | --- |
| B1 the noise-ratio denominator is one block | mean over the 8 blocks, at each size, floored at 1; test that a quieter law cannot lower R and a louder one raises it |
| S1 reading 5 is reading 1 with a 0.02 margin | distance form, as above; synthetic tests that it passes a remedy when H1 sits below the oracle and fails one farther from the oracle than H1 |
| S2 the 8,000 rows reuse the 2,000 ratio | 50 draws of H1 and H3 at 8,000 added to the pilot |
| S3 the oracle stop's SE part false-stops | gated on the remainder only, the SE interval reported; what follows a stop is stated |
| S4 the candidate check misses failed fits | reads the resolved library (`attempted`, `failed` recorded); unit test of `check_ensembles` |
| S5 the natural plan dilutes the candidate weight | left out of the reported median |
| S6 no commit in the rows | commit and candidate levels in every line; the reader requires one commit |
| nits | tests for the fit refusals and for readings 2 and 5 failing; the seed test covers 1,600 replicates; the pilot reports H3's check 0; the reader checks paired frames. The full run's R comes from the pilot's `size` output, written into the full-run brief |

## Round 3 answers

| finding | answer |
| --- | --- |
| S1 reading 5's predicted gap is the matched law's | taken from the pilot's own lower bound on |net(H1) - net(H3)|; test that no distance raises R |
| S2 lanes depend on `nproc` | the brief fixes L = 4 |
| nits | the block spread is stated as 15 to 30%; the reader refuses a commit prefix under 7 characters; stale cost text fixed. Checked by hand: `diagnostics_.failed` holds member names (`super_learner.py:374`), the brief's commands match the CLI, `DOSE_SECOND_ORDER_C` exists (`library.py:117`), 19 fast tests, ruff and mypy pass |

## Round 5 answers (rev 6)

| finding | answer |
| --- | --- |
| S1 the 8,000 detector is a bare point check with no outcome | noise-aware, 0.90 power at the sized R, the larger of the two contrasts; it is now the redesign trigger; H1's SE interval and rate ratio reported; tests of both branches |
| S2, S5, N2 (plan), N4 | answered in `default-change-plan.md` (plans #950); N4's wording also fixed here |
| S3 the disclosure leaves out 8,000 | disclosed, with what was and was not read at 8,000 |
| S4 one pilot draw was seen | stated |
| N1 tests | added: an H2 equal to a defective H1 fails through gated 8,000 readings only and passes when the defect is at 2,000 only (SE and curve); H4's net reported at 2,000 and failing at 8,000; the detector's false branch |
| N2 (here), N3, N5 | stale rev 5 text fixed; reading 5's unsized parts listed; docstring rewrapped |
| verification: S (plan), V-N1 to V-N3 | the plan's redesign trigger is the 8,000 detector (plans #951); a test with noisy curves whose point gaps pass 0.05 but whose noise allowance does not; the 8,000 disclosure made exact; long lines rewrapped |

## Round 4 answers

| finding | answer |
| --- | --- |
| S1 reading 5's sizing | the folded statistic is simulated at the pilot's lower bound D (the smaller of the two contrasts'); step 4 corrected; tests of `size` at a matched-like D and at D = 0, and of `pilot()` on a synthetic pilot |
| nits | the reader refuses lines whose commit is `unknown`; a lane drops a cut last line on resume (test); tests that an SE-only miss does not stop an oracle and that a lane refuses another run's file; the foreground sleep-and-check loop is the keepalive rule of guide/studies.md, kept; the width filter is checked live (5 width-6, 10 width-8 node-2 fits) |

## Pilot reading (2026-11-29, plans #953, read at cleverly-tmle 572bb65)

`rows/Fix-18/lawh/pilot/reading.json` is the reader's whole output. Lines at b87dbcd, H1 and H3
replicates 0 to 49 at each size.

- **Sees the defect: yes.** The 8,000 detector's margin is +0.109 on `up` and +0.300 on `scale`
  (H1's curve 0.82 and 0.61 against H3's 0.99 and 0.98). Rev 5's 2,000 check also passes
  (`scale` gap 0.32). The law is not redesigned and is frozen as is.
- **H3's check 0 passes** at both sizes and contrasts (var_R at most 0.020, |mean R| / sqrt(V) at
  most 0.011).
- **On law H the old default is worse than on the matched law.** H1's remainder does not shrink:
  var_R is 0.59 at 2,000 and 0.95 at 8,000 on `scale`, a rate ratio of 0.62. Its efficiency is
  0.48 at 8,000.
- **Sizing: no R up to 1,600 meets the target for H1-H3 at either size, or for H4-H5 at 8,000.**
  H4-H5 at 2,000 gets 400. The binding readings are the net readings (1 and 5). Their noise
  ratio is the pilot's H1-minus-H3 SD over the matched law's: 2.3 at 2,000 and 5.9 at 8,000.
  The old default's distance from the oracle's net has a lower bound of 0.029 at 2,000 and 0 at
  8,000. Predicted pass probabilities at 1,600 are reading 1 on H2 0.98 / 0.93, reading 5 0.88 /
  0.85, and H4's net at 8,000 0.67.
- Per the rule ("if 1,600 is not enough, the pilot result goes to Eric"), the full run waits for
  Eric. The rule takes H1's noise as the remedy's. On this law that stand-in is H1's own
  first-order remainder, which a working remedy would not have.

## Remedy pilot (rev 7, declared before any of its draws; Eric, 2026-11-29 02:30Z)

Eric chose "Size from an H2/H4 pilot". The full run is sized on the remedy's own noise, not on
H1's.

- **Draws.** 50 each of H2, H4 and H5 at n = 2,000 and 8,000, phase `pilot`, replicates 0 to 49.
  These are the frames of the H1 and H3 pilot (seeds are shared across arms). They are disjoint
  from the full run's frames, and no full-run reading reads them. Code: cleverly-tmle
  `claude/fix18-lawh` at `6b99917`. Its fits are those of `b87dbcd`; only the resume and the
  reader changed. The law is frozen.
- **Rule** (reader at `161647e`: `python -m tests.studies.mtp_ratio_second_order_read remedy
  rows/Fix-18/lawh/pilot rows/Fix-18/lawh/remedy-pilot b87dbcd 6b99917`). For each pair (H2
  against H3, H4 against H5), statistic (net, curve, efficiency) and size, X's noise at R is the
  larger over `up` and `scale` of the 50-draw bootstrap SD of X minus O, times an empirical
  inflation, times sqrt(50 / R), floored at the matched law's noise. The inflation
  (`REMEDY_INFLATION`, from `lawh/matched_constants.py`) is the larger of 1 over the 20th
  percentile of the matched law's 48 block ratios (each 50-draw block's SD, rescaled to 400, over
  the 400-draw SD; 1.147) and 1 over that of the cell's 8. That gives net 1.174 / 1.147, curve
  1.147 / 1.319 (the median-based curve reads low at 8,000) and efficiency 1.147 / 1.147, at
  2,000 / 8,000. H4-H5 takes its own analogue's (4c against 1b at 2,000) net 1.410 and
  efficiency 1.275 at both sizes (round 6 verification V1). The gaps stay the matched law's: a 50-draw net gap has an SD near 0.07, so
  reading them would add a fork. Reading 5's v and D stay H1's, from the H1 and H3 pilot. The
  target (0.95 per gated margin reading), the ladder (400 to 1,600) and the sized readings are
  unchanged.
- **Ladder exhausted (round 6 S3).** A pair and size that 1,600 does not meet runs at 1,600. Its
  readings and decision are unchanged, and its predicted pass probabilities are reported with
  the result.
- **Stop (round 6 S2).** This is the one use of H2's and H4's pilot values. If a gated margin
  reading (1, 3's curve, 4, 5's net, at the sizes where it gates) has a pilot value past its
  margin by more than 2 pilot bootstrap SDs on both contrasts, the study stops. A stop is a
  recorded result: the remedy does not pass law H. The law and the readings stay frozen, so a stop
  never leads to a redesign. A pilot that looks good never shortens the run. The X-minus-O gaps
  are otherwise reported, and no R and no reading is chosen from them.
- **Cost.** About 11 CPU-h (H2 and H4 at about 85 s and 300 s a fit; H5 seconds), about 3 hours
  on 4 cores.

## Round 6 answers (rev 7, before any remedy-pilot line is read)

| finding | answer |
| --- | --- |
| S1 the x1.0995 inflation is too small | empirical per-cell inflation from the matched law's blocks, as above; a test that the declared factors raise R where none would not |
| S2 the stop has no threshold | 2 pilot SDs past the margin on both contrasts; a stop is a recorded fail; test |
| S3 nothing declared past 1,600 | runs at 1,600 with predicted power reported |
| S4 one directory | the reader takes the pilot and remedy directories separately |
| N1 prediction mislabelled | reported per pair for its sized readings at its chosen R |
| N2 reading 5's v | kept H1's (small effect, round 6 probe: 0.940 against 0.929 at 2,000); stated |
| N3 tests | the inflation witness, H4-only noise moves only H4-H5, H1's noise stays out of readings 1, 3 and 4, refusals of another commit and frame, the stop |
| N4 brief | lanes run detached from `run.sh`; `check.log` counts only lines starting with `{` |
| verification V1 H4-H5 inflation | its own analogue's factors, as above; test |
| verification V2 brief | `run.sh` starts only if `check` succeeds; a restart first checks no lane is alive |

## Remedy pilot reading (2026-11-29, plans #1007, reader at cleverly-tmle 161647e)

`rows/Fix-18/lawh/remedy-pilot/reading.json` holds the reader's whole output. The lines are H2,
H4 and H5 at 6b99917, on the H1 and H3 pilot's frames.

- **Stopped: the remedy does not pass law H (a recorded result).** Reading 3's curve at 8,000 is
  past its margin by more than 2 pilot SDs on both contrasts, for H2 and for H4. H2's excess over
  the 0.05 margin is 0.146 (SD 0.010) on `up` and 0.319 (SD 0.017) on `scale`. H4's is 0.146 and
  0.318.
- **At 8,000 H2 is the old default.** Its median curve on `scale` is 0.615 against H1's 0.613 and
  H3's 0.984, and its var_R is 0.82 against H1's 0.95. That holds even though the dose candidates
  take a median 0.57 of the node-2 weight there (0.07 at 2,000). On a dose law whose log odds are
  not quadratic, the second-order candidate does not remove the defect.
- Reading 5's net part (no farther from the oracle than the old default) is within its margin
  except on `scale` at 2,000, where it is 0.009 past it with an SD of 0.027, well inside the noise.
- Per the declaration, the law and the readings stay frozen and no full run is made. The sizing
  output (1,600 everywhere it is gated, power reported) is recorded and not used.

## Void numbers and the replicates already read (2026-11-29)

The law H runner's ensemble logger hid the unit groups from the Super Learner, so every H1, H2
and H4 number in `lawh/pilot` and `lawh/remedy-pilot` is void (`lawh/pilot/VOID.md`,
`ratio-fix-plan.md` section 1). H3 and H5 stand. Pilot replicates 0 to 3 were refitted and read
for H2 under the grouped harness (`stage6/h/`, scale curve 0.58 to 0.71 at 8,000 against the
oracle's 0.88 to 1.06). The re-run pilot on the fixed harness (`ratio-fix-plan.md` S3) therefore
uses replicates 50 to 99, which no fit has read.

## Re-run pilot on the grouped harness (declared before any of its draws, 2026-11-29 21:40Z)

Eric chose "Pilot first, then a waiver card" (`ratio-fix-plan.md` question 2) and, after S1,
"Drop variance part; pilot member". Part C stopped at its pilot (`s1/pilot_reading.log`). So the
library under test is b28b848's, and S3's pilot runs before any waiver question.

- **Draws.** H1 to H5, 50 each at n = 2,000 and 8,000, phase `repilot`, replicates 0 to 49. The
  phase is new, so its frames are fresh. The plan named replicates 50 to 99 of `pilot`, and a new
  phase gives the same property (no fit has read these frames) without changing the reader's
  replicate check. Code: cleverly-tmle `claude/fix18-lawh` at `afa87bdbd`, which adds the logger
  fix, the route guard and the phase. Its fits are otherwise those of `b87dbcd`.
- **Reading.** `python -m tests.studies.mtp_ratio_second_order_read remedy rows/Fix-18/lawh/repilot
  rows/Fix-18/lawh/repilot afa87bdbd afa87bdbd repilot` applies rev 7's remedy-pilot rules,
  sizing and stop exactly as written, including "sees the defect" re-read on H1 and H3.
- **What follows.** If the stop fires, it is a recorded result: b28b848 does not pass law H.
  Either way, the waiver card goes to Eric with these numbers. It asks him to ship with reading 3
  (and 4 if it fails) waived for a stated reason, gated on readings 1, 2 and 5 at the sized R, or
  to stop the default change.
- **Cost.** About 16 CPU-h, run in four lanes in the Fix-18 thread's container.
