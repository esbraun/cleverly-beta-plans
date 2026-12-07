# X131 Part C plan review 1 (plan-C.md rev 1)

**Verdict: amend then implement.**

The plan read is `rows/X131/plan-C.md` rev 1, dated 2026-12-06. Code is cleverly-tmle `4e179ed7`
(branch `claude/project-thread-a3gr5k`). From `7fec4e78` to `4e179ed7` the `src/cleverly/longitudinal/`
and `survival/longitudinal.py` files are unchanged, so the line numbers below hold at both commits.
`_pit.py` and `diagnostics.py` are cited at `4e179ed7`.

The coupling in 2.1 is right, and it proves more than the plan says. The extra strength is the
problem. A fitted hazard that drops a covariate measured after baseline is the *true* hazard in a
coarser filtration, so both the global test and the local test on baseline covariates are provably
blind to that omission. Four of the six power cells (LF2, LF3, CF2, CF3) target exactly this
omission, and so does the pilot's power claim. The fix keeps the design: add a per-step local test
(finding 1). The study needs one control replaced (M2 cannot fail), and the plan needs four code
facts corrected.

Counts: blocker 1, major 6, minor 5, nit 4.

## Commands run

The scripts are in `/tmp/claude-0/x131c-review/`. Each ran with `OMP_NUM_THREADS=1
PYTHONPATH=src .venv/bin/python` from `/home/user/cleverly-tmle`.

- **R0, the plan's check** (`seqpit_check.py 300`, 5 s). It reproduces 2.1's numbers. On the true
  hazards the rejection rates are event 0.047 and censoring 0.058. "No L_k haz" gives event 1.00
  and censoring 0.06; "no L_k cen" gives event 0.08 and censoring 1.00.
- **R1, the coarse-filtration truth** (`reduction.py 300`, 46 s). R0's law is fitted on 400,000
  independent units, one model per node, using only `(W, A)`. One model is flexible logistic and
  one is main-term logistic, on the same at-risk rows as the fit (`risk & C` for the hazard, `risk`
  for the retention). Then 300 draws at n = 2000 are read through `_pit.pit_reading` and through
  `_pit.local_reading` on `(W, A, W², AW)`. The columns are global event, global censoring, local
  event and local censoring:
  ```
  true (with L_k)            0.037 0.057 0.060 0.050
  coarse flex haz, true cen  0.043 0.050 0.030 0.043
  true haz, coarse flex cen  0.057 0.060 0.033 0.040
  coarse main haz (LF2-like) 0.070 0.063 0.057 0.047
  coarse main cen (LF3-like) 0.053 0.040 0.060 0.033
  pilot base_lam (plan)      1.000 0.060 1.000 0.033
  ```
