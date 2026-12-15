# X151-F5/F4 plan review 1

Reviewer: adversarial plan reviewer (Opus), 2026-12-09. I reviewed plan rev 1 (`plan.md`), its probes
and the outputs in `probes/out/`, plus `scope.md`, `findings-review-1.md`, `progress.md`, F1 plan
section 4a and `fixes/F1/d2/result/d2_select-output.txt`. Library: cleverly-tmle
`claude/project-thread-rnoq4v` at `cd198b3d`. The plan's base, `3c99ab41`, is an ancestor of it.
I ran nothing. Every number below comes from committed outputs.

## Verdict

**Approve with fixes.** The direction holds up. A per-estimate arm-support label that withdraws
`supported` and changes no number is the honest response to a failure that no measured variance
fix closes for an unknown learner. But four parts need to change before D3 runs:

- the D3 floor rule (R1);
- the treatment of the shipped bootstrap (R2);
- the "no correction works" claim and the learner coverage (R3);
- the external validity of a floor calibrated on one two-point law (R5).

The unclustered ATT should be filed now (R6). After the fixes, sections 6 and 7 need a re-review.

## Findings

### R1 (major, study design) The D3 floor rule is likely unsatisfiable, and it dilutes the boundary

**The rule.** For each candidate F, it pools "the readings over replicates whose arm count is at
least F, by estimand", and it requires every pooled reading to reach coverage ≥ 0.944 and an SE
ratio ≥ 0.96. It has three defects.

1. **No floor can pass.** Some cells always have arm counts at or above every candidate F, yet
   read under 0.944 at R = 4000 in D2:
   - ct_equal100 EY0 reads 0.941 and ATT reads 0.937-0.938 (count about 550-820);
   - under today's reference, iid_mix30 EY0 reads 0.940 (count about 535);
   - unclustered EY0 at mix30 reads 0.929 (R = 1000, `uncl_cov.txt`).

   If the controls or EY0 enter the pool, no F in {60, …, 150} passes. The rule has no branch for
   that outcome.
2. **Pooling hides the boundary.** For F = 100 the pool combines the half of lo = 0.04 above 100
   with all of lo = 0.05 and lo = 0.07 and the iid controls. Those well-supported replicates
   outweigh the failing ones just above F. What a user meets is the coverage just above the floor,
   not an average over everything above it.
3. **A pooled SE ratio has no clear meaning.** It averages cells with different `sd(psi)`.

**Fix.**

- Read each cell and each estimand separately, on the replicates the floor would label
  `supported`, in count bins [F, 1.5F).
- Apply each estimand's rule only through the arm that bounds it: EY1 and the ATE through the
  treated count, and the ATT through the control count.
- State the decision as the registered bar: the 99% Clopper-Pearson lower end ≥ 0.92, plus a stated
  point margin such as 0.94. Add an SE-ratio interval per cell.
- Pre-declare two things:
  - a no-solution outcome: extend the candidates to 200 and 300, then return to review;
  - a gap at ample support (ct_equal100, EY0) is F6 or F3 territory. It is reported, and it is kept
    out of the F selection.
- Recompute the stated failure probabilities. By normal approximation I get about 0.002, not
  0.0085, for a 0.940 cell at R = 4000.
- D3 runs R = 2000, while the margin argument uses R = 4000. Say which applies.

### R2 (major, alternatives) The shipped full-refit bootstrap is called "not measured, cost unknown"

`TMLE(n_bootstrap=…)` already ships a full-refit bootstrap (`estimators/tmle.py:1436`). Its
cross-fitted point variant reads experimental (`CROSS_FITTED_BOOTSTRAP_REASON`, SE ratio
1.17-1.33). It targets `var(psi)` directly, so in principle it captures mechanisms 1 and 2, the
shrunk `1/g_n²` and the remainder. It is the obvious statistically motivated alternative.

The new `StatusRecord` also needs a true `bootstrap_note` and `alternative`. As written, the plan
sets `alternative=NO_ALTERNATIVE` without evidence.

**Fix.** Add a bootstrap pilot to D3: in-sample and cross-fitted, B = 200, R = 400, on mix30
lo = 0.02, mix6 and unclustered mix6, reading the ATE, EY1 and ATT. That costs about 400 × 200 ×
0.55 s ≈ 12 CPU-hours a cell, about 25-35 CPU-hours in all, or less with B = 100 for coverage
alone.

- If the bootstrap reaches the bar below the floor, the label's `alternative` names it, which
  beats leaving no supported route.
- If it does not, write the measured reason into `bootstrap_note`.

### R3 (major, evidence and decision text) "No measured correction restores coverage" is false as stated

A better-specified or unpenalized `g` does pass at a count of about 52-55, all at R = 1000
(`cand.txt`):

- `gv` reads 0.955 (mix30 ATE) and 0.975 (mix6 ATE);
- `gu` reads 0.962 (mix30 ATE) and 0.978 (mix6 ATE).

Mechanism 1 is therefore largely an effect of the learner's penalty (`C=1`; `g_probe.txt`: the
in-sample `1/g²` ratio is 0.77-0.79). Only the mix6 ATT stays short under `gu` and `gv` (0.934).

The label is still right, because the user's learner is unknown. But E1 tells Eric otherwise, and
D3 calibrates F on the `C=1` learner alone. The default SuperLearner enters only after F is fixed.

**Fix.**

- Correct the E1 text and the section 3 table: a parsimonious `g` restores coverage in these laws,
  and the floor withdraws the claim because that cannot be known per fit.
- Put the default SuperLearner on the D3 ladder, at lo 0.02-0.05 and on mix6, and take F as the
  larger of the two learners' floors.
- Report whether the failure exists at all under the defaults.

Two more corrections belong in the section 3 table:

- No out-of-fold, cluster-grouped calibration was tried. The harm on the ct cells came from
  in-sample calibration.
- No Kish-indexed variance inflation was tried, such as `var · (1 + c/count)`. Either say why it is
  dominated, which is the case if it needs SE ratios of about 1.05-1.08 to reach 0.95 because of
  mechanism 3, or measure it offline from the stored D3 replicates. That costs nothing extra.

### R4 (major, root cause) The attribution is right in direction but overstated in places

1. **The ladder does not resolve coverage.** At R = 300 each coverage carries a 99% half-width of
   about ±0.035, so 0.927 against 0.953 is not resolved. The SE-ratio trend is the real evidence.
   The lo = 0.01 rung has a different mechanism: the bound 0.0147 is above the true 0.01, and
   `gb` shows truncation bias. It is not evidence that the count tracks calibration.
2. **The remainder is not independently "uncontained".** With known `g`, the SE ratio is 1.006
   while `sd(rem)/sd` is 0.33. The IC variance overstates `var(L)` (`sd(L)/√E varL` = 0.964, about
   +8% in variance), which offsets the remainder. Mechanisms 1 and 2 are not separately identified.
   Say so.
3. **The "unclustered fits" are not unclustered fits.** `uncl_cov.py` reuses `f5_decomp.py`'s
   clustered fits (`id="cl"`) with a row-level variance. Every probe fits with `id`, and only
   `lab.py` ran a real unclustered fit (one seed, labels only). The cross-fitting split can differ,
   so the claim "unclustered fits fail the same way" is an approximation.
4. **The EY0 risk overlooks D2.** D2 at R = 4000 reads mix30 EY0 at 0.950 (0.940, 0.958) under the
   lead and 0.940 under today's rule, against the 0.918 that section 7 quotes from R = 300. The
   residual risk is the unclustered EY0 (0.929 by the row-variance proxy).

**Fix.**

- Restate claims 1-3 accordingly.
- Cite D2's EY0 reading.
- Make D3's no-id cells real unclustered fits.
- On EY0, use this pre-declared handling: read it in D3 with and without `id`. A shortfall at ample
  count is reported to F6 or F3 and does not block F5 (see R1). If the unclustered EY0 fails the
  bar at R ≥ 2000, file it as a separate finding before registration, as the plan already
  suggests.

### R5 (major, study design) One law family calibrates a universal floor

D3 and the registered study vary lo, k, n and the learner, but always within the two-point
cluster mixture. Kish 100 is then claimed for every point TMLE. The registered study is meant to
show that `supported` above F is safe on laws the plan did not tune on.

**Fix.** Add a smooth-propensity family to D3, with a continuous logit tail giving a range of small
`g`, and at least two of its cells, matched on count, to the registered study's calibration and
boundary blocks. Kish as the statistic was compared only with the curve's Kish. Have D3 also
record the variance-share count `(Σh²)²/Σh⁴` and the share of bound-binding rows per arm, so
that open question 4 and the choice of statistic can be read from data, not assumed.

### R6 (major, scope) File the unclustered ATT now; do not wait for D3

The mix6 ATT under the shipped row-level interval is far below the bar in every probe, for
example 0.820 (R = 1000), 0.837 (`cand.txt`) and 0.848 (`iso.txt`, R = 600). The 99% upper ends
are about 0.85. D2 reads 0.742 at R = 4000 under the clustered SE. The plan already finds the label
`supported` (T02.binary).

Waiting until D3 at R ≥ 3000 leaves a known `supported` blocker unrecorded for days, and nothing
in D3 can move it above 0.92.

**Fix.**

- Run one real unclustered fit now: R = 500, about 5 CPU-minutes, mix6 without `id` (see R4.3).
- Then edit `findings/X151-F5.md` and the 1f TRACKER text to include the ATT and ATC control arm.

ATT coverage also needs cells of its own. At k = 30 the ATT control count is 62-74 at every lo
(`kish.txt`), so a floor of 100 labels the ATT in every ladder cell. The calibration block
("readings … ATT") then has no supported ATT to read, and the ATT rests on iid_equal100 alone.
Add ATT cells whose control count spans F, by varying hi (0.7, 0.8, 0.85) or k, to D3 and to the
calibration and boundary blocks.

### R7 (moderate, code) Simultaneous bands are not covered

`simultaneous=None`, the default, builds a multiplier band wherever one is defined. That band uses
the same influence curves and under-covers on a sparse arm. The plan says nothing about band
status.

**Fix.** A band that contains a below-floor estimate takes `sparse_arm_plugin` too. Add a witness
test, and add the band to the A/B replay listing.

### R8 (moderate, study design) Gaps in the blocks and controls

1. **Unmeasured scope.** Weighted fits and multi-valued treatment are in scope but have no study
   cell. Add one weighted cell (sampling weights correlated with `g`) and one 3-arm cell to the
   safety and calibration blocks, or state that their `supported` claim above F rests on the binary
   unweighted calibration and say why.
2. **The safety cell at lo = 0.02 depends on F.** Choose safety cells after D3 by their count
   distribution (p90 < F), as the boundary cell is chosen.
3. **Mutation control 1 may not show its failure.** It uses lo = 0.01, where truncation binds on
   most low rows. Check whether the existing fit-level truncation condition already demotes that
   fit. If it does, the control cannot show its target failure through the floor; use mix6 and
   mix30 lo = 0.02 instead.
4. **State the power of mutation controls 2 and 3.** Control 2 (D2 EY1 0.896-0.910 at R = 4000)
   fails with probability about 1 at R = 2000. Control 3 (ATT about 0.82 at count about 1280) does
   too.
5. **Add two mutations.** One computes the count on unbounded `g_n`, and the other ignores the
   sampling weights. Both need the weighted cell.
6. **The cost arithmetic.** D3's "16 cells × 2000 × 2 designs" double-counts, because id and no id
   are already cells. Time the SuperLearner before declaring. My estimate of the registered study is
   about 23-30 CPU-hours before raising R, so 35 is plausible. D3 grows to about 20-25 CPU-hours
   with R2, R3 and R5, plus the bootstrap pilot.

### R9 (minor)

1. Section 2 points the D3 rule to "section 7". It is section 6.
2. C-TMLE and the AIPW and one-step paths: "check each at code time" must become a decision. Each
   either stamps the label or is refused, with a test for each.
3. The order of precedence with F1's `withheld` lead and the cluster floors should go in a table,
   with one test per pair.
4. Below-floor fits gain no warning, which is acceptable. The summary text should name the arm and
   the count, as the plan proposes.

## What is sound

- The label withdraws a claim without moving `psi`, `se` or `ci`, and A/B replay is the right
  evidence.
- The ATT weight `g/(1−g)` over controls and the minimum over arms are right.
- The nonzero witnesses (the ATT weight mutation, the wrong arm, the floor patched to 0) can each
  fail.
- Two stages, D3 and then registration, is the right call.
- Raising R by the Jeffreys predictive until the family-wise pass is at least 0.95 meets the
  checklist, once R1's per-cell readings define the rows.

## Remediation

2026-12-09, plan rev 2 (`plan.md`). The rev 2 probes ran at cleverly-tmle `cd198b3d` with
`OMP_NUM_THREADS=1`, about 0.3 CPU-hours, outputs in `probes/out/`. Each finding maps to its change.

