# X54 part (e): reading of the declared run

Declaration: `76d8b965` (claude/x54-part-c, plan rev 3.5). Artifacts: `de658a44`. The run log
records a clean tree at `76d8b965` (upstream equal), exit 0, 1,443 s of wall time on 4 cores, and
no failed replicate in any cell. Every verdict below is read from the committed
`performance-tests.csv` and `properties.csv` through the declared code
(`few_cluster_fold_variance_properties.declared_route`, `PROPERTY_RULES`). Nothing was changed or
rerun after the verdicts.

## 1. Primary rows (`equal10__v5_j20`, R = 1,000)

| estimand | bias interval | coverage | SE ratio | reading |
| --- | --- | --- | --- | --- |
| `ate` | -0.0134 to 0.0039 | 0.952 | 1.030 | pass |
| `ey0` | -0.0059 to 0.0039 | 0.946 | 1.013 | pass |
| `ey1` | -0.0147 to 0.0032 | 0.949 | 1.031 | pass |

No primary leg is red, so no primary row needs an owner.

## 2. Property rows (R = 8,000 per cell, 96 rows)

| clause | rows | result |
| --- | --- | --- |
| deflated variance fails the positive rule | 24 deflated rows | all fail the rule, as required. The weakest is estimated `equal10__v2_j8` (variance lower end 0.940, passing that leg; its G1 and band legs fail) |
| median paired IID/cluster SE ratio | 12 IID rows | all pass; the largest exact upper end is 0.882 (`equal10__v2_j4`) |
| shown coverage band, G1, variance-ratio lower end | 24 positive rows | 21 pass, 3 red (section 3) |

Both configurations hold their licence.

## 3. Route per configuration (`declared_route` on the committed summary)

| configuration | outcome | floor | minimum shipped | red cells (owner, reading) |
| --- | --- | --- | --- | --- |
| estimated (`t_reference`) | training floor | 4 | 4 | `cluster_covariate__v2_j4` (band: shown 0.926, lower end 0.918), `equal10__v2_j4` (G1: all-draw 0.898, lower end 0.889); both `X54-training-floor`, `training-floor limit` |
| known (`known_propensity`) | training floor | 4 | 4 | `equal10__v2_j4` (G1: all-draw 0.895, lower end 0.886); `X54-training-floor`, `training-floor limit` |

`non_monotone` is empty for both, every red cell's variance-ratio lower end passes, and no red
sits at or above its predicted floor, so neither the finite-sample reading nor the no-floor
outcome arises. The red-cell ledger holds exactly these three keys under `X54-training-floor`.

## 4. Predictions against the run

- Estimated: predicted reds {both v2_j4}, floor 4. Exactly as predicted.
- Known: predicted reds {both v2_j4, `equal10__v2_j8`}, floor 6. `cluster_covariate__v2_j4`
  passed (shown 0.929, lower end 0.921) and `equal10__v2_j8` passed (shown 0.929, lower end
  0.9211; all-draw lower end 0.919). So the known floor is 4, not 6. Both predictions came from
  pilot plug-in pass probabilities of 0.008 and 0.231, so a pass at 8,000 draws is the pilot's
  point estimates being low, not a rule change. The prediction is recorded as made, and no rule,
  threshold or floor moved.
- Judgement: the known floor of 4 rests on `equal10__v2_j8`, whose shown-coverage lower end
  clears 0.92 by 0.0011. The declared rule reads it as a pass, and the plan has no clause that
  re-reads a near-boundary pass. A later redeclared study could tighten the known floor's
  evidence at 4 training clusters; this reading does not.

## 5. Reported readings

- Estimated variance ratio at 2 training clusters: 15.7 (covariate law) and 10.8 (`equal10`);
  largest SEs 78 and 43 SDs; 5%-trimmed ratios 0.97 and 2.2. Known: largest SE below 3.3 SDs
  everywhere.
- 440 of 8,000 `equal10__v2_j4` draws (5.5%) withhold their interval in every arm, which is why
  G1 fails while shown coverage is 0.95. 17 withhold at `equal10__v2_j8`.
- Interval audit: the screen flags six `cluster_covariate` rows whose coverage would move on the
  range-logit scale. Every fit is clustered, and a clustered mean keeps the identity interval, so
  the row is `declared` with that reason.

## 6. What ships

`MINIMUM_FOLD_TRAINING_CLUSTERS = {"estimated": 4, "known": 4}` in `_inference_status.py`. A
fold-evaluated `TMLE` whose smallest training complement holds fewer positive-mass clusters takes
`few_cluster_plugin` (checked in `_retarget_detailed`, after the folds exist). With the whole-fit
floor of 10 positive-mass clusters, near-equal grouped folds always leave at least 5 clusters in a
complement, so the floor binds only on a weighted fit whose positive-mass clusters crowd into one
fold. It changes no committed study row: the registered fold-evaluated clustered studies weight
every cluster positively and use near-equal grouped folds, so each complement holds at least 4
clusters wherever the whole fit holds 10 or more (the smallest is 6, `few-cluster-fold-variance`
at V = 2 and J = 12).
