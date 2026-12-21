# X151-F5 0.2.12 step 5c: adversarial review of the diagnosis (review 1)

2026-12-21. This reviews `diagnosis-5c.md` at `3de20f568bd`, which was written after the read. I
checked whether each correction is honest and whether any was tuned to the result. I fitted no
draws and ran no full `select`. Every number here is a cheap re-read of the committed records and
the diagnosis's own pickles, or a recomputation from them.

Inputs:

- `diagnosis-5c.md`, `probes/diag5c/`, `d2c_select.diff` and `out/` on this branch;
- `results.md` and `select.json` on `claude/x151-f5-v0212-read` (`db60fb8e`);
- `plan.md` rev 4.1, plan reviews 1-4, implementation reviews 1-2, `impl-notes.md`;
- `d2_select.py` at `66ac5ecad7b`;
- `guide/studies.md`, "Sizing";
- `tests/studies/sparse_arm_support.py` at library `0492aac8`.

My scripts are in `probes/review1/`.

## Verdict

**The correction is honest in substance, but not as disclosed. The route has one blocker the
diagnosis does not see.**

- **The selected shape does not depend on the corrections.** Under the registered bars the rule's
  fallback (fewest failures) is already **no term, weighted, b = 0** (`results.md`, step 1). Under
  the corrected bars it is the same candidate. It wins on (ii) either way, and it also wins when
  the owned clauses use the plug-in (section 3). The corrections decide only one thing: whether
  0.2.12 ships that candidate or returns to review. The diagnosis buries this, though it is the
  strongest argument it has.
- **No threshold moved, and every number I recomputed reproduces.** That covers the stratum
  counts and power, the B-1 plug-in and predictive values, the t/z table, and the step 7 family
  of 0.934 / 0.434 at 0.98 sizing and 0.815 / 0.343 at 0.90.
- **All four corrections loosen, and none tightens.** The diagnosis also overstates their textual
  basis:
  - C-1 contradicts the plan's literal text and two pre-outcome reviews.
  - C-3 omits two pre-outcome texts that point the other way.
  - C-4 misreads M2.
  - The corrected `select` itself **returned to review** (F_att) and chose **F_is 40**. The
    diagnosis reports F_att 24 and F_is 160 as if the rule kept them. Both are sound, but they are
    two more post-hoc calls, which makes six in all.
- **The blocker: the registered study's A0 mutation control cannot fire under the selected
  shape.** Step 7's verdict needs every mutation control to fire (`gates["mutations"]`). A0 is
  the κ = 0 replay, and κ = 0 is now the shipped shape. The forecast of 0.934 / 0.43 leaves this
  gate out. As declared, step 7 fails with certainty, or errors if 5e deletes the constant.

**Is it sound to ship by the corrected rule?** Yes for the shape, b and the floors, once B-1 and
B-2 below are fixed. The step 7 forecast also needs the sizing changes in M-3 before step 6.
Without them, step 7 is more likely to fail than to pass.

## 1. The four corrections, checked

### C-1. The width guard reads SE/SD, with the t quantile divided out

**What the pre-outcome texts say.**

- Plan 5.5, the guard's row: "point − 1.28·SE > 1.10. **It reads the width the user receives.**
  Under K0 at small c_fac it fails where the t term sits in the variance …: that width is real,
  so it counts." Rev 2 added this sentence in answer to plan review 1's M-1. M-1 had objected that
  the old guard was an SE ratio ("`half_width()` divides by the t quantile").
- Plan review 4, M4-1, defines the same phrase: "rank scopes in (ii) on **the width the user
  receives, mean(hi − lo)/(2·1.96·sd(ψ))**".
- Plan 5.6, M4-1, contrasts (ii) with the guard: "(ii) reads SE/SD with the t quantile divided out,
  so it cannot see the cap".