| finding | change in rev 2 |
| --- | --- |
| R1.1 no floor can pass | Section 6, rule 5: a cell-estimand at counts of at least 3F in every replicate (ct_equal100 on every estimand, EY0 in the mix and smooth cells) is reported and kept out of the selection. A shortfall there goes to F6 or F3. An ample-support failure at R ≥ 2000 is filed separately before registration. Rule 6 is the no-solution outcome: extend the candidates to 200 and 300 on the same replicates, then stop and return to review. |
| R1.2 pooling hides the boundary | Rules 1-2 read each cell and estimand separately, in count bins [F, 1.5F), [1.5F, 2.25F), and so on. Bins are never mixed, so a failure just above F cannot be averaged away. |
| R1.3 pooled SE ratio | The SE ratio is read per cell-estimand bin, with its 99% bootstrap interval. |
| R1 bounding arm | Rule 5's preamble names each estimand's bounding count: treated for EY1, the ATE, RR and OR; 1/(1−g) for EY0; g/(1−g) for the ATT; the mirror for the ATC. |
| R1 bar and margin | Rule 1 pools the boundary bins within one estimand and learner. It needs the 99% Clopper-Pearson lower end ≥ 0.92 and a point coverage ≥ 0.94. Each cell's boundary bin also needs a point ≥ 0.935 and an SE-ratio interval reaching 0.96. |
| R1 failure probabilities | Recomputed exactly (`probes/cp_fail.py`, `out/cp_fail.txt`). At R = 4000, a cell at 0.940 fails the bar with probability 0.0085, a cell at 0.944 with 0.0002, and a cell at 0.935 with 0.145; the smallest passing point is 0.9310. The rev 1 figure of 0.0085 is the exact value. The review's 0.002 came from a normal approximation that understates the width of the lower end. |
| R1 which R applies | D3 runs at R = 2000. A 0.940 cell fails the per-cell bar there with probability 0.18, so D3 decides on the bin rules. The registered study runs R = 4000 on its calibration and boundary cells and applies the bar per cell. Both are stated in section 6. |
| R2 bootstrap | Section 6, item 3 adds a bootstrap pilot: `n_bootstrap=200`, in-sample and cross-fitted, R = 400, on mix30 lo 0.02 with id and mix6 with and without id, reading the ATE, EY1 and ATT. The timed costs (`probes/timing.py`, `out/timing.txt`) are 0.027 s and 0.14 s per bootstrap replicate, so the pilot costs about 11.4 CPU-hours. Section 4, item 2 sets `alternative` and `bootstrap_note` from the pilot. If a variant qualifies, a registered bootstrap block runs (section 7). Section 3 lists the bootstrap. |
| R3 E1 and the section 3 table | E1 and section 3 now say that `gv` and `gu` restore coverage at a count of about 52-55 in these laws, except the mix6 ATT at 0.934. The floor withdraws the claim because the learner's shrinkage cannot be seen per fit. Section 8 adds this as a docs hint. |
| R3 SuperLearner | Section 6, item 2 adds three default-SuperLearner cells at R = 300 (k = 30 lo 0.02 and lo 0.04, and mix6, each without id) and gives the rule for F_SL. The shipped F is max(F_C1, F_SL). One default fit was timed at about 150 s (143.7 s and 153.1 s), so the block costs about 37.5 CPU-hours. That budget is decision E2. |
| R3 calibration and inflation rows | Section 3 adds out-of-fold grouped calibration as not measured, with the reason. It adds Kish-indexed inflation as measured offline in D3 at no fit cost (section 6, item 4), expected to be dominated. Both join the roadmap item (section 8). |
| R4.1 ladder | Section 1 reads the ladder through the SE-ratio trend. It says the coverage column does not resolve 0.927 from 0.953 at R = 300, and that lo = 0.01 is truncation (`gb`), not count evidence. |
| R4.2 remainder | Section 1, mechanism 2 now says the remainder is not separately identified. With known `g`, the IC variance's overstatement offsets it, so mechanisms 1 and 2 are attributed jointly. |
| R4.3 unclustered fits | Section 1 says rev 1's "unclustered" figures were clustered fits read with a row variance. It reports a real unclustered run (R6). D3's no-id cells are real unclustered fits. |
| R4.4 EY0 | Section 1 cites D2: mix30 EY0 reads 0.950 (0.940, 0.958) under the lead and 0.940 under today's rule. The real unclustered mix6 EY0 reads 0.939 (0.924, 0.952) and passes. The unclustered mix30 EY0 is read in D3 and handled by rule 5. |
| R5 one law family | D3 adds a smooth-propensity family, logit g = logit(g_min) + b·Φ(w0), in six cells covering counts 48-179, plus two smooth ATT cells (`probes/smooth_counts.py`). The calibration, boundary and safety blocks each take a smooth cell. D3 records the variance-share count and the bound share per arm, and the statistic is chosen from them (section 2; section 9, question 4). An unbounded logistic tail was rejected, because 20-80% of its rows fall under the bound. |
| R6 file the unclustered ATT | A real unclustered mix6 run at R = 2000 (`probes/uncl_att.py`, `out/uncl_att.txt`, 8.2 CPU-minutes) confirms the failure: the ATT covers 0.829 (0.806, 0.850) with an SE ratio of 0.752 and reads `supported` (T02.binary) in 2000 of 2000 replicates. The unclustered ATE and EY1 also fail, at 0.930 (lower ends 0.915 and 0.914). This is drafted as a new finding, `X151-F14-draft.md`, not as an edit to F5, because the arm and the estimand differ and F5 stays as audited. Section 8, step 2 files it. TRACKER row 1f in the plan carries F14. |
| R6 ATT cells | D3 adds an ATT ladder at lo 0.02: k = 30 with hi 0.85, 0.8 and 0.7, with and without id, plus k = 15 with hi 0.8 without id. Its control counts are 100, 135, 204 and 77 (`probes/att_counts.py`), spanning the floor. There are also two smooth ATT cells. The calibration and boundary blocks take an ATT cell, and an ATT-controls block holds k = 6 and k = 30 hi 0.9. |
| R7 bands | Section 4, item 5: a band containing a below-floor estimate takes `sparse_arm_plugin`, and its numbers are unchanged. Section 5, test 11 is the band witness. The A/B replay lists band status changes. |
| R8.1 weighted and 3-arm | D3 adds one weighted cell (w ∝ 1/g, count on w/g) and one 3-arm cell. Both enter the registered study's weighted and 3-arm block. |
| R8.2 safety cells | Safety cells are chosen after D3 by p90 count < F. lo = 0.02 enters only if its p90 is under F. |
| R8.3 mutation control 1 | `probes/lab01.py` (`out/lab01.txt`) shows lo = 0.01 reads `supported` in 20 of 20 seeds, with and without id. No fit-level condition demotes it, so the control can show its failure. It also rests on mix30 lo 0.02, because mix6 EY1 alone fails with probability only about 0.6. |
| R8.4 control power | Section 7 states the power of each control: about 1 for controls 2 and 3, and about 1 for control 1 through lo = 0.01 and mix30. |
| R8.5 two mutations | Section 7 adds controls 4 (count on unbounded `g_n`) and 5 (sampling weights ignored), with fast-suite witnesses in section 5 (tests 4 and 5). Every control is read offline from the stored per-mutation counts. |
| R8.6 costs | Recomputed with measured timings. D3 costs about 22 CPU-hours: 10.5 for the 33 `C=1` cells and 11.4 for the bootstrap pilot. The SuperLearner block adds about 37.5, for about 60 in all. The registered study costs about 17 CPU-hours core, or up to about 75 with the bootstrap block (+16) and the SuperLearner block (+42). |
| R9.1 section pointer | Section 2 points to section 6. |
| R9.2 estimators | Section 4, item 4 decides each estimator. Every estimator with an inverse-propensity-weighted point curve takes the label: TMLE with every method (one-step, AIPW, C-TMLE), DRTMLE, AdaptiveIPTW and two-phase fits. An estimator that cannot expose `g_n` takes the label with an explicit reason rather than staying `supported`. Section 5, test 10 gives one test per class. |
| R9.3 precedence | Section 4, item 3 has the table (`withheld`, fit-level `experimental`, `few_cluster_plugin`, grid `experimental`, `supported`). Section 5, test 9 gives one test per pair. |
| R9.4 summary text | Section 4, items 2 and 6: the reason and the summary name the arm and its count. No warning class (section 9, question 2). |

Requested: a re-review of sections 6 and 7 (plan section 8, step 1).

## Re-review

Reviewer: adversarial plan reviewer (Opus), 2026-12-09, on plan rev 2, `X151-F14-draft.md` and
`probes/out/*.txt`, with F1 plan section 4a and `fixes/F1/d2/result/d2_select-output.txt` as
context. I ran no fits. The binomial and Clopper-Pearson figures below are exact; I computed them
with scipy.

### Verdict

**Not clean.** Rev 2 answers R1-R9 in substance: the rules are per-cell and per-bin, the bootstrap
pilot is added, E1 is corrected, the smooth, ATT, weighted and 3-arm cells are added, F14 is
filed, and bands and precedence are covered. But the floor rule and several registered rows have
operating characteristics that defeat them. Noise alone would push F up or end in rule 6. Some
rows cannot reach a 0.95 pass probability at the stated R. Some checks have nothing to measure.
Items 1-5 must change before D3 runs. Items 6-9 must change before registration.

**E2.** Option (a) is statistically sound and stays adopted. Its D3 half needs the redesign in
item 5, and its registered cell needs the R and cost in item 4.

**F14 draft.** It is accurate against `uncl_att.txt` (item 11).

### Status of R1-R9

- R1: addressed in form (per-cell bins, bounding arm, no-solution branch, R stated). The bin
  rules' false-fail behaviour and rule 5's routing are not sound (items 1 and 2).
- R2: addressed. The pilot's qualifying rule is underpowered (item 6).
- R3: the text is addressed. The SuperLearner block cannot place F_SL (item 5).
- R4: addressed.
- R5: addressed. The smooth ATT cells do not reach below 100 (item 10).
- R6: addressed. F14 is accurate (item 11).
- R7: addressed.
- R8: 8.1, 8.3, 8.4 and 8.6 are addressed. The safety selection (8.2) contradicts its gate
  (item 3). Control 4 from 8.5 measures nothing, and control 5's power is not stated (item 9).
- R9: addressed.

### Items

1. **Major. D3 rules 1-2 have no family-wise operating characteristic, so noise can block the
   correct F.**
   - **The noise.** Each gated bin with at least 400 replicates must read a point coverage of at
     least 0.935. Exact probabilities that a bin at true coverage 0.95 reads below that:

     | bin size | P(point < 0.935) |
     | --- | --- |
     | 400 | 0.073 (the plan says 0.09) |
     | 600 | 0.042 |
     | 1000 | 0.015 |

     At a true coverage of 0.945, which is plausible just above F given mechanism 3, these figures
     are about three times larger.
   - **How many bins.** For F = 100, roughly 30-40 cell-estimand bins are gated: the ladder at
     lo 0.04-0.07 × {id, no id}, the ATT ladder, the smooth cells, the weighted cell and the 3-arm
     cell. The pass probability of the correct F under pure noise is therefore well under 0.5.
   - **The pooled bar adds to it.** Rule 1's pooled point ≥ 0.94 fails a true 0.945 with
     probability 0.15 at 2000 and 0.08 at 4000.
   - **The plan's claim fails.** "A false fail raises F by one step" does not hold. A false fail
     in a bin of a high-count cell, such as lo 0.07 or ATT hi 0.7, sits in a gated bin for every
     candidate. It blocks them all, and the run ends in rule 6 with no floor.
   - **Fix.** Make rule 2 a test for evidence of failure: a bin fails only if its 99% CP upper end
     is below 0.95, Bonferroni or Holm adjusted over the gated bins. Keep rule 1's pooled bar as
     the positive claim. Before the run, simulate from the expected bin sizes, read off the ladder
     and smooth count spreads, the probability that the true F passes when every bin sits at 0.95
     and at 0.945. Require at least 0.9 at 0.95 and state the figure in section 6.

2. **Major. Rule 5's routing depends on F, so it breaks rule 6.**
   - **The rule.** "At least 3F in every replicate" admits more cells as F grows.
   - **F = 200.** 3F = 600 exceeds the mix EY0 control count of about 535. The mix EY0 re-enters
     rule 2, and the unclustered mix30 EY0 proxy reads 0.929.
   - **F = 300.** 3F = 900 exceeds the ct_equal100 and iid_equal100 counts of about 820.
     ct_equal100 EY0 reads 0.941 and its ATT 0.937 (D2, R = 4000). At a bin of 2000 replicates,
     those fail point ≥ 0.935 with probability about 0.2-0.4.
   - **The effect.** The no-floor path's extensions are blocked by exactly the readings rule 5
     was written to exclude.
   - **Fix.** Fix the routed set before the run, independent of F: either a count such as
     κ ≥ 450 (3 × the largest regular candidate) or a named list of cell-estimands.

3. **Major. The safety block's selection contradicts its gate, and the gate ignores precedence.**
   - **Selection against gate.** A cell chosen by "p90 count under F" can have up to 10% of its
     replicates above F. The gate asks for a `sparse_arm_plugin` share of at least 0.99, so a
     cell selected by its own rule can fail. The text "at least 0.99 with probability about 1" is
     false.
   - **Precedence.** With `id`, mix6 EY1, EY0 and ATT are `withheld` under the F1 lead: D2 reads
     a supported share of 0.001. The clustered ATT is grid `experimental` (F4). Under section 4's
     precedence they never read `sparse_arm_plugin`.
   - **Fix.**
     - Select safety cells by D3's share with κ < F at or above 0.995, using the upper confidence
       end on D3's replicates.
     - Gate on "share not `supported`" (`sparse_arm_plugin` or a higher-precedence status) and
       report the split.
     - State in D3 that the mix6-with-id cell reads only the ATE (the others show no interval).

