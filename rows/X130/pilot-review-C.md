# X130 Part C: pilot review

**Reviews:** the `learner-assessment-longitudinal` pilot.

- cleverly-tmle commit 37ef18498 on `claude/project-thread-vt4nh2-c-pilot-run`, run at code 712deb24 (a clean tree, as `run.log` and `pilot.json` record).
- Results in `runs/learner-assessment-longitudinal-pilot-result/`.
- 4,120 keys, none lost, 5.96 CPU-h.

**Checked against:** plan-C rev C4, sections 5.2 to 5.4, and the declared rules in `tests/studies/_learner_assessment_longitudinal_rules.py` at 712deb24.

**Method:** I read the pilot independently of `pilot-verdicts.json`.

- Every count is recomputed from `pilot-replicates.csv`.
- The ladder's rho and each data set's SE are read from the pickled checkpoints.
- Every pass probability is recomputed with a fresh Clopper-Pearson and Jeffreys implementation.

The script is `c-pilot-review/recompute.py`. Run it on the checkpoint folder and the CSV of 37ef18498.

## Verdict: fix first

The fix is a few edits in the declaration commit. No new pilot reading is needed, and nothing in the pilot is a stop.

- Every declared stop rule passes.
- Every count in the JSON matches the CSV.
- `c3`, `c4`, G10's gating, the G4s decision and the family product follow the declared rules.

Two points still have to be settled before the declared run, because after the run they would be post hoc:

- **P1:** P-ok-SL, the valid side of G4a, G5 and G10, under-covers in the pilot. The plan does not say what a failed P-ok-SL entry does to those three gates.
- **P2:** the family table computes the four detection gates without their floor.

The other readings the coordinator asked about are sound and need only their wording in the docs.

## Stop rules (plan 5.4)

| rule | pilot | stop? |
| --- | --- | --- |
| P-gdrop at least 32 of 40 | 40 of 40 | no |
| P-overfit at least 32 of 40 | 40 of 40 | no |
| P-ddrop at least 32 of 40 | 40 of 40 | no |
| P-rdrop at least 32 of 40 | 40 of 40 | no |
| oracle history, node 2, in `[7, 36]` of 400 | 16 | no |
| oracle coverage, node 2, in `[7, 36]` of 400 | 21 | no |
| family product at least 0.95 | 0.9715 as reported, 0.968 with the floor (P2) | no |

`stops: []` is right.

The oracle family counts are close to their exact rates:

- history: 16 of 400 against an exact family rate of 0.049 (`k = 6`, `M + 1 = 2400`);
- coverage: 16 of 400;
- balance: 14 of 400.

K6 is 400 of 400.

## The questions asked

### 1. The ladder: is P-ok-SL's 28 of 40 the valid side, and does G10 separate as designed?

**Is G10 gated?** Yes, by the declared rule. I recompute G10's predictive pass probability at 0.9976. The JSON says 0.99764. The rule (`separates`, no floor) is Part B's, and the plan's gate is 0.99, so G10 is gated. G10' holds: `scaled_rho / rho` is 1.25 on all 80 fits, with a spread of 0.

**What does 28 of 40 mean?** These are upward rejections of the two-sided 5% test at the 0.7 rung. In Part B, the valid Q-ok read about 0 of 200 upward. On the face of it, 70% is a large false-reading rate. The checkpoints show it is mostly a true reading.

| pipeline | ladder median rho | median of SD(psi) / SE_i, same fits | mean-SE ratio | SE coefficient of variation (direct simulation) |
| --- | --- | --- | --- | --- |
| P-ins | 1.759 | 1.835 | 0.568 | |
| P-ok-SL | 1.207 | 1.217 | 0.938 | 0.31 |
| P-ok (direct simulation) | | 1.061 | 1.001 | 0.21 |

- **The ladder reads what it is meant to read.** On each data set it reads the reported SE against the spread of the estimate, and its median matches the median ratio of sampling SD to reported SE on the same fits (1.21 against 1.22; for P-ins 1.76 against 1.83).
- **Why the mean-SE ratio hides it.** P-ok-SL's reported SE varies widely across data sets (coefficient of variation 0.31). Most fits report an SE about 17% to 22% short. A minority report large SEs, and those bring the mean SE close to the SD. So the mean-SE ratio of 0.948 hides a per-fit shortfall.
- **Coverage agrees.** The direct simulation's coverage of 0.92 is what a per-fit shortfall of that size gives. On 400 draws, `P(coverage <= 0.92 | 0.95) = 0.0067`, at the lower end of the 99% range.

