# X39 plan review (rev 4)

**Verdict: amend then implement.** The rev-3 blocker and the four rev-3 majors are resolved in
design. Every sampled rev-4 number reproduces byte for byte from the rev-4 scripts. A prototype
`KnownHorizonMechanism` on `cleverly`'s own learner route reproduces the engine's third-arm
shifts to $10^{-12}$. Four plan-level gaps remain. None needs new architecture or a new law, so a
focused check of the amended sections is enough. A full re-review is not needed.

1. The necessity positives run at their control's n, which weakens them.
2. The "rules changed after a reading" disclosure is incomplete.
3. The Q14 decision is not yet written into the plan as a computable rule.
4. The step-3 pilots have no merged resume path.

Counts: **0 blocker, 4 major, 8 minor, 1 nit.**

Reviewer: adversarial statistical review, 2026-10-14. Plan rev 4 is at plans `85a0581` on
`claude/project-thread-qy2g99`. The code anchors are cleverly-tmle `bb7a0ce` and `origin/main`
`65464964`. The scratch folder is `_x39/review4/`. Scripts: `runA.sh`, `mem296.py`,
`knownhorizon.py`, `sdrcheck.py`, `thirdscan_full.py`, `plancost.py` and `budget_review.py`, with
their logs beside them. Every command ran with `/home/claude/cleverly-tmle/.venv/bin/python` and
`OMP_NUM_THREADS=1`, with at most two processes at a time. Every log ends with `exit 0`. One
exception: the background full third-arm scan was stopped after its first law, to keep within
the five-minute check limit, and two single-law runs replaced it (`third296_law0_LR.log`,
`third296_law34.log`). This review and the scratch folder are the only files written. Nothing
was committed.

## Resolution of the rev-3 findings

| rev-3 finding | status | evidence in this review |
| --- | --- | --- |
| **B** the necessity controls cannot fail, and the targeting claim has no working evidence | **resolved in design**, with majors 1 and 2 below | 7 of 7 sampled pick logs reproduce byte for byte: `tg_3_2_respond`, `tg_3_3_respond`, `tg_4_3_respond`, `tg_5_2_mix`, `bw_5_2`, `bw_5_3` and `nec_policy_5_2`. The S3 third-arm log `s3_third_5_3` also matches. The censoring pick reproduces through the current `necessity.py`: `('C', (2.0, 'int'), 36000)`, d = 3.14. The sampling-SD engine matches `cleverly` under the retention-one mechanism for both `LTMLE` and `SDR`, to $10^{-14}$ (`sdrcheck_3_3.log`) |
| minor 1: both-wrong scored on the reported curve | **resolved** | `bw_5_2.log`: C1 at 40,000 with d = 3.30. `bw_5_3.log`: stage B picks C5 at 52,000 with d = 3.089 ($0.0894 \times \sqrt{52000} / 6.599$). The rev-3.1 picks read 2.94 and 2.21 |
| M2(a) targeting witness inert at node 1 | **resolved**, minor 3 | `wit2_3_3_LR.log` is identical to the rev-4 log. Every (plan, node) pair except `low`/`never` at node 1 meets 5 times all three floors. The record-at-one-tenth rule covers the exception |
| M2(b) the third arm cannot pass the column route | **resolved, and confirmed in `cleverly`** | `kh_3_LR_wblind.log`: a review prototype of `KnownHorizonMechanism` composes with `censoring_probabilities=` columns and returns the column-route estimate exactly. `HorizonComplementMechanism` shifts through `cleverly`: $-2.6977\times10^{-3}$, $-1.5009\times10^{-3}$ and $-1.2804\times10^{-3}$ per node, and $-5.5817\times10^{-3}$ at every node. Each equals the engine to at most $10^{-12}$. `predict_probabilities` does not renormalize (`src/cleverly/learners/_fitting.py:229-288`). K = 4, W-blind GLM, every node: $-7.16\times10^{-3}$ on $L_R$ and $-9.07\times10^{-3}$ on $L_C$, both at least 5 times the floor (`wit_third_4_g*.log`) |
| M2(c) the policy input and lagged rule are law-free | **resolved** | `polwit.log` matches the plan: every-node shifts $-6.67$, $-10.0$ and $-13.4 \times 10^{-3}$ for the policy input, and $+10.2$, $+8.66$ and $+11.4 \times 10^{-3}$ for the lagged rule. Node 2 reads $W \ge 2$ |
| M3 the `OracleOffsetGLM` pseudo-outcome mutation is blind | **resolved**, minor 4 | `wit_pseudo_*.log`, intercept rung: $\lvert$shift$\rvert$ from $5.03\times10^{-3}$ (K = 3, m = 3, `respond`) to $5.76\times10^{-2}$ |
| M4 the S3 patterns cannot be computed | **resolved** | node-by-node table; `s3b.log` picks (O3, M1) with largest n 72,000; the positives read at most $1.1\times10^{-16}$ |
| minors 2 to 7, nit 1 | resolved | quotes and line anchors checked (`property_verdicts.py:318-321`) |