- Implementation review 1, m7, reviewed the width-ratio guard and corrected only its SE ("the
  width ratio's SE"). Nobody objected to the reading itself.
- On the other side stands only the exploratory `probes/sel2.py`, which divides out q(df). The
  plan's 6.4 statement that every candidate passes the bars rests on that probe.

So C-1 does not *restore* a definition. It replaces the written one with the probe's, and the
diagnosis's line "the harness then read 5.5's words … literally" concedes this. Its reading of
M-1's aim ("over-width in the variance, not the reference") is the argument rev 2 answered by
writing the width reading in.

**Would a reviewer who had not seen the outcome have made it? Partly.** A blind reviewer could see
from t_ν/1.96 alone that a 1.10 bar fails every correct t interval at ν ≤ 12; I reproduce the
table exactly. That is a design flaw anyone could find in advance. The fix a blind reviewer would
reach for is different, though: every failure of the registered guard is **identical across all
twelve candidates** (`results.md`: "holds on every candidate? yes"). A guard that no F5 candidate
can move cannot select among them, so its failures belong to their owners.

**Does it move a validity threshold? No.** 1.10 is a preference guard, and its threshold is
unchanged. Its statistic now omits the quantile, which loosens it by a factor of t_ν/1.96: 3.6% at
ν = 35 and 16% at ν = 9. The guard also becomes blind to width that the "every fit" scope puts
into the quantile (ct_equal100 1.42-1.58). Rule 3′ (b) and the scope rule's tie to "weighted"
catch it here, so nothing is lost on this run. That depends on both staying in place.

**Recomputed.** t_ν/1.96 is 1.154, 1.137, 1.123, 1.112, 1.102, 1.087, 1.064, 1.051 and 1.036 at
ν = 9, 10, 11, 12, 13, 15, 20, 25 and 35. That matches, apart from 1.087 against the diagnosis's
1.088 at ν = 15. The guard failures, the decomposition inputs and the SE/SD-only pass list all
match `diag_dev.json`.

### C-2. The stratum reads the registered study's population (1,514, not 366)

**What the texts say.**

- Plan 5.5: "supported fits with c_fac < F ≤ c_lab, pooled per group: 99% lower end < 0.935
  (`STRATUM_BAR`)". It names no cells.
- The registered study: `BANDS["stratum"]` = `STRATUM_CELLS` (L0.02/0.03/0.04/0.12_id,
  iid_equal100, ATT30_0.7/0.8/0.85_id), with the ATE for contrasts and EY1 and EY0 for arm means
  (`sparse_arm_support.py:500-509, 584-596`). Step 7 gates exactly this.
- Implementation review 1, M3: "Restrict the stratum to supported fits of clustered, non-control,
  cross-fit bar cells … **as `sel2.py` does**."
  - sel2 filters on the cell's role (`e["role"] == "bar"`), which gave n 3,064 pooled.
  - The harness used `d1.bar_readings()` (cell, estimand) pairs. That drops L0.03_id and the three
    ATT30 cells: 1,148 of the 1,514 fits.
  - So 366 was an implementation narrowing beyond M3's stated intent, not M3's request.
  - The diagnosis calls it carried over by accident. M3 did ask for a restriction, though, and the
    diagnosis should say so.

**Would a blind reviewer have made it? Yes.** Comparing the harness with the band step 7 gates is
an ordinary conformance check. M3's exclusion of controls is immaterial: iid_equal100 adds 1 fit
of 1,514 on dev and 1 of 1,491 on held (`probes/review1/strat2.py`).

**Does it move a threshold? No.** 0.935 is unchanged. The population gets four times larger, and
the added ATT30 cells cover well: dev contrasts rise from 0.945 to 0.953.

**Recomputed** (exact Clopper-Pearson, exact binomial power):

- Dev, none: contrasts 1443/1514, lower end 0.9373; arm means 1477/1546, 0.9401.
- Held: 1433/1491, 0.9463; 1460/1523, 0.9437.
- 366 at a true 0.95 passes with probability 0.076. 1,514 passes with 0.451, and 17,000 with
  ≈ 1.000. The table matches.

**What the diagnosis should add.**

- No term passes the dev stratum by **0.0023**. At n 1,514, a true 0.95 still fails this bar more
  than half the time. The dev pass is a narrow margin, not a demonstration.
- The diagnosis should say this next to its K1 2.42 fallback (dev 0.9395).
- It should drop "kept because it keeps F at 20". That is an outcome-aware reason. The registered
  definition is reason enough.

### C-3. B-1 uses plan 6.2's plug-in, not the predictive form

**What the texts say.**

- **For C-3:**
  - Plan 6.2 writes the formula: "P(CP99 lower ≥ 0.92 | coverage) × Φ((r − 0.92)/(sd(r)·√(n/N)) −
    2.576)".
  - Plan 5.6 (b) says "dev plug-in pass probability".
  - The guide's Sizing section: "extend the pilot of any arm whose **plug-in** pass probability is
    below 0.90".
  - The harness's own docstring at `d2_select.py:1824` reads "B-1's plug-in: P(CP99 lower ≥ 0.92 |
    coverage) × … (6.2)", while the code calls `p_coverage` and `p_ratio`. That makes this a plain
    code-against-docstring bug, which is the strongest support for C-3. The diagnosis does not
    cite it.
