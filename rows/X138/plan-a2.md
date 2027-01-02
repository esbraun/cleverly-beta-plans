# X138 A2 — pricing the two forests and linear lasso
Rev 2, 2027-01-02

## 0. Sources and precedence
Read calibration-result.md:3–56 first. This amends plan-a1-rev7.md §§2–4,11–12 over plan-a1-rev6.md §§2–5.
Everything else stands, including 1.5× on BOTH raw and adjusted times, SPREAD 3, windows, exclusions,
restarts, top-up, V1, thread forms, freeze before disclosure and no tuning on test results.
Library anchors are at b5160acfce6da77cc678ab6ff617a22d1eb77024. Probe anchors are at plans 24f75d7c8.
Evidence names below are in evidence/plan-a2. Only the attempt 4 grid and development extract supplied timings.

## 1. Scope

Keep both boosting prices including k=2 and logistic lasso at v≥4 with no threaded price exactly frozen.
BASE already ships these prices and partial-cost wording (learners/_cost.py:620–683,816–837).
Only three new single-thread prices can qualify. A miss leaves that pair unpriced with the clause
“the estimate missed a test design by more than 1.5 times”. Keep the existing no-model reason for fit failure.
No new options, learner changes, inference changes or caution work.

## 2. CPU seconds per training fit

Let n count rows, (b,c,m,d) the full design's binary, coded, 33–255 and dense counts, p their sum,
L=log2(max(n,20)/10). Keep column_class (learners/_cost.py:76–101). For the three pairs return
NotPriced("no training rows or columns") before arithmetic if n≤0 or p≤0. Keep the 90,000 cap.

**Forest.** learners/library.py:72–76,103–108 fixes 300 trees and ten observations per leaf.
In scikit-learn 1.9.1, ensemble/_forest.py:145–171,1524–1527,1901–1904 gives bootstrap counts
and sqrt(p) versus p candidate budgets. tree/_tree.pyx:230–250 stops at small or pure nodes.
At a node of s active rows tree/_splitter.pyx:169,334–376,413–443 and tree/_partitioner.pyx:95–105,189–212
show a gather and sort per visited feature, then a scan skipping ties. With K values there are at most
min(s,K)−1 ordinary boundaries without missing values. Only this count saturates locally.
A balanced level still visits order n rows. For s≈n/2^j the boundary work sums like
sum_j min(n,2^j K), with the upper levels contributing order n in total before s falls below K.
Lower levels contribute order n per level for roughly log2(K/10) levels when n≫K.
Scanning over depth motivates nL for mid. Sorting, imbalance, repeat values and early stops make this a proxy.

Use q=max(0.0784,4π(1−π)) for classification at observed prevalence π, q=1 for regression.
Set D=1−u sqrt(d/106) ln q. Fit exactly

    q^h [f0 + f1 n + n p^(β−1) (ab b L^eb + ac c L^ec + am m L + ad d L^ed D)].

Use free β in [0.3,1] or [0.7,1.1] respectively, eb,ec,ed in [0,1.5].
Classification h,u in [0,1], regression both fixed zero. The q floor is the 2% grid edge.
The dense interaction is empirical. With just the mid change five rare dense grid cells miss.
A common dense rarity exponent takes the 3,318-row engine to 1.884×. Width scaling keeps the
correction smaller on narrow designs. No claim beyond tested designs or about the cause of rarity effects.

**Linear lasso.** κ=0.8n/p. Keep κ≥1.25 inclusive. Below it say “fewer than 1.5625 training rows
per column, outside the priced range”. Fit exactly

    f0 + n(A + Bp + Gp²) + Jp² + E p(p+b)/(κ−1).

