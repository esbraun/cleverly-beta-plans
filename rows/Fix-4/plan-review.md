# Fix-4 plan review (rev 1)

**Verdict: amend then implement.** Blockers 1, majors 2, minors 8, nits 0.

Reviewed against cleverly-tmle `1136744` (shallow clone, so commit `6b704f5` is not
reachable here). I opened every `file:line` in the table below. Checks ran from
`/home/user/cleverly-tmle` with `OMP_NUM_THREADS=1 PYTHONPATH=.`, one process, each under 2 minutes.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `ClusterReference.reference_df` gives `min(df, df + 2 - V)` below 40 and `None` from 40 (`influence.py:467-547`, `:544-547`) | true |
| fold-evaluated variance is $V^{-2}\sum_v J_v s_v^2/n_v^2$ with divisor $J_v-1$ (`cluster.py:250-281`, `:129-159`) | true |
| $t_{J-V}$ is exact under the equal-size normal one-way model; with $V$ fixed it tends to $N(0,1)$, so no new limit theorem is needed | true (derivation checked: at equal sizes $\hat\sigma^2 = J s^2_{\text{pooled}}/n^2$) |
| $J-V \le 0$ is unreachable: the preflight needs 2 positive-mass clusters in every validation fold of every draw (`tmle.py:4152-4190`), so $J \ge 2V$ and $J-V \ge V \ge 2$; strata with clusters are refused under `cv_evaluation=True` (`_strata.py:517`); repeats run the same preflight over every draw | true |
| other `reference_df` consumers: the Hotelling test in `effect_curves.py:178-201` cannot be reached (projection stems are refused under `cv_evaluation`, `tmle.py:518`, `:1915-1935`); MSM is refused; derived contrasts (`results.py:267`, `:893`) and the omitted-variable quantile (`omitted_variable.py:2689`) inherit $J-V$, which is consistent; the default band is skipped and `simultaneous_bands()` refuses (`multiplier.py:691`) | true, with minor 7 |
| `T_REFERENCE_NOTE`, `NO_T_REFERENCE_BANDS`, `NOTE_TEXTS["t_reference"]` and `T_REFERENCE_BAND_REFUSAL` all say "fewer than 40" (`_inference_status.py:108-143`, `vocabulary.py:592-597`, `multiplier.py:193-201`); the summary prints the note whenever any estimate has a df (`_summary/_estimates.py:157`) | true |
| support kind becomes `wald_t` once a df is set (`_support.py:1289-1290`) | true |
| (f) identity: stacked fluctuation uses `data.weights` (`tmle.py:5476-5477`); fold plug-ins renormalise weights inside the fold (`tmle.py:5958-5962`); the fold-evaluated point is the plain mean of fold psis (`tmle.py:6500-6512`). So $\sum_v (W_v/W)\hat\psi_v$ at the stacked targeted predictions equals the stacked point exactly | true (it is algebra on the same predictions) |
| mixed form: the fold-normalised weights $n/(V W_v)$ (`tmle.py:5482-5490`) solve the $1/V$ score, and that point is the `pooled` report of `cv_targeting` (`tmle.py:5110-5122`) | true |
| ratio-bias formula $\{\psi_0\mathrm{Var}(M_v)-\mathrm{Cov}(A_v,M_v)\}/E[M_v]^2$, $O(V/J)$ | true |
| `unequal_cluster_sizes` flags unequal row counts even at equal mass (`cluster.py:436-475`), so it is the wrong trigger; `WEIGHT_MASS_RTOL = 1e-9` (`cluster.py:411`) makes the mass test well defined for weighted fits | true |
| the learned-rule target is the $1/V$ average (`interventions/learned.py:1-15`) and keeps the `unequal_clusters` qualifier (`_support.py:730-735`) | true |
| the 12 cells that leave are 4 `tmle_cv_evaluation` arms × 3 counts on `unequal_informative` (`clustered_few_cluster_tmle.py:78-110`); the 200-cluster informative fold-evaluated pair is `clustered_unequal_properties.py:83`; the covariate pair is 40 equal clusters, unweighted, so it is not refused (`clustered_unequal_properties.py:177-195`) | true |
| removing those cells is legitimate under the red-cell rule: they leave because the code refuses the configuration, and the redirect estimates the same $\psi_0$ | true; Eric's OK still needed (Q1) |
| Finding 1: the few-cluster DR-TMLE rows do not reproduce at the shipped code, while `tmle_crossfit` reproduces bit for bit | **true, and broader than the plan shows** (below) |
| `iid_t_control` reads IID SE / empirical SD (`property_verdicts.py:1934-1952`); positives gate only coverage floor and bias (`:1946-1950`) | true. This is what makes blocker 1 possible |
| the shared rule has two users only: `clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle` (`few_cluster_crossfit_properties.py:43-45`, `:268`) | true |
| covariate-pair re-score: normal 0.9325 [0.9182, 0.9450], $t_{30}$ 0.9425 [0.9291, 0.9541], SE ratio 0.981 | true (check 3) |
| committed paired ratios: DR-TMLE equal j10 0.771, `tmle_crossfit` equal j10 0.734 (old IID/emp 0.721), DR-TMLE unequal j10 0.720 | true (check 3) |
| R = 4,000 is "the smallest multiple of 400" with pass probability ≥ 0.95 at $\rho=0.98$ | **false**: 3,600 gives 0.952 (minor 3) |
| S5 can be re-summarized "without touching the recorded hashes" | **false** (major 1) |
| regeneration list for (d): only S1, S3, S4 run clustered fold-evaluated fits at $J \ge 40$ | true. I searched `tests/studies` for `cv_evaluation`, `fold_evaluat`, `targeting_scheme="fold"` together with cluster `id=`; the other hits are unclustered, run below 40 clusters, or are support-case classification only |
| S3/S4 move only through the quantile | true. Their clustered cells are `interval_calibration` and a diagnostic, with no rejection-gated cell (`properties.csv` of both); the learned-rule band was already refused |
| DR-TMLE linear-remainder statement: the few-cluster cells pass the exact propensity (H2), so the term is identically zero; this row ships no new DR-TMLE interval | true; it passes the audit test |
| CV-TMLE (stacked and fold-evaluated) has a product remainder, with no reduced regression on an index | true (audit row "CV-TMLE") |