4. **Major. Registered rows at R = 1000 cannot reach a 0.95 pass probability, and the cost is
   understated.**
   - **The bar.** The 99% CP lower end ≥ 0.92 needs a point of at least 0.942 at R = 1000.
   - **Exact pass probabilities.**

     | R | true 0.95 | true 0.945 | true 0.94 |
     | --- | --- | --- | --- |
     | 1000 | 0.889 | 0.692 | 0.428 |
     | 1800 | 0.995 | 0.943 | 0.743 |
     | 2000 | 0.998 | 0.970 | 0.815 |

   - **Fix.**
     - Set the SuperLearner row (E2 (a)) and the bootstrap row to R ≥ 2000, or derive R from the
       Jeffreys rule now and put it in the budget.
     - The SuperLearner row then costs about 2000 × 150 s ≈ 83 CPU-hours, not 42. The
       cross-fitted bootstrap row costs about 32, not 16.
     - Restate the total, which comes to about 130 CPU-hours with both optional blocks.

5. **Major. The D3 SuperLearner block cannot place F_SL as its rule says.**
   - **Precision at R = 300.**
     - The SE ratio's 99% half-width is about ±0.10, so "interval reaches 0.96" passes a true
       ratio near 0.86.
     - A cell at the C=1 mix30 truth of about 0.927 passes "point ≥ 0.935" with probability
       0.31.
     - A calibrated cell fails that test with probability 0.12.
   - **Candidates.** The candidates are three cell medians (about 40, 57 and 109). They are
     quoted on `C=1` counts, although SuperLearner-fitted counts differ, and "above 109" has no
     cell to test.
   - **E2 (a) is sound; this allocation is not.** Spend the same ~900 fits after F_C1 is known:
     - one SuperLearner cell whose SuperLearner-fitted median count is about 1.0-1.2 × F_C1, at
       R = 600. It is a failure detector: raise F one step if its 99% CP upper end is below 0.95
       or its SE-ratio upper end is below 0.96. Its power: it detects a true 0.92 with
       probability 0.64 and a true 0.90 with probability 0.98, and it falsely flags a true 0.95
       with probability 0.003. State these.
     - mix6, no `id`, at R = 300, report-only: does the failure exist under the defaults?
     - Name the count read (the SuperLearner-fitted bounded `g_n`).

6. **Moderate. The bootstrap pilot's qualifying rule rejects a calibrated bootstrap.**
   - **Coverage gate.** A point ≥ 0.94 at R = 400 passes a true 0.95 with probability 0.85 per
     reading, and 0.23 across the 9 readings (3 cells × 3 estimands).
   - **SE-ratio gate.** "SE-ratio interval contains 1" disqualifies a conservative variant. The
     cross-fitted bootstrap reads 1.17-1.33 elsewhere.
   - **The mix6-with-id cell.** Its EY1 and ATT are `withheld` (lead), and its ATT is F4, so it
     measures the ATE only.
   - **Fix.**
     - Qualify per estimand on the readings pooled over cells: CP lower end ≥ 0.92 and point
       ≥ 0.935 on 1200 replicates.
     - Make the SE-ratio gate one-sided (lower end ≥ 0.96), and report width.
     - Replace mix6-with-id by k = 30 lo 0.02, no `id`.
     - State the pass probability at 0.95.

7. **Moderate. The calibration block's criteria and estimand lists.**
   - **The SE-ratio criterion is unstated.** The plan says only "true ratio within about
     [0.96, 1.04]". D2's ct_equal100 reads 1.036-1.054, with lower ends 1.005-1.021, so a
     two-sided criterion fails a calibrated, conservative cell. State a one-sided criterion, or
     the project's `se_ratio_band`, and its pass probability.
   - **ATT on the k = 30 cells.** "ATE, EY1, EY0, ATT" on every calibration cell gives the ATT
     nothing to measure there: at hi 0.9 the control count is 57-75, under F.
   - **EY0.** It is routed out in D3 but gated here. The unclustered mix30 EY0, at about 0.929,
     would fail at R = 4000 with probability about 0.6.
   - **Fix.**
     - List per cell only the estimands whose κ p10 is at least 1.5F.
     - Gate EY0 only where D3 reads it passing. Otherwise make it report-only with the F6/F3
       pointer.
   - **The ATT-controls block.** Its "coverage over supported replicates" is empty for F above
     about 75. Specify no `id` for k = 30 hi 0.9, or the row is F4 `experimental`.

8. **Moderate. The boundary block and the R raise need a fallback.**
   - **The gap.** Rule 1 admits a boundary cell at point 0.935. A registered boundary row with
     2000 supported replicates passes the CP bar with probability 0.82 at a true 0.94.
   - **Why raising R may not close it.** A Jeffreys predictive built from D3 bins of 400-1000
     replicates carries an SD of about 0.007-0.01. The predictive pass can therefore stay below
     0.95 at any R.
   - **Fix.** Pre-declare the fallback: cap R (for example 8000). If the cap does not reach 0.95,
     move to the next cell up in count, or raise F one step. Budget the expected R.

9. **Moderate. Two mutation controls.**
   - **Control 4 (count on unbounded `g_n`) measures nothing.**
     - At lo 0.01 (median 38.6) and smooth (0.01, 2) (48.4), the bounded and unbounded counts
       are both under every candidate F, so the label shares are identical.
     - The unbounded count is the lower one, so this mutation is stricter and cannot show a
       coverage failure.
     - Keep fast-suite test 5. In the study, either drop control 4 with that reason, or use a
       cell where the bounded count straddles F while truncation binds (for example smooth
       (0.01, 5): count 106, bound share 0.01) and state what it can show.
   - **Control 5 and the weighted cell are unspecified.** "Chosen so the weighted count is near
     100" is not a law. My arithmetic for w ∝ 1/g at lo 0.03 gives a w/g count of about 43.
     - Fix the weight law and compute both counts by Monte Carlo before the run.
     - State control 5's power.
     - Confirm that the weighted fit (T06 covers `binary_biased_sample`) and the 3-arm fit (T08)
       read `supported` at those laws. Otherwise their label checks have nothing to measure.

10. **Minor.**
    - **Smooth ATT cells.** The mirrored (0.02, 3) and (0.03, 3) cells give control counts of
      about 120 and 180, so they cannot span 60-100. Add a mirror of (0.01, 2) or (0.02, 2).
    - **The scale block.** It should state its cluster structure.
    - **Probability wording.** Section 6's "400 at 0.95 → 0.09" is 0.073 exactly.

11. **Minor. The F14 draft is accurate against `uncl_att.txt`.**
    - **What matches.** All four rows match: coverage, CP ends, SE ratio and interval, bias, 2000
      of 2000 `supported`, `T02.binary`. The true-`g` counts match: treated 42.2, control 21.7
      (18.5, 25.4). The ATT's D2 contrast 0.742 matches. The id is unused on every branch.
    - **Nits.**
      - "8.2 CPU-minutes" is not in the output.
      - The read step prints the commit only when `CLEVERLY_COMMIT` is set.
      - The script hard-codes the D2 path under `/home/user/cleverly-beta-plans`. Say both in
        the repro line.

## Re-review remediation

2026-12-09, plan rev 3 (`plan.md`). Two new probes: `probes/lab_w3.py` (cleverly-tmle `f0ae0abd`,
same branch, 7 CPU-seconds, `probes/out/lab_w3.txt`) and `probes/oc_floor.py` (no fits; 1000
simulated D3 runs per scenario on pre-run count spreads, `probes/out/oc_floor.txt`). Each item maps
to its change.

| item | change in rev 3 |
| --- | --- |
| 1 rules 1-2 have no family-wise characteristic | Section 6, rule 1: every bin with at least 200 replicates gives an exact binomial coverage p-value against 0.95 and an SE-ratio p-value against 0.96; Holm at family-wise 0.01 over all of them; a candidate fails only on a Holm rejection. Rule 2 keeps the positive claim, per group (contrasts, arm means, ATT) on the pooled boundary bins: CP99 lower end ≥ 0.92 and point ≥ 0.935 when at least 400 pool, otherwise the group is unresolved and an unresolved selected candidate returns to review. Simulated pass of the true F (`oc_floor.txt` part B): 0.995-0.999 at F = 60-150 when every bin sits at 0.95 (the review asked for ≥ 0.9), 0.89-0.91 at 0.945 and SE ratio 0.98. A ramp to 0.95 between counts 85 and 110 selects 100 with probability 0.95. Single-bin detection under Holm is stated (a bin of 1000 at 0.92: 0.65). The 0.94 pooled point became 0.935, the point the boundary fallback can certify. |
| 2 rule 5's routing depends on F | The routed set is fixed before the run, independent of F: p1 of κ ≥ 450 by the pre-run Monte Carlo. It is named in section 6 (40 of 120 cell-estimands, plus the controls on every estimand) and printed in `oc_floor.txt` part A; rule 6 reads the same set. |
| 3 safety selection against gate; precedence | Safety cells are those whose D3 CP99 lower end of the share with κ < F is ≥ 0.993 (at least 1996 of 2000). The gate is the share not `supported` (any higher-precedence status counts) ≥ 0.99, with the split reported; it passes a true 0.993 with 0.953. The review's "upper end ≥ 0.995" would not guarantee the gate; the lower end does. With id, mix6 reads only the ATE in D3 and in the registered study; the clustered ATT is F4. |
| 4 R = 1000 rows; cost | Every registered coverage row runs at R ≥ 2000 (calibration and boundary 4000). The bootstrap row is 2000 (about 32 CPU-hours cross-fitted, 6 in-sample); the SuperLearner row is 2000 (about 83). Registered total: about 20 core (with the boundary fallback), about 135 with both optional blocks. |
| 5 SuperLearner block cannot place F_SL | Section 6, item 2 is a detector after F_C1: a count pre-pilot (40 SuperLearner fits, 1.7 CPU-hours) reads SuperLearner-fitted counts; one no-id cell with median count about 1.0-1.2 × F_C1 at R = 600 raises F one step if the CP99 upper end is < 0.95 or the SE-ratio upper end is < 0.96 (power stated: flags 0.95 with 0.003, 0.92 with 0.64, 0.90 with 0.98); mix6 no id at R = 300 is report-only. About 39 CPU-hours. E2 (a) restated. |
| 6 pilot rejects a calibrated bootstrap | R = 600 a cell on k = 30 lo 0.02 with and without id and mix6 without id (mix6 with id dropped). Per estimand, pooled: ATE and EY1 on 1800, ATT on 1200 (no-id cells); CP99 lower ≥ 0.92 and point ≥ 0.935. The SE-ratio check is a one-sided failure test (upper end < 0.96 disqualifies), so a conservative variant passes; width is reported. Joint pass at 0.95 is 0.94. The review's "lower end ≥ 0.96" would pass a true 1.0 with only 0.23-0.38, so rev 3 uses the failure test. About 17 CPU-hours. |
| 7 calibration criteria and estimand lists | SE-ratio criterion: 99% bootstrap lower end ≥ 0.92, one-sided, width reported; passes a true 1.0 with 1.000 and 0.98 with 0.994 at R = 4000. Estimands per cell only where κ p10 ≥ 1.5F; no ATT on the k = 30 hi 0.9 cells. EY0 is gated only where D3 reads it passing, otherwise report-only with the F6/F3 pointer. ATT controls: k = 30 hi 0.9 lo 0.02 no id; the ATT's not-supported share is read, coverage only if the supported share is ≥ 0.5. |
| 8 boundary fallback | R up to a cap of 8000 (passes a true 0.935 with 0.995); if the Jeffreys predictive is still < 0.95, the next cell up in count, then F one step. Up to about 2.5 CPU-hours budgeted. |
| 9 mutation controls 4 and 5 | Control 4 (unbounded `g_n`) dropped with the reason: the unbounded count is always lower (5-6.5% on the smooth truncation cells), so the mutation is stricter and cannot show a coverage failure; fast-suite test 5 stays. The weighted law is pinned (mix30 lo 0.05, no id, w = exp(0.5 z) × 1.5 in low clusters, mean 1; w/g count 90.5, 1/g count 139.4). Control 5 (now 4) at F = 100 reads about 1760 replicates, fails the bar with 0.86 at a true 0.93 and 0.996 at 0.92; the law is re-tuned if F_C1 differs. `lab_w3.txt`: with `cross_fit=False` the weighted cell reads `supported` T06 (no ATT) and the 3-arm cell `supported` T08; with the default cross-fitted fit both read `experimental`, so D3 and the registered study fit them in-sample. |
| 10 minors | Smooth ATT mirrors (0.01, 3) and (0.02, 2) added (control counts 63 and 87); D3 is 35 cells, 11.1 CPU-hours. Scale block: 400 clusters of 20 with 120 high, lo ≥ 0.0065 above the bound 0.0062 (count from about 74; count 100 at lo ≈ 0.0088). 0.09 corrected to 0.073. The ATE's bounding arm is the control arm in the mirrors, as section 6 now says. |
| 11 F14 nits | `X151-F14-draft.md` and plan section 1: the 8 CPU-minutes are marked as timed by the session; the repro line says the read step prints the commit only when `CLEVERLY_COMMIT` is set and names the hard-coded D2 path. |