A,B,G,J,E correspond to LR2 coefficients a,b,g,d,e. Lowercase b counts binary columns.
Five-fold standardized fitting and Gram work motivate the inherited terms (learners/library.py:80–99,
linear_model/_base.py:902–904, linear_model/_coordinate_descent.py:827). The term represents collinearity in one-hot blocks.
Binary share is its proxy, with no conditioning guarantee. The old near-edge grid is dominated by dummy-rich
designs. LR2 gives 1.640× at 560×355, the new term 1.039× raw. Test this interaction directly.

**Fit.** Replace rule S and the κ ladder for these pairs with one form each, all eligible non-triple
grid cells, including every prevalence. Keep rev 6 log loss, 20 starts, bounds on log coefficients,
conditioning, agreement and score reporting. Allow reported boundary optima. No surviving fit means
unpriced. Require every retained eligible linear lasso grid cell in [1.25,2) within 1.5× adjusted, else unpriced.
No fallback to 2. No estimand, influence curve or remainder changes. The linear-remainder rule is inapplicable.

## 2a. Early challenge

1. For medians A,R the best simultaneous price is sqrt(AR), by bisecting their logs.
   In classifier, regressor, lasso order the misses require cuts of 27.19%, 1.13%, 8.75%.
   oracle.txt gives feasible prices 16.99, 98.02, 0.316 s against oracle 14.42, 89.32, 0.304.
   Worst factors over the spent sets are 1.4422, 1.1847, 1.1881 versus oracle ≤1.0037.
   These are exploratory single-start raw grid fits. They license a new test only.
2. routes.txt traces point, EP, mediation, dose, adaptive, ranking, longitudinal, survival and validation.
   Test group-limited folds, repeats, inner fits and refits through _planned_fits.py:1014–1080,1176–1177,1233–1265.
   The same size tuple must price identically under weight rescaling, zero weights and row permutation.
   Clusters affect counts upstream. The timer uses ones, so weighted runtime accuracy is untested.
   Saved summaries read stored plans. Contrasts, convergence handling, targeting and inference stay untouched.
3. Hardest inputs (attack.txt, forms.txt)
   - 60 mid columns, 2,500→18,000 rows, 128→64 levels. Raw seconds rise 1.888→14.424 and
     9.993→89.307. A constant mid contribution misses by up to 4.40× and 5.03×.
     At fixed 10k×106, 200 versus 64 levels costs 1.26× and 1.20×. Row and level effects need crossing.
   - 10k×355 dense, π=.0203. Scan alone predicts 39.47 against 71.54 s, interaction 73.58.
     Removing ten wide rare cells before fitting gives worst 1.705× there. Keep those anchors (pure dense d≥100, observed π<.1).
   - 501×320, κ=1.2525. Predicted 0.269/0.373/0.476 s for 0/160/320 binary.
     This large unverified separation makes equal-width controls essential.
4. Stop without new prices on invalid state, broken isolation, incomplete tests or changed timed work
   since the A2 pin. Loss of a wide rare anchor also stops the run. A single failed in-range test blocks its pair. Diagnose and publish every miss.
   Never delete a case, narrow after disclosure, change tolerance or rerun for a better draw.

## 3. Builder's changes only

- probes/p02c_calibrate.py:95–142,306–349,406–525,599–645. Copy to p02d_calibrate.py.
  Separate the three fitted pairs from all three state members. Use §5 lists and costs, no older timing inputs.
  At :181–186,279–297,489,554–584,823,1344,1677,1720,1880 replace stream prefix x138-p02c by x138-p02d,
  retaining key parts and seed algorithm. Keep original sentinel data seeds. Use family mid for pure mid additions, edge for other grid additions and sealed for synthetic tests except mixed below. Freeze ordered keys and digests.
  Sort each input list by cell key before allocation. For the fit use candidate names RF4 and LB, tag all,
  coefficient order f0,f1,ab,ac,am,ad and f0,A,B,G,J,E, exponent order β,eb,ec,ed then u,h if applicable.
