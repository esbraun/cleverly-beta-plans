# X54 plan rev 2.1 (part (l)): review 2

**Verdict: amend then implement.** Plans commit read: `057dfd40` (`rows/X54/plan.md` rev 2.1; rev 2
at `7773472d`, diffed against `2b8b98f5`), pilots `rows/X54/diag/l-pilot/`. Code read at
cleverly-tmle `69f2ff1e7` through `git show`. The working tree's `tmle.py` and
`_summary/vocabulary.py` differ from that commit, so every run below used a `git archive` of
`69f2ff1e7` (`src`, `tests/*.py`, `tests/studies`) in scratch.

Counts: **2 blockers, 7 majors, 10 minors, 3 nits.**

Scratch: `S=/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review2`
(`power.py`, `pilot_noise.py`, `time_point.py`, `time_ltmle.py`; tree in `$S/tree`). The commands
and their outputs are listed at the end (D1 to D7).

## Verified fixes of review 1

| finding | verdict on rev 2 / 2.1 |
| --- | --- |
| B1 | **partly.** The confirmation exists (5.1), the ATE and arm means are gated as transfer checks on every new law, and the consequence is declared (5.4). But the confirmation's reading cannot refute (M1 below), and it runs before its laws and truths exist (M2). |
| B2 | verified. The kinds `contrast_always_never` and `arm_mean_always_never` are separate from `*_static`, `first` is test 1's and test 7's witness, and `_static_arm` (`estimator.py:5282-5292`) is replaced as described. |
| M1 | **partly.** 1.1 to 1.3 now cover every `TARGETS` group (D7: mean, att, atc, regime, ipsi, mtp, effect_modification(_ratio), msm). New problems: the theory claim behind leaving learned rules unmeasured (M3), and kinds that cover user-set magnitudes no cell measures (M4). |
| M2 | **partly.** `contrast` is covered. `ratio()`, `rmst()` and the stored restricted means are not (B1). |
| M3 | **partly.** Test 7 exists. Its declared list misses a floor that falls (M5). |
| M4 | **not fixed.** The new per-key rule cannot terminate on 400-draw pilots, and it drops the control clauses (B2). |
| M5 | verified. Known and estimated mechanisms are gated together on every design (5.2). |
| M6 | verified. `PanelKnownMechanism(design, role)` takes the design explicitly, and test 11 has a column-swap mutation. |
| M7 | verified. `hazard_range.txt` reads 0.217 to 0.703 and `end_range.txt` 0.407 to 0.776 (reproduced from the scripts, which are deterministic). The scripts approximate two regimens (m7). |
| M8 | verified. Fold-evaluated ATT and ATC are exempt from the unequal-size rule, and a terminal rule is declared (S-l1 two steps, S-l2 one). |
| m1 | verified: 0.978 (C9). |
| m2 | verified. The readings are labelled as coming from the law without $aV$, and the re-pilot is declared. |
| m3 | verified. `probe.py:23` loops over four fits, `read_pilot.py:4` takes a glob, and `probe.txt` is regenerated. |
| m4 | verified (test 2). |
| m5 | verified (6, 3.1). |
| m6 | verified (7). Every file that names `few_cluster_estimand_plugin` in `docs/` is listed. |
| m7 | verified (5.2, test 14). |
| m8 | adopted, but **its direction was wrong**, and that comes from this reviewer. Keying censoring on the declared columns lowers a floor (M5). |
| m9 | verified. D5 reproduces the one-thread rates (cross-fitted 0.060 s and in-sample 0.037 s at 10 clusters). The rates are not flat in $J$ (m5). |
| m10 | verified (1.2 item 1). |
| n1 to n4 | verified. |
| coordinator note (rev 2.1, X129) | **no finding** on learner keys. No floor, status or qualifier in the plan names a learner class, family or setting. `point_floor_family` reads method, scheme, repeats, the declared mechanism (`treatment_probabilities=`), foldwise and `g_bounds` (`_inference_status.py:284-330`). `longitudinal_floor_family` reads the recursion, cross-fitting and repeats (333-356). `PanelDesign` and the kinds read the data, the regimen and the names. The one learner read is `adaptive_nuisance` (`_support.py:813`, 856), and the plan leaves it alone. One related gap, the ratio *route* (an estimator construction X129 lets the library read), is m10. |

## Findings

### B1 (blocker). The derived-estimate rule misses `ratio()`, `rmst()` and the fit's stored restricted means, and these labels loosen after S-l2

3.1 applies the 40-cluster rule in `TMLEResult.contrast` (`base.py:961`), in the `LTMLE` result's
`contrast` (`estimator.py:2483`), and in "the ratio helper they share". Those two methods share
`smooth_contrast`, not a ratio helper. Other derived routes on floor-family results take their
inputs' statuses through `inference_status` (`results.py:133-157`):

