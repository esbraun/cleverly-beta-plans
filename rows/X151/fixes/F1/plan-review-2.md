# X151-F1 plan review 2 (Rev 2 of `rows/X151/fixes/F1/plan.md`)

Reviewer: Opus, 2026-12-06, against cleverly-tmle `7fec4e78`. HEAD is now `2c27ad58`; the three
commits since then are X151-F2 replicate refusals and touch no file this plan cites by line. Probes
(numpy only, no library fits) are in
`/tmp/claude-0/-home-user/5d78978c-bf90-59b0-8c0b-48f3b41d6ff6/scratchpad/scr/`: `cand.py` rerun at
R = 4,000, `extra.py`, `rawmut.py`, `wmut.py`, `karm.py` and `sattchk.py`.

## Verdict: approve with fixes

Rev 2 answers review 1 properly. The theory section is now correct and honest about what is exact
and what is convention. (E1), (E2) and the (E4) closed form check out (derivations below). The
candidate family covers the review's alternatives, and the selection rule is fixed in advance and
applied by code. I reran the oracle screen and it reproduces the plan's pilot table exactly.

Four problems in D1 and the registered study need fixing before D1 runs, because section 4 fixes
the family and the rule "before any run":

- the declared family is likely to leave D1 with no candidate that passes (finding 1);
- two of the four mutation controls cannot fire as specified (finding 2);
- the LTMLE floors contradict G2 (finding 3);
- the D1 and registered thresholds disagree (finding 4).

Each is a text change to sections 3, 4 and 8, with no change of direction. The rev 3 narrow review
should confirm them. No floor is lowered, apart from the half-cluster slack of rounding (finding 8).
Nothing in the row is deferred that should be fixed inside it.

## Check 1: review 1 findings

| id | status | evidence |
| --- | --- | --- |
| B1 (`J*(0)` optimistic, no correlated law) | partly | Krho, KA, KP and Karm are in the family, and the `ct`, `ctk` and `cv` laws are added. But the strongest curve correlation D1 draws is an ICC of about 0.1 (`ct`). The screen puts the leading candidate's thinnest margin at ICC 0.2: V3/K0 covers 0.936 at fewlarge, `re` 0.2. D1 cannot see that edge (finding 5). |
| B2 (`sum w` vs `sum w^2`) | resolved in the rule | Every proxy uses `q_g`. I checked the B2 design by hand: K0 3.9, `sum w` 59.7. The study mutation for it cannot fire (finding 2). |
| B3 (variance bias near the floor) | resolved | (E1) anchors section 2. V1 to V3 each equal today's variance at equal masses. The screen's near-floor cells read 1.00 to 1.06. |
| B4 (theorem vs convention) | resolved | (E1) to (E4) are exact. Conventions (i) to (iv) are labelled, and Hansen and Lee are cited for necessity only. Wording nits are in finding 10. |
| M1 (arm masses, att, follower) | resolved in the design, at risk in execution | Karm, KP, `ctk` and `att` concentration are in. The debiased Karm and KP are noisy enough to fail rule 1 (finding 1). |
| M2 (gate sites, structural counts) | resolved | I spot-checked `tmle.py:1429`, `:7766`, `:9319`, `results.py:250`, `exposure_ranking.py:1016`, `multiplier.py:218` and `balance.py:996` at `7fec4e78`, and each matches. The structural counts stay raw, and `floor_count` becomes a float. |
| M3 (study not ready) | mostly resolved | The laws, weighted, few-treated, JK1, LTMLE and random-size cells are in, with R, per-replicate reading, specificity gates and four mutations. The gaps are in findings 2 to 7. |
| M4 (replicate df) | resolved | Survey's df is kept, and `concentrated_psu_plugin` is added. The text about its floor is inaccurate (finding 9). |
| M5 (inventory) | resolved | Section 9 covers the grid keys, unit tests and doctests, the replicate studies, the `K` distributions and the band losses. |
| M6 (fold df) | resolved | `min(J - V, K - 2)`, withholding below 3, and a test of `3 <= K <= V`. |
| Minors and nits | resolved | `K` printed at `:.1f`, the df in [1, 2) stated, caching, `IW_MIN_CLUSTERS`, "unstructured", rho = 0.10. |
| Process | not followed | process.md "Revising a plan" puts the adopted/rejected table at the end of the review file it answers, with the section changed for each item. Rev 2 puts a "Review 1 disposition" section in the plan, and `plan-review-1.md` has no table (finding 12). |

## Check 2: statistics

- **(E1) is correct.** `S_hat_g = A_g - s_g sum_h A_h` holds exactly for a ratio of totals, because
  `psi_hat - psi = sum A / M`. With independent mean-zero `A_g`:

  `E S_hat_g^2 = v_g - 2 s_g Cov(A_g, sum A) + s_g^2 V = v_g (1 - 2 s_g) + s_g^2 V`.

  Summing over clusters gives `V (1 - 2 sum s t + sum s^2)`. At equal masses that is
  `V (1 - 1/J)`, and with `t = s` it is `V (1 - 1/J*)`. The SE ratios 0.954 (giant0.3) and 0.866
  (giant0.5) follow.
- **(E2) is correct.** For a ratio of totals:

  `psi_(g) - psi_hat = (sum A - A_g)/(M - m_g) - sum A / M = -S_hat_g / (M (1 - s_g))`.

  So V3 is exactly MNW eq. (18), which is centred at `beta_hat` (mnw l.649-652). Under `t = s`:
  - `E V3 = V (J-1)/J sum s/(1-s)`. This is at least `V`, because `s/(1-s)` is convex, so
    `sum >= J/(J-1)`.
  - `E V2 = V` exactly.

  For an intercept-only model, MNW's `M_gg^{-1/2}` and `M_gg^{-1}` reduce to the scalars
  `(1-s)^{-1/2}` and `(1-s)^{-1}` on the cluster sum (mnw l.308-327), so V2 and V3 are CV2 and
  CV3. Two caveats:
  1. "Exact delete-one-cluster jackknife" holds for the *linearised* ratio `sum phi / sum c` with
     the curve held fixed. It is not the library's refit jackknife (`cluster_jackknife`). The plan
     says "of the ratio" and the section 7 test reads it that way, which is right. The docs should
     keep that qualifier.
  2. V1's table entry "(E1) exact under independent rows" overstates it. V1 plugs in `t_hat` from
     curve squares. Under within-cluster correlation, `Q_g` is not `v_g`, so V1 corrects with the
     wrong `t`. V1 is a plug-in of an exact identity, not exact itself.
- **(E4) is correct.** The CSS `G*` is the Satterthwaite df of the uncentred `sum S_g^2`.
  `B_gh = Cov(S_hat_g, S_hat_h)` as written. The `O(J)` closed form `screen/cand.py: satt`
  matches the `J x J` computation to a relative error of 5e-15 on 200 random designs
  (`sattchk.py`). The df is exactly `J - 1` at equal masses.
