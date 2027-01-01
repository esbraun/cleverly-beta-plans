**Stopped at step 5.** I expect more than one day through review and study. Both interim rules removed ordinary intervals where the corrected calculation adds zero variance. The two-rule stop still applies. No plan, library edit, label change, commit or push. X424 need not wait for X428.

### Rule tested in three sentences

Count distinct positive-weight responding clusters m on each empty or agreeing endpoint cut, with q = 1 − (α/2)^(1/m), or 1 if empty. The first interim guard withholds below 10 clusters, and the second also requires q times absolute slope mass above one reported SE. The full prototype retains the estimate, uses slope reach for PAR and the larger of slope and targeted replacement reach for PAF, subtracts squared cluster-summed residual credit per arm and deducts existing node variance once.

### Corrected surfaces

I read X424’s independent-plan-review-rev2-withdrawn.md:9–43 and targeted.py:79–140 at ac97cb6c. I took the separate targeted surfaces, received-arm mask, sum check and five-fold extrap control. The review reports .840 to .962 on 500 extrap fits and .920 to .980 on 199 supported shrinking few fits. The supplied .856 to .975 and tilted .397 to 1.000 are not in that table. Rev 3 was not available.

* B averages context.targeted.arms[context.reference] at inference/influence.py:6687–6690. O averages the separate fluctuation.targeted.observed at estimators/tmle.py:10637–10655 and inference/influence.py:6643–6649. ArmMean at :6612–6622 retains the residual but loses that surface. Carry O’s prediction through targets/base.py:640–650 and attach both aligned arrays at estimators/tmle.py:12460–12486 and 13459–13473. Strata slice at :12931–12937. Complete O averages Y at targets/base.py:657–660.
* For arm a, use u = w divided by total weight, H indicating the reference arm and J indicating receipt of a. On cut C use B′ = clip(B + Σ_C uH(T−B*),0,1) and O′ = O + Σ_C uJ(T−O*), including missing outcomes. T is q after zeros, 1−q after ones, both endpoints if empty. Keep initial predictions for ordering. Reject O′ at or below eight ulps of the largest of O, removed mass and replacement mass. Average signed B/O−B′/O′ over folds before taking absolute values. X424’s _risk_moves needs both targeted arrays and J for _moved_means and _ratio_reach. Unlike targeted.py:104,136, use cluster credit and the eight-ulp guard. Only pooled solves were tested, without tilt.
* Reference draw 25 had 505 rows and one responder. Direct replacement moved B/O from .290719/.210895 to .046475/.062972. Signed PAF movement was .640483 versus .549200 with rev 2. The direct averages agreed with subtraction and replacement within 1e−12. On clustered five-fold extrap draw 3, an empty 998-row cut included 529 treated rows. Replacing their risk by zero gave O′ .098327 by both methods versus .087935 with rev 2. Signed movement was −1.16072.

### Owner decision and hardest inputs

**Reject both shortcuts and prioritize the full calculation.** Accepting temporary losses or waiting with current undercoverage belongs to the owner. Proposed guard text was “Interval withheld. Only {m} clusters responded in a group that can affect this estimate. Their responses show no variation. The standard error may miss outcomes in that group.” At zero use “No cluster responded in a group that can affect this estimate. The standard error may miss outcomes in that group.”

* Neither guard fired in 100 ordinary binary-W fits with IDs. Adding independent normal noise as a covariate changed this to **50/50 and 1/50**. Draw 20 had two zero responses in 39 rows. PAR reach .006612 exceeded SE .005439, but (.006612/1.96)² = .00001138 fell below credit .00001965. PAF reach .08753 exceeded SE .07921, also with zero addition. Both covered.
* Sparse draw 2 had one responder in 512 rows. PAR was −.00936 [−.01626, −.00246] against .017 and PAF −.23932 [−.40480, −.07384] against .25373. Both were supported with PositivityWarning and OutcomeTailWarning when requested together. Reversal changed PAF by less than 1e−14. Zeroing every 13th weight gave −.23076, unchanged after scaling by 37. The derived PAF missed too. Five pooled folds gave −.23271 and three repeats −.23760. Saved intervals reloaded exactly. Separate fold evaluation, constant outcomes and this pipeline’s replicate refit were refused.
* Both guards removed 71/100 sparse ID fits. Of 29 retained, PAR covered 29 and PAF 26. Draw 3 had no qualifying cut and PAF [.28690,.74620] missed under every version.