D3 now costs about 28 CPU-hours without the SuperLearner block and about 67 with it.

## Confirmation

Reviewer: adversarial plan reviewer (Opus), 2026-12-09, on plan rev 3 sections 6-7, the re-review
remediation table, `probes/oc_floor.py`, `probes/lab_w3.py` and their outputs. I ran no fits. The
probabilities quoted below come from `oc_floor.txt` part C, unless stated.

### Verdict

**Not clean.** Items 1, 2, 3, 5, 6, 7, 10 and 11 of the re-review are fixed soundly. Items 4, 8 and
9 are fixed in form, but they carry the flaws listed below. Rev 3 adds one new flaw (item 2 below).
Item 4 below must change before D3 runs. Items 1-3 must change before registration. Items 5-6 are
minor.

**What is confirmed.**

- **Holm/Bonferroni rule.** The rule is sound. A candidate fails only on evidence that a bin is
  below 0.95. The simulated pass of the true F, with every bin at 0.95, is 0.995-0.999 at
  F = 60-150. At 0.945 it is about 0.9. Detection follows from the per-cell bins: under the
  0.93-below-120 ramp, F = 100 is selected with probability only 0.002. The weak power on a single
  small bin is stated honestly, and the registered rows at R = 4000 cover that gap.
- **Routed set.** It is fixed before the run, and it does not depend on F. The list matches
  `oc_floor.txt` part A: 40 cell-estimands.
- **Safety cells.** Selection on the CP99 lower end ≥ 0.993, with a gate on the share that is not
  `supported`, is consistent. The gate passes with probability 0.953 at the worst admitted
  share.
- **R ≥ 2000.** The per-row figures are correct, and the Jeffreys raise remains.
- **SuperLearner detector.** The design and its stated power match part C.
- **Bootstrap pilot.** The criteria and the pass probabilities hold (joint pass 0.94).
- **Calibration SE criterion.** One-sided, as the re-review asked.
- **Control 4 drop.** The old control 4, the count on unbounded `g_n`, is dropped with a correct
  reason.
- **Weighted and 3-arm cells.** In-sample fits give a `supported` label to measure (`lab_w3.txt`).
- **Costs.** I re-derived D3 at 11.1 + 17 + 39 CPU-hours and the registered study at
  20 + 32 + 83 CPU-hours. Both are correct.

### Items

1. **Moderate. The boundary fallback confuses R with the number of supported replicates.**
   - **The confusion.** Boundary rows read coverage over the supported replicates, at a share of
     0.5-0.95. The boundary cell is the one nearest F, so its share is about 0.5.
   - **What that gives.**

     | R | supported n | true 0.94 | true 0.935 |
     | --- | --- | --- | --- |
     | 4000 | about 2000 | 0.815 | 0.487 |
     | 8000 (cap) | about 4000 | — | 0.855 |

     The plan claims 0.995 at the cap. The fallback will therefore usually fire.
   - **Fix.**
     - State the cap in supported replicates, and recompute the power.
     - Budget the likely outcome, which is the next cell up or F raised.

2. **Moderate, new in rev 3. The calibration selection "κ p10 ≥ 1.5F" cannot be met at the
   likely F.**
   - **The p10 values in part A.**

     | family | largest p10 | consequence |
     | --- | --- | --- |
     | k = 30 ladder | 177.5 (lo 0.07) | one lo at F = 100, none at F ≥ 120 |
     | smooth | 164.7 | none at F ≥ 120 |
     | ATT ladder | 190.7 | none at F = 150 |
     | weighted | 79.7 | no coverage at any F |
     | 3-arm | 72.0 | no coverage at any F |

   - **The weighted cell.** At F = 100 its share below F is about 0.88. It is therefore neither
     a safety cell nor a calibration cell, and R8.1's claim above the floor rests on no reading.
   - **Fix.** Before declaring, use Monte Carlo to add higher rungs: k = 30 lo of about
     0.09-0.12, a smooth cell with p10 ≥ 1.5F, and an ATT cell. Also add a weighted law and a
     3-arm law above 1.5F, or give their boundary bins a reading.

3. **Moderate. Control 4 (sampling weights ignored) is tuned not to show its failure.**
   - **The tuning.** The law puts the w/g median at 0.9F. There the plan itself expects coverage
     of 0.93-0.94.
   - **The power.** At about 1760 replicates and a true 0.94, the control fails the bar with
     probability about 0.2.
   - **Fix.** Re-tune the law so that the replicates the mutation labels `supported` have a w/g
     count of about 0.55-0.6F, where the `C=1` coverage is about 0.90. The weight contrast must
     rise from about 1.54 to about 1.75. State the power. Otherwise, state that only fast-suite
     test 4 witnesses the weighting.

4. **Moderate, before D3. The rule 1 SE-ratio p-value assumes the SE ratio has
   sd = 0.75/√n.**
   - **The sensitivity.** At the Holm threshold, z is about 3.6 (m = 72). If the true sd is 1.3
     times the assumed one, which heavy tails at sparse arms make plausible, each SE test rejects
     with probability about 0.003. Across about 36 SE tests, a calibrated F then fails with
     probability about 0.09.
   - **Fix.** Take the decision p-value from the per-bin bootstrap that D3 already computes, or
     check the constant against D2's stored replicates before the run.

5. **Minor. Rule 2 says a group is unresolved "only at F = 200".**
   - **F = 300.** No group has any replicate there (part B: 0 tests, an empty pool).
     `oc_floor.py` counts it as a pass, because it does not implement the unresolved branch, so
     the 200 and 300 shares in the ramp tables are outcomes that go to review.
   - **Rule 6.** On the same replicates it is vacuous for the contrasts and the arm means: 377
     replicates at F = 200 and none at 300. Say that rule 6 in practice means a return to review
     with new cells.

6. **Minor. The SuperLearner detector needs two statements.**
   - Say whether it reads all replicates or only the supported ones. At a median of 1.1F, about
     10-15% fall below F.
   - Give the family false-flag rate over its four tests, about 0.01.

## Confirmation remediation

2026-12-09, plan rev 4 (`plan.md`). New probes, all without fits: `probes/oc_floor2.py` (about
4 minutes, 1000 simulated D3 runs per scenario, `probes/out/oc_floor2.txt`), `probes/se_sd_check.py`
(reads the per-replicate CSV of `uncl_att.py`, `probes/out/se_sd_check.txt`) and `probes/b2_holm.py`
(exact, `probes/out/b2_holm.txt`). Each item maps to its change.

| item | change in rev 4 |
| --- | --- |
| 1 boundary fallback sized by R | Section 7: boundary rows are the smallest-median cell per family whose D3 supported share is at least 0.5, and each is declared at 8000 supported replicates (R = 8000 / share, steps of 400; at F = 100, R = 8800, 8800, 8400 and 15,200). Pass on supported n (part C1): 8000 gives 1.000 at 0.94 and 0.995 at 0.935; 4000 gives 0.9915 and 0.855; 2000 gives 0.815 and 0.487. The Jeffreys predictive from a D3 boundary bin of 1000-1800 reaches 0.95 at 4000 supported only with 0.235-0.332 at a true 0.94, so rev 3's figures are withdrawn. The fallback (predictive at the cap below 0.95: next cell up, then F one step) fires with 0.015-0.111 at a true 0.95, 0.118-0.308 at 0.945, 0.397-0.572 at 0.94 and 0.730-0.796 at 0.935. Boundary rows are excluded from the family-wise Jeffreys raise. Cost +3.2 to +4.1 CPU-hours over R = 4000 (4.0 at F = 100); a full fallback adds 5.1-5.3. |
| 2 calibration rule has no readings | D3 adds k = 30 lo 0.10 and 0.12 × {id, no id}, the ATT ladder hi 0.6 no id, smooth (0.04, 4), a weighted cell at lo 0.16 (same weight law) and a 3-arm cell at lo 0.12: 43 cells, about 13.6 CPU-hours (part A). Part A2: at every candidate from 60 to 150, each group (contrast, arm mean, ATT) and the weighted and 3-arm families have a cell with κ p10 ≥ 1.5F; none has at 200 or 300. The routed set is 51 of 150 cell-estimands. The registered calibration block names the cells by rule and adds the high weighted and 3-arm cells at R = 4000 (+1.3 CPU-hours). D3 is about 31 CPU-hours without the SuperLearner block and about 70 with it. |
| 3 control 4 tuned not to fail | A dedicated control 4 cell: mix30 lo 0.05, w = exp(0.7 z) × 3.0 in low clusters, mean 1, in-sample, R = 2000 (+0.3 CPU-hours). At F = 100: w/g median 58.7 (0.59F), 1/g p10 131.5, so all 2000 replicates are mutation-`supported` with w/g < F (part A4). Expected coverage about 0.90 (ladder lo 0.02, count 57, D2 EY1 0.896-0.910). Power (part C2): fails with 1.000 at ≤ 0.91, 0.995 at 0.92, 0.82 at 0.93. The needed count ratio is 2.36, not 1.75 (1.72 leaves w/g at 0.81F). If the read coverage is ≥ 0.93 the control is reported as not shown and fast-suite test 4 is the only witness. Re-tuned by Monte Carlo if F_C1 is not 100. |
| 4 fixed-spread SE-ratio test | Rule 1's SE-ratio p-value is Φ((r̂ − 0.96)/ŝ) with ŝ the per-bin bootstrap sd of r̂ (2000 resamples); a percentile p-value cannot resolve the Holm threshold 0.01/238. False fail of the whole rule at a calibrated floor, F = 60-150 (part B3): fixed spread 0.005-0.007 (normal), 0.006-0.022 (t(7.5)), 0.088-0.320 (t(5)); bootstrap SE 0.005-0.007, 0.004-0.007, 0.003-0.011. The probe's influence-function SE matches a real bootstrap within 0.984-1.000 on average (part C4). On the real unclustered mix6 replicates the bootstrap sd·√n is 0.68 for the ATE, EY0 and EY1 and 0.56 for the ATT, about 0.75·r̂, so the rev 3 constant held there. Pass at 0.95 is 0.995-0.999 for F = 60-200; selection tables recomputed; single-bin detection restated at m = 106 and 238. |
| 5 F = 300 | Rule 2 states that F = 300 pools about 80 ATT replicates, so it measures nothing for the ATT and is unresolved with certainty (part B: 0.95-0.999); rev 3's pass at 300 is withdrawn. Rule 6 states that in practice it is a return to review with new cells: no D3 cell has κ p10 ≥ 300, so a passing 200 would also have no registered calibration cell. |
| 6 SuperLearner detector | It reads only the replicates whose SuperLearner-fitted count is at least F_C1: 83-94% of 600 at a median of 1.1F, n about 500-570 (part C3). Power at n = 510 and 580 is stated. Family false flag over its four tests at a true 0.95 and 1.00: 0.007-0.009 by the union bound; the bootstrap-SE SE-ratio test's own false flag stays at or below 0.0003 with t(5) estimates. |

Costs: D3 about 31 CPU-hours (about 70 with the SuperLearner block). Registered study about
24 CPU-hours core after a typical raise, about 29 with the boundary fallback, about 144 with the
bootstrap and SuperLearner blocks.

## Confirmation 2

Reviewer: adversarial plan reviewer (Opus), 2026-12-09, on plan rev 4 sections 6-7, the
confirmation remediation table, `probes/oc_floor2.py`, `probes/se_sd_check.py`,
`probes/b2_holm.py` and their outputs. I ran no fits. I read the probe code for parts B, C1 and C2,
and I re-derived the costs.

### Verdict

**Clean.** Confirmation items 1-6 are resolved soundly. Rev 4 adds no flaw that would stop D3 or
the registered study from showing what they claim. The minors below can be fixed in the
declaration.

### Items 1-6

1. **Boundary rows are sized in supported replicates.** Resolved. Part C1's pass curve and its
   Jeffreys predictive match the plan's figures. The R values (8800, 8800, 8400, 15,200 at
   F = 100) match part A3, and the 41,200 fits give +4.0 CPU-hours over R = 4000.
2. **The calibration rule now has readings.** Resolved. Part A2 shows that every group, and the
   weighted and 3-arm families, has a cell with κ p10 ≥ 1.5F at each candidate from 60 to 150, and
   that no cell qualifies at 200 or 300. The cells named in the section 7 table match A2.
3. **Control 4.** Resolved. With σ 0.7 and factor 3.0, the w/g median is 0.59F and the 1/g p10 is
   131.5, so all 2000 replicates are read. The power in C2 is correct. The "not shown" branch
   reports a pass honestly, without claiming a witness.
4. **The SE-ratio test uses a bootstrap SE.** Resolved. B3 shows the false-fail rate stays at its
   nominal level under t(5) tails. C4 validates the influence-function stand-in, and
   `se_sd_check.txt` shows that the rev 3 constant was close on real replicates. Using a normal
   reference instead of a percentile p-value is correctly justified by the 4 × 10⁻⁵ threshold.
5. **F = 300, and rule 6.** Resolved. The unresolved branch is implemented (part B: F = 300 is
   unresolved with probability 0.95-0.999). Rule 6 is stated as a return to review.
