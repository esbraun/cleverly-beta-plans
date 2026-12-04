# X130 Part A3 plan review 3 (rev A3-5, cell B restart)

**Verdict: fix first, then run.** The fixes are declarations, plus at most one arm line in
`design.py`. They take about an hour and need no new screening. The restart is mechanically
sound:
- cell C's code paths, arms and blocks are untouched;
- the new stream and blocks collide with nothing;
- the restart pushes to its own results branch;
- the stop rule and the predictive numbers check out.

Two things must be settled before launch, because each changes what the run is declared to
show:

- **M1.** P-ok3 is the basis-only reference in all but name. With it, every cell B witness
  carries the law's outcome class, so B2 no longer tests a flexible-outcome binary pipeline. Of
  the two declared fixes, the stronger one adds the non-oracle reserve as a co-witness.
- **M2.** P-ok3's real-law SE ratio is short (0.894 [0.845, 0.945]). Its SE-ratio count in S6
  therefore means something different from a false alarm. Declare now how S6 treats it.

Counts: 0 B, 2 M, 5 m, 3 N.

Evidence I recomputed or checked first-hand:
- `analyze_entry.py` over both screen files reproduces the plan's table exactly.
- A paired comparison of P-ok3 and the reserve on the same 600 draws (seeds 9,700,000 + j).
- `summarize.py`, `design.py`, `core.py` and `run.py` at `4f5ad21`.
- Stage 0's `summary_stage0.txt` at `47557b1`.
- The Jeffreys predictive values, by `scipy.stats.betabinom`.

No simulation probe was needed (about 1 CPU-minute in all).

## Findings

### M1. P-ok3 is effectively P-qg's outcome learner, so cell B loses its flexible-outcome witness (question 1)

**What the screen files show** (paired, 600 draws, L2, `n = 4000`):

| pipeline | outcome RMSE `Q1` / `Q0` | propensity RMSE | bias (SD) | SE ratio | `r2` (SD) |
| --- | --- | --- | --- | --- | --- |
| reserve: P-ok's SL, early-stopped booster | 0.061 / 0.059 | 0.100 | +0.063 [-0.017, +0.143] | 0.979 [0.923, 1.037] | +0.091 |
| P-ok3: P-ok's SL plus basis, 100-round booster | 0.030 / 0.023 | 0.115 | +0.008 [-0.072, +0.088] | 0.894 [0.845, 0.945] | +0.032 |
| basis only, 100-round booster (60 draws) | about the same as P-ok3 | 0.114 | -0.100 [-0.353, +0.153] | 0.974 | +0.003 |

