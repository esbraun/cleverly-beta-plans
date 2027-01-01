# X401 — stopped

**Owner decision needed.** I recommend withholding the affected intervals. This would remove 17 SDR and 16 IPSI difference intervals per 200 ordinary panels in the screen below. I stopped at step 3 under the loss-of-interval rule. No plan, library change, commit or push.

## Proposed rule

Keep the estimate and withhold its interval when the coefficient reads a whole constant regression node on positive-weight followers, naming the regimen and visit. Keep unrelated coefficients and leave an earlier event-free visit alone when its regression target varies. Retain the pooled LTMLE refusal pending a separate argument for the shared update.

## What users see

On draw 6, direct SDR withholds the difference with a constant_node_plugin warning. The working fit reports the same −0.19255 with 95% interval [−0.26403, −0.12107]. IPSI with a second-visit odds multiplier of 2 reports −0.19241 [−0.26521, −0.11961]. Both read experimental without a warning. IPSI refuses a held baseline decision, so I used two decisions.

Fresh seeds, 600 rows, half treated, control hazards .2 then .2, treated .2 then .01. Counts below are per 200 generated panels, fitting the exposed subset.

| Case | Exposed | SDR intervals | IPSI intervals | LTMLE |
|---|---:|---:|---:|---|
| Empty treated visit 2 | 21 | 17 | 16 | 21 refusals |
| Only zero-weight rows show events there | 10 | 8 | 8 | 10 intercept intervals, 10 separated differences |
| Same, zero rows deleted | 10 | 8 | 8 | 10 refusals |
| Treated hazards reversed, empty visit 1 | 9 | 7 | 7 | 7 difference intervals |

The weighted design independently zeroes 20% of rows. Draw 1 gives LTMLE intercept 0.29803 [0.23886, 0.35720] and difference −0.09908 with separated_score_plugin and separation warnings. Extending the refusal to positive weights would lose that intercept. In a separate rare second-treatment check, few_deciding_units_plugin already withheld all 18 exposed SDR differences.

## Evidence and hardest inputs

1. **Two empty cells.** In 3,000 fresh randomized panels of 2,400, both plans take treatment at visit 2, assigned with probability .06. First hazard .2, second hazards .055 and .001. Truth is .8 × (.055 − .001) = .0432. Both cells were observed and event-free in 105 panels. SDR showed all 105 intervals and **29 covered**. This is conditional on exposure. It does not estimate overall coverage. Draw 205 had 47 and 64 followers, no warning and −.00471 [−.03652, .02711]. The true final residual variance contribution is .8 × (.055 × .945 + .001 × .999) / (2400 × .5 × .06) = .0005886 by disjoint randomized arms. Its SE alone is .02426. Both fitted final residuals vanish. Reusing boundary_loadings widened the interval to [−.09631, .08689], also covering with five folds.
2. **Subgroup.** Keeping the same 2,400 deciding rows and adding nine times as many outside the subgroup shrank the trial upper limit to .02780. The projection uses only W=1. A whole-risk supplement counts irrelevant followers. This is a constructed stress test.
3. **Unequal risks.** Even with known loadings 4 and 100 ones, independent hazards .75 and 100 times .01, the largest-cut rule plus binomial floor gives radius .038865 on the sum divided by 101. The hidden contribution is 4/101 = .039604. No events occurs with probability .25 × .99^100 = .09151. This checks the proposed bound in isolation. The existing documentation limits its guarantee to a common hazard (docs/technical-reference/longitudinal-tmle.md:1894–1918).

## Decision and limits

X385 skips a whole constant final node and excludes survival from constant_last_outcome (longitudinal/sequential.py:5330–5363). The shared projection reads outcomes through the horizon (longitudinal/msm.py:1296–1313,1594–1595). The coefficient checks at longitudinal/estimator.py:8560–8639 miss this case. The pooled positive-weight test at longitudinal/sequential.py:5398–5405 identifies visit 2 on draw 6 and neither visit on earlier draw 10. LTMLE shares the solve and floor (longitudinal/msm.py:714–733,755–795). Zero projection weight alone does not prove independence from that update.

**Options.** Withhold as above, preserving draw 6's reference interval [0.33500, 0.44614], or retain the intervals with X413 thin_data / few_events at count zero. I recommend the former because a variance term is missing. Keep S3 pending evidence on unflagged coverage. X413 must check the coefficient's deciding followers, including earlier visits. I did no label work and did not verify X413 firing. X396's policy contrast changes do not establish a coefficient bound.

**Studies.** None launched, 0 study CPU-hours. Timed local checks took 7.53 CPU-seconds for counts and 9.12 for the randomized confirmation. The stop preceded a full oracle comparison, route audit and registered-study count. Reruns remain undetermined. I could not read the archived X386 scope or X382 and X396 plans in the sparse checkout. I used fresh samples instead of replaying the original 14. No claim of failure for earlier visits or of a safe pooled relaxation.

## Commands and sites

- Start `date -u` → Fri Jan  1 22:32:03 UTC 2027
- `git clone --filter=blob:none --no-checkout` for both requested repositories → Cloning into 'tmle'... and Cloning into 'plans'...
- `git fetch origin codex/x385-ratios-pairs` → codex/x385-ratios-pairs -> FETCH_HEAD
- `git sparse-checkout set --no-cone --stdin` with requested patterns, then `git checkout --detach` and `git rev-parse HEAD` → ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d and 8a9c84e8418db2910b2d3d7acd14069433bd458d
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` → Installed 116 packages, last + wcwidth==0.9.4
- `python -c 'import cleverly; print(cleverly.__file__)'` → verified checkout src/cleverly/__init__.py
- `python probes/check.py` → CPU seconds 1.502993282
- `python probes/count.py` → late 18, all few_deciding_units_plugin, 7.530050112
- `python probes/both.py` → 76 misses, 29 hits, 9.119072654
- `python probes/repair.py` → true final term 0.0005886000000000001 0.024261079942986877
- `git status --short` → library clean, plans changed only X401 progress and probes
- Sites used were GitHub for the two repositories and the Python package index for locked dependencies. Git also lazily retrieved repository blobs during inspection, including X396 source for a diffstat. No large study rows were requested.
- End `date -u` → Fri Jan  1 22:39:09 UTC 2027