- **Conventions vs theorems.** They are now clearly separated. Rev 2's own new reading is also a
  convention and is labelled: K0 is `G*(0)`, the optimistic end, and safety under correlation is
  carried by V3's conservativeness (screen: fewlarge at `re` 0.2 covers 0.936 only because V3
  reads 1.04). Section 2 should say so in one sentence, because it is the reason V3 wins.
- **`t(K-2)`, real df, `round(K)` at the gates.**
  - The interval width is continuous in `K` across a floor, because the df is continuous. Only the
    label jumps.
  - At 40 the width jumps by 3% (`t(38)` to normal), as it does today at `J = 40`.
  - Gaming: `K` cannot be inflated by padding with tiny clusters, which gamed `J`. That is an
    improvement.
  - `round()` needs a definition (finding 8).

## Check 3: selection rule

- **Fixed in advance and applied by code, but not pinned.** Commit `d1_select.py`, the cell list
  and the candidate list before the first D1 replicate, and record the commit in rev 3. Selecting
  the maximum score among 30 candidates is exposed to the winner's curse. The fresh-seed
  registered study is the right protection, provided its gates are at least as strict as D1's
  (finding 4).
- **"Coverage over supported replicates" is the right estimand.** It is what a user who sees
  `supported` gets.
  - For design-only proxies (K0, KA, Karm) the label is a function of the design, so the
    conditioning only mixes designs.
  - For Krho and KP the label is correlated with the statistic, and conditioning measures that
    correlation honestly.
  - Two weaknesses: pooling the supported replicates of a random-size cell dilutes the region near
    the floor, where a candidate fails (finding 6). And the 200-replicate threshold lets through a
    cell supported in up to 10% of draws with any coverage. Lower it to 100, or also read the
    supported replicates pooled across cells by `round(K)` band.
- **Hard rules.** Rule 1's 95% is adequate as a usability rule, but it conflicts with G3's 99%
  (finding 4). Rule 2 is calibrated as stated: I computed exact Clopper-Pearson power at R = 2,000
  of 0.947 at a true 0.91, 0.51 at 0.92 and 0.005 at 0.935. It is therefore a filter for clearly
  unsafe cells (true coverage about 0.92 or less). That is acceptable for a screen, but it is
  weaker than the registered band (finding 4).
- **Rule 3's score is noisy.** At R = 2,000 a perfectly calibrated cell's SE-ratio interval lies
  in the band with probability about 0.90. Score differences of one or two cells between
  candidates with different variances are therefore noise. Declare that score differences of 2 or
  fewer are ties, so rule 4 decides on substance.

## Findings

1. **Major: section 3 (family), section 4 rule 1, section 12 Q1. The declared family predictably
   leaves no candidate passing rules 1 and 2.**
   - Rule 2 fails for every arm-blind proxy (K0, KA, Krho) on the `ctk` cells. In the screen,
     V3/K0 covers 0.889 at 6 of 100 treated clusters.
   - Rule 1 fails for both arm-aware proxies at the floor cells. The plan's own `noise2.py` gives
     KP a 10% to 14% flip at J = 9 and 10. `karm.py` gives the debiased Karm, capped at `J`, a
     10% to 12% flip at J = 9 and 10 with 10 rows (2% at 20 rows).
   - The screen's 0-unsafe winner (V3, per-arm K0) never met row-level treatment, as the plan
     notes.
   - So D1 most likely ends in "returns to plan review", which costs a round.

   Fix: add Q1's own fallback to the family now, as a deterministic arm-aware candidate:
   `Kcarry = min(K, number of clusters carrying positive mass of each arm the curve reads)`, for
   each K proxy. It equals `J` under row-level assignment and `k` under `ctk`, so it passes rule 1
   by construction. Also add a variant that applies Karm only when assignment is constant within
   clusters. State in section 12 what happens to `att` concentration (all clusters carry treated
   mass, so Kcarry does not see it). Declaring this before D1 turns Q1 from a post-hoc status into
   a pre-registered candidate.

2. **Major: section 8 G4 and section 7. Two mutation controls cannot show their failure as
   specified, and one power is computed for the wrong quantity.** A mutation swaps one component
   and keeps the chosen V3.
   - **Raw `J` for `K`, V3 kept:** the oracle covers 0.928 at giant0.5 iid, 0.917 at giant0.7 and
     0.918 at giant0.9 (`rawmut.py`). The exact power at R = 1,000 is 0.04 at 0.928 and 0.30 at
     0.918. The cited "S1's giant0.5 at 0.890, power about 0.98" is today's rule, V0 with raw `J`,
     not this mutation. Only fewlarge at `re` 0.2 (0.903, power 0.87) comes close.
   - **`sum w` for `sum w^2`, V3 kept:** on the B2 design the mutated rule covers 0.95 (iid) and
     0.94 (`re` 0.05), and with weight 30 it covers 0.967 (`wmut.py`). V3 already handles the
     leverage, so the B2 change governs the df, not safety. On that design K0 gives `t(1.9)` and
     coverage 1.00.

   Fix:
   - Read mutations on the R = 3,600 calibration fits (they are alternative readings of the same
     fits).
   - Declare a witness cell for each mutation and its power from D1, and require at least 0.90.
   - For the raw-`J` mutation, use a correlated unequal design (fewlarge or giant0.3 under `ct`).
   - Where no study cell can make a mutation fail on coverage, keep it as an exact unit witness
     (section 7 already has one) and say in the declaration why the study reading is
     calibration-neutral.
   - Restate B2's justification: correct df and labelling, not coverage.

3. **Major: sections 1, 4 and 8 G2. The floors below 9 make `round(K) >= floor` read `supported`
   at giant0.5.** The fit-family floors are 4 (`ltmle_cross_fitted`), 6 (`ltmle_in_sample`), 8
   (`tmle_fold_evaluated`) and 9 (`tmle_in_sample` and `tmle_stacked`) (`_inference_status.py`
   `CLUSTER_INTERVAL_FLOORS`).
   - The D1 LTMLE cells include giant0.5, where K = 4.0, so the cross-fitted LTMLE reads
     `supported`. That contradicts G2 ("giant0.5 ... not `supported` in at least 99%").
   - In the oracle, V3 with `t(2)` covers 0.998 to 1.000 there, even under `re` 0.2 (`extra.py`).
     So this may be safe, but it is unmeasured, and it rests on convention (i) at a 50% cluster.

   Fix:
   - State G2 per floor family.
   - Add an LTMLE cell at `K` just above 4 under a correlated law.
   - Say explicitly whether a floor below 9 may carry `supported` at a dominant cluster, or add a
     largest-share condition. The finding's disposition asked for a condition on the largest
     share. `K0 >= f` implies `s_max <= f^(-1/2)` (0.5 at f = 4), so state that.