- Adding the basis member halves the outcome error, to the basis-only level.
- P-ok3 minus basis-only is +0.032 ± 0.008 SD (the plan's own paired figure).
- The Super Learner is in effect selecting the basis member.

Section 7.4 rejects the basis-only reference because it "duplicates P-qg's outcome learner, so it
adds no flexible-outcome case". On these numbers, the same sentence applies to P-ok3.

**Is it gaming?** Not in the guide's sense:
- the law, the bands and the caps are unchanged;
- no oracle is substituted into the readout;
- entry and the pilot run on fresh draws.

But the witness was chosen as the candidate most likely to pass. It passes by carrying the outcome
class of the law that generated the data. The ticket in a library is legitimate, since a careful
user could include a correct parametric member. What it does is change what B2 certifies.

**Does cell B still test something unlike P-qg?** Only on the propensity side.

| witness | outcome | propensity error |
| --- | --- | --- |
| B3 (P-qg) | correct class | systematic: main terms miss the W4 step |
| B2 (P-ok3) | correct class | flexible: the booster misses the logistic-linear tails, RMSE 0.115 |

These are different error shapes, and both are worth a false-alarm check. In both, though, double
robustness holds because the outcome is right. Neither is the realistic case the false-alarm claim
is about: a flexible outcome and a flexible propensity, each imperfect, with a small rate-product
remainder. Stage 0 showed that P-ok2 is not a valid pipeline on L2 at `n = 4000`. Under rev A3-5,
the binary type has no gated non-oracle witness.

**The reserve is a better non-oracle witness than the plan says.** Section 7.4 calls its
`R = 2000` entry "marginal". At `R = 600` its bias interval half-width is 0.080. At `R = 2000` the
half-width would be about 0.044:

- If the mean stays at +0.063, the expected interval is about [+0.02, +0.11], well inside 0.20.
- Entry fails only if the true bias is above about 0.156, 2.3 of the current standard errors above
  the estimate.
- Its coverage interval, about [0.914, 0.940] at `R = 2000`, is safe.
- Its SE ratio, 0.979, is in the band and close to 1. That matters for M2.

"Its bias would grow at larger `n`" concerns the later study, not this cell, which is already at
`n = 4000`. Its per-sample false-alarm risk is real: a remainder of 0.09 SD sits between P-ok3's
and P-ok2's on L1. P-ok2 had 0 of 10 confident fails in cell C at +0.116 entry bias, so that risk
is acceptable.

**Fix (declare before launch, one of):**

- **(a) Preferred.** Declare the reserve as a second B2 witness:
  - pipeline P-ok4: P-ok's SL with the early-stopped booster;
  - in stage 0b, its own entry block at `R = 2000` and 10 samples, under the same stop rule;
  - in the pilot, 30 samples under the same cap of 2.

  B2 passes only if both witnesses pass. P-ok3 then certifies "no false alarm when the outcome is
  right and the propensity is a mis-shaped booster", and the reserve certifies the flexible-flexible
  case.

  Cost: the screen times are 9.5 s against 6.4 s per fit, so about 1.5 times P-ok3's arm cost.
  That is roughly 5 CPU-h for stage 0b and a similar amount for the pilot arm.

  Pass probability: the binary type falls from 0.66 to roughly 0.5 after a clean stage 0b. Both
  witnesses' Jeffreys values are near 0.8, and their failures are correlated through the shared
  plasmode. Declare the honest number.

- **(b) Minimum.** Run the reserve in stage 0b only, printed and ungated. Narrow the binary
  claim in section 6 and in any later write-up to: "B2: no false alarm for a pipeline whose outcome
  library contains the law's class; the flexible-outcome binary case is untested (P-ok2 invalid on
  L2 at `n = 4000`; reserve printed only)."

Under either option, record each P-ok3 sample's SL weights, or at least the basis member's
weight. Then "P-ok3 is basis-dominated" is a recorded fact rather than an inference from RMSE.

Whatever is chosen, do not drop P-ok3 for the reserve without a stage 0b reading. Under red-cell
procedure, the witness change after stage 0 is already one decision. A second swap after another
look would be a selection loop.

### M2. A short-SE witness is not a clean SE-ratio false-alarm witness for S6 (question 3)