- **Against C-3, written before the outcome:**
  - Plan review 1, B-1, the review that created B-1: "a dev **predictive** pass probability of at
    least 0.90 … (`p_coverage`, `p_ratio`)".
  - Implementation review 2 agreed to the predictive form for the owned clauses. It called that
    "the formula plan 5.5 asks for ('the same formula as the gated readings')". So it believed the
    gated readings were predictive.
  - The diagnosis cites neither.

**Would a blind reviewer have made it? Probably.** The operative plan text and the docstring agree
with each other, and both disagree with the code.

**But C-3 is applied unevenly.** Plan 5.5 says each owned clause uses "the same formula as the
gated readings (6.2)". If the gated readings now take the plug-in, the owned clauses must take it
too. The diagnosis keeps them predictive.

I recomputed the owned clauses with the plug-in (`probes/review1/owned.py`, `ownc.py`).

- **H reds are the same on every candidate:**
  - I6's minimum clause rises from 0.683 to 0.896, still under 0.90.
  - I9 falls from 0.252 to 0.153.
  - I7 stays cleared.
- **I1 and I3 on block C:** the only change is that K0 1.21 now clears I1 at J 21-39. It then ties
  no term on (i) with 2, and no term still wins on (ii).
- **I5:** I did not recompute it. Its per-candidate clause values are not stored in `select.json`.
- **The pick does not change.**

**Does it move a threshold? No.** 0.90 is unchanged. The plug-in is never smaller than the
predictive form when the point clears the bar, so this loosens B-1.

**Recomputed.**

- The B-1 rows match `diag_dev.json`. For example, A3_ATT ATT[1 vs 0] at 2,000 reads plug-in 0.643
  and predictive 0.485, with a plug-in N of 3,600.
- Pooled dev + held for A3_ATT ATT[1 vs 0] gives coverage 0.9442 and r 0.9701 ± 0.0205.
  - The plug-in reaches 0.90 at N 3,200, 0.95 at 3,600 and 0.98 at 4,400.
  - The predictive form reaches 0.90 only at 8,400. It reaches **0.95 at 17,200**, past N_max. At
    12,000 it reads 0.931.

**What C-3 leaves unpriced.** The diagnosis says 5.7's extended pilots answer the pilot's
uncertainty. They do so only where a *held plug-in* is under 0.90 (5.7). A reading that clears the
plug-in on dev and held is never re-piloted, and its uncertainty goes straight into step 7. This is
why the predictive family reads 0.43 (M-3).

### C-4. H readings unread only because the label covers their fits

**What the texts say.** The diagnosis says that "M2/m4-1 … was written for cap stops". m4-1 was.
Implementation review 1, M2, was wider: "Collect **every validity band with n < 200** into
`unread` … When either list is non-empty, mark every candidate ineligible". Plan 5.4 reads: "A
reading with fewer than 200 supported fits is unread: listed with its n, never a pass."