4. **Major: sections 4 and 8. D1's thresholds are weaker than or inconsistent with the registered
   gates.**
   - (a) Rule 2 rejects only an SE-ratio upper bound below 0.93. G1 and studies.md "Red cells"
     keep the full band on the anti-conservative side, which needs a lower bound of 0.93 or more.
     D1 can therefore select a candidate whose cells sit at a true SE ratio of 0.94 to 0.96, and
     that candidate then fails registration with high probability. Add a hard or tie-break
     condition: the point SE ratio is at least 0.96 on every fixed-size supported cell, or the
     predicted pass probability at R = 3,600 is at least 0.9.
   - (b) Rule 1 accepts a 5% label flip at the floor cells, while G3 requires at least 99% at fixed
     sizes, and G0 requires "every replicate". A candidate with a 3% flip passes D1 and fails G3
     with certainty. Use one threshold.
   - (c) G1's coverage clause is implicit. State the band test in full: SE-ratio interval, coverage
     floor 0.92, and the conservative and finite-sample readings as studies.md words them.

5. **Medium: section 4, laws. D1 lacks the correlated-curve level at which the candidates
   differ.**
   - The screen separates them at ICC 0.2: V3/K0 at fewlarge covers 0.936, and V1/K0 and V2/K0 are
     unsafe.
   - D1's strongest law is `ct`, with a curve ICC of about 0.1. `re` gives about 0 for the ATE and
     0.04 for EY1.
   - Fix: add a `ct` variant with a larger random intercept (curve ICC 0.2 to 0.3) on fewlarge,
     giant0.3 and lognormal J = 30. This is three or four cells, about 0.6 core-hours.

6. **Medium: section 8 Sizing and G1. Random-size cells are neither sized nor read correctly.**
   - (a) The 0.998 and 0.97 figures assume 3,600 readable replicates. Read "on supported
     replicates when at least 1,000", a cell's pass probability at ratio 1 is 0.95 at 2,340
     supported replicates (a 0.65 share, as the screen gives for lognormal sigma 1.5) and 0.32 at
     1,000. State each random-size cell's expected supported count and pass probability, or size
     its R from the share.
   - (b) Pooled `mean(se)/sd(est)` over replicates with different designs is biased below 1 even
     when every replicate is calibrated: the variance moves with `sum s^2`, sharply under `re`.
     Read random-size cells by coverage and the SD of the studentised statistic, or by the
     per-replicate ratio of the variance to its law value. Do not use the pooled ratio.
   - (c) "12 cells" does not match G1's "every fixed-size supported cell" times 3 estimands.
     Counted from section 4, that is about 18 fits and 40 or more estimand readings. Their family
     pass probability is about 0.998^36 = 0.93 if independent, below studies.md's 0.95. The
     estimands of one fit are positively correlated, which helps, but compute the family
     probability with the real count.
   - (d) Define the SE ratio: `sqrt(mean se^2)/sd`, as the screen uses, or `mean(se)/sd`. At J = 9
     the latter is about 0.97 at truth.

7. **Medium: section 8, conservative reading.** studies.md requires the declaration to state how
   often its R reads a true ratio of 1.10 as conservative. At R = 3,600 that is 0.56. It also
   needs the designed chance of each reading. With V3 the true ratios run from 1.03 to 1.06, so
   whether a cell publishes "calibrated" or "conservative" is close to a coin flip for ratios near
   1.035. Say that both readings are acceptable outcomes and how the docs word a mixed table.

8. **Minor: section 2 convention (iii), section 5. Rounding.**
   - Python's and numpy's `round` are banker's rounding: `round(8.5) == 8` but `round(9.5) == 10`.
     Use `floor(K + 0.5)` and test it.
   - `round(K) >= f` is `K >= f - 0.5`, a half-cluster slack on every floor for unequal designs,
     and no equal-size floor study measures it. It is labelled a convention, which is
     acceptable. Add a fixed unequal design with `K` in [8.5, 9) to D1 and G1, so the slack is
     measured rather than only declared.

9. **Minor: section 6.** "The count below which no registered study certifies an equal-size fit"
   (10 point, 20 longitudinal) is wrong: the registered floors are 4, 6, 8 and 9. Either use the
   fit's own `cluster_interval_floor`, or call 10 and 20 the default floors, which is what they
   are, and justify why replicate fits take the default.

10. **Minor: section 2.**
    - (E4) and convention (ii): "for the IK form `K = df_S + 1`, which is exactly `J - 2` at equal
      masses". It is `K` that equals `J`, so `K - 2` equals `J - 2`. Reword.
    - V1's "exact" (check 2).
    - Section 5 should define the centring of `S_hat`. Today's `influence_variance` subtracts the
      mean cluster sum (`np.var(ddof=1)`), while V1 to V3 as written assume `sum S_hat = 0`. On a
      cross-fitted curve that does not sum to exactly zero, "equals today's to 1e-12 at equal
      masses" needs the mass-proportional re-centring `S_hat_g - s_g sum S_hat`, which reduces to
      today's de-meaning at equal masses.

11. **Minor: section 4, cost.** The 46 cells include 6 LTMLE and JK1 cells, so the fits are
    80,000 point and 12,000 LTMLE/JK1, not "92,000 point and 8,000". At the stated rates that is
    4.9 + 2.2 = 7.1 core-hours, so the conclusion stands. The JK1 linearised variance needs no
    refits, so treating a JK1 fit as one fit is right. With finding 5's cells, about 8 core-hours.
    The registered study's "about 6" is consistent: 73,200 point fits and 4,000 others give about
    5.2 core-hours.