- **R2, a per-node residual split test** (`residual_split.py`, 300 draws, n = 2000). The statistic
  is `f_i = Σ_t R_it (Y_it − λ̂_it) ĥ(t, H_it)`, with `ĥ` a linear regression of the residual on
  `(t, W, A, L_t)` fitted on the training half's unit-node rows. `f_i` is summed by unit and
  studentized on the held-out half, as in Part B. True hazard: **0.053**. Hazard without `L_k`
  (R1's main-term fit): **1.00**.
- **R3, visit gaps under a unit frailty** (`frailty.py`, 300 draws, n = 1000, about 4.2 gaps per
  unit). The law has 40 discrete steps, a frailty `Z ∈ {0.3, 3}`, a jump of `1 − e^{−0.08 Z}`, and
  an independent stop at 0.02 per step. It is read at the observed-data intensity (the frailty
  posterior) and at the intensity given `Z`. Rejection rates:
  ```
  marginal     pooled rows 0.033   unit sums 0.030
  conditional  pooled rows 0.037   unit sums 0.037
  ```
- **Code read.** I read `hazard.py` (`InitialHazards`, `fit_hazards`, `event_indicators`),
  `hazard_backward.py` (module text and `fold_hazards`), `estimator.py` (`_HazardBlock` paths and
  the SDR/IPSI block), `sequential.py` (`Mechanism`, the retention loop and `_pooled_censoring`),
  `collaborative.py` (`Candidate` and `assemble_mechanism`), `drift.py`, and
  `survival/longitudinal.py` (`_fit_cap`, `_node_base` and `_NodeSource`).

## Findings

### 1. blocker: the global and baseline-local tests cannot see an omitted covariate measured after baseline, and LF2, LF3, CF2 and CF3 target that omission

**Location.** `:109-115` (the check), `:249-259` (LF2, LF3, CF2, CF3, and CF4 for the global
test), and `:199-204` (2.6).

**Problem.** The coupling in 2.1 never uses the filtration's content. It needs only three things:
- the steps' hazards are `P(fire | F_s)` for *some* filtration `F_s`;
- that filtration holds the clock's own history and the stop indicators;
- every other observed variable is drawn from its conditional given that filtration.

Any law of the observed sequence factorises this way. Take the coarse filtration `(W, A, C̄, Ȳ)`
and its true hazard `P(Y_t | W, A, at risk, C_t = 1)`. Its contributions satisfy
`E[c | W, A] = w` exactly, whatever `L_k` does to the hazard or to censoring. That is Zhao et al.'s
Theorem 1 in sequential form. A fitted hazard without `L_k` estimates that coarse hazard, so it is
calibrated globally and locally on baseline covariates. R1 confirms this: the rejection rates are
0.03 to 0.07 in every column, for flexible and main-term coarse fits and for both clocks.

The pilot's 100% (`:112-114`, R0) is an artifact. `base_lam` plugs `E[L_1 | W] = 0.5W` into the
true logit. That is neither the coarse hazard nor a fit, so it is miscalibrated for an unrelated
reason (R1, last row). LF2 and LF3 would read power near 0.05 against a gate of 0.75. CF2 and CF3
remove `L` from the death and censoring intensities. They differ only in that a Cox model of the
coarse intensity is also misspecified in its proportional-hazards form, which gives some
incidental power that P0 might tune to 0.9 for the wrong reason.

The same argument corrects the 2.1 bullet at `:89-92`. Validity does not rest on CAR. In the
coupling, stops are always drawn from their observed-data conditionals. The test is a test of the
fitted hazard against the observed-data hazard given the fit's own conditioning set and at-risk
rows, which is `uncensored through t` here (`hazard.py:1349-1350`, `sequential.py:1537`). CAR is
what makes that hazard the full-data hazard. So the reading has its level when CAR fails and
cannot detect a CAR failure. 2.6 must say this, beside the blindness to omitted later covariates.
The hidden conditions are real but different from the ones stated:
- the hazard must be predictable, that is, read at `F_s` (see finding 4);
- the hazard must be trained on the clock's own at-risk set;
- the hazard must be out of fold.

**Fix.**
1. Rewrite 2.1's last bullet and the check paragraph with the general statement above, and drop
   the 100% power claims.
2. Add a **per-step local test** that can see the omission. Restart the clock at every step: a
   node of `longitudinal`, a segment of `continuous_longitudinal`, exactly as the visit gaps
   restart. Each restarted piece has `E[c_is | F_s] = w`, by the memorylessness 2.1 already uses.
   Regress the pieces on the step's history `H_s` (for a node: `t`, `W`, `L̄_t`, `Ā_t`; for a
   segment: the window `x_k`), and studentize the unit sums of `f_is` (finding 10). R2 is the
   one-step version of this test: size 0.053, and power 1.00 against R1's coarse hazard.
3. Keep the per-unit path PIT as the global reading, and say it is blind to this omission.
4. Rebuild LF2, LF3, CF2 and CF3 as power cells of the per-step local test. Add a cell that
   reads the global test against an error it can see (for example a wrong functional form in
   `L_k`, sized by P0). Mark the global reading on the omission cells as descriptive, with
   expected rate about α.
5. CF4's local test already regresses on the gap's window, which holds `L(s_k)`, so it stands.
   Its global reading is descriptive.

### 2. major: M2 cannot fail; gap contributions are martingale differences, so pooling them without unit sums is correctly sized

**Location.** `:168-170`, `:233-234`, `:262`.