**Would a blind reviewer have made it? Yes, on the argument.** The interval claim on a labelled fit
is the label itself, and there is no interval to validate. That argument is sound. The diagnosis's
reading of M2's history is not.

**The hunk is broader than its rationale.** `d2c_select.diff` drops every unread entry starting
with `"H "`, whatever its cause. Two things follow:

- The six readings are exactly I6's, I7's and I9's cells (cc_design_ii_j2, la_L1_1000 P-ok2,
  oat_kappa_cubic). Their owned clauses read all 600 fits, which ship labelled at F_is 160.
- **I7 counts as "cleared" on 600 fits, of which 141 ship supported.** All candidates share it, so
  the ranking holds. But "I7 cleared in 0.2.12" is a claim about intervals that users mostly will
  not get.

**Does it move a threshold? No.** It narrows a rule.

## 2. Blockers

**B-1. The A0 mutation control cannot fire under κ = 0.**

- `sparse_arm_support.MUTATIONS["A0"]` replays `CLUSTER_ARM_ALLOWANCE=0.0` (`:917`). It "fires"
  when the stratum fails 0.935 (`:1764-1768`). The verdict needs `gates["mutations"] =
  all(r["fires"])` (`:1706`).
- With no clustered term shipped, A0's replay is the shipped interval. The stratum gate needs it
  to pass, and the mutation gate needs it to fail.
- With R1s alone it already would not fire. On dev, today's shape with κ = 0 is close to the
  "none" candidate: lower end 0.937, which passes at 17,000 fits with probability ≈ 1.
- So route (b) has the same problem.
- Neither the plan nor the diagnosis mentions A0. The step 7 forecast leaves out the mutation gate.

*Fix, before the step 6 declaration:*

- Replace A0 with a control that can still fail under the shipped rule. One option is the `raw`
  replay, which has neither R1s nor a clustered term. Another is a replay with m = 1 on stratum
  fits.
- Pick it by a cheap re-read of S′'s replayed variants on dev and held. Declare it only once its
  firing probability at the registered stratum n is at least 0.90.
- Per CLAUDE.md, a term that can vanish needs a deliberate-mutation control that fails when it is
  wrong. If 5e removes `CLUSTER_ARM_ALLOWANCE`, the study's replay table must change in the same
  PR.

**B-2. The corrected rule did not output the constants the diagnosis reports.** This is a
disclosure blocker for the card.

- `select_c_summary.json` reads `chosen_by: "return to review: F_att: no grid value passes"` and
  `F_is: 40`.
- The diagnosis does disclose the F_att call (3.2, 6) and the F_is held failure. But its verdict
  says "The rule then picks … F, F_att, F_is and k stay at 20, 24, 160 and 20", and that is not
  what the rule did.
- It also says the two further harness fixes "change no outcome here". The F_att monotone fix does
  change the outcome: the diagnosis itself says it "would select 20". F_att 24 then rests on the
  sub-band [20, 24). That sub-band is not a registered bar, and its lower ends are 0.909-0.911.
- F_is 40 failed held (A3 SE/SD 0.874). Plan 5.7 says "a held failure of a dev-passed validity
  bar returns the plan to review". This review is that return.

I agree with both conclusions. Each keeps today's claim, and widening a claim needs positive
evidence. But they are post-hoc calls 5 and 6, and they are not rule outputs.

*Fix:*

- Rewrite the verdict and 4's table to list six post-hoc departures: C-1 to C-4, F_att and F_is.
- State that the rule, as corrected, returned to review on F_att and chose F_is 40 on dev.
- Encode F_att 24 and F_is 160 as declared inputs in the rule v3 harness. Otherwise the official
  re-read will print F_att 20 (with the monotone fix) or F_is 40, which is not what ships.

## 3. Majors

**M-1. Relabel C-1 as a redefinition, and route the width it hides.**