## Findings

### 1. Major: the necessity positives run at the control's n, against the plan's own least-favourable-n rule

Section 5.1 runs each gated cell at the smallest n the criterion admits, because "far inside its
regime ... weakens its test". `double_robustness` follows that rule: "the m = 3 control cell runs
at 52,000; its positives stay at 48,000". The other bias families give one n per cell
(sections 5.2 and 5.3). The budget fits the positive and the control in one stream at that n:
`budget.py`, "positive and control from one stream". Stage B and stage C therefore carry the
gated positive along with the control:

| cell | positive's $n'$ (stage A) | n in the plan | factor |
| --- | ---: | ---: | ---: |
| `targeting_necessity` `respond`, K = 3, m = 3 (O4) | 4,000 | 80,000 | 20 |
| `targeting_necessity` `respond`, K = 4, m = 3 (O3) | 16,000 | 56,000 | 3.5 |
| `rule_necessity` S1, (0.5, 0, 3.5) | 4,000 | 116,000 | 29 |
| `rule_necessity` S2, K = 3, (0.75, 0.1, 3.5) | 4,000 | 112,000 | 28 |
| `censoring_necessity` S2, (0.75, 0.05, 3.5), $\gamma_C = 2$ | 60,000 | 128,000 | 2.1 |
| `policy_necessity` S1 and S3, m = 2 | 4,000 | 16,000 | 4 |

Sources: `tg_3_3_respond.log`, `tg_4_3_respond.log`, `rulescan_2.log`, `rulescan_3_k3.log`,
`censcan_3_part2.log` and `nec_policy_5_2.log`. A positive's finite-sample standardized bias
shrinks as n grows, so these positives become easier to pass. A positive's n should come from its
own criterion, not from the control's displacement.

Remediation. Each positive runs at its stage-A $n'$, on the law its family's stage picks, in its
own replicate stream. Only the control moves to the stage-B or stage-C n, as `double_robustness`
already does. The budget then adds the positive streams. Do not share the stream to save cost.
The design test prints both n for every family.

### 2. Major: the disclosure of "rules changed after a reading" is incomplete, and the pages must narrow each moved claim

Section 5.3 says: "No other rule changed after a reading." The planner's own scripts contradict
that statement.

| step | evidence that it came after a reading | legitimate design or a selection? | what the plan must state |
| --- | --- | --- | --- |
| O4 added and the stage-B order changed to "smallest n" (disclosed) | `targeting.py` docstring | **Legitimate design.** It reads only the exact law, before any sample. Smallest n rather than list order changes 3 picks: `respond` m = 2 at K = 3, 4 and 5 move to O3 at 12,000, 16,000 and 16,000 instead of O2 at 28,000, 60,000 and 128,000. The change lowers n, and d is 3 or more either way, so it makes nothing easier to pass | keep the disclosure; also tabulate the list-order picks |
| `rule_necessity` K step (disclosed) | `rulescan_3.log` and `rulescan_3_k4.log`: no law qualifies; `rulescan_3_k3.log` picks | **Legitimate only with a narrowed claim.** The control is sound (d = 3.02). The S2 sample evidence now covers three-level rule reading over 3 decisions, not 5. The K = 5 claim rests on the S1 binary control and the exact lagged-rule witness | the page states K = 3 and the reason, with the best K = 5 and K = 4 readings (348,000 and 140,000). Q15 is accepted on that wording |
| S3 node-set step (disclosed) | `s3_patterns.log`: one node needs 428,000 | **Legitimate only with a narrowed claim.** The sample control shows necessity for breaking 3 nodes at once. Single-node necessity is exact only (+0.0339) | already stated in section 5.3; keep it on the page |
| stage C law step for `rule_necessity` and the third arm (**not disclosed**) | `rulescan.py:1` "(declared after stages A and B stopped on L_R)"; `thirdscan.py:1` "(declared after stages A and B stopped)" | **Legitimate design** (exact law, B ≥ 0.25, the same 3 SD floor). It moves the positive's law too, so it is subject to finding 1 | list it as a post-reading step |
| censoring law × $\gamma_C$ crossing (**not disclosed**) | `necessity.py:5-12` declares stage C as "$\gamma_C$ in {2, 4} on the cell law"; `nec_censoring_5_3.log` reads "none -> stop"; `censcan.py` then scanned 36 laws and picked (0.75, 0.05, 3.5), $\gamma_C = 2$, O4, at 128,000 | **Legitimate design**, but S2's censoring cell now runs on a $\gamma_C = 2$ law that is not a study law, with an L-blind GLM | list it, and state on the page that the S2 and S1 censoring cells use $\gamma_C = 2$ |
| witness requirement changed from per node to every node, for the third arm, the policy input and the lagged rule (**not disclosed as post-reading**) | `witnesses.py:8-9` required a shift of at least $5\times10^{-3}$ at every node and picked nothing (`wit_third_3_LR.log`: "pick: None") | **Legitimate.** Review rev 3 finding 2(c) asked for it, and the per-node readings are kept at one tenth of their record | say that the change answers that review finding |
| third-arm `THIRD_FAST` shortcut (disclosed) | `thirdscan_fast.log` | the S2 refusal (now Q14) rested on 2 of 8 candidates for 31 laws | see finding 3 |