- Same file :668–740. Separate m,d in forest hulls, pool for lasso. Use nominal shapes and π,
  all non-triple grid points as before. Only classifier 11003 and 27001 are outside among synthetic tests (design.txt).
  Report engine exceptions before launch. Stop on a changed synthetic list or loss of any added grid cell.
- Same file :1525–1544,1664–1683. Replace random padding by §5 fixed state panels, including top-up.
  Keep p02c_state.py:64–73,164–222,262–306,368 unchanged. Require evaluable V1 in both directions at freeze.
- probes/p03c_fit.py:73–95,131–154,189–206,478–489,544–562,571–581,631–646,835–843,894–907,998–1040.
  Copy to p03d_fit.py, import the new harness, use x138-p03d-starts, implement §2 in regressors,
  prediction and literals. Put u before h in bounded parameters. Use ln q for the multiplier.
  Keep :1074–1155,1245–1274 round trips and thread fits. At :1306–1399,1453–1525,1646–1782
  require the new queue and exact expected keys. Reject missing, duplicate or foreign measurements.
  Count only retained original or replacement slots, never both. Freeze literals, table, hashes and mutants first.
- learners/_cost.py:195–239,308–355,481–486,588–615,620–736. Store forest four-tuples in b,c,m,d order,
  mid exponent 1, log form, u on Forest. Apply forest q^h once in MemberCost.one. Preserve all other multipliers.
  Use all 15 nonempty corners when β<1, skipping zero width. Maximize CPU, break ties by wall then shape.
  For one varying count x the variable part is (s+x)^(β−1)(A+Bx+Cx^1.5), C≥0.
  Its derivative has sign of (β−1)A+Bs+βBx+C sqrt(x)(1.5s+(β+.5)x), increasing,
  so endpoints suffice. Lasso penalty increases with every count in range. Check widest refusal first.
## 4. Tests

Extend tests/unit/test_cost_forms.py:103–119,141,171–174,224 and tests/unit/test_planned_fits_cost.py:245–252.
Check 32/33/255/256 including reversed constant prefix and changed units. Check π=0,1 against .02,
499/500/501×320, fractional counts, zero width, 90000/90001, k=1,2,3,4,8 and refusal before division.
Enumerate small screened subsets. With normalized mid/dense rates .1/4, β=.5 and counts 99/1,
joint corners give 1.39 versus dense alone 4. Check independent literal arithmetic and frozen prices unchanged.
Mutate mid to dense or coded, swap binary/dense, zero u or h, erase binary premium, κ term or k=4 offset.
Run each applicable mutation on all corresponding tests under rev 6 §5's 2.25 witness rule.
Unit checks must catch each mutation even if timing has no power. Repeat rev 7 §9 dry faults on Google.

## 5. One Google timing run, no statistical study

studies.py reads 253 registered declarations and 4,260 committed summary rows. Zero pricing fields or
direct study consumers found. Zero verdicts expected to move, zero reruns, zero statistical CPU-hours
(method-benchmarking.md:745–760). No fix or invalidated verdict. Timing is separate.

**Grid.** Regenerate the 379 ordinary cells and 12 triples for these pairs identified by non-filler
grid records. Preserve their block multiplicities, 42 heavy once. Use wall_s times reps per record
then median by cell and thread, summing thread medians for triples. Add these synthetic crosses
- Both forests, pure mid, n in {1800,21000}, p in {24,80}, K in {48,192}, balanced classification.
  Add one pure mid 90000×24 grid cell, K=64, per forest task (π=.5 for classification).
- Lasso, p in {324,352}, n=ceil(tp) for t in {1.5625,1.8}, b in {0,p/2,p}, remainder dense.
Use design.py estimates for new cells, four heavy additions (21000×80 regression and both 90000×24). No trims.
New test and grid addition estimates use max(.5,prediction)+.05 s, also for k=4 as a conservative proxy.
Engine estimates substitute the corresponding spent raw time. Keep the original triple grouping.
Use the inherited synthetic law (:211–277). For new mid blocks set the first K entries per column
to 0 through K−1 then independently shuffle each entire column using the design generator before signal.
Check actual class counts for new synthetic designs. Abort on mismatch. Keep old grid generators.

