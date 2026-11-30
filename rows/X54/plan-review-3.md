# X54 plan rev 3 (part (l)): review 3

**Verdict: amend then implement.** Plans commit read: `e5fccbff` (`rows/X54/plan.md` rev 3, with
review 2's remediation table), checked against review 2 at `29d2ec70` and the X129 edit at
`253df939`. Code read at cleverly-tmle `69f2ff1e7` from a fresh `git archive` of `src` and `tests`
in scratch. The rev 3 author's archive (`x54l-rev3/tree`) matches it file for file where it has the
file; it lacks `tests/canonical`, which the sizing script reads through `git show` anyway.

Counts: **1 blocker, 2 majors, 7 minors, 3 nits.**

Scratch: `S=/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review3`
(`scripts/probe_rule.py`, `scripts/probe_rule2.py`, `scripts/worst.py`, the reproduced outputs, and
the tree in `$S/tree`). Commands and outputs are listed at the end (E1 to E6).

## Verified fixes of review 2

| finding | verdict on rev 3 |
| --- | --- |
| B1 | **partly.** The rule sits in `smooth_contrast` and `ratio_contrast`, and these are the only routes to a derived analytic estimate: `git grep` finds their callers at `base.py:1028`, 1127, `estimator.py:1260`, 2533, 2548, 2707, 2720, 3001, 3014 and the non-family callers 3.1 names. Test 8 has one witness per route and the `contrast`-only mutation. Two gaps remain. The derived *bootstrap* summary bypasses the rule (M1 below). The choke points receive `cluster=` only, so they cannot count clusters per stratum or by positive mass (m4). |
| B2 | verified, with two minors (m1, m2) and one ambiguity (m3). The product has predictive G1, G2 and both control clauses; the predicted floor is declared before the pilot; the pilot runs at every count; the target is study-wide (0.5 expected chance raises, K = 737); R is capped, and the at-cap rule names a fresh `rerun` stream. The budgets are recomputed from that rule and reproduce (E3). |
| M1 | verified. The Holm and Clopper-Pearson readings, the 0.0047 family-wise error, the power figures and the 2,633 / 2,634 boundary of test 16 reproduce exactly (E1). The defect is now a discrepancy against a recomputation. An SE shortfall without one goes to the transfer cells. |
| M2 | verified. PR 0 (8 step 2) carries the share-law keywords, the four truths, their pins, the registered-draws pin and `few_cluster_confirm.py` with its own seed. |
| M3 | **partly.** The learned-rule value is measured against a per-draw truth, the theory claim is gone, and the F28 theory gap is dropped (7). But with the study's outcome learner the learned rule is constant, so the learned-rule cells are degenerate (B1 below). The optimal-rule decision is sound on the merits; its reason text needs one correction (m6). |
| M4 | **partly.** The point kinds are keyed on measured ranges read before any learner, each with a test-1 witness outside it. The `LTMLE` rule and stochastic entries, set at least at the static limit entries, rest on a bounding argument that does not hold (M2 below). |
| M5 | verified. `censoring` is `has_censoring` (`data.py:2392-2394`, opened), test 3 has the declared-columns mutation, and test 7's old item (c) is gone. I traced PR 1 on the cases where the key changes: declared columns with no event on one node stay at 12/6, and on two nodes rise from 20 to 40. No floor falls. |
| M6 | verified. Strata assigned by design fix the package's count (`fewest_clusters`, `cluster.py:538-590`, is the minimum over strata, opened). Sizes in `clustered_unequal_laws` are 2 to 18 (`SIZES`, line 55), so `S_row` puts rows in both strata of every cluster, and the count is $J$. `S_cluster` at $2J$ gives $J$. Test 10 asserts the recorded count. |
| M7 | verified. `policy_contrast` is taken against `Shift(0.0)`, the range check covers the continuous designs (0.361 to 0.582, E2), and the step-3 probe is listed. The LTMLE `reference=` takes a regimen label (`estimator.py:9686`), so `"natural course"` has to be the label the study gives `Shift(0.0)`; the probe will show it. |
| m1 to m10 | verified. m6: `probe_crd.txt` matches review 2 D4. m7: `range_rev3.txt` reproduces byte for byte (E2). m9: the snapshot comes from a `69f2ff1e7` worktree. m10: the route key matches X129 (below). |
| n1 to n3 | verified. |
| X129 (check 4) | **no finding.** No floor, status, qualifier or reason in rev 3 reads a learner class, family or setting. The keys are the floor family (`point_floor_family` reads method, scheme, repeats, the declared mechanism, foldwise and `g_bounds`, `_inference_status.py:284-330`; `longitudinal_floor_family` reads the recursion, cross-fitting and repeats, 333-356), the estimate's name, arm count, link and term count, the regime and its treated share on the fit's rows, the reference, $\delta$, the tilt ratio, $\lvert\delta\rvert/\mathrm{sd}(A)$, the panel design read from data, and the ratio route. `guide/decisions.md` (2026-11-30) explicitly keeps "the classifier ratio route" and "the binned density" as parts of an estimator. The one learner read stays the few-cluster regime gate (`adaptive_nuisance`, `_support.py:813`, 856), which the decision keeps. No part of the plan reads `adaptive_nuisance_shortfall` or the default-library cells (`grep -in "default.library\|shortfall"`: only the X129 sentence and the in-sample ATE shortfall). The reason `"learner-dependent target"` is a fixed string per estimate kind. It is not keyed on the learner, but its wording needs care (m6). |

## Findings

### B1 (blocker). With the study's outcome learner the learned rule is constant, so the learned-rule cells are degenerate and a contrast cell passes with a zero-width interval

5.1 fits `LearnedRule(loss="plug_in")` with `Fits are few_cluster_floor_tmle.point_result's`. That
fit's outcome learner is `outcome_learner()`, "the unpenalized main-terms logistic outcome
regression" (`tests/studies/few_cluster_floor_tmle.py:509-511`, `LogisticRegression(C=1e6)`). The
plug-in rule is $d_v(w) = \arg\max_a \bar Q_v(a, w)$ of the fit's own outcome regression
(`interventions/learned.py:382-383`). Under a main-terms logistic model,
$\bar Q(1,w) - \bar Q(0,w)$ has the sign of the treatment coefficient for every $w$. So each
fold's rule treats everyone or no one. E5 confirms it on four draws at 10 clusters. In sample,
`ey_learned_rule` equals `ey_known_regime[treat]` or `[none]` exactly on every draw, and the
contrast against that arm is `(0.0, 0.0)` in estimate and SE (seeds 5, 7 and 8 against `treat`;
seed 6 against `none`). Stacked fits give fold mixtures of the two arms, or one arm when every fold agrees (seed 6).

On the share law the treatment terms $0.8a + 0.8aV$ make the marginal effect clearly positive, so
the in-sample rule is "treat all" on nearly every draw. Then:

- `ate_learned_rule[learned rule vs Static(1)]` is identically 0 with SE 0, and its per-draw
  truth (value of "treat all" minus the value of `Static(1)`) is also 0. The interval $[0, 0]$
  covers, and G1 passes for the wrong reason. This is the "gate can pass for the wrong reason"
  case of the severity rule.
- `learned_rule_mean` reproduces the `ey1` (or `ey0`) cells, and the stacked cells measure a fold
  mixture of two constant rules. Neither measures the value of a rule that varies with the
  covariates, which is what the kind is claimed for (1.2 item 2: "none", every learner).
- Section 2's row ("C3, a limiting rule, which S-l1's non-exceptional laws satisfy for its rule
  learner") holds only trivially, with a constant limit rule.

The RM30 studies avoided this by declaring an outcome learner with every pairwise product of
$(A, W_1, W_2)$ (`tests/studies/_learned_rule_law.py:139-146`). X129 allows that: the decision
asks estimator studies for "a correctly specified arm", and the arm is not a key.

**Remediation.** Declare the learned-rule fit's outcome learner with treatment interactions
($A \times W_1$, $A \times W_2$, $A \times V$, logistic, unpenalized), or `loss="blip"` with a
declared parametric rule learner, so that the fold rules vary with $(W_1, W_2, V)$. State it in
5.1 as the study arm, not a key. Add a design-test witness from the pilot: on every pilot draw,
the learned rule's treated share lies in $(0.05, 0.95)$, and no `ate_learned_rule` estimate has
SE 0. Add a mutation that uses the main-terms learner and must fail. Re-price the learned-rule
option from a timing of the declared learner (it was priced at 2.18 times the plain fit with the
main-terms learner).

### M1 (major). The derived bootstrap summary bypasses the derived-estimate rule

Every derived route ends in `with_derived_bootstrap` (`base.py:1040`, 1137; `estimator.py:2560`,
2731, 3025), which attaches `derived_bootstrap`'s summary (`results.py:1330-1373`). That summary
sets `below_floor=any(item.below_floor for item in kept)` and takes `cluster_floor` from the first
flagged input. The flags are the inputs' own (`results.py:1606-1640`). The rule of 3.1 changes the
derived estimate's analytic status to `unmeasured_estimand_plugin` with floor 40, but the
bootstrap interval of the same estimate still reads the inputs' flags.

Two consequences follow. In PR 1, a derived estimate reads labelled below 40 analytically while
its bootstrap summary is unflagged above its inputs' floors: one estimate carries two labels.
After S-l1 registers, take a derived estimate whose inputs get floors below today's default 10,
for example a ratio of `ey_obs` to `ey0`, or anything built from `rr`, `par` or `paf`. Its
bootstrap interval then reads unflagged from the inputs' new floor. That label is looser than
today's, which is the class of review 2's B1 on another route. Test 9 covers the bootstrap filter
for reported estimates only, and test 8 has no bootstrap witness.

**Remediation.** Apply the rule in `derived_bootstrap` too: when any input carries a floor family
and its count is below 40, set `below_floor=True` and `cluster_floor=40`. Alternatively, have
`with_derived_bootstrap` take the flag from the derived estimate's status. Add a witness to test 8:
a clustered point fit with a cluster bootstrap, `result.contrast(...)` at a count between the
inputs' floor and 40, whose bootstrap summary reads `below_floor` with `cluster_floor == 40`. Add a
mutation that leaves `derived_bootstrap` unchanged and must fail.

### M2 (major). A rule's floor is not bounded by its static limits, so one measured rule does not cover every rule

1.2 item 3 sets each `LTMLE` `rule_*` and `stochastic_*` entry at least at the design's static
entries, because these are "the static plans a rule or a stochastic regimen tends to as its
assignment becomes constant". It also says "no scalar range orders them". Both claims fail.

- **The limits do not bound the interior.** On a row, a deterministic rule's cumulative weight is
  $\prod_k 1/g_k(d_k(H_k) \mid H_k)$: the weight of the static plan the rule happens to follow on
  that row. A rule can therefore select, on every row, the plan with the smallest probability.
  "Take the level the mechanism makes least likely given $L_k$" has a larger weight than every
  static plan on every row. Its effective sample size is smaller than any static plan's, and its
  coverage at a given count can be worse than every limit entry. The same holds for a point `Rule`
  within the treated-share range. $1\{g(W) < 0.5\}$ treats about half the rows, inside
  $[0.2, 0.8]$, and its weight is $1/\min(g, 1-g)$ on every row, the large weights of both arms at
  once. S-l1's rules threshold $W_1$ alone, so they do not reach this case.
- **A scalar is readable before any learner.** The share of rows whose observed treatments follow
  the regimen at every node, or for a stochastic regimen the mean over rows of
  $\prod_k q_k(A_k \mid H_k)$, is read from the data and the declared regimen. It orders regimens
  by the quantity that drives the weights. The plan already uses it informally in 5.2 ("follow
  `always` with probability about 0.05").

As written, every known rule on a design takes the floor of one measured rule and its limits. No
cell measures an adverse rule, and the docs claim would be unsupported for it. This is the gap of
review 2's M4, which suggested the limit option; on the merits that option does not bound the
kind.

**Remediation.** Choose one, and state it in 1.2, 1.3 and the docs.

- (a) Key `rule_*` and `stochastic_*` (and the point `regime_*` non-static entries) on the
  regimen's observed follow share: a regimen is covered when its follow share on the fit's rows
  is at least the smallest follow share among the regimens S-l1 or S-l2 measured for that kind on
  that design and count. Read `None` below it, with reason `"outside the measured magnitudes"`.
  The share is computed from data and the declared regimen only.
- (b) Measure one adverse known rule per design: on `LTMLE`, the level the law makes less likely
  given $L_k$, written as a function of $(W_2, L_k)$; on the point laws, a rule of the propensity
  index. Fold it into the kind, keeping `at_least`.

Option (a) costs nothing in study time. Option (b) adds one regimen per design (about one unit in
five in S-l2 and S-l3). Either way, drop the sentence that a rule is bounded by its limits.

### m1 (minor). At the expected R of 6,000 the 0.5 bound holds only under the pilot posterior; R_cap is the worst-case-safe choice and is already budgeted

Restricting each cell's posterior to coverage at least 0.925 makes its pass probability almost
independent of the pilot. At R = 6,000 a pilot cell reading 0.88 gives restricted $1 - G_1$ of
$1.4 \times 10^{-6}$, one at 0.94 gives $1.0 \times 10^{-7}$, and the boundary gives
$7.9 \times 10^{-6}$ (E4). The study R is therefore 6,000 or 8,000, set mostly by the key sizes.
The 0.5 bound at 6,000 is a posterior expectation. If every cell of the three studies sat on the
adequacy boundary, the expected count of chance reds at 6,000 is 1.71 (215,999 cells), and the
largest S-l1 key alone raises with probability 0.011. At 8,000 it is 0.007 (E4). The resolution
also differs. A cell at a true 0.915, which meets the 0.90 claim, raises its key with probability
0.080 at 6,000 and 0.020 at 8,000; at 0.91, 0.49 and 0.33 (E4). Plan 5.1 to 5.3 already declares
every budget at R_cap.

**Remediation.** Run each study at R_cap (8,000), which holds the 0.5 bound for every adequate
key whatever the pilot reads, at the declared budget. Or keep the rule and have the design test
report, beside the posterior count, the worst-case count at the chosen R and the expected
resolution raises from pilot cells whose posterior lies mostly in $[0.90, 0.925)$. State why
0.925 is the resolution: it is the registered `EXPECTED_FLOOR_COVERAGE`
(`few_cluster_floor.py:2186-2196`), not a cost choice.

### m2 (minor). `sizing_rev3.py` sets G2 and both clauses at the boundary, not at the pilot posterior the plan declares

5.0 and 3.2 (`adequate_pass_probability`) integrate G2, clause 1 and clause 2 "each from its pilot
posterior restricted to the adequacy region". The script multiplies their boundary values
(`key_R`: `other = g2(B_A, R) * clause1(R1_A, ...) * clause2(S_A, ...)`). That is conservative and
leaves the figures unchanged, since G1 dominates (E3: "all four" equals G1 to eight places at
6,000). But test 13 will pin the plan's version against the committed pilot tables, and the two
differ.

**Remediation.** Say in 5.0 which one is declared. The boundary value is simpler and sufficient;
if it is chosen, drop "each from its pilot posterior" and set test 13's equality accordingly.

### m3 (minor). The at-cap rule's "at or above the floor" has no fixed floor

5.0: "a red at or above the floor in a listed cell is re-run once". The kind floor is the output
of the reds, so the clause is circular.

**Remediation.** Write "at or above the key's predicted floor (declared before the run)", and
list the re-run cells in the design test.

### m4 (minor). The derived rule cannot read the package's count

3.1 applies the rule "when any input carries a floor family and clusters", in functions that
receive `cluster=self.data.cluster` (`base.py:1028-1031`, `estimator.py:2548-2551`). They receive
no strata and no weights. For a stratified point fit, every estimate reads the fewest clusters in
one stratum (`tmle.py:7006`, `cluster.py:585-590`). For a weighted fit, every estimate reads the
positive-mass clusters. So at 80 clusters with 39 in one stratum, the reported estimates read
their kind floors at 39, while a derived estimate of them, counted on 80 total clusters, reads
unlabelled. The labels then disagree.

**Remediation.** Record the count on the estimate together with `floor_family` (the
`fewest_clusters` value the fit used), and have the choke points compare that count. Add a
stratified witness to test 8.

### m5 (minor). Test 8's non-family witness is unclustered, so it cannot tell a floor-family key from a cluster key

An unclustered survival fit fails both conditions, so it passes the test even when the rule is
mutated to fire on clusters alone.

**Remediation.** Use a clustered non-family fit as the witness, for example a clustered SDR or a
clustered survival `contrast`, which keeps its status. Add the mutation "the rule keys on clusters
alone", which must fail on it.

### m6 (minor). The optimal-rule reason should name C3, not a learner the library tracks

Leaving `ey_optimal_rule` and `ate_optimal_rule` unmeasured is sound. Their interval is
`ey_learned_rule`'s, "read as an estimate of another target" (`builtin.py:244-247`), and coverage
of $\Psi_{d_0}$ needs C3 with $d_1 = d_0$ (252-255). On the share law, $d_0$ is the sign of the
blip marginal over the latent $u$, which no logistic model in $(A, W, V)$ represents. So no
correctly specified rule arm exists, and a measurement would test C3's failure, not the estimator.
But 1.3 gives the reason as "a cell measured with one rule learner would certify that learner's
consistency, which the library does not track". X129 does not forbid a correctly specified arm;
it keeps theory conditions of the estimator. The user-facing claim "(its coverage depends on the
rule learner)" can read as advice about learners.

**Remediation.** Reword the 1.3 item and the claim: "the optimal-rule value: not measured below
40 clusters; its interval is the learned-rule value's, and it covers the optimal value only under
C3 with $d_1 = d_0$, which the study laws cannot provide with a parametric arm". Keep the reason
key or rename it `"optimal target needs C3"`.

### m7 (minor). The learned-rule truth harness is only partly reusable, and the in-sample target is one rule

3.2 reuses `_learned_rule_law`'s `fold_rule` and `harness` (468-590). Their value integral,
`rule_value` (443-462), runs the trapezoid rule on a grid of $W_1 \sim U(-1, 1)$ for each level of
a binary $W_2$. The share law has $W_1, W_2 \sim N(0, 1)$, the cluster covariate $V$ and the latent
$u$, and after B1 the rule varies with all three observed covariates. The refit part transfers;
the integral needs a three-dimensional Gauss-Hermite rule in $(W_1, W_2, V)$ with $\bar Q_0$
integrated over $u$. For the in-sample family the target is the value of the single rule learned
on all rows (`cross_fit=False`, `builtin.py:245-246`), not a fold average.

**Remediation.** Declare the share-law integral and give it a test-10 pin against Monte Carlo.
State the in-sample target in section 2's row and in 5.1.

### n1 (nit). "1% to 3% posterior mass below 0.90" holds for pilots near 0.93 only

Jeffreys mass below 0.90 at 400 draws: 0.088 at a pilot of 0.92, 0.043 at 0.925, 0.019 at 0.93,
0.0023 at 0.94, 0.0001 at 0.95 (E4). Say "from under 0.1% to over 4%, depending on the pilot
reading".

### n2 (nit). The row-level arm's truth is not stated

5.1 (iv) draws $V$ per row "with the same marginal". The joint law of $(W_1, W_2, V, u)$ for a row
is then unchanged, so the population truths equal the cluster-level law's. Say so, so that PR 0
needs no extra truth.

### n3 (nit). `ey_regime` of a `Static` regime and `ey1` are one quantity under two kinds

`regime_mean` covers `ey_regime[Static(1)]` (regime fit) and `arm_mean` covers `ey1` (plain
fit). Their floors can differ, so the same quantity can be labelled differently on two fits.
State that this is intended, or map a static `ey_regime` to `arm_mean`.

## Checks with no finding

- Code claims: every new cite I opened matches at `69f2ff1e7`: `estimator.py:1248-1262`, 2483-2560,
  2585, 2832, 5038-5060, 5168-5205, 5240-5292, 5972, 8888; `results.py:133-157`, 457, 1157,
  1300-1373, 1427-1495, 1544-1650; `base.py:961-1040`, 1049; `cluster.py:538-590`, 735-815;
  `_inference_status.py:175-250`, 284-356; `tmle.py:1555`, 3209, 6317-6345, 7000-7036;
  `data.py:2392-2394`; `regimen.py:1973-1980`, 2611; `policy.py:272`; `policy_variance.py:184-209`;
  `builtin.py:226-262`, 683-701; `few_cluster_floor.py:155-175`, 2133, 2156, 2197;
  `_learned_rule_law.py:1-30`, 139-146, 443-590; `clustered_unequal_laws.py:50-122`.
- Budget and power numbers: `confirm_power.py`, `range_rev3.py` and `sizing_rev3.py` reproduce
  their committed outputs byte for byte (E1 to E3): K = 737, per-key target 0.99932, R_cap 8,000
  for each study, the simulated R of 6,000 in five of five runs, and 577, 1,209 and 3,344 CPU-h at
  R_cap (433, 907 and 2,508 at 6,000). I recounted S-l2's 448 keys by hand from 1.2 item 3: 224
  per family.
- B2's restriction, on the merits. It answers review 2's point. An unrestricted predictive counts
  a red in a truly inadequate cell as chance, and a correct raise is not a chance raise. Each cell's
  restricted pass probability is at least its boundary value (E4), so the cap argument holds, and
  the at-cap two-stage rule at most doubles G1's error at 0.90. m1 is about which R to run, not
  about the rule.
- M1 readings, on the merits: Holm over 112 cells at 0.005 controls the family-wise error under
  any configuration of true coverages at least 0.90. "Inconclusive" at 0.909 is stated, and the
  transfer cells carry that case.
- M6, on the merits: assignment by design gives every cell a fixed count and its full R. The
  overall estimates of a stratified fit read the same (smaller) count, which is conservative.
- Linear-remainder verdict and the theory table: unchanged from review 2 apart from the
  learned-rule row (B1, m7).
- Order of work: PR 0 precedes the confirmation, and S-l1 precedes the `LTMLE` studies.

## Commands

All are run from `$S/tree` (a `git archive` of `69f2ff1e7`) with `OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/user/cleverly-tmle/.venv/bin/python`, one process,
`ulimit -v 2000000`, unless noted. `P=/home/user/cleverly-beta-plans/rows/X54/diag/l-pilot`.

- **E1** `python $P/confirm_power.py > $S/confirm.out; diff $S/confirm.out $P/confirm_power.txt`:
  identical (1.1 s). "a cell fails (Holm, first step) at 2633 covered draws or fewer";
  "all 112 cells at 0.9: P(confirmed) 0.00468"; "one cell at 0.87 ... 0.900"; "one cell at 0.88
  ... 0.355; ... the 12 ATE cells ... 0.995"; "a cell at 0.909: P(adequate) 0.163 ...
  P(inconclusive) 0.837".
- **E2** `python $P/range_rev3.py > $S/range.out; diff $S/range.out $P/range_rev3.txt`: identical
  (13.4 s). Last line: `point min 0.464 max 0.567 dose SD 1.446 shift / SD 0.346`.
- **E3** `python $P/sizing_rev3.py /home/user/cleverly-tmle > $S/sizing.out`; the output, less
  its exit line, is identical to `sizing_rev3.txt` (12.8 s). Lines read: `keys: S-l1 121, S-l2 448,
  S-l3 168; total K 737; per-key target 0.99932`; `S-l1: cells per key median 126, max 1440`, total
  cells 23,615, 124,992 and 67,392; `boundary cell pass at R 6000: G1 0.99999207, all four
  0.99999207`; `simulated study R over 5 pilots [6000, 6000, 6000, 6000, 6000]` for each study;
  `property at R 6000: 433 ... at R_cap 8000: 577`, `907 ... 1209`, `2508 ... 3344`.
- **E4** `python $S/scripts/worst.py`:
  ```
  6000 threshold 5460 0.91 fail prob by true coverage {0.905: '9.04e-01', 0.91: '4.89e-01', 0.915: '7.99e-02', 0.92: '2.31e-03', 0.925: '7.93e-06', 0.93: '2.27e-09'}
    every cell of the three studies at 0.925: expected reds 1.713; largest S-l1 key (1440 cells) P(raise) 0.0114
  8000 threshold 7269 0.908625 fail prob by true coverage {0.905: '8.62e-01', 0.91: '3.25e-01', 0.915: '2.03e-02', 0.92: '1.08e-04', 0.925: '3.05e-08', 0.93: '2.88e-13'}
    every cell of the three studies at 0.925: expected reds 0.007; largest S-l1 key (1440 cells) P(raise) 0.0000
    pilot 0.88: restricted 1-G1 at 6000 1.36e-06
    pilot 0.9: restricted 1-G1 at 6000 9.10e-07
    pilot 0.925: restricted 1-G1 at 6000 3.48e-07
    pilot 0.94: restricted 1-G1 at 6000 1.03e-07
    pilot 0.95: restricted 1-G1 at 6000 2.55e-08
  pilot 0.92: Jeffreys mass below 0.90 0.0880
  pilot 0.925: Jeffreys mass below 0.90 0.0434
  pilot 0.93: Jeffreys mass below 0.90 0.0188
  pilot 0.94: Jeffreys mass below 0.90 0.0023
  pilot 0.95: Jeffreys mass below 0.90 0.0001
  ```
- **E5** `PYTHONPATH=src:. python $S/scripts/probe_rule2.py` (registered law `equal10`, 10
  clusters, `LearnedRule(loss="plug_in")` beside `Static(1.0, "treat")`, `Static(0.0, "none")` and
  `NaturalCourse()`, the study's `point_result`; pairs are (psi, square root of `variance`)):
  ```
  5 tmle_in_sample_known  ey_learned_rule (0.39083, 0.14902)  ey_known_regime[treat] (0.39083, 0.14902)  ate_learned_rule[learned rule vs treat] (0.0, 0.0)
  6 tmle_in_sample_known  ey_learned_rule (0.54985, 0.07131)  ey_known_regime[none]  (0.54985, 0.07131)  ate_learned_rule[learned rule vs none]  (0.0, 0.0)
  6 tmle_stacked_estimated ey_learned_rule (0.54951, 0.07064) ey_known_regime[none]  (0.54951, 0.07064)  ate_learned_rule[learned rule vs none]  (0.0, 0.0)
  7 tmle_in_sample_known  ey_learned_rule (0.58921, 0.19068)  ey_known_regime[treat] (0.58921, 0.19068)  ate_learned_rule[learned rule vs treat] (0.0, 0.0)
  8 tmle_in_sample_known  ey_learned_rule (0.43443, 0.1976)   ey_known_regime[treat] (0.43443, 0.1976)   ate_learned_rule[learned rule vs treat] (0.0, 0.0)
  ```
  The other stacked draws (seeds 5, 7, 8) give fold mixtures, for example seed 8:
  `ey_learned_rule (0.25428, 0.12172)` against `treat (0.41366, ...)` and `none (0.27226, ...)`.
  `$S/scripts/probe_rule.py` is the first version of the same probe (seeds 5 and 6, without
  `none`).
- **E6** `git grep -n "smooth_contrast\|ratio_contrast(\|linear_functional(" 69f2ff1e7 -- src` and
  `grep -rn "transform_estimate(\|derived_bootstrap(\|median_derived(" src` (the derived routes of
  B1 and M1); `grep -n "X129" guide/decisions.md` (the 2026-11-30 decision quoted in the X129 row).

## Remediation (plan rev 4, 2026-11-30)

Rev 4 keeps the base commit `69f2ff1e7`; new cites were opened in the rev 3 author's archive
(`/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-rev3/tree`). New
scripts and outputs in `diag/l-pilot/`: `probe_learned_rule.py`, `time_learned_rule.py`,
`sizing_rev4.py` (README there). No finding was declined; three were adopted with a change (B1,
M1, n3), each for the reason given.

| finding | verdict | where in rev 4 | reason and residual risk |
| --- | --- | --- | --- |
| B1 | adopted with change | 2 (theory table, non-smooth targets, "No learner is a key"), 3.2 (`treatment_terms`, harness), 4 test 13, 5.1 (fits, laws, floors, budget) | The learned-rule fit's outcome learner is the declared study arm, logistic on $(A, W_1, W_2, V)$ with $AW_1$, $AW_2$, $AV$ (a study choice, not a key). Change: the probe showed that on the share law this learner still gives constant in-sample rules on 0.07 (equal) and 0.04 (unequal) of draws at 10 clusters, because the cluster latent moves the fitted treatment coefficient across zero, and on the laws without a modifier the limit rule is "treat all". So the fit moves to four rule laws ($4\,aW_1$ in place of $0.8a + 0.8aV$; strong latent $c=-4, m=8$ and weak $c=3, m=0$), where the rule varies within clusters. The every-draw witness cannot hold at few clusters on any law whose contrast carries the latent (the stricter column of `probe_learned_rule.txt` fails in most cells), so the witness is per cell: share in $(0.05, 0.95)$ on at least 0.90 of draws, median in $[0.25, 0.75]$, constant rules at most 0.05, an SE of 0 at most 0.02. All 20 rule-law cells pass at 6, 10 and 39 clusters; the main-terms mutation fails all 20 (constant rules 0.47 to 1.00). Re-priced at 2.20 times the plain fit with its truth refits (`time_learned_rule.txt`). Risk: the residual degenerate draws (at most 0.02 constant) count as covered with a [0, 0] interval against a 0 truth, an inflation of coverage of at most about 0.002 at 0.90. |
| M1 | adopted with change | Summary, 0, 3.1 (derived estimates), 4 test 8, 7 | The review's alternative: `with_derived_bootstrap` takes the flag from the derived estimate's status (`below_floor=True`, `cluster_floor` the derived floor, 40), otherwise it keeps the inputs' flags. Chosen over re-deriving the rule inside `derived_bootstrap` because one status then labels both intervals of an estimate, and every derived route already ends in `with_derived_bootstrap`. Test 8 has the bootstrap witness and the mutation. Risk: a future route that attaches a bootstrap without `with_derived_bootstrap` escapes it, as for the analytic rule. |
| M2 | adopted (option (a)) | Summary, 1.2 items 2 and 3, 1.3, 2, 3.1 (`MEASURED_FOLLOW_SHARES`, `follow_share`, both classifiers), 3.2 (`kind_floor` without `at_least`, `follow_share_bound`), 4 tests 1, 6 and 13, 5.2, 7 | Keyed on the follow share, the mean over the fit's rows of $\prod_k q_k(A_k \mid H_k)$, read from the data and the declared regimen before any learner, for `LTMLE` rule and stochastic kinds and for the point non-static regime kinds (beside the treated-share range). $f_{min}$ per key from the pilot, as the shift bound. The limit-bound sentence and `at_least` are gone. Option (b) was not taken: it adds about a fifth to S-l2 and S-l3 and bounds only its one adverse rule, while (a) classifies every regimen. Test 1 has the adverse rules of the review as witnesses reading `None`, with a mutation. Risk: the follow share orders mean weights, not their spread across rows; a regimen with the measured follow share but weights concentrated on a few rows is covered by the key, which the docs claim states. |
| m1 | adopted | 5.0 (Target and R), 5.1 to 5.3 budgets, 4 test 13 | Every study runs at R = 8,000. `sizing_rev4.txt`: worst-case expected chance raises 0.0066 at 8,000 and 1.70 at 6,000; largest keys pass with 0.999956, 0.999972 and 0.999986 at 8,000. 0.925 is stated as the registered `EXPECTED_FLOOR_COVERAGE`. Budgets: S-l1 558 property, declared 600 CPU-h (return above 750); S-l2 1,209, declared 1,280; S-l3 3,344, declared 3,520. Risk: none beyond rev 3's at the cap. |
| m2 | adopted | 5.0 (Pass probability), 3.2, 4 test 13 | The boundary value is declared; "each from its pilot posterior" is gone, and test 13 checks `boundary_pass_probability` against `family_pass_probability` at the boundary. |
| m3 | adopted | 5.0 (At the cap), 4 test 13 | "at or above the key's predicted floor (declared before the run)"; the design test lists the at-cap cells (none on the declared design). |
| m4 | adopted | 3.1 (derived estimates), 4 test 8 | `ParameterEstimate.floor_count` records the `fewest_clusters` value the fit used; the choke points compare the smallest input count. Stratified and weighted witnesses with a mutation that counts unique cluster codes. |
| m5 | adopted | 4 test 8 | The non-family witness is a clustered SDR fit; mutation "the rule keys on clusters alone" fails on it. |
| m6 | adopted | 1.2 item 5, 1.3, 2, 7 | Reason `"optimal target needs C3"`; the claim names C3 with $d_1 = d_0$ and gives no learner advice. One correction to the review's argument: on the equal-size laws the sign of the latent-integrated blip is linear in the covariates (the latent enters both arms symmetrically), so the text rests on the misspecified outcome model and, on the unequal laws, the size term, not on representability alone. |
| m7 | adopted | 2 (theory table), 3.2 (`rule_law_value`), 4 test 10, 5.1 (truths) | Three-dimensional Gauss-Hermite in $(W_1, W_2, V)$ with $\bar Q_0$ integrated over $u$, summed over the size law; Monte Carlo pin with a dropped-latent witness. The in-sample target is the value of the one rule learned on all rows. |
| n1 | adopted | 5.0 (Pass probability) | "from under 0.1% (0.95) to over 4% (0.925), and 9% at 0.92". |
| n2 | adopted | 5.1 (diagnosis (iv)) | The row-level arm's joint law is unchanged, so its truths are the cluster-level law's. |
| n3 | adopted with change | 1.2 item 2 ("One quantity, two kinds") | Stated as intended rather than mapped: the regime fit is another fit with its own cells, and mapping its static mean to `arm_mean` would put the regime fit's cells into the shipped `arm_mean` transfer key. |