**Problem.** For gaps `g < g'` of one unit, `c_ig` is fixed by the start of gap `g'`, and
`E[c_ig' − w | F_{start g'}] = 0`. So `E[(c_ig − w)(c_ig' − w)ᵀ] = 0`. The unit-sum covariance and
the pooled-row covariance then have the same expectation, and the pooled Wald is asymptotically
χ² too. A unit frailty does not change this, because the observed-data intensity absorbs it
through the visit history. R3 shows pooled rows at 0.033 and unit sums at 0.030 under a strong
two-point frailty. M2's red reading ("size must exceed the gate") will therefore not occur, and
the test bullet "gaps pooled without unit sums (a size test on a law with a unit frailty)" has no
failure to show. The claim at `:167` that gaps "are independent under the null" is also too strong:
they are uncorrelated martingale differences, not independent. Unit sums are still right. They are
needed for the per-step local test, whose `f_ig` share `ĥ`, and for clusters. They are also more
robust under the fitted, slightly wrong intensities that the study reads.

**Fix.** Drop M2 as a size-inflation control. Keep unit sums, and justify them by the martingale
argument and by robustness. A control that can fail is "per-step local test (finding 1)
studentized by rows instead of unit sums, on a law where one unit's `f_is` share a fitted `ĥ`
direction". Check in P0 that it shows inflation before registering it. If nothing inflates, say
that unit sums are a robustness choice with no mutation control, and make "gaps not reset" (`:233`)
the visit clock's study mutation.

### 3. major: the `continuous_longitudinal` clocks cannot be filled from the node sources' `GridHazards`

**Location.** `:218-221` and `:48-54`.

**Problem.** Node sources are built per regime. At node `k > 0` they hold only the units that
followed regime `r` through visit `k − 1` (`survival/longitudinal.py:1496-1497`). Their death and
censoring `GridHazards` are evaluated at the regime's slot design `X_slot` (`:1503`, `:1512-1514`,
`:1520`). Only the visit jump of non-followers has an observed-design copy (`:1516-1519`). A unit
that deviates from every regime is in no node source after its deviation. A follower of one regime
is read at that regime's slot. The clocks need every unit, every segment and the observed design.

**Fix.** Section 3 should say that `ClockRows` is built by a new pass that predicts each cap-`K*`
fold model (`_CapFits.hazards`, `.visit`, `.censoring`, `:1343-1439`). Each unit is predicted by its
own held-out fold's model, at `nuisance.design(data, coded, seg.visit)` (the observed design
`_fit_cap` trains on, `:1347`), on the grid up to the last target time. Cost it: one `GridHazards`
per process over all segments, `O(rows · M)` time, with the memory bounded by blocks as
`_NodeSource` does. Add a unit test where a non-follower's death product differs between the slot
design and the observed design.

### 4. major: the within-time tie rules of 2.4 do not match the fit's δ-shifts

**Location.** `:156-162`.

**Problem.** The fit's at-risk sets are:
- **visit:** `stop − δ` on death exits only (`:1366`). A unit censored at `u` is at risk of a visit
  at `u`, and a unit that dies at `u` is not.
- **censoring:** `stop − δ` on any death or visit exit, and `entry − δ` (`:1384-1391`). A censoring
  at a visit time `u` belongs to the post-visit segment and reads the window `x_{k+1}`, and
  `jumps(..., closed=True)` (`_longitudinal_stream.py:151-152`) keeps that jump.
- **death:** no shift. A death at a visit time is in the pre-visit segment.

The table's "stopped at `u`" does not say whether `u`'s jump enters `through`, and "the window of
the segment the unit is in at `u`" is ambiguous at a visit time. A wrong choice breaks
predictability, or uses an at-risk set the fit did not train on. Finding 1 then says the reading
no longer has its level.

**Fix.** Give `before` and `through` per stop type:
- death clock, stopped by censoring at `u`: through `u`;
- censoring clock, stopped by death at `u`: before `u`;
- censoring clock, stopped by a visit at `u`: it continues into the next segment;
- visit clock, stopped by death at `u`: before `u`; stopped by censoring at `u`: through `u`.

Also give the window rule: the pre-visit `x_k` for death and visit jumps at `s_{k+1}`, and the
post-visit `x_{k+1}` for censoring at `s_{k+1}`. Add a unit test that reproduces the fit's own
at-risk masks, and two mutation tests (the censoring window off by one segment; the visit clock
through `u` on a death at `u`), each on a law with ties.