**So:** 28 of 40 is the ladder correctly reporting that P-ok-SL's SE is short on most fits. It is not a false reading on a valid pipeline. G10 separates as designed in the sense the rule tests: P-ins's rho of about 1.8 against P-ok-SL's of about 1.2. The two are well apart in size: P-ins's 10th percentile of rho is 1.48, and P-ok-SL's 90th percentile is 1.35.

**What has to change:** the valid side is not the clean valid comparator that plan 2.7 and section 6 describe ("the valid pipeline reads `rho > 1` at its rate"). The docs must not quote 70% as the ladder's false-reading rate on a valid adaptive pipeline. This is P1 below.

### 2. Do K3 and K4 fail as required?

Both do.

**K3 (must fail G5).** It reads 24 of 40. Its predictive probability of passing G5's detection rule at 200 data sets is 1.7e-4.

- K3 fails only through the 172-of-200 floor. By the intervals alone it still separates from P-ok-SL: 0.60 against 0.025.
- So the plan's expectation that "the rate falls to near level only if the check reads scale" did not hold. Recalibrating with an independent draw's per-node slope removed 40% of the flags.
- The checkpoints give a likely reason. The independent draw's regression-step slopes are 0.50 to 0.73, while each data set's own 1-NN slopes vary around them. At `n = 1000` the slope SE is small enough to flag a residual of that size. The check therefore reads each data set's miscalibration, not only a common per-node scale.
- This is a finding to state in the docs, not a defect. The control fails as declared.

**K4 (must fail G7).** It reads 10 of 40 against P-dok's 14 of 40, so it fails both the floor and the separation. Its probability of passing is about 1e-25.

The other controls also fail their gates as required: K1, K2 and K5 read 0 of 40, and K6 reads 400 of 400 above the cap.

### 3. G7's 14 of 40 on the valid side

G7 passes with a predictive probability of 0.9991 with the floor (about 1 without it).

P-dok's 14 of 40 is mostly node 1: 10 of 40 data sets have a node-1 p-value at most 0.025, and 7 of 40 at node 2. Node 1 is not touched by the L2 drop, so this is the coverage test detecting the binned hazard density's inexactness.

Part B saw the same thing: Q-ok's coverage reads 0.16 at one node, with the docs label "a valid estimate and an inexact hazard density". Over two nodes, 1 - 0.84² is about 0.29, near 0.35.

Plan 5.2's label "density correct up to bins" should read as Part B's does: "a valid estimate and an inexact hazard density". The docs quote 35% as a correct detection of that inexactness, not as a false flag. This changes no gate.

### 4. P-ok-SL's coverage of 0.92 and SE ratio of 0.948

See question 1. The bias is 0.0008, which is negligible. The shortfall is in the SE, and it comes from per-fit SE instability.

Under plan 5.2, the declared direct simulation at `R = 2000` sets entry status. At the pilot's rate, P-ok-SL is likely to fail that entry.

Plan 5.4 says "an entry failure is a finding (red-cell procedure); no witness swap without a new pilot reading". C4 says "no learner changes after the pilot". So swapping the witness is not open. What the plan leaves unsaid is what happens to G4a, G5 and G10, whose valid side is P-ok-SL. P1 settles that.

### 5. The adaptive caps `c3 = 20` and `c4 = 32`

Both are counts of 200 data sets: plan 5.3 sets them on G3a's and G4a's 200, and `adaptive_cap` uses `total = SEPARATION_SETS = 200`.

| cap | pilot reading | Jeffreys predictive at 200 | 0.995 quantile | `P(X <= c)` |
| --- | --- | --- | --- | --- |
| `c3` | P-gSL history 0 of 40 | beta-binomial (0.5, 40.5) | 20 | 0.9953 |
| `c4` | P-ok-SL slope 1 of 40 | beta-binomial (1.5, 39.5) | 32 | 0.9954 |

Both are under the printing threshold of 100.

They make sense as what m-new-2 calls them: reproducibility guards. A cap of 10% or 16% of 200 bounds no false-flag rate. The docs quote the measured rates with their intervals (0 of 40 and 1 of 40 now, of 200 after the run), never "the cap". The family table enters each at 0.995, slightly below the exact figures, which is the conservative side.

## Other readings