None of these steps reads a sampled estimate, an SE ratio or a coverage. Each one only adds a
candidate, a law, a K or a node set, under the unchanged 3 SD floor, and its target is a control
that fails. That is design, not a buy of a pass. The one way a step weakens evidence is through
finding 1 (the positive moves with the control) and through what the page claims. Q16 is the
example: the declared GLM's targeting move is 0.02 to 1.79 SD. So the material move of at least 3
SD is shown with a weak outcome learner (O3 in 11 cells), and for O3 it is the node-K update only.

Remediation. Replace "No other rule changed after a reading" with a table like the one above.
For each step, give the original rule's outcome and the claim the moved cell supports. Fix the
evidence-label row of section 6: "a nonzero targeting move" must name the learner rung and say
"node K" for the O3 cells.

### 3. Major: the Q14 decision is not written as a computable rule; a literal "N_max = 296,000" changes other picks

The session decided to raise $N_{\max}$ for the single S2 `LTMLE` third-arm control instead of
refusing it. Rev 4 still refuses that control in section 5.3, Q14, section 5.2, `budget_nec.py` and
the remediation table. Raising the cap is not a one-number edit:

- **Law qualification moves.** At $N_{\max} = 296{,}000$, the rule admits $L_R$ for the positive
  (`mix` $D^*$ $n_\kappa$ 173,126). It also admits $L_R$ for the section 5.1 `mix` assignment,
  which today uses (1, 0.05, 3.5). All 8 candidates on $L_R$ still need 1,160,000 or more
  (`third296_law0_LR.log`). But the plan must state that the raised cap applies only to this
  control's stage-C scan. The section 5.1 law and n of every positive stay as they are.
- **The "candidate n" depends on the cap.** At 296,000 the first law in depletion order with a
  candidate is (0.25, 0.05, 5.5), every-node O3, at 296,000 with d = 3.00. At 300,000 it would be
  (0.25, 0, 5.5) at 300,000 (`thirdscan_fast.log`). Define $N'_{\max}$ as the smallest n at
  which any (law, candidate) of the full scan reaches d ≥ 3. Then apply the stage-C rule at
  $N'_{\max}$.
- **All eight candidates must be scored.** The six candidates that `THIRD_FAST` skipped were
  scored here on the picked law and on $L_R$. On (0.25, 0.05, 5.5) they need 756,000 to
  381,696,000 (`third296_law34.log`), and on $L_R$ 1,160,000 or more, so the pick stands. Laws 5
  to 33 are still unscored for those six. A full scan costs about 4 minutes per law. The design
  test must run it.

**Feasibility (Q14 check).** One replicate at n = 296,000, K = 5, m = 3, law (0.25, 0.05, 5.5):

| measure | value | log |
| --- | --- | --- |
| peak RSS, intercept learner, `low` + `mix`, two fits | 0.93 GB | `mem296_int.log` |
| peak RSS, declared GLM, four-plan set | 1.27 GB | `mem296_glm4.log` |
| CPU per fit | 18 s | `mem296_int.log` |
| CPU of the draw | 1.1 s | `mem296_int.log` |
| CPU per replicate (positive, control and draw) | about 37 s | derived |

The cost is a 1,000-replicate bias pilot plus R = 2,000: about 31 CPU-h, or 46 with the plan's
1.5 allowance. At R = 4,000, the top of the bias ladder, it is 77 CPU-h. The cell runs in 8 to
12 hours wall time on 4 workers, at about 4 to 5 GB. With 1 or 2 workers the memory is about
1 to 2 GB. **Feasible on the 16 GB, 4-core host.** `KnownHorizonMechanism.predict_proba` must be
vectorized. A per-row lookup, as in the review prototype, would dominate the CPU at this n.