6. **The SuperLearner detector.** Resolved. It reads only the supported replicates, about 500-570
   of them, and its power and its family false-flag rate (0.007-0.009) are stated.

**Costs.** I confirm them. D3 is 13.6 + 17 ≈ 31 CPU-hours, or 70 with the SuperLearner block. The
registered study is 13.8 + 4.0 + 1.3 + 0.3 ≈ 20 CPU-hours, about 24 after a typical raise, about
29 with the fallback, and about 144 with both optional blocks.

### Minors (fix in the declaration)

- **m1. The boundary rows' family-wise pass is not stated.** Each of the four rows is held to a
  predictive pass of at least 0.95, and the rows are excluded from the family-wise raise. Four rows
  that each sit just at 0.95 give a joint pass of about 0.81. Either state the joint pass including
  these rows, or hold each row to about 0.987.
- **m2. The fallback budget overstates the cost of a move.** The "+5.1-5.3 CPU-hours" counts every
  fit of the moved rows. A move is decided from D3 before registration, so a moved row replaces
  its original row rather than adding to it. At F = 100 the net change is negative: 33,600 fits
  against 41,200. The figure is a conservative upper bound. Word it as one.
- **m3. The cell and estimand counts disagree.** The plan gives 43 cells. `oc_floor2.txt` gives 41,
  because it excludes the two controls. As a result the "51 of 150" routed cell-estimands leaves
  out the controls, which the plan routes on every estimand. State the counts on one basis.
- **m4. The lo 0.05 weighted and 3-arm rows read nothing at F ≤ 100.** At those floors they qualify
  neither as safety cells nor as calibration cells, and they cost about 0.6 CPU-hours. Declare
  them only at a floor where a selection rule admits them, or mark them report-only.
- **m5. A move changes the count range of the boundary claim.** A moved boundary row reads a cell
  with a median of up to about 1.35F. The label claim should state the count range that the
  boundary rows actually read.

## Review of rev 5

Reviewer: independent statistical-design reviewer (Opus), 2026-12-09, on plan rev 5 (commit
2d02eadc) section 6b, the rev 5 block of section 7, and cards E3 and E4. I ran no study-size
fits. I re-derived the theory, re-read `probes/r5_common.py`, `probes/r5_oc.py` and
`out/r5_oc.txt`, read the library's `fluctuation/submodel.py` and `_score.py` at a8e33bfe, and ran
small offline simulations on the D3 units and on simulated true-g cells (cluster counts, weighted
counts, ATE share-weighted counts, Holm detection limits, Clopper-Pearson bars).

### Verdict

**Revise before E3 and E4 go to Eric (rev 5.1).** No blocker: the 1/vs leverage correction is
sound in order, the three-stage selection (D3 develops, the fresh run selects, the registered study
validates) is acceptable, and the E4 change is statistically justified with conditions. But the
clustered half of the design is computed on the wrong count, the in-sample fallback is broader than
the card admits, and the E3 card overstates what is derived and leaves out two consequences Eric
needs to weigh.

### Theory

The core derivation is correct for an unweighted single arm with constant residual variance:
Σℓ² = 1/vs, the HC0 bias is −1/vs, HC2 removes it to first order (factor 1 + 1/vs), HC3 gives
about 1 + 2/vs, and the cluster version gives bias −Σ_g ℓ_g² = −1/vs_cl. Composition with F1 V3 is
not a double count at first order: F1's plan (E2) says V3's centring mass does not capture
targeting-direction leverage. Three qualifications belong in the text.

- The exact count is σ²-weighted; vs on h alone is the constant-σ special case.
- The constant 2 is the HC3 convention, not derived. What is derived is the order 1/vs; the size
  2 + b is selected (held-out b ranged from −0.44 to 1.23 on D3, and the plug-in selects b = 2).
- t(vs − 1) is the Satterthwaite df only for Gaussian residuals. For Bernoulli outcomes the df is
  2vs/(κ − 1), with κ − 1 = (1 − 4σ²)/σ²: zero at p = 0.5, 0.76 at p = 0.3, 2.25 at p = 0.2. D3's
  outcome means are 0.42-0.56, so the derived df is several times vs and the t reference acts as an
  allowance, not as a derived quantity.

### Findings

1. **major — The clustered cells are designed on the row count, but rev 5 declares the cluster
   count.** On simulated true-g cells (K = 100 clusters of 20), vs_cl is far below row vs: L-law
   EY0 row vs ~92-95 → vs_cl ~32 (p10 ~29); EY1 lo 0.02 28.5 → 20.3; EY1 lo 0.05 73 → 38; ATT lo
   0.02 60 → 21; ATT30 hi 0.7/0.8/0.85 row vs 180/120/89 → vs_cl 27/25/24. Consequences:
   (a) the routed set (`d3/routed.json`, Kish κ p1 ≥ 450) is stale under rev 5's count; every L-cell
   EY0 is routed although vs_cl ~32 puts it in the correction's regime; (b) the L0.1_id EY0
   diagnosis "arm not sparse; F1/F6" contradicts rev 5's own count, and D3 agrees with vs_cl (hc3t
   b = 0 on row vs reads L-id EY0 at 0.934-0.945 against 0.942-0.953 without id; L0.1_id 0.934 vs
   0.9495); (c) `r5_oc.py` computes pass and selection probabilities for id cells on row vs, so the
   operating characteristics of the clustered half are not on the declared count. Fix: re-derive the
   routed set on vs and vs_cl, gate L-id EY0 (or route it with the corrected reason), and recompute
   the OC with simulated vs_cl, which is cheap offline on true g.
2. **major — The in-sample fallback is overbroad and the ladder cannot resolve it.** "If none
   passes, every in-sample IPW point fit takes sparse_arm_plugin at every count" labels every
   in-sample fit, including high-count ones, on the strength of a ladder that tops out near vs ~136
   in the in-sample cells, so the 16F = 240 rung is barely or not resolvable. 82 study files use
   cross_fit=False. Add in-sample cells that span ≥ 16F and make the fallback count-bounded (label
   below the highest passing rung, not at every count). State the consequence on the E3 card.
3. **major — The E3 card is not accurate or neutral enough.** (a) "Derived, not fitted" overstates:
   the order is derived, the size is selected (see Theory). (b) "Only the correction passes held-out
   halves": three equivalent 1/vs forms pass; say "only the 1/vs family". (c) The width "9-13% at
   vs 25" covers b 0-2 only; at b = 4 it is about 17% (√(1 + 6/25) · t₂₄/z ≈ 1.114 × 1.053).
   (d) It omits the in-sample consequence (finding 2), that clustered fits are labelled more often
   under vs_cl (finding 1), and the regeneration cost (finding 5). The option 2 and 3 numbers check
   out against the 6b.1 table.
4. **major — E4 is justified only with conditions not yet written into the rules.** See the E4
   decision below. In short: rule 2' must keep the 99% Clopper-Pearson lower end ≥ 0.92 per band;
   rules 4' and 5 must file every gated cell-estimand under that bar, not only the four named
   families; rule 1' lowers the SE-ratio null 0.96 → 0.94 and must say so on the E4 card; and
   option 2's failure depends on the rule 3' width cap, new in rev 5, which the card should name.
5. **major — Regeneration cost is unmeasured before E3.** About 140 of 243 study directories hold
   affected fits; manifests have spotty cost metadata, and since vs is not stored the affected
   studies need refits, not recomputation. Estimate it (even within a factor of two) before E3.
6. **minor — The ATE count text is wrong.** The library fits one ε per arm, so the derived ATE
   factor is 1 + 2(s/vs₁ + (1 − s)/vs₀), with s the arm's share of the IC variance. "With one per
   arm the per-arm minimum is the derived count" is false; the minimum is a conservative bound.
   Empirically small (share-weighted count 3-30% larger, median ×1.08; pooled ATE coverage 0.9503
   with min against 0.9485 share-weighted at F = 15, b = 2). The multiplier also scales the plug-in
   term (conservative). RR, OR and multi-arm follow the share-weighted sum; say which you use.
7. **minor — Weighted fits use a conservative count.** With w as observation weights the derived
   relative bias is −2Σw³h⁴/(Σwh² · Σw²h²) + Σw²h⁴/(Σwh²)²; vs on w/g understates the derived count
   by a median ×1.23 (σ 0.5, factor 2), ×1.37 (σ 0.7, factor 3; 18.2 against 24.9), ×1.49 (σ 1).
   The df on w/g is the correct Satterthwaite. Either compute the bias term directly from
   (w, h, σ̂²) or state that the weighted count is conservative.
8. **minor — Test 6b.7 "allowance ignored" is invisible if b = 0 is selected.** The witness must use
   an explicit nonzero allowance.
9. **minor — Missing tests:** an asymmetric-arm ATE/contrast count, the bands' √multiplier scaling
   (R7), multi-valued arms, RR/OR, the linearized replicate route being corrected, and an estimator
   without g_n giving its reason.
10. **minor — Registered mutation (5), weights ignored, needs a re-tune and a power figure.**
    Control 4's law was tuned for a Kish floor at F = 100. Under rev 5 (F ≈ 15 on vs) both counts
    exceed F (w/g ~18, 1/g ~73), so only the correction size differs, and "fails with probability
    ~1" is no longer shown. Mutation (2), HC2 at ~0.93, may pass the bar at 8000; the plan reports
    that honestly.
11. **minor — The grid effectively pins F = 15.** F = 10 fails the plug-in in every replicate, and
    F = 20/25 fail rule 3' (ct_equal100 ATT share 0.993 at 15, 0.986 at 20). Rule 3' alone fails
    ~4% at F = 15 (mean fail count 14, limit 20). Say that the grid is a check of F = 15, not a
    search. Calibrated F = 10 false-fails 11.6%, mostly through the rule 2' point ≥ 0.94 clause at
    small bands; consider dropping the point clause in favour of the CP bar.
12. **minor — The SE-ratio definition is ambiguous.** "Corrected half-width / reference quantile"
    can mean dividing by z or by t(vs − 1); at vs 15-30 the two differ by 2-5%, enough to move a
    0.94 null. Fix one.
13. **minor — Selection after viewing D3.** The grid and form were chosen after viewing D3; the fresh
    run selects and the registered study validates, which is acceptable. Under the D3 − 0.005
    scenario review probability is 0.059 and b sits near the top of the grid; state that a top-of-
    grid selection returns to review rather than extending the grid.

### E4 decision

**Yes, confirmed, conditionally.** Lowering the per-cell null from 0.95 to 0.935 is statistically
justified, not gaming: 0.935 is the coverage that the registered 99% Clopper-Pearson bar (≥ 0.92)
supports at R = 4000 (pass 0.855; at R = 2000 the passes are 0.998 at 0.95, 0.815 at 0.94 and
0.487 at 0.935, so R must stay at 4000), and holding every cell at 0.95 would force the multiplier
to inflate every interval to cover families whose shortfall has a distinct mechanism (F1/F6). The
cost is detection: under Holm over 300-600 tests, τ = 0.935 flags only bands below ~0.912
(n = 2000), ~0.89 (n = 500), ~0.876 (n = 300), against ~0.930/0.910/0.898 at τ = 0.95, so cells at
0.91-0.93 can pass rule 1'. The conditions make that cost visible rather than silent:

1. rule 2' keeps rev 4.1's positive clause, 99% CP lower end ≥ 0.92 per band;
2. rules 4' and 5 file every gated cell-estimand whose 99% CP lower end is below 0.92 at the
   selected point, at blocker severity while the cell stays supported, not only routed readings and
   the four named families;
3. the E4 card discloses that rule 1' also moves the SE-ratio null from 0.96 to 0.94 (consistent
   with coverage ~0.9345, but a separate change);
4. residual families move to "reported, not gated" in the registered study only with a filed
   blocker-severity finding or a label on the affected cells.

### Costs

I confirm the order of the plan's figures: the fresh run is about 8 CPU-hours at C = 1 plus about
51 for the SuperLearner block (~59); the registered study is about 25 core, about 113 with the
SuperLearner row and the fallback. Regeneration is not costed (finding 5) and is likely the largest
item.

## Review of rev 5 remediation

2026-12-09, plan rev 5.1 (`plan.md`). New probes, all without fits: `probes/r51_cl.py` (regenerates
D3's clustered units from their stored seeds and reads vs_cl on the true g; `probes/out/r51_cl.txt`,
`probes/out/r51_cl_ratio.csv.gz`), `probes/r51_alt.py` (clustered compositions on D3;
`probes/out/r51_alt.txt`), `probes/r51_oc.py` (operating characteristics on the declared counts;
`probes/out/r51_oc.txt`, `probes/out/r51_oc_tau95.txt`), `probes/r51_c4.py` (control 4;
`probes/out/r51_c4.txt`) and `probes/r51_regen.py` (regeneration cost from committed run logs at
cleverly-tmle `a8e33bfe`; `probes/out/r51_regen.txt`). Each finding and each E4 condition maps to
its change.