- `TMLEResult.ratio` (`base.py:1049`, calling `ratio_contrast` at 1127) and `LongitudinalResult.ratio` (`estimator.py:2585`, `ratio_contrast` at 2707 and 2720);
- `LongitudinalResult.rmst` (2832), through `_linear` (2988) and `linear_functional` (`results.py:1427-1495`, whose docstring says "the status and the covariance rule are inherited");
- the restricted means a fit stores under `restricted_horizons=` (`_restricted_estimates`, `estimator.py:1248-1262`, `linear_functional`). The fit computes these, and 1.1 does not list them.

Today a clustered curve risk reads the default 20 (`estimator.py:5044-5048`, `not data.reports_curve`), so
an RMST inherits 20. Once S-l2 registers a risk floor such as 9 on a survival design ("a curve
design's kind covers every horizon"), an RMST or a risk ratio from `ratio()` reads unlabelled from 9.
No cell measures it. That label is looser than today's, which check 3 forbids, and it is the gap
of review 1's M2 on another route. Test 7 does not catch it, because the loosening comes in PR 4,
not PR 1. Test 8 covers `contrast` only.

**Remediation.** Apply the rule at the choke points, `smooth_contrast` and `ratio_contrast`
(`linear_functional` calls the first), with the floor family the result records. Do not apply it
in the public methods. Add the stored restricted means to 1.1 and 1.3 (unmeasured, or a measured
kind of S-l2). Give test 8 one witness per route: `contrast`, point `ratio`, `LTMLE` `ratio`,
`rmst` and a stored restricted mean. Add a mutation that applies the rule only in `contrast` and
must fail.

### B2 (blocker). The per-key sizing rule cannot terminate on the declared pilots, and it leaves out the control clauses

5.0 sets a key's R as the smallest of 4,000, 6,000, ... with **no cap** at which
`key_pass_probability` (the product of the plug-in G1 and G2 pass probabilities over the key's
cells "at or above its predicted floor, at their pilot coverage") reaches 0.95. The rule fails in
three ways.

1. **It does not terminate.** The pilots are 400 draws per cell, so a cell's coverage SE is about
   0.013. A key holds 60 to about 900 cells. One example is `contrast_static` on a 3-node,
   3-level competing design: 2 pairs, 3 horizons, 2 causes, 2 sizes and 2 mechanisms give 48
   cells per count, 912 over 19 counts. Some pilot cell then reads near or below 0.90 by noise
   alone. For that cell no R reaches 0.95, and the study's R is "the largest of its keys'". D2
   simulates keys whose every cell truly covers 0.93: for 180 cells, the rule found no R up to
   200,000 in 40 of 40 simulations. For 60 cells it found none in 33 of 40 (median R 20,000 for
   the rest). At a true 0.94 with 180 cells, 9 of 40 find none (median 28,000). One deciding cell
   needs R = 16,000 at 0.91 and 64,000 at 0.905 (D1). The planning figure R = 10,000 and every
   budget do not follow from the declared rule.
2. **"Predicted floor" is undefined.** The existing `expected_floor`
   (`few_cluster_floor.py:2186-2196`, threshold `EXPECTED_FLOOR_COVERAGE = 0.925`) would select
   exactly the cells whose pilot read high, so a plug-in on them is optimistic (winner's curse).
   The pilots also run at 5 (S-l1) or 7 (S-l2) counts, not at every ladder count. That leaves the
   sizing undefined at the counts the pilot skips.
3. **It drops the controls.** `arm_mean_floor` fails a cell when its positive *or* its control
   fails (`few_cluster_floor.py:2034-2039`). So a clause-2 red raises a floor exactly as a G1 red
   does. The existing `family_pass_probability` (2196-2222) multiplies in
   `control_pass_probability`. The new `key_pass_probability` does not, so it overstates each
   key's pass probability.

A target of 0.95 per key, over roughly 700 keys in the three studies, also leaves an expected
count of chance raises up to about 35 (0.05 times the number of keys at the target). The plan
reports that count and does not bound it. Each chance raise ships a raised floor, and in S-l1's
transfer keys a raised family-wide fit floor (5.4).

**Remediation.** Size on the predictive G1 (`predictive_g1`, 2156-2165: the Jeffreys posterior of
the pilot hits), times G2, times both control clauses, as `family_pass_probability` does. Define
the predicted floor before the pilot, and interpolate pilot coverage between pilot counts, or
pilot every ladder count. Set the target study-wide, for example at most 0.5 expected chance
raises over all keys, which is a per-key target of 1 − 0.5/K. Cap R, and declare what happens at
the cap: the cells the cap leaves underpowered are listed, and a red there reads `below floor
(finite-sample)` only after a declared re-run on a fresh stream. Recompute the budgets from that
rule.

### M1 (major). The confirmation cannot refute, and its defect test fires on an expected property

The reading is "**confirmed** when a cell of the ATE at or above 6, or of `ey0`/`ey1` at or above
10, fails G1 at 3,000 draws". The cells are 4 configurations × 2 laws × 6 counts for the ATE (48)
plus 4 × 2 × 4 counts × 2 arm means (64), so 112 gating cells. D1: G1's threshold at 3,000 is 2,743
covered (0.9143). With every cell at a true 0.925, which clears the 0.90 the gate protects, the
chance that some cell fails is **0.78**. At 0.92 it is 1.00, and only at 0.93 does it fall to 0.05.
The committed in-sample medians are 0.930 (review 1 C6), so "confirmed" is close to certain
whether or not the share law has a shortfall. Power against the reviewed reading (0.909) is 0.84
per cell. That part is adequate.

The diagnosis's example of a defect is "the oracle covering and the package SE below the oracle
SE beyond the empirical SD's error". At $J = 10$ with about 100 rows, the cluster sandwich built on
estimated nuisances is expected to fall below the oracle SE. That is a finite-sample property the
floor exists to label, not a bug. The cluster-level $V$ in the outcome and propensity models also
spends cluster degrees of freedom that $t_{J-2}$ does not count. As written, the example would
send an expected property to "fix it in its own PR first", which is a method change outside this
row's scope.

**Remediation.** Declare three readings per cell from the 99% Clopper-Pearson interval: fail when
the upper end is below 0.90, adequate when the lower end is at least 0.90, inconclusive
otherwise. Use Holm adjustment over the 112 cells. "Confirmed" then needs at least one adjusted
fail. Define a defect as a discrepancy against an independent recomputation, for example the
cluster sandwich recomputed from the stored curves, or the refit with the true nuisances
reproducing the oracle. Read an SE shortfall without a discrepancy as finite-sample: it goes to
S-l1's transfer cells, not to a fix PR. Optionally report a $t_{J-2-p_c}$ arm, with $p_c$ the
number of cluster-level model terms, as a diagnostic only.

### M2 (major). The confirmation runs before its laws and truths exist

Step 2 (8) runs the confirmation on the declared share laws, with the $0.8\,aV$ term, on a
`confirm` stream. But the `clustered_unequal_laws` keywords, the exact Gauss-Hermite truths and
their test-10 pins arrive in step 5, and `stream_seed(STUDY, ...)` belongs to the S-l1 module
(3.2), also step 5. Coverage at 3,000 draws resolves about ±0.01. A truth that is off by part of an
SE can confirm or hide the shortfall. Review 1's m2 found the pilot law differing from the
declared one in exactly this way.

**Remediation.** Move the share-law keywords, their exact truths for the ATE, `ey0`, `ey1` and ATT,
test 10's Monte Carlo pins for those truths, the pin of the registered draws, and the `confirm`
stream into step 2, ahead of the run. That can be a small PR, or code the confirmation imports.

### M3 (major). The theory claim behind leaving learned-rule values unmeasured is new and contradicts the accepted position

1.3 leaves `ey_learned_rule`, `ate_learned_rule` and the optimal-rule values unmeasured because
"Plan A 2.1's cluster-as-unit argument is written for a fixed parameter; for a data-adaptive one it
needs that limiting-rule condition at the cluster level, which no source writes. Missing theory
blocks this claim". Then F28 gains it as a named theory gap. This is new in rev 2, and it conflicts
with the accepted item "no new theory is needed for clustered intervals at few clusters". With
clusters as the iid units and the rule learned on whole-cluster folds, van der Laan & Luedtke
(2015) Theorem 6 applies with the observation $O_j$ set to the cluster. That is the same move plan
A makes for fixed parameters. C3 (a limiting rule) is a property of the rule learner, not of the
dependence. The target is also measurable. The fold-average value of the learned rules has a
truth per draw under the known law, which is what `learned-rule-cvtmle-boundary` computes in IID
(audit row 71, 0.894 and 0.895 where C3 fails). And in IID the package keeps `influence_curve`
for that estimate (same row).

If the claim were right, missing theory would block the claim at *every* $J$. The plan labels only
below 40, so the unlabelled interval at 40 or more would be unsupported. Either way the plan is
inconsistent. The same applies to the data-tuned caps, `FittedPolicy` and `ratio_trim=`.

**Remediation.** Preferred: measure the fixed-rule kinds and the learned-rule value in S-l1, with
a per-draw truth for the fold-average value, as the boundary study computes it. Otherwise keep
them under `unmeasured_estimand_plugin` with the true reason, "not measured below 40 clusters".
Make no theory claim, and add no F28 theory gap.

### M4 (major). Kinds over a user-set magnitude are measured at one or two values and keyed for all of them

1.2 item 2 says a kind "covers only estimates that a study measures together". Yet:

- `ipsi_*` is measured at δ ∈ {0.5, 2};
- `tilt_*` at ratio 2.0;
- `shift_*` at a shift of 0.5;
- `stochastic_*` and `regime_*` at one $q$ and one rule ($1\{W_1>0\}$, half the rows);
- the `msm_*` and projection kinds at one working model.

Each kind then holds for every δ, ratio, shift, $q$, rule and model. These magnitudes are
configuration that the fit reads before any learner, not laws, so the accepted rule that a law is
not a key does not cover them. As δ → ∞ an IPSI mean tends to the always-treat arm mean. A
shift of several dose SDs puts mass where the density ratio is extreme. A rule that treats 3% of
rows behaves like one arm mean. 1.3 uses the same argument to exclude four arms: the share
carrying the cluster effect changes, so the measurement does not bound it. If a measured kind
floor lies below the default (10 or 20), these unmeasured magnitudes read less label than they do
today.

**Remediation.** Key each kind on the measured range of its configuration, readable before any
learner (δ in [0.5, 2], tilt ratio, shift in units of the observed dose SD, the working model's
term count), with `None` outside it. Or set the entry to at least the `arm_mean` entry for the
kinds whose limit is an arm mean (IPSI, tilt, stochastic, rule). Or measure a declared grid of
magnitudes. Add a test-1 witness that a magnitude outside the range reads `None`.

### M5 (major). PR 1 lowers a floor that test 7's declared list does not name: declared censoring without an event

Today `measured_design` requires `data.has_censoring is censored` (`estimator.py:5270`), and
`has_censoring` means declared columns *and* a realized event (`data.py:2392-2394`). A cross-fitted
2-node binary panel with declared censoring columns and no event therefore reads unmeasured today:
default 20 for the contrast and the arm means. Under rev 2 (m8: declared columns) it is
`(2, 2, declared, end)`, which reads 4 and 9 after PR 1. A floor falls. That contradicts "PR 1
lowers no floor", and test 7 as specified would fail on it. Item (c) covers only the in-sample
mirror case.

The fix review 1 asked for was wrong. With declared columns and no event, the censoring fit is
trivial, and the estimator is the uncensored estimator. Its design is `none`, which S-l2
measures.

**Remediation.** Key `censoring` on a realized event (`has_censoring`), so that "declared, no
event" reads `"none"`. Record that in `PanelDesign`'s docstring and the docs. Test 3 then asserts
"declared without events reads none", with a mutation that reads the declared columns and must
fail. Drop item (c) from test 7, which the change makes unnecessary.

### M6 (major). A cluster-level stratum is measured on $J$ but labelled on the clusters per stratum

The package counts the fewest positive-mass clusters "in total or in one baseline stratum"
(`cluster.py:740-748` and 812-815, `strata=prepared.strata` at `tmle.py:7006` and 7029). For
`S_cluster = 1{V > 0}` that is about $J/2$, and it varies by draw. The ladder, `kind_floor` and
the shipped entry are indexed by $J$. A floor $F$ read on $J$ is then applied to a count of about
$F/2$ per stratum. Draws with fewer than 3 clusters in a stratum withhold, and their misses then
set the "finite-sample" floor. The shipped number describes no measured cell. This is
conservative in direction, but the docs claim would be wrong. The same holds for row-level strata
on the unequal laws with small clusters.

**Remediation.** Record the package's count, the fewest clusters per stratum, on each draw. Index
the stratified fits' cells by that count, or declare $J$ cells that condition on it. Run
`kind_floor` for `stratum_*` on the package's count. Pilot the distribution of that count.

### M7 (major). S-l2's continuous designs declare a plan the package refuses

5.2 gives the continuous designs `Shift(0.5, cap=None)` and "the static plan at dose 0 at every
node (`never`)", and 1.2 defines `policy_contrast` as "it against a static plan". But
`refuse_continuous_assignments` (`regimen.py:1973-1980`) refuses a static dose at a continuous
node: it is not pathwise differentiable. So the `never` level and every `policy_contrast` cell
cannot be fit. `budget_rev2.py` already prices "policy, natural".

**Remediation.** Contrast the policy with the natural course (or a second shift). Define
`policy_contrast` that way in 1.2, 1.3 and the theory table. Fix 5.2's regimens and the range
check, and add the probe to step 3.

### m1 (minor). "10,000 for 400 cells" contradicts the rule

`key_power.txt`: at 0.92 a 400-cell key reaches 0.958 at R = 8,000, so the rule gives 8,000, not
10,000 (5.0). This is moot once B2 is fixed.

### m2 (minor). `panel_design` does not refuse unequal level sets, and test 3 has no out-of-grid witnesses

The rule "every node categorical with values inside {0, ..., L-1} and some node observes L-1"
classifies node 1 on {0, 1, 2} with node 2 on {0, 1} as `levels=3`. 1.3 says nodes with different
level sets lie outside the grid. Say which is intended. Add test 3 witnesses that read `None`, each
with a failing mutation: 4 nodes, 4 levels, held, mixed, a repeated outcome, 3 continuous nodes,
and 1 continuous node with censoring.

### m3 (minor). A `DynamicRegimen` with only constant nodes reads `rule`

`regimen_kind` sends a known `DynamicRegimen` "whose nodes are constants or rules" to `"rule"`. So
`DynamicRegimen("x", (1, 1), rule_kind="known")` takes `rule_mean`, while the identical
`Regimen((1, 1))` takes `arm_mean_always_never`. Classify by the node values first.

### m4 (minor). Where the per-estimate reason lives is not specified

1.2 item 5 says the status text "names the reason class of 1.3". A status record
(`_inference_status.py:940-1030`) has one text per status. Say where the reason is stored per
estimate (for example on the estimate, beside `estimand_floors`), and test it.

### m5 (minor). The `LTMLE` rates are not flat in $J$ with one thread

D5, one BLAS thread, cross-fitted / in sample: J4 0.064 / 0.042, J10 0.060 / 0.037, J20 0.069 /
0.043, J39 0.086 / 0.048. "Flat in $J$" rests on the multithreaded run. Weighted over the
cross-fitted ladder (mean $J$ about 14), the J10 rate understates the cost by about 8%, inside the
1.25 return. The point options cost up to 1.3 times the plain fit (D6: stacked IPSI 0.0375 against
plain 0.0287), where the plan prices them at the plain fit. Price from measured rates per count and
option.

### m6 (minor). Three probes that 1.1 cites have no output

1.1 cites `probe_l2.py`, `probe_l4.py` and `probe_crd.py` with "outputs beside them", but the
directory holds no `.txt` for them. D4 re-ran `probe_crd.py`: fold-evaluated known and estimated
admit `att` and `atc` (`few_cluster_estimand_plugin`), as 1.1 says. Commit the outputs.

### m7 (minor). The range scripts approximate two regimens

`hazard_range.py` draws the stochastic regimen at a constant 0.7, where 5.2 declares
$\mathrm{expit}(0.4 + 0.8L_k)$ (0.60 or 0.77). `end_range.py` covers only `never` and `always`,
not `first`, `middle`, rule, stochastic or the continuous designs. "Every regimen" in
[0.407, 0.776] is therefore not yet computed. Test 10 will check it, so run the declared regimens
now.

### m8 (minor). The dose law does not say how the cluster latent enters

For `equal10_dose` and `unequal_dose`, 5.1 does not say how $c$ and $m$ enter with a continuous
$A$. Clause-1 licensing for `shift_*` therefore cannot be predicted. Declare it.

### m9 (minor). Test 7 freezes a hand copy of the old rule

A copy can drift from the old code unnoticed. Generate a status-and-floor snapshot on the grid from
`69f2ff1e7` itself, commit it as a fixture, and compare PR 1 against it.

### m10 (minor). The ratio route is not keyed, although X129 allows it

`shift_*` and `policy_*` are measured on `ratio="classifier"` only, yet they hold for every route.
The route is an estimator construction that X129 lets the library read ("binned density,
classifier ratio"), not a learner. Key the kinds on the route and leave other routes unmeasured, or
measure them. This does not conflict with rev 2.1's "No learner is a key".

### n1 (nit). Section 2 calls `DRTMLE` projections functions of its arm means

They are not. The conclusion holds anyway: under a declared mechanism every product remainder
carries $g_n - g = 0$.

### n2 (nit). Point and `LTMLE` treat two non-static regimens differently

Point `regime_contrast` covers "every pair", including Rule against Stochastic, while `LTMLE`
leaves such pairs unmeasured. Say which `ate_regime` pairs the point fit reports, and give one
reason for both.

### n3 (nit). Test 9 omits the bootstrap stamp

Add `results.py:1627` (the bootstrap `cluster_floor` filter) to test 9's readers. Test 2 covers it
only indirectly.

## Checks with no finding

- Code claims: every new cite opened matches at `69f2ff1e7`. That covers `estimator.py:548-583` (the `cluster` refusal at 556), 5038-5060, 5125-5140, 5170-5205, 5221-5292 and 5968-5976; `data.py:701-704` and 2392-2394; `regimen.py:201-300`; `_support.py:1146-1196`; `_inference_status.py:320-330` and 1385-1395; `marginal.py:550-557`; `cluster_jackknife.py:600-616`; `assessment.py:6921`; `tmle.py:7016-7036` and 7985; `test_cross_fitted_longitudinal_msm.py:897-903`; `red_cells.py:730`; `_support_rows.py:7491`; the docs lines in 7; roadmap 616-617, 1256 and 2536. The `results.py` and `base.py` routes are B1.
- Theory table: the influence curves of ATT, ATC, `rr`, `or`, `par`, `paf`, regime, IPSI, stratum and MSM are correct, and the remainders match audit rows 64-75. The panel law's exact-truth factorization holds: the latents are independent across nodes, and no treatment, covariate or censoring variable reads them.
- Budgets reproduce (D3): S-l1 property 672 CPU-h, S-l2 1,337, S-l3 3,794. The confirmation is 144,000 fits at 0.74 CPU-h.
- Docs list: complete for the status (`git grep`, D7).
- Order of work, apart from M2: no finding.

## Commands

All are run from `$S/tree` (a `git archive` of `69f2ff1e7`) with
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=src:. /home/user/cleverly-tmle/.venv/bin/python`,
unless noted.

- **D1** `$S/power.py`. `R_CAP 6000 R_STEP 400 target 0.95`; `thr3000 2743 0.9143`. G1 pass at 3,000 / 6,000 / 10,000 / 20,000: 0.905 gives 0.0419 / 0.0963 / 0.1743 / 0.4106; 0.909 gives 0.1626 / 0.4047 / 0.6695 / 0.9579; 0.91 gives 0.2135 / 0.5115 / 0.7847 / 0.9869; 0.915 gives 0.5685 / 0.9201 / 0.9949 / 1.0; 0.92 gives 0.8799 / 0.9977 / 1.0 / 1.0; 0.925 gives 0.9866 at 3,000. The chance that all 112 confirmation cells pass: 0.0 at 0.92, 0.2215 at 0.925, 0.9474 at 0.93, 0.9995 at 0.935. The R at which one cell passes with probability 0.95: 64,000 at 0.905, 16,000 at 0.91, 8,000 at 0.915.
- **D2** `$S/pilot_noise.py` (40 simulations per row, 400-draw pilots, the 5 lowest cells, steps of 2,000 up to 200,000):
  ```
  true 0.93 cells 60: no R up to 200k in 33/40; median R 20000; min pilot cov example 0.8925
  true 0.93 cells 180: no R up to 200k in 40/40; median R None; min pilot cov example 0.8950
  true 0.94 cells 180: no R up to 200k in 9/40; median R 28000; min pilot cov example 0.9100
  ```
- **D3** `python3 rows/X54/diag/l-pilot/budget_rev2.py` (from the plans repo): S-l1 in-sample 49.8, stacked 145.0, fold 28.4, `drtmle` 449.2, property 672.3, pilot 15.8; S-l2 334 units, 8.62 and 4.52 s per draw, 910 + 427 = 1,337 CPU-h, pilot 20; S-l3 24.5 and 12.8 s per draw, 2,582 + 1,213 = 3,794 CPU-h, pilot 58.
- **D4** `rows/X54/diag/l-pilot/probe_crd.py`: `tmle_fold_evaluated_known {'ate': 'influence_curve', 'att': 'few_cluster_estimand_plugin', 'atc': 'few_cluster_estimand_plugin'}`, and the same for `_estimated`.
- **D5** `$S/time_ltmle.py` (S-b subject, 2-node end design, 8 fits after a warm-up, CPU s per fit): J4 xfit 0.0644, insample 0.0421; J10 0.0597, 0.0374; J20 0.0685, 0.0431; J39 0.0864, 0.0476.
- **D6** `$S/time_point.py` (J = 10, 10 fits each, CPU s per fit): in-sample known: plain 0.0231 (first in loop, includes warm-up), regime4 0.0244, ipsi2 0.0116, tilt 0.0115, learned 0.0128, projection 0.0122. Stacked estimated: plain 0.0287, regime4 0.0281, ipsi2 0.0375, tilt 0.0255, learned 0.0338, projection 0.0272.
- **D7** `cleverly.targets.TARGETS` by group: mean, att, atc, regime (`ate_learned_rule`, `ate_optimal_rule`, `ate_regime`, `ey_known_regime`, `ey_learned_rule`, `ey_natural_course`, `ey_optimal_rule`, `ey_regime`), ipsi, mtp (`ate_policy`, `ate_rr_tilt`, `ey_policy`, `ey_rr_tilt`), effect_modification, effect_modification_ratio, msm. Also `git grep -ln few_cluster_estimand_plugin 69f2ff1e7 -- docs` (8 files, all in plan 7), and `git grep -n "smooth_contrast\|ratio_contrast(\|linear_functional(" 69f2ff1e7 -- src` for B1's routes.

## Remediation (plan rev 3, 2026-11-30)

Rev 3 keeps the base commit `69f2ff1e7`; every new cite was opened there (a `git archive` in
`/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-rev3/tree`). New
scripts and outputs in `diag/l-pilot/`: `sizing_rev3.py`, `confirm_power.py`, `range_rev3.py`,
and the outputs of `probe_l2.py`, `probe_l4.py` and `probe_crd.py` (README there). No finding was
declined.

| finding | verdict | where in rev 3 | residual risk |
| --- | --- | --- | --- |
| B1 | adopted | 1.1 (derived rows, stored restricted means), 1.2 item 5, 1.3 (derived estimates), 3.1 (derived estimates), 4 test 7 and test 8, 6, 7 | The rule lives in `smooth_contrast` and `ratio_contrast`, which read the floor family from their inputs (`ParameterEstimate.floor_family`), so no public method applies or forgets it. Stored restricted means are unmeasured (reason "derived after the fit"): the horizon set is the user's, so one measured set would not bound another. Risk: a future derived route that builds a `ParameterEstimate` without these two functions escapes the rule; test 8's non-family witness and the `git grep` of PR 1 cover today's callers only. |
| B2 | adopted with change | 5.0 (Sizing), 3.2 (sizing helpers), 4 test 13, 5.1 to 5.3 budgets, 5.4, 5.5, 5.6 | Predictive G1 times G2 times both control clauses, with one change: each component's pilot posterior is restricted to a declared adequacy region (coverage at least 0.925, bias 0.10, ratio 0.70, SE ratio 1.10). Unrestricted, the predictive keeps 1% to 3% posterior mass below 0.90 per cell, so a key of a few hundred cells never reaches the target, and it counts correct raises of inadequate cells as chance. Predicted floor declared (no pilot cell with a Jeffreys 99% upper end below 0.90 from that count up); pilot at every ladder count, so no interpolation. Target 0.5 expected chance raises over K = 737 keys (per key 0.99932). R_cap = 8,000 per study from the largest key on the boundary; the restricted rule cannot exceed it, and the simulated rule gives 6,000 in every run. At-cap rule: one re-run on a `rerun` stream with a pooled reading, at most doubling G1's error at 0.90. Budgets at R_cap: S-l1 620, S-l2 1,280, S-l3 3,520 CPU-h declared (property 577, 1,209, 3,344; at the expected 6,000: 433, 907, 2,508). Risk: cells truly between 0.90 and 0.925 are below the resolution and can raise a floor (conservative); at 0.92 the same rule needs R_cap 12,000 and costs 40% more (`sizing_rev3_c092.txt`). The key counts and per-option multipliers are planning figures until the pilot. |
| M1 | adopted | Summary, 5.1 (readings, diagnosis, defect), 5.4, 4 test 16 | Per-cell exact one-sided p-values, Holm over 112 cells at 0.005; fail, adequate, inconclusive; confirmed on one fail. False confirmation at most 0.0047; power 0.90 for one cell at 0.87, 0.995 for one configuration and law at 0.88. A defect is a discrepancy against a recomputation (the cluster sandwich from stored curves, or the true-nuisance refit against the oracle); an SE shortfall without one is finite-sample and goes to S-l1's transfer cells. The $t_{J-2-p_c}$ arm is reported only. Risk: the confirmation cannot resolve 0.909 from 0.90 (inconclusive with 0.84), which the plan states; S-l1's transfer cells carry that case. |
| M2 | adopted | 3.2, 8 step 2 (PR 0) | Share-law keywords, the exact ATE, `ey0`, `ey1` and ATT truths, their Monte Carlo pins, the registered-draws pin and `few_cluster_confirm.py` with its own seed land before the run. Risk: none beyond PR 0's review. |
| M3 | adopted with change | Summary, 1.2 item 2, 1.3, 2 (theory table, "No learner is a key"), 3.2, 5.1, 7 | Measured the learned-rule value and contrasts against a per-draw truth from `_learned_rule_law`'s refit harness (cheap: the fit already runs, the truth refits about double its cost, priced at 2.18 times the plain fit). Left the optimal-rule values unmeasured, with reason "learner-dependent target": the shipped conditions make their coverage depend on the rule learner's consistency (`builtin.py:252-255`), so a measured floor would track a learner (X129). Data-tuned caps, `FittedPolicy` and `ratio_trim=` stay unmeasured with "not measured below 40 clusters". No theory claim; the F28 theory gap is dropped. Risk: the learned-rule floor is measured on non-exceptional laws only, like every kind's on its laws. |
| M4 | adopted with change | 1.2 items 2 and 3, 1.3, 2, 3.1 (`KIND_RANGES`, classifiers), 4 tests 1, 5 and 6, 5.1 (fits), 5.3 | Point kinds keyed on measured ranges read before any learner, with test-1 witnesses outside each: IPSI and tilt in [0.5, 2] (both measured, natural course first as the reference), shift up to the pilot's realized bound in observed dose SD on the classifier route, regime treated share in [0.2, 0.8] (rules and stochastic regimes measured at 0.2, 0.5 and 0.8), exact working-model term counts. `LTMLE` rule and stochastic kinds take the review's second option (entries at least the design's static limit entries) because their assignment varies by node and history, so no scalar range orders them, and a grid of extra regimens would add about 40% to S-l2 and S-l3. `ModifiedPolicy` reads `None`. Risk: interior magnitudes between measured points are not measured; the `LTMLE` limit bound is an extrapolation between measured limits and one measured interior regimen. |
| M5 | adopted | 1.2 item 3, 3.1 (`PanelDesign`, `panel_design`), 4 tests 3 and 7, 7 | Censoring keys on `has_censoring`; the value is renamed `"censored"`; "declared, no event" reads `"none"`; test 3's mutation reads the declared columns and fails; test 7's old item (c) is gone. Risk: none found. |
| M6 | adopted with change | 1.2 item 2, 3.1 (cluster.py), 3.2, 4 test 10, 5.1 (strata laws, ladders) | In place of binning draws by a random per-stratum count, dedicated strata laws assign strata by design, so the package's count is fixed: `S_row` complete within each cluster (count $J$), `S_cluster` complete over clusters (count $\lfloor J/2 \rfloor$, fit at $2J$). Every cell then has a fixed count and its full R, which binning by a random count would not give. Each draw still records the package's count, and test 10 asserts it. Risk: the stratum kinds are measured with strata independent of the cluster size; a user's stratum correlated with size is covered by the same key. |
| M7 | adopted | 1.1, 1.2 item 3, 4 tests 4 and 14, 5.2 (regimens, law ranges), 8 step 3 | `policy_contrast` is a node shift against the natural course `Shift(0.0)`; the continuous designs fit three shifts with `reference="natural course"`; the range check covers them (0.361 to 0.582); the probe is in step 3. Risk: the step-3 probe must confirm the clustered natural-course reference; 5.2 has no fallback beyond a refusal entry. |
| m1 | adopted | 5.0 | Moot: the rev 2 rule and its figure are gone. |
| m2 | adopted | 3.1 (`panel_design`), 1.3, 4 test 3 | Nodes with different multi-value level sets read `None`; a single-value node is a constant node and does not set $L$. Seven out-of-grid witnesses, each with a mutation. |
| m3 | adopted | 3.1 (`regimen_kind`), 4 test 1 | Node values first; the constant `DynamicRegimen` witness. |
| m4 | adopted | 1.2 items 5 and 6, 3.1, 4 test 2 | `estimand_floor_reasons[name]` beside `estimand_floors`, from `UNMEASURED_REASONS`; printed by `summary()`; tested with a mutation. |
| m5 | adopted | 5.1 to 5.3 budgets | Rates per count (committed `pilot-timing.csv`, D5) and per option (D6) in `sizing_rev3.py`. |
| m6 | adopted | 0, 1.1, `diag/l-pilot/` | The three outputs are committed; they match 1.1 (`probe_crd.txt` as D4). |
| m7 | adopted | 2, 4 test 10, 5.2 | `range_rev3.py` on every declared regimen (13 s): curves 0.217 to 0.703 unchanged, categorical end means 0.407 to 0.776, continuous 0.361 to 0.582. |
| m8 | adopted | 5.1 (dose laws), 4 test 10 | Latent coefficient $(c + m_d A/\sigma_A)$ with $c = -4$, $m_d = 4$, $\sigma_A = 1.446$, and the treatment terms $0.8A + 0.3AV$; contrasts $\pm 0.027$. Clause-1 licensing is predicted to fail at the declared coefficient and reach the terminal rule after two steps. Risk: the shift kinds may then rest on positives and clause 2, which the docs would state. |
| m9 | adopted | 4 test 7, 8 step 3 | A snapshot generated at `69f2ff1e7` and committed as a fixture with its script. |
| m10 | adopted | 1.2 items 2 and 3, 2, 3.1 | The policy kinds key on the resolved route; the binned-density route reads `None`. |
| n1 | adopted | 2 (linear-remainder verdict) | The projections are not functions of the arm means; their remainders carry $g_n - g = 0$. |
| n2 | adopted | 1.1, 1.2 item 2, 1.3, 5.1, 4 test 1 | Point `ate_regime` contrasts are against the one reference (`builtin.py:683-701`); the study's reference is `Static(1)`; a non-static reference reads `None` with the `LTMLE` reason. |
| n3 | adopted | 3.1 (status readers), 4 test 9 | `results.py:1627` is a test-9 reader. |