Remediation. Write the Q14 rule into section 5.3, with $N'_{\max}$ defined as above, a full
eight-candidate scan, and the positive at its own $n'$ on the picked law (finding 1). Move the
cell out of the refused table, and update sections 5.2 and 5.6 and `budget_nec.py`.

### 4. Major: the step-3 pilots have no merged resume path

Section 5.6 says the design-test pilots (about 130 CPU-h, about 17 resumes) resume "through
the RM39b2 property checkpoints, as the pilots run through `fit_properties`". Step 3 depends only
on step 2 (section 7). RM39b2 is not merged:

- TRACKER row 0 reads "RM39b2 (property loops) IN PROGRESS".
- `origin/main` has no `fit_properties` (`git grep` finds it only on `origin/claude/rm39b-2cuzj7`,
  head `8ed5e1f2`).
- No open pull request exists for that branch.

Some pilot cells cannot finish inside one 2-hour background command. One example is the
cross-fitted `policy_vs_policylast` at 84,000 with 3,200 replicates. Its two policy plans cost
about 2.7 times the plan's per-plan rate (minor 2). That is about 2.5 hours of wall time on 4
cores.

Remediation. Either run the pilots through RM39b1's merged `replication.fit_replicates` inside
`replication.checkpoints(root)` (`replication.py:178-189` at `origin/main`), and name that route in
step 3, or make step 3 wait for the RM39b2 merge. The primary-phase resume is correct as written.
`regenerate.py:106-107` and `:1104-1108` and `replication.py:176-192` match `origin/main`, and
`--fresh` exists (`regenerate.py:783-788`). See minor 5.

### Minor findings

1. **The Monte Carlo check does not fit `cleverly`.** Section 5.3 says "400 draws each, one
   `cleverly` fit per draw". `mc.py` fits the rev-4 engine on each draw (`mc.py:1-6`, `:51`). The
   check confirms the delta-method SD of the engine. It does not confirm `cleverly`'s sampling
   behaviour or the future `untargeted_plugin`. It covers 3 configurations and no `SDR`, policy,
   rule or censoring control, and no large-n O3 or O4 cell. The design test
   (`tests/long_horizon_sampling_sd.py`) should run one Monte Carlo through `cleverly` and
   `untargeted_plugin` per control family, including `SDR`. Correct the sentence.
2. **The budget is low by about a third.** `budget.py` uses one rate per row, node and plan, the
   average over a four-plan set. Measured marginal cost at n = 32,000, K = 5 (`plancost_32000*.log`):

   | plan | marginal cost, m = 3 (µs per row and node) | marginal cost, m = 2 |
   | --- | ---: | ---: |
   | static | 0.6 | about the same |
   | rule | 1.25 | about the same |
   | policy | 8.6 | 2.1 |

   The policy cost comes from the per-row `np.roll` of the probe's density (`fitprobe.py:25`).
   With these rates, the same cells give 325 CPU-h for the property phase (plan: 234), about 181
   for the pilots (plan: 130) and 63 for primary (plan: 60): about 570 in total, plus about 46
   for Q14 (`budget_review.log`). That is about 154 hours of wall time and about 77 resumes, not
   424 CPU-h and 52. Vectorize the policy density in `tests/longitudinal_horizon_plans.py`, and
   state the budget by plan kind until step 6 replaces it.
3. **The per-node ladder is degenerate at node 1.** The node-1 outcome design of a label or rule
   plan is $[W]$, so D1 (the W-blind GLM) equals D2 (intercept only) there. The reference node-1
   records go as low as $\lvert\varepsilon_1\rvert = 1.8\times10^{-4}$ with a move of
   $4.5\times10^{-5}$ (`wit2_4_2_LR.log`). That move is below the declared $10^{-4}$ floor itself.
   Add a non-degenerate node-1 rung before falling back to one tenth of the record. One example
   is a learner with a fixed wrong offset.
4. **The pseudo-outcome mutation with O3 sees one link only.** With the intercept rung,
   $\varepsilon_t = 0$ for $t < K$, so the mutation reads only node K-1's pseudo-outcome. Its
   shift equals the `targeting_necessity` control bias (`wit_pseudo_5_2.log` `mix` $-4.48\times10^{-2}$;
   `tg_5_2_mix.log` $-0.0448$). A node-specific indexing error at $t < K-1$ passes. Add per-node
   runs with `NodePattern` (D1 at node $t+1$), recorded and asserted at one tenth where short.