| item | change in rev 5.1 |
| --- | --- |
| 1 clustered cells on the row count | 6b.3 rewritten. Two counts: the factor reads c_fac (vs_cl for a clustered fit, vs otherwise); the df and the label read c_lab (row vs, the arm minimum for an ATE). vs_cl on the true g for every D3 clustered cell is tabled (`r51_cl`). The alternatives were read on D3 (`r51_alt`): factor and df on vs_cl over-covers ct_equal100 at 0.978 (ATE) and 0.986 (ATT), p90 multiplier 1.5-3.3 (3.9 at b = 2); factor on row vs with df on vs_cl 0.972 / 0.977; vs_cl/s does not help; the declared rule reads 0.966 / 0.974 (ATE, b = 0 / 2) and 0.967 / 0.980 (ATT). A label floor on vs_cl would strip `supported` from 35-78% of ct fits and 1.3-4.6% of iid fits with id, with ct already covering 0.939-0.948 where vs_cl < 15. (a) Routing is recomputed on the factor count (p1 ≥ 400 on the true g, multiplier ≤ 1.011 at b = 4): 135 of 158 cross-fitted readings gated, 23 routed, all 42 clustered readings gated (6b.5). (b) L-id EY0 is gated and corrected on vs_cl; the "arm not sparse" diagnosis is withdrawn (6b.4: L0.1_id EY0 0.934 on the row count, 0.940 / 0.950 declared at b = 0 / 2). (c) The OC are recomputed on the declared counts with the simulated vs_cl ratio (6b.5 OC table, `r51_oc`). **Deviation:** the review expected clustered fits to be labelled more often under vs_cl. Rev 5.1 corrects them on vs_cl but labels on the row count, on the ct evidence above; 6b.3 states the deviation and the E3 card says "labels stay on row counts". The ct width cost (+5-11% median at b = 0, +10-21% at b = 2) is reported under rule 3' (c), not gated. |
| 2 in-sample fallback overbroad | 6b.5 adds two in-sample cells that resolve [16F, ∞): S0.03_3 in sample (D3 EY0 count 1463, p10 1283) and iid_equal100 without id in sample (arm means about 330, ATE 269). F_is is count-bounded over the rungs {F, 2F, 4F, 8F, 16F}: in-sample fits below the smallest passing rung take `sparse_arm_plugin`, fits at or above it stay `supported`. Every-count labelling applies only when the top band is resolved and fails; an unresolved top band goes to rule 6'. Test 8 covers the branch; §9 item 6 records the 95 `cross_fit=False` files (the review counted 82). The E3 card states the in-sample consequence. |
| 3 E3 card | Rewritten. (a) "Its order is derived and its size selected on fresh data". (b) "Only the 1/vs family passes held-out D3 halves". (c) Width "1% at 200 rows, 9-17% at 25" covers b = 0-4 (b = 4: 1.021, 1.085, 1.173; 6b.2). (d) It names the in-sample labelling below the fits' own floor, that clustered fits are widened more while labels stay on row counts (the finding 1 deviation), and about 2,400 core-hours of reruns (finding 5). Option 2 and 3 numbers unchanged (they checked out). |
| 4 E4 conditions | See conditions 1-4 below; the E4 card is rewritten. |
| E4 condition 1 | Rule 2': Holm against 0.95 per band, plus every band's 99% Clopper-Pearson lower end ≥ 0.92 (which replaces rev 5's point ≥ 0.94 clause; finding 11). |
| E4 condition 2 | Rule 4': every gated cell-estimand whose 99% CP lower end of corrected coverage is under 0.92 at the selected point is filed at blocker severity while it stays `supported`, whatever its 6b.4 family. Registration waits until every entry is filed. The E4 card says so. |
| E4 condition 3 | Rule 1' states that the SE-ratio null moves 0.96 → 0.94 as a separate change; the E4 card's question names both nulls (rev 4.1: 0.95 and 0.96). |
| E4 condition 4 | Rule 5 and the §7 rev 5 residual row: a residual family moves to "reported, not gated" in the registered study only with a filed blocker-severity finding or a label on the affected cells. The E4 card's option 2 names rule 3' (b) as the width cap new in rev 5 (with it, review probability 0.62; without it, b = 6-8 passes and every interval widens 2.6% at 200 rows; `r51_oc_tau95`). |
| 5 regeneration cost | 6b.7 item 6 (`r51_regen`): 75 of 220 parquet-bearing canonical directories hold fits the correction moves; about 2,377 core-hours (range 2,338-2,625). Basis: 46 directories with a timed `run.log` (2,320 core-hours, 919 of them `few_cluster_point_estimands`) and 29 estimated at the timed median rate (58). `adaptive_tmle_selective` (370) moves only if AdaptiveTMLE exposes `g_n`. 1,419 core-hours overlap F1 Part 2; §8 step 7 sequences F5 regeneration with it, leaving about 959 extra. The E3 card carries the figure. |
| 6 ATE count text | 6b.7 item 3: the per-arm minimum is stated as a conservative bound on the derived count 1 + 2(s/vs₁ + (1 − s)/vs₀) (share-weighted count median ×1.08); the multiplier also scales the plug-in term (conservative). RR, OR and multi-arm contrasts use the minimum over their arms, stated. The runner stores the share-weighted and pooled-H ATE counts. |
| 7 weighted count | 6b.7 item 3: vs on w/g is stated as conservative (derived count larger by ×1.23-1.49 over the review's laws); the df on w/g is the Satterthwaite df. The runner stores the derived weighted count, so the registered study can read the gap. |
| 8 witness at b = 0 | 6b.8 test 2 sets an explicit allowance b = 2, so a dropped allowance fails whatever b is selected. |
| 9 missing tests | 6b.8 tests 9-14: asymmetric-arm ATE (vs₁ = 18, vs₀ = 400), bands' √multiplier scaling (R7), multi-valued arms, RR and OR, the linearized replicate route, and an estimator without `g_n` giving its reason. Test 4 now checks the two counts of a clustered fit. |
| 10 mutation (5) | §7 control 4 re-tuned on the rev 5.1 counts (`r51_c4`, 2000 draws, true g): k = 30, lo 0.05, σ 0.7, factor 3 gives vs(w/g) median 17.8 (p10 9.5) against vs(1/g) 73.3; multiplier ratio median 1.139, p1 1.056; share with ratio > 1.05 is 0.996. The §7 mutation list states that mutation (2), HC2, may pass (at a true 0.93 the 99% lower end at 8000 supported replicates is about 0.923, above 0.92) and that mutation (6) has low power (ATT30_0.8_id EY1 0.938 on the row count against 0.942 declared, b = 2); both are reported with power from the fresh run, neither is claimed to fail. |
| 11 grid pins F = 15 | 6b.5 says the grid is a check of F = 15, not a search, with the reasons (F = 10 fails the plug-in; F = 20 and 25 fail rule 3' (a) on the ct ATT share 0.993 / 0.986 / 0.974). Rule 2' drops the point clause for the CP bar. |
| 12 SE-ratio definition | Rule 1': r̂ = mean(half-width / t₀.₉₇₅(df actually used, or z when infinite)) / sd(psi); the mean of the two half-widths for an asymmetric interval. |
| 13 selection after viewing D3 | Selection and rule 6': a selection at b = 4, the top of the grid, returns the plan to review; the grid is not extended. On the declared counts the D3 − 0.005 scenario returns to review with probability 0.21 (6b.5 OC), stated as rule 6' working. |

Costs: the fresh run is about 7.9-8 CPU-hours at C = 1 (17 new cells, about 2.3 of it) plus about
51 for the SuperLearner block, about 59 in all; the registered study is about 25 core-hours, about
113 with the SuperLearner row and the fallback; regeneration is about 2,377 core-hours (about 959
beyond F1 Part 2 if sequenced with it). A confirmation of rev 5.1 precedes the cards (§8 step 5).

## Confirmation of rev 5.1

Reviewer: Opus, 2026-12-09, on plan rev 5.1 (commit ee7e3eff), against "Review of rev 5"
(findings 1-13, the four E4 conditions) and "Review of rev 5 remediation". I re-ran every rev 5.1
probe with the cleverly-tmle venv at `a8e33bfe` (`r51_cl.py` first; it regenerated
`out/r51_cl_ratio.csv.gz` byte-identically in 38 s, and the regenerated true-g row counts match
the stored ones exactly). `r51_alt`, `r51_oc` (both nulls), `r51_c4` and `r51_regen` reproduce
their committed outputs byte for byte. Three scratch readings, not committed, use the same loader
(`r5_common.load`) and ratio file: (i) the declared multiplier on the supported (c_lab ≥ 15)
clustered fits, split by vs_cl; (ii) `r51_oc.py` with one added line after `counts(df)` that drops
W, W0.16, A3 and A3_0.12 from the selection; (iii) the D3 in-sample cells read by in-sample rung.

### Verdict

**Needs rev 5.2, narrowly.** Findings 1-13 and E4 conditions 1-4 are fixed as the remediation
says, and the numbers in 6b.3-6b.5, section 7 and the cards trace to the probes. One substantive
gap remains (C1): the declared design cannot see a short stratum that its own clustered deviation
creates. One minor (C2) is a mismatch between the simulated and the declared selection. Three minors
are fixed in place (C3-C5). E4 is confirmed (yes). The E3 card should wait for rev 5.2's answer to
C1, which may add a clause.

### Findings 1-13 and the E4 conditions

| item | status |
| --- | --- |
| 1 clustered cells on the row count | Fixed, with a deviation (see open issue 1 and C1). vs_cl is reproduced on the true g, and the 6b.3 table matches `out/r51_cl.txt`. The routing on the factor count gives 135 gated, 23 routed and all 42 clustered cell-estimands gated, as stated. L-id EY0 is gated, and the wrong diagnosis is withdrawn. The OC are on the declared counts. |
| 2 in-sample fallback | Fixed. F_is is count-bounded over {F, ..., 16F}, every-count labelling needs a resolved failing top band, an unresolved one goes to rule 6', and test 8 covers the branch. |
| 3 E3 card | Fixed: (a)-(d) as asked; byte counts verified (17/194, 39/171, 16/129, reason 190). |
| 4 E4 conditions | Fixed: rule 2' carries the per-band 99% CP ≥ 0.92 bar; rule 4' files every gated cell-estimand under 0.92 at blocker severity, whatever its family; rule 1' and the card disclose 0.96 → 0.94; rule 5 and the section 7 residual row carry condition 4. R stays 4000 in the calibration rows. |
| 5 regeneration cost | Fixed: 75 directories, about 2,377 core-hours, from the run logs; `r51_regen` reproduces. |
| 6 ATE count | Fixed: the minimum is stated as a conservative bound; RR, OR and multi-arm stated; the alternative counts are stored. |
| 7 weighted count | Fixed: stated as conservative, and the derived count is stored. |
| 8 witness at b = 0 | Fixed: test 2 passes b = 2 explicitly. |
| 9 missing tests | Fixed: tests 9-14, and test 4 checks the two counts. |
| 10 mutation (5) | Fixed: re-tuned law reproduces (`r51_c4`: median 17.8 against 73.3, ratio > 1.05 in 0.996). (2) and (6) are now sensitivity readings (C5). |
| 11 grid pins F = 15 | Fixed: stated, and the point clause is replaced by the CP bar. |
| 12 SE-ratio definition | Fixed: the df actually used, z when infinite, the mean half-width for asymmetric intervals. |
| 13 selection after D3 | Fixed: a top-of-grid selection returns to review, and the grid is not extended. |

### Open issues of the remediation

1. **Corrected on vs_cl, labelled on the row count.** This is sound in what it rejects and not yet
   sound as a claim. The ct evidence correctly rejects a vs_cl label floor: it would strip 35-78% of
   ct fits, which cover 0.94 at vs_cl < 15 shipped and 0.96-0.98 corrected. It also correctly
   rejects a vs_cl df, which takes ct to 0.978-0.986 with a p90 multiplier of 2.3-3.9. The
   derivation also checks: with independent errors, E[Σ_g(S_g − ℓ_g S)²] = H(1 − Σℓ_g²), so the
   factor's count is vs_cl. But on the sparse clustered cells, the supported fits whose vs_cl is
   under F are short, and nothing in the declared rules reads them (C1). The deviation stands only
   if rev 5.2 makes that stratum visible.
2. **ct over-coverage 0.96-0.98, widths +5-21% (b = 0-2), reported not gated.** Acceptable. ct's
   shipped interval is already conservative (sd(error)/rms(se) 0.955-0.969), so the correction's
   cost there is width, not validity. A cap of 1.25 / 1.75 would send the D3 − 0.005 scenario to
   review with probability 0.78 to protect a control that already over-covers. Two conditions.
   First, the docs must state the width over the selectable b = 0-3 (ATT median +11-26%; C3,
   fixed). Second, the docs must not call the correction "inert" for clustered fits: ct shows that
   the vs_cl factor is over-sized when the treatment is cluster-level. That is reported as a
   documented cost, and no claim rests on it.
3. **Mutations (2) HC2 and (6) row count in the factor.** Drop them from the claims. A redesign
   does not help at the study level. HC2 and hc3t intervals are nested, so a paired test is trivial.
   On D3 the row-count factor moves coverage by at most 0.01 wherever coverage is near the bar
   (ATT30_*_id EY1: 0.929-0.934 against 0.934-0.936 at b = 0); where the gap is large (ct), it
   moves only over-coverage. Both components are witnessed exactly in the fast suite (6b.8 tests 2
   and 4), which is the right instrument. Fixed in place (C5): they are sensitivity readings that
   enter no verdict.
4. **In-sample OC not simulated.** Acceptable, with a reading in its place (C6). D3's own in-sample
   cells already resolve the top rung: 13,026 in-sample fits at c_lab ≥ 240 (A3, A3_0.12). The
   corrected interval covers 0.950-0.951 there at b = 1-3, worst cell-estimand 0.945 (A3 EY0), and
   the lowest in-sample reading is W EY1 at 0.923-0.932. So rule 6' through an unresolved top band
   has negligible probability, and every-count labelling is unlikely. What remains open is where
   F_is lands. The new in-sample L0.02 and L0.05 twins decide that (pilot 0.86-0.89 under hc3t at
   R = 600), and a simulation from D3 could not predict it.
5. **D3 − 0.005 returns to review with probability 0.21.** Acceptable. 0.180 of it is the top of the
   grid: the world needs b = 4, twice the HC3 constant, and rule 6' sends that back by design
   (finding 13). Under the declared selection without the in-sample cells (C2) the figure is 0.165
   (0.139 at the top of the grid). A larger R would not lower it. The failures at b ≤ 3 in that
   scenario are true shortfalls, which a larger R detects more often. A return costs a review
   round, not a wrong shipment. Under the plug-in, review is 0.015 (0.010 without the in-sample
   cells); under a calibrated world it is 0.

### New findings

- **C1 (major, study design). Clustered supported fits with vs_cl under F are short, and no rule
  sees them.**
  - Reading (i), supported fits (c_lab ≥ 15) of the sparse clustered cells (L-id, ATT30-id and
    mix6_id; the ct and iid controls excluded), declared multiplier, b = 0 / 2:
    - vs_cl < 15: 0.928 / 0.939 (n 3,893);
    - vs_cl 15-30: 0.953 / 0.961;
    - vs_cl ≥ 30: 0.956 / 0.961.
  - The split holds within one c_lab band. In [15, 30) it reads 0.925 / 0.937 (n 3,663) against
    0.944 / 0.954 (n 13,797), so it is not the row count again.
  - Per cell (b = 0 / 2; stratum n):
    - L0.01_id: EY1 0.906 / 0.924 (449), ATE 0.903 / 0.923 (452);
    - L0.02_id EY1: 0.909 / 0.931 (406);
    - ATT30_0.7_id EY1: 0.920 / 0.931 (261);
    - ATT30_0.8_id EY1: 0.923 / 0.927 (273).
  - Pooled over all their supported fits, the same cell-estimands read 0.943 / 0.957 (L0.02_id
    EY1) and 0.933-0.946 (ATT30 EY1). Rules 1' and 2' band on c_lab, and rule 4' reads each
    cell-estimand over all its supported replicates, so only L0.01_id is filed. The E4 intent,
    "every short cell visible", is missed one level down.
  - The full form (df on vs_cl) lifts the stratum only to 0.936 / 0.947, at ct's cost.
  - ct over-covers at vs_cl < 15 (0.964-0.981 at b = 0), so vs_cl alone does not discriminate.
  - Rev 5.2 should do four things:
    - for each clustered gated cell-estimand, take the supported fits with c_fac < F as an extra
      rule 1' band when they number at least 200;
    - have rule 4' read per band (c_lab bands and this c_fac band), which matches condition 1's
      per-band bar;
    - pre-declare the response if the band fails: blocker filing under rule 4', or a clustered
      label on c_fac for fits whose treatment is not cluster-level, with the discriminator
      stated;
    - add the D3 reading to the E3 evidence, and a clause to the card if the response labels.
  - The fresh run already stores c_fac, so the change costs nothing.
- **C2 (minor, OC). The simulation selects on in-sample cells that the declared selection
  excludes.** `r51_oc.py` pools W, W0.16, A3 and A3_0.12 into the cross-fitted groups, but 6b.5
  selects on the three cross-fitted groups. Reading (ii) drops them:
  - plug-in: b = 1, F = 15 at 0.542, b = 2 at 0.299, b = 3 at 0.080, review 0.010;
  - D3 − 0.005: review 0.165;
  - E4 option 2 with rule 3' (b): review 0.560 under the plug-in and 0.860 under D3 − 0.005.

  The published figures are conservative for option 1 and overstate option 2's review rate
  slightly (0.62 against 0.56); no conclusion changes. Rev 5.2 should rerun `r51_oc.py` with the
  exclusion, or state the sensitivity, and carry the faithful figures into 6b.5 and E4.
- **C3 (minor, fixed in place).** The ct ATT width in section 8 and the E3 evidence read +11-21%,
  which covers b = 0-2. The selectable b = 0-3 gives +11-26% (1.257 at b = 3, `out/r51_oc.txt`).
- **C4 (minor, fixed in place).** E4 option 1 said that per-cell detection weakens to "cells below
  about 0.91". 0.912 is the limit for a band of 2000. Bands of 500 and 300 detect only below 0.89
  and 0.876. The clause now reads "bands below about 0.88-0.91" (177 bytes).
- **C5 (minor, fixed in place).** Section 7 lists mutations (2) and (6) as sensitivity readings, not
  controls. Neither enters a verdict, and the fast-suite witnesses (6b.8 tests 2 and 4) are named.
- **C6 (note).** The in-sample reading of open issue 4 may be cited in 6b.5 in place of a
  simulation.

### E4

**Yes.** Per-cell nulls of 0.935 for coverage and 0.94 for the SE ratio, with the pooled 0.95
claim in rule 2', are confirmed. The four conditions are written as stated. C1 strengthens
condition 2 by making rule 4' read per band; it does not change the nulls. The card was changed
only in option 1's detection clause (C4). The card can go to Eric with E3 after rev 5.2.

## Review of rev 5.1 confirmation remediation

Rev 5.2 of `plan.md` answers C1 and C2 of "Confirmation of rev 5.1". C3-C5 were fixed in place, and
C6 is cited in 6b.5. The probes fit nothing. The review's scratch readings (i)-(iii) are promoted
as `probes/r52_sup_cl.py`, `probes/r52_oc_xf.py` and `probes/r52_insample.py`, with their outputs
committed. `r52_oc_xf.py` reproduces reading (ii) exactly at both nulls.

| item | rev 5.2 fix |
| --- | --- |
| C1 clustered stratum vs_cl < F | 6b.3 "The stratum vs_cl < F"; 6b.4 near-floor row; 6b.5 rules 1', 2', 4', the twin test and rule 6'; 6b.7 item 7; 6b.8 tests 4 and 16; section 7 boundary row; section 8 docs bullet; E3 option 1 and its evidence (`probes/r52_c1.py`, `out/r52_c1.txt`) |
| C2 OC without the in-sample cells | 6b.5 operating characteristics and the E4 option 2 table recomputed on the three cross-fitted groups (`probes/r52_oc.py`); C2 alone in `probes/r52_oc_xf.py`; the E4 card and its evidence restated |

**C1: what the stratum is.** Reading (i) reproduces: 0.928 / 0.939 at b = 0 / 2 (n 3,893). The
finding's statement that the split "is not the row count again" does not hold at a finer grain.

- The stratum fills the bottom of [15, 30): 2,062 of its 3,663 fits there have c_lab under 20.
- By fine c_lab bin at b = 0, the c_fac < 15 fits read 0.900, 0.930, 0.938 and 0.937 in [15, 17.5),
  [17.5, 20), [20, 25) and [25, 30). The unclustered twins (the same laws without `id`) read 0.894,
  0.931, 0.939 and 0.945 there.
- Matched on law, estimand and fine bin (3,876 of 3,893 matched), the stratum covers 0.927 against
  0.923 at b = 0 (difference +0.0045, SE 0.0052) and 0.939 against 0.933 at b = 2.

So the vs_cl factor brings clustered sparse fits to the unclustered level at the same row count.
The shortfall is the near-floor one that unclustered fits share: L0.01 without `id` reads 0.891 on
EY1 in [15, 20). ct still covers 0.968-0.979 at c_fac < 15.

**C1: what these fits get.** On that evidence:

- (a) No clustered label and no larger factor. ct and iid are unchanged.
- (b) The stratum is made visible in every gated cell, clustered or not. This follows the finding's
  first two asks, widened because the shortfall is not limited to clustered fits.
  - Rule 1' gains a near-floor band [F, 4F/3) per cell-estimand and a c_fac < F band per clustered
    cell-estimand (≥ 200 replicates each; 241 bands on D3).
  - Rule 2' gains a per-group near-floor band under the CP ≥ 0.92 bar, tested at ≥ 2000 replicates.
    At 400 the bar fails a calibrated band in 0.62 of runs.
  - Rule 4' reads per band. A band is filed when its point coverage is under 0.92 and Holm at 0.05
    over all rule 1' bands rejects coverage ≥ 0.95. The literal per-band CP bar would false-file
    75.7 bands per calibrated run, while the declared bar false-files in 0.017 of runs.
  - On D3 the per-band bar files 9 / 5 / 4 bands at b = 0 / 1 / 2. At b = 0 these include
    L0.01_id's c_fac < F bands, and they add the L0.01 no-id near-floor bands and S0.01_4 ATE in
    [2F, 4F).
  - The finding's other clustered bands are visible but not filed: L0.02_id EY1 at 0.909 (n 406;
    the line at n 400 is 0.905) and ATT30_0.7-0.8_id at 0.920-0.923 (n 261-273). Per-band power at
    these sizes is limited, and a pooled test reads the clustered question.
- (c) The finding's third ask is the pre-declared twin test. If the stratum is short beyond its
  matched twins (one-sided 99% upper bound under 0), clustered fits whose treatment varies within
  clusters are labelled on c_fac < F. The discriminator excludes ct exactly. The test is witnessed
  by test 16 with mutations. It triggers in 0.011 of calibrated runs and in 0.91-0.94 when the
  stratum sits 0.02 below its twins. On D3 it does not trigger.
- The fourth ask is met: the E3 evidence carries the reading, and option 1 gains the clause
  "clustered ones if a declared test fails" (200 bytes).
- The fresh run adds the within-cluster constancy flag and no fit.

**C2.** `r52_oc.py` selects without W, W0.16, A3 and A3_0.12 and simulates the rev 5.2 bands.

| scenario | selection | review |
| --- | --- | --- |
| plug-in | b = 1, F = 15: 0.492; b = 2: 0.311; b = 3: 0.096 | 0.017 |
| calibrated | b = 0, F = 10: 0.956 | 0 |
| D3 − 0.005 | b = 3, F = 15: 0.467; b = 2: 0.280 | 0.171 (0.135 top of grid) |

E4 option 2 returns to review in 0.590 of runs under the plug-in and 0.875 under D3 − 0.005. Without
rule 3' (b), it selects b = 6 in 0.412 and returns to review in 0.169. Under C2 alone the figures
are the review's: 0.542 / 0.299 / 0.080, review 0.010, and option 2 at 0.560. The E4 card reads
0.80 (option 1, 199 bytes) and 0.59 (option 2, 169 bytes). Its reason adds "and band" (194 bytes).
No conclusion changes.

## Confirmation of rev 5.2

Reviewer: Opus, 2026-12-09, on plan rev 5.2 (commit 85554607), against C1 and C2 of
"Confirmation of rev 5.1" and "Review of rev 5.1 confirmation remediation". Scope: the C1 and C2
remediation and what it newly touched. I ran `r51_cl.py` first (38 s; `out/r51_cl.txt` unchanged,
the ignored `.gz` regenerated), then every rev 5.2 probe with the cleverly-tmle venv at
`a8e33bfe`. `r52_sup_cl`, `r52_insample`, `r52_c1`, `r52_oc` and `r52_oc_xf` (both at τ = 0.935
and at `R5_TAU=0.95`) reproduce their seven committed outputs byte for byte. Four scratch readings,
not committed, use the same loader and the functions of `r52_c1.py`:

- (i) the c_fac split of the first fine bin, c_lab [15, 17.5), by law;
- (ii) the same split by law in [17.5, 20), with the twins' rates;
- (iii) the twin statistic recomputed by hand from the output's SE: the power at −0.02 is
  Φ((0.02 − 2.326 · 0.005) / 0.005) ≈ 0.94, which matches the simulated 0.91-0.94;
- (iv) the twin-test function on fixed key tables (D3's 174 matched keys at b = 0, counts
  rounded to their expected values), with three mutations. This reading backs test 17 below.

### Verdict

**Minors fixed in place.** C1 and C2 are remediated. The matched-twin argument holds. Every band,
the m = 482 family, the twin test's figures, the recomputed OC and the E3 and E4 card figures and
byte counts trace to the probes. There is no major. Five minors are fixed in `plan.md` (D1-D5).
The cards can go to Eric.

### C1: the matched-twin argument

- **Holds.** Matched on law, estimand and fine c_lab bin, the stratum covers 0.927 against 0.923 at
  b = 0 (+0.0045, SE 0.0052). It reads 0.939 against 0.933 at b = 2. The fine-bin table and the
  6b.4 near-floor row match `out/r52_c1.txt` sections 1 and 4. So the stratum's shortfall is the
  near-floor shortfall that unclustered fits share at the same row count. Rev 5.1's coarse band
  [15, 30) mixed row counts.
- **One sentence was wrong (D1).** The 317 c_fac ≥ 15 fits in [15, 17.5) do not come from other
  laws. They come from the same laws: L0.01_id 192, L0.02_id 44, ATT30-id 80 and mix6_id 1. Within
  a law and bin, vs_cl does split the clustered fits. For example, L0.01_id in [17.5, 20) reads
  0.899 at c_fac < 15 against 0.970 at c_fac ≥ 15.
- **Why the argument survives.** The split comes from the c_fac ≥ 15 side sitting above the twins
  (+0.0057, SE 0.0012), not from the stratum sitting below them. The comparison that bears on a
  label is the one with an unclustered analyst at the same row count, and that is the matched
  one.

### The bands and the m = 482 family

- **Rule 1'.** It has 241 bands at F = 15, 45 of them sub-bands. Each band gives two tests, so
  m = 482. `r52_oc.py` uses m = 2 · len(r1), and its Bonferroni first step is Holm's
  any-rejection event. The detection text ("Holm over 300-600 tests") still covers m = 482.
- **Rule 2' near-floor band.**
  - The ≥ 2000 threshold comes from the calibrated law: false failure 0.62 at 400 and 0.002 at
    2000. It does not come from D3.
  - On D3 the excluded ATT band (n 578) reads 0.984, so the threshold hides nothing.
  - It can fail when its target is wrong. It fails in 0.19 of plug-in runs at b = 0, and under
    D3 − 0.005 in 0.80 at b = 0 and 0.12 at b = 1.
- **Rule 4' per-band bar.**
  - Its bars are point coverage < 0.92 and Holm at 0.05 against 0.95. They are derived from
    calibrated false filing (0.017), not from D3.
  - It can fail when its target is wrong: it files 9 / 5 / 4 bands on D3, and a lone band at 0.90
    with probability 0.27-0.97 by size.
  - The 0.017 figure draws the bands independently. The nested near-floor and [F, 2F) bands are
    positively dependent, and Holm bounds the rate at 0.05 in any case. That caveat is added (D5).
  - The D3 listing for L0.01_id was imprecise (D4). At b = 0 the filed bands are its two
    c_fac < F bands and its EY1 near-floor and [F, 2F) bands. Its ATE near-floor band (0.919,
    n 617) is not filed.
- **Tuning.** The near-floor edge 4F/3 is [15, 20) at F = 15, which is where D3 shows the
  shortfall. That choice works against passing: it adds failure tests and filings and cannot help
  a candidate pass. Its cost is in the OC (b = 0 at F = 15 fails the near-floor bar in 0.19 of
  plug-in runs). It is not tuning to viewed data.
- **Disclosed limits.** At their sizes, L0.02_id EY1 c_fac < F (0.909, n 406) and the ATT30-id
  bands (0.920-0.923, n 261-273) stay visible and unfiled. The plan says so, and the pooled twin
  test reads the clustered question.

### The twin test and the label

- **Trigger.**
  - The test is a one-sided 99% bound under 0 on declared fine bins.
  - D3 reads +0.0165 at b = 0, far from the threshold, and the trigger is not fitted to it.
  - False trigger 0.011, 0.010-0.012 at the twins' rates, and under 0.001 under the plug-in.
  - Power 0.91-0.94 at −0.02. All of these reproduce, and (iii) checks the power analytically.
  - The fresh run fits the same laws at R = 2000, so its key sizes match D3's.
  - A key with no twin was dropped in the probe but not in the declaration. It now is, with the
    matched count reported (D5).
- **Can it fail when its target is wrong?** In the statistics, yes. In the code, no witness was
  declared (D3). On D3 a sign flip also reads "no trigger" (+0.0045 becomes −0.0045, with a bound
  of +0.008), so the sign is a component that vanishes at the truth.
  - Test 17 is added (study code, fixed counts, no draws). It has four cases: 0.02 below triggers
    (−0.007); swapped (+0.036), equal (+0.015) and 0.005 below (+0.010) do not.
  - Each of its three mutations fails a case, per reading (iv):
    - the sign flipped;
    - the twins pooled over keys instead of weighted to the stratum's key counts (the equal case
      triggers, −0.014 with a bound of −0.004);
    - the bound replaced by the point difference (the 0.005 case triggers).
- **Contingent label and test 16.**
  - The discriminator (the treatment is not constant within every cluster of two or more rows)
    excludes ct exactly.
  - The witness (one mixed two-row cluster) kills the majority and ≥ 3-row mutants.
  - The third mutation, "the flag computed over singleton clusters as well", was an equivalent
    mutant: a singleton always holds one value, so the test could not fail it (D2). It is
    replaced by "a singleton read as varying" (for example ddof = 1 variance, NaN on one row).
    The ct-shape fit now holds a singleton, so the mutation labels it.
  - The label's cost (L0.01_id 0.29, L0.02_id 0.15, ATT30-id 0.09-0.11, iid_equal100 0.014 and
    0.033 on the ATT) matches section 6.
  - For a multi-valued treatment, "one level" is the conservative reading (it labels more), so it
    takes no action.

