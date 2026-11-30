# X54 plan rev 5 (part (l)): review 5

**Verdict: implement.** The minors below are amendments that the implementation PRs can make
where they land (m1 in the S-l1 harness, m2 in `follow_share`, m3 and the nits in the design test
and the plan text). None of them needs another plan review. Plans commit read: `c210dc9f`
(`rows/X54/plan.md` rev 5, with review 4's remediation table, committed at `2fcbda1c`; `c210dc9f`
is a merge of main and changes nothing under `rows/X54`). Checked against rev 4 at `55a3c31e`
through `git diff 55a3c31e 2fcbda1c -- rows/X54/plan.md`. Code read at cleverly-tmle `69f2ff1e7`
from a fresh `git archive` of `src` and `tests` in scratch.

Counts: **0 blockers, 0 majors, 3 minors, 3 nits.**

Scratch: `S=/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review5`
(the tree in `$S/tree`, the reproduced outputs in `$S/out`, and the scripts `saturation.py`,
`saturation_check.py` and `missing_regime.py` in `$S/scripts`). Commands and outputs are listed
at the end (G1 to G7).

## Verified fixes of review 4

| finding | verdict on rev 5 |
| --- | --- |
| M1 | **verified.** The regime fit adds $1\{W_1 < 0\}$ and the propensity-index rule (10 regimes, 5.1), and $f_{min}$ is the largest over the ladder of the smallest per-(regime, law) 5th percentile. `follow_share_rev5.txt` reproduces (G2): bound 0.277 against 0.348 pooled, the favourable six, $1\{W_1 < 0\}$ and a neutral rule below it on at most 0.0001, 0.0029 and 0.0003 of draws at any count. For `LTMLE`, one adverse rule per categorical design in S-l2: bounds 0.009 to 0.401, a neutral rule unmeasured on at most 0.081 of draws at 4 clusters, 0.006 at 10 and 0 at 39 (G2). The stochastic kinds keep one favourable regimen with the narrow claim stated in plain words, which is review 4's second option. Test 13 declares the gated and reported readings and what a failed gated reading does. On the merits see "Statistical merits" below. |
| M2 | **verified.** Two anti-aligned rule laws ($-4\,aW_1$, strong latent). The learned-rule kinds key on the follow share of `realized_arms` (`learned.py:1672-1693`, opened), planning bound 0.354. `probe_learned_rule_rev5.txt` reproduces apart from the CPU line (G3): the interacted learner passes the witness in all 12 anti-aligned cells and the main-terms learner fails all 12. The X129 reading is stated in 2 ("No learner is a key") and is the thread owner's accepted reading. |
| m1 | verified. An SE of 0 on a learned-rule kind counts as withheld and leaves both clauses' ratios (5.0); the SE-0 criterion leaves the witness; the failed-witness consequence is declared (test 13). The reason for not using the latent step is sound. |
| m2 | **verified.** The half-space reduction is exact. On the rule laws $u$ is independent of $(W_1, W_2, V)$ and of the size (`clustered_unequal_laws.py:123-171`, where `w3` is drawn per cluster at 148 independently of the size, and `probe_learned_rule.py`'s `draw`), so $h_a$ is one function per law and $(x_a, z)$ is bivariate normal per size. `rule_laws_rev5.txt` reproduces apart from timings (G4): eight rules within 0.8 MC SE of a $10^7$-row Monte Carlo, the tabulated rule within $8 \times 10^{-8}$ of the adaptive one, the $u = 0$ witness 25 SEs. One gap remains in how the harness obtains the half-space (m1 below). |
| m3 | verified. The split into `learned_rule_contrast_static` and `learned_rule_contrast_natural` is in the kinds table, the sizing and the floors; the per-kind narrative matches `rule_laws_rev5.txt` part 2 (G4). |
| m4 | verified. `STATUS_RECORDS` holds `few_cluster_plugin` (986) and `few_cluster_estimand_plugin` (1037), both `interval="shown"`, so `precedent_status` (1496-1528) decides by table order within the shown tier, and the new record between them gives the declared precedence. The stacked witness at 8 clusters sits above the stacked family floor 6 and below the stacked `arm_mean` entry 10 (1.2 item 1); the fold-evaluated witness at 7 sits below its family floor 8 (`_inference_status.py:183`). Both mutations can fail. `ParameterEstimate` (`influence.py:1073`) has no floor or reason field today, as 3.1 says. |
| m5 | **verified for `LTMLE`, one gap for point fits (m2 below).** The censored-row treatment is statistically right (see below). The weighted mean, the comparison inside `estimand_interval_floor` (which holds the family) and the witnesses with their mutations are in 1.2 items 2 and 3, 3.1 and test 1. |
| m6 | verified. 3.2 puts the fitted learners in each `StudyRecord`'s `limits`, and 7 gives each evidence page the nuisance standard's sentence, including that the main-terms mutation is a design check, not a recommendation. |
| n1 | verified: `few_cluster_floor.py:97` is `EXPECTED_FLOOR_COVERAGE: Final[float] = 0.925`. |
| n2 | verified: `learned.py:421` lists the four losses; 1.2 item 2 and 7 state the plug-in cells and why the loss is not a key. |
| n3 | verified: 1.2 item 2 "Static regimes" states it as intended. The arithmetic holds: with $E[g] = 0.2$, a treatment-independent rule that treats 80% follows on $0.8 \cdot 0.2 + 0.2 \cdot 0.8 = 0.32$. |

## Statistical merits (check 2)

- **Per-regime 5th percentile against the pooled one.** The per-regime bound is the right one. The
  pooled 5th percentile is a quantile of a mixture whose mass is mostly favourable regimes, so it
  says where favourable draws end, not where the measured range ends. The claim needs the lower
  edge of the realized follow shares the cells contain, and that edge is the lower tail of the
  most adverse measured regime. Taking the largest over the ladder puts the bound at the 39-cluster
  percentile (0.277), so at every count at least 95% of that regime's draws, and all of the
  others', lie at or above it, and the bound never claims a value no cell reached. With 400 pilot
  draws per law the 5th percentile is estimated to about 0.01, and the minimum over 70 (regime,
  law) pairs is set by one pair far below the rest, so the minimum adds no material downward bias.
  The follow share is $1/\bar w$ for $\bar w$ the mean weight over rows with a nonzero weight
  (for a rule, $E[1\{A = d\}/g(d \mid W)] = 1$), which is the ordering 1.2 claims. The statement
  that $1\{g < 0.5\}$ is the most adverse deterministic rule of the share law holds, since a rule
  of $(W_1, W_2, V)$ follows on $E[g(d \mid W)] \ge E[\min(g, 1-g)]$.
- **Adverse `LTMLE` rule and its fallback.** The adverse rule (top level when $W_2 < 0$ at node 1
  and when $L_k = 0$ after) goes against the mechanism $0.4W_2 + 0.5L_k$ at every node, as the
  script's law shows, and it is a known rule of the history. The fallback is declared before the
  property run and reads only lost and withheld shares, so it cannot loosen a label. It is keyed on
  readability only, which leaves one informativeness gap (m3).
- **Learned-rule follow-share key.** Sound, and it reads the estimand's own rule. Two fits that
  learn the same rule read the same key, and no learner class, family or setting enters. The
  bound is set by the unequal anti-aligned law at 39 clusters (0.354). Because the learned rule's
  realized follow share varies with the learning as well as with the treatment draw, the measured
  learned rules' own draws fall below the bound more often than the point regimes' do: the aligned
  unequal stacked cell at 6 clusters has its 5th percentile at 0.312 (G3). That errs toward the
  label. Test 13 reports these readings; see n1.
- **Witness-failure consequence.** Conservative and terminating: a failed cell puts the
  learned-rule kinds' cells at that count below floor, which can only raise the floor, and the
  known-regime and natural-course kinds of the same fit are untouched, which is right because their
  estimands do not depend on the rule varying. The risk the author names is real: at a true
  constant-rule share of 0.04, a 400-draw cell exceeds 0.05 with probability 0.127 (G6), so the
  in-sample learned-rule floor may start above 6 on the aligned unequal law.
- **Censored rows in the `LTMLE` follow share.** Right. With $U_i$ the indicator of staying
  uncensored, $E[U \prod_k 1\{A_k = d_k\} / \prod_k g_k G_k] = 1$, so the follow share with censored
  rows at 0 is again $1/\bar w$ for the weights the final node uses, censoring weights included.
  Counting a censored row through its reached nodes, as rev 4 did, breaks that identity. On curve
  designs the one share per fit is the final-node share, which is the smallest over the horizons
  and errs toward the label at early horizons. A row whose event comes at node $k$ carries the
  product through $k$ at every later horizon, so counting it through $k$ matches its weight. The
  same reasoning applies to point fits with a missing outcome, which rev 5 does not cover (m2).
- **Exact bivariate-normal truths.** The reduction is exact for every half-space rule, and the
  reproduction confirms it (G4). The fit's rule, though, is a half-space only where the two arm
  predictions do not both round to the same float (m1).

## Reproductions (check 3)

- `sizing_rev5.py /home/user/cleverly-tmle 2.20`: identical to `sizing_rev5.txt` (G1).
- `follow_share_rev5.py`: identical apart from the CPU line (241 s against 239 s) (G2).
- `probe_learned_rule_rev5.py 100`: identical apart from the CPU line (93.1 s against 93.5 s) (G3).
- `rule_laws_rev5.py`: identical apart from the per-rule CPU times and the per-draw cost (35.3 ms
  against 38.8 ms) (G4). Every value, MC estimate and difference matches.

## Nuisance learners (check 4, X129)

No floor, status, qualifier or reason in rev 5 keys on a nuisance learner. The new keys are the
follow share of a declared regime or regimen (data and declaration only, weighted, with censored
rows at 0), the follow share of the learned rule (`realized_arms`, the estimand's own rule, which
is the thread owner's accepted reading), the bounds from the pilot, and `floor_count`. The
learned-rule witness and its consequence gate the study design and can only raise a floor; the
floor is a count that holds for every learner. The `LTMLE` fallback reads lost and withheld shares.
The one learner read stays the few-cluster regime gate (`_support.py:813`, 856). Learners named:
the package `GLM`, the declared known mechanisms, the `GLM` classifier of the ratio route and the
treatment-interacted logistic outcome learner of the learned-rule fit, each a study arm that
isolates the estimator, listed in the `StudyRecord` limits and described as such on the evidence
pages (m6 of review 4).

## Findings

### m1 (minor). The half-space truth can differ from the fit's rule where both arm predictions round to 1.0

3.2 computes the learned-rule truth as the value of $1\{z > 0\}$ with $z = b_0 + b^\top(W_1, W_2,
V)$. The fit's plug-in rule is `plug_in_arm` (`_nuisance.py:2128-2146`): the argmax of the two arm
predictions, clipped to $[0, 1]$, with a tie sent to arm 0. The harness's refit rule `_blip`
(`_learned_rule_law.py:429-440`) does the same. Where both fitted logits exceed about 37, both
predictions are exactly 1.0, the rule assigns arm 0, and the half-space may assign arm 1. With
`C=1e6` at 6 clusters the fit is near separation on some draws (largest coefficients 60 to 730).
G5 refits the interacted logistic on 200 in-sample draws per cell and compares the two rules on
$2 \times 10^5$ covariate rows. At 6 clusters 2 to 5 draws in 200 disagree somewhere. One draw in
200 on the unequal aligned law disagrees on 0.150 of the covariate mass, and on every disagreeing
row both predictions are equal, mostly at 1.0 (G5b). At 10 clusters no draw disagrees. The rule-L4
check compares `_blip > 0` with the fit's rule on rows, so it passes on these draws, and the truth
would be the value of a different rule. The effect is confined to the smallest counts and to about
half a percent of draws, and a wrong truth there mostly adds a miss, so it is not a major. The plan
also does not say how the harness reads $(b_0, b)$, which `fold_rule` returns only as a callable.

**Remediation.** In 3.2, read $(b_0, b)$ from the refit model's coefficients on $A$ and on
$A \cdot (W_1, W_2, V)$. Check on the fit's rows and on a fixed reference sample of covariates
that $1\{z > 0\}$ equals `_blip(model, w) > 0`. On a draw where they differ, compute the realized
rule's value by Monte Carlo over $10^6$ rows ($u$ by quadrature; MC SE about 0.0005, 0.01 SD at an
SE of 0.05), and report the count of such draws per cell. Add a test-10 witness: a constructed
saturated fit whose half-space and plug-in rule differ, where the harness must take the realized
rule.

### m2 (minor). A point fit with a missing outcome counts the unobserved rows as followers

An in-sample clustered regime fit with `delta=` runs (G7: `TMLE(cross_fit=False)` with a known rule
and 35 missing outcomes of 200 returns `ey_regime` and `ate_regime`; the cross-fitted fit is refused
for regime targets, `tmle.py:4475-4490`). The learned-rule fit has the same in-sample path.
`point_fit_floor_family` (`_support.py:1170-1195`) does not read the missingness, so such a fit is
in a floor family and reads `regime_mean`. The point follow share of 1.2 item 2 is
$\sum_i w_i q^*(A_i \mid W_i) / \sum_i w_i$, and a row with $\Delta_i = 0$ counts as following
although it carries no weight. That is the inconsistency rev 5 removed for censored `LTMLE` rows,
and here it moves the share up, toward a covered reading.

**Remediation.** Define the point follow share with $\Delta_i$ in the product, as the `LTMLE` share
does with $U_i$. `follow_share` already takes `uncensored=`, so pass the outcome's observation
indicator. Add a test-1 witness: a missing-outcome point fit whose unobserved rows all follow the
rule, which must read `None` under a patched bound, with the mutation that ignores $\Delta$.

### m3 (minor). The `LTMLE` fallback reads only readability, so a readable but red adverse rule moves the whole design's rule kinds to 40

5.2 drops the adverse rule from a design's rule kinds only when its cells lose or withhold more
than the failure bound at 39 clusters. On the deep end-of-study designs the adverse rule follows
on 0.014 to 0.018 of rows, under one row per cluster of 40 (G2). Its cells may be readable at 39
and still red at every count. Since a kind is one floor, `rule_mean` and `rule_contrast` of that
design would then read 40 and the favourable rule's measurement would be lost. Both possible
claims are honest: the wide range at the floor the adverse cells allow, or the narrow range at the
favourable rule's floor. Choosing between them from the pilot (fresh draws, before the property run)
does not loosen a label, because the property run then measures the chosen regimens.

**Remediation.** Extend the declared fallback: a design also takes the narrow claim when the
adverse rule's pilot-predicted floor is 40, or exceeds the favourable rule's by more than a
declared margin, and the design test lists those designs. Otherwise state in 5.2 that a red
adverse rule at 39 puts the design's rule kinds at 40, and why that is accepted.

### n1 (nit). The learned-rule keys' noise readings are not defined as gated or reported, and reading (ii) has no witness

Test 13 says the design test "reports each learned-rule key's $f_{min}$ and its two noise readings
as for the regime keys". For the regime keys, reading (i) for the favourable regimes is gated at
0.01. For the learned-rule keys a 0.01 gate would fail by plan: the aligned unequal stacked cell's
5th percentile at 6 clusters is 0.312, below the bound 0.354, so more than 0.05 of a measured
learned rule's draws fall below it (G3). Reading (ii) uses "the test-1 witness on the study law",
and the learned-rule witness of test 1 has no adverse rule below $f_{min}$. State that both readings
are reported only for the learned-rule keys, and define (ii) (for example, the main-terms learner's
realized rules, or drop it).

### n2 (nit). Two figures in 1.2 item 2 quote one size law

"A constructed rule twice as adverse ... reads covered on 0.15 of draws at 6 clusters, 0.10 at 10"
quotes the equal law. The unequal law reads 0.169 and 0.112 (G2). Write "0.15 to 0.17" and "0.10 to
0.11".

### n3 (nit). 3.2 and test 10 quote different agreement figures for one check

3.2 says the exact value agrees with a $10^7$-row Monte Carlo "within 1.3 MC SEs"; test 10 says
"within 0.8 SE". The 0.8 figure is against the script's own $10^7$-row Monte Carlo; the 1.3 figure
is against review 4's $2 \times 10^7$-row reference (G4). Name the reference beside each figure.

## Checks with no finding

- New and moved cites opened at `69f2ff1e7`: `_inference_status.py:183`, 202-209, 381-414,
  986, 1037, 1496-1528; `influence.py:1073`; `learned.py:375-390`, 421, 1647-1693;
  `_nuisance.py:1581-1585`, 2128-2146; `_learned_rule_law.py:429-440`, 468-540, 584;
  `tmle.py:455-560`, 4470-4490, 4555-4600; `_support.py:870-890`, 925-945, 1146-1195;
  `clustered_unequal_laws.py:60-200`; `few_cluster_floor.py:97`.
- Budgets: S-l1 261.3 CPU s per replicate, 581 CPU-h at 8,000, declared 640; S-l2 645.2, 1,434,
  declared 1,520 (the adverse rule 224 CPU-h, 64 node-regimen units: 24 on the end-of-study
  designs and 40 on the curve designs); S-l3 unchanged at 3,344, declared 3,520 (G1).
- Sizing: 740 keys, per-key target 0.99932; the largest keys (1,800 cells for stacked
  `regime_mean`, ten regimes against eight; 1,824 for an S-l2 `rule_contrast`) pass at 8,000 on the
  boundary (0.999945 and 0.999944); worst-case expected chance raises 0.0076 at 8,000 (G1).
- The gated noise readings have margin: point (i) at most 0.0029 against 0.01; `LTMLE` favourable
  and neutral at most 0.094 and 0.081 at 4 clusters against 0.15, 0.022 and 0.006 at 10 against
  0.05 (G2).
- Clause 1 by kind on the rule laws: each kind except `learned_rule_contrast_natural` keeps a
  licensed law of each size type (the weak laws for `learned_rule_mean` and `natural_course_mean`,
  the strong ones for `learned_rule_contrast_static`), per `rule_laws_rev5.txt` part 2.
- `estimand_interval_floor(..., follow=...)`: a static regime and every kind without a magnitude
  pass `follow=None`, so `Static(1)` keeps `regime_mean` (n3 of review 4), and a key without an
  entry but with a follow share reads unmeasured, which errs toward the label.
- Linear-remainder verdict, theory table and order of work: unchanged apart from the six rule laws,
  which stay non-exceptional (the blip $\pm 4W_1$ varies continuously).

## Commands

Run from `$S/tree` (a fresh `git archive` of `69f2ff1e7`) with `OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=src:. /home/user/cleverly-tmle/.venv/bin/python`,
one process at a time, `ulimit -v 2000000`. The scripts in `$S/scripts` run with `python -I`
unless they import the package. `P=/home/user/cleverly-beta-plans/rows/X54/diag/l-pilot`.

- **G1** `python $P/sizing_rev5.py /home/user/cleverly-tmle 2.20 > $S/out/sizing.out; diff
  $S/out/sizing.out $P/sizing_rev5.txt`: identical (1.8 s wall).
- **G2** `python $P/follow_share_rev5.py > $S/out/fs.out; diff $S/out/fs.out
  $P/follow_share_rev5.txt`: one differing line, `cpu 241 s` against `cpu 239 s` (4 min wall).
  Figures used above, from that output: `J=6 constructed witness (doubled index) at or above
  f_min: equal 0.1455, unequal 0.1690`; `J=10 ... equal 0.1020, unequal 0.1123`;
  `(3, 3, none, end) pop ... adverse 0.018`; `(3, 3, censored, end) pop ... adverse 0.014`.
- **G3** `python $P/probe_learned_rule_rev5.py 100 > $S/out/plr.out; diff $S/out/plr.out
  $P/probe_learned_rule_rev5.txt`: one differing line, `cpu 93.1 s` against `cpu 93.5 s`. From
  it: `unequal_rule J=6 stacked_estimated interacted ... follow share q05/q50/q95 [0.312, 0.494,
  0.648]`; `smallest 5th percentile ... J6 0.312, J10 0.300, J39 0.354; planning bound 0.354`.
- **G4** `python $P/rule_laws_rev5.py > $S/out/rl.out; diff $S/out/rl.out
  $P/rule_laws_rev5.txt`: the differing lines are the bracketed CPU times of seven rules, the
  per-draw cost (`35.3 ms` against `38.8 ms`) and the total CPU line; every exact value, MC
  estimate, SE and difference matches (2 min 40 s wall).
- **G5** `python -I $S/scripts/saturation.py` (sklearn `LogisticRegression(C=1e6)` on
  $(A, W_1, W_2, V, AW_1, AW_2, AV)$, in-sample on the probe's rule laws; the plug-in rule
  $\arg\max$ of `predict_proba` with ties to arm 0, against $1\{b_0 + b^\top w > 0\}$ on $2 \times
  10^5$ covariate rows; 200 draws per cell):
  ```
  J=6 equal t=+4: draws 200; draws with any mismatch 4; mean mismatch share 0.0003; max 0.0638
  J=6 equal t=-4: draws 200; draws with any mismatch 2; mean mismatch share 0.0000; max 0.0007
  J=6 unequal t=+4: draws 200; draws with any mismatch 5; mean mismatch share 0.0008; max 0.1497
  J=6 unequal t=-4: draws 200; draws with any mismatch 2; mean mismatch share 0.0001; max 0.0141
  J=10 equal t=+4: draws 200; draws with any mismatch 0; mean mismatch share 0.0000; max 0.0000
  J=10 equal t=-4: draws 200; draws with any mismatch 0; mean mismatch share 0.0000; max 0.0000
  J=10 unequal t=+4: draws 200; draws with any mismatch 0; mean mismatch share 0.0000; max 0.0000
  J=10 unequal t=-4: draws 200; draws with any mismatch 0; mean mismatch share 0.0000; max 0.0000
  ```
  **G5b** `python -I $S/scripts/saturation_check.py` (the J=6 unequal $t = +4$ cell, per
  disagreeing draw):
  ```
  draw 36: mismatch 0.0006; in it p1==p0 1.000, p0==1.0 0.984, half-space treats 1.000; max |coef| 78.8
  draw 53: mismatch 0.0000; in it p1==p0 1.000, p0==1.0 1.000, half-space treats 1.000; max |coef| 731.0
  draw 91: mismatch 0.0000; in it p1==p0 1.000, p0==1.0 1.000, half-space treats 1.000; max |coef| 319.4
  draw 144: mismatch 0.1497; in it p1==p0 1.000, p0==1.0 1.000, half-space treats 1.000; max |coef| 203.2
  draw 161: mismatch 0.0000; in it p1==p0 1.000, p0==1.0 1.000, half-space treats 1.000; max |coef| 59.8
  ```
- **G6** (inline, `scipy.stats`): `binom.sf(20, 400, p)` = 0.0001, 0.0105, 0.1273 at p = 0.02,
  0.03, 0.04.
- **G7** `python $S/scripts/missing_regime.py` (20 clusters of 10, about 20% of outcomes missing,
  `delta="D"`, `interventions=[Static(1.0, "treat"), Rule(..., name="w1pos", rule_kind="known")]`):
  ```
  cross_fit False runs: {'ey_regime[treat]': ..., 'ey_regime[w1pos]': ..., 'ate_regime[w1pos vs treat]': ...}
  cross_fit True CapabilityError Cross-fitted TMLE with missing outcomes (delta=) has two audited stacked CV-TMLE contracts, ... No audited result covers regime targets under cross-fitting with missing outcomes. X53 ...
  ```