### Checks run

1. Finding 1 on typical replicates, not only the tail draws the plan picked. The script imports
   `_seed, draw, fit_estimate, cell_name` from `tests.studies.clustered_few_cluster_properties`
   and compares each fit with the `t_reference` row of the committed parquet:

   ```text
   equal10 J=10 rep=0   tmle_crossfit    now psi 0.320630 se 0.198328 | committed psi 0.320630 se 0.198328
   equal10 J=10 rep=0   drtmle_crossfit  now psi 0.272102 se 0.157781 | committed psi 0.239954 se 0.179049
   equal10 J=10 rep=1   tmle_crossfit    now psi -0.075282 se 0.185465 | committed psi -0.075282 se 0.185465
   equal10 J=10 rep=1   drtmle_crossfit  now psi -0.059455 se 0.192158 | committed psi -0.076777 se 0.220834
   equal10 J=10 rep=149 drtmle_crossfit  now psi -0.009396 se 0.282155 | committed psi -0.106847 se 8.899822
   equal10 J=30 rep=5   tmle_crossfit    now psi 0.073206 se 0.076512 | committed psi 0.073206 se 0.076512
   equal10 J=30 rep=5   drtmle_crossfit  now psi 0.038621 se 0.083096 | committed psi 0.064622 se 0.081416
   ```

   Ordinary replicates move too (rep 0: 0.2400 to 0.2721). Finding 1 is a real code change, not
   numerical fragility in the tail (the committed run was on Windows).

2. Bounding Finding 1. `canonical-drtmle` (cleverly 0.1.2, `reduced_crossfit="pooled"`) refitted
   with `tests.studies.canonical_drtmle.fit_cleverly`:

   ```text
   both_correct rep 0 n 3000: now 0.04463886 se 0.01811865 | committed 0.04463886 se 0.01811865
   both_correct rep 1 n 3000: now 0.06254547 se 0.01884626 | committed 0.06254547 se 0.01884626
   treatment_correct rep 0 n 3000: now 0.09577195 se 0.02092813 | committed 0.09577195 se 0.02092813
   treatment_correct rep 1 n 3000: now 0.04410666 se 0.01887458 | committed 0.04410666 se 0.01887458
   ```

   The pooled path reproduces. The `foldwise` users are `canonical_stratified_drtmle.py` (pooled by
   default, line 198), `drtmle_foldwise` (0.1.6), `drtmle_one_wrong` (0.1.5),
   `clustered_unequal_cvtmle` (0.1.5) and the few-cluster study (0.1.2). So the few-cluster study is
   the only stale foldwise artifact (manifest `cleverly_version` grep over `tests/canonical/*/`).