### C2: the recomputed OC and the cards

- `r52_oc.py` drops W, W0.16, A3 and A3_0.12 before selection, and `r52_oc_xf.py` reproduces the
  review's reading (ii).
- Every 6b.5 figure traces to the outputs:
  - plug-in: 0.492 / 0.311 / 0.096, review 0.017 (0.014 at the top of the grid), and F = 20 at
    0.077;
  - calibrated: 0.956 / 0.043;
  - D3 − 0.005: 0.467 / 0.280, review 0.171 (0.135);
  - pass probabilities: 0.515-0.907;
  - option 2: 0.590 / 0.200 / 0.084; without rule 3' (b), 0.412 and 0.169; under D3 − 0.005,
    0.875, and without rule 3' (b) 0.469 and 0.389;
  - b = 6 and 8: 0.702 and 0.898.
- Cards:
  - E4 option 1 reads 0.80 (0.492 + 0.311) and option 2 reads 0.59.
  - The byte counts are verified: E3 option 1 17 / 200, E4 option 1 27 / 199, option 2 25 / 169,
    reason 194.
  - E3's clause "clustered ones if a declared test fails" is accurate, and its evidence (0.927
    against 0.923; the label's costs) traces.

### Findings

- **D1 (minor, fixed in place).** 6b.3 said the 317 c_fac ≥ 15 fits in [15, 17.5) come from other
  laws. They come from the same laws. Corrected, with the per-law counts and why the matched
  argument survives.