**Fresh tests.** design.py and design.txt fix the inventory. Both forests cross n=2301,9201,18401
with K=33,128,255 on 48 pure mid columns at π=.5. Endpoints test pooling, middle tests curvature,
rows distinguish saturation from depth. Also run the following, ignoring π for regression.

| n | b/c/m/d | K | π | catches |
|---|---|---|---|---|
|3651|180/32/8/8|80|.08|binary dominance|
|8101|5/5/40/10|96|.50|mid dilution|
|15301|16/20/12/112|200|.25|dense dilution|
|27001|40/40/16/24|64|.05|rare mixture|
|42001|0/10/0/32|–|.35|long dense slope|
|751|8/8/0/8|–|.30|fixed overhead|
|60001|0/0/24/0|96|.50|long mid slope, both tasks|
|11003|0/0/96/0|96|.04|rare mid without dense interaction, classification only|
|12101|0/0/0/180|–|.025|rare width, classification only|

Lasso takes 751,15301,42001 above and p=320,344,353 at n=ceil(tp)+1 for t=1.5625,1.6,
c=floor(p/5), remainder dense. These bracket the old miss across widths. At 501×320 also test
all binary, half binary/rest dense, all dense and all mid K=72 to isolate the premium and ties.
At 641 and 801×320 use 64 coded/rest dense to test decay and the old κ=2 boundary.
Add linear lasso tests using family mixed (:247–267,279–289), drop-first one-hot blocks, no K override.
Use width 355 at n=557,643 (285 binary, 70 dense) and 106 at n=169 (85 binary, 21 mid).
These test one-hot collinearity near the limit, its decay and narrow designs. Use 643 to keep 641 distinct.
At 751 and 15301 add k=4 CPU and wall checks for every pair. Only passing k=4 on a passing pair ships.
Do not ship k=2 factors for these pairs. Keep interpolation and extrapolation reporting.

Regenerate the eight engine captures (:1867–1935) with fresh seeds and distinct keys.
Take the first rows in capture order, stopping if short. Binary ATE 17101 tests ordinary dense work,
continuous ATE 3901 tests both regressors. IPSI first/last treatment 8501/8001 test width,
last outcome 7901 tests history. Longitudinal censoring 8002 tests imbalance, survival censoring/hazard
6501/3001 test changing risk sets. Keep every applicable pair. design.py verifies the 31 test row
counts are disjoint from all 34 old counts and grid additions, including old threaded aliases.
Repeat on actual captures before timing. No claim about unrecorded work elsewhere.

**State and budget.** Retain classification boundary sets (:139–141,290–297,1204–1219), three each
at π=.5, boosting continuous 5000×106, lasso binary 10000×106,
forest mixed 5000×106. In every window append as fillers the 20 cheapest non-filler triplicated non-triple
grid keys per member and SHA half from attempt 4 by median(wall_s × reps), tie by key.
Include these keys in the lookup and resume ledger even for frozen pairs.
Use the same data across windows, distinct filler ids, order by new filler stream permutation of sorted keys
with window as part. Include all 120 even if an ordinary cell ran. State only, no contribution to prices.
This connects both halves even on short tails. Validate both halves and all three members on dry records.

409 grid cells plus 12 triples, 61 single-thread tests and six thread checks give 1,444 records before
fillers. Estimate 6.39+1.60 h, about 18 half-hour windows allowing for block ends, 69 s panels and
about 40 s boundary sets per window, one hour burn-in. Project 9.54 h, USD 3.83. Allow 10 VM-hours, 40 core-hours, about USD 4
at attempt 4's USD 6/14.94 h. Retain 18/20 h projection/stop and 24 h reservation, 96 core-hours.