12. **Minor (process): "Review 1 disposition".** Move it to an adopted/rejected table at the end of
    `plan-review-1.md`, with the section changed for each item (process.md, "What changed and
    why"), and delete it from the plan.

## Check 5: the unresolved items and Eric

I read the four as the plan's Q1 and Q2 and section 1's two support losses, plus the replicate
status floor.

- **Q1 (few treated clusters).** The direction is right ("do not weaken the rule"). Pre-register
  it as a candidate (finding 1) rather than invent it after D1. It adds a new non-`supported`
  status, which is a user-visible change: **Eric**.
- **Q2 (V3 conservative, up to about 10%).** This is within studies.md's conservative-reading
  policy (Eric, 2026-11-29). The bound checks out. Under `t = s`, `K >= 9.5` gives at most a
  7.5% SE inflation, while giant0.5, at 22%, is withheld at floors of 9 and above but not at the
  LTMLE floor of 4 (finding 3). It creates many owner rows. Tell Eric, but no new decision is
  needed.
- **J = 9 to 11 uniform-size designs losing `supported`** (`few-cluster-point-estimands`
  measured them as passing at raw `J`). This removes support that has direct registered evidence,
  on a convention. It is defensible for one uniform rule, but it is a user-visible support
  reduction against evidence: **Eric**. An alternative to put to him: keep the measured designs'
  label through the uniform rule only if D1 shows them calibrated under the chosen `K`.
- **`simultaneous_bands()` refused at `round(K) < 40`** (50 geometric clusters, 200 lognormal
  sigma 1.5 hospitals). It is user-visible and convention-based (the 40 was measured at equal
  sizes): **Eric**, or at least a stated line in the PR for his merge review.
- **`concentrated_psu_plugin` floor.** A convention (finding 9). It only labels; it needs no
  decision.

## Check 6: floors and deferrals

- No floor or threshold value moves.
- The rounding slack (finding 8) is a 0.5-cluster relaxation. It is labelled, but should be
  measured.
- D1's lenient safety rule is a selection filter, not a gate, but it should not be looser than the
  gate it feeds (finding 4a).
- "Random-size cells ... else reported" could leave the realistic designs ungated. Finding 6
  sizes them instead.
- Nothing that belongs to this row is deferred: wild bootstrap and multi-way clustering are
  rightly out of scope, and X151-F2 is a separate fix.

## Check 7: screen spot-check

I ran `cand.py 4000` (107 s) and `rank.py`, and the table reproduces exactly:

| candidate | unsafe cells | supported and calibrated |
| --- | --- | --- |
| today | 13 | 15 |
| V1/K0 | 5 | 18 |
| V2/K0 | 5 | 18 |
| V1/Krho/IK | 4 | 12 |
| V1/KA | 3 | 11 |
| V3/K0 | 3 | 20 |
| V3/per-arm | 0 | 20 |

The pilot's notes also check out: giant0.1 iid is supported in 0.57 under Krho, and lognormal J = 30
in 0.07 under KA. `noise2.py` reproduces the 10% to 21% KP flip.

The screen ranks also show what the plan's table omits:

- plug-in proxies with rho (P3_r, P4_r) also reach 0 unsafe cells, with 11 or 12 cells supported
  and calibrated;
- the screen's "calibrated" counts read coverage only, not the SE ratio;
- the screen's per-arm proxy equals K0 in every row-level cell, so it never tested Karm's noise
  (finding 1).

## Remediation (plan rev 3, 2026-12-07)

Probes: `screen/cand3.py`, `rank3.py`, `show3.py`, `mut3.py`, `edge.py`, `size3.py`, `v3a.py`
(oracle, numpy only).

| id | adopted or rejected | section changed | reason |
| --- | --- | --- | --- |
| 1 | adopted | 3, 12 | Kcarry (`min(K0, clusters carrying each arm's mass)`), Kclus (arm count only under cluster-level assignment) and Ktest (arm count where a 0.001 chi-square test of arm shares rejects) join the family before D1, with V3a (arm leverage) and the dominance condition. Re-screened at R = 4,000: V3ac with Ktest or Kclus has 0 unsafe cells and label agreement 0.999 and 1.000; Kcarry fails the 99% label rule (0.986). The `att` concentration note is section 12 Q1 |
| 2 | adopted | 7, 8 (G4) | each mutation keeps the rest of the chosen rule, is read on the same fits and has a declared witness with exact power from `mut3.py`: raw `J` and V0 on fewlarge `re+` (coverage 0.877 and 0.879, power 1.00), total mass on `ctk` 4 of 40 (0.903, power 1.00 at R = 2,000), the condition on giant0.5 at the floor 4 (SE ratio 1.22). `sum w` is calibration-neutral (0.947 at ICC 0.05), kept as a unit witness, and B2's reason restated as df and labelling |
| 3 | adopted | 2 (E5), 3, 8 (G2) | no floor moves. The dominance condition (`I <= 1.07`, V3's working-model inflation) withholds giant0.5 at every floor (`I` = 1.22); without it V3a reads 1.222 at the floor 4, which fails D1 rule 2. G2 is stated per floor family; `ltmle5` (`K` 4.5, `I` 1.016) is a measured floor-4 calibration cell (pilot 0.974 and 0.973 at ICC 0.2). `K0 >= f` gives only `s_max <= f^(-1/2)`, stated |
| 4a | adopted | 4 (rule 2), 8 | D1 rule 2 applies G1 itself, anti-conservative side on the full band, at the registered R (4,000) on the fixed-size cells a leading candidate supports |
| 4b | adopted | 4 (rule 1), 8 (G0, G3) | one threshold, 99% label agreement, in rule 1, G0 and G3. "Every replicate" in G0 is dropped because Ktest's test has level 0.001; the variance identity stays per replicate |
| 4c | adopted | 8 (G1) | the band test stated in full: SE-ratio interval, coverage floor 0.92, the conservative and finite-sample readings; SE ratio defined as `sqrt(mean se^2)/sd` |
| 5 | adopted | 4 | `re+` (ATE and EY1 curve ICC 0.2 to 0.3, row-level treatment) on fewlarge and giant0.3, and `ct+` on fewlarge, giant0.3 and lognormal J = 30. `edge.py` puts the leader's thinnest margin there: 0.933 to 0.935 at R = 16,000 |
| 6a | adopted | 8 (sizing) | random-size calibration cells get R for 4,000 expected supported replicates (4,400 to 5,600); cells supported in under half the draws become safety cells |
| 6b | adopted | 8 (G1) | random-size cells read `1/sd(z)` of the PIT-normalised studentised error, not the pooled ratio |
| 6c | adopted | 8 (sizing) | about 70 readings (46 fixed-size), each at its own floor (arm means and ATT 15); per-reading pass 0.9997 at R = 4,000, family 0.98 if independent; the declaration recomputes and raises R to reach 0.95 |
| 6d | adopted | 8 (G1) | `sqrt(mean se^2)/sd` |
| 7 | adopted | 8 (sizing) | R = 4,000 reads a true 1.10 as conservative with probability 0.60; the designed chance of each reading at 1.00 to 1.07 is stated; both readings are passes, and the docs wording of a mixed table is given |
| 8 | adopted | 2 (iii), 4, 7 | `floor(K + 0.5)` everywhere, tested at 8.5 and 9.5; the half-cluster slack is measured by `slack10` (`K` 8.67; pilot 0.958, SE ratio 1.016) in D1 and G3 |
| 9 | adopted | 6 | 10 and 20 are named as the default floors (`_inference_status.py:141`, `:165`); replicate fits take them because they belong to no floor family (`replicate.py:782`, `_inference_status.py:693`) |
| 10 | adopted | 2, 3, 5 | the `K = J`, `K - 2 = J - 2` sentence; V1 called a plug-in of (E1); the mass-proportional re-centring `S_hat_g - s_g sum S_hat` defined in section 2 and tested in section 7; the sentence that K0 is `G*(0)` and V3 carries safety |
| 11 | adopted | 4, 8 | fit counts recomputed for rev 3's cells and R: D1 about 13 core-hours, the registered study about 15 |
| 12 | adopted | plan, plan-review-1.md | the review 1 disposition moved to a remediation table in `plan-review-1.md` and deleted from the plan |
| check 2 (jackknife qualifier) | adopted | 2 (E2) | "the jackknife of the linearised ratio, not the library's refit jackknife" |
| check 3 (pinning) | adopted | 4 | `d1_select.py`, the cell list and the candidate list are committed before the first replicate; the D1 result records the commit |
| check 3 (100 supported, score ties) | adopted | 4 | rule 2(b) reads cells with at least 100 supported replicates; score differences of 2 or fewer are ties |
| check 5 (Eric) | adopted | Decisions for Eric | the three support changes (few treated and dominant clusters, uniform sizes at J = 9 to 11, bands below 40) with recommendations; Q2 and `concentrated_psu_plugin` need no decision |

Not adopted as worded: finding 4a's alternative of a point-SE-ratio threshold of 0.96 in D1. At
D1's R = 2,000 a true ratio of 1.00 reads below 0.96 with probability about 0.008 per reading, so
over about 70 readings a calibrated candidate would fail with probability about 0.4. D1 instead
runs its calibration cells at the registered R and applies G1 itself.

## Rev 3 check (2026-12-07, plans `e72d6936`)

Reviewer: Opus. I read rev 3 in full, the two remediation tables and the new screens. Probes, all
oracle and numpy-only, are in `/tmp/claude-0/-home-user/5d78978c-bf90-59b0-8c0b-48f3b41d6ff6/scratchpad/scr/`:

- `v3a.py`, rerun;
- `mut3.py`, on three witnesses with fresh seeds;
- `edge2.py` and `edge3.py`, which push the edge further (ICC 0.5, three large clusters of 20%,
  two of 22%, a giant at 0.31);
- a check of the V3a/V0 ratio at equal sizes.

### Verdict: approve with fixes

Findings 1 to 12 and the check items are resolved. I accept the one non-adoption. The arithmetic
and the screen claims I re-ran hold. Three new items change the declared family or its scope, so
fix them in the plans commit that pins `d1_select.py`, before the first D1 replicate (R3-1 and
R3-2), or state them in rev 4 (R3-3). The rest are minor. No floor or threshold moves. The 0.92
coverage floor and the 0.93/1.07 band are those of studies.md.

### Review 2 findings, rechecked

| id | status | evidence |
| --- | --- | --- |
| 1 (no passing candidate) | resolved | Kcarry, Kclus and Ktest are declared. Ktest leaves the label unchanged in 0.999 of draws at the floor cells, because its test has level 0.001 under row-level assignment. On cluster-level designs and on `mix6` it switches to the arm count. Kcarry's 0.986 fails the 99% rule, as the plan says. |
| 2 (mutations) | resolved | My fresh-seed `mut3` run reproduces the witnesses: total mass on `ctk` 4 of 40, 0.905 (power 0.99 at R = 2,000); raw `J` on fewlarge at ICC 0.2, 0.880; V0, 0.882; no condition at giant0.5 floor 4, SE ratio 1.220. The `sum w` mutation is kept only as a unit witness, honestly restated as a df and label component. |
| 3 (low floors) | resolved | G2 is given per family. With the condition, giant0.5 is withheld at the floor 4. `ltmle5` (I recomputed K0 4.545 and I 1.016) is a measured floor-4 calibration cell. The bound `s_max <= f^(-1/2)` is stated. |
| 4a | resolved differently, accepted | The reason holds: `P(r_hat < 0.96 | r = 1, R = 2,000) = 0.008`, so about 0.43 over 70 readings. Running D1's calibration cells at the registered R and applying G1 is stricter and identical to the gate. See R3-4 for one side effect. |
| 4b, 4c | resolved | One 99% threshold for rule 1, G0 and G3. G1 is written out in full. |
| 5 | resolved | `re+` and `ct+` are added. `edge2` shows the plateau extends to fewlarge at ICC 0.5 (0.938, SE ratio 1.067). The "three large" designs (K0 8.2) are withheld at the floor 9. Two 22% clusters and a giant at 0.31 cover 0.98 to 0.99. The edge is fewlarge-type designs, as the plan says. |
| 6a to 6d | resolved | R for 4,000 expected supported replicates; the `1/sd(z)` reading; about 70 readings, with the family probability recomputed; the SE ratio defined. |
| 7 | resolved | 0.60 at a true 1.10; the readings at 1.03 to 1.06 are stated, and so is the docs wording. |
| 8 to 12 | resolved | `floor(K + 0.5)` with `slack10` (I recomputed K0 8.67); the default floors named correctly; re-centring defined; the costs recomputed; the disposition moved into the review files. |

### Statistics of what is new

- **(E5).** The formula follows from (E1) applied to V3. Giant plus singletons gives
  `I^2 = s/(1-s) + 1 - s`, so `I = 1.07` at `s = 0.315`, as stated. The condition is design-only
  and labelled a convention.
- **V3a.** I re-derived it: `psi_(g) - psi_hat = -(S_1g/(1-s_1g) + S_0g/(1-s_0g))/n` with the
  plan's scaling. It is exact for a difference of Hajek means. `v3a.py` reproduces the claims:
  V3 against V3a reads 0.927 against 1.027 on `mix6` at ICC 0.1, and 0.941 against 1.042 on `ctk6`.
- **Ktest.** It is a pretest on the treatment, which is ancillary to the outcome given the design.
  So the selection effect is mild, and it is measured per replicate in any case. It has one
  discontinuity at p = 0.001, convention (vii). Its good property: for large clusters it switches
  to Karm wherever propensities differ, and Karm's noise is small there. Small clusters with
  moderate between-cluster propensity variation get Karm's noise. That is a specificity question,
  not a safety one (R3-5).
- **Cost.** D1 is 146,000 point fits plus 20,000 others, about 12.6 core-hours. The registered
  study is 168,000 plus 24,000, about 14.7. Both check out from the cell lists. The growth comes
  from the 4,000-replicate calibration cells and fewlarge `re+` at 12,000, both review-driven and
  justified.

### New findings

R3-1. **Medium: section 3 (V3a) and section 9. V3a moves the variance at the validated equal-size
floor designs, and the tie order prefers it.**
- At row-level assignment, V3a/V0 is 1.0010 at equal100, 1.0009 at equal40, and at floor10 (10 of
  10 rows) a median of 1.017 with a 5-95% range of 0.988 to 1.069 per replicate. Rule 1 exempts
  V3a from the equality, and rule 4 ranks "V3a before V3".
- If V3a is chosen, every clustered study with row-level treatment moves, including the few-cluster
  floor studies. That is a regeneration scope that sections 9 and 11 neither size nor cost.
- Fix: declare now a candidate "V3a where Ktest rejects, else V3". It equals today's variance at
  equal sizes and keeps V3a where it matters (`mix6`, `ctk`). Place it before plain V3a in the
  tie order, and state the regeneration scope if plain V3a is chosen.

R3-2. **Medium: sections 3 and 5. Ktest, V3a and I are defined only for a binary point-treatment
contrast with total-mass centring.** The family must be complete before D1. State for each of
these what Ktest, V3a and I use, or that they fall back to K0, V3 and the total-mass I:
- multi-arm (`arms3_*`);
- continuous-exposure (effect curves, shift and IPSI);
- LTMLE (the follow indicator per node);
- MSM, structural and blip fits;
- `att`/`atc`: I should use the centring mass `s` of the estimate, the treated mass for `att`.

Also give V3a a guard for `s_ag = 1`, a single cluster carrying an arm, which divides by zero. It
is withheld by `K` anyway, but the code must not divide first.

R3-3. **Medium: sections 8 and 12. Publish fewlarge `re+` as a coverage shortfall, not as
"conservative".**
- The pilot leader covers 0.933 to 0.935 there with an SE ratio of 1.03 to 1.05. The SE is not
  short: the df is. K0 = 10.9 gives `t(8.9)`, while the correlated design behaves like about 4
  clusters.
- Sizing R = 12,000 before the run so that a true 0.934 clears the unchanged 0.92 floor is design,
  not buying replications. But that cell would then read "conservative" by the SE-ratio rule while
  covering 0.93.
- Library fits may lose a little more. S1's library fewlarge covered 0.920 against the oracle's
  0.926. At a true 0.930, R = 12,000 passes the floor with about 0.96, and at 0.922 with about 0.6.
- Fix: say in rev 4 and the docs that few-large-cluster designs with strong within-cluster
  correlation cover about 0.93 under the rule (convention (i) and K0's optimism, (E4)). Publish
  that row with its coverage, not under the conservative wording. Declare now that a red reading
  there goes to diagnosis, never to a rerun.

R3-4. **Minor: section 4, rule 2(a) and rule 3.** Only the 22 cells the pilot leader supports run
at R = 4,000. A candidate that also supports another fixed-size cell is held to G1 there at
R = 2,000, which a calibrated cell fails about 10% of the time. That biases selection toward the
pilot's leader. Read cells below 4,000 replicates by rule 2(b) and leave them out of rule 2(a), or
say why not. The tie margin of 2 softens the effect on rule 3.

R3-5. **Minor: section 4, cells.** Add one `cv` cell at the floor size, for example J = 10 to 20
clusters of 10 to 20 rows with propensity varying by cluster (logit SD about 1). There Ktest
rejects and Karm's noise reaches the label. Report the label share against today's. It is not
a rule 1 cell, because today's label there may itself be optimistic.

R3-6. **Minor: the condition's rationale (section 2 (E5), Decisions for Eric 1).** At the floor 4,
the condition withholds fits that over-cover: giant0.5 covers 0.999 at SE ratio 1.22. Their
interval is unchanged; only the label moves. Its real argument is (E3), the share bound under
correlation that the oracle's normal law cannot show, plus honest labelling of a 22%-wide
interval. Say both in (E5) and in the text for Eric, so the decision is not read as a safety fix
for those fits.

R3-7. **Minor: section 4, cost.** The LTMLE and JK1 rate of "three times" a point fit is carried
over unmeasured. Let the smoke measure it (studies.md, "Measure throughput") and restate the
estimate in the brief.

### Decisions for Eric

The three listed items are the right ones. Decision 1 now also covers the dominance condition at
the LTMLE floors, and R3-6 asks that its wording be accurate. Nothing new needs his decision,
unless R3-1's regeneration scope (plain V3a chosen) proves large. Then the plain-V3a regeneration
is a cost to put to him.

### Remediation (plan rev 3.1, 2026-12-07)

| id | adopted or rejected | section changed | reason |
| --- | --- | --- | --- |
| R3-1 | adopted | 3, 4 (rules 1 and 4), 7, 8 (G0, G4) | V3t, "V3a where Ktest rejects, else V3", is declared and placed ahead of V3a in the tie order. Section 3 states the regeneration scope if plain V3a were chosen: every clustered study with row-level treatment, floor studies included, sized by section 9's inventory and put to Eric as a cost. The pilot gained a row, so `cand3.py` was re-run: V3tc/Ktest has 0 unsafe cells, score 25 and label agreement 0.999, the same as V3ac/Ktest. Earlier candidates reproduce bit for bit |
| R3-2 | adopted | 3 ("Estimand families"), 7, 10 | arms and `I` stated for binary point, `att`/`atc` (centring mass), multi-arm (J x L chi-square), continuous exposure (K0, V3), LTMLE (follow indicator per node, V3 fallback) and MSM, structural and blip fits (K0, V3). The guard for one cluster carrying a whole arm: the arm count withholds the estimate before V3a is evaluated, tested |
| R3-3 | adopted | 8 (G1), 10, 12 | fewlarge `re+` publishes with its coverage ("covers about 0.93", the df not the SE is short), never under the conservative wording. The library-fit risk is stated (0.96 at a true 0.930, about 0.6 at 0.922). A red reading goes to diagnosis, never to a rerun |
| R3-4 | adopted | 4 (rules 2 and 3) | rule 2(a) reads only cells run at R >= 4,000. Cells at 2,000 go to rule 2(b), and rule 3 counts them by 2(b) plus a point SE ratio in [0.96, 1.09] |
| R3-5 | adopted | 4 (laws, cells) | `cvp` cell (12 clusters of 15 rows, cluster logit offset SD 1). The label share against today's is reported. It is not a rule 1 cell. 57 cells; cost +0.1 core-hours |
| R3-6 | adopted | 2 (E5), Decisions for Eric 1 | the dominance condition is described as labelling, not a coverage fix, at low floors (giant0.5 over-covers at 1.22). Its grounds are (E3) and honest labelling. Decision 1 separates the safety part (few treated clusters) from the labelling part |
| R3-7 | adopted | 4 (cost) | the 3x LTMLE/JK1 rate is marked unmeasured. The smoke measures it ("Measure throughput") and the brief restates the cost |

## Rev 4 review (pre-D1 design review, plans `feb6fea1`)

Reviewer: Opus, 2026-12-07. I read the rev 4 diff of `plan.md` and the `family.py`, `d1.py` and
`d1_select.py` changes since `13c4b3ea`, together with the rev 4 pilot outputs in
`/tmp/claude-0/x151-f1-rev4/` (`pilot2.rank.txt`, and the `pilot2/` unit files for the `Krho_ik`
distributions).

I also ran my own diagnosis of the floor-cell SE inflation: library fits through `d1.point_draw`
and `d1.fit_point` at cleverly `7fec4e78`, in a scratch copy, 1,000 to 1,500 replicates per arm.
No repo file was changed.

### Verdict: fix first (small, all before the first D1 replicate)

The theory and the implementation of `df_IK` are right. The pretest cannot lower coverage, and my
diagnosis supports section 12's item 5. Three declarations still need settling before the rule is
frozen: the conditions for item 5 (R4-1), an updated "none passes" risk (R4-2), and a reported
variant so that Eric's decision 4 has D1 data (R4-3). The rest is minor.

### `df_IK`: theory and code

- **What it is.** `df_IK = Krho_ik_V3 - 1` is `satt(gamma, s, a)` with
  `gamma_g = q_g + rho_hat (m_g^2 - q_g)` and V3's weights `a_g = (J-1)/J/(1-s_g)^2`. That is the
  Bell-McCaffrey/IK two-moment df of V3 under the equicorrelated working model, using (E4)'s
  closed form, which I verified in review 2 to 5e-15. At equal masses the `gamma_g` are equal, so
  the df is `J - 1` for any `rho_hat`, and `min(K - 2, df_IK) = J - 2`. Rule 1's identity of label
  and interval holds by construction, and the pilot confirms it at floor9, floor10 and equal100.
- **Code.** `family.reference` applies the mode as declared:
  - `r` always, and `rT`/`rL` when the ANOVA p-value is below 0.001;
  - the min with `K - 2`;
  - the normal reference only when both counts round to 40 or more;
  - `rL` lowers the label count.

  `d1_select` uses the mode's per-replicate df for the random-size `z` reading, and it keys the
  cache on the full count string. The fixed-size SE ratio does not depend on the mode, which is
  correct: the modes change only the critical value.
- **The df-below-1 withholding never fires.** `Krho_ik` has a structural floor near 2: as
  `rho -> 1` the giant's single term dominates. On the pilot files, `re+` giant0.3 reads `Krho_ik`
  2.01 to 2.56 (1% to 95%), with no draw below 2. So `df_IK` reaches about 1.0 but stays at or
  above it, and the "df below 1 withholds" convention is effectively dead. The cost appears as
  width instead: `t(1.01)` has a critical value of about 12.6. Say so in (E6) and convention
  (viii).
- **The pretest as a two-stage procedure.** In every replicate the `rT` interval contains the
  mode-free one, because its df is a minimum. So `rT`'s coverage is at least the mode-free
  candidate's in every cell and replicate, and at most `r`'s. The pretest's data dependence (CSS
  l.548-555) cannot push coverage below the mode-free level. The only risk is under-correction in
  replicates that do not reject. That risk is small where it matters: `df_IK` departs from `K - 2`
  only when large clusters hold the mass, and large clusters give the F test power. The pretest
  rejects in 1.000 of fewlarge `re+` draws, 0.956 of `re` lognormal J = 30 (EY1) and 0.835 of `re`
  tenlarge (EY1).

  The test's level is not 0.001 where the design is one giant plus singletons. Its within-cluster
  information comes from the giant alone, while the heteroskedastic curve values of the singletons
  fill the between-cluster mean square. That gives 1.1% false rejections at `iid` giant0.3 and 6%
  at giant0.1 (EY0), each one turning a calibrated normal or `t(8.6)` interval into one with
  `df_IK` near 1 to 6.

  It is labelled a convention and it is safe. But D1 should record the two-stage behaviour (R4-4).

### Floor cells: SE ratio 1.10 to 1.12. Is it a problem, and is item 5 principled?

**Diagnosis.**

| configuration | ATE | EY1 | EY0 |
| --- | --- | --- | --- |
| `iid_floor10` (10 x 10 rows), S1 learners | 1.109 | 1.089 | 1.159 |
| `iid_floor10`, minimal correctly specified Q (A, W0, W1, A·W3; unpenalised logistic g) | 1.132 | 1.123 | 1.184 |
| J = 10 clusters of 200 rows (n = 2,000), S1 learners | 1.025 | 1.002 | 0.988 |
| J = 10 clusters of 20 per 100 rows | 1.032 | 0.999 | 0.989 |

The SE ratios on the library's own variance reproduce the pilot's 1.10 to 1.12. A minimal
correctly specified outcome model does not remove the inflation, so it does not come from D1's
28-feature outcome learner overfitting. At the same J = 10 with 200 rows per cluster it is gone.
Coverage at floor10 is 0.955 to 0.971 throughout.

The inflation is therefore a small-n property, about 100 rows, of today's cross-fitted influence
curve variance, not a cluster-count or leverage effect. It is conservative, and the floor study
`few-cluster-floor-stacked` carries the same signature (1.09 to 1.11 at its 10-row size). It is
not a defect of this fix and not a reason to hold D1. It is, however, a finding about today's
estimator at n of about 100, and it should be recorded.

**Item 5 is principled, not gaming, provided four things are declared before the run (R4-1).**
Rule 2(a) exists to test whether a candidate's intervals are calibrated. Where a candidate's label
and interval equal today's in every replicate (rule 1 already enforces this to 1e-12 at those
cells), its G1 reading is today's reading. That reading cannot tell the candidates apart, and it
would let a pre-existing small-n property of the library veto every possible fix. That is a cell
measuring the wrong thing, which studies.md says to fix before the run.

It would be gaming if:

- it were decided after D1's readings;
- it skipped a cell where a candidate's interval differs from today's;
- the red reading disappeared.

None of these holds if it is written as R4-1 below.

### `rT` at one dominant correlated cluster

At `re+` giant0.3 the mode-free candidate already covers 0.988 to 0.989. `rT` raises that to
0.992 at 5 times the width (10.2 against 2.0 Monte Carlo SDs), keeps `supported`, and still scores
as calibrated, because the SE ratio, which the df does not touch, is 1.007.

This is inconsistent with (E5)'s own argument, which withholds `supported` from giant0.5 because
"a `supported` label on an interval about 22% too wide misstates it". G1 cannot see over-width
from a df: the SE band's upper edge guards width only when width is proportional to the SE, and
studies.md treats over-coverage alone as no defect. So D1's rules will prefer `rT` over any
variant that relabels this case.

The plan puts it to Eric (decision 4, section 12 item 3), which is the right venue. But he should
decide with D1 data in hand, which needs R4-3.

### Findings

R4-1. **Medium, fix first. Write item 5 as a declared, mechanical rule.**
- (a) Apply it per candidate: rule 2(a) skips a (cell, estimand) for a candidate only when that
  candidate's label and half-width equal today's in every replicate, to 1e-12 relative. As worded
  ("cells where every candidate's interval equals today's"), it never triggers, because the V3a
  forms differ from today's at row-level equal sizes.
- (b) Report today's G1 reading of the skipped cells in the D1 table.
- (c) Record the small-n inflation as a finding with an owner, using my table above. It belongs to
  today's estimator at about 100 rows, not to this fix.
- (d) Declare the same treatment now for the registered study's G0/G1 equal-size cells, so it is
  not decided after that run either.
- Skipped cells add nothing to the rule 3 score. They would add the same amount to every candidate
  that skips them, but say so.

R4-2. **Medium, fix first. Restate the "none passes" risk with the library's own ratios.**
- The pilot reads the leader's SE ratio at 1.075 for the `iid` giant0.3 ATE and 1.070 for the
  `iid` fewlarge ATE: V3's designed conservativeness plus the library's. Both are R = 4,000 rule
  2(a) cells.
- At a true 1.075 the conservative reading fails with probability about 0.02; at 1.09, about 0.18.
  The pilot's SE of about 0.017 allows either.
- Section 4's "about 0.02 on the other fixed-size readings" assumed oracle ratios. Recompute it from
  the pilot's point ratios, and state the combined probability of "none passes" through these
  cells, so a red there is read as designed rather than as a surprise. No bound moves.

R4-3. **Medium, fix first. Give decision 4 its data.**
- Add a reported, non-competing variant of the leader: `rT`, with `few_cluster_plugin` where the
  applied `Krho_ik` rounds below 3 (the existing withholding count, applied as a label). Put its
  `re+` giant0.3 and `iid` giant cells in the D1 table beside `rT`.
- This costs nothing at run time: it is a readout of the stored components, but it must be
  declared before the run.
- Eric then chooses between a 5-times-wider `supported` interval and the experimental label with
  measured coverage and width.
- Decision 4's text should also state the (E5) inconsistency above, and note that the df-below-1
  withholding never fires.

R4-4. **Minor. Record the two-stage behaviour.**
- For each cell and estimand, `d1_select` should print the pretest's rejection share (from the
  stored `fp`) and the `rT` coverage split by pretest outcome.