5. **Primary resume wiring.** State that `draw_and_fit` runs through
   `replication.fit_primary`/`fit_replicates`, so that the RM39b1 checkpoints apply. State that
   the step-4a0 per-scenario n enters the resume key.
6. **The third-arm candidate order is not unique.** The section 5.3 table says "node K ... then
   every node". `thirdscan.py:5-6` scores every node first, while `necessity.py` and `s3.py`
   score node K first. Ties go to list order, so declare one order.
7. **Stale logs.** `nec_censoring_5_2.log` reads "none -> stop". The current `necessity.py` picks
   `('C', (2.0, 'int'), 36000)` (`review4/nec_censoring_5_2.log`). `wit_third_3_LR.log` lacks the
   curve departures the current script prints. Regenerate every cited log from the cited script.
8. **Stage C is "none needed" for `targeting_necessity` and `double_robustness`.** Say what the
   design test does if its recomputation through the K-node helpers finds no stage-A or stage-B
   pick: the stage-C law step, then a stop.

Nit 1. Section 5.3 uses "stage D" (the S2 rule row) but the stage list defines A to C and a stop.
Name the K step as a stage.

## Can step 3 compute every control and witness with one stop?

Yes, once findings 1 to 3 and minor 6 are fixed.

| item | computation | stop condition |
| --- | --- | --- |
| `targeting_necessity` | O1 to O4; A, B; C if minor 8 is fixed | yes |
| both-wrong | C1 to C5; A, B | yes |
| censoring | laws in depletion order × $\gamma_C$ (1, 2, 4), loop order as `censcan.py`; O1 to O4 | yes |
| policy | 4 candidates; A, B, C | yes |
| rule | 2 rules; A, B, C, then K = 4 and K = 3 | yes |
| S2 third arm | **after finding 3** | — |
| S3 third arm | 8 candidates; A picks every-node O3 at 96,000 with d = 3.06, reproduced | yes |
| S3 patterns | 16 pairs, then the node-set stage | yes |
| witnesses | each declares a ladder, a 5-times-floor test, and record-at-one-tenth (never below $10^{-8}$) as its stop | yes |
| `OracleOffsetGLM` mutations (at-risk rows, follower mask) | no recorded values yet | the general 5-times rule applies |
| third-arm scan | **must score all eight candidates on all 36 laws**; section 5.3 says so, but the S2 decision was taken on a partial scan | finding 3 |

## Commands and outputs

```
$ review4/runA.sh   (rev-4 scripts; output in review4/)
  targeting.py 3 2 / 3 3 / 4 3 ... respond; 5 2 ... mix          -> byte-identical to rev4/tg_*.log
  bothwrong.py 5 2 ... 40000 ; 5 3 ... 48000                       -> identical (C1 3.30; C5 at 52,000)
  necessity.py policy 5 2 ...                                      -> identical (mix_reversed 16,000, 3.28)
  necessity.py censoring 5 2 ...                                   -> pick ('C', (2.0,'int'), 36000); rev4 log stale
  witnesses.py third 3 3 ... 1.0                                   -> shifts identical; adds curve departures
  wit_eps2.py 3 3 0.1 3.5 1.0                                      -> identical
$ rev4/s3.py necessity third 5 3 0.05 3.5 1.0 96000                -> identical (every-node O3, 3.06)
$ rev4/budget.py 3.4 5.0 3.3 5.9 6.0 2 pos=56000 ctl=56000 ctl2=72000 S2_CENS_N=128000 S2_RULE_N=112000 -> identical to budget.log
$ review4/knownhorizon.py 3 0.1 3.5 1.0 wblind                     -> cleverly learner route = engine to 1e-12
$ review4/sdrcheck.py 3 3 0.1 3.5 1.0                              -> LTMLE and SDR, retention one: cleverly = engine to 1e-14
$ rev4/witnesses.py third 4 3 0.1 3.5 1.0 {1.0,4.0}                -> W-blind every node -7.16e-3 / -9.07e-3
$ NMAX=296000 THIRD_START=34 THIRD_STOP=35 review4/thirdscan_full.py -> only every/int at 296,000 (d 3.00)
$ review4/mem296.py 296000 {int,glm4}                              -> 0.93 / 1.27 GB peak; 18 / 24 s per fit
$ review4/plancost.py 32000 {3 ltmle, 2 ltmle, 3 sdr}             -> policy plan 8.6 us (m=3), 2.1 (m=2)
$ review4/budget_review.py                                         -> about 570 CPU-h before Q14
```