### 5. major: a declared retention is not `c_t = 1`

**Location.** `:128-130`.

**Problem.** At a declared node `censoring_observed` holds the declared retention
(`sequential.py:1664-1668`, from `divided_censoring_at`). That is an arbitrary probability, and
units are censored there. A tilted declaration is *estimated* from the sample
(`known_mechanism.py:559-581`; `sequential.py:1691-1712`, `declared=tilted`). Read as `c_t = 1`, a
unit censored at a declared node becomes a firing at hazard 0, which is a guaranteed
miscalibration.

**Fix.** At a divided declared node the censoring clock is not at risk. A censoring there stops
the clock before `t`, with `J = [0, G(t − 1)]`, which is valid because the stop is decided from the
observed past. A tilted node is read as fitted. "Every node declared" withholds the clock. Test
this with a declared node at retention 0.7 and a mutation that reads it as 1.

### 6. major: scope gap; end-of-study and repeated-outcome fits have a censoring model

**Location.** `:31-33`, `:62-63` and the 2.5 rows (`:190-191`).

**Problem.** scope.md covers "the censoring model for every TMLE in the family". Iterated-mean
`LTMLE`, `SDR` and `IPSI` usually run on an end-of-study outcome. The censoring factor is fitted
there on `uncensored before t` (`sequential.py:1536-1537`; event-free is trivial). Item 1 accepts
only survival and competing-risk fits, and 2.5 neither refuses nor reads the end-of-study case. On
a repeated outcome only the event clock is undefined. The censoring clock is well posed: no event
stops it.

**Fix.** Read the censoring clock on end-of-study and repeated-outcome fits, with the end of
follow-up as the only stop besides censoring, and narrow the repeated-outcome refusal to the event
clock. Add a size cell or a unit test on an end-of-study law. If the plan keeps the refusal, state
it in 2.5 with its reason.

### 7. major: LF6's censoring reading is not a size cell; `SurvivalCTMLE` selects its censoring model by the outcome

**Location.** `:252` (LF6) and `:35-37`.

**Problem.** `SurvivalCTMLE` selects `g2` terms per arm and horizon by the targeted outcome's
penalized risk. The reported mechanism is the last horizon's selection, read row by row at the
received level (`collaborative.py:1-20`, `:2406-2476`). A correct candidate library still yields a
`g2` that omits censoring covariates irrelevant to the outcome, by design. Then a censoring
rejection is a true finding, not a false alarm. Its candidates are also main-term pooled logistic
models with node indicators (`:946-966`), so "correct" has to hold inside that family. The event
clock reads `fit_hazards`' Super Learner initial fit (`:2036-2042`), as the plan says.

**Fix.** LF6 reads event-clock size only. Its censoring reading is descriptive and is labelled "the
last horizon's selected `g2`". The reading's text names the selection. Alternatively, build LF6's
law so that every censoring covariate also drives the outcome, and state that the selection then
keeps them. That condition is a P0 check, not an assumption.

## Minor

8. **SDR and IPSI read `fold_mechanisms` for no reason** (`:51-52`, `:134-135`, LF5 at `:253`).
   The draw's `mechanism` is the out-of-fold fit that "the result reports and what a held-out row
   divides by". `fold_mechanisms` are refits that serve the *training* rows
   (`estimator.py:9192-9208`; `sdr.py:433-446`). Read `mechanism.censoring_observed` on every
   estimator, and replace LF5 with a cell on a storage path that does differ (item 9).

9. **Storage paths and laws without a cell or test** (`:213-216`, `:264-266`).
   - The covariate path (`hazard_backward.fold_hazards`, `:1204-1283`, which stitches `observed`)
     differs from the baseline path (`fit_hazards` alone, `estimator.py:8912`). LF1 covers only
     the first, so give the baseline-path `LTMLE(hazard)` and `SurvivalDRTMLE` a size row or a
     witness test.
   - Pooled hazards (`hazard.py:1694-1704`) and pooled censoring (`sequential.py:1524-1529`,
     `:1683-1689`).
   - `joint_learner=` supplied censoring (`estimator.py:9153-9167`).
   - A multi-node treatment, where the `observed` array is read.
   - A `TimeToEvent` grid, where censoring at `g_t` lands at node `t + 1`.
   - Competing risks (`Σ_l λ_l`, `hazard.py:1374-1376`).
   - Clusters.

   At minimum, each path gets the "change one stored value, the reading changes" witness. Add one
   study cell, competing risks on a `TimeToEvent` grid, since that convention and the all-cause
   sum are result-determining.