- The diagnosis calls SE/SD 1.08-1.13 at coverage 0.96-0.98 "genuine conservative width". On dev
  that overstates it: these readings were picked *because* they were extreme. Held regresses them:

  | reading (none) | dev SE/SD, coverage | held SE/SD, coverage | width (with t), dev / held |
  | --- | --- | --- | --- |
  | L0.04_id ATE | 1.100, 0.972 | 0.996, 0.942 | 1.141 / 1.033 |
  | SATT0.01_3 ATE | 1.095, 0.975 | 1.027, 0.971 | 1.153 / 1.082 |
  | SATT0.02_3 ATT | 1.128, 0.981 | 1.073, 0.959 | 1.169 / 1.112 |
  | W_heavy_cl ATE | 1.077, 0.980 | 1.041, 0.975 | 1.248 / 1.212 |
  | W_heavy_cl EY0 | 1.097, 0.983 | 1.021, 0.970 | 1.273 / 1.190 |

- **Persistent:**
  - W_heavy_cl's quantile: width 1.19-1.27 and coverage 0.97-0.98 on both blocks. This is F1's
    few-cluster df ≈ 10.7 on a weighted cluster design.
  - SATT0.02_3 ATT and SATT0.01_3 ATE, at about 1.06-1.10 pooled. This is R1s's level calibration
    (base 0.951 → 1.073 on SATT0.01_3).
- **Not persistent:** L0.04_id ATE, the reading that splits K0 2.42 from the rest under C-1. It is
  noise (dev 1.100, held 0.996).
- None of this is a validity defect. As a conservative cost for 0.2.12 it is acceptable. But it is
  real width that users receive, and the guard was written to see exactly this.

*Fix:*

- Call C-1 what it is: the guard is redefined because every registered-guard failure holds on all
  candidates, so the guard cannot rank F5's candidates.
- Keep the registered width guard reported per candidate in `select.json`.
- File W_heavy_cl's quantile width under the few-cluster df owner.
- File the SATT steep-tail over-width under X151-F18 (R1s level). Neither should be called an
  artefact.

**M-2. Disclose C-3's conflicting texts, and apply it to the owned clauses too.** Quote plan
review 1's B-1 and implementation review 2. Cite the `_plugin` docstring as the evidence of a bug.
Switch the owned clauses to the 6.2 plug-in, as 5.5's "same formula" requires, and report that the
pick is unchanged (section 1). If the predictive form is kept for owned clauses on purpose, write
that down as a deliberate asymmetry with its reason: plug-in is too lenient for upper clauses at
n = 600.

**M-3. The step 7 forecast is weak, and step 6 needs more than "size each reading to 0.98".**

- The honest figure is the predictive one: **0.434 pooled, 0.035 on held alone**. The 0.934
  plug-in assumes that the pilot points are true.
- The binding readings, at the diagnosis's 0.98 plug-in sizing:
  - A3_ATT ATT[1 vs 0], predictive 0.80 at N 4,400;
  - A3_ATT ATT[2 vs 0], 0.86;
  - ladder_n4000 EY1 and ATE, 0.89-0.90.
- Sized by the **predictive** form to 0.95 per reading (`probes/review1/fam_pred.py`), the family
  rises to **0.64**, at 27,600 added draws (13,600 for the 0.98 plug-in sizing).
  - A3_ATT ATT[1 vs 0] tops out at 0.931, at N_max 12,000.
  - Sizing to 0.99 gives 0.78 at about 60,000 added draws, which is out of budget.
- **These figures still leave out the other study gates:** mutations (B-1), rule 3′, bands, the
  ATT pool and implementation.

*Fix, before step 6:*

1. Run 5.7's fresh pilots first. Size each gated reading by the **predictive** form on held plus
   fresh draws, to at least 0.95, capped at N_max. File the plug-in as the guide's standard and the
   predictive figure as the decision number.
2. **A3_ATT ATT[1 vs 0]**:
   - SE/SD 0.970 on both blocks, pooled 0.970 ± 0.020. This is a consistent 3% SE shortfall.
   - Either register it at N_max 12,000 (predictive 0.93 pooled, about 6.7 core-h at 2 s), or
     move it to reported.
   - F18 step 7 makes the choice ("gated if multi-arm ATT is supported, else reported"), and it
     needs an owner card. The diagnosis leaves it with "no owner card".