3. Re-scores from the committed parquets (CP is the exact 99% interval):

   ```text
   normal 2400 0.9325 (0.9182, 0.9450)
   t30    2400 0.9425 (0.9291, 0.9541)
   se ratio 0.98059
   drtmle_crossfit__equal10__j10 paired 0.7705  old iid/emp 0.9186
   tmle_crossfit__equal10__j10   paired 0.7341  old iid/emp 0.7212
   drtmle_crossfit__unequal_informative__j10 paired 0.72  old iid/emp 0.7462
   ```

4. Covariate-pair pass probability. The model is SE-ratio SD $0.707/\sqrt R$ and the exact CP
   coverage rule at $p = 0.945$. Columns are R, $\rho$, P(SE-ratio clause), P(coverage clause), joint:

   ```text
   2400 1.00 0.977 0.9897 0.967 | 2400 0.98 0.813 0.9897 0.804
   3200 1.00 0.998 0.9988 0.996 | 3200 0.98 0.923 0.9988 0.922
   3600 1.00 0.999 0.9997 0.999 | 3600 0.98 0.952 0.9997 0.952
   4000 1.00 1.000 0.9999 1.000 | 4000 0.98 0.971 0.9999 0.971
   ```

5. Committed positive SE-ratio upper endpoints (`properties.csv`). The largest are
   DR-TMLE equal j10 1.293, j20 1.197, j30 1.169, then unequal j20 1.128; every TMLE, LTMLE and
   cross-fitted LTMLE positive is at most 1.04.

## Findings

### 1. Blocker: the paired IID control passes when the cluster SE is too wide, and no gate checks the cluster SE

The control is there to show that the law is clustered, so that coverage depends on aggregating
by cluster (`clustered_few_cluster_properties.py:30-36`). The plan says the paired ratio
$\overline{SE}_{\text{IID}}/\overline{SE}_{\text{cluster}}$ "fails when the law has no cluster
effect". That holds only while the cluster SE is calibrated. Suppose a defect inflates the cluster
SE, for example a sum counted twice or a wrong scale. On a law with no cluster effect the positive
arm then passes, because its only gates are the coverage floor and bias
(`property_verdicts.py:1946-1950`) and coverage near 1 clears them. The paired control also
passes, at a ratio of about $1/c$. The old statistic, IID SE over empirical SD, does not depend on
the cluster SE, so in this case it reads about 1 and fails. The plan keeps the positive arm's SE
ratio "published and narrated", which is not gated. This is a live case, not a hypothetical one:
the DR-TMLE cluster SE runs about 10% wide at $J=10$ (plan 2.3), and the committed old-code
interval reaches 1.29 (check 5).

