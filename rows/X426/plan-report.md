# X426 — stopped at step 4

**Owner decision needed.** Both repairs missed the feasibility target on the same 150 independent-row `extrap` fits. RR coverage rose from 99 to 126 hits, short of 135. Even replacing the selected risks with truth gave 122. I used 90% overall as a repair screen, separate from X413’s test on uncautioned fits. These small screens do not establish population coverage.

**Rule in three sentences.** Use X424 rev 2’s whole tied prefixes, initial predictions and farthest permitted risk, trying both endpoints on an empty prefix. Move both means together, measure the absolute change in log RR, log odds ratio or clustered PAF, and keep existing safeguards. Compare exact movement alone on newly reached cuts with a second rule retaining at least the slope there, crediting joint residual variance once for independent rows and giving no credit in the clustered stress check.

**User impact.** Nothing shipped. On BASE, `few` draw 0 gave RR 1.113734 [0.501996, 2.470946], truth 1.85, experimental, with OutcomeTailWarning and PositivityWarning. The proposed changes keep the point. Unpaid RR slope variance appeared in 26/150 ordinary fits at n=400 with a 5% subgroup and 0/150 at n=2,000 with a 25% subgroup. These are design frequencies.

## Scope findings

1. Native RR and OR finish directly in `targets/builtin.py:1050-1084`. Later comparisons require shared followers in `inference/results.py:1185-1196,2584` and `inference/_hidden.py:110-135`. Static arms have zero common followers. Both native additions were zero on all 450 thin fits. Against the natural course the slope path at `inference/_hidden.py:558-562,594-648` paid on 106, 147 and 101 fits respectively.
2. Hits out of 150, ordered BASE / exact / exact with slope floor / true risks with floor. The oracle changes only the risk replacement on eligible cuts. It keeps fitted means, masks, credit and interval machinery.

| Law | RR | OR | ey0 over ey_obs |
|---|---|---|---|
| few | 74/150/150/150 | 71/150/150/150 | 142/150/150/148 |
| extrap | 99/126/126/122 | 99/126/126/123 | 117/146/146/143 |
| ref_p2 | 55/150/150/150 | 55/150/150/150 | 142/150/150/150 |

3. Shared policies can already get slope credit at `inference/_hidden.py:416-488,563-591`. Longitudinal ratios and survival complements call the common helper at `longitudinal/estimator.py:3263` and `survival/result.py:1609`, also via `survival/longitudinal_result.py:728`. Relative mediation has three pairs at `estimators/mediation.py:1453-1465`. Zero new fits on those routes before the stop. A single mean moving .15 to .05 changes log risk by 1.099 versus .667 linearized. That arithmetic alone cannot validate those routes.
4. Clustered PAF bypasses the addition at `inference/results.py:1149-1155` and `inference/influence.py:3037-3048`. Groups of four independent rows gave 141/150 ordinary hits and 45, 90 and 115 on the three thin laws. Both repairs gave 146, 136 and 150 respectively. This warrants investigation. It does not test within-cluster dependence.
5. Keep S2. X413 at be5b42774 and a replay with targeting probabilities and final parent SEs both gave `thin_data/poor_overlap` on every thin fit for all four readings. For each law the silent count was 0/150 and silent coverage undefined. All 150 ordinary fits were silent, with RR 142, OR 141 and natural ratio 143 hits. See X413 plan §2.1 and `inference/_readings.py:92-171` on that branch. Its display is unfinished. No label work.

## Hardest inputs and choice

- `extrap` draw 4 had zero responders among treated W=1. RR 2.327422 [2.021811, 2.679228] needed a log half-width of 2.486989 to reach .193548. Exact movement 2.344654 left the lower limit at .220831, oracle .252135. The initial prediction and the targeted mean need not agree.
- The same draw’s natural ratio needed 1.675676. BASE upper 1.637347, repaired 1.719819, oracle 1.675498. Clustered PAF needed −.675676 and reached only −.646738.
- Draw 54 had one success and one failure, correcting my initial assumption it was empty. No qualifying cut. RR lower .684645 still missed .193548 under both rules.

**Recommendation.** Keep the numbers and X413 cautions while the owner decides whether to pursue a different interval construction. Accepting either tested rule would still leave 24/150 RR misses on extrap, versus 51 today. Withholding all flagged thin ratios would remove 450/450 in these screens. I recommend neither release nor withholding on this evidence.

**Studies and limits.** No registered study or Google job, 0 registered CPU-hours. Steps 5–7 stopped, so no completed route attack, registered-row count, rerun verdict, build or plan. Lean replicate files were absent and could not supply fit-level movement counts. X424’s helpers are pending review at 46c263f84. The probe uses its review cut masks and direct enumeration, without a second library implementation. X399’s tilt, X385 restoration and X396 split integration remain untested. X396’s plan was absent at the pin and read at 173132a90.

## Commands and last results

Start `date -u` Fri Jan  1 21:02:03 UTC 2027. The original shell closed during amendment retrieval. I restored the checkouts in a replacement shell. Network destinations were GitHub for the two repositories and the Python package index and package files for locked dependencies.

- `git clone --filter=blob:none --no-checkout` for both repositories, sparse checkout and detached checkout ended at f53face3e and ceab2c3a2. `git -C plans fetch origin codex/x424-amend` ended at 46c263f84. `git log` checked the three related branches.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with wcwidth 0.9.4. Import verified from the checkout’s `src/cleverly/__init__.py`. Single numerical thread.
- `python repro.py 100` ended ordinary [94 95 93 93]. `python ordinary.py` ended 400 26.
- `python frequency.py 150 cluster` on BASE and `python frequency.py 150 branch` with X413 source first each produced 2,400 readings. Both ended at ref_p2 draw 149 PAF. The branch columns give per-fit codes. Cluster dashes mean unmeasured.
- `python oracle.py 150` ended clustered ordinary hits 140, 142, 140, 141 and 88.79 CPU seconds (0.025 CPU-hours). Output order is RR, natural, OR, PAF. Each vector gives BASE, exact, truth, floor, truth with floor, then counts moved by exact and floor. Independent PAF is X424’s and skipped.
- `git status --short -uall` showed only the four probes below in plans and a clean library. No commit or push.

End `date -u` Fri Jan  1 21:22:33 UTC 2027