3. Cost the predictive sizing against 5.6 (d)'s 2× bound before declaring.
4. Read the fresh pilots under the predictive form as well. Otherwise 5.7's trigger, the plug-in
   below 0.90, will not re-pilot near-bar readings such as ladder_n4000.

## 4. Should-fix

- **S-1.** Lead the verdict and the card with the fact that the corrected and registered rules
  pick the same candidate. State that every correction loosens and that none tightens. The one
  tightening fix found, `_att_pool`'s band clause, changes nothing here; say so next to it.
- **S-2.** Restrict C-4's hunk to unread H readings whose n < 200 comes from `lab == 1` at F_is.
  Assert that no H cap stop exists. In the I7 entry, note that 459 of its 600 fits ship labelled.
- **S-3.** The k re-read (failures 2/1/0/0), D7 and the (d) ratio in `select_c_summary.json` ran
  at the run's final constants, F_is 40. Re-read them at F_is 160 in the official re-read.
- **S-4.** The diagnosis's 0.934 / 0.43 comes from an uncommitted variant of `fam.py` that reads a
  `TGT` target. The committed `fam.py` sizes to 0.90 only. Commit the variant: `fam2.py` in
  `<scratch>/diag5c/`.
- **S-5.** Report the width table as pooled dev + held (M-1), not as dev extremes.
- **S-6. ATT30_0.6_noid EY0 → X151-F18.** The routing is sound:
  - F5's share is 0.0013 against a deficit of about 0.04. Every candidate and today's constants
    read 0.927, and known g reads 0.926.
  - S-6 was written for over-width reds. Say that it is being extended to an under-width held
    failure.
  - Because known g also under-covers, the cause is the IC SE on that law, not R1s. F18 owns it
    only as the study's owner.
  - **It does not threaten F18's registered run.** The study gates only ATT30_0.6_noid's ATT
    (`CALIBRATION`), which reads 0.997 on held. Rule 4′ files EY0 only if its point is below 0.92,
    and held reads 0.932.
  - List it in F18's held forecast as a reported reading.
  - The diagnosis's "0.8 gaps expected among 140 pairs" is right to order of magnitude: two-sided
    0.97, one-sided 0.49.
- **S-7.** Held block C is partial: 144 C-c units from `equal10_share:plain:j8` on are
  cap-stopped. List the held C bands that are unread. "The held block agrees" does not cover them.
- **S-8.** Under C-1 the guard cannot see the "every fit" scope's width (M4-1's mechanism). State
  that the scope rule's tie to "weighted fits only" and rule 3′ (b) must stay, because the guard no
  longer backs them.

## 5. The other questions in the brief

- **Do the held reads agree?** Yes, at the selected constants, where both blocks were read:
  - one validity failure, ATT30_0.6_noid EY0 (S-6);
  - the stratum at 0.946 and 0.944;
  - no SE/SD-guard failure;
  - every B-1 reading sized within N_max by the plug-in.
  The held block has now been read at least five times (this review included), so this is weak
  evidence. Only the fresh pilots and step 7 are independent.
- **Are the floors right? Yes.**
  - F = 20: F 15 fails the near-floor bands and the stratum.
  - F_att = 24 is today's claim. Widening it to 20 needs evidence that the [20, 24) fits
    (n ≈ 350, lower end 0.909-0.911) do not give.
  - F_is = 160 is today's claim. Rung 40 fails held on three-arm in-sample arms, and rung 20 fails
    dev.
  - Each keeps today's claim, so none is tuned toward a wider claim. They are post-hoc calls,
    though (B-2).
- **The routing of ATT30_0.6_noid EY0** is sound, and it does not threaten F18's registered run
  (S-6).

## Scripts

`probes/review1/`, run from the library worktree with `PYTHONPATH=src:.`:

- `strat2.py`: the registered stratum per cell, dev and held, for none, K1 2.42 and K0 2.42 (C-2).
- `owned.py`, `ownc.py`: the owned clauses under the 6.2 plug-in against the predictive form, for H
  and block C (C-3, M-2).