S6 counts B2's SE-ratio confident fails against the cap of 2 of 30. The basis for this
(`fa()`'s `se_ratio_within_cap`) is that the witness's real-law SE is valid, so a confident flag is
a false alarm.

P-ok3's real-law SE ratio is 0.894 [0.845, 0.945]:
- the interval lies wholly below 1 and crosses the band's lower edge, 0.85;
- the plasmode tracks it, since P-ok2's ten cell B samples read 0.847 to 0.939 against a real 0.887.

So a confident SE-ratio fail on P-ok3 (a per-sample upper end below 0.85) would not show that S6
false-alarms. It could be a correct detection of a genuinely short SE. Counting it against S6
penalizes correct behaviour. Counting none is weak evidence for the opposite: it shows only that
the readout does not over-flag a pipeline whose SE is borderline.

**Practical risk is small.** In P-ok2's samples, each reading's upper end was at least 0.916, and
the sample-to-sample spread was about 0.03. A confident fail needs a reading near 0.79 or lower.
The chance of more than 2 of 30 is well under 5%, so this does not threaten the 0.66.

**The issue is what S6 is declared to show.** Fix: declare one rule, before launch:

> S6 counts a witness's SE-ratio confident fails only if that witness's entry SE-ratio interval
> lies inside (0.85, 1.15). Otherwise the witness's SE-ratio count is printed, not gated, and S6's
> claim names which witnesses it rests on.

At `R = 2000`, P-ok3's entry interval will be about ±0.03 around 0.89, so it probably enters S6.
The rule still matters if its interval lands lower.

Note that every current binary witness is short. P-qg's L2 entry SE ratios are 0.935 and 0.925,
both wholly below 1. So S6's binary false-alarm evidence is about SE ratios near 0.9, not near 1.
Under option (a) of M1, the reserve's 0.979 would give S6 its only near-1 binary witness. That is
a second reason to prefer (a).

## Questions

**(1) Legitimate witness?** Yes, as a witness of the narrower kind M1 describes. It is not the
flexible-outcome witness it replaced, and its claim must say so.

**(2) Choosing the witness after stage 0.** This is acceptable:
- the candidates were screened on seeds no design stream uses (9,600,000 and 9,700,000);
- entry runs on a fresh stream (a3-stage0b at 9,400,000);
- the pilot uses a fresh block (`B-ok3`, 8,000);
- the bands and caps are unchanged.

Two caveats:
- The entry gate gives little protection here. For P-ok3 at `R = 2000`, the expected bias interval
  is about [-0.04, +0.05] and the coverage interval about [0.906, 0.930], so entry is near certain.
  The real protection is the fresh pilot draws and the unchanged caps.
- The choice went in the easier direction. Record it as a red-cell change, with what changed and
  why, and keep P-ok2's L2 entry failure in the record as a finding: the flexible booster-propensity
  pipeline is biased by +0.16 SD on L2 at `n = 4000`.

**(3) SE ratio about 0.89 under S6.** See M2: the practical risk is low, but declare the rule.

**(4) Stop rule, pass probabilities, cell C.**
- **Stop rule.** It fails if entry fails or if at least 2 of 10 samples are confident fails, with
  stage 0's P-qg entries kept. This is the same rule as stage 0, applied to the new witness, and is
  sound.
- **Pass probabilities.** I verified the Jeffreys predictive values:

  | samples observed | B2 predictive |
  | --- | --- |
  | 0 of 10 | 0.805 |
  | 1 of 10 | 0.400 |
  | 0 of 20, pooled with P-ok2 | 0.913 |
  | 1 of 20, pooled with P-ok2 | 0.659 |

  The binary type's 0.66 is the product of B2's 0.81 with the other gates' values.
- **Cell C.** It is untouched:
  - `PILOT`'s C arms and blocks are unchanged;
  - `decisions()` replaces only B's decision with stage 0b's;
  - `pilot --cells B` filters arms by cell;
  - `summarize --cells B` builds only B1 to B5 and c1_B;
  - `RESULTS_BRANCH` keeps the restart off cell C's branch.

## Minor

- **m1. Stale S6 text.** Section 6's S6 conditions (line 976) still say "P-ok2's SE-ratio
  confident fails stay within the G2 and B2 caps". The B2 witness is now P-ok3, and P-ok4 too if
  M1(a) is taken.
- **m2. The pooled predictive row.** The pooled row (0.91 and 0.74) pools P-ok2's ten cell B
  samples with P-ok3's. They are different pipelines. P-ok3's real-law bias is much smaller, so
  pooling is probably conservative for bias, but it is not the same rate. Label it as indicative,
  and add the 1-of-20 row (B2 0.66). Otherwise the table shows only the favourable pooled case.
- **m3. The "marginal" label.** Section 7.4's "marginal" for the reserve's `R = 2000` entry is
  not supported (M1). Correct it whatever option is chosen. Otherwise the record misstates why the
  reserve was not declared.
- **m4. Merging S6 across branches.** Combining the two branches for S6 is a manual step in the
  brief ("the thread combines the two branches"). Declare the command now, for example
  `summarize` over both results folders. Then S6 is computed by code and not by hand.
- **m5. The SL weights.** P-ok3's SL weights are not recorded in the sample records (M1).
  Recording the basis member's weight costs nothing at run time.

## Notes

- **N1. What stage 0b counts.** Stage 0b's confident-fail count uses bias and coverage only, as
  stage 0 did. SE-ratio fails do not stop the run. That is consistent with M2's view that the SE
  side belongs to S6.
- **N2. Seed streams.** The screen seeds (9,600,000 and 9,700,000), stage 0b (9,400,000, with
  blocks 0 and 10,000) and the pilot block `B-ok3` (8,000) are disjoint from each other and from
  every earlier block.
- **N3. Fit time.** P-ok3's fit time (2.7 s serial, against P-ok2's 2.68 s) and the brief's cost
  estimates (about 3.5 and 9 CPU-h) are consistent with the screen timings.

## Remediation (rev A3-6, 2026-12-02)

Every finding is adopted in `plan-A3.md` rev A3-6. None is rebutted. The code is in `a3-pilot/`,
and the brief is `runner-brief-A3-cellB-restart.md`.