- **G4s:** no switch, correct by the declared rule. P-ok-SDR read 0 of 40, and P-ok-SDR-SL read 0 in its first 40 (its 3 of 400 rejections are at replicates 66, 284 and 332). Even a switch would have passed with probability about 1 (3 of 400 against a cap of 243 of 4,000). The `g4s_decision` floor added after implementation review C1 (87b809a79d) was committed before the pilot ran.
- **IPSI:**
  - P-ok-IPSI's bias is 0.0021, or 0.09 SD; coverage is 0.955 and the SE ratio is 1.030.
  - The Monte Carlo truth contrast is 0.31844 (SE 0.00016), as in my implementation-review probe.
  - This settles impl-review I-m2: the 0.45 SD smoke figure was not a defect.
- **Direct simulations:**
  - P-ok, P-gSL and P-gdrop fall inside their 99% ranges.
  - P-gdrop's 0.9375 is consistent with an LTMLE that is doubly robust through the correct GLM outcome regression.
- **Slopes:**
  - P-overfit and P-overfit-last read 40 of 40.
  - P-ok, P-gSL, P-gdrop and P-ok-SDR read 0 of 40.
  - P-gdrop's 0 of 40 is the calibration slope's blind spot that the docs quote.
- **Budget:** the pilot took 5.96 CPU-h (8.4 measured before). The ladder cost per P-ok-SL key is 282 s, so C4's 200 data sets take about 15.7 CPU-h, inside the planned 24.
- **Implementation review C1:** the remediation is present at 712deb24. Held nodes are skipped (`_learner_longitudinal.py:529`, `:743`), and the study is on the harness (`StudyRecord` and `ShardedRun` in `tests/canonical/learner_assessment_longitudinal/regenerate.py`). I did not re-review those diffs beyond confirming that they are there.

## Findings

### P1 (must be settled before the declared run): the response to a P-ok-SL entry failure

**Evidence:** coverage 0.92, `P = 0.0067` under 0.95; per-fit SE about 17% short at the median.

**The problem:** the plan does not say what happens to G4a, G5 and G10 if P-ok-SL fails its `R = 2000` entry.

**The fix:** declare it now, in plan C and in the rules module's docstring. My recommendation:

- The three gates keep P-ok-SL and run unchanged. Each is a separation or a reproducibility guard, and none needs a valid comparator to be well posed.
- On an entry failure, the docs describe P-ok-SL as "an adaptive outcome regression whose reported SE falls short on most fits (coverage x at `R = 2000`)".
- The ladder sentence then says: the ladder reads that shortfall on the share of fits that P-ok-SL shows, and P-ins reads rho near 1.8 on all of them.
- Nothing is called a false-reading rate on a valid pipeline.

**Optional, recommended:** add a printed (not gated) ladder line on P-ok, the GLM pipeline with coverage 0.945 and SE ratio 1.00, at the 0.7 rung.

- This gives the docs a valid pipeline's ladder rate.
- It is about 1 CPU-h for 200 data sets: a P-ok fit takes 0.13 s, times 121 fits per data set.
- It changes no learner and no gate, so it does not break C4's rule against changing learners after the pilot.
- The plan's printed P-ok-SDR ladder line on 100 data sets is the same kind of line.

### P2 (fix in the declaration commit): the family table drops the detection floor

**Where:** `family_probabilities`, which calls Part B's `jeffreys_pass_probability`.

**The problem:** that function sums the `separates` table without the 172-of-200 floor. G2, G5, G7 and G9 are declared as detection rules (`detects`, with the floor). With the floor, each is 0.9991, not about 1.

**The effect:** the corrected product is 0.968, not 0.9715. That is still above 0.95, so no decision changes. But the declared table should compute the declared rule. Pass the floor through, for example as a `floor=` argument on `jeffreys_pass_probability`.

**Part B:** Part B's family table may use the same call. That is worth a check, but Part B's G2 and G4 were read at 40 of 40 too, so its figures would move by the same 0.001 each.

### P3 (docs wording, with the registration): three readings need their true meaning

- **K3:** the docs say recalibrating with an independent draw's per-node slope removes about 40% of P-overfit's flags. The slope check reads each data set's own miscalibration, not only a common scale. They do not say the rate falls to level.
- **P-dok:** the docs call it "a valid estimate and an inexact (binned) hazard density", as Part B does. The 35% is a correct detection.
- **G10:** the docs follow P1's wording.

### P4 (nit): reproducibility of the G7 figure

The JSON's G7 figure (0.99999999976) and my recomputation (0.9999999909) differ only through Monte Carlo seed noise in a figure that is about 1. Nothing to do.

## What to do

1. In the declaration commit, before the run:
   - fill `PILOT_RECORD` as the pilot gives it;
   - declare P1's response, and optionally add the printed P-ok ladder line;
   - fix P2's floor and record the product of 0.968.
2. Then run the declared study. No new pilot reading is needed: no gate, cap, learner or count moves.