- `b1.py`: the B-1 recomputations and A3_ATT's pooled sizing (C-3, M-3).
- `fam_pred.py`: the step 7 family, sized by the predictive form (M-3).
- `chk1.py`: the t/z table, the stratum power and the stratum lower ends.

## Remediation (2026-12-21, after Eric's "Corrected rule on the same draws")

| id | disposition | where |
| --- | --- | --- |
| B-1 | **Open, routed to step 6.** A0 cannot fire under κ = 0. 5e keeps `CLUSTER_ARM_ALLOWANCE` (set to 0.0), so the replay table still runs. The step 6 declaration replaces A0 with a control picked by a cheap re-read of S′'s replayed variants, firing with probability at least 0.90 at the registered stratum n. Until then the step 7 forecast excludes the mutation gate | `diagnosis-5c.md` 8; `impl-notes.md` (5e) |
| B-2 | **Fixed.** The verdict and section 4 list six post-hoc departures D-1 to D-6. They state that the corrected rule returned to review on F_att and chose F_is 40. Rule v3 declares F_att 24 and F_is 160 as inputs (`F_ATT_DECLARED`, `F_IS_DECLARED`) and prints the floor step's own output beside them (`floors_by_rule`) | `diagnosis-5c.md` verdict, 3.2, 4; `d2_select.py`; `results-v3.md` |
| M-1 | **Fixed.** C-1 is restated as a redefinition (D-1), justified by the guard failing identically on every candidate. The registered width guard is reported per candidate (`width_guard_registered`). W_heavy_cl's quantile width is filed under the few-cluster df owner, and the SATT steep-tail width under X151-F18, as owned over-width reds | `diagnosis-5c.md` 2.1, 4 |
| M-2 | **Fixed.** D-3 cites plan review 1's B-1, implementation review 2 and the `_plugin` docstring bug. Rule v3 moves the owned clauses to the plug-in (`clause_forecast`), and the pick is unchanged | `diagnosis-5c.md` 2.3, 4; `d2_select.py`; `results-v3.md` |
| M-3 | **Fixed in the plan text; acted on in the pilots brief.** The predictive figure is the decision number. Step 6 sizes by the predictive form on held plus fresh draws to at least 0.95. The fresh pilots are read under both forms. A3_ATT is reported with its 3% shortfall (Eric, 2026-12-21 16:06Z), a stated limit for three-arm ATT contrasts | `diagnosis-5c.md` 2.3, 5, 6; `pilots-brief.md` |
| S-1 | Fixed: the verdict leads with "the registered and corrected rules pick the same candidate". Every departure loosens or keeps today's claim, and the one tightening fix (`_att_pool`'s band clause) changes nothing here | `diagnosis-5c.md` verdict, 4 |
| S-2 | Fixed: D-4 is restricted to readings where n plus the labelled fits reaches 200 (`unread_labelled`). `select` refuses to run on any H cap stop. I7's 459 of 600 labelled fits are stated | `d2_select.py` `_owned`, `select`; `diagnosis-5c.md` 2.4 |
| S-3 | Fixed: the k re-read, D7 and (d) are re-read at F_is 160 in the official re-read | `results-v3.md` |
| S-4 | Fixed: `probes/diag5c/fam2.py` is committed | `probes/diag5c/fam2.py` |
| S-5 | Fixed: the width table is reported dev against held, with persistence called per reading | `diagnosis-5c.md` 2.1 |
| S-6 | Fixed: the extension of S-6 to an under-width held failure is stated, with the IC-SE cause, the ATT gate's 0.997, and the 0.97 / 0.49 chance figures | `diagnosis-5c.md` 2.4 |
| S-7 | Fixed: the 12 held C-c cells at about half their draws are listed. No held C band is wholly unread | `diagnosis-5c.md` 4 |
| S-8 | Fixed: the scope rule's tie to "weighted fits only" and rule 3′ (b) are stated as required under D-1 | `diagnosis-5c.md` 2.1 |