| finding | disposition | where in A3-6, and the evidence |
| --- | --- | --- |
| M1 | Adopted, option (a) | **The new witness.** The reserve is declared as **P-ok4**: P-ok's Super Learner with the early-stopped depth-2 booster, the same learners as the screen's `sl_hgb2_es` (equal estimate on a check draw). It is the second gated B2 witness, the flexible-outcome one (section 6, Pipelines). **Blocks.** In stage 0b each witness has its own blocks: P-ok3 `e0b-B-ok3` (0) and `s0b-B-ok3` (10,000); P-ok4 `e0b-B-ok4` (20,000) and `s0b-B-ok4` (30,000), all in stream `a3-stage0b`. In the pilot they are `B-ok3` (8,000) and `B-ok4` (9,000) in `a3-pilot`. **Stop rule.** Each witness has its own: entry, then 2 or more of 10 confident fails. Cell B runs if stage 0's P-qg entries stand and at least one witness is GO. A stopped witness's arm does not run and is not replaced, and B2's claim narrows to the other witness. B2 holds only if every witness that ran holds under the cap of 2 of 30. **Weights.** Every Super Learner fit records its weights, averaged over folds: per entry draw, and per sample for the user fit and the refits' mean. They are printed with B2. In the smoke, P-ok3's basis member took 0.86 to 0.96 of the weight. **Pass probability.** The binary type is 0.53 after a clean stage 0b, with both witnesses at 0 of 10 taken as independent; positive association raises it toward 0.66. It is 0.26 with one witness at 1 of 10, and 0.66 if one witness stopped (narrowed claim). Assumed and pessimistic rates give 0.81 and 0.44. **Cost.** About 7.1 CPU-h for stage 0b and 16.3 for cell B's arms, about 23.5 in all, at serial fit times of 2.79 s for P-ok4 against 2.63 s for P-ok2. The screen's 9.5 s was contention. |
| M2 | Adopted | **The S6 entry rule** (section 6, S6; `design.S6_COUNTS`; `summarize.pilot`). A witness's SE-ratio count enters S6 only if its entry SE-ratio interval lies inside (0.85, 1.15). Otherwise it is printed, and S6's summary lists the counts it rests on (`rests_on`, `counted`, `printed_only`). **Current status.** From recorded entries, P-ok2 on L1, P-qg on L1 and P-qg on L2 count. P-ok3 and P-ok4 are decided by their stage 0b entries. The plan notes that P-ok4 is S6's only binary witness near 1. |
| Red-cell record and no further swap | Adopted | **The record** sits in section 6, after the stage 0 result: diagnosis (a design bug: the witness was invalid on the real law), route (a fresh declaration), what changed and why, and what did not. **The finding** is kept: P-ok2 biased by +0.16 SD on L2 at `n = 4000`. It is reported in the docs claims (section 9). **No swap.** No witness is added, dropped or replaced without a stage 0b reading, and a witness that stage 0b stops is not replaced (section 6; section 11, item 2). The brief forbids the runner to change witnesses. |
| m1 | Adopted | The S6 conditions now name each counted witness's cap: P-ok2 within G2's, and P-ok3 and P-ok4 within B2's. |
| m2 | Adopted | The pooled rows are labelled "indicative only", with what each pools. The 1-of-20 row is added (B2 0.60, binary 0.49, with two witnesses). The declared figure is 0.53. |
| m3 | Adopted | Section 7.4 corrects "marginal": the expected `R = 2000` interval is about [+0.02, +0.11], and entry fails with probability about 0.03. Larger `n` concerns the later study. |
| m4 | Adopted | `run.py combine --c-results C --b-results B --out DIR` is the declared combining step (section 6.1). It builds one folder from both branches and summarizes both cells, so S6 is computed by code. It refuses differing stage 0 decisions, misplaced arms, and an `--out` that is a source. The smoke now ends with a split and a `combine`. |
| m5 | Adopted | Weights are recorded, as under M1. |
| N1 | Noted | Stage 0b counts bias and coverage only. The plan states it (section 6, stop rule). |
| N2 | Noted | P-ok4's new blocks (20,000 and 30,000 in `a3-stage0b`; 9,000 in `a3-pilot`) are disjoint from every other block and below each stream's 100,000 range. |
| N3 | Noted | P-ok3's fit time is confirmed again: 2.64 s against P-ok2's 2.63 s, interleaved. |