### Evidence

PAR / PAF hits among shown positive-variance intervals. The oracle uses true conditional risks on the same cuts and worst-case empty slope mass. Truth alone fell short for PAR. The full prototype rescales BASE half-widths. These are exploratory screens.

| Design and law | Fits | BASE | Oracle | Full |
|---|---:|---:|---:|---:|
| Independent rows in fours, ordinary |100|93/94|93/94|93/94|
| Same, few |100|29/28|74/93|100/97|
| Same, ref_p2 |100|84/82|100/100|100/100|
| Shared outcomes in fours, few |100|37/48|90/96|100/99|
| Shared sizes 1 and 7, few |100|41/56|89/97|100/100|
| 20 groups of independent rows, few |40|13/14|35/38|40/39|
| JK1, 40 groups, few |40|13/13|33/38|40/39|
| 20 shared clusters, ordinary response |21 of 40|19/17|21/21|21/21|

Shared fours with slope alone gave 93/92 counting rows and 100/94 counting clusters. Replacement gave 100/99. Median PAR reference df was 18 for 20 groups and 38.78 for JK1 on few. No isolated public curve-t route was established.

**X413 is a projection.** The per-fit audit treats natural-course following as observed-arm response. It checks overlap, limits, rows, events and clusters without all fit-setting and solver checks. Ordinary projected silent hits were 93/94 of 100 for IDs, 96/97 shared, 93/91 unequal, 46/46 of 50 with noise, 37/38 of 40 for 20 groups and 38/37 of 40 JK1. On few and ref_p2 all those fits flagged except one unequal few draw covering both. With 20 shared clusters two ordinary readings were unknown and all other analyzed fits flagged. Empty silent sets have undefined coverage. Keep S1 pending actual replay.

**X426** should check ey_obs, ey1, ate, rr and or on few (29, 75, 77, 84 and 84 hits per 100) and ey0 on ref_p2 (59/100). Share _qualifying_cuts with aligned cluster IDs and distinct responder counts. The attributable exit itself only handles PAR and PAF. See inference/results.py:1137–1155 and 1175–1193, inference/_hidden.py:222–258 and 594–649, inference/influence.py:3037–3051 and 3100–3106, estimators/iptw.py:2169 and sensitivity/_tilt_targeting.py:817. X396 b825d47a0 is on BASE. Its separate plan was absent. I checked branch logs, not full unmerged code.

**Studies** — 0 registered CPU-hours. Corrected 900-fit main screen 142.51 CPU-seconds (.040 CPU-hours) before analysis. Steps 6 and 7 were not reached. No rerun count or study budget claimed. The lean checkout lacks tmle_mar_attributable/replicates.parquet and individual cut records. No Google job launched.

### Commands and last results

Start date -u — Fri Jan  1 21:28:22 UTC 2027. Resumed at 21:39:01 and 21:46:33 UTC. Sites used were GitHub and the Python package index. Individual download hosts were not logged.

- git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone and checkout — HEAD f53face3e and 3248ddc67.
- git -C plans fetch origin claude/project-thread-xc31t1 — remote ref missing twice. Fetching ac97cb6c7702df19196ac0386babf276c96b0c90 succeeded. Both git show reads succeeded.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Verified cleverly.__file__ in BASE.
- python base.py 60 — clustered PAR supported 60, mean .266667. Corrected an attribute and module import during setup.
- python sample.py 100 ids shared unequal — unequal ref_p2 142.51231. python sample.py 40 twenty jk fewG — fewG ref_p2 57.06172. python sample.py 50 smooth — smooth ref_p2 35.86366.
- python read.py idsref_p2.bin sharedfew.bin unequalfew.bin — unequal few rr 75/100. python audit.py *.bin — per-fit CSVs, smooth ref_p2 PAR 50/50 full. Use scratch containing only the sample script’s own binaries.
- python attack.py — JK1 refit refused for Pipeline. python witness.py — extrap 998 529 .08793464 .09832719 −1.16072145.

End date -u — Fri Jan  1 21:47:58 UTC 2027

