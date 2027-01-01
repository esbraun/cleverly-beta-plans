# X425 — stopped

**Keep X399 rev 4.** Both shortening rules failed the mixed-response check. No plan, library change, label work or Google run. The owner’s decision is whether to retain the extra width or reopen the scope to address mixed responses first.

## Rule in three sentences

X399 takes the largest of the slope allowance S, the finite change from a unanimous endpoint E and the change from replacing the fitted contributions in both solves R, separately by arm. The first trial kept only max(E,R), and the second kept S capped on each cut at the sum of its absolute contrast weights divided by total observation weight, alongside E and R. Both kept the same orders, whole ties, zero-denominator guard, residual credit, leverage and skew limits.

## What a user sees

S3 still fits. On draw 0 of `few`, two responders both had outcome zero. BASE and rev 4 at +2 gave PAR −0.007546 [−0.633721, 0.629013] (`targeted`) and PAF −0.120449 [−11.343243, 11.605019] (`targeted_descriptive`). The underlying PAR fit was `supported` with PositivityWarning and OutcomeTailWarning. The sweep added no warning. X413 meets this at the hidden variance flag (`thin_data/few_events`) and carries input cautions into sensitivity output (X413 plan:175,196,253). No new caution proposed.

## Feasibility and failure

For responder risk x and response chance p the tilted risk is px+(1−p)zx/(1−x+zx), z=exp(tilt). Its slope at zero is p+(1−p)z, but the risk can change by at most one. That bounds an individual risk move, not the error from estimating other groups or dividing by a small natural risk. See `sensitivity/_tilt_targeting.py:118-148,310-334,383-397,776-823`, `inference/_hidden.py:222-265,594-653` and `targets/builtin.py:662-706` under the library source root.

On the 493-row focal cut replacing the opposite-risk bound 0.841886 by truth 0.22 in both finite changes gave upper ends 0.062900 and 1.174198. Truth was 0.059820 and 0.450381. The feasible rule gave 0.094381 and 1.755037. This passes the first check only.

Both trials lost 4 PAR hits (137 to 133) and 2 PAF hits (144 to 142) on 150 five-fold tree fits. PAR on the 74 mixed fits went from 61 to 57 hits. A mixed group can contain an empty or unanimous prefix that supplied protection. All four lost PAR limits were already shown on BASE. These are paired counterexamples, not a population coverage estimate.

| Draw | Events/responders | Rev 4 PAR | Both trials | Truth |
|---|---:|---:|---:|---:|
| multi 56 | 1/5 | [−.847532,.862448] | [.036904,.085914] | .119640 |
| multi 90 | 2/6 | [−.150053,.505185] | [.152024,.221693] | .119640 |
| multi 139 | 3/7 | [−.298635,.255632] | [−.090078,.093344] | .119640 |

Draws 56 and 90 also missed PAF truth .621052 on opposite sides, with upper .580787 and lower .673369. Complementing risks at −2 lost one hit per target in 30 fits.

Three arms lost 4 PAR hits under the finite rule and 1 under the cap in 30 draws. Even two zeros failed on draw 6, with upper ends .118872 and .119105 against .119640. A wrong additive outcome regression and variable weights including zeros each lost no hits in 30 draws. Neither small check establishes safety.

## How often and how much

PAR median widths on fresh keys. Shortened counts compare either rule with rev 4. X399 retained the slope and shortened none versus BASE’s slope calculation. Its restoration changes the denominator relative to shown-only summaries.

| Law | Fits | Rev 4 | Finite | Cap | Shortened | Rev 4 hits |
|---|---:|---:|---:|---:|---:|---:|
| ordinary | 100 | .02824 | .02824 | .02824 | 0 | 94 |
| few | 120 | .20038 | .18676 | .19312 | 54 | 117 |
| two_p2 | 120 | 1.44000 | .29793 | .31007 | 88 | 116 |
| ref_p2 | 120 | .65118 | .24645 | .25130 | 60 | 120 |
| multi | 150 | 1.44422 | .33126 | .34100 | 106 | 137 |

BASE showed 93, 104, 94 and 133 PAR intervals on the four sparse laws, with median widths .925, 1.596, 1.437 and 1.552. These frequencies describe the designs only.

## Registered studies

**Zero CPU-hours for reruns or a new study.** No change ships, so neither rerun reason applies (`docs/development/method-benchmarking.md:680-714`). The fresh checks used the laws at `tests/studies/policy_ratio_interval.py:581-691`. The 13 nonzero readings represent 52,000 intervals, 832 historically withheld. Per 100 new fits, with changes relative to rev 4:

- `paf_missing_plain` at −1, +1 and +2 and `paf_missing` at −1 had no changes for either target.
- `paf_missing` at +1 and +2 shortened 21 and 30 per target under the finite rule. Mean PAR widths fell .000275 and .002094, PAF .004345 and .021544. At +2 each lost one hit. The cap changed none.
- `tilt_few` +2 PAR shortened 46 under each rule. Mean width fell .479387 and .476607 respectively, with 99 hits throughout. The historical shown-only denominator differs.
- `missingness_tilt_inference` has three PAR summaries covering 25,200 readings. No draw-level projection there. Absent rows.parquet, replicates.parquet and property-replicates.parquet prevent individual recounts. Summary rows cannot identify which committed fits would move under a rejected rule.

## Limits and handoff

The rule would enter at `inference/results.py:1137-1165`. Clusters, replicate designs, stamped degrees of freedom and curve-t bypass the addition. The sweep solves per repeat, takes medians then leverage (`sensitivity/missingness.py:850-875,939-989`). Untilting, generic contrasts and fold aggregation have separate callers (`estimators/tmle.py:13466`, `estimators/iptw.py:2169`, `inference/_hidden.py:560-562`, `inference/influence.py:2422`). X396 b825d47a0 is already in BASE. Its plan was absent at the requested revision. I did not test X385 or X413 integration, saved fits, repeated splits, refits, constant outcomes, unit changes or permutations after the stop. No claim depends on an external paper.

## Commands and last readings

- `date -u` → Fri Jan  1 23:10:41 UTC 2027
- `git clone --filter=blob:none --no-checkout` for each requested repository, sparse checkouts and detached checkouts → 3fc04a60b and 291a4a408. `git fetch origin codex/x399-amend` → 05638906fc06899bfc16b9c50a2325ca981fab7c. X424 had only the withdrawn branch. X399 four.py imports the two-solve taps from X424 and implements rev 4 for nonzero tilt. X424 rev 3 changes zero tilt only.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` → wcwidth==0.9.4. Import resolved to the requested checkout. The original shell exited during a wait and its temporary workspace vanished. I recreated it and consolidated the checks below. Times for steps 3 and 4 in the recovered log are approximate.
- Run from the parent of both checkouts with the requested Python path extended by the directory holding four.py from the fetched commit and X399’s probes directory. Use the locked interpreter, one numerical thread, and the X425 probe scripts. No registered draws.
- `screen.py repro rare:100 plain:100 edge:100 ordinary:100` → ordinary PAR 94 hits, zero changes, 180.41 CPU seconds.
- `screen.py multi:150 negative:30 wrong:30 weighted:30 three:30 few:120 two_p2:120 ref_p2:120` → ref_p2 PAR 120 hits, 60 shortened, 211.91 CPU seconds.
- `count.py` → last loss three PAR 23, finite upper .116251. `git status --short -uall` → three probe files in plans, clean library. No commit or push.
- Sites used were GitHub for both repositories and the Python package index and its file service for the locked environment.
- `date -u` → Fri Jan  1 23:26:43 UTC 2027