Remediation:
- Make the control verdict conjunctive. Pass when the paired-ratio upper endpoint is below 0.80
  **and** the paired positive arm's SE-ratio upper endpoint is at most `margins.se_ratio_sanity[1]`
  (1.20, the study's own screen; `registry.py:45`). Publish both clauses in `_few_cluster_rule`.
  The extra clause makes the test harder to pass, so the red-cell rule allows it.
- Compute the probability that DR-TMLE equal $J=10$ and $J=20$ pass this second clause in the
  S2 pilot. The committed TMLE and LTMLE cells sit at most at 1.04, so they are safe. The shipped
  DR-TMLE mean is 1.098 with a tail (max 4.22 in 369 draws), so check it rather than assume it. If
  a cell falls short, stop and report as the plan already says, and do not move the ceiling.
- Add a mutation control in 4.3. On synthetic rows with IID SE equal to the empirical SD, multiply
  the cluster SE by 2. The paired ratio then reads 0.5 and the control must fail on the new clause.
  Keep the plan's "cluster SE := IID SE" mutation.
- Rewrite the 2.3 sentence "it fails when the law has no cluster effect" to state the condition.

### 2. Major: S5 cannot be re-summarized from committed rows. The harness refuses it, so S5 must be regenerated

`test_the_manifest_hashes_every_published_result` hashes `properties.csv` byte for byte against
`manifest["sha256"]` (`tests/unit/test_method_evidence.py:467-494`).
`test_paper_property_verdicts_are_recomputed_from_the_replication_rows` (`:942-952`) requires
`properties.csv` to equal the current module's summary. Once the shared rule changes, S5 has two
choices. It can leave `properties.csv` unchanged and fail the recompute test. Or it can rewrite it
and fail the hash test, unless the recorded artifact hash is rewritten. A rewritten hash is the
pattern CLAUDE.md forbids, because it describes bytes no run wrote. `provenance-revisions.md`
records module edits, not rewritten artifacts. The one sanctioned partial-rewrite path is the
audited composite manifest of `tests/studies/evidence/band_rerun.py`, which exists for the band
wave only. So the answer to Q3 is known now.

Remediation: plan S5 as a full regeneration on the local queue under the same declaration as S2,
with seeds and R unchanged. Its rows should reproduce, since no LTMLE code changes. Give it a
budget measured from a 2-replicate smoke, because the manifest records no wall time. Drop the
`provenance-revisions.md` step and the "if the harness refuses" fallback from 5.4.

### 3. Major: the (f) refusal criterion is not stated as the bias condition, and Q2 and the row-level boundary are left open

The bias in 2.2(1) comes from a random fold denominator. For `ey`, `ey1` and `ate` that
denominator is the cluster's total mass. For `att` it is the cluster's treated mass, and for `atc`
its control mass. Clustered observational data almost always differ in treated mass per cluster,
even at equal sizes. The plan's trigger, "positive-mass clusters differ in weight mass", is the
right test for the first group and the wrong one for ATT and ATC. Two consequences follow.

- (a) Q2 is not an optional extension. It is the same mechanism and the same refusal, and the
  T03 support cases already fit `att` and `atc` under `cv_evaluation=True`
  (`support_cases.py:460-462`; those fits are unclustered, so they do not move).
- (b) The plan refuses at *non-informative* unequal sizes, where the first-order bias is zero:
  if $A_j = \theta_j M_j$ with $\theta_j$ independent of $M_j$, then
  $\mathrm{Cov}(A,M) = \psi\,\mathrm{Var}(M)$. That choice is defensible, because informativeness
  cannot be tested and the stacked report is never worse. But 2.2 and the refusal text must give
  that as the reason.

Unclustered weighted rows and unclustered ATT or ATC have the same mechanism, at
$O(V/\sqrt n)$ SD. The plan never says why rows keep the equal average. As written, "dominated at
every $J$" would apply to them too.

Remediation:
- Define the trigger per requested estimand: refuse when the per-cluster mass of that estimand's
  fold denominator is unequal among positive-mass clusters. That is total mass for the arm-mean
  and ATE family, $\sum_i w_{ij}A_{ij}$ for `att`, and $\sum_i w_{ij}(1-A_{ij})$ for `atc`, under
  the same `WEIGHT_MASS_RTOL`. The text should name the mass it read.
- Answer Q2 "yes" in this form, with a nonzero witness: equal cluster sizes with unequal treated
  mass refuse `att`, and equal treated mass does not.
- Add one paragraph to 2.2(6) and cv-tmle.md. It should say that the mechanism applies to any
  random fold denominator. The refusal covers clusters because each fold holds few independent
  units (2 to 40 here), where $V/\sqrt J$ is large. On iid rows each fold holds $n/V$ units, and
  the equal average keeps its documented $O(V/\sqrt n)$ ratio term. Then state that boundary as a
  decision, not as a consequence of the theory.

### 4. Minor: record how far Finding 1 reaches

The plan's two reproduction rows are both tail draws, and the plan does not say whether other
DR-TMLE artifacts are stale. Checks 1 and 2 settle both: typical replicates move, and the pooled
path at 0.1.2 reproduces, so the change is on the `foldwise` path. No other foldwise artifact
predates 0.1.5. Add those facts to 2.3 so the regeneration's reason is complete. Q4's harness item
can then go to the coordinator as proposed.

### 5. Minor: R for the covariate pair

Check 4 shows R = 3,600 meets 0.95 at $\rho = 0.98$ (0.952), so "smallest multiple of 400" picks
3,600, not 4,000. The guide sizes for perfect calibration, and that gives 2,400 (0.967 joint). The
planning ratio 0.98 is taken from the red cell's own committed reading. Keep 4,000 if you want it,
but justify the planning ratio from a reason that does not use the reading. The Jensen
under-statement of a 30-df SE, about $1/(4\cdot30) \approx 0.8\%$, is one such reason; compute it
in the design test. Otherwise declare 3,600. Either choice also makes the test more decisive, so it
is not buying a pass. The plan's table also leaves out the coverage clause, which costs 0.01 at
R = 2,400.

### 6. Minor: implementation points the plan misses

- `clustered_unequal_properties._payloads` (`:301-312`) uses one `replicates` and `_seed(CLUSTERED, kind, r)`
  for every pair. Both need the covariate pair's own R and stream label, not only `_cell`.
- `support_cases.py:563-572` (`T10.fold_evaluated`) cites `clustered_unequal_properties.py:168`
  and the cell `fold_evaluated_property`. That cell leaves, so update the case's cell and source.
  Say whether the 40-cluster covariate cell is the evidence for a 200-cluster equal-size case.
- Existing unit tests fit `cv_evaluation=True` on unequal clusters, or assert `reference_df is None`
  at 40 or more clusters. These now break: `test_cluster_ratio_variance.py:254-284` (sixty unequal
  clusters, `cv_evaluation`) and `test_cluster_status.py:618`. Also check
  `test_fold_evaluated_cluster_variance.py` and `test_inference_status_reach.py`. List them in 4.1
  and 4.2.
- The paired clause needs a two-arm clause type in `property_failures` (`pf`). The lost-replicate
  worst case must read both arms. Name this in 3.3.

### 7. Minor: say plainly that clustered fold-evaluated fits at 40 or more clusters lose their simultaneous band

With (d), every clustered fold-evaluated fit carries a df. Its default band is skipped and
`simultaneous_bands()` refuses (`multiplier.py:691`, `:193-201`). No registered study measures a
band on such a fit (`default_band_properties.py:197-207` uses the unclustered fold-evaluated and
clustered stacked fits), so no cell moves. Users of 200-cluster fold-evaluated fits still lose a
feature. Add the consequence to 1.1 and to `inference.md`'s band row. Also pin that a derived
contrast (`result.contrast`) and an omitted-variable quantile of such a fit read $t_{J-V}$.

### 8. Minor: page list gaps (grep of `docs/` and `tests/`)

These pages state the old rule and are not in section 6:

- `docs/technical-reference/method-evidence/learned-rule-compositions.md:45` (formula) and `:230`
  ("the normal reference at 200 clusters");
- `learned-rule-stacked.md:169`;
- `point-treatment-tmle.md:1680` ("fewer than 40 clusters" for learned rules);
- `docs/user-guide/data-design.md:46`, a reader page. It gives $J-2$ below 40 without the fold
  case. Add one plain sentence or link the owning page.

Add `"normal reference"` and `"40 clusters"` to the grep checklist.

### 9. Minor: the identity witness (4.2) is algebra, not evidence

It cannot fail unless the stacked point stops being the weighted mean of targeted contrasts. Keep
it, but it does not back the refusal. The law-only ratio-bias tests and the refusal pins do. Say so
in 4.2, so the redirect claim does not lean on it.

## Open questions

| # | answer |
| --- | --- |
| Q1 | Refuse. It is legitimate under the red-cell rule: the cells leave because the code refuses the configuration, not because they were relabelled, and the redirect estimates the same parameter with a calibrated interval. Shipping the row-weighted average would make the flag a silent alias. Shipping it under the fold-normalised fluctuation would give a point that solves another score. Eric's OK is still needed |
| Q2 | Yes, as the per-estimand denominator-mass trigger in finding 3. It is in scope because it is the same defect. No registered cell moves |
| Q3 | Regenerate (finding 2). The harness refuses a re-summary |
| Q4 | Agreed: no bitwise check in this row. Record the bound from checks 1 and 2 (finding 4) and send the harness item to the coordinator |
| Q5 | Fresh seeds: yes. R: see finding 5 |
| Q6 | Leave it. The diagnostic takes $J-V$ too under (d); say on cv-tmle.md that it keeps the equal average at unequal masses |
| Q7 | Agreed. It is not blocking |
| Q8 | Agreed. Keep `reporting` |
| Q9 | Agreed. No new arm |

(g) variance: leaving the DR-TMLE variance unchanged is acceptable. The remedies the roadmap names
are alternatives, and the calibrated-variance options need selection or a new theorem (1.2). The
measured excess errs wide (1.10 at $J=10$, 1.02 at $J=30$). No finding, but finding 1's clause is
what keeps that wideness from silently helping the control.
