# X54 plan rev 4 (part (l)): review 4

**Verdict: amend then implement.** Plans commit read: `55a3c31e` (`rows/X54/plan.md` rev 4, with
review 3's remediation table), checked against rev 3 at `e5fccbff` through
`git diff e5fccbff 55a3c31e -- rows/X54/plan.md`. The branch head `2bd59721` is a merge of main and
changes nothing under `rows/X54`. Code read at cleverly-tmle `69f2ff1e7` from a fresh `git archive`
of `src` and `tests` in scratch. It matches the review 3 archive file for file.

Counts: **0 blockers, 2 majors, 6 minors, 3 nits.**

Scratch: `S=/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review4`
(the tree in `$S/tree`, `scripts/gh_step.py`, `scripts/follow_share.py`,
`scripts/rule_law_latent.py`, and the reproduced outputs). Commands and outputs are listed at the
end (F1 to F7).

## Verified fixes of review 3

| finding | verdict on rev 4 |
| --- | --- |
| B1 | **verified, with three new minors (m1 to m3).** The learned-rule fit now runs on four rule laws ($4\,aW_1$ in place of $0.8a + 0.8aV$, strong latent $c=-4, m=8$ and weak $c=3, m=0$) with the treatment-interacted logistic arm. `probe_learned_rule.txt` reproduces line for line except the CPU line (F1). The declared witness passes in all 20 rule-law cells: rule law at 6, 10 and 39 clusters, weak law at 6 and 10, each for 2 sizes and 2 configurations, so 12 plus 8. The main-terms mutation fails all 20, with constant rules on 0.40 to 1.00 of draws. The two share-law cells fail the in-sample witness (0.89 and 0.84 inside $(0.05, 0.95)$), so moving the fit was necessary. The plug-in rule is the half-space $\{\hat\beta_A + \hat\beta_{AW}^\top w > 0\}$ of a fully interacted logistic model, so it varies with $(W_1, W_2, V)$ by construction. The probe reads it through `realized_arms` (`learned.py:1672-1693`, opened). |
| M1 | **verified, with one minor (m4).** `with_derived_bootstrap` (`results.py:1375-1394`) receives `derived`, so it can read the derived estimate's status. Its five callers are `base.py:1040`, 1137 and `estimator.py:2560`, 2731, 3025 (grep, F6). The stored restricted means reach it through `_linear` (`estimator.py:9019-9026`). The two other `smooth_contrast` and `ratio_contrast` callers in `estimator.py` (2533, 2707) are the repeated-split branch, which goes to `median_derived` and lies outside every family. One status labelling both intervals is the right design. What is missing is the precedence between the new status and the statuses it meets, and where the derived estimate keeps its floor and reason (m4). |
| M2 | **partly.** Option (a) is implemented. The follow share is computed from the data and the declared regime, `at_least` is gone, and test 1 has the adverse witnesses. On the merits the key separates only strongly adverse regimes. Every measured point regime is favorable (population follow shares 0.509 to 0.549), so the declared $f_{min}$ sits inside the sampling noise of the measured regimes at the counts that set floors (M1 below). The learned-rule kinds, which carry the same weights, are left unkeyed and are measured only on a favorable law (M2 below). |
| m1 | verified. R = 8,000 for every study. `sizing_rev4.txt` reproduces byte for byte (F3): worst case 0.0066 expected chance raises at 8,000 and 1.7021 at 6,000; largest keys 0.999956, 0.999972 and 0.999986. |
| m2 | verified. The boundary value is declared, and `sizing_rev4.py` computes the boundary product. "all four" equals G1 to 7 places at 6,000 and 8,000. |
| m3 | verified. |
| m4 | verified as a design: `floor_count` is recorded at the fit and compared at the choke point. The stratified and weighted witnesses can fail. See m4 below for the non-family witness. |
| m5 | **partly.** The non-family witness is a clustered SDR fit, but at 12 clusters it sits below SDR's default floor of 20. Its inputs then read `few_cluster_plugin`, which precedes the estimand statuses in `STATUS_RECORDS`, so the "clusters alone" mutation need not change the derived status (m4). |
| m6 | verified. Reason `"optimal target needs C3"`; the claim gives no advice about learners. The author's correction is right. With $\lvert c\rvert = \lvert c+m\rvert$, $\bar Q_0(a, w) = h(\mathrm{lin}_a(w))$ for one increasing $h$, so on the equal rule laws $d_0 = 1\{W_1 > 0\}$. The claim rests on the misspecified arm and on the size term, as stated. |
| m7 | **partly.** The integral is declared and pinned, and the in-sample target is the one rule's value. But a tensor Gauss-Hermite rule cannot integrate a rule indicator to the pin's tolerance (m2 below). |
| n1 to n3 | verified. |
| X129 (check 4) | **no finding on keys.** No floor, status, qualifier or reason in rev 4 reads a learner class, family or setting. The new keys are the follow share (data and the declared regime only, with the fit's mechanism replaced by a constant in test 1), the rule laws (study laws, not keys) and `floor_count` (a cluster count). The interacted outcome learner is declared as the study's arm, and the learned-rule kinds read no learner. The pilot witness and its main-terms mutation gate the study design (that the cells measure a varying rule), not a label, and certify no learner. The one learner read stays the few-cluster regime gate (`_support.py:813`, 856), which the standard allows. Two points of the nuisance standard remain open in the docs and the study records (m6). Reading the learned rule's own follow share, which M2 offers as an option, reads the target's rule, not a learner's class or settings. The coordinator should confirm that reading before it is adopted. |

## Reproductions (check 3)

- `probe_learned_rule.py 100`: identical to `probe_learned_rule.txt` apart from the CPU line (120.6 s against 124.6 s), 124 s wall (F1).
- `time_learned_rule.py`: same order and same absolute times. Ratios at R = 30: the largest sum
  is 1.29 + 0.59 = 1.88 (stacked, 10 clusters), against the committed 1.58 + 0.62 = 2.20 (F2). The
  plain-fit denominator moves by 20% between runs (0.0263 s against 0.0318 s), so 2.20 is an upper
  reading and the budget is conservative.
- `sizing_rev4.py /home/user/cleverly-tmle 2.20`: identical to `sizing_rev4.txt` (F3).

## Findings

### M1 (major). The follow-share bound sits inside the sampling noise of the measured regimes, because every measured regime is favorable

1.2 item 2 sets $f_{min}$ as the largest 5th percentile, over the ladder counts, of the pooled
realized follow shares of the measured non-static regimes. On the share law every measured regime
follows the observed treatment more often than a neutral one does. The propensity increases with
$W_1$, and each rule and stochastic regime of 5.1 treats on $W_1$. F4 (`follow_share.py`, equal
sizes, 4,000 draws per count) gives:

- population follow shares 0.534, 0.549 and 0.534 for the three rules and 0.509, 0.514 and 0.510
  for the three stochastic regimes, against 0.500 for a static arm and for any rule independent of
  the treatment;
- 5th percentiles of 0.428 (6 clusters) rising to 0.482 (39), so $f_{min} = 0.482$;
- at 6 and 10 clusters, 0.20 and 0.17 of the measured regimes' own draws fall below $f_{min}$ and
  would read `"outside the measured magnitudes"` in the shipped library. A neutral rule
  (follow share 0.5) reads `None` on 0.34, 0.38 and 0.23 of draws at 6, 10 and 39 clusters;
- the mildly adverse $1\{W_1 < 0\}$ (population 0.451, treated share 0.5) reads covered on 0.36,
  0.24 and 0.12 of draws at 6, 10 and 39 clusters. Its $E[1/g(d \mid W)]$ is 3.13, against 2.32 to
  2.44 for the measured rules and 2.72 for a static arm (F4b). Only the strongly adverse
  $1\{g < 0.5\}$ (0.319) is excluded reliably (at most 0.012 of draws covered).

So at the counts where floors are set the key's verdict near the measured regimes is mostly
sampling noise. It labels a fifth of the measured fits and a third of neutral ones as unmeasured,
and it covers a weight profile worse than any measured regime on a quarter to a third of draws. The
docs claim ("measured for regimes whose follow share is at least the measured one") would hold only
in that noisy sense. The `LTMLE` keys have the same structure. The measured rule (top level when
$L_k = 1$) and the stochastic regimen ($\mathrm{expit}(0.4 + 0.8L_k)$) both follow the direction in
which the mechanism raises the top level, and each design's $f_{min}$ comes from one such regimen.

**Remediation.** Widen the measured range so that the bound lies well below the regimes users
declare, and report the noise.

- Point laws: add two adverse known rules to the regime fit, $1\{W_1 < 0\}$ and the propensity-index
  rule $1\{0.3W_1 + 0.6W_2 + 0.8V < 0\}$ (follow shares 0.451 and 0.319; the second is review 3's
  adverse case and is a known rule of the law). Set $f_{min}$ from the pooled 5th percentile,
  which then lies near 0.27. Every neutral and mildly adverse regime is then covered with a margin
  larger than the noise, and only regimes more adverse than the propensity-index rule read `None`.
  The regime fit grows from 8 to 10 regimes, about 0.8 of a plain fit per unit at the 3.06-for-8
  rate. Price it in `sizing_rev4.py`.
- `LTMLE`: either measure the adverse rule of review 3 option (b) per design, or keep option (a) and
  state the narrowness in 1.2 item 3 and in the docs: the entries cover regimens at least as
  followed as the measured favorable rule, and most regimens a user declares read unmeasured.
- Design test (test 13): per key and count, report the share of the measured regimens' own pilot
  draws that fall below $f_{min}$, and the share of draws at or above $f_{min}$ for the test-1
  adverse witnesses on the study law. Declare both readings before the run.

### M2 (major). The learned-rule kinds carry the follow-share problem unkeyed, and their laws measure favorable rules only

1.2 item 2 gives `learned_rule_mean` and `learned_rule_contrast` no magnitude ("the rule is the
fit's output, not configuration"). A learned rule has the same weights as a known one,
$1/g(d_n(W) \mid W)$ on each row. The argument by which rev 4 keys known rules on the follow share
(1.2 items 2 and 3, 1.3 third item) applies to it unchanged. On all four rule laws the blip
$4W_1$ and the propensity $0.3W_1 + \dots$ increase together, so the learned rule $\approx 1\{W_1 >
0\}$ is favorable (follow share 0.549, $E[1/g]$ 2.32, F4b). A law whose modifier runs against the
propensity, which is common (those who benefit are treated less), gives a learned rule like
$1\{W_1 < 0\}$ (0.451, $E[1/g]$ 3.13). That rule is unmeasured, and the kind still assigns it the
floor.

**Remediation.** Add two anti-aligned rule laws (equal and unequal, strong latent), the rule law
with $-4\,aW_1$, so the learned rules of the measured cells span follow shares of about 0.45 to
0.55. At the rates of `sizing_rev4.py` (2.20 times a plain fit, two configurations, in-sample and
stacked on every rule law and fold-evaluated on the equal ones), the learned-rule fit costs about 7
CPU s of S-l1's 251 per replicate, so two more laws add about 3.5 s per replicate, about 8 CPU-h
at 8,000. Then do one of two things. (a) Key the two kinds on the follow share of the rule the fit
used, with $f_{min}$ from the pilot as for `regime_mean`. That share is read from the data and the
fit's realized rule (`realized_arms`), which is the target's parameter, not a learner's class or
settings; confirm with the coordinator that X129 allows it. (b) Leave the kinds unkeyed and state
the claim in 1.2 and the docs: "measured on laws whose learned rules follow the observed treatment
on 0.45 to 0.55 of rows".

### m1 (minor). The learned-rule pilot witness can fail by chance, has no declared consequence, and leaves SE-0 draws unread by the clauses

Test 13 requires, in every pilot cell of 400 draws, an `ate_learned_rule` SE of 0 on at most 0.02
of draws. The probe read 0.01 at 6 clusters on `equal10_rule` (1 of 100; Jeffreys 95% upper end
0.038, F5). At a true rate of 0.01 a 400-draw cell exceeds 0.02 with probability 0.021. At 0.015
the probability is 0.151. With about 20 such cells (the strong equal law at 6 to 9 clusters, four
configurations, plus the fold-evaluated cells at 8 and 9), the chance that some cell fails at a
true 0.01 is 0.34 (F5). The plan does not say what a failed witness does: block the declaration,
change a law, or drop a cell. A zero SE also gives a 0/0 paired IID-to-cluster ratio in clause 1
and a zero in the clause-2 SE ratio. The cell rule does not say how it reads either. The
coverage-inflation risk the remediation table states (at most 0.002) uses the SE-0 threshold, and
that threshold is the noisy one.

**Remediation.** Count SE-0 draws of `ate_learned_rule` as withheld, that is as misses under G1's
all-draw rule, and leave them out of both clauses' ratios. That removes the inflation and the 0/0.
Drop the SE-0 criterion from the witness and keep the constant-rule criterion (at most 0.05;
F5: exceeded with probability 0.0001 at a true 0.02). Declare the consequence of a failed witness
before the pilot: the cell's law takes the declared latent step, or the kind's cells at that count
read below floor.

### m2 (minor). A tensor Gauss-Hermite rule cannot integrate a rule indicator to test 10's tolerance

3.2 declares `rule_law_value` as a three-dimensional Gauss-Hermite rule in $(W_1, W_2, V)$. The
integrand $\bar Q_0(d(w), w)$ jumps across the rule's boundary, and a tensor rule on a jump does
not converge spectrally. F7 (`gh_step.py`, rule law, equal sizes, against a Monte Carlo of
$2 \times 10^7$ rows with $u$ integrated by quadrature) gives errors of +0.0031, +0.0016 and
+0.0011 at 20, 40 and 60 nodes for $1\{W_1 > 0\}$, +0.0003 to +0.0007 for $1\{W_1 + 0.5V > 0\}$,
and $-0.0011$ to +0.0004 for a learned-like oblique rule. These are 5 to 73 standard errors of the
reference. Test 10's pin is 4 MC standard errors at $4 \times 10^6$ rows, about 0.00025 for a
Bernoulli outcome, so the declared integral fails its own pin. A truth error of 0.002 is 0.04 SD
at an SE of 0.05, a fifth of the 0.10 SD adequacy bias.

**Remediation.** Use the half-space structure. A fold rule of the interacted arm is
$1\{z > 0\}$ with $z = b^\top(1, W_1, W_2, V)$, and on the rule laws $\bar Q_0(a, w) =
h_a(\mathrm{lin}_a(w))$ with each $\mathrm{lin}_a$ linear. The value is
$E[h_1(x_1)\,1\{z > 0\}] + E[h_0(x_0)\,1\{z \le 0\}]$ with $(x_a, z)$ bivariate normal (per size on
the unequal laws), which is exact by a 1-D Gauss-Hermite rule in $x_a$ times the conditional normal
CDF of $z$. Keep test 10's pins and add an oblique rule with an intercept to them. State the
integral's cost per draw in the budget. It is negligible once $h_a$ is tabulated, but the timing
covers the refits only.

### m3 (minor). The rule laws' clause-1 expectation is wrong for three of the learned-rule fit's estimands, and one kind mixes two dependence levels

5.1 expects clause 1 licensed on the strong rule laws ("the contrast carries $m\,a\,u$") and
reported on the weak ones. On the strong law $\lvert c\rvert = \lvert c + m\rvert = 4$ with opposite
signs, so any mixture of the arms that treats about half the rows cancels the latent. F8
(`rule_law_latent.py`) gives the between-cluster SD of each estimand given $u$:

| estimand | strong law | weak law |
| --- | --- | --- |
| `Static(1)` mean | 0.256 | 0.210 |
| learned-rule mean ($1\{W_1 > 0\}$) | 0.068 | 0.285 |
| natural-course mean | 0.076 | 0.280 |
| learned rule vs `Static(1)` | 0.310 | 0.085 |
| learned rule vs natural course | 0.042 | 0.034 |

So `learned_rule_mean` and `natural_course_mean` carry the cluster effect on the weak laws, not on
the strong ones. The contrast against the natural course carries little on either. Each kind still
keeps a licensed law of each size type, except possibly that contrast. But `learned_rule_contrast`
puts both comparators in one kind, so if licensing reads every cell of the kind, the
natural-course contrast unlicenses the strong law for the `Static(1)` contrast too. The latent
step ($\lvert c\rvert$ and $m$ up by 1) also keeps most of the cancellation.

**Remediation.** Correct the narrative per kind. Split `learned_rule_contrast` into
`learned_rule_contrast_static` and `learned_rule_contrast_natural`, or state that licensing is read
per estimate within a kind. Declare that the natural-course contrast is expected to end on the
terminal rule.

### m4 (minor). The derived status's precedence, floor and reason are undeclared, and the non-family witness cannot fail

`precedent_status` (`_inference_status.py:1496-1528`) returns the first applied status in
`STATUS_RECORDS` order within a tier. `few_cluster_plugin` (940) precedes
`few_cluster_estimand_plugin` (995), and the plan "ranks" the new status "with" the latter. Three
consequences follow.

- If `unmeasured_estimand_plugin` follows `few_cluster_estimand_plugin` in the table, a derived
  estimate of an input already labelled `few_cluster_estimand_plugin` reads that status. The
  reason `"derived after the fit"` is lost, and the 1.2 item 5 text does not print.
- `ParameterEstimate` (`influence.py:1073`, fields opened) has no floor or reason field, and the
  plan adds only `floor_family` and `floor_count`. A derived estimate is returned by
  `result.contrast(...)` and is not in the result's `estimand_floors` or `estimand_floor_reasons`.
  So the floor 40 that the bootstrap stamps and the reason that `summary()` prints have no
  declared home.
- Test 8's SDR witness at 12 clusters sits below SDR's default floor of 20
  (`longitudinal_floor_family`, 333-356, gives `None`). Its inputs read `few_cluster_plugin`, which
  wins over every estimand status, so the "clusters alone" mutation leaves the derived status
  unchanged and the witness cannot fail.

**Remediation.** Place `unmeasured_estimand_plugin` before `few_cluster_estimand_plugin` in
`STATUS_RECORDS`, or have the rule set the status after `inference_status` rather than through
`precedent_status`. State that a fit below its family floor keeps the fit status, so the summary
names the fit floor. Add `ParameterEstimate` fields for the estimand floor and reason (or name the
existing field that carries them) and have `summary()` read them. Run the SDR witness at 25
clusters, where its inputs read `influence_curve`. Add a witness whose input already reads
`few_cluster_estimand_plugin` and whose derived estimate must read `unmeasured_estimand_plugin` with
its reason.

### m5 (minor). The follow share's rows, weights and censored rows are undefined, and the classifiers lack the family

$\hat f$ is "the mean over the fit's rows". A weighted fit's floor reads positive-mass clusters
(m4 of review 3), but its follow share would count zero-weight rows. For `LTMLE` the product runs
"over the treatment nodes each row reaches". A row censored after node 1 then counts as a follower
on one node, so heavier censoring raises $\hat f$, while those rows carry no weight at the final
node. Also, `point_estimand_kind(...)` and `regimen_kind(regimen, design, data)` compare against
"the key's `MEASURED_FOLLOW_SHARES` entry", but the key includes the family and neither signature
takes it.

**Remediation.** Define $\hat f$ as the weighted mean with the fit's row weights. For `LTMLE`, count
a row as following only through the last node at which it is uncensored, and state the treatment of
rows that reach the event early. Pass `family` to both classifiers, or move the $f_{min}$
comparison into `estimand_interval_floor`, and add a weighted witness to test 1.

### m6 (minor). The docs and study records do not yet meet points 3 and 4 of the nuisance standard

`guide/science.md`, "The nuisance standard", point 4: a page that describes learners says that the
user picks and validates them, and points to the validation tools (X130 to X133).
`guide/studies.md`, "Nuisances in estimator studies": a row's `limits` name the learners its study
fitted, as information. The three evidence pages will describe the study arms (the package `GLM`,
the declared mechanisms, the `GLM` classifier of the ratio route, the interacted outcome learner).
Section 7 does not carry that sentence, and 3.2 does not put the fitted learners in the
`StudyRecord` limits. The learned-rule witness's main-terms mutation will appear on the S-l1 page,
which must not read as a recommendation of the interacted learner.

**Remediation.** Add both to 7 and 3.2. Each evidence page states that the arms are study choices
that isolate the estimator, that users pick and validate their own learners with the tools of X130
to X133, and that the interacted arm exists only so that the measured rule varies. Each
`StudyRecord`'s `limits` lists the learners fitted.

### n1 (nit). `EXPECTED_FLOOR_COVERAGE` is defined at line 97

5.0 cites `few_cluster_floor.py:2186-2196`, which is `expected_floor`, a reader of the constant.
The constant is at line 97 (F6). Cite 97.

### n2 (nit). The learned-rule kinds cover every `loss=`, measured under the plug-in loss only

`LearnedRule` takes `loss` in `{"plug_in", "blip", "weighted_classification", "ep"}`
(`learned.py:421`). Not keying on it is right under X129: the other losses fit a declared rule
learner, which is a nuisance. Say so in 1.2 item 2, and say in the docs claim that the cells used
the plug-in loss.

### n3 (nit). Static regimes are exempt from a follow-share condition that a rule with the same weights must meet

On data with $E[g] = 0.2$, `Static(1)` has follow share 0.2 and reads `regime_mean`, while a rule
that treats 80% of rows has follow share about 0.26 and reads `None`. This errs toward the label,
but it should be stated as intended in 1.2 item 2 beside "A static regime has no follow-share
condition".

## Checks with no finding

- New and moved cites opened at `69f2ff1e7`: `results.py:133-157`, 1300-1394, 1580-1650;
  `influence.py:1073-1300`; `_inference_status.py:333-356`, 940-1000, 1496-1528;
  `learned.py:380-384`, 421-447, 1672-1693; `builtin.py:240-262`; `_learned_rule_law.py:136-147`,
  395-470, 468-600; `estimator.py:1248-1264`, 2520-2565, 9005-9050; `few_cluster_floor.py:97`,
  2184-2197.
- The four rule laws' theory: on each of them $d_0$ is a threshold in $W_1$ (and the size score),
  so the laws are non-exceptional, as section 2 states. The population means (0.464 to 0.585)
  lie inside $[0.2, 0.8]$ (F1 last lines, F8).
- The budgets: S-l1 251.2 CPU s per replicate, 558 CPU-h at 8,000, declared 600; S-l2 1,209,
  declared 1,280; S-l3 3,344, declared 3,520. These reproduce (F3). The learned-rule price is
  conservative (F2).
- The sizing rule at R = 8,000 on the merits: every adequate key passes its per-key target on the
  boundary whatever the pilot reads, and the resolution figures (0.020 at a true 0.915, 0.33 at
  0.91) are review 3's E4, quoted correctly.
- Linear-remainder verdict: unchanged, and correct for the new kinds. The follow share and the rule
  laws add no estimator.
- Order of work: unchanged. PR 0 and the confirmation are first, and S-l1 precedes the `LTMLE`
  studies.

## Commands

Run from `$S/tree` (a fresh `git archive` of `69f2ff1e7`) with `OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=src:. /home/user/cleverly-tmle/.venv/bin/python`,
one process at a time, `ulimit -v 2000000`, unless noted. The scripts in `$S/scripts` run with
`python -I`. `P=/home/user/cleverly-beta-plans/rows/X54/diag/l-pilot`.

- **F1** `python $P/probe_learned_rule.py 100 > $S/probe.out; diff $S/probe.out
  $P/probe_learned_rule.txt`: one differing line, `cpu 120.6 s` against `cpu 124.6 s` (124 s wall).
- **F2** `python $P/time_learned_rule.py > $S/time.out`:
  ```
  J=10  in_sample_known    plain 0.0151 s; learned main 0.0119 s (0.79x); learned interacted 0.0143 s (0.95x); truth refits 0.0033 s (0.22x)
  J=10  stacked_estimated  plain 0.0318 s; learned main 0.0375 s (1.18x); learned interacted 0.0410 s (1.29x); truth refits 0.0188 s (0.59x)
  J=39  in_sample_known    plain 0.0165 s; learned main 0.0111 s (0.67x); learned interacted 0.0144 s (0.87x); truth refits 0.0039 s (0.24x)
  J=39  stacked_estimated  plain 0.0326 s; learned main 0.0315 s (0.97x); learned interacted 0.0402 s (1.23x); truth refits 0.0150 s (0.46x)
  ```
- **F3** `python $P/sizing_rev4.py /home/user/cleverly-tmle 2.20 > $S/sizing.out; diff $S/sizing.out
  $P/sizing_rev4.txt`: identical (13.1 s).
- **F4** `python -I $S/scripts/follow_share.py` (equal sizes; the plan's six non-static regimes;
  4,000 draws per count):
  ```
  population follow shares: [0.534, 0.549, 0.534, 0.509, 0.514, 0.51]
  5th percentile by count: {6: 0.428, 8: 0.438, 10: 0.449, 15: 0.461, 20: 0.469, 30: 0.478, 39: 0.482} f_min 0.482
  J=6: share of draws of a neutral rule (follow share about 0.5) below f_min 0.34
  J=10: share of draws of a neutral rule (follow share about 0.5) below f_min 0.38
  J=39: share of draws of a neutral rule (follow share about 0.5) below f_min 0.23
  J=6: measured regimes' own draws below f_min 0.20; adverse 1(W1<0) (population 0.451) draws at or above f_min 0.36; 1(g<0.5) (population 0.319) at or above 0.012
  J=10: measured regimes' own draws below f_min 0.17; adverse 1(W1<0) (population 0.451) draws at or above f_min 0.24; 1(g<0.5) (population 0.319) at or above 0.001
  J=39: measured regimes' own draws below f_min 0.05; adverse 1(W1<0) (population 0.451) draws at or above f_min 0.12; 1(g<0.5) (population 0.319) at or above 0.000
  ```
  **F4b** (inline, $4 \times 10^6$ rows of the share law's covariates and propensity): treated
  share, follow share and $E[1/g(d(W) \mid W)]$: `Static(1)` 1.000, 0.500, 2.725; `Static(0)`
  0.000, 0.500, 2.723; $1\{W_1 > 0\}$ 0.500, 0.549, 2.317; $1\{W_1 < 0\}$ 0.500, 0.451, 3.132;
  $1\{W_1 > 0.8416\}$ 0.200, 0.534, 2.436; $1\{W_1 > -0.8416\}$ 0.800, 0.534, 2.435;
  $1\{g < 0.5\}$ 0.500, 0.319, 3.937.
- **F5** (inline, `scipy.stats`): `binom.sf(8, 400, p)` = 0.021, 0.151, 0.407 at p = 0.01, 0.015,
  0.02; `binom.sf(20, 400, 0.02)` = 0.0001; `1 - binom.cdf(8, 400, 0.01)**k` = 0.19, 0.34, 0.57 at
  k = 10, 20, 40; Jeffreys 95% upper end of 1/100 is 0.038.
- **F6** `grep -rn "with_derived_bootstrap(\|derived_bootstrap(\|smooth_contrast(\|ratio_contrast("
  src/cleverly`; `grep -n "EXPECTED_FLOOR_COVERAGE" tests/studies/few_cluster_floor.py` (line 97).
- **F7** `python -I $S/scripts/gh_step.py`:
  ```
  1(W1>0)                                MC 0.57761 (se 0.00004)  GH20 0.58073 (+72.6 se)  GH40 0.57917 (+36.2 se)  GH60 0.57866 (+24.3 se)
  1(W1+0.5V>0)                           MC 0.56268 (se 0.00004)  GH20 0.56333 (+14.6 se)  GH40 0.56302 (+7.5 se)  GH60 0.56292 (+5.3 se)
  1(W2>1)                                MC 0.46386 (se 0.00003)  GH20 0.46415 (+9.5 se)  GH40 0.46387 (+0.1 se)  GH60 0.46404 (+5.9 se)
  learned-like 1(0.3+W1-0.4W2+0.6V>0)    MC 0.54975 (se 0.00005)  GH20 0.54882 (-19.5 se)  GH40 0.54870 (-21.9 se)  GH60 0.55011 (+7.5 se)
  ```
- **F8** `python -I $S/scripts/rule_law_latent.py` (equal sizes; SD over clusters of each
  estimand's value given $u$): strong law `Static(1)` 0.256, `Static(0)` 0.388, learned-rule mean
  0.068, natural course 0.076, learned rule vs `Static(1)` 0.310, vs natural course 0.042; weak law
  0.210, 0.354, 0.285, 0.280, 0.085, 0.034. Means: learned-rule 0.578 and 0.585, natural course
  0.481 and 0.475.

## Remediation (plan rev 5, 2026-11-30)

Rev 5 keeps the base commit `69f2ff1e7`; new cites were opened in the rev 3 author's archive
(`/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-rev3/tree`). New
scripts and outputs in `diag/l-pilot/` (README there): `follow_share_rev5.py`, `rule_laws_rev5.py`,
`probe_learned_rule_rev5.py`, `sizing_rev5.py`. No finding was declined. Three were adopted with a
change (M1, m1, m5), each for the reason given.

| finding | verdict | where in rev 5 | reason and residual risk |
| --- | --- | --- | --- |
| M1 | adopted with change | Summary, 1.2 items 2 and 3, 3.2 (`follow_share_bound`), 4 tests 1 and 13, 5.1 (fits, budget), 5.2 (regimens, floors, what the pilot must show, budget), 5.3 (working model), 5.6, 7 | Point: the regime fit adds $1\{W_1 < 0\}$ and the propensity-index rule (10 regimes). Change: $f_{min}$ is the largest over the ladder of the smallest **per-(regime, law)** 5th percentile, not the pooled one. The regime fit runs on seven laws and only the two share laws carry the most adverse rule, so the pooled percentile is 0.348 and leaves 0.66 to 0.87 of that rule's own draws unmeasured; the per-key bound is 0.277, the review's "about 0.27" (`follow_share_rev5.txt`). At 0.277 the favourable regimes, $1\{W_1 < 0\}$ and a neutral rule fall below on at most 0.0001, 0.003 and 0.0003 of draws at every count. `LTMLE`: one adverse rule per categorical design is measured in S-l2 (review 3 option (b) inside option (a)); it costs 224 CPU-h, 18.6% of S-l2 and 4.9% of S-l2 and S-l3 together, because S-l3's working model keeps its regimens. Rule bounds fall to 0.009 to 0.401 and a neutral rule reads unmeasured on at most 0.081 of draws at 4 clusters and 0.006 at 10 (against up to 0.88 and 1.00 at the favourable-only bound). The stochastic kinds keep one favourable regimen and state the narrow claim in plain words. Test 13 reports both noise shares per key and count, with gated readings for the favourable and neutral regimens and reported ones at the bound itself. Risk: the adverse regimes, with larger weights than any static arm, can raise the regime and rule floors; the adverse `LTMLE` rule follows on under one row per cluster on the deep end-of-study designs, so a declared fallback keeps only the favourable rule where its cells cannot be read at 39. |
| M2 | adopted (option (a)) | Summary, 1.2 item 2, 2 ("What the label can key on", "No learner is a key", theory table), 3.1 (`estimand_status`), 3.2, 4 tests 1, 6 and 13, 5.1 (fits, laws, floors, budget), 7 | Two anti-aligned rule laws (`equal10_ruleanti`, `unequal_ruleanti`, $-4\,aW_1$, strong latent). The learned-rule kinds key on the follow share of the rule the fit learned (`realized_arms`), with $f_{min}$ by the M1 rule over the six rule laws; planning value 0.354 (`probe_learned_rule_rev5.txt`, where the interacted learner passes the witness in all 12 anti-aligned cells and the main-terms learner fails all 12). The reading is the target's own rule, part of the estimand, not a learner's class or settings; the thread owner accepted it under X129 on 2026-11-30, as the "No learner is a key" paragraph states. With the two adverse regimes and the value integral, S-l1 costs 261 CPU s per replicate, 581 CPU-h at 8,000, declared 640. Risk: on fresh draws of the aligned unequal law at 6 clusters the in-sample constant-rule share read 0.04 against the 0.05 criterion, so the witness may fail there, and the in-sample learned-rule floor would then start above 6 (m1's consequence). |
| m1 | adopted with change | 4 test 13, 5.0 (cell rule) | An SE of 0 on a learned-rule kind's estimate counts as withheld (a miss under G1) and leaves both clauses' ratios; the SE-0 criterion leaves the witness, which keeps the constant-rule criterion (at most 0.05). Consequence of a failed witness, declared: the learned-rule kinds' cells at that count read below floor. Change: of the review's two options, the latent step is not used, because raising $\lvert c\rvert$ and $m$ moves the fitted treatment coefficient further and makes a constant rule more likely. |
| m2 | adopted | 3.2 (`rule_law_value`), 4 test 10, 5.1 (budget) | The exact bivariate-normal reduction for half-space rules: $\int_0^\infty \phi_z E[h_a(x_a) \mid z]\,dz$ per arm and size, Gauss-Legendre in $z$, Gauss-Hermite in $x_a$ given $z$, $h_a$ tabulated. `rule_laws_rev5.txt`: within 0.8 MC SE of a $10^7$-row Monte Carlo on eight rules (the review's four, an oblique rule with a negative intercept, the anti-aligned rule, two unequal-law rules), where the tensor rule was 5 to 73 SEs off; the tabulated form equals an adaptive one to $8 \times 10^{-8}$. Test 10 pins five rules with two oblique intercept rules, on equal, unequal and anti-aligned laws. The cost, 0.46 ms per rule and size, is priced per draw. |
| m3 | adopted | 1.2 item 2 (kinds table), 5.1 (clause 1 by kind) | `learned_rule_contrast` is split into `learned_rule_contrast_static` and `learned_rule_contrast_natural`. The narrative is per kind from the SDs over clusters (`rule_laws_rev5.txt`, matching F8 and adding the anti-aligned law); the natural-course contrast is declared to be expected to end on the terminal rule. |
| m4 | adopted | 1.2 item 5, 3.1 (`STATUS_RECORDS`, `ParameterEstimate`, derived estimates), 4 test 8 | The new record sits after `few_cluster_plugin` and before `few_cluster_estimand_plugin`, so a fit below its family floor keeps the fit status and floor, and a derived estimate of a labelled input reads the unmeasured status with its reason. `ParameterEstimate` gains `estimand_floor` and `floor_reason`; `summary()` reads them, so a derived estimate prints floor 40 and its reason. The SDR witness runs at 25 clusters; two precedence witnesses with mutations. |
| m5 | adopted with change | 1.2 items 2 and 3, 3.1 (`follow_share`, both classifiers, `estimand_interval_floor`), 4 test 1 | Weighted mean with the fit's row weights; the comparison moves into `estimand_interval_floor`, which holds the family. Change: for `LTMLE` a censored row counts as 0 (not as a follower through its last uncensored node), so heavier censoring lowers the share as it lowers the effective sample; a row whose event comes at node $k$ counts through node $k$. Witnesses for weights and censoring, each with a mutation. |
| m6 | adopted | 3.2 (`StudyRecord` limits), 7 | Each evidence page carries the nuisance standard's sentence (study arms isolate the estimator; users pick and validate their own learners with X130 to X133; the interacted arm exists only so the measured rule varies); each `StudyRecord`'s `limits` lists the learners fitted. |
| n1 | adopted | 5.0 (Adequacy) | Cites `few_cluster_floor.py:97`. |
| n2 | adopted | 1.2 item 2, 2, 7 | The kinds cover every `loss=`; the other losses fit a declared rule learner, a nuisance, so the label does not key on it; the docs claim says the cells used the plug-in loss. |
| n3 | adopted | 1.2 item 2 ("Static regimes") | Stated as intended, with the reason. |