- **D2 (minor, fixed in place).** Test 16's singleton mutation was an equivalent mutant. It is
  replaced by a singleton read as varying, and the ct-shape fit now holds a singleton.
- **D3 (minor, fixed in place).** The twin-test statistic had no witness, and its sign vanishes on
  D3. Test 17 is added, with its cases and three killed mutations (reading (iv)). It is referenced
  from the twin-test bullet in 6b.5.
- **D4 (minor, fixed in place).** Rule 4''s D3 listing for L0.01_id is corrected to the bands
  actually filed.
- **D5 (minor, fixed in place).** The declaration now drops unmatched keys and reports the matched
  count, and the rule 4' 0.017 figure states its independence assumption and the Holm bound.

## Design review of d4

The pre-run design review of `d4/` (the fresh selection and validation run of 6b.5, with 6b.6),
at plans `716f3c51` and cleverly-tmle `a8e33bfe`, against 6b.2, 6b.3, 6b.5, 6b.6 and 6b.8. No
replicate of the `x151-f5-d4` stream was drawn. The review ran the 20 tests, `/tmp` smokes on the
smoke stream (routing and phase A at 6 replicates a cell, all 60 cells, 0 errored fits, and
`select --smoke` end to end), emulation probes on review-seed replicates, and the OC simulation
(`probes/r52_oc.py`) with five readings of rule 3' (a).

### Verdict

Ready, after two amendments made in place before launch (`d4/declaration.md`, "Pre-launch
amendments"; plan header, 6b.5 and 6b.7 item 1). Runners use `RUN=5bae430c623fc7603a253826cbde3374c2e3bf20`
(pinned in `d4/runner-brief.md` by the following commit). `test_d4_select.py` has 23 tests, all
passing.

### R1: the correction is emulated

- **The claim is true.** At `a8e33bfe`, `_range_scale`, `_mover_arms` and `_skew_reference` in
  `inference/influence.py` return nothing once `reference_df` is set, so `interval_reference` on an
  unclustered estimate with a capped `reference_df` gives an identity-scale t interval. 6b.7 item
  1's "needs no change" was false.
- **d4's construction is the right target**: variance times the multiplier; clustered fits (which
  already ship identity intervals) take the cap through `reference_df`; unclustered fits take it
  through the curve t on the shipped scale, whose floor of 5 never binds for a supported fit. The
  literal variant is kept as report-only.
- **Its MOVER branch was wrong (major, fixed).** `_mover_interval` forms its component limits with
  the normal (`wald_ci`) whatever the components' reference, so the emulated MOVER difference was
  the shipped z interval at every cap, stored with df_c = cap. Rule 1' would have read a t-based SE
  ratio against z intervals on every unclustered contrast. `d4._mover_t` now combines the
  components' own t-referenced range-logit limits with the library's `implied_correlation` and
  `mover_ci`. On a review replicate of L0.02_noid the ATE reads (0.0923, 0.3207) at cap 9, (0.0986,
  0.3154) at cap 14, and the shipped interval at cap 10^6. `test_emulate_keeps_shape_and_caps_df`
  is the witness, with the library's MOVER as the mutation it kills.
- **What the shipped code must do.** 6b.7 item 1 is amended. The library change keeps the
  range-logit, MOVER and skew-widened shapes under the cap, and its MOVER reads each component's t
  reference. It must reproduce `d4.emulate` on the run's stored fits before the registered study.

### Rule 3' (a)

- **The defect.** As declared, each control cell-estimand was read on its own 2000 fits. The plan's
  quoted shares (0.993 / 0.986 / 0.974 at F = 15 / 20 / 25) and its OC are iid_equal100 and
  ct_equal100 pooled per estimand (`r52_oc.py` line 124). iid_equal100's own ATT share on D3 is
  0.9865 at F = 15, which is below 0.99, so the rule as written fails at its own point estimate.
- **Readings simulated** with the OC's draws and seed. Each reading gives P(rule 6'), counting
  review at the top of the grid:

  | reading of 3' (a) | plug-in | calibrated | D3 − 0.005 |
  | --- | --- | --- | --- |
  | the OC's (two controls pooled per estimand) | 0.017 | 0 | 0.171 |
  | as written (each of three cells alone) | 0.981 | 0 | 0.994 |
  | three cells pooled equally | 0.063 | 0 | 0.286 |
  | the ATT left out of 3' (a) | 0.032 | 0 | 0.162 |
  | **law average (adopted)** | **0.012** | **0** | **0.168** |

- **Decision: the law average.** Per estimand, the iid law's share (iid_equal100 and
  iid_equal100_noid pooled, which is one law with and without the id; c_lab does not read the id)
  and ct_equal100's share are averaged with equal weight against 0.99.
- **Why it is statistically sound.** 3' (a) asks whether F is too high for well-supported laws.
  That is a property of each law, not of a cell. Pooling the same law's cells is the efficient
  estimate of its share. Equal law weights stop the third control from tilting the reading toward
  the iid law, which pooling the three cells equally would do.
- **Why it is a consistency fix, not tuning.** It restores the reading the plan's numbers and OC
  were computed under. The plan's figures predate d4 and were not chosen from the d4 stream. The
  bar, the controls and the grid are unchanged, and no D4 replicate exists. Leaving the ATT out
  would drop a declared estimand, and pooling three cells equally would weight the iid law twice,
  so both were rejected.
- **The probability of a rule 6' outcome under the amended rule** is 0.012 under the plug-in, 0
  calibrated and 0.168 under D3 − 0.005.
- **Implementation.** `d4cells.LAWS_3A` and `d4_select.rule3` implement it, and the per-cell shares
  are printed. `test_rule3a_law_average` checks it, with the per-cell reading and equal-cell pooling
  as mutations.

### Checks that passed

- Laws and truths: D3's laws and quadrature truths. The weighted truths equal the unweighted ones
  because the weights are independent of (W, Y^a).
- Seeds: `x151-f5-d4` is distinct from D3's stream, the smoke's and the selection bootstrap's, and
  the run guard refuses a smoke on the run's stream.
- The stored per-fit fields (c_lab, c_fac, `lo_b*` / `hi_b*` for b = 0-4, df_c, cap, t_c_fac,
  `const_cl`) suffice for every (b, F) without a refit.
- The rules in `d4_select.py` match the probes: the twin statistic, Holm's convention, the rule 2'
  merge and the near-floor bar.
- Each control can show its target failure, and each check has fits to read at the declared sizes.
- The runner brief is mechanical: foreground keepalive polling, checkpoint resume keyed on the
  commit, pushes per shard, scratch cleanup, and no reading of units by the runner.

### Findings

- **E1 (major, fixed in place).** The emulated MOVER ignored the df cap (above).
- **E2 (major, amended before launch).** Rule 3' (a) as declared was not the rule the plan's OC
  described. It is amended to the law average (above).
- **E3 (minor, fixed in place).** 6b.7 item 1's claim that `interval_reference` needs no change is
  replaced with the requirement above. 6b.5's grid bullet now attributes the quoted shares to the
  pooled reading and gives the per-cell shares, and "What runs first" notes the emulation.
- **E4 (minor, fixed in place).** The declaration's open point, the runner brief's row-thread
  bullet and smoke.md are updated for the amendments.