10. **The local test with gaps and clusters** (`:168-171`, `:208-211`). Say that the studentized
    terms are the unit (or cluster) sums `Σ_g f_ig`, not the rows, and that the split is by cluster
    under `id=`. Settle the weights rule now, not "at implementation" (`:196`). Weights that are
    functions of baseline keep `E[w_i c_i] = E[w_i] w`. Time-varying node weights would not.

11. **M1 is not an implementation mutation** (`:230`, `:261`). The stored arrays are already at
    each unit's path, and no code path reads "the hazard at baseline `L`". The realistic
    implementation faults are reading a regime's level of `.hazards` instead of the observed level
    (or `observed`), and an off-by-one node in the at-risk mask. Make M1 the first, on a law with a
    treatment effect on the hazard. Keep the node-order swap as a unit-test mutation.

12. **The return type** (`:44-47`, Q1). The mapping is the right call. Two things remain to fix.
    - Fix the key set per family, with a withheld clock present and carrying its reason, so that
      a caller indexing `["survival"]` on an `SDR` fit gets a reason rather than a `KeyError`.
    - Rename the death clock: 2.4 calls it "death", and the key is `"survival"`.

    State the `Literal` change for `LocalCalibration.curve`, and the new instruments for
    `resolve(...)` and `evidence.md`.

## Nits

1. `:167`: "Gaps of one unit are independent under the null". Write "uncorrelated (martingale
   differences)"; see finding 2.
2. CO1 (`:260`): "true intensities on the grid" is not exact on a data-dependent grid. Use the true
   continuous compensator at each unit's own times, where the interval degenerates to the point
   PIT, so that CO1 reads the statistic alone.
3. `:42-43`: caps differ by regime. When they do, the reading describes the largest cap's fits,
   which only the regimes at that cap used. Say so in the caveat.
4. `:20-25`: Haslinger et al. (2010) uses `q = −log(1 − p)` with a uniform draw inside the step.
   Section 2.1's interval form is its expectation. Cite it as agreeing once it is read, but this
   blocks nothing.

## Remediation (rev 2, 2026-12-06)

| finding | outcome |
| --- | --- |
| 1 blocker | adopted: 2.1 rewritten (any filtration; blind to omissions and to CAR failure; the 100% claim withdrawn); new 2.3 per-step split test, in residual form (at a node the restarted PIT bins are the residual times a known vector, so one regression replaces ten); LF2, LF3, CF2, CF3, CF4 gate the per-step test; LF4 (LDq) and CF5 (CTn) gate the global test on errors it can see |
| 2 major | adopted: M2 dropped as a size control; unit sums justified by clusters and robustness, with no mutation control (2.3); "gaps not reset" is the visit mutation (M2) |
| 3 major | adopted: section 4, a new out-of-fold prediction pass at the observed design; non-follower test |
| 4 major | adopted: 2.5 tie table per stop type and window rule; mask test and two mutations |
| 5 major | adopted: 2.2, a declared divided node is not at risk, a censoring there stops the clock; tilted read as fitted; mutation |
| 6 major | adopted: end-of-study and repeated outcomes read the censoring clock; LF7 |
| 7 major | adopted: LF6 gates survival size only; censoring descriptive, its text names the selection |
| 8 minor | adopted: every estimator reads `mechanism.censoring_observed` |
| 9 minor | adopted: witness per path (section 5); LF5 is competing risks on a `TimeToEvent` grid |
| 10 minor | adopted: unit or cluster sums, split by cluster; weights rule settled in 2.6 |
| 11 minor | adopted: M1 reads a regime's level; node-order swap stays a unit-test mutation |
| 12 minor | adopted: fixed key sets with withheld entries; survival clock keeps the `"survival"` key; `Literal`, `form` and instruments stated |
| nits 1-4 | adopted (2.5 wording, CO1 compensator, cap caveat, Haslinger note) |