- (E6) should state that the pretest's level is not held at giant plus singletons (1% to 6% false
  rejections, each turning the interval into one with `df_IK` near 1), and that coverage under
  `rT` is bounded below by the mode-free candidate's.

R4-5. **Minor.**
- The `rL` row of section 3 says "never supported" at fewlarge `re+` and "withholds" at giant0.3.
  The pilot shows giant0.3 supported in 0.26 of draws and covering 0.25 over all replicates, the
  rest withheld. That is consistent, but the D1 table should spell out that `rL`'s coverage counts
  withheld replicates.
- The IK source row in section 0 cites ICC 0.5 designs. The plan's use at ICC 0.25 with V3 rather
  than CV2 is a convention, (viii); say so in the table.

### Remediation (plan rev 4.1, 2026-12-07)

The row thread adopted every item. Plan rev 4.1 and the D1 code fold them in before any D1
replicate; the run guard still refuses a dirty tree, and a smoke of four cells (60 replicates,
`--smoke --seed-prefix sm41:`) ran `d1.py` and `d1_select.py` end to end.

| finding | disposition | where | what changed |
| --- | --- | --- | --- |
| R4-1 (a), per-candidate skip | adopted | plan section 4 rule 2(a); `d1_select.py` (`same`, `SAME_TOL`); declaration, readings 2 | A (cell, estimand) is skipped for a candidate only where its label equals today's and its half-width equals today's to 1e-12 relative in every replicate (both withheld counts as equal). On the smoke, V3tc/Ktest_css@rT and @rL skip floor9; V3ac/Ktest_css@rT does not (V3a differs at row-level equal sizes). |
| R4-1 (b), skipped readings reported | adopted | `d1_select.py` D1 table ("2a skipped (= today's)"); plan section 4 | The G1 reading is computed and printed; a red one gets an owner row. |
| R4-1 (c), the finding | adopted | plan sections 4 and 8, item 5 of section 12; declaration, open points | References X151-F3 (`external-review/library-audit-2026-12-06/findings/X151-F3.md`, `a8a76dcd`). |
| R4-1 (d), registered study | adopted | plan section 8, G0 | Equal-size G0/G1 readings whose label and interval equal the pre-fix ones to 1e-12 are reported with their verdict (owner row under X151-F3 if red) and are not gates. |
| R4-1, score | adopted | plan rule 3; `d1_select.py`; declaration, reading 4 | A skipped cell adds nothing to the score. |
| R4-2 | adopted | plan section 4, "The remaining 'none passes' risk" | Library SE ratios 1.074 (`iid` giant0.3 ATE) and 1.070 (`iid` fewlarge ATE); about 0.02 at a true 1.075 and 0.18 at 1.09. Over the 15 piloted R >= 4,000 readings: 0.02 at the pilot's point ratios, about 0.28 with the pilot's own sampling error carried. The section 4 sentence that cited section 8's oracle-based 0.02 is replaced. |
| R4-3 | adopted | plan section 3 ("A reported variant"), Decisions for Eric item 4, section 12 item 3; `family.variant_label`, `family.VARIANT_OF`; `d1_select.py` variant table; declaration, reading 8 | The `rT` interval labelled `few_cluster_plugin` where the pretest rejects and `floor(Krho_ik + 0.5) < 3`, reported beside the leader and an `rT` winner, never selected. Decision 4 now gives the pilot's coverage and half-width for `rT` and the variant (`re+` giant0.3: `rT` supported 1.00 at 0.989 to 0.992 and 9.8 to 10.2; the variant supported 0.26 to 0.39 at 0.97 and 0.8, the relabelled 61% to 74% covering 1.000 at 13 to 14), states the tension with (E5), notes that the df-below-1 withholding never fires, and recommends the variant's label. |
| R4-4 | adopted | `d1_select.py` two-stage table; plan (E6), section 4; declaration, reading 8 | Per (cell, estimand): the pretest's rejection share and the coverage of `rT` and of its mode-free counterpart by pretest outcome. (E6) states the real false-rejection rate at giant designs (1% to 3% for the ATE at giant0.3, 2% to 6% for the arm means at giant0.1, 4% to 9% at giant0.3) and that `rT`'s coverage is bounded below by the mode-free candidate's and above by `r`'s. |
| R4-5 | adopted | plan section 3 (pilot reading), section 0's IK row, convention (viii); `d1_select.py` table note | `rL`'s coverage counts withheld draws (at `re+` giant0.3, 0.383 = the supported 39% covering 0.973 plus the withheld 61%); IK's use at ICC 0.25 with V3 is labelled a convention. Section 3's widths are named half-widths. |