**Gate sensitivity.** Conditional on valid state, three independent log-normal readings per design,
identical raw and adjusted readings and a common prediction/truth factor r, let H(x)=3Φ(x/σ)²−2Φ(x/σ)³.
Pass probability is [H(ln(1.5r))−H(ln(r/1.5))]^N for independent designs.
Pooled repeat log SDs .0089/.0045/.0392 give essentially 100% at ±10%, ±20%, +30% and also −30%
except lasso −30% at 54.13%. The only promise is “within a factor of 1.5 on the tested designs”.
Keep three repeats. Percentages below give high/low for additive percentage errors at σ=.10.
Factor rows give observed SD / σ=.10 for r or 1/r (equal by symmetry).

| error | classification forest (25) | regression forest (17) | linear lasso (19) |
|---|---|---|---|
|10%|99.993/99.986|99.995/99.991|99.995/99.990|
|20%|98.78/91.80|99.17/94.35|99.07/93.71|
|30%|65.90/0.13|75.31/1.12|72.84/0.66|
|1.45×|≈100/0.011|≈100/0.203|14.07/0.098|
|1.55×|<0.001/<0.001|<0.001/<0.001|<0.001/<0.001|
|1.70×|<0.001/<0.001|<0.001/<0.001|<0.001/<0.001|

At truth the union bound over both readings of 61 designs exceeds .9999995 at σ=.10.
One 1.70× error is detected with probability .969. No unconditional guarantee for drift, correlated
spells, two retained readings or errors varying by design. Thread tests gate only thread prices.

## 6. Plots and assessment

No new result, method, support key, plot or capability. All plots, refutations, validation and sensitivity
calculations read unchanged estimates. Check validation refit cost text and _summary/_setup.py:1442.
X413 meets this at summary rendering only. Keep its cautions and the X385 contrast and X396 interval
paths independent of price (git log 5e56e586a, 3b1640ed6, b825d47a0 respectively). No label work.

## 7. Docs

Change only pair coverage and calibration provenance in learners/_cost.py:5–30,
docs/technical-reference/nuisance-learners.md:232–241, docs/user-guide/run-time-and-memory.md:92,
longitudinal-estimators.md:37, methods-learners.md:745 and docs/examples/learner-choice.ipynb:430.
Say “within a factor of 1.5 on the tested designs”. Keep X138 open and X163-F10 separate.

## 8. Order and runner brief amendments

1. Independent challenge, then harness, literal reader and tests. Freeze queue, design hashes and code pins.
2. Amend brief-calibrate-google.md:8–20,36–53,81–121 for run x138-p02d-1, one on-demand
   c3d-standard-8, four whole cores, one shard, new directories only. Pin BASE and reviewed plans commit.
   Generate captures on Google before queue freeze. Use the new probe and matching locked environment.
   For round trips use the reviewed cost-only reader revision. Verify identical timed sources against BASE.
3. At :134–182,198–322 and probes/p02c_vm_checkpoint.sh:19–25 switch all logs, snapshots and archive
   names to p02d attempt 1. Preserve restart, private opaque transfer, hourly verification and end CPU check.
   The run owner checks completeness, records the frozen digest before opening once, then publishes verdicts.
4. Merge passing prices only after independent review.
   Preserve distinct session provenance. Run whole-fit witnesses separately on Google.

## 9. Open questions

Does mid work plateau? Only candidate boundaries per node can saturate. Keep the scan term.
Binary share proxies one-hot collinearity. Let equal-width cases veto the price. Keep the wide rare anchors
and their independent challenge. Do not infer cross-session accuracy from one machine.

## Changed since revision 1
- §§2,3,5,9 explain the proxy and add three mixed lasso tests. §5 adds long mid cells for both forests.
- §§3,5 add rare mid classification and its hull exception. §§5,7 limit the promise and extend the table.
- §§0,1,3,7,8 use b5160acf and drop completed work. §5 and design.py recheck overlap, counts and costs.
