# Fix-9 plan: MTP density-ratio tail weighting

Rev 3.6, 2026-11-18, amended 2026-11-19 after design review 3 (post-pilot changes; rev 3.5, 2026-11-14). Planner: Opus (cloud thread "Fix MTP density-ratio tail weighting", 3rxpsh).
Code read at cleverly-tmle `0ffb28e5` (origin/main); every `file:line` below is at that commit
unless it names another ref. X70's hazard-MTP code was read with `git show` at
`origin/claude/x70-part-c` (rev 1 at `92036ad`; the cited lines still match at `953fe59`).
Sources: the first-hand reading in `rows/Fix-9/sources.md`. Rev 1 is commit `41dbe74` and its review
is [plan-review.md](plan-review.md). Rev 2 is commit `f2091fa` and its review is
[plan-review-2.md](plan-review-2.md). Rev 3 is commit `5754bba` and its review is
[plan-review-3.md](plan-review-3.md). Rev 3.1 is commit `1712b1d` and its review is
[plan-review-31.md](plan-review-31.md). Rev 3.2 is commit `e9e4250` and rev 3.3 is commit `5f3709a`;
their review is [plan-review-33.md](plan-review-33.md). Rev 3.4 is commit `1a88708`. The study it
planned is built at cleverly-tmle `b053ebca`, and its design review is
[design-review.md](design-review.md), with probes in `probes/design-review/`. Review 3's origin/main diff (`1b3148dd`) touches no cited line.

Probes. Rev 1's probes are in `rows/Fix-9/probes/`, rev 2's in `probes/rev2/`, and the reviews'
scripts in `probes/review1/`, `probes/review2/` and `probes/review3/`. Rev 3's and rev 3.1's are in
`probes/rev3/`. Rev 3.1 adds `clf4.py` (the lowered-map steps on four laws), `hgbdiag2.py` (the
booster misfit signature on G, T and B), `tailpp.py` (tail-reading pass probabilities),
`gate_pred.py` (predictive `ic_gap` pass probabilities), `clusters.py` (isolated dose clusters), and
reruns of `w3gl.py` (the pass cap), `lrn.py` and `lrnb.py` (refits on T, G and B and boosting at
20,000 on T, C and S). Rev 3.2 adds `clf5.jsonl` (`clf4.py` extended with law Tneg and rev 3's
dose-only steps as a mutation), `clusters2.py` (the cluster warning's eager control), `ltime.py`
(one longitudinal default-route fit per engine) and the count ceilings in `tailpp.py`. Rev 3.3 adds `ltime2.py` and `ltime2.txt` (longitudinal
default-route fits timed with step columns). Rev 3.4 adds `trim34.py` (a point policy fit's two truncation
axes, and `ratio_trim` on a continuous-node `LTMLE`), `trim34e.py` (`ratio_trim` on `LTMLE` and `SDR`, both routes),
`trim34f.py` (a candidate composition fix) and `bins_clf.py` (the classifier route ignores
`density_bins`), each with its `.txt` output. Rev 3.5's probes are in `probes/rev35/` and import
cleverly from an extracted `b053ebca` tree: `m2diag.py` (the review's draw 11 decomposed),
`opentail.py` (open against closed outer bins, exact masses), `gapratio.py` (ratios of empty run
to local span per law), `m2patch.py` (the candidate grid, patched over `_refine`), `m2run.py` with
`summ.py` (oracle-hazard gaps, shipped grid and candidate on the same draws), `m2edge.py`,
`clus35.py` (the cluster warning under both grids), `fall.py` (fall clauses by resampling),
`w4f.py` (witness W4f), `extend35.py` (the extension rule) and `passprob35.py` (count-clause and
whole-study pass probabilities), each with its output. `out_pytest_thin3.txt` is the run of the
reconstruction witnesses and the study design test with the candidate grid. Rev 3.1's
and rev 3.2's runs import cleverly from an extracted `0ffb28e5` source tree. The
rev 3 list:

- `rread.py`: the rev 3 reading, vectorised over rows (row-wise segments, floor, declared support,
  `end="nearest"` by default; `end="second"` reproduces rev 2's end rule).
  `grids4.py`: the rev 3 grid (rev 2's grid with the relative gap test). `pkgmass.py` passes exact
  masses through the package's hazard clip.
- `lawsb.py`, `truthb.json`: laws B and U with a covariate-dependent support. `laws.py`,
  `truth2.json`, `law.py`, `grids3.py`, `recon.py`, `mm.py`, `repr.py`, `patch2.py` and `patch3.py`
  are rev 2's modules, which the rev 3 probes import unchanged.
- Covariate-dependent support: `bnd_r3.py` (exact masses), `ictmb.py` (oracle-hazard TMLE),
  `lrnb.py` (learned hazards).
- Four laws on the rev 3 design: `rep7.py` (grid choice), `rep9.py` (end rule, Table 1),
  `rep8.py` (`oracle_bins`), `ictm.py` with `patch4.py` (oracle-hazard TMLE, mode `r3`),
  `icgate4.py` (pass probabilities), `witness4.py`, `drproxy4.py`, `outlier4.py` (run with the
  rev 3 reading; outputs `witness5`, `drproxy5`, `outlier5`), `gridcheck4.py`, `w3r3.py`,
  `w3gl.py`, `t_w3b2.py`, `t_g4.py`, `diag128.py`, `endrule.py`, `passes.py`.
- Learned hazards and the booster diagnosis: `lrn.py` (now with the `v4` grid and `r3` reading),
  `reread3.py` (re-reads cached fits under the rev 3 reading; `REREAD_KEYS` picks the end rules)
  and `hgbdiag.py`.
- The classifier stall: `clf.py`.

Each probe sits next to its `.jsonl` output. They import cleverly from the `0ffb28e5` tree and were
run from `/tmp/claude-0/fix9-plan/`, so their `sys.path` lines need editing to rerun. Rev 3 probe
compute: about 25 CPU-hours on at most 3 processes, single-threaded BLAS, some of it rerun after
two container restarts.

## Rev 3.6: post-pilot changes before the re-pilot (set C)

Rev 3.6 records the code changes made after pilot sets A and B were read, and what they do to the
declared readings. No margin, law, budget, cell or threshold changes. Probes are in
`probes/pilot-read/` and `probes/rule-a/`.

**The thin-stretch count stops at the next wide run** (cleverly-tmle `9debbd19`, `3c9574c4`;
[impl-review-3.md](impl-review-3.md)). Law C's 20,000 tail read 8 of 3,000 draws over its bound,
because the factor-3 count ran to the sample's end through the far cluster. The count now stops at
the next run longer than its own local span and `2 h`, cut or not. The tail falls from 8 to 1 of
3,000: the fix removes 8 and introduces 1 (draw 2122), and on fresh draws 6 fall to 1 (draw 968,
cut from 0.393 to 0.1021). Draw 2122 was created by the fix, not left over: it read 0.0234 before
the fix and 0.1052 after it, through the declared factor-3 merge of an uncut run of 1.08 local spans
into a 20-row bin beside the far cluster's gap. G's own tail pilot shows the same configuration under
the rule it already declared (draw 975, 0.1017). Grids without a second wide run beyond the thin stretch are unchanged by
construction, but that second run need not be a far cluster: an ordinary sparse heavy tail
(Cauchy, rounded t3) also qualifies, in about 1 draw in 300. The change moves 163 C rows
(`ic_gap_tail_C_n20000` 162 draws, `ic_gap_C_n20000` draw 25).

**The classifier steps read a one-sided observed bound** (cleverly-tmle `cf1fc429`, then
`360eff5e`; [impl-review-4.md](impl-review-4.md) option (a)). The pilot's steps read each fold's
whole observed range as a support, which zeroed a held-out sample maximum on G. Support-only steps
(`cf1fc429`) lost the true edge step of an undeclared bounded dose (Exp(1 + W/2), `Shift(0.5)`:
ratio RMSE 3.68 against 0.072). Under rule (a) a declared support always wins; without one, per
fold, a side of the off-atom training rows' observed range is used only if some training row's
image passes it, otherwise that side is open. Caps and breakpoints are unchanged. Probe table
(`probes/rule-a/table.txt`; medians of the ratio error unless named):

| case | rule (a) | pilot rule (both sides) | support only (`cf1fc429`) | declared |
| --- | --- | --- | --- | --- |
| W11b held-out maxima, `r_n/r0` | 1.05, 1.34, 1.04, 1.17, 1.24 | 0.005, 1.91, 0.0, 0.003, 0.009 | 1.07 to 1.26 | |
| G | 0.0484 | 0.0484 | 0.0497 | |
| Gneg | 0.0477 | 0.0554 | 0.0483 | |
| T undeclared (bottom-region bias) | 0.0962 (0) | 0.0962 (0) | 0.1383 (+0.222) | 0.0955 |
| S | 1.5545 | 1.8752 | 1.5530 | |
| Exp(1 + W/2), `Shift(0.5)` (mean `r_n` on `a < 0.5`) | 0.0666 (0.001) | 0.0719 (0.001) | 3.677 (0.515) | 0.0412 |

The zeroing that remains is on the side rule (a) uses, G's lower tail: at 2,000 about 6 rows lie
below the minimum plus 1 (truth 0.125, fitted 0.055) and carry 2% of the squared error (RMSE 0.0526
against 0.0533 with that side open); at 20,000, 0.1% over 3 draws (`used_side.txt`). Review 5's
20 independent draws at 2,000 (`probes/impl-review-5/used_side_tails.py`) put that share at a
median of 0.6% and a **maximum of 12.2%** on G (about 5 rows, truth 0.114, fitted 0.067 against
0.112 with the side open; overall RMSE 0.0453 against 0.0447), at most 6.3% on C (8 rows), and
nothing added on S, where the logistic misses the one affected row equally either way.

Rule (a) adds two masks, and each has a W11b witness with a mutation control (review 5, B1). Rows
at a declared atom stay out of the observed range: with an atom at 0 on a quarter of the rows and
a continuous part `1 + Exp(1 + W/2)` held off the atom and shifted by 0.5, the ratio RMSE on the
continuous rows is 0.04 to 0.08 and the mean ratio on `[1, 1.5)`, where the truth is 0, is about
0; with the mask removed they are 2.2 to 5.4 and 0.51 to 0.53. A piece's images count only on its
own rows: under `Piecewise` (`Shift(-1)` below 0, `Shift(+1)` from 0) on W11b's moved maximum,
`r_n/r0` there is 0.49 to 1.34; counting the down piece's images outside its piece zeroes it
(0.000 to 0.004).

**The steps-neutral readings stay evidence.** Under support-only steps G, C and S under `Shift(1)`
kept no step, so "the steps change the median by at most 10%" would have been true by construction
and was to be dropped. Under rule (a) each keeps a lower step from its observed minimum, so
`STEPS_NEUTRAL_CASES = ("G", "C", "S")` is again a real comparison and stays declared unchanged.
Gscale keeps no step (identical with and without, so it is not evidence). Gneg keeps an upper step,
and W11a's Gneg check compares two different designs. T and Bp2 declare their support, so rule (a)
does not touch them.

**Regeneration list (5.3), checked for undeclared one-column classifier fits.** Both `OracleRatio`
classes, `OracleLogOdds`, the two `QuadraticLogistic` learners (pricing, refuter band) and the
`mtp-boundaries` learners set `policy_steps = "omit"`, and `mtp-boundaries`' classifier cell uses a
`DummyClassifier`, so none moves. `mtp-tuning`'s boosted classifier keeps the steps; law Q with a
tuned cap is undeclared, so it moves, and it is on the list. `hazard-mtp`'s `RatioLogistic` uses all
columns; its gaussian law is undeclared under `Shift(1)`, so it moves, and it is on the list.
`longitudinal-mtp`, `mtp-boundaries`, `mtp-policy-variance`, `policy-point-mtp` and
`refuter_calibration_band` (does not move) are on the list.

**`hazard-mtp`'s unused wrong classifier is gone** (review 5, S1; design review 3, (6) 3). Main
removed `DoseOnlyRatio` as unused (`0e9ed980`) and now refuses a wrong mechanism off `levels`; the
merge took main's side, and this branch's column fix is superseded. Every fit set of the study and
every primary draw declares a wrong treatment or censoring model on `levels` only, so the committed
`properties.csv` has no mechanism-wrong classifier cell and no committed value ran through that
learner. Line 74 of the method-evidence page is already right on main. Only the line-66 edit stays
held for the `hazard-mtp` regeneration: `RatioLogistic` receives the policy's step column at some
nodes under rule (a). `hazard-mtp` stays on the list for PR 1's density cells and rule (a)'s
classifier cells.

**Pilot sets are refused when they would mix code versions** (review 5, N2). `collect()` refuses a
label a later set reruns without every replicate an earlier set holds, and a set holding a
`(label, replicate, reading)` twice.

**Re-pilot (set C).** [runner-brief-pilots-C.md](runner-brief-pilots-C.md) reruns, at the pushed
head, every pilot label the two changes move, with the same pilot seeds (on the longitudinal labels the
change is small: 14 `LTMLE` and 12 `SDR` draws of 400 move, `LTMLE` draw 81 by 2.2e-5 on
`up then history`; `long_columns.py`, `ltmle_parent_*.txt`); the earlier rows stay in
`pilot.csv.gz` marked `superseded` (`PILOT_SETS`, `load()`). The extension rule is applied when the
set is read. Both fixes were diagnosed on the pilot draws that set C reruns with the same seeds,
so set C's pass on those labels is in-sample for the fix. The reading reports the fresh-seed
checks beside it: C's 20,000 tail fell from 6 exceedances to 1 on fresh draws (against 8 to 1 on
the pilot draws), and review 5's 20 independent draws give the lower-tail share above. `classifier_Gcap_n2000`
does not move under rule (a) (the cap's inside term already binds) and reruns as a reproduction
check, comparing `estimate`, `std_error` and `ratio_error` only.

**Sets C and D read** (cleverly-tmle `30210f1c`, `e84569cf`, frozen at `5cbec8f1`). Every unmoved
set-C draw reproduces its estimate, SE and ratio error exactly (Gcap 20 of 20; `ic_gap_tail_C`
2,838 of 3,000; LTMLE 386 and SDR 388 of 400, the moved draws exactly the column scan's). The
extension rule, read block by block (`calibration_stop`), puts every gated arm at target: density
G and C at 1,200 draws, density T, DR T, classifier G (plug-in 0.921, SE ratio 1.019, coverage
0.954) and LTMLE (0.987, 1.009, 0.9475) at 800, DR G, classifier T and SDR at 400; no departure.
LTMLE's blocks past 800 are committed and not read. Noise power holds (spreads 1.007, 0.983,
1.082 against 1.523). The `ic_gap` family passes with 0.955 (C's tail 1 of 3,000 is in-sample for
the grid fix; fresh draws went from 6 to 1), clusters with 1.000, and the whole study with
**0.934** predictive against 0.90. At the pilot's median seconds P1 to P11 cost 486.1 CPU-h (607.6
with margin), the largest part P5/P6 at 51.9 (13.0 h on 4 cores); no part splits.

**The coverage leg reads the shipped interval** (design review 3, B1; decided by the coordinator).
The merge with main brought main's default intervals: the skew-widened t interval for a point
estimate of a continuous outcome, and MOVER on the range-logit arms for the longitudinal contrast.
The study's positive cells read `fitted.ci`, so every gated calibration and density DR cell's
coverage leg is the shipped interval. The gate reads it, because the study validates what ships.
The shrunken-SE and noise controls and the pre-fix row stay symmetric at `CRITICAL`. The
regenerate.py docstring, the properties docstring and the design test say so.

The pilot rows predate the shipped interval, so the design test now reads pilot coverage at it:

- The density and DR arms (4,400 draws) are refitted on the merged code. Their limits are stored in
  `pilot-limits.csv.gz` with each refit's estimate and SE, which match the committed rows to 1e-12.
  A fast test refits one draw per label.
- The classifier and longitudinal arms (classifier G and T, `LTMLE`, `SDR`) use a conservative
  bound. The design test counts any draw within 1% of a symmetric limit (`NEAR_LIMIT`) as able to
  change side in either direction. `calibration_stop` evaluates the plug-in and the departure test
  at every count the bound allows, for every block up to the stop, and refuses if the counts
  disagree on a decision. No count disagrees, so no draw needed an exact refit. What the bound
  rests on differs by interval (design review 3, verification (a)):
  - **Skew-widened t (classifier G and T): one-sided, gains only.** The skew-widened t never
    narrows a side, by construction (`delta.py:420`). Across the 4,400 same-law density and DR
    refits, the smallest side ratio, shipped over symmetric, is 1.0004. The largest widening is
    3.3% (G) and 1.05% (T), so a symmetric 1% band is not itself a demonstrated bound. Counting
    gains only, the classifier decisions hold up to a 6% widening: the worst plug-in is 0.920 on G
    and 0.916 on T.
  - **MOVER (`LTMLE`, `SDR`): two-sided.** MOVER can narrow a side, by about 0.6% where probed.
    Both arms keep their stops at ±3%: `LTMLE` stops at 800 with plug-in 0.987, and `SDR` stops at
    400.

  No reading changes.
- An arm at target enters the whole study as its SE-ratio clause times its coverage clause, the
  latter at the shipped coverage (worst count where bounded). Before the merge it entered as 0.9975
  flat.

Worst cases (`probes/b1-shipped/readings.txt`):

| arm | stop (draws) | coverage at the stop, symmetric to shipped | earlier blocks' plug-in (worst/best) | plug-in at the stop (worst) | arm reading |
| --- | --- | --- | --- | --- | --- |
| density G | 1,200, target | 0.9483 to 0.9483 (exact) | 0.000; 0.639 | 0.985 | 0.9975 |
| density T | 800, target | 0.9437 to 0.9437 (exact) | 0.005 | 0.994 | 0.9969 |
| density C | 1,200, target | 0.9592 to 0.9633 (exact, 5 draws gain) | 0.004; 0.693 | 0.982 | 0.9902 |
| DR G | 400, target | 0.9425 to 0.9450 (exact, 1 draw gains) | | 0.943 | 0.9974 |
| DR T | 800, target | 0.9475 to 0.9475 (exact) | 0.809 | 0.969 | 0.9975 |
| classifier G | 800, target | 0.9537; bound 0.9525 to 0.9550 (1 may lose, 1 may gain) | 0.878/0.879 | 0.921 | 0.9975 |
| classifier T | 400, target | 0.9475; bound 0.9450 to 0.9475 (1 may lose) | | 0.995 | 0.9974 |
| `LTMLE` | 800, target | 0.9475; bound 0.9463 to 0.9500 (1 may lose, 2 may gain) | 0.162/0.556 | 0.987 | 0.9975 |
| `SDR` | 400, target | 0.9475 (no draw within 1%) | | 0.978 | 0.9975 |

Every stop is unchanged, and no departure appears at any count. Calibration family 0.9697,
`ic_gap` family 0.9550, clusters 1.000: the whole study passes with **0.926** predictive (0.9261),
against 0.934 at the symmetric interval and the 0.90 floor. C's coverage clause (0.990 at 0.963)
accounts for most of the fall. The frozen readings carry it, with a control that the symmetric
read of the stored rows gives C 1,151 covered draws and a higher figure.

`mtp-pricing-censored`'s one-draw check ran on the merged tree (`probes/b1-shipped/pricing_censored.txt`).
Replicate 0 of both scenarios reproduces `estimate`, `std_error` and `initial_estimate` exactly. Its
`ci_lower` and `ci_upper` move by up to 0.9% under main's interval, which main's asymmetric screen
already records for the study (`neutral`, coverage change 0.004). The censored-panel bound change
(`_bound_reaches_a_factor`) touches only the truncation curve, not a fit. The study does not queue.

## Rev 3.5: findings of the study design review and their disposition

The study is built at cleverly-tmle `b053ebca`, and [design-review.md](design-review.md) reviewed its
design (fix then run: 1 blocker, 7 major, 7 minor, 3 nit). Every finding is adopted, with the
coordinator's decisions on findings 3, 4 and 6, and none is rejected. Finding 2 is a method defect.
It is fixed in the grid (2.5), not in the study. The implementer applies the fixes. The pilots that
do not read the density grid (`runner-brief-pilots-A.md`: the calibration pilots on the classifier,
`LTMLE` and `SDR`, and the `classifier_*` labels) may run now with their cells and seeds unchanged.
Every other pilot waits for the grid fix, and the booster-family labels also for finding 1.

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (blocker) | the booster ceiling is recomputed from the draws it judges, so it cannot fire | adopted. The ceilings are frozen at the probe values, G 3, T 6, C 2, S 2, B 8 and U 4 of 20 draws (`tailpp.py`, which predates every pilot draw), as the module constant `BOOSTER_CEILINGS`, committed before any `boosting_*`, `stacked_*` or `learned_*` label runs. `reported_readings` compares each law's count of 2,000 draws above 1.0 with it. The `>= 0.5` assertion is dropped: the tail reading is reported, and its breaches route by the signature | 5.1, 7 |
| 2 (major) | on G at 20,000 the grid can leave the sample maximum alone in a one-row end bin, which carries 99% of the IC gap (1 exceedance in 135 draws; clause pass about 0.74) | adopted as a method defect, fixed in the grid. Diagnosis on the review's draw 11: the relative gap test's factor 1 let an ordinary top spacing (1.013, longer than the span of the 20 rows below) cut a gap; the floor `min(TAIL_ROWS, m)` then closed a one-row bin; that bin is the open outer bin, whose probability holds the mass beyond the maximum. So `g(a)` read 3.81 times its truth and `g(a - 1)`, in the flat gap bin, 0.405 times: `r_n` 1.55 against 14.57. The own-secant end rule plays no part. Fix: a run with fewer than `TAIL_ROWS` observations beyond it becomes a gap only when longer than 3 times the local span (false isolation per exponential tail: 9.1% at factor 1, 0.20% at 3); other runs keep factor 1, so C's far gap stays. Over the review's 135 draws the exceedance goes (draw 11: 0.1206 to 0.0612; largest 0.0660) and one-row end bins fall from 13 to 0; over 300 fresh draws the largest gap falls from 0.0987 to 0.0826 and thin end bins from 26 to 1. T, B and U do not move; S improves (largest gap at 2,000 0.071 to 0.034). The reconstruction witnesses (58 tests) and the design test (30) pass with the fix. C's fall reads 0.411 (pass 1.000 at 80 and 30 draws). New witness W4f; a new 20,000 tail pilot of 3,000 draws per gated law, read by a Jeffreys beta-binomial | 1.2, 2.5, 3.1, 4.1, 5.1, 7 |
| 3 (major) | S's IC has an infinite fourth moment, so the normal sizing overstates its pass (73 of 80) | adopted by moving the classifier arm on S to reported, cells, seeds and pilot unchanged. More draws do not work (the SD converges at about `R^-0.2`; 0.0125 would take about 530 CPU-h). No robust reading is standard for this rule, and one adopted for the failing arm alone would make the test easier. Classifier G and T carry the gated claim; the family is nine arms, 0.978 | 3.7, 5.1, 5.2 |
| 4 (major) | the whole-study pass of 0.82 is too low (review estimate 0.56), and a non-calibration red has no route | adopted. The design test computes and states the whole-study figure from the pilot: **0.954** predictive at no tail exceedance (0.978 plug-in), from 0.978 (calibration) x 0.975 (`ic_gap`) x 1.0 (falls, 2,000 bounds) x 1.0 (clusters, from 3,000-draw dose pilots). Declared route: a red `ic_gap` or `cluster_warning` row is a defect suspect; a defect is fixed and rerun under a fresh declaration; with no defect the row stays red and reaches `reporting` only through a coordinator decision in `guide/decisions.md`. No margin, law, budget or cell changes. No count is raised: each non-calibration clause passes with at least 0.995, and a larger 20,000 count would lower the per-draw clause | 5.1 |
| 5 (major) | the extension rule has no stop and an undersized reserve | adopted. Extend by 400 while the plug-in is below 0.90; stop when clear, at a confirmed departure (the pooled 99% SE-ratio interval excludes 1, or the 99% coverage interval excludes 0.95), or at 3 extensions. For a calibrated arm: 0.91 extensions expected, clear 0.897, departure 0.026, cap 0.076 (`extend35.py`). The reserve is the cap, 161.4 CPU-h | 5.1, 7 |
| 6 (major) | the derived controls read the positive's draws, against `guide/studies.md:102` | adopted, as the coordinator decided (comply). Own cells and streams for density G, `G_classifier` and `LTMLE`, 1,000 draws each, read by both controls: 48.5 CPU-h. "Fails both clauses" corrected to the SE-ratio clause | 5.1 |
| 7 (major) | no code reads the reported readings or the breach routing | adopted. `reported_readings(pilot_rows, property_rows)` computes every reported reading, the ceilings and the three-mark routing from mark columns the pilot writes; a fast test compares it with the committed `readings.json` | 5.1 |
| 8 (major) | the declared run does not fit one runner | adopted. Eleven cloud parts of at most 54.3 CPU-h (13.6 h on 4 cores) and an assembly run of 2.8 CPU-h, which suits the local queue | 5.1, 7 |
| 9 (minor) | line 1637: the shift on B and U is 1, not 1.2 | adopted | 5.1 |
| 10 (minor) | the B and U truths sit about 2 MC SEs from quadrature; S's SD is 6.6% high | adopted. Quadrature truths and S's SD 2.376; the test asserts quadrature to 1e-5 | 1.2, 5.1 |
| 11 (minor) | the DR control numbers are stale | adopted. As built: z +1.96 and +1.82, coverage 0.467 and 0.550; pre-fix z -1.60, coverage 0.620; the pre-fix test uses 100 draws | 5.1 |
| 12 (minor) | nothing checks the noise control's power | adopted. `TestThePilot` reads each pilot's SD against the control-count bound (1.85 x `SD(D0)/sqrt(n)` at 1,000 control draws; design review 2 tightens it to the 0.99-power bound, about 1.5) | 5.1 |
| 13 (minor) | the signature control does not use the booster's breaches | adopted. It fits the booster and asserts its draws breach | 5.1 |
| 14 (minor) | the stacked pilots are slow, not hung | adopted. 1.8, 1.7, 7 and 14 CPU-h for G, T, C and S (24.5), 4 jobs, the library unchanged | 5.1 |
| 15 (minor) | a red `GT__pooled` row has no route | adopted. Defect suspect, diagnosed on each warning draw's doses, under finding 4's route | 5.1 |
| 16 (nit) | the seed test checks only `r < 50` | adopted. Full counts, three extensions per label and the new streams | 5.1 |
| 17 (nit) | the `double_robustness` row name | adopted. Renamed `interval_calibration` (DR arms) | 5.1 |
| 18 (nit) | the design test's 0.85 family floor is unstated | adopted. Stated with the other floors and the whole-study figure | 5.1 |

Budgets at the smoke's times: the study costs 824.0 CPU-h (1,030 with margin), of which the declared
run is 543.8 and the pilots and reserve 280.2; the whole PR costs about 1,350.8 (1,689 with margin).

## Rev 3.4: findings of review 3.3 and their disposition

Every finding of [plan-review-33.md](plan-review-33.md) is adopted, and none is rejected. Findings 1
and 3 follow the coordinator's decisions. Checking finding 1 found a defect the review did not
name: `ratio_trim=`, the one ratio truncation the longitudinal engines have, does not reach the
estimate at a continuous node. Checking finding 5 found that the refusal breaks four registered
studies' classifier cells, not one e2e test. 3.6 and 3.7's code design is unchanged apart from
the items below.

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (blocker) | the truncation curves do not truncate an MTP fit's ratio; 3.8 and C8 say they work, and W15 cannot tell | adopted, as the coordinator decided. Point: the `g(W)` axis is refused on a policy fit with an empty propensity, through a new `_TRUNCATION_RULES` entry. No point ratio bound exists, and point `ratio_trim=` is refused (`_POINT_RATIO_TRIM`, `methods.py:1021-1028`). The observation axis acts on such a fit and stays available (law G with missing outcomes: 0.7717 at bound 0.05, 0.7580 at 0.4; `trim34.txt`). Longitudinal: on an MTP fit the curve sweeps `ratio_trim=`. The new defect is that **`ratio_trim` itself is a no-op at a continuous node**. It trims 10% of the entries at `q = 0.9`, yet `psi` is identical on `LTMLE` and `SDR` on both routes, and the status still drops the interval (`trim34e.txt`). On a trimmed row the implied mechanism `num/R~` exceeds 1, and `g_bounds`' upper bound of 1 clips it back (`sequential.py:462-469`; `SDR`'s partial weights the same). Stage PR 5 fixes the composition. With the candidate fix `LTMLE`'s `psi` moves by 0.0010 to 0.0035 between `q = 0.99` and 0.9 (`trim34f.txt`), and no registered study moves. The `targeting_curve` row was also wrong: that is an effect-curve operation. The `weights` plot has no parameter that misses the ratio. W15 checks that a binding bound moves the estimate, and new W16 checks the trim | 3.7, 3.8, 4.1, 6, 7 |
| 2 (major) | the gated longitudinal cells name no estimand, so the family may be mis-sized | adopted. Each longitudinal arm, and its control, gates `ate_regimen[up vs natural]`. `up` is `Shift(0.5, cap=5.5)` at both nodes, so the steps act at each node; the other six estimands are reported. Each point arm gates its law's one policy mean. Over every gated calibration test (ten SE-ratio clauses at 0.9975 and ten coverage clauses at 1 - 1e-13) the family passes with 0.975, so R stays 3,200. The study's other gated clauses are not calibration cells, and R does not move them; their product is stated in 5.1 | 5.1 |
| 3 (major) | merging the code before the moved studies regenerate leaves main's grid describing pre-fix code | adopted, as the coordinator decided: every 5.3 regeneration runs on the final branch code and lands in the one PR. Section 7 now gives the order, the briefs (cloud runners and the local queue in parallel) and a critical path of about 3 days after stage PR 5 passes review, with about 18 cloud runners free at the peak, and about 4 days with 6. The PR spends about 1,616.5 CPU-h (2,021 with margin) | 5.3, 7, 3.7 |
| 4 (minor) | the longitudinal re-timing does not show "no measurable cost" | adopted. The sentence is dropped. The cells are costed at the point stack's step factor, 1.65 times the measured 110.2 s and 223.6 s: 662.4 CPU-h against 401.6. The study total is 1,089.7 CPU-h (1,362 with margin). `SDR` runs in five parts of 640 draws (16.4 h each) | 5.1, 8 |
| 5 (minor) | the classifier with `density_bins` refusal breaks an e2e test | adopted, and wider. An AST scan of `tests/` finds the e2e test, `test_vector_study_spine.py` (318-322, 349-357, 426), and the fit helpers of `longitudinal-mtp`, `policy-point-mtp`, `mtp-boundaries` and `vector-mtp`. Those helpers pass `density_bins=oracle_bins(n)` whatever the route, so their classifier cells would be refused. They pass it only with `ratio="density"` from PR 5. This is result-neutral: the classifier route ignores `density_bins`, bit for bit (`bins_clf.txt`). No docs example passes both | 3.7 |
| 6 (minor) | W15 should check that the sensitivity rows read the cached ratio | adopted. On a continuous dose the policy axis is refused by name (`omitted_variable.py:603-609`). It answers only where declared atoms hold every observed and shifted dose. W15 gains that kind and checks that the reported representer equals the policy's clever covariate from `nuisance.policies` (mutation: a constant representer) | 3.8, 4.1 |
| nit | the Bp2 bottom-region bias with the steps | adopted, with the measured share. The with-steps rows hold a median 0.7% (at most 1.6%) of the squared error there. The review's 0.01% is the no-steps rows' share | 1.2 (Table 3c) |

## Rev 3.3: coordinator inputs after rev 3.2

Rev 3.3 has no review of its own. It applies five coordinator inputs, recorded here in the same
form as the review tables.

| id | input (short) | disposition | sections changed |
| --- | --- | --- | --- |
| C9 | gate the longitudinal default route (coordinator's decision under Eric's best-option rule) | `interval_calibration` cells on `LTMLE` and `SDR` at R = 3,200 with a shrunken-SE control on `LTMLE`, piloted with PR 4's steps. With 400-draw pilots the at-target fallback sizes the family: ten arms pass with 0.975 at 3,200 (0.925 at 2,800). Re-timed with step columns: 110.2 s and 223.6 s per fit (`ltime2.py`), against rev 3.2's scaled 207 s and 396 s. Longitudinal cost 401.6 CPU-h; study total 828.9 CPU-h (1,036 with margin). `SDR` runs in three cloud parts of 16.6 h; no local queue (re-costed in rev 3.4 at the step factor: 662.4 CPU-h, five `SDR` parts) | 5.1, 5.2, 3.7, 5.3, 6, 7, 8 |
| C10 | PR 1's reviewed implementation | knot tolerance `1e-12`; `DensityDiagnostics.density_reading_passes` and `density_reading_capped_rows`; a value at a bound on a bin edge reads the bin it closes (3.1, W3g). The classifier guidance of `estimands.md` moves to PR 5 (6, 7). RM18's comparator-density diagnostic (off by 6.2e-4) is regenerated in a declared run as part of the first PR, then its registered-excess pin and the roadmap's 0.064762 and 0.043925 are updated (5.3, 7) | 2.4, 3.1, 4.1, 5.3, 6, 7 |
| C11 | Eric's rule: a row's cleverly-tmle PR opens only after its studies pass and are committed | PR 1, PR 4 and PR 5 become reviewed stages on the row branch. `mtp-density-tails` and the RM18 regeneration run on that code, then one PR opens. The other regenerations follow in later PRs in the row (superseded in rev 3.4: every regeneration lands in the one PR). Tests that compare live code with committed outputs are named: RM18 (fails), `tutorial_semantics/sequential_pricing.py` (notebook rerun in the first PR), and `test_policy_variance.py` (checked at each stage) | 7 |
| C12 | every plot and refute, validate or sensitivity operation on an MTP fit works on the corrected routes or refuses with a reason | new 3.8 inventories each operation (file:line, arrays read, refit, behaviour per route). Readers use the cached ratio arrays on every route (rev 3.4 corrects the truncation rows, which read the arrays without truncating them). Refits keep the route, and under `None` use the route recorded on the result (PR 5). New W15 runs every capability row, `refute` test, validation function and plot on nine small MTP fits (three shapes x three routes), with three mutations. Its builders take the shape of Fix-14's `Kind` (`origin/claude/project-thread-1i60xq`) and register there and in Fix-13's plot matrix (on no branch yet) when they land | 3.8, 4.1, 7 |
| C8 follow-up | truncation curves and the band-rank placebo | folded into 3.8's rows (the truncation rows are corrected in rev 3.4) | 3.8 |

## Rev 3.2: findings of review 3.1 and their disposition

Every finding of [plan-review-31.md](plan-review-31.md) is adopted, and none is rejected. PR 1 is
being remediated against `impl-review.md`, and no finding needed a change to its sections (3.1 to
3.5). One rev 3.1 error that the review did not name is corrected too: 3.7 had vector `to_atom`
pieces resolving to the density route, but the density route refuses them before the last dose,
and the classifier fits them anywhere. A later coordinator message adds C8, the truncation curves and
the band-rank placebo.

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (blocker) | gated classifier DR cells claim a calibration the theory does not give; 8,000 is no better than 2,000 | adopted (remediation a). 2.2 and 2.7 state that with a learned ratio and a wrong `Q` the remainder is linear in the ratio error, so the route claims DR consistency, not DR interval calibration. The classifier DR cells become reported cells at 2,000 (G and T, 400 draws, with the both-wrong contrast on G). The 8,000 arms and the "larger remainder at 2,000" reasoning are removed. Eight gated arms remain at R = 3,200 (family 0.980). Study budget 494.3 CPU-h (618 with margin), down from 1,060.5 (1,326) | 2.2, 2.7, 3.7, 5.1, 5.2, 7 |
| 2 (major) | the resolved default misses estimators whose checks refuse anything but `"density"` | adopted. 3.7 lists every public signature that takes `None` (TMLE, `ModelSpec`, LTMLE, SDR, `_Baseline`, `SurvivalCTMLE`, `SurvivalDRTMLE`), every check that reads `"density"` with when it runs (`methods.py:1157` reads `== "classifier"`; the survival subclasses and the longitudinal IPW accept `None`), and the rule per estimator. W13 has one row per estimator class plus the study route, with the always-classifier mutation | 3.7, 4.1 |
| 3 (major) | a longitudinal node's empirical bound reads filler-dose rows | adopted. The bound is the minimum and maximum over `train ∩ fit_mask`; `steps` receives the fold's fitted training rows; the cluster warning reads a node's at-risk doses. W11b(iii) adds a censored two-node case whose mutation fails | 3.6, 3.7, 4.1 |
| 4 (major) | the longitudinal default has no evidence or steps witness; 5.3 names no moved cell | adopted. W11d checks the per-node columns. 5.1 adds reported `LTMLE` and `SDR` default-route cells (400 draws each, 67.0 CPU-h; one fit measured at 125.6 and 240.2 s before the steps). 5.3's audit of the regenerated studies finds that no cell moves route: each sets `ratio=`, passes `density_bins` or uses a `bin_design` learner (file and line per study). Each design test asserts the recorded route, so a missed cell fails before PR 3 queues it. Gating the longitudinal cells is put to Eric (8, item 6) | 3.7, 4.1, 5.1, 5.2, 5.3, 8 |
| 5 (major) | the cluster warning's false-alarm clause has no control; W13 and W14 missing from 4.1 | adopted. The eager control (rev 2's absolute gap test, `min_rows = 1`) warned on G in 21 of 40 draws (`clusters2.json`), so it passes the G and T clause with probability 4e-9. W13 and W14 are rows of 4.1 with mutations | 4.1, 5.1 |
| 6 | budgets use step-free times | adopted. The classifier cells are re-costed with the step times (G 90.3 s, S 79.4 s, T 107 s); the 8,000 arms are gone | 5.1 |
| 7 | W11c's mutation does not raise | adopted. The mutation is "the received design differs from the `steps=None` design"; 3.6 says a missed width-reading learner misreads silently, which is why the grep stays. The optional step-count attribute is declined: a learner the grep misses would not read it | 3.6, 4.1 |
| 8 | degenerate step columns | adopted. `fit_on` drops a column that is constant on the fold's stacked training rows or equal there to an atom indicator; W11e covers a covering `Piecewise` and an atom identity piece | 3.6, 4.1 |
| 9 | nothing pins "training rows only"; the per-row mutation is weak | adopted. W11b(ii) checks the fold bounds (mutation: whole sample). W11a gains rev 3's dose-only steps as a mutation: Gcap 3.4 times, Bp2 1.87 times (`clf5.jsonl`) | 4.1 |
| 10 | the misfit signature has no control and no count ceiling | adopted. The design test runs the marks on breaches from a broken reading (wrong-sample occupancy out of fold), and at least one mark must fail. Ceilings out of 20 draws, from Table 5b's posterior: G 3, T 6, C 2, S 2, B 8, U 4 (`tailpp.py`); exceeding one reopens that law's grid choice | 5.1 |
| 11 | `density_bins` or a hazard learner ignored under `ratio=None` | adopted. Either one makes `None` resolve to `"density"`, with the reason recorded; an explicit `"classifier"` with either is refused. W13 has both rows | 3.7, 4.1, 6 |
| 12 | calibration sizing names the wrong rule | adopted. 5.1 cites the fallback of `guide/studies.md` (each arm at target, family product at least 0.95, pilot extension below 0.90 plug-in) and the design test implements it, with one 400-draw extension per classifier arm budgeted | 5.1 |
| nit 1 | Gneg is not a decreasing map | adopted. Gneg is renamed a downward shift; Tneg (law T, doses at or above -1 moved down by 1, the rest held, declared support) is added to W11a: top-region bias 0.000 with the steps, 0.209 without, 0.222 with the support term dropped | 3.6, 4.1 |
| nit 2 | X77's identity check covers classifier cells only | adopted. Every cell gets the one-draw identity check after PR 1, PR 4 and PR 5, plus the route assertion | 5.3 |
| nit 3 | the docs should say a 1 or 2 row far cluster is missed | adopted, in 3.7's docs item | 3.7 |
| C8 | truncation curves and the band-rank placebo must use the corrected route and the resolved default | checked at `0ffb28e5`. The point and longitudinal truncation curves retarget or replay the fit's cached ratio arrays, so they inherit PR 1's reader and the resolved route with no change. The band-rank placebo refits through `estimator.refit`, which re-learns the density through PR 1's reader. PR 5 makes `refute` refit on the route recorded on the result (W13 row). The only registered study fed is `refuter_calibration_band`, which does not move. **Corrected in rev 3.4** (review 3.3, finding 1): the curves read those arrays but do not truncate them. On a point policy fit the swept `g(W)` bound acts on an empty propensity, and the longitudinal bound acts on no continuous-node ratio. The point `g(W)` axis is now refused, the longitudinal curve sweeps `ratio_trim=` (3.8), and the band-rank placebo part stands | 3.7, 4.1, 5.3 |

## Rev 3.1: findings of review 3 and their disposition

Every finding of [plan-review-3.md](plan-review-3.md) is adopted; none is rejected. PR 1 started
from rev 3's sections 3.1 to 3.5 and 4 and already applies the PR-1 minors (findings 3, 4 and 6, and
`classifier_ratio(atoms=)` in 1.5). Rev 3.1 changes those sections only where review 3 found an
error, and lists each change in the last column. Three coordinator messages add rows. C5 is Eric's
OQ1 decision of 2026-11-14 04:08Z to switch the default to the classifier route, which makes 3.7
the plan of record. C6 is X70 part (c) as cleverly-tmle #646. C7 is X77's new study and the study
learners that read the classifier's design by width.

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (major) | PR 4's steps cover only a `Shift` capped at the support's top | adopted. The steps are now the indicators of each piece of the branch's lowered map: the image of each smooth piece's part of the support, and each identity piece, evaluated per row and per fold. That covers `ModifiedPolicy` and `Piecewise` pieces (row-specific bounds), a cap inside the support, decreasing maps and tuned per-fold caps; the bound comes from a declared support, else the fold's training range, labelled an empirical step. Measured with the logistic learner (W11, 5 seeds): Gcap 0.316 to 0.080, Bp2 0.079 to 0.039, T 0.080 to 0.043, Gneg level (0.026). Each column kind has a mutation that fails (1.5 to 3.4 times). With the default stack, 10 draws (Table 3c): Gcap 0.150 to 0.067, Bp2 0.071 to 0.047, Gneg 0.042 to 0.038. 5.3's PR 4 list is re-read | 1.2 (Table 3c), 1.3, 3.6, 4.1 (W11), 5.1, 5.3, 6, 7 |
| 2 (major) | booster tail reading has no pass probability | adopted, thresholds unchanged. Table 5b computes each clause's predictive pass probability (T 0.60, B 0.56 for "at most 2 of 20 above 1.0"; family about 0.004 predictive). T and B are declared at risk, and every breach is routed by a three-mark misfit signature (exact masses fine on the same grid, five worst rows hold half the squared error, worst row's fitted bin log probability off by at least 2), which all 5 probe draws above 1.0 carry. The grid claim fails beyond G: refitted on the equal-mass grid, T's 20 draws have none above 1.0 (maximum 0.82, median 0.39, against 1.94 and 0.46), and B's 10 draws on the equal-mass grid with the declared support have none above 1.0 (maximum 0.72, median 0.24, against 1.17 and 0.25); the plan keeps the grid (G stalls without it) and records T's cost. P1's learned-fit trade-off is stated. The 20,000 clause now has two rev 3 draws on each of G, T, C and S, all between 0.070 and 0.138 against its 0.5 threshold, labelled as bounding the rate only loosely (pass probability 0.62 per law) | 1.2, 5.1, 6 |
| 3 | support passed at the wrong call sites; mixed density left out | adopted; a real error in 3.2 and 3.4, which PR 1 already applies. The call sites are `_nuisance.py` 2347 (with the inner fit at 2090) and 2359, `sequential.py` 2165 and 2381, `joint_density.py:1474`; W9e covers the mixed dose | 3.2, 3.4, 4.1 |
| 4 | docs and notebook list incomplete; 1.5 routing claim wrong | adopted. `sequential-pricing.ipynb`, `validation-methods.md:841`, the `Support` docstring and `point-treatment-tmle.md:2505` join section 6; 1.5 and the estimands bullet say the classifier route takes atoms | 1.5, 6 |
| 5 | 20,000 clause pass probabilities are plug-in | adopted. The predictive values (parameter uncertainty included) are G 0.980, T 0.936, C 0.999, B 0.987, U 0.996, family 0.900 against 0.979 plug-in; the design test gates on the predictive value | 5.1 |
| 6 | W12 gates wall-clock time on another machine | adopted; a real error in 3.1 and 4.1, which PR 1 already applies. W12 counts knot computations per density instance and bounds the fit at 30 s | 3.1, 4.1 |
| 7 | what happens at the 200-pass cap | adopted; a gap in 3.1 and 4.1. The capped iterate is kept, segment masses stay exact, the capped rows are counted in the diagnostics; W3g checks that the readers agree at the cap (4e-13) | 3.1, 4.1 |
| nit 1 | 3.6's dominating-measure sentence | adopted: a step is a feature of the dose and changes no measure | 3.6 |
| nit 2 | fall per decade; pilot cost | adopted: 0.37 per decade (exponent 0.435); pilots 1.0 CPU-h | 2.6, 5.1 |
| C5 | Eric re-decided OQ1 (2026-11-14 04:08Z): the default becomes the classifier route, with a cluster warning | section 3.7 is the plan of record, carried by a new PR 5 after PR 1 and PR 4: a resolved default `ratio=None`, a public cluster warning with `min_rows = 3` (fires on C in 15 of 20 draws at 2,000 and 20 of 20 at 20,000, never on G or T, on S in 1 of 40), pinned `ratio="density"` in tests, gated classifier calibration (G, T, S) and DR (G, T at 8,000) cells with a gated warning cell on C, ten arms at R = 3,200 (232.8 and 663.6 CPU-h with controls, study total 1,060.5, 1,326 with margin), the regeneration route and cost delta, and docs | 1.3, 1.4, 1.5, 3.7, 5.1, 5.3, 6, 7, 8 |
| C6 | X70 part (c) is cleverly-tmle #646 (`hazard-mtp`, support rows `G61`) | `hazard-mtp` joins the regenerations at most 42.9 CPU-h (#646's declared run: 9,655 s wall on 16 cores), bringing the total to 518.6 CPU-h (648 with margin) at that step; C7 revises it. Fix-9 rebases onto #646. The hazard walk reads the ratio through its loss weight `omega` and needs no change (W7 gains a case). After PR 1 the `untruncated_density` `ic_gap` label is rerun: if it halves within the 0.30 and 0.10 bounds, the fit becomes gated with its calibration cells; otherwise it stays reported. Either way the `G61.density` limits note is updated | 3.4, 4.1, 5.3, 6, 7 |
| C7 | X77 declares `mtp-pricing-censored`; study learners read the stacked design by width and add steps by hand | PR 4 fixes the column order `[A, atoms, steps, H]` in the docstring and adds a `policy_steps = "omit"` learner opt-out, after `bin_design = "index"`. PR 4 sets it on `mtp_pricing_common.QuadraticLogistic` and `OracleRatio`, the refuter band's `QuadraticLogistic` and the `OracleLogOdds` learners, so nothing breaks or double-counts (W11c). Their cells, X77's among them, do not move under PR 4, and the refuter band leaves the regeneration list. `mtp-pricing-censored` gets a 5.3 row: a one-draw identity check, at most 10 CPU-h only on a mismatch; Fix-5's `QuadraticLogistic` cells leave the list too (1.8). Total 526.8 CPU-h (659 with margin) | 3.6, 4.1, 5.3, 7 |

## Rev 3: findings of review 2 and their disposition

Every finding of [plan-review-2.md](plan-review-2.md) is adopted; none is rejected. Two coordinator
messages are folded in: Eric's OQ1 decision (C3) and the pre-approval of shared-test and allow-list
edits (C4). Rev 2's disposition of the first review stands, and review 2 confirms it (its table
"Rev 1 findings"; rev 2 is commit `f2091fa`).

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (blocker) | the reading collapses where a row's density stops inside the grid | adopted. Segments are now per row: a bin with `p_b <= 1e-10` (100 times the hazard clip) or outside the row's declared support breaks that row's segment. A declared `Support(l(h), u(h))` enters the reading: bins outside it are dropped and the row rescaled, and the bin that straddles an edge is read over its supported part. A learned near-zero cliff without a declared support has no rule: a `kappa` cut was measured and never fired; the docs ask for the support. Laws B (the `mtp-boundaries` shape) and U (continuous upper end) join the plan, with witness W9, both mutation controls, gated `ic_gap` cells on both, and learned-hazard cells on both. Exact masses through the package's clip, rev 3 grid: on U at 2,000 the smallest `g^/g0` is 0.92 (rev 2's reading: `6.8e-10`) and the ratio error 0.0067 (rev 2: `2.0e5`, up to `2.2e7`); at 20,000 0.96 and 0.0014; on B 0.92 and 0.0032 at 2,000, 0.995 and 0.0013 at 20,000. The largest `r_n/r0` is 1.2 to 2.1, against up to `2.6e9`. With the oracle hazard the IC gap is 0.019 then 0.0069 on U and 0.018 then 0.0059 on B (Table 5) | 1.2-1.5, 2.1, 2.4, 2.6, 3.1-3.4, 4.1, 5.1, 6 |
| 2 | occupancy computed from the wrong sample when the edges come from elsewhere | adopted. `occupied=` travels with `edges=`; the two edge-passing callers compute it from the edge sample; W10 checks that an SDR `fit_rows` density and the out-of-fold density agree at the held-out rows on a grid with an isolated one-row bin | 2.4, 3.1, 3.4, 4.1 |
| 3 | the booster's worst draws on the refined grid have no reading or diagnosis | adopted. Diagnosed on the cached fits: rev 2's gap rule isolated the sample maximum in a one-row bin beyond a gap, and the booster underestimated that bin by `e^5` to `e^6.4`; the correction does not amplify it. The fix is a relative gap test in the grid (2.5). On the same 60 draws of G it cuts the draws above 1.0 from 5 to 2 and above 3.0 from 1 to 0 (maximum 7.7 to 1.19, both read by rev 3; rev 2's design had a maximum of 9.1). The draws left are booster misfit in sparse covariate-by-bin cells, which the equal-mass grid shows too (2 above 1.0, maximum 1.29), so they get a declared reading, not a design change. The declared tail reading for PR 2: at 2,000 at most 10% of draws above a ratio error of 1.0 and none above 3.0; at 20,000 at most 10% above 0.5. Rev 3 meets it on 60 draws of G (2 above 1.0, none above 3.0), on C and S, and on T at the limit (2 of 20 above 1.0; Table 2b) | 1.2, 2.5, 5.1, 6 |
| 4 | OQ1's numbers favour the density route | adopted. OQ1's columns now hold density routes chosen without the truth: boosting read by rev 3, and the default stacked density (measured at 2,000, one draw per law, 820 to 2,520 s per fit). The truth-selected column is labelled as such. The convergence claim is restated as measured with the oracle hazard and reported with learned hazards | 1.2, 8 |
| 5 | the classifier's capped-shift stall belongs in this row | adopted. Diagnosed on T: the default stack has no feature at the cap or below the smallest assigned dose, so it keeps a bias in both regions. Two policy-step indicators beside the dose remove it (T at 2,000: 0.081 to 0.046; IC gap 0.085 to 0.055; at 20,000: 0.088 to 0.030, 4 and 5 draws) at no cost on G, C and S. With the steps T falls by 0.66 per decade, slower than G's 0.35, so no G rate is claimed on capped shifts. PR 4 ships it with witness W11 and reported study cells | 1.2, 3.6, 4.1, 5.1, 5.3, 7 |
| 6 | W4b is vacuous at 2,000 | adopted. W4b runs at n = 20,000 only, where the rev 3 grid gives 6 to 7, 7 to 7 and 6 to 6 and the range-based mutation 5 to 2, 5 to 3, 4 to 2 | 4.1 |
| 7 | the reading's speed is not a PR 1 gate; the "one call" claim conflicts with the code | adopted. The knots are memoised on the instance and dropped from the pickled state; the branch code keeps its two calls. W12 gates the speed at n = 20,000: the knots of one density in at most 3 s and an oracle point fit in at most 8 s, and a memo-free fit fails. The probe with the memo: 2.0 to 4.9 s per fit on law G (median 3.3, three processes sharing the machine), against 57 s without it and 0.17 s shipped | 3.1, 3.2, 4.1, 7 |
| 8 | the "loose upper bound" is not an upper bound | adopted. It is called an illustration; the per-study re-timing under PR 1 is the budget | 5.3 |
| 9 | the dose-response quadrature loses its exactness on the polygon | adopted. The bin centres join the edges as quadrature breaks, so each piece is exponential-linear | 3.4, 4.2 |
| 10 | Díaz et al. numbering; one missing docs page | adopted. Every Fix-9 docs line cites Díaz et al. by "arXiv v4 (2006.01366v4)" and its locators, never the published numbering, because the JASA main text was not read. `natural-extension-verdicts.md` row (p) joins section 6 | 0, 6 |
| nit 1 | `flat_fraction` wording | adopted: "where the ratio carries no information from the density" | 1.3, 4.1 |
| nit 2 | small corrections | adopted. Rev 2's `icmax.jsonl` figure is replaced: the T 20,000 bound of 0.04 is recomputed on the rev 3 gaps (pass probability 0.982, `icgate4.jsonl`); rev 2's fall per decade is corrected to 0.43 (rev 3's own is 0.36, 2.6); 2.4 names the end rule exactly, which rev 3 then changes to the end bin's own secant (P1) | 2.4, 2.6, 5.1 |
| C3 | Eric decided OQ1 (2026-11-13 21:58, `progress.md`) | recorded in 8: the default stays `ratio="density"`, the docs say when the classifier is better, and Fix-9 diagnoses and fixes the capped-shift stall (PR 4). Section 8 says plainly that the corrected numbers, with the stall shown fixable, would have turned rev 2's recommendation into option A (switch where the classifier applies). Eric's decision stands and the plan implements it | 1.5, 8 |
| C4 | shared-test and allow-list edits are pre-approved | adopted. No step waits on a separate approval; the implementation review confirms each edit is needed and does not weaken a validation test | 3.5, 7 |
| P1 (planner) | the end bins' slope | found while diagnosing a learned fit. The second-secant end rule that rev 2's reference used lets a noisy end bin drain its mass into its segment. Rev 3 takes the end bin's own secant, so an end bin keeps its mass. Pooled logistic on G at 2,000, draw 0: 0.98 to 0.31. Exact masses and oracle-hazard gaps improve or stay level on every law (Tables 1, 4), and exactness for exponentials holds (W3b) | 2.4, 1.2, 4.1 |

## 0. Sources read

### 0.1 Literature (first-hand reading in `rows/Fix-9/sources.md`)

| source | read version and locator | what this plan uses it for |
| --- | --- | --- |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542):846-857, doi:10.1080/01621459.2021.1955691 | arXiv v4 (2006.01366v4) and the JASA supplement. Eq. (3) and the capped-shift display (Section 4, p. 14); EIF, Theorem 2 (p. 15); remainder, Lemma 1, eq. (5)-(6) (p. 16); Theorem 3 (Section 5.2, p. 22); Lemma 2 (pp. 22-23); classifier ratio, Section 5.4 (pp. 27-28). The JASA main text was not obtained, so the published numbering is unverified. Every Fix-9 docs line therefore cites "arXiv v4 (2006.01366v4)" with these locators, never the published numbering, which `natural-extension-verdicts.md` row (p) and `guide/science.md` warn differs (review 2, finding 10) | the capped-shift ratio and the product remainder (2.1); Theorem 3's rate and **bounded-ratio** hypothesis (`P{r < c} = P{r^ < c} = 1`), which covers laws T, B and U and capped shifts on a bounded dose; the classifier route's construction. The paper gives no rate for any ratio estimator and nothing on bins or tails |
| Haneuse & Rotnitzky (2013), *Stat Med* 32(30):5260-5277, doi:10.1002/sim.5907 | published layout, Sections 2-3; C3 (p. 5266), identity (7) (p. 5266), C4 (p. 5269) | identification (unchanged). C4 is a bounded-ratio condition, like Theorem 3. The self-normalised weights note in the docs (6) |
| Díaz Muñoz & van der Laan (2011), *Int J Biostat* 7(1), Art. 38, doi:10.2202/1557-4679.1356 | published version. Section 2 (estimator, eq. (3), p. 4; pooled hazard, p. 5); Section 2.2-2.3 (Denby-Mallows bin positions, cross-validated selection, pp. 5-6, eq. (6)); Section 4 (p. 13) | the pooled-hazard histogram the package ships; the remark that equal-mass bins oversmooth the tails; the cross-validated bin family weighed in 1.2. No consistency or rate result |
| Kooperberg & Stone (1991), *CSDA* 12(3):327-347, doi:10.1016/0167-9473(91)90115-I | published version. Section 2 (log-spline model, linear tails, pp. 329-330), Section 4 (transformation, pp. 331-333), Section 5 (knots, pp. 334-337) | prior art for a log density that is linear beyond the extreme knots, which the polygon's end half-bins do. No rate |
| Scott (1979), *Biometrika* 66(3):605-610, doi:10.1093/biomet/66.3.605 | published version. Eq. (4) (IMSE) and Eq. (5) (optimal width, p. 607) | the `n^(-1/3)` order of the core count, for a fixed-width histogram of a density with two bounded derivatives only. It is not a rate for a ratio or an unbounded dose |
| van Leer (1983), *Computational methods for ideal compressible flow*, NASA CR-172180 | public report, Sections 1.3 (eq. (2)), 2.1 (eq. (34)-(35)), 2.2 (eq. (39)) | read as a substitute for van Leer (1979) when rev 2 still had a limiter. It gives the clipping limiter `min(2 Delta-, delta, 2 Delta+)` and never mentions minmod. The shipped reading has no limiter, so it is not cited |

Not read (nothing below rests on them): van Leer (1977, 1979, 1980); the JASA main text of Díaz et
al. (2023); Stone (1990), *Ann Statist* 18:717-741; the Haneuse-Rotnitzky Supporting information;
Denby & Mallows (2009); Van Albada et al. (1982); Scott (1985) on frequency polygons. No source read
gives a consistency or rate result for a binned or a classifier ratio.

### 0.2 Code, studies and guides

| source | locator | what it gives |
| --- | --- | --- |
| Defect evidence | `git show ec9823b:rows/X70/design-review-c.md` finding 1 (X70 is archived; see `archive/INDEX.md`) | the untruncated density-route IC gap (0.17 to 0.71 at n = 2,000; 0.11 to 0.29 at 20,000) |
| X70 | `origin/claude/x70-part-c`: `tests/unit/test_hazard_mtp_study_design.py:462-522`, `tests/studies/hazard_mtp_law.py`, `tests/studies/hazard_mtp_pilot.py`, `tests/studies/canonical_hazard_mtp.py:26-78` (`GaussianDoseHazard` on `bin_edges(..., oracle_bins(n))`) | the halving rule (`IC_GAP_FALL` 0.5; bounds 0.30 and 0.10) and `test_the_untruncated_density_route_does_not` (513-518) |
| Binned density | `src/cleverly/learners/density.py` 1-53, 86-120, 122-218 (`hazard_design_bytes`, `_refuse_unaffordable`), 220-252 (`bin_edges`), 255-457 (`integrated` 398-410), 459-610 (`mass_between` 553-580), 614-700, 728-900 (`_grid` 737-758, preflight 821-888, `_lookup` 890-900), 940-1110, 1112-1160 | the shipped grid and histogram reading |
| Readers | `interventions/policy.py` 131, 1512-1660 (1633), 1712-1960, 2867-2890, 3004-3007, 4628-4641, 5100-5103, 5212-5220, 5682, 5721; `interventions/joint_density.py` 1-95 (76), 938, 1029, 1150-1208, 1360-1385, 1450-1500; `estimators/_nuisance.py` 2000-2101 (2085-2089), 2310-2370; `longitudinal/sequential.py` 1245, 2160-2230 (2185-2186); `estimators/targeting.py` 443-449; `estimators/dose_response.py` 41, 643-667, 763-766; `dose_response.py` 357-388; `validation/longitudinal.py` 1180, 1199; `estimators/serialize.py` 75-89 | every reader of the binned density; the review's grep confirms the list is complete |
| Support and clip | `learners/density.py` 86 (`_HAZARD_EPS = 1e-12`), 680 (hazards clipped to `[1e-12, 1 - 1e-12]`); `interventions/policy.py` 5767-5787 (`declared_support_bounds`); `interventions/policy.py` 511-560 (`Support(lower, upper)`, `bounds` 555) | why a row's bins outside its support carry about `1e-12`, not 0; where a declared support is read today (checks and refusals only, never the density fit) |
| Classifier route | `learners/density_ratio.py` 51-193 (`classifier_ratio`, `atoms=` 95-100, `_with_atoms` 179-193); `interventions/policy.py` 1703-1735 (`_Branch.held`, `_ShiftBranch.held`), 1789, 4303-4460 (`evaluate_by_classifier`, the `classifier_ratio` call 4430), 4470-4520 (`_evaluate_vector`) | the stack's design and where policy steps enter (3.6) |
| Covariate-dependent support studies | `tests/studies/mtp_boundaries_common.py` (law B, `OracleHazard`), `canonical_mtp_boundaries.py` 10-20, 269-297; `tests/studies/mtp_pricing_common.py` 583-600 (`SplineHazard`: hazard 0 below `l_t`, 1 at the bin reaching `u_t`) | laws B and U (1.2) and the regenerations they inform (5.3) |
| Configuration | `methods.py` 450-459, 509-532, 1117; `estimators/tmle.py` 823-827 (default learners), 1536; `longitudinal/estimator.py` 4401, 4506; `learners/library.py` 32-60 (53); `data/known_mechanism.py` 75, 87 | `density_bins`, `ratio`. The classifier route is refused beside a declared mechanism (87), and a known continuous density is refused (75) |
| Fixtures and tests | `tests/discrete_law_policy_point.py` 1-180, 264; `tests/discrete_law_shift.py` 84-87; `tests/discrete_law_shift_cde.py` 126-170; `tests/discrete_law_vector_density.py` 47-48; `tests/unit/test_density.py` 100, 196-209; the reviewer's `six.log` and `more.log` (54 tests failing under a reading-only patch) | 3.5, 4.2 |
| Studies | `tests/studies/canonical_policy_point_mtp.py` 406-489, `canonical_longitudinal_mtp.py` 364-380, `canonical_longitudinal_sdr.py` 658-668, `canonical_shift_policies.py` 131, 311-338, `canonical_stratified_incremental_msm.py` 199, 369-396, `oracle_density_bins.py` 1-15, `mtp_tuning` (`oracle_density`, 187-191); `rows/Fix-5/plan.md` rev 5, 6.5 (budget table) | entry points, `oracle_bins` users, budgets |
| Guides | `guide/science.md`, `guide/studies.md` (Sizing, Red cells, Design rules), `guide/linear-remainder-audit.md` rows 72, 75, `TRACKER.md` rows 1b, 49, 55 | process and rules |

## 1. Scope

### 1.1 Diagnosis (unchanged since rev 1; verified by both reviews)

Law G (`probes/rev2/laws.py`): `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(1/2)`, `c(W) = 1 + 0.5 W1 + 0.5 W2`,
`A | W ~ N(c(W), 1.5²)`, `Y = Q0(A, W) + N(0, 1)`, `Q0(a, w) = 0.5 a - 0.1 a² + w1 + 0.5 w2 + 0.3 a w1`,
policy `Shift(+1)`. `psi0 = 0.7621`, efficiency SD 2.1803 (Monte Carlo, 4,000,000 draws). The ratio
`r0 = g(a - 1 | w) / g(a | w)` and the EIF `D0 = r0 (Y - Q0) + Q0(A + 1, W) - psi0` are closed form.

On main, with an oracle hazard (each row's exact bin probabilities, so only the representation is
left) and the correct outcome regression, the IC gap `SD(IC - D0)/SD(D0)` has median 0.35 at
n = 2,000 (10 draws, 0.23 to 0.70) and 0.48 at 20,000 (5 draws, 0.42 to 0.61) (`probes/rev2/ictm.jsonl`,
shipped mode). The top equal-mass bin `[q(1 - 1/K), max]` is 2.3 wide at 2,000 and 3.0 at 20,000
against a shift of 1, so it widens with n. The histogram reads `r = 1` wherever `a` and `a - 1`
share it: the sample maximum read 1.0 against a true 2.9 to 8.2, and that bin carries 95 to 99% of
the squared ratio error. With exact bin masses the error `||r_n - r0||_n / SD(D0)` does not fall:
0.39, 0.43, 0.45, 0.46 at n = 2,000, 8,000, 20,000, 128,000 (Table 1). With a wrong outcome
regression (OLS on `[1, A, W1, W2]`) the remainder `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)`,
with exact masses, is -1.0, -2.1 and -5.8 SE at n = 2,000, 8,000 and 32,000 (means of 8, 8 and 4
draws, `probes/rev2/drproxy2_v4.jsonl`). The density route is therefore not doubly robust on an unbounded dose.
On law C the remainder is 14.7, 18.9 and 30.9 SE.

### 1.2 The design comparison

Six laws, each with closed-form `r0` and EIF (`laws.py`, `lawsb.py`):

| law | dose given `W` | policy | ratio | why it is here |
| --- | --- | --- | --- | --- |
| G | `N(c, 1.5²)` | `Shift(+1)` | unbounded | the defect; outside Díaz et al. Theorem 3 |
| T | G truncated to [-2, 4.5] | `Shift(1, cap=4.5)` | bounded | inside Theorem 3 and Haneuse-Rotnitzky C4 |
| C | `(1 - 0.0015) N(c, 1.5²) + 0.0015 N(20, 1.5²)` | `Shift(+1)` | unbounded | contamination: a few doses (about 3 at n = 2,000, 30 at 20,000) far beyond a gap |
| S | `c + 1.5 t_5` | `Shift(+1)` | bounded (ratio of t densities) | heavy tails with isolated extreme doses |
| B | `N(u - 1.6 + 0.4 W1, 1.2²)` truncated to `[0, u]`, `u = 6 + 2 W2`, `W1` a standard normal truncated to [-2.5, 2.5] | `a + 1` below `u - 1`, held on `[u - 1, u]` | bounded | `mtp-boundaries` law B (node 1): a support whose upper end depends on `W` and ends inside the pooled grid (review 2, finding 1) |
| U | as B with `u = 7 + 0.8 W1` and mean `u - 1.6 + 0.4 W2` | as B | bounded | the same with a continuously varying end, so every bin near the top straddles some row's `u` |

Laws B and U declare `Support(0, u(W))`. Their ratio is
`r0 = g(a - 1)/g(a) 1{a >= 1} + 1{a >= u - 1}` on `[0, u]`, the capped-shift form of 2.1 with a
row-specific cap. Truth and efficiency SD (Monte Carlo, 4,000,000 draws): G 0.7621, 2.1803;
T 0.8013, 2.1639; C 0.7108, 2.5763; S 0.6111, 2.5332 (`truth2.json`); B -0.4047, 2.9546;
U -0.2683, 2.5725 (`truthb.json`). The built study uses the quadrature truths instead (5.1; design review, finding 10): G 0.762500,
T 0.801801, C 0.710994, S 0.612500, B -0.407387 and U -0.270793, with S's efficiency SD 2.376.

The candidates, all on the same fitted bin masses:

- (a) **rev 3**: the grid of 2.5 read by the reading of 2.4.
- (a2) **rev 2**: rev 2's grid (no relative gap test) read by rev 2's reading (segments broken
  only by bins empty in the whole sample, second-secant end bins). Its numbers are the rev 2 rows
  below, unchanged.
- (b) the **log frequency polygon**: the plain interpolant through `(m_b, log(p_b/w_b))` with
  linear tails, renormalised (rev 1's `TI` reading).
- (c) the **shipped classifier route**: `ratio="classifier"` with the default stacked library.
- (d) the **shipped density route**: the equal-mass grid read as a histogram.

Rev 3 measures with exact masses passed through the package's hazard clip (`pkgmass.py`), so a
row's bins outside its support carry the `1e-12` the package gives them, not an exact zero. On
laws G, T, C and S the floor never fires, and rev 2's grid read by the rev 3 reading with rev 2's
end rule reproduces rev 2's Table 1 row (a2) in every cell (`rep7.jsonl`, column `v3`).

**Table 1. Exact bin masses (no learner, no targeting).** Median over draws of
`||r_n - r0||_n / SD(D0)`: 10 draws at 2,000 and 20,000, 3 at 128,000. The rev 2 rows are rev 2's
(`probes/rev2/rep4_*.jsonl`, `probes/rev2/rep5_*.jsonl`); the rev 3 rows are on the same draws with clipped
masses (`rep9b.jsonl`, which holds both end rules on the rev 3 grid).

| candidate | G 2k | G 20k | G 128k | T 2k | T 20k | C 2k | C 20k | C 128k | S 2k | S 20k | S 128k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (d) shipped: equal-mass grid, histogram | 0.391 | 0.450 | 0.464 | 0.075 | 0.036 | 2.868 | 2.589 | 2.318 | 0.432 | 0.656 | 0.720 |
| reading only (equal-mass grid, rev 2 reading) | 0.082 | 0.064 | 0.054 | 0.014 | 0.0028 | 0.092 | 0.085 | 0.080 | 0.015 | 0.012 | 0.011 |
| grid only (rev 2 grid, histogram) | 0.225 | 0.092 | 0.048 | 0.036 | 0.014 | 0.204 | 0.076 | 0.043 | 0.098 | 0.026 | 0.010 |
| rev 1 (range cap, uncorrected minmod) | 0.066 | 0.025 | 0.015 | 0.012 | 0.002 | 0.184 | 0.737 | 0.430 | 0.030 | 0.009 | 0.003 |
| rev 2 draft (mass-preserving, minmod) | 0.062 | 0.0205 | 0.0101 | 0.012 | 0.0019 | 0.052 | 0.018 | 0.0090 | 0.019 | 0.0064 | 0.0020 |
| (b) log frequency polygon, rev 2 grid | 0.060 | 0.026 | 0.015 | 0.013 | 0.0019 | 0.062 | 0.019 | 0.0079 | 0.019 | 0.0050 | 0.0014 |
| uncorrected segmented polygon | 0.065 | 0.026 | 0.016 | 0.013 | 0.0019 | 0.054 | 0.025 | 0.014 | 0.019 | 0.0059 | 0.0019 |
| (a2) rev 2 | 0.044 | 0.0196 | 0.0100 | 0.012 | 0.0019 | 0.038 | 0.0156 | 0.0084 | 0.016 | 0.0058 | 0.0019 |
| (a2) with width factor 2 | 0.045 | 0.018 | 0.0102 | 0.012 | 0.0019 | 0.041 | 0.019 | 0.0089 | 0.012 | 0.0054 | 0.0023 |
| (a2) with floor 40 | 0.082 | 0.023 | 0.0117 | 0.014 | 0.0019 | 0.068 | 0.023 | 0.0098 | 0.019 | 0.0064 | 0.0020 |
| Díaz-van der Laan histogram, best of 56 (oracle selector) | 0.058 | 0.037 | | 0.019 | 0.005 | 0.035 | 0.021 | | 0.027 | 0.015 | |
| rev 3 grid, rev 2's second-secant end bins | 0.0444 | 0.0179 | 0.0072 | 0.0124 | 0.0019 | 0.0372 | 0.0180 | 0.0086 | 0.0115 | 0.0039 | 0.0012 |
| **(a) rev 3** | **0.0382** | **0.0159** | **0.0061** | **0.0125** | **0.0019** | **0.0301** | **0.0152** | **0.0076** | **0.0114** | **0.0036** | **0.0010** |

The Díaz-van der Laan row picks, per draw and *using the truth*, the best of 7 bin counts (5, 9,
13, K/2, K, 2K, 4K) times 8 positions (`c` from 0, equal width, to infinity, equal mass). It
therefore bounds what any cross-validated selection over that library can reach. It picked the
largest count, 4K, in every draw, and still falls only by a factor of 1.6 per decade on G, against
2.8 for (a) (`probes/rev2/dm_*.jsonl`). With exact masses more bins always help, so the selector runs to the
edge of the library. A histogram also keeps the defect inside each bin, whatever the bin positions.

**Table 2. Learned hazards on rev 2's design.** Rev 2's table stands as rev 2 measured it (median
over draws, maximum in brackets; `probes/rev2/lrn.jsonl`, `probes/rev2/dread*.jsonl`); the rev 3 design is
Table 2a. The learners:

- boosting: the default library's `HistGradientBoostingClassifier` settings, cross-fitted;
- pooled logistic: bin indicators with a common `W` slope, which is what a user passing
  `LogisticRegression` gets; fitted in sample;
- per-bin-slope logistic: fitted in sample.

The logistic learners are misspecified for all four laws. Cells in italics, in the logistic rows
at 20,000, were read by the plain polygon (b), because those fits ran before (a2) was added to the
probe and were not cached.

| learner | law | n | (d) shipped | reading only | grid only | rev 2 draft | uncorrected seg. polygon | **(a2) rev 2** | (a2) width 2 | (a2) floor 40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| boosting (10) | G | 2k | 0.71 [1.7] | 0.35 [0.74] | 0.59 [15] | 0.55 [7.1] | 0.31 [4.3] | **0.39 [3.8]** | | |
| boosting (10) | T | 2k | 0.43 [0.66] | 0.34 [0.52] | 0.40 [0.63] | 0.39 [0.52] | 0.35 [0.57] | **0.36 [0.57]** | | |
| boosting (10) | C | 2k | 5.25 [9.1] | 0.31 [0.98] | 0.41 [0.67] | 0.32 [0.36] | 0.24 [0.27] | **0.28 [0.33]** | | |
| boosting (10) | S | 2k | 0.76 [1.4] | 0.20 [0.28] | 0.28 [0.33] | 0.24 [0.34] | 0.18 [0.21] | **0.19 [0.22]** | 0.19 [0.94] | |
| pooled logistic (10) | G | 2k | 0.47 [1.0] | 0.15 [0.17] | 0.32 [0.50] | 0.20 [0.33] | 0.17 [0.22] | **0.18 [0.26]** | 0.15 [0.20] | 0.14 [0.18] |
| pooled logistic (10) | T | 2k | 0.17 [0.39] | 0.13 [0.27] | 0.18 [0.85] | 0.17 [0.60] | 0.16 [0.43] | **0.17 [0.45]** | 0.16 [0.31] | 0.13 [0.27] |
| pooled logistic (10) | C | 2k | 3.36 [5.2] | 0.16 [0.23] | 0.23 [0.44] | 0.15 [0.21] | 0.13 [0.16] | **0.14 [0.19]** | 0.12 [0.14] | 0.12 [0.16] |
| pooled logistic (10) | S | 2k | 0.56 [1.1] | 0.10 [0.16] | 0.18 [0.22] | 0.14 [0.21] | 0.11 [0.14] | **0.11 [0.14]** | 0.10 [0.13] | 0.10 [0.16] |
| per-bin logistic (10) | G | 2k | 0.37 [1.1] | 0.14 [1.0] | 0.30 [0.77] | 0.28 [0.66] | 0.19 [0.59] | **0.20 [0.63]** | 0.18 [0.29] | 0.14 [0.56] |
| per-bin logistic (10) | T | 2k | 0.17 [0.20] | 0.13 [0.15] | 0.17 [0.28] | 0.18 [0.30] | 0.15 [0.21] | **0.15 [0.25]** | 0.13 [0.16] | 0.13 [0.15] |
| per-bin logistic (10) | C | 2k | 2.87 [3.3] | 0.18 [0.92] | 0.27 [0.51] | 0.23 [0.50] | 0.17 [0.21] | **0.18 [0.24]** | 0.15 [0.20] | 0.13 [0.27] |
| per-bin logistic (10) | S | 2k | 0.46 [0.92] | 0.11 [0.14] | 0.21 [0.24] | 0.20 [0.22] | 0.14 [0.16] | **0.14 [0.16]** | 0.12 [0.99] | 0.11 [0.13] |
| boosting (2) | G | 20k | 0.63 [0.63] | *0.14 [0.15]* | 0.20 [0.25] | 0.17 [0.19] | 0.14 [0.16] | **0.14 [0.17]** | | |
| boosting (2) | T | 20k | 0.13 [0.15] | 0.096 [0.10] | 0.11 [0.11] | 0.11 [0.11] | 0.092 [0.10] | **0.093 [0.10]** | | |
| boosting (2) | C | 20k | 2.53 [2.65] | 0.14 [0.15] | 0.13 [0.13] | 0.12 [0.13] | 0.11 [0.12] | **0.11 [0.12]** | | |
| boosting (2) | S | 20k | 1.11 [1.56] | 0.058 [0.06] | 0.090 [0.10] | 0.086 [0.09] | 0.073 [0.08] | **0.073 [0.08]** | | |
| pooled logistic (10) | G | 20k | 0.75 [0.98] | *0.15 [0.18]* | 0.31 [0.51] | 0.27 [0.36] | | *0.22 [0.35]* | *0.21 [0.25]* | *0.27 [0.34]* |
| pooled logistic (10) | T | 20k | 0.19 [0.20] | *0.16 [0.19]* | 0.25 [0.37] | 0.25 [0.37] | | *0.23 [0.36]* | *0.22 [0.26]* | *0.23 [0.36]* |
| pooled logistic (10) | C | 20k | 3.27 [3.7] | *0.15 [0.16]* | 0.28 [0.60] | 0.20 [0.59] | | *0.16 [0.22]* | *0.14 [0.19]* | *0.18 [0.21]* |
| pooled logistic (10) | S | 20k | 0.69 [1.9] | *0.08 [0.09]* | 0.15 [0.19] | 0.15 [0.23] | | *0.13 [0.15]* | *0.10 [0.11]* | *0.12 [0.14]* |
| per-bin logistic (10) | G | 20k | 0.58 [0.68] | *0.13 [0.16]* | 0.28 [0.47] | 0.22 [0.27] | | *0.19 [0.26]* | *0.16 [0.19]* | *0.20 [0.29]* |
| per-bin logistic (10) | T | 20k | 0.10 [0.11] | *0.09 [0.10]* | 0.16 [0.34] | 0.16 [0.33] | | *0.15 [0.32]* | *0.09 [0.10]* | *0.15 [0.32]* |
| per-bin logistic (10) | C | 20k | 2.72 [3.0] | *0.15 [0.15]* | 0.23 [0.42] | 0.17 [0.41] | | *0.12 [0.18]* | *0.11 [0.13]* | *0.13 [0.18]* |
| per-bin logistic (10) | S | 20k | 0.68 [1.7] | *0.07 [0.08]* | 0.13 [0.18] | 0.13 [0.23] | | 0.12 [0.18] | 0.08 [0.10] | *0.12 [0.13]* |

**Table 2a. Learned hazards on the rev 3 design.** Median ratio error over draws, maximum in
brackets, at 2,000. Each fit is cached and read three ways (`reread3.py` on the cached fits of
`lrn.py`, `sl2k.jsonl`): the histogram on the same grid, rev 3's reading with rev 2's
second-secant end bins, and **(a) rev 3**. The default stacked density has one draw per law, so its
cells are indicative only.

| learner (draws) | law | rev 2 (a2), Table 2 | rev 3 grid, histogram | rev 3 grid, second-secant end bins | **(a) rev 3** |
| --- | --- | --- | --- | --- | --- |
| boosting (60) | G | 0.39 [3.8] (10 draws) | 0.69 [2.7] | 0.41 [1.19] | **0.40 [1.19]** |
| boosting (20) | T | 0.36 [0.57] (10 draws) | 0.49 [5.4] | 0.44 [1.84] | **0.46 [1.94]** |
| boosting (20) | C | 0.28 [0.33] (10 draws) | 0.44 [2.1] | 0.27 [0.86] | **0.27 [0.82]** |
| boosting (30) | S | 0.19 [0.22] (10 draws) | 0.31 [0.71] | 0.19 [0.34] | **0.19 [0.28]** |
| pooled logistic (10) | G | 0.18 [0.26] | 0.33 [1.0] | 0.18 [0.98] | **0.18 [0.31]** |
| pooled logistic (10) | T | 0.17 [0.45] | 0.18 [0.85] | 0.17 [0.45] | **0.17 [0.55]** |
| pooled logistic (10) | C | 0.14 [0.19] | 0.23 [0.62] | 0.13 [0.27] | **0.14 [0.22]** |
| pooled logistic (10) | S | 0.11 [0.14] | 0.23 [0.61] | 0.11 [0.13] | **0.11 [0.13]** |
| per-bin logistic (10) | G | 0.20 [0.63] | 0.28 [0.82] | 0.20 [0.64] | **0.20 [0.63]** |
| per-bin logistic (10) | T | 0.15 [0.25] | 0.17 [0.28] | 0.15 [0.25] | **0.15 [0.26]** |
| per-bin logistic (10) | C | 0.18 [0.24] | 0.26 [0.68] | 0.19 [0.39] | **0.17 [0.19]** |
| per-bin logistic (10) | S | 0.14 [0.16] | 0.26 [0.61] | 0.13 [0.17] | **0.14 [0.16]** |
| default stacked density (1) | G | not measured | 0.73 | 0.60 | **0.25** |
| default stacked density (1) | T | not measured | 0.21 | 0.21 | **0.21** |
| default stacked density (1) | C | not measured | 0.25 | 0.12 | **0.12** |
| default stacked density (1) | S | not measured | 0.20 | 0.14 | **0.14** |

The rev 3 design matches rev 2's medians with every learner and cuts the worst draws: on the same
60 boosting draws of G, from 9.1 (rev 2's design, Table 2b) to 1.19, and the pooled logistic's bad
draw from 0.98 (second-secant end bins) to 0.31.
The draws beyond rev 2's first 10 add bad draws of their own on T (two above 1.0 in draws 10 to 19),
which rev 2's reading on the same fits shares (0.44 [1.84]). The equal-mass grid read by rev 3
does not: refitted on it, the same 20 T draws read 0.39 [0.82] (1.2, review 3 finding 2). With learned hazards the learner's error
dominates: every cell is 5 to 40 times the exact-mass error of Table 1. The stacked density took 822
to 2,521 s per fit (`sl2k.jsonl`); its G draw reads 0.25, against 0.60 with second-secant end bins.

**Table 2b. The booster's tail on law G at 2,000** (60 draws, the same draws on every grid;
`hgb2k.jsonl`, `reread3.py`, `hgbdiag.py`). Share of draws whose ratio error exceeds 0.5, 1.0 and
3.0, and the median and maximum.

| grid, reading | share > 0.5 | share > 1.0 | share > 3.0 | median | maximum |
| --- | --- | --- | --- | --- | --- |
| equal-mass grid, histogram (shipped) | 58/59 | 21/59 | 1/59 | 0.89 | 3.2 |
| equal-mass grid, rev 3 reading | 15/60 | 2/60 | 0 | 0.40 | 1.29 |
| rev 2 grid, rev 2 reading | 23/59 | 5/59 | 3/59 | 0.41 | 9.1 |
| rev 2 grid, rev 3 reading | 19/59 | 5/59 | 1/59 | 0.38 | 7.7 |
| rev 3 grid, histogram | 51/60 | 9/60 | 0 | 0.69 | 2.7 |
| rev 3 grid, second-secant end bins | 24/60 | 2/60 | 0 | 0.41 | 1.19 |
| **rev 3 grid, rev 3 reading** | **16/60** | **2/60** | **0** | **0.40** | **1.19** |

The other laws on the rev 3 design (Table 2a): T 10/20, 2/20 and 0; C 2/20, 0 and 0; S 0/30.

**The booster's bad draws, diagnosed** (review 2, finding 3; `hgbdiag.py` on the cached fits).

- *Cause on rev 2's grid: an isolated maximum in a thin bin.* In draws 0 and 29, rev 2's gap rule
  put the sample maximum (`a = 7.11` in draw 0) alone in a one-row bin beyond an empty gap bin. The
  booster pools the long-table records of the one-row outer bins with their high-hazard neighbours
  (its leaves need 20 records), so it underestimates that bin's probability by a factor of `e^5` to
  `e^6.4`. The reading then gives `r_n` of 374 to 623 at that row against a true 8 to 11. That one
  row carries most of the draw's squared error.
- *The correction does not cause it.* On those draws the uncorrected polygon reads 4.29 and 9.48
  against 3.79 and 6.30 corrected, and the histogram on the same fit is worse still (57.7).
- *Fix: the relative gap test (2.5).* It stops isolating ordinary order-statistic spacing, so the
  maximum shares a bin of at least 20 rows. Draw 0 falls from 3.79 to 0.47 on the rev 3 grid.
- *The residual tail is booster misfit in sparse covariate-by-bin cells.* The worst rev 3 draw on
  G (draw 22, 1.19) sits in a 27-row bin where the booster's fitted log probability of the row's own
  bin is 6.1 below the exact one. On T the two draws above 1.0 are the same kind: five rows near the
  cap carry 88 to 97% of the squared error, with `r_n` of 70 to 188 against a true 3.8 to 4.6. On B,
  draw 0 (1.17) is the same again: five rows carry 98%, and the worst row's bin is fitted 5.7 below
  its exact log probability (`hgbdiag2.jsonl`).
- *Whether a grid change helps depends on the law* (review 3, finding 2, which found the claim shown
  on G only). On G the equal-mass grid read by rev 3 has the same tail as the rev 3 grid (2/60 above
  1.0, maximum 1.29 against 1.19). On T it does not: refitted on the equal-mass grid, the same 20
  draws have none above 1.0, 5 above 0.5, maximum 0.82 and median 0.39, against 2, 10, 1.94 and 0.46
  on the rev 3 grid (`hgbT2k.jsonl`, `hgbdiag2.jsonl`). B, read with its declared support, leans the
  same way: on the equal-mass grid its 10 draws have none above 1.0 (maximum 0.72, median 0.24),
  against one (1.17, median 0.25) on the rev 3 grid (`lrnbB_equal.jsonl`, `hgbdiag2_B.jsonl`). T's top bins on the rev 3 grid hold 20 to 37
  rows against 77, and the booster misfits the thinner bins at the cap more often. The equal-mass
  grid is not an option on an unbounded dose, where exact masses read through it stall (G 0.082,
  0.064 and 0.054 at 2,000, 20,000 and 128,000; Choice below). So the plan keeps the grid, records
  T's and B's cost in the docs, and declares the T and B cells "at risk" with an objective signature for this
  misfit (5.1).
- *The signature.* Every draw above 1.0 in the probe (G 11 and 22, T 10 and 15, B 0) has three
  marks. The same reading of the exact bin probabilities on the same grid reads at most 0.15 (0.0035
  to 0.072). The five worst rows carry at least half the squared error (0.88 to 0.98). And at the
  worst row the fitted log probability of the bin of `A` is at least 2 below the exact one, or that
  of the bin of `A - delta` at least 2 above it (-2.6 to -7.9). Of the 13 diagnosed draws on the rev 3 grid between 0.5 and 1.0 (G and T),
  12 carry it; the other, T draw 8, has a worst-row log error of -1.3 (`hgbdiag2.py`).

At 20,000 rev 2 had one bad early draw (draw 1: 0.34 with the draft reading, 0.59 with the plain
polygon (b); the rev 2 reading (a2) read 0.34). On G the rev 3 design reads 0.116 and 0.138
on draws 0 and 1 (median 0.127; rev 2's design 0.14 [0.17] on two draws, row (a2) of Table 2), a
fall of 0.32 from the 2,000 median of 0.40, at 858 and 862 s per fit (`hgb20k.jsonl`;
`reread3_20k.jsonl` adds the second-secant end rule, 0.113 and 0.144). Both draws are under the
20,000 tail reading's 0.5. Two draws are indicative only; the study's 10 per law firm this up.

**Table 3. The classifier route** (default stacked library, `ratio="classifier"`, cross-fitted):
`||r_n - r0|| / SD(D0)` and the TMLE IC gap. Medians over 10 draws at 2,000 and 2 at 20,000 (4 on T),
with ranges. Beside it are density routes chosen **without** the truth: boosting read by rev 3
(Table 2a) and the default stacked density read by rev 3 (one draw). Rev 2's column "best density
route" picked the best of three learners per law using the truth; it is kept, labelled so, for the
record only (review 2, finding 4).

| law | n | classifier ratio error | classifier IC gap | boosting, rev 3 | stacked density, rev 3 (1 draw) | best of three, chosen with the truth (rev 2, for the record) | s per fit (classifier) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G | 2,000 | 0.026 (0.014-0.041) | 0.041 (0.029-0.069) | 0.40 | 0.25 | 0.18 (pooled logistic) | 68 |
| T | 2,000 | 0.081 (0.069-0.103) | 0.084 (0.078-0.107) | 0.46 | 0.21 | 0.15 (per-bin logistic) | 68 |
| C | 2,000 | 0.73 (0.46-1.95) | 0.57 (0.22-1.27) | 0.27 | 0.12 | 0.14 (pooled logistic) | 66 |
| S | 2,000 | 0.12 (0.10-0.17) | 0.12 (0.10-0.22) | 0.19 | 0.14 | 0.11 (pooled logistic) | 69 |
| G | 20,000 | 0.009 (0.008-0.010) | 0.012 (0.010-0.014) | 0.127 (2 draws) | not run | 0.14 (boosting, rev 2) | 610 |
| T | 20,000 | 0.088 (0.085-0.094) | 0.092 (0.082-0.097) | 0.093 (rev 2, 2 draws) | not run | | 591-646 |
| C | 20,000 | 0.16 (0.14-0.18) | 0.16 (0.15-0.16) | 0.11 (rev 2, 2 draws) | not run | | 614 |
| S | 20,000 | 0.059 (0.058-0.060) | 0.061 (0.060-0.062) | 0.073 (rev 2, 2 draws) | not run | | 609 |

**Table 3b. The classifier's capped-shift stall, diagnosed** (review 2, finding 5; `clf.py`). Law T
at 2,000, 10 draws per variant (same draws), and at 20,000. "Steps" are the two policy-derived
indicators of 3.6 beside the dose: `1{a > u - delta}` (the cap holds) and `1{a < min(A) + delta}`
(below the smallest assigned dose). The region columns split the squared ratio error: "top" is
`a > u - delta`, where `r0` jumps by 1, and "bottom" is `a < l + delta`, where `r0 = 0`.

| variant (T, 10 draws at 2,000) | ratio error | IC gap | top: share of squared error | top: bias | bottom: bias | 20,000: ratio error |
| --- | --- | --- | --- | --- | --- | --- |
| default stack | 0.081 | 0.085 | 0.41 | -0.32 | +0.17 | 0.088 (0.085-0.094, 4 draws) |
| default stack + cap indicator only | 0.074 | 0.076 | 0.42 | +0.06 | +0.17 | |
| default stack + `1{a > u - delta}`, `1{a < l + delta}` | 0.046 | 0.055 | 0.81 | +0.005 | +0.0003 | |
| **default stack + the shipped steps** (`1{a > u - delta}`, `1{a < min(A) + delta}`) | **0.046** | **0.055** | 0.81 | +0.008 | +0.0002 | **0.030** (0.028-0.036, 5 draws) |
| tree members only | 0.25 | 0.25 | 0.42 | +0.35 | +0.03 | |
| tree members + steps | 0.26 | 0.27 | 0.47 | +0.47 | +0.004 | |
| `LogisticRegression` | 0.080 | 0.084 | 0.47 | -0.40 | +0.21 | |
| `LogisticRegression` + steps | 0.045 | 0.054 | 0.87 | -0.013 | 0.0 | |

The top region's share rises with the steps because the total error falls and what is left sits
there.

The stall is a design gap, as review 2 suspected. With the default stack the top region carries 30
to 58% of the squared error with a negative bias (about -0.32: the smooth log-odds cannot jump by 1
at `u - delta`), and the bottom region has a bias of +0.17 where the true ratio is 0. The steps
remove both biases. The cap indicator alone helps little (0.074), because the bottom bias stays;
a tree-only stack is far worse (0.25). The fix costs nothing on the uncapped laws: with the steps
G reads 0.0252 against 0.026, C 0.71 against 0.73, S 0.12 against 0.12 (10 draws each). PR 4
ships it (3.6).

At 20,000 the default stack stays stalled: 0.088 over 4 draws (rev 2's two in `probes/rev2/lrn.jsonl`,
two new ones in `clf_T20k.jsonl`), slightly above its 0.081 at 2,000. With the steps T reads 0.030 over 5 draws
(IC gap 0.032), a fall of 0.66 from 2,000. That is slower than the classifier's 0.35 on G. What is
left sits in the top region, which carries 73 to 96% of the squared error with a positive bias of
0.004 to 0.10. So the steps remove the stall, but the plan does not claim the classifier's G rate
on a capped shift. These rest on 4 and 5 draws, and the study's 10 per cell firm them up (5.1).

**Table 3c. The steps derived from the lowered map, on the shapes rev 3 missed** (review 3,
finding 1; `clf4.py`). Each step column is an indicator of one piece of the branch's lowered map
(3.6). Laws: T as in Table 3b with its support `[-2, 4.5]` declared; Gcap, law G with
`Shift(1, cap=3.30)` at the dose's 0.9 quantile, so `r0` rises by 1 at 2.30 and falls to 1 at the
cap; Bp2,
law B with `mtp-boundaries`' p2 (a shift below the per-row knee `u(h) - 1`, identity above), its
support declared; Gneg, law G with `Shift(-1)`. Median ratio error at 2,000, IC gap in brackets:
default stack over 10 draws (`clf4.jsonl`, `clf4b.jsonl`, `clf4c.jsonl`), and `LogisticRegression`
over seeds 0-4 (W11a).

| law | default stack | default stack + steps | ratio | logistic | logistic + steps | ratio |
| --- | --- | --- | --- | --- | --- | --- |
| T | 0.081 [0.085] | 0.046 [0.055] (Table 3b, the same columns) | 0.57 | 0.080 [0.087] | 0.043 [0.051] | 0.53 |
| Gcap | 0.150 [0.156] | **0.067** [0.071] | 0.45 | 0.316 [0.317] | 0.080 [0.076] | 0.25 |
| Bp2 | 0.071 [0.076] | **0.047** [0.051] | 0.66 | 0.079 [0.085] | 0.039 [0.043] | 0.49 |
| Gneg | 0.042 [0.054] | 0.038 [0.055] | 0.90 | 0.026 [0.044] | 0.026 [0.044] | 1.00 |

With the steps, both learners recover the cap inside the support and the per-row knee. Without
them, the stack misplaces the drop at the cap on Gcap and the jump at the knee on Bp2, where the
"held" region carries 69% of the squared error. On Gneg the steps change nothing,
because on an unbounded dose with no cap the only column is the empirical top bound. Each column
kind fails its mutation with the logistic learner: dropping the image indicators multiplies Gcap's
median by 3.4 (T 1.5), dropping the identity indicators multiplies T's, Gcap's and Bp2's by 1.8 to
2.0, and dropping the support bound from the image indicators multiplies T's by 1.5. Dropping the
support bound changes nothing on Gcap and Bp2, and dropping the image indicators nothing on Bp2:
there the image's lower end, `l(h) + 1 = 1`, sits below almost every dose, and its upper end is the
row's own `u(h)`.
On Bp2 the logistic learner's bias in the bottom region is larger with the steps than without
(medians 0.36 and 0.043 over seeds 0-4, `clf5.jsonl`). That region holds a median 0.7% of the
squared error with the steps (at most 1.6%) and at most 0.01% without them, so it does not offset the
halving of the total (0.079 to 0.039). It is not a regression (review 3.3, nit).

**Table 4. TMLE level with an oracle hazard** (exact bin probabilities fitted through the package,
correct outcome regression, no cross-fitting). The IC gap `SD(IC - D0)/SD(D0)`: median over 40 draws
at 2,000 and 20 at 20,000, with the fall (the ratio of the two medians). Shipped: 10 and 5 draws.
Sources: `probes/rev2/ictm.jsonl`, `ictm40.jsonl`, `ictm_poly.jsonl` (rev 2), `ictm_r3.jsonl` and
`ictm_r3n.jsonl` (rev 3).

| design | G 2k | G 20k | G fall | T 2k | T 20k | T fall | C 2k | C 20k | C fall | S 2k | S 20k | S fall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (d) shipped (equal-mass grid, histogram) | 0.349 | 0.483 | 1.39 | 0.077 | 0.035 | 0.45 | 2.61 | 2.66 | 1.02 | 0.483 | 1.03 | 2.14 |
| rev 2 draft (mass-preserving, minmod) | 0.063 | 0.021 | 0.34 | 0.027 | 0.0087 | 0.33 | 0.053 | 0.019 | 0.35 | 0.020 | 0.0069 | 0.36 |
| uncorrected segmented polygon, rev 2 grid | 0.066 | 0.030 | 0.46 | 0.027 | 0.0088 | 0.32 | 0.056 | 0.025 | 0.46 | 0.021 | 0.0068 | 0.32 |
| (a2) rev 2 | 0.051 | 0.0195 | 0.38 | 0.027 | 0.0088 | 0.33 | 0.041 | 0.0159 | 0.39 | 0.017 | 0.0065 | 0.38 |
| rev 3 grid, second-secant end bins | 0.0509 | 0.0188 | 0.37 | 0.0269 | 0.0088 | 0.33 | 0.0409 | 0.0186 | 0.45 | 0.0152 | 0.0056 | 0.37 |
| **(a) rev 3** | **0.0471** | **0.0165** | **0.35** | **0.0270** | **0.0088** | **0.33** | **0.0359** | **0.0161** | **0.45** | **0.0147** | **0.0053** | **0.36** |

**Table 5. Covariate-dependent support: laws U and B** (review 2, finding 1). (i) Exact masses
through the package's clip, on the rev 3 grid (`bnd_r4.jsonl`; 5 seeds at 2,000, 3 at 20,000 and at
`oracle_bins` `K` = 320): median ratio error [maximum], then the smallest `g^/g0` over the rows' own
doses. (ii) TMLE with an oracle hazard and the declared support in the fit (`ictmb.jsonl`,
`ictmb_n.jsonl`): median IC gap over 40 draws at 2,000 and 20 at 20,000 [maximum]. "Floor only" is
the rev 3 reading with the declared support ignored; "rev 2 reading" has no row-wise break.

| (i) exact masses | U 2k | U 20k | U `K` = 320 | B 2k | B 20k | B `K` = 320 |
| --- | --- | --- | --- | --- | --- | --- |
| histogram | 0.14 [0.42]; 0.048 | 0.13 [1.4]; 0.0032 | 0.17 [0.33]; 0.053 | 0.064 [0.29]; 0.075 | 0.0074 [0.014]; 0.47 | 0.016 [0.35]; 0.059 |
| rev 2 reading | 2.0e5 [2.2e7]; 6.8e-10 | 1.5e7 [1.8e7]; 2.7e-10 | 37 [54]; 3.8e-4 | 14 [1.1e6]; 1.3e-8 | 8.3e3 [3.4e7]; 2.6e-10 | 0.17 [0.20]; 0.058 |
| rev 3, floor only | 0.15 [0.36]; 0.039 | 0.10 [0.22]; 0.022 | 0.065 [0.079]; 0.20 | 0.040 [0.15]; 0.17 | 0.011 [1.3]; 0.014 | 0.014 [0.024]; 0.47 |
| **rev 3, declared support** | **0.0067 [0.012]; 0.92** | **0.0014 [0.0014]; 0.96** | **0.0053 [0.0056]; 0.98** | **0.0032 [0.011]; 0.92** | **0.0013 [0.0016]; 0.995** | **0.0026 [0.0033]; 0.96** |

| (ii) oracle-hazard IC gap | U 2k | U 20k | U fall | B 2k | B 20k | B fall |
| --- | --- | --- | --- | --- | --- | --- |
| (d) shipped | 0.33 [0.69] | 0.36 [0.73] | 1.09 | 0.096 [0.28] | 0.046 [0.30] | 0.48 |
| rev 2 reading (10 draws at 2,000) | 1.2e4 [6.5e5] | | | 17 [6.1e4] | | |
| rev 3, floor only | 0.096 [0.25] | 0.081 [0.20] | 0.84 | 0.045 [0.24] | 0.023 [0.26] | 0.50 |
| **rev 3, declared support** | **0.0186 [0.048]** | **0.0069 [0.012]** | **0.37** | **0.0183 [0.037]** | **0.0059 [0.014]** | **0.32** |

With the declared support the largest `r_n/r0` over rows is 1.2 to 2.1, against `3e2` to `2.6e9`
for the rev 2 reading and up to 48 for floor only. The blow-up review 2 found is gone, and the gap
falls at the rate of Table 4. Without the support the reading does not converge on U (0.096 to
0.081), because every top bin straddles some row's `u` and is read as if the row's density filled
it.

(iii) Learned hazards on U and B at 2,000 (10 draws each, `lrnb.jsonl`): median ratio error
[maximum]. The learner is not told the support; "declared support" applies it in the reading only,
as PR 1 does when the data declare one.

| learner, law | (d) shipped | rev 3 grid, histogram | rev 3, support ignored | **rev 3, declared support** |
| --- | --- | --- | --- | --- |
| boosting, U | 0.95 [3.4] | 0.75 [1.05] | 0.44 [1.15] | **0.36 [0.61]** |
| boosting, B | 0.38 [0.89] | 0.29 [0.64] | 0.27 [1.18] | **0.25 [1.17]** |
| pooled logistic, U | 0.41 [0.61] | 0.29 [0.52] | 0.24 [0.26] | **0.19 [0.40]** |
| pooled logistic, B | 0.26 [0.54] | 0.23 [0.35] | 0.22 [0.32] | **0.18 [0.21]** |

With learned hazards the learner's error dominates, as on the other laws (Table 2a), and the
declared support helps by 7 to 21% on the median. No learned bin falls to the clip, so the rev 2 reading
on the same fits is within 0.04 of the support-ignored column (0.41, 0.26, 0.23 and 0.22). Every
cell improves on the shipped route.

**Choice.** On merits the density route ships (a). Five findings drive this.

- **The reading must interpolate.** With learned bins, every polygon beats the mass-preserving
  reading on every law and learner (Table 2: boosting on G at 2,000, 0.31 to 0.39 against 0.55 for
  the rev 2 draft). A mass-preserving reading reproduces each bin's noisy level; the polygon's log
  density between two centres averages two levels' errors (2.4).
- **The polygon must be corrected and segmented.** Without the correction its oracle-hazard gap
  falls only by a factor of 0.46 per decade on G and C, close to X70's 0.5 rule (Table 4). Without
  segments the plain polygon interpolates across gaps (pooled logistic on G at 2,000: worst draw 3.2
  against 0.26). The correction costs 1 to 25% with noisy learned bins (Table 2); the plan accepts
  that, because the gated property is convergence and the correction keeps it.
- **Segments must be per row, and a declared support must enter the reading** (review 2, finding
  1). Rev 2's whole-sample segments collapse where a row's support ends inside the grid (Table 5:
  `g^/g0` down to `3e-10`, ratio error up to `2e7`). Per-row segments and the declared-support
  reading bring laws U and B to the accuracy of the other laws.
- **End bins take their own secant** (2.4). It is better with exact masses on G and C (Table 1:
  G 0.038 against 0.044 at 2,000), better or level with the oracle hazard (Table 4). On learned fits
  its medians are within 0.03 of the second-secant rule's, either way (Tables 2a and 5), but its
  tails are mixed (review 3, finding 2). With boosting it cuts G's draws above 0.5 from 24 to 16 of
  60 (2 above 1.0 under both), is level on C and S, and on T raises the draws above 0.5 from 8 to 10
  and above 1.0 from 1 to 2 of 20 (maximum 1.84 to 1.94; `hgb2k.jsonl`, `reread3.jsonl`). With the
  pooled logistic it removes G's bad draw (0.98 to 0.31) but raises the maximum over T, C and S from
  0.446 to 0.553 (`endrule1.jsonl`). The exact-mass and oracle-hazard gains, which are what the
  gated cells measure, justify it; the learned-fit tails are reported. It costs a slower fixed point (median 34 to 52
  passes against 16 to 18 with exact masses, at most 107 on learned fits; `passes.py`), which the
  speed gate W12 absorbs.
- **The grid is needed for convergence, and the relative gap test for learned fits.** With exact
  masses the reading without the grid stalls (G 0.082, 0.064, 0.054 at 2,000, 20,000, 128,000). The
  relative gap test removes the booster's catastrophic draws (Table 2b: maximum 9.1 to 1.19 on G)
  and is level or better with exact masses except on C at 20,000 and above (2.5). With misspecified
  logistic hazards the refined grid can raise the error at 20,000 (Table 2), and those learners are
  inconsistent whatever the grid, so the docs point their users to a flexible hazard learner.

Width factor 2 and floor 40 trade exact-mass accuracy for learned-hazard variance (Table 1 rows
(a2) width 2 and floor 40; Table 2). The plan keeps width 1 and floor 20 (OQ3).

Finding 1 of review 1 (one extreme dose) is re-measured on the rev 3 design: law G with row 0 moved
25 above its centre, exact masses, the error taken over the other rows (`outlier5.jsonl`, 3 seeds).
The extreme dose leaves (a) unchanged: 0.047, 0.053, 0.062 against 0.045, 0.058, 0.065 clean at
2,000, and 0.0068, 0.0185, 0.0172 against 0.0111, 0.0194, 0.0173 at 20,000. Rev 1 rose to 0.44 to
0.53 and 0.25 to 0.26, and the shipped route to 3.9 to 4.9.

### 1.3 What ships

One representation for every binned conditional density in the package (PR 1), one change to
the classifier route (PR 4), and the default flip to that route (PR 5, item 8):

1. **Grid** (2.5). `bin_edges(values, n_bins)` returns the equal-mass core of `n_bins` bins. Every
   core bin wider than the interior mean core width is split, empty runs longer than both `2h`
   and the local spacing of 20 observations become gap bins, and split pieces are merged so each
   non-gap bin holds at least `min(TAIL_ROWS, rows in its stretch)` observations. Core edges are
   never removed. Edges stay whole-sample and fold-independent. Explicit `edges=` are used as given.
2. **Occupancy travels with the edges** (review 2, finding 2). Every `ConditionalDensity` carries
   `occupied`, the `(B,)` mask of bins that hold an observation of the sample the edges were read
   from. Wherever a caller reads edges from one sample and fits on another
   (`sequential.py:2176-2186`, `_nuisance.py:2083-2089`), it passes that sample's `occupied=`
   beside `edges=`. User-supplied `edges=` take the fit rows' occupancy.
3. **Declared support.** A `ConditionalDensity` fitted where the data declare
   `Support(lower(h), upper(h))` carries each row's bounds and reads its density over them (2.4).
   The hazard fit is unchanged.
4. **Reading** (2.4). `density_at` and every other reader evaluate the corrected log polygon of
   each row's bin probabilities, with segments broken per row by empty bins, by bins below the
   floor `1e-10`, and by bins outside the row's declared support. Segment masses are kept, so the
   total mass, the fitted hazards, the pooled likelihood and `integrated()` are unchanged. Bin
   masses inside a multi-bin segment move by the interpolation; a segment's end bins keep theirs.
   The knots are memoised on the instance and not pickled.
5. **Interval masses** in closed form (`ConditionalDensity.mass_between`), used by
   `MixedDensity.mass_between` and the vector collapse paths.
6. **Diagnostic.** `crossing_fraction`, `warn_if_unresolved` and `_CROSSING_WARNING` are replaced by
   `flat_fraction(shifted, observed)`. It is the share of moved rows whose observed and moved dose
   fall in one flat bin (an empty bin, a floored bin or a one-bin segment), where the ratio carries
   no information from the density (review 2, nit 1: for a shift it is exactly 1 there, for
   `Scale(c)` it is `1/c`). A fit warns when it exceeds one half, as the old warning did.
7. **Classifier policy steps** (3.6, PR 4). The classifier route's stack gains, beside the dose, one
   indicator per piece of each branch's lowered map: the image of each smooth piece's part of the
   support, and each identity piece. They are evaluated per row and, for a tuned cap, per fold.
   They sit at a documented position, `[A, atoms, steps, H]`, and a learner that sets
   `policy_steps = "omit"` gets none.
8. **Default route** (3.7, PR 5). `ratio=None` is the default and resolves per fit: the classifier
   route where it applies, the density route where it is refused or does not apply. The resolved
   route is recorded on the result. A fit on the classifier route warns when
   `isolated_dose_clusters` finds a cluster of at least 3 doses beyond a gap bin.

### 1.4 Refused, and with which text

Nothing new is refused. An explicit `ratio="classifier"` keeps its refusals; under the default
those compositions resolve to the density route instead (3.7). `bin_edges` keeps its `DataError` for too few distinct values
(density.py:239-244), naming the requested core count. Rule B of `_refuse_undeclared_atoms`
(policy.py:2884) stays on the core count `K` (policy.py:3007, 5103). A declared support already
refuses an observed dose outside it before any learner (`Support` docstring, policy.py:511-520), so
the reading never meets a row whose own dose lies outside its bounds.

### 1.5 Out of scope

- Hazard-learner consistency. The pooled logistic and the per-bin-slope logistic are misspecified
  for these laws, and their rows are reported (5.1). The docs say the density route needs a
  hazard learner flexible enough for the dose. They also say that with a parametric hazard learner
  the tail refinement can raise the error (Table 2).
- A rule for learned near-zero cliffs without a declared support (2.4). The docs ask users to
  declare a covariate-dependent support, and Table 5 measures what happens when they do not.
- Nothing about the default `ratio` is out of scope: Eric switched it to the classifier route on
  2026-11-14 (8, OQ1), and 3.7 plans the flip (PR 5). The classifier route covers point fits with a
  `ModifiedTreatmentPolicy` and longitudinal fits with a continuous or vector node
  (`methods.py:454-458`), and it takes declared atoms (`classifier_ratio(atoms=)`,
  `density_ratio.py:95-100`; `evaluate_by_classifier` passes `atoms=data.dose_atoms`). The density
  route stays the only route for the dose-response readers, the continuous MSM, and fits beside a
  declared mechanism (`estimators/tmle.py:2261-2262`).
- The classifier's policy steps on vector treatments (3.6): their design already carries
  per-component indicators, and no probe measured a stall there.
- The core count `default_density_bins`, which is unchanged.
- Self-normalised weights (Haneuse-Rotnitzky's `mu_Q`): a docs note only.

## 2. Theory

### 2.1 Estimand, EIF, remainder

`O = (W, A, Y)`, `A` continuous with density `g(a | w)`, `Q(a, w) = E[Y | A = a, W = w]`, policy
`d(a, w)`, `psi(P) = E_P[Q(d(A, W), W)]`, `g^d` the density of `d(A, W)` given `W` (needs
`g^d << g`), `r = g^d / g`. Uncapped shift: `r = g(a - delta)/g(a)`. `Shift(delta, cap=u)` on
`[l, u]`: `r = g(a - delta)/g(a) 1{a - delta >= l, a <= u} + 1{a > u - delta}`. This matches Díaz et
al.'s capped-shift display after Eq. (3) (arXiv v4 p. 14). The `l` indicator is this plan's, true
because `g` vanishes below `l` (`sources.md` 1(a)).

EIF `D = r (Y - Q) + Q(d(A, W), W) - psi` (Díaz et al. Theorem 2). For any `P^`,
`psi(P^) - psi0 + P0 D(P^) = E0[(r^ - r0)(Q0 - Q^)]` by the change of variables
`E0 f(d(A, W), W) = E0[r0 f(A, W)]`. This is Díaz et al. Lemma 1, eq. (5), at `tau = 1` up to sign
(`sources.md` 1(c)). Cauchy-Schwarz bounds it by `||r^ - r0|| ||Q^ - Q0||`.

**Which theorem covers which law.** Díaz et al. Theorem 3 gives asymptotic linearity and efficiency
under the product rate `||r^ - r|| ||m~ - m|| = o_P(n^(-1/2))`, cross-fitting, and a **bounded
ratio** (`P{r < c} = P{r^ < c} = 1`). Haneuse-Rotnitzky's C4 is also a bounded-ratio condition. Law
T and every capped shift on a bounded dose satisfy it, so Theorem 3 applies there. Laws G and C have
unbounded `r0` and are outside both. For them this plan keeps the linearisation (Lemma 1 needs no
bound, and Cauchy-Schwarz needs only finite norms) and argues the remaining conditions itself:
`E0 r0² < inf` for a finite bound, and the rate argument of 2.6. That argument is the plan's own
and is labelled so in the docs. Law S has a bounded ratio but an unbounded dose, so as far as the
ratio is concerned it is inside Theorem 3. Laws B and U have a bounded dose (`u` is 6 or 8 on B, and `W1` is truncated, so `u` lies in
[5, 9] on U) and a bounded ratio: a Gaussian density truncated to `[0, u]` is bounded
above and away from zero there, so `g(a - 1)/g(a)` is bounded on `[1, u]`, and the held piece adds 1.
Theorem 3 therefore covers them, given an estimate `r^` that is bounded too. The declared-support
reading keeps `r^` bounded on these laws in the probe (largest `r_n/r0` 1.2 to 2.1, Table 5); rev 2's
reading did not (up to `2.6e9`).

**The rate the ratio estimator needs.** With a correctly specified outcome regression, any
consistent `r^` satisfies the product condition. The binding requirement is then that the IC
converges, `||D(P^) - D(P0)|| -> 0`, which the IC gap measures. With `Q^` at `n^(-1/4)`, `r^` needs
`o(n^(-1/4))` (Theorem 3's sufficient pair). Double robustness through the density alone needs
`E0[(r^ - r0)(Q0 - Q_inf)] = o(n^(-1/2))`. Lemma 2 of Díaz et al. gives consistency only, no rate.

### 2.2 Linear-remainder verdict

Not the linear form. No regression is fitted on an estimated index or a generated regressor: the
hazard learner regresses bin-stop indicators on `(W, bin)`, the outcome regression `Y` on `(A, W)`,
and the policy is a declared function. The grid and the occupancy mask depend on the marginal of
`A` only. The remainder is the product above (`guide/linear-remainder-audit.md` rows 72 and 75).
Interval status stays `influence_curve`.

The product is second order only while both factors shrink. With a fixed wrong outcome regression
`Q̄`, the remainder `E0[(r^ - r0)(Q0 - Q̄)]` is linear in the ratio error (review 3.1, finding 1).
In SE units it is `sqrt(n) E0[(r^ - r0)(Q0 - Q̄)] / sigma`, which vanishes only if the learned
ratio's error in this functional is `o(n^-1/2)`. No nonparametric classifier or hazard learner gives
that. So with a learned ratio and a wrong `Q`, the TMLE stays consistent, but its Wald interval
need not be calibrated: a learned ratio claims double-robust *consistency*, not double-robust
interval calibration. The density route's gated DR cells (5.1) use the oracle density, whose
remainder is exactly zero; that is a different claim from a learned ratio's, at any n. Review 3.1's
probe (`probes/review31/drclf.py`; wrong `Q`, classifier route with the steps, cross-fitted)
measures it. On T, the remainder grows with n in SE units: with the logistic learner it is -0.27,
-0.42 and -0.74 SE at 2,000, 8,000 and 32,000, and with the default stack -0.39 and -0.42 SE at
2,000 and 8,000. On G, where the logistic classifier is correctly specified, it stays near zero.

### 2.3 Why the shipped representation fails on an unbounded dose

The cause is equal-mass bins read as a histogram. On a Gaussian conditional law the top bin runs
from about `z_K = sqrt(2 log K)` to `z_n = sqrt(2 log n)` standard units, so its width grows like
`(1 - 1/sqrt(3)) sigma sqrt(2 log n)`. Inside it the histogram reads `r^ = 1` where `a` and
`a - delta` share the bin, while `r0 >= exp(delta z_K/sigma - delta²/(2 sigma²))`. Measured: the
error does not fall over 2,000 to 128,000 (Table 1). This is the failure Díaz-van der Laan relay from
Denby and Mallows: equal-area bins oversmooth the tails (Section 2.2, pp. 5-6). On law C the
shipped top bin reaches from the main tail to the far component, and the error is 2.3 to 2.9
efficiency SDs. On S the isolated extreme doses do the same (0.43 to 0.72).

### 2.4 The reading

For row `i`, take bin probabilities `p_b`, the grid's edges, and `occupied`, the bins that hold an
observation of the sample the edges came from. If the fit declares a support `[l_i, u_i]`, each
bin's *effective interval* is its intersection with `[l_i, u_i]`; otherwise it is the whole bin.
Write `w_b` for the effective width, `m_b` for the effective centre, and `l_b = log(p_b / w_b)`.

1. **Support projection.** With a declared support, mass a learner puts on bins wholly outside
   `[l_i, u_i]` is set to zero and the row is rescaled to total mass 1. An oracle or a
   declared-support learner puts no mass there, so nothing changes for them.
2. **Active bins.** A bin is *active* for the row when it is occupied, its effective interval has
   positive length, and `p_b > 1e-10` (`_ACTIVE_FLOOR`). The package clips every hazard to
   `[1e-12, 1 - 1e-12]` (`density.py:86, 680`), so a bin outside a row's support, or past the bin
   where the row's hazard reaches the upper clip, carries at most `1e-12` of the row's mass. The
   floor sits a factor of 100 above that. A bin the floor removes holds less than `1e-10` of the
   row's mass, so moving it changes the row's total by less than `B 1e-10` (review 2, finding 1).
3. **Segments.** A *segment* is a maximal run of adjacent bins active for the row. Segments are
   per row: an empty bin breaks every row, and a floored or out-of-support bin breaks that row.
   An inactive bin reads `p_b / w_b` on its effective interval (zero for a floored bin within
   rounding), and so does a one-bin segment.
4. **Knots.** In a segment of two or more bins, knot `b` sits at `m_b` with value
   `c_b = l_b - phi(s_b w_b)`. Here `phi(x) = log(sinh(x/2)/(x/2))` is the log-average of
   `exp(s (a - m_b))` over the bin, so `c_b` estimates `log g(m_b)` rather than the log of the bin
   average (finding 2 of review 1). For an interior bin the slope `s_b` is the central secant
   `(t_{b-1} + t_b)/2` of the knot values, with `t_b = (c_{b+1} - c_b)/(m_{b+1} - m_b)`. For a
   segment's first bin it is `t_b`, the secant to its neighbour, and for its last bin `t_{b-1}`:
   each end bin's slope is the secant the interpolation actually uses across that bin (`end =
   "nearest"` in `rread.py`). The knots are the fixed point of this map, iterated from `s = 0`
   until no knot of the row moves by more than `1e-12` in log units, at most 200 passes (PR 1's
   reviewed implementation; rev 3.2 said `1e-10`).
5. **Interpolation.** `log g^` is linear between adjacent knots of a segment. In the segment's two
   end half-bins it continues the end secant `t` between the end knot and its neighbour: a linear
   log tail, which is the form Kooperberg and Stone give their log density beyond the extreme knots
   (Section 2). An end bin is therefore read by one exponential over its whole width, with slope
   `t` through `c_b`, and at the fixed point its integral is `exp(c_b + phi(t w_b)) w_b = p_b`:
   **an end bin keeps its own mass** before the segment rescale.
6. **Segment masses.** Each segment of two or more bins is rescaled so that its integral equals the
   sum of its `p_b`. The integral is closed form, a sum of `int exp(linear)` over the pieces. The
   reading is zero outside the edges and outside a declared support.

Every step is a function of the row's own `p_b`, its declared bounds, the grid and `occupied`, so
the reading is the same in every reader (`density_at`, `_lookup`, `mass_between`, the collapse
paths), provided `occupied` comes from the same sample as the edges (3.1, review 2 finding 2).

**Why rev 2 collapsed on a covariate-dependent support** (review 2, finding 1). Rev 2 broke segments
only at bins empty in the whole sample. A row whose support ends inside the grid has bins with
`p_b` at the clip, about `1e-12`, beside bins of ordinary mass. The central secant across that drop
is huge, `phi(s w)` is then about `|s w|/2`, the neighbouring knot is pulled down by tens to hundreds
of log units, and the segment rescale moves the row's mass elsewhere. On law U (1.2, Table 5) with
exact masses the rev 2 reading reads `g^/g0` as low as `3e-10` and its ratio error is `2e2` to
`2e7` efficiency SDs. The row-wise floor removes that collapse. The declared support removes the
second failure, a bin that straddles `u_i` and so holds a sliver of the row's mass: without the
support, its level is far below the density on the supported part, and the polygon dips across the
neighbouring half-bin. Read over its supported part, the sliver bin's level is the density there.

**Why the end bins changed (the planner's own finding).** Rev 2's text said the end bins take "the
nearest inner secant", but its reference took the second secant (review 2, nit 2), and rev 3's draft
followed the reference. The second secant is not the slope the interpolation uses in the end bin.
When a learned fit's last two or three levels are noisy, the correction `phi(s w)` then pulls the
end knot down by an amount the end bin's own levels do not support, and the end bin's mass drains
into the rest of its segment. With the pooled logistic on law G at
2,000, draw 0, the top segment ends in a 20-row bin 2.4 wide beside a 22-row bin 0.47 wide whose
fitted mass is 65% too high; the second-secant reading's ratio error was 0.98, and the nearest-secant
reading's is 0.31 (`endrule.py`). The nearest secant is also better with exact masses
(Table 1) and with the oracle hazard (Table 4), and it keeps exactness for exponentials (W3b). Every
rev 3 number below uses it unless a row says otherwise.

**What a learned near-zero bin does without a declared support.** A learner that is not told the
support gives the bins past `u_i` a small mass, not a clipped zero, and the straddling bin keeps
its sliver. Neither step 2 nor step 1 applies, and the reading can dip near `u_i` as it does with
exact masses and no support (Table 5, floor only: on U a ratio error of 0.07 to 0.36 at 2,000 and
0.06 to 0.22 at 20,000). A rule that cuts a segment where adjacent levels differ by more than `kappa = log 1000`
was measured and changed nothing (`bnd_r3.jsonl` and `bnd_r4.jsonl`, the `kappa7` column, identical to floor only in
every draw), because the sliver drops are smaller than that. A smaller `kappa` would cut ordinary
Gaussian tails, whose adjacent levels differ by up to about `log TAIL_ROWS = 3` at the outer edge
of the grid. The plan therefore ships no cliff rule. The docs tell a user whose dose support depends
on covariates to declare it with `Support(lower, upper)`, and the learned-hazard cells of Table 5
report what happens when they do not.

**Properties, each tested in 4.1.**

- *Segment masses are preserved.* So are the total mass, `integrated()` and a mixed density's
  continuous mass, after the support projection. The mass of an individual bin inside a multi-bin
  segment is not preserved; it moves by the interpolation (W3a).
- *Exact for exponential pieces on any widths.* For `g ∝ exp(s a)` on a segment, `c_b = log g(m_b)`
  at the fixed point, the interpolant is exactly linear, and the rescale factor is 1 (W3b:
  2e-15 relative on the review's unequal widths in 24 passes; without the knot correction it errs by 0.22, `t_w3b2.py`).
  It holds on the effective intervals too, so a straddling bin read over its supported part is
  exact for an exponential that stops at `u_i` (W9c).
- *Flanked bins are exact.* A support bin flanked by inactive bins reads `p_b / w_b` exactly, which
  keeps the discrete exact-law fixtures exact once their support bins are flanked (3.5).
- *No new extremum inside a segment.* Between two knots `log g^` lies between their values. Only
  the end half-bins extrapolate, and by at most half a bin's secant.
- *The fixed point exists and is unique.* `phi` is even and smooth, with `|phi'| < 1/2`. A
  change of `s` moves `t_b` by at most `(w_b + w_{b+1}) max|phi'| / (m_{b+1} - m_b)`, which is
  `2 max|phi'|` times the change, because `m_{b+1} - m_b = (w_b + w_{b+1})/2` on effective
  intervals that touch. The central average and the end rules are 1-Lipschitz in the sup norm. The
  map is therefore a contraction with factor `2 max_b |phi'(s_b w_b)| < 1` on any bounded set of
  levels, and the levels are bounded because active bins have `p_b > 1e-10`. The factor approaches
  1 only when `|s_b w_b|` is large. Measured: W3b converges in 24 passes and the steep case (`|s w|` up to 21) in
  117; learned fits on G and stacked fits need a median of 28 to 38 passes per block of rows, at
  most 107, and exact masses on G, C and S 31 to 52 (`passes.py`). The end rule of step 4 roughly
  doubles the passes against the second secant, because an end knot now feeds back on itself.
  On raw Dirichlet probabilities over widths differing 50-fold it needed 779 passes, past the cap
  of 200; the capped iterate still kept every segment's mass to 9e-16 (`w3gl.py`). This argument is
  the plan's own; no source read covers it.
- *Local accuracy.* On a segment where `log g` is `C²` and the effective widths are at most `h`,
  the knot error is `O(h² sup |(log g)''|)` (the correction removes the first-order term), and so is
  the interpolation error between knots. With a declared support this holds up to the support's
  edge. Without one, a bin that straddles a covariate-dependent edge is outside the condition, and
  the docs say so.

**Why the plan stops preserving bin masses.** Rev 1 and the rev 2 draft preserved each bin's mass.
That bought three things, and segments keep all three. Discrete fixtures stay exact (one-bin
segments). Interval masses stay closed form, because the polygon is piecewise exponential.
`integrated()` and a mixed density's total mass stay exact, because segment masses are kept. What
preservation costs is accuracy with learned bins, which the shipped package always has. A
mass-preserving reading must reproduce each bin's estimated level, error included. The polygon's
value at fraction `t` between two centres is `(1 - t) c_b + t c_{b+1}`. With independent level
errors of equal variance, its error variance is `((1 - t)² + t²)` times one level's: half at the
midpoint. Table 2 measures the gain on every law and learner, and Table 1 shows no loss with exact
masses.

**What changes for the hazard model.** Nothing in the fit. The Super Learner still selects bin
masses by the pooled negative log-likelihood, and the targeted fit fluctuates `Q`, not `g`. The
density in the ratio is the reading of those masses, not their histogram. Inside a multi-bin
segment its bin masses differ from the fitted ones by the interpolation, `O(h²)` with exact masses.
A declared support does not enter the hazard fit; it enters only the reading, through steps 1 to 3.

### 2.5 The grid

Inputs: dose values `a` (the rows the grid is read from), core count `K`, `TAIL_ROWS = 20`, width
factor 1, gap factor 2, relative gap factor 1, and 3 for a thin outer stretch (rev 3.5).

1. Core: the current equal-mass edges `e_0 < ... < e_K` (quantiles, duplicates dropped, outer edges
   padded by 1e-9 of the span; `K` here is the count that survives).
2. Width cap: `h = (e_{K-1} - e_1) / (K - 2)`, the mean width of the `K - 2` interior core bins. One
   extreme dose moves only `e_0` or `e_K`, so it cannot coarsen the grid.
3. Split: a core bin wider than `h` is cut into `ceil(w/h)` equal pieces.
4. Gap bins: inside a split core bin, a maximal run of pieces that holds no observation becomes one
   empty bin when it is longer than `2h` **and** longer than the span of the `TAIL_ROWS`
   observations next to it on its inner side (the side nearer the sample median). The second test
   is new in rev 3. An empty run shorter than the local spacing of 20 observations is ordinary
   order-statistic spacing in a thinning tail, not a gap, and cutting there leaves a bin of one to
   four rows beyond it. Rev 3.5: when fewer than `TAIL_ROWS` observations lie beyond the run on its
   outer side (to the end of the sample), the run must be longer than 3 times that span. Such a run
   would otherwise close an end stretch thinner than the floor.
5. Floor: each remaining maximal stretch of pieces inside the core bin holds some number `m` of
   observations. It is merged from its outer end (farther from the sample median) inward, closing a
   bin once it holds at least `min(TAIL_ROWS, m)` observations. A short remainder at the inner end
   joins the last closed bin.

Reference implementation: `probes/rev3/grids4.py:gap_edges` with its defaults (`floor = 20`,
`width_factor = 1`, `gap_factor = 2`, `rel_factor = 1`, `rel_rows = "floor"`). Rev 3.5's factor is
`probes/rev35/m2patch.py:_refine`, the shipped `_refine` (`density.py:357-415` at `b053ebca`) with
only the factor changed.

**Why the relative test (review 2, finding 3).** Rev 2's grid cut a gap wherever an empty run
exceeded `2h`. In a Gaussian tail the spacing of the last few order statistics exceeds `2h` with
high probability, so rev 2 isolated the sample maximum, or the last two or three doses, in a bin of
one to four rows beyond an empty bin. Over 20 draws of the default grid, rev 2 made 25 such thin
bins on G at 20,000, 78 on C and 133 on S. Rev 3 makes 1, 0 and 15 (`t_g4.py`; at 2,000: 5, 43 and
48 against 1, 16 and 7). The ones left are doses that really are isolated, such as S's extreme t5
draws. A thin outer bin is what the booster failed on (1.2, Table 2b): it pools the one-row bin's
long-table records with high-hazard neighbours and underestimates that bin's probability by a factor
of `e^5` to `e^6.4`. With exact masses and the rev 3 reading, the relative test is level or better on G, T and S at
every size: G 0.0444, 0.0258, 0.0179, 0.0162 and 0.0072 at 2,000, 8,000, 20,000, 32,000 and 128,000,
against 0.0444, 0.0304, 0.0196, 0.0206 and 0.0100 without it, and S 0.0115 against 0.0158 at 2,000
(`rep7.jsonl`, `rep7b.jsonl`, both with rev 2's end rule so that only the grid differs). On C it
costs at 20,000 (0.019 against 0.015, six draws) and in one draw of three at 128,000, where two
extreme main-tail doses merge into one flat two-row bin: 0.069 against 0.014 (`diag128.py`).

The relative test does not touch the contamination gap. On C the far component sits about 20 units
beyond the main tail, far longer than any local spacing, and every draw keeps its gap bin.

**The thin-stretch factor (rev 3.5; design review, finding 2).** Factor 1 still isolates a sample
maximum whose top spacing happens to exceed the span of the 20 rows below it. In an exponential tail
the top spacings are independent exponentials with rates 1, 2, 3 and so on, so the top spacing
exceeds `f` times the span of the next twenty with probability `prod_{k=2}^{21} k/(k+f)`: 9.1% at
`f = 1`, 1.2% at `f = 2` and 0.20% at `f = 3`, per tail. The floor `min(TAIL_ROWS, m)` then closes a
bin of one row. That bin is the outer bin, which is open: its probability also holds the mass beyond
the sample maximum, about one row's worth (expected `1/(n+1)`), so reading it inside the bin inflates
the density by about `1/m` in a bin of `m` rows, 5% at 20 rows and 100% or more at one row.

On the review's draw 11 (law G at 20,000; maximum 7.901, next 6.887; gap bin [6.892, 7.775], end bin
[7.775, 7.901]) the reading puts `g(a)` at the maximum at 3.81 times its truth, and `g(a - 1)`, in the
flat gap bin, at 0.405 times. So `r_n` = 1.55 against `r0` = 14.57, and that row carries 99% of the
squared gap of 0.1206 (`m2diag.py`). With exact masses, isolated maxima at 20,000 read `r_n/r0` of
0.20 to 0.37 with the open outer bin and 0.63 to 1.17 with it closed, while the other draws read 0.67
and 0.72 (`opentail.py`), so the open tail drives the error. The end rule plays no part: neither dose
lies in a multi-bin segment. The defect is the relative test's factor on a thin outer stretch,
acting through the floor and the open outer bin.

The fix raises the factor to 3 only for a run with fewer than `TAIL_ROWS` observations beyond it.
Every other run keeps factor 1. A factor 3 for every run was rejected: on C at 20,000 the far
component often holds more than 20 rows, its gap-to-span ratio has a 1% quantile of 2.49 and a
minimum of 1.46, and a global factor 3 drops the far gap in 5 of 300 draws (`gapratio.py`). Oracle
hazard, correct Q, the `b053ebca` grid against the candidate on the same draws (`m2run.py`):

| law, n, draws | largest gap | median gap | end bins under 20 rows | smallest `r_n/r0` at the maximum |
| --- | --- | --- | --- | --- |
| G, 20,000, 135 (the review's seed form) | 0.1206 to 0.0660 | 0.0188 to 0.0187 | 13 to 0 | 0.106 to 0.329 |
| G, 20,000, 300 fresh | 0.0987 to 0.0826 | 0.0172 to 0.0172 | 26 to 1 | 0.062 to 0.378 |
| G, 2,000, 300 | 0.197 to 0.197 | 0.0478 to 0.0478 | 14 to 0 | 0.209 to 0.265 |
| C, 2,000, 520 | 0.226 to 0.226 | 0.0363 to 0.0364 | the far component is always thin | |
| C, 20,000, 60 | 0.0329 to 0.0329 | 0.0145 to 0.0149 | 2 to 0 | 0.121 to 0.121 |
| S, 2,000, 200 | 0.0712 to 0.0340 | 0.0169 to 0.0167 | 72 to 7 | 0.190 to 0.886 |
| S, 20,000, 30 | 0.0088 to 0.0088 | 0.0049 to 0.0047 | 12 to 0 | 0.088 to 0.995 |
| T, B and U, 20,000, 60 each | unchanged; no thin stretch | | 0 | |

Over the review's 135 draws the one exceedance of 0.10 goes (draw 11 reads 0.0612, with a 26-row
end bin), and no draw of the 435 at 20,000 on G exceeds 0.083. The cost is on C at 2,000, where the
rule merges a main-tail maximum into the bin below the far gap in 24 of 520 draws. The median gap,
which the 2,000 bound reads, does not move, but the 95th percentile rises from 0.083 to 0.091 and
the draws above 0.10 from 15 to 18; no clause reads that tail. The cluster warning inherits the rule
(`clus35.py`): on C at 20,000 it fires in 299 of 300 draws (300 before; a 17-row cluster at a ratio
below 3 is lost), on G it falls from 2 of 1,000 at 2,000 and 2 of 300 at 20,000 to none, on T it
stays at none, and on C at 2,000 it falls from 567 to 555 of 1,000.

The isolations left are doses beyond 3 times the local span, such as S's extreme t5 draws (7 of 200
at 2,000). They are still read flat in an open outer bin, and the 20,000 tail pilot of 5.1 measures
what they cost. An open-tail reading of the outer bin, extrapolating the log-density slope past the
maximum, was considered and not adopted: a one-bin segment has no slope of its own, and the grid
fix removes the isolations that occur by chance. The reconstruction witnesses (58 tests) and the
study design test (30 passed, 5 pilot tests skipped) pass with the candidate
(`out_pytest_thin3.txt`); W4f is the new witness.

Consequences, stated exactly. Core edges are never removed, so `B >= K`, and a core bin that is not
split keeps its `n/K` rows whatever `n/K` is. Every non-gap bin created by a split holds at least
`min(TAIL_ROWS, m)` rows of its stretch. Splits happen only in core bins wider than `h`, which on a
unimodal law are the outer ones. Two bounds hold, and the preflight computes the actual grid:

- `B <= sum_b ceil(w_b / h)` over the core bins;
- `B <= K + sum_{split b} (2 floor(m_b / min(TAIL_ROWS, m_b)) + 1)`.

Measured (`gridcheck4.jsonl`):

- law G, n = 200, `K` = 20 (10 rows per core bin): `B` = 20, nothing split;
- n = 2,000, `K` = 26: `B` = 38, every bin at least 20 rows;
- n = 2,000 at `oracle_bins` (`K` = 320, 6 rows per core bin): `B` = 320, the core kept, no split
  surviving the floor (rev 2's grid gave 340 with 10 gap bins);
- n = 20,000, `K` = 55: `B` = 92, every bin at least 24 rows; at `K` = 1,486: `B` = 1,486.

On C the gap rule keeps one gap bin at every size (the far component). On S it keeps none at 2,000
and one at 20,000, below a one-row bin. An isolated extreme dose in its own one-row bin is read
flat as a one-bin segment, which protects every other row, and the price is paid at that row alone.
S's largest dose is now read at 1.20 to 1.41 of its true ratio at 2,000 and 0.74 to 1.20 at 20,000
(`witness5.jsonl`), where rev 2's grid read 0.09 to 0.17 because the empty bin below it carried
little mass. With rev 3.5's thin-stretch factor S keeps a thin end bin in 7 of 200 draws at 2,000 (72 with
factor 1) and in none of 30 at 20,000 (12), and the smallest oracle-hazard `r_n/r0` at its maximum
rises from 0.19 to 0.89 at 2,000 and from 0.088 to 0.995 at 20,000.

`density_bins` keeps meaning the core count. `oracle_density_bins.py:1-15` is restated:
`K = 320 (n/2,000)^(2/3)` sets the core, and the tail refinement adds at most the pieces the floor
allows.

`TAIL_ROWS = 20`: a bin probability estimated from `m` rows has a relative standard error of about
`1/sqrt(m)`, 22% at 20 rows. The floor bounds that error in the outer bins, where `r0` weights it
most. The default boosting learner's `min_samples_leaf = 20` counts long-table records, not rows in a
bin, so it is an analogy only. Floor 40 is worse with exact masses on every law at 2,000 and better
only with the logistic learners (Tables 1 and 2). The booster's tail did not call for a larger
floor: its bad draws sat in thin bins the floor never governed (one-row bins beyond a gap), and the
relative gap test removes those (Table 2b).

### 2.6 Rates: what is derived and what is measured

**Derived (the plan's own argument; law G is outside the published theorems, 2.1).** With exact bin
masses, write `psi = log g(. | w)` and split `||r^ - r0||` into two parts.

1. *Width-limited bins.* The interior widths are at most `h`. On law G,
   `h = O(n^(-1/3) sqrt(log n))`, because the core interior spans `O(sigma sqrt(log K))`. The
   knot and interpolation errors are `O(h² |psi''|) = O(h²/sigma²)` (2.4). So the contribution is
   `O(h² ||r0||) = O(n^(-2/3) log n)`. The rev 2 draft had a third part, an `O(h^(3/2))` term from
   the limiter's flat bin at each row's mode. The polygon has no such bin, so that term is gone.
2. *Segment ends.* The last bin of the top segment holds about `TAIL_ROWS` rows. Its width is about
   `sigma log(TAIL_ROWS) / z_n`, the Gaussian order-statistic spacing, with `z_n = sqrt(2 log n)`.
   Its end half-bin is extrapolated along the end secant, with error `O(w²/sigma²)`, that is
   `O((log TAIL_ROWS)² / log n)` in `psi`, on mass `TAIL_ROWS/n`, where
   `r0 <= exp(delta z_n/sigma)`. The contribution is `n^(-1/2) exp(O(sqrt(log n)))`, which is
   `n^(-1/2 + o(1))`.

So `||r^ - r0|| = n^(-1/2 + o(1))` on law G under these conditions: bounded `psi''` where `r0` has
mass, outer bins whose width shrinks with the order-statistic spacing, and isolated doses split off
by gap bins. It is not a uniform statement over a class: the `o(1)` is `O(1/sqrt(log n))` times
constants of the law.

The general statement in the docs is conditional. Suppose `log g(. | w)` has a bounded second
derivative where `r0` has mass and the outer bins' relative error is bounded. Then
`E0[r0² 1{outer bins}] <= (E0 r0^4)^(1/2) P(outer)^(1/2) = O(n^(-1/2))` when `E0 r0^4 < inf`, so the
representation contributes `O(n^(-1/4))`. Law C satisfies the moment condition. `Scale(1.25)` on a
Gaussian does not (`E r0^4 = inf`) and stays a reported stress case.

**Measured.** With exact masses on G, the error of rev 3 is 0.038, 0.023, 0.016, 0.013 and 0.0061 at n = 2,000, 8,000,
20,000, 32,000 and 128,000 (`rep9b.jsonl`). The least-squares exponent is 0.435, a fall
of 0.37 per decade (review 3, nit 2: 0.367 rounds to 0.37) (rev 2: exponent 0.37, fall 0.43 per decade; review 2, nit 2). The derived
rate is an upper bound, and the measurement sits inside it. Over 2,000 to 128,000, `n^(-1/2)` falls
by a factor of 8 while `exp(delta z_n/sigma)` grows by 1.88 (`z_n` from 3.90 to 4.85), so the
defended rate has an exponent of 0.35 in this range, below the measured 0.435. The plan does not
claim `n^(-1/2)` at practical sizes. At the TMLE level with the oracle hazard (Table 4), the gap falls by 0.35 per decade
on G, 0.33 on T, 0.45 on C and 0.36 on S, and with the declared support by 0.37 on U and 0.32 on B
(Table 5).

On laws B and U the derivation's first part applies up to each row's support edge, because the
declared-support reading treats the edge as a segment end (2.4, local accuracy). The straddling bin
is read over its supported part, whose width is at most `h`, so its error is of the same order as
an interior bin's. Without the declared support that bin is outside the condition, and the
measured gap does not fall (U: 0.096, then 0.081).

**Learned hazards (assumption, not derived).** The reading is a smooth function of each row's log
bin probabilities over a bin and its two neighbours on each side. The interpolation is linear in
the knots, and the knots are a contraction's fixed point. So the estimation part of `||r^ - r0||` is
bounded by a constant times the `r0²`-weighted `L2(P0)` error of `log p^_b(W)` over the bins at `A`
and `A - delta` and their neighbours. The plan assumes this error is `o_P(n^(-1/4))`. No rate for
any hazard learner is claimed, and none of the sources gives one.

**Fall-rule margin.** The rate the plan can defend, `n^(-1/2) exp(delta z_n/sigma)`, gives a fall of
about 0.45 per decade on G between 2,000 and 20,000. That is too close to X70's 0.5 to gate on. The
measured oracle-hazard falls are 0.32 to 0.45, the IC gap also carrying the outcome residual. The
study therefore gates the fall at **0.6**, which leaves a margin of 1.33 over the defended rate. On
C the measured fall (0.45) is closest to the rule; at 80 and 30 draws its fall clause still passes
with probability 1.0, and at a 0.5 rule it would pass with 0.962 (5.1). The shipped reading fails
the fall clause on G, C and U (1.39, 1.02, 1.09). On T and B it passes the fall clause (0.45 and
0.48) and fails the 2,000 bound instead (`icgate4.jsonl`), so the bound, not the fall, is what
catches it there. The uncorrected polygon falls by 0.46 on G and C, and would pass a 0.5
rule with probability only 0.82 on G and 0.75 on C (`probes/rev2/icboot2.py`).

### 2.7 Where intervals ship

Unchanged: point, continuous, longitudinal (`LTMLE`, `SDR`) and vector MTPs, the continuous MSM and
dose-response readers ship `influence_curve` intervals on the density route. Support rows keep their
kind, and verdicts are recomputed from the regenerated studies. The classifier route's intervals
stay `influence_curve` with a consistent outcome regression. With a wrong `Q` the route claims
consistency only (2.2), which its docs and the reported DR cells of 5.1 say.

## 3. Code

### 3.1 `src/cleverly/learners/density.py`

- Module docstring 1-53: replace "What the bins cost" (35-42) with the grid (2.5), the reading
  (2.4), segment-mass preservation, the declared-support reading and the conditional rate statement
  in words, labelled as the package's own argument. Lines 27-29 (finding 18): the Super Learner's
  negative log-likelihood selects bin masses, and the reading derives the density from them.
- 86-93: delete `_CROSSING_WARNING`. Add `TAIL_ROWS = 20`, `_FLAT_WARNING = 0.5` and
  `_ACTIVE_FLOOR = 1e-10` with the rationale of 2.5, 1.3 and 2.4.
- `bin_edges` (220-252): the grid of 2.5, signature unchanged (`n_bins` is the core count). The
  current body becomes the private `_equal_mass_edges`. Reference implementation:
  `probes/rev3/grids4.py:gap_edges` with its defaults (`floor = TAIL_ROWS`, `width_factor = 1`,
  `gap_factor = 2`, `rel_factor = 1`, `rel_rows = "floor"`).
  Rev 3.5 (design review, finding 2): in `_refine` the relative test's factor becomes a new
  constant `_THIN_GAP_FACTOR = 3.0` for a run with fewer than `TAIL_ROWS` observations beyond it on
  its outer side, and stays 1 otherwise (2.5; `probes/rev35/m2patch.py`). `isolated_dose_clusters`
  calls `_refine`, so the cluster warning inherits it; its docstring example still returns the
  6-row cluster at 8.0.
  A new public `bin_occupancy(values, edges)` returns the `(B,)` mask of bins that hold a value.
- `ConditionalDensity` (283-457):
  - a new required field `occupied: BoolArray` of shape `(B,)`, validated in `__post_init__` and
    kept by `subset`;
  - a new optional field `support: tuple[FloatArray, FloatArray] | None`, the declared
    `(lower, upper)` on each row of the conditioning design, validated (shape `(n,)`, finite where
    declared, `lower < upper`) and sliced by `subset`;
  - `density_at` (372-396) evaluates the reading of 2.4 through a private `_knots()` and
    `_evaluate(knots, values)`;
  - `_knots()` is computed once per instance and held in a private memo set with
    `object.__setattr__`. `__getstate__` drops the memo, so a saved result carries no `(n, B)`
    array beyond the probabilities (finding 11; `serialize.py:81`). Dropping a cache from the pickled
    state is not compatibility code (review 2, finding 7). `_knots()` counts its computations in a
    private counter that W12 reads (review 3, finding 6);
  - the fixed point stops at `tol = 1e-12` (PR 1's reviewed implementation; rev 3.2 said `1e-10`)
    or at 200 passes. At the cap it keeps the capped iterate:
    the knots are final, every reader uses them, and the segment rescale makes segment masses exact
    whatever the iterate (`w3gl.py`: 779 passes needed, capped iterate's segment masses within
    9e-16). `DensityDiagnostics` exposes the pass count as `density_reading_passes` and the count
    of rows that hit the cap as `density_reading_capped_rows`; neither is a warning (review 3,
    finding 7). Learned fits needed at most 107 passes (`passes.jsonl`);
  - a value at a declared bound that falls on a bin edge reads the bin that the bound closes: the
    bin below an upper bound and the bin above a lower bound, not the empty bin past it (PR 1's
    reviewed implementation);
  - a new `mass_between(lower, upper)`, the closed form: the segment scale times
    `sum over pieces of (x1 - x0)(exp(y1) - exp(y0))/(y1 - y0)` on the overlapped pieces, with the
    `y = const` limit, and zero outside the row's support;
  - a new `flat_fraction(shifted, observed)` (1.3), and `crossing_fraction` (412-432) deleted;
  - `integrated()` (398-410) returns the row's total mass after the support projection of 2.4, which
    is 1 on every row.
  Reference implementation: `probes/rev3/rread.py` (`knots` with `end="nearest"`, `evaluate`,
  `bin_masses`). It is vectorised over rows and iterates only the rows not yet converged. On rows
  with no floored bin and no declared support, its `end="second"` mode reproduces rev 2's
  `recon.py:cpoly`, which is how the rev 2 rows of Tables 1 and 4 were checked on clipped masses.
- `MixedDensity.mass_between` (553-580): delegates to the continuous part's closed form.
- `_lookup` (890-900): the same reading, taking `occupied` and `support`. A new
  `_lookup_mean(probabilities, edges, occupied, support, lower, upper)` serves the collapse paths.
- `fit_conditional_density` (940-1110), `predicted_at` (1036-1048): two new keyword arguments.
  - `occupied=` travels with `edges=` (finding 2 of review 2). When the function builds its own
    grid, it computes `occupied` from the same values with `bin_occupancy`. When a caller passes
    `edges=` read from another sample, it passes that sample's `occupied=` beside them. When a user
    passes `edges=` alone, occupancy is computed from the fit rows. `occupied=` without `edges=` is a
    `TypeError`.
  - `support=` takes `(lower, upper)` per row of the fitted design, and each `predict_designs` entry
    may carry its own bounds as a third element `(design, values, support)`, evaluated on that
    design's frame (3.3).
  `predict_designs` also accepts interval requests `(design, (lower, upper))`.
- `_grid` (737-758), `_table_size` (760-771), `hazard_design_bytes` (122-150),
  `_refuse_unaffordable` (152-218), `preflight_conditional_densities` (821-888): every size reads the
  refined `B`. The refusal's advice (`density_bins=k`) computes the refined grid for each candidate
  `k` before quoting its memory (finding 11).
- `warn_if_unresolved` (1112-1160) becomes `warn_if_flat(density, shifted, observed,
  component=None)`, with the same call sites and message structure, reading `flat_fraction`.
  `__all__` (80) is updated.

**Speed gate (review 2, finding 7).** The probe reading costs about 2 s for the knots of one
density at n = 20,000 and `B = 91`. An oracle-hazard point fit with the memo costs 2.0 to 4.9 s on
law G (median 3.3, three processes sharing the machine) against 0.17 s shipped (`ictm_r3n.jsonl`).
Without the memo the same fit took 57 s, because the branch ratios call `density_at` separately for
the numerator and the denominator (`policy.py:1758-1759`, Scale 1795-1796), and each call
recomputed the knots. PR 1's gate, W12 in 4.1, has a deterministic part and a generous wall bound
(review 3, finding 6). The deterministic part: in one oracle-hazard point fit, the knots of each
density instance are computed once across the numerator and denominator calls. The wall bound: on
law G at n = 20,000 with the oracle hazard, the point fit takes at most 30 s on the runner, against
2.0 to 4.9 s in the probe. The memo-free fit fails the count, and at 57 s it fails the wall bound
too. An implementation is free to be faster (an accelerated fixed point).

### 3.2 `src/cleverly/interventions/policy.py`

- 131 and the calls at 4636 (vector, inside 4628-4641) and 5220 (point, 5212-5220): call
  `warn_if_flat` in place of `warn_if_unresolved`, and keep the natural-course exemption comment.
- Every density fit on the density route passes `support=` when the fit declares a support
  (review 3, finding 3, which corrects rev 3's call sites; 5187 and 5212-5220 fit nothing). The point
  fits are in `estimators/_nuisance.py`: `fit_mixed_density` at 2347, whose inner continuous fit
  (2090) takes the bounds too, and `fit_conditional_density` at 2359, each with
  `declared_support_bounds(data)` (`policy.py:5767-5787`). The longitudinal node fits are
  `sequential.py:2165` and `_mixed_node_density` (2381), with the node's support evaluated on its
  history. The vector density route passes each component's bounds at `joint_density.py:1474`.
- `mixed_ratio` (1582-1650): unchanged code; `mass_between` (1633) is now the closed form.
- Branch ratios (1712-1960), `PolicySupport` (5682, 5721), `_refuse_undeclared_atoms` and its
  callers (2867, 3005, 5101): unchanged code. `_shift_ratio` reads the numerator and the denominator
  in two `density_at` calls (1758-1759), and so does Scale (1795-1796). The memo of 3.1 makes the
  second call an evaluation only, so the branch code stays as it is.
- `evaluate_by_classifier` (4380-4460): the classifier's policy indicators of 3.6.

### 3.3 `src/cleverly/interventions/joint_density.py`

- `_collapse_paths` (1150-1199): a path carries its overlap interval
  `[max(lower, e_m), min(upper, e_{m+1})]` and is read by `_lookup_mean`, so `mean * overlap` is the
  exact integral of the reading. Delete `_bin_point` (1201-1208).
- A component's declared support is evaluated on the frame of each design the density is read at,
  with `Support.bounds(frame, n)`, the same call the branch bounds already make (1179, 237-242).
- Docstrings 1-95 (76), 938 and the comment at 1376-1382: the reading replaces "constant on each
  bin". The zero-outside-the-edges contract stays, and the reading is also zero outside a declared
  support.

### 3.4 Other readers

- `src/cleverly/dose_response.py` 357-388 and `estimators/dose_response.py` 645-646: the curve's
  quadrature breaks at the bin edges only (376-379), and the docstring (365-366) says each piece
  "sees a density that is constant". The polygon has a kink at every bin centre, so an 8-node
  Gauss-Legendre piece would straddle it. The caller passes the bin centres beside the edges as
  `extra_breaks`, so every piece is exponential-linear and the rule is accurate again (review 2,
  finding 9). The docstring becomes "the density is log-linear on each piece". The doubling
  diagnostic (`refine=2`) still reports the quadrature error.
- `longitudinal/hazard.py` (after the rebase onto #646): the hazard walk reads the policy ratio
  through its loss weight (`_walk_weights`, `HazardInputs.node_weights()`), which `sequential.py`
  computes. It needs no change; W7's identity check gains a hazard-walk case on one node.
- `longitudinal/sequential.py` 2176-2186: the training fold's density reads its edges from every
  row at risk. It now computes `occupied = bin_occupancy(grid_values, edges)` from the same rows and
  passes it with `edges=`, so the `fit_rows` density and the out-of-fold density break their
  segments at the same bins. The node's declared support is passed as `support=`, evaluated on the
  node's history.
- `estimators/_nuisance.py` 2083-2089: the mixed density reads its edges from `edge_rows` with no
  atom. It passes the occupancy of that same source beside the edges, and the declared support's
  bounds to the continuous part's fit at 2090 (3.2), so a `MixedDensity`'s continuous part reads
  its density over each row's support. `mtp-boundaries`' law-B atom variant (`sample_b_atom`, P5
  with `to_atom`) is on the regeneration list and needs it. W9e checks it.
- `estimators/targeting.py` 443-449, `estimators/dose_response.py` 643-644 and 763-766,
  `validation/longitudinal.py` 1180 and 1199: they read a fitted `ConditionalDensity` and need no
  change beyond the reading itself. W10 (4.1) checks the two edge-passing callers.
- `methods.py` 450-459, `estimators/tmle.py` 1536, `longitudinal/estimator.py` 4401: the
  `density_bins` docstrings say it sets the core count and that outer bins are refined.

### 3.5 Test fixtures (no estimator semantics change)

Under a reading-only patch 54 tests fail. 38 are in six files: `test_policy_point_exact.py`,
`test_influence_gateaux_shift.py`, `test_shift_submodel.py`, `test_density.py`,
`test_density_bins_consistency.py` and `test_mtp_atoms.py`. The other 16 are:

- `test_influence_gateaux_shift_cde.py`, 9 tests;
- `test_remainder_shift_cde.py`, 5 tests;
- `test_rm18_comparator_density_diagnostic.py::test_one_refit_reproduces_its_committed_rows`;
- `test_vector_density_mutations.py::test_b1_...`, a probe artefact that W3e covers.

The patch did not touch `_lookup`, `mass_between` or the grid, so the list is a lower bound. The
implementer runs the fast suite on the real change.

The fix is to the fixtures, not the tolerances. Every support point gets its own bin flanked by
empty bins, keeping each support bin's width so the exactness condition
(`discrete_law_policy_point.py` 11-19) holds. Each support bin is then a one-bin segment and reads
`p_b / w_b` exactly. Fixtures to edit:

- `discrete_law_shift.EDGES` (84-87) and `discrete_law_shift_cde.EDGES` (166);
- the `discrete_law_policy_point` grids `UNIT`, `MULTIPLICATIVE`, `BINARY`, `THREE_LEVEL`, and the
  unflanked bins of `PIECEWISE`;
- `discrete_law_vector_density.EDGES` (48);
- the laws in `tests/longitudinal_mtp.py` and `test_mtp_atoms.py`;
- the CDE laws behind `test_influence_gateaux_shift_cde.py` and `test_remainder_shift_cde.py`.

`check_exactness` (264) asserts that no support bin has an occupied neighbour. Eric has
pre-approved edits to shared tests and allow-lists (coordinator, 2026-11-13). The implementation
review confirms that each edit is needed and that none weakens a validation test. No step waits on
a separate approval.

### 3.6 The classifier route's policy steps (PR 4)

The diagnosis is in 1.2 (Tables 3b and 3c). The stacked classifier sees the dose only as a number
beside the history (`density_ratio.py:117-137`). Wherever the policy creates a jump of the true
ratio in the dose, a smooth stack cannot place it, and the bias does not shrink with n. The route
already appends an indicator for each declared atom (`atoms=`, 95-100, `_with_atoms` 179-193). Rev
3 gave policy steps a similar treatment but typed each step as a function of the dose alone, built
from `branch.held` and the sample minimum of the assigned dose. That covers only a `Shift` whose cap
is the top of the support (review 3, finding 1). Rev 3.1 derives the steps from the branch's
lowered map, per row and per fold.

**The steps.** Every branch on a continuous dose lowers to smooth pieces, identity pieces and
intervals sent to an atom (`LoweredMap`, `policy.py:1489-1509`), and `lowered_ratio` (1512-1555)
reads Equation (3) of Díaz et al. (arXiv v4) from it. On row `i`, with support bounds
`[L_i, U_i]`, the ratio at a dose `x` is

`r0(x) = sum_k s_k(x) g(b_k(x)) |b_k'(x)| / g(x) + sum_j t_j(x)`, where
`s_k(x) = 1{b_k(x) finite, inside_k(b_k(x)), L_i <= b_k(x) <= U_i}` and `t_j(x) = member_j(x)`.

`b_k` is the inverse of smooth piece `k` and `inside_k` its preimage test; `member_j` is identity
piece `j`'s membership test. The density factor is continuous wherever `g` is, so every jump the
policy creates sits at a jump of some `s_k` or `t_j`. PR 4 appends exactly these columns, one per
smooth piece and one per identity piece. `s_k` jumps at the image of each end of piece `k`'s
interval and at the image of each support bound, and `t_j` at the ends of identity piece `j`. An
interval sent to an atom adds nothing to the continuous part, and the atom indicators already carry
the atom.

- **Bounds.** `[L_i, U_i]` is the declared support on the row (`Support.bounds`, the same call the
  branch bounds make). Without a declared support it is the observed minimum and maximum of the dose
  over the rows the classifier trains on in that fold, `train ∩ fit_mask`. At a longitudinal node
  those are the fold's training rows that are at risk (`fit_mask=fit_at`, `density_ratio.py:149`;
  `sequential.py:2300-2312`). The node's dose array writes a filler 0 for rows not at risk
  (`np.nan_to_num(data.node_codes(time), nan=0.0)`, `sequential.py:2155`). A bound over every
  training row would therefore read `L = 0` on law P's doses in `[4, 10]` under censoring, put the
  bottom step outside the data and drop the true bottom jump (review 3.1, finding 3). On an unbounded dose that bound is an empirical step, not a
  population jump (review 3, finding 1e), and the docs say so. On law G with `Shift(1)` it touches
  about 12 rows near the minimum at 20,000 and changes the error by 3% (0.0252 against 0.026).
- **Shapes covered.**
  - A `Shift` or `Scale` with a cap: `s = 1{x <= c}` (for a shift) and `t = 1{x > c - delta}`. A cap
    inside the support therefore gets both of its jumps (finding 1b): `r0` rises by 1 at
    `c - delta` and falls to 1 at `c` (review 3's example: 2.95 just below `c = 3`, 1.00 just
    above).
  - `Piecewise`: its lowered map lists the identity pieces and the uncovered set (1880-1905).
  - `ModifiedPolicy`: `_PieceBranch.lowered` (1969-2000) evaluates each piece's bounds on the row,
    so a knee at `u(h) - 1` is a per-row step (finding 1a). `held()` is not used.
  - Maps that move doses down (`delta < 0`, `Scale(c < 1)`, a DOWN piece): the support term of
    `s_k` puts the empty region at the top, `x > U_i + delta`, where it is (finding 1c). On law T
    with a shift of -1 held below `-1` (Tneg, W11a) the steps remove the top region's bias
    (0.209 without steps, 0.000 with them, 0.222 with the support term dropped; `clf5.jsonl`).
  - Degenerate columns (review 3.1, finding 8): `Piecewise.lowered` always appends its `uncovered`
    identity piece (`policy.py:1903`), which is identically zero when the pieces cover the line; an
    identity piece `[a0, a0]` on a declared atom duplicates that atom's indicator; an empirical bound
    can make a column constant (Gneg; Bp2's lower image end). For each fold, a column that is
    constant on the fold's stacked training rows, or equal there to an atom indicator, is dropped,
    and the fold's prediction uses the same retained columns. The retained columns keep the lowered
    map's order. W11e checks it.
  - Tuned caps: with `by_fold=` each fold's branch lowers its own map, and the fold's classifier
    trains and predicts with its own columns (finding 1d; `evaluate_by_classifier` 4409-4421,
    `sequential.py` 2355-2365).
- **Theory.** Given the policy and the support, or the fold's training range, the columns are fixed
  functions of `(x, h)`. The classifier's design is then a fixed, finite feature map. No estimated
  index enters it, the product remainder `E0[(r^ - r0)(Q0 - Q^)]` keeps its form, and the
  linear-remainder verdict (2.2) stands. The empirical bound is computed on each fold's training
  rows, so cross-fitting covers it. A step is a feature of the dose and changes no dominating
  measure; the measure argument belongs to the atom indicators only (review 3, nit 1).

**Code.**

- `learners/density_ratio.py`: `classifier_ratio` takes
  `steps: Callable[[FloatArray, IntArray, int, IntArray], FloatArray] | None = None`.
  `steps(dose, rows, fold, train)` returns the `(rows.size, S)` columns at the doses `dose` of the
  rows `rows`, for outer fold `fold` (0 for a single fold). `train` is the fold's fitted training
  rows, `keep = rows[mask[rows]]` (`density_ratio.py:149`), from which the callable takes the
  empirical bounds. `fit_on` and `ratio_at` append them beside the dose and the atom
  indicators in every block: the observed block, every assigned block and every `evaluate_at`
  request. `fit_on` drops a step column that is constant on the fold's stacked training rows or
  equal there to an atom indicator, and `ratio_at` reads the retained columns. A vector design with
  `steps` is a `DataError`, as with `atoms=`.
- **Column position and an opt-out.** The stacked design becomes `[A, atom indicators, steps, H]`:
  the dose, one indicator per declared atom in `atoms=` order, then the step columns, one per smooth
  piece and then one per identity piece in the lowered map's order, then the history. The
  `classifier_ratio` docstring states this order. A learner that sets the class attribute
  `policy_steps = "omit"` gets no step columns and sees `[A, atom indicators, H]` exactly as before
  PR 4. This follows the density layer's `bin_design = "index"` opt-out (`density.py:608-615`).
  Study learners need it because they read the design by width or position, and some already add
  the policy's breaks by hand:
  - `tests/studies/mtp_pricing_common.py`: `QuadraticLogistic` and `OracleRatio` find the node
    from the width (`_history_node`, 530-534), and `QuadraticLogistic` adds `piece_indicators`
    (669-692), which are the four breaks of the declared plans;
  - `refuter_calibration_band.py`: its own `QuadraticLogistic` (483-534) checks the width and adds
    the policy's knees (`_knees`);
  - `OracleLogOdds` in `policy_point_mtp_properties.py` (140-147) and `longitudinal_mtp_common.py`
    (683-697) reads the width; `vector_mtp_common.py` (1204) is on a vector dose, outside PR 4.

  PR 4 sets the attribute on these learners, so they receive the pre-PR-4 design and add no step
  twice. Without it, a learner would not always fail loudly (review 3.1, finding 7): `price_up` and
  `price_down` are two-piece `ModifiedPolicy` branches, so PR 4 would append two columns, the width
  `x[:, 1:]` would stay even, and `_history_node` would return `t + 1` and read a wrong column
  silently (at `t = 1`, `W1` as `L_2`). W11c compares the received design with the `steps=None`
  design byte for byte, which catches that. The grep below is the guard for a learner outside W11c's
  list. No step-count attribute is added, because a learner the grep misses would not read it either. X77's `mtp-pricing-censored` imports `QuadraticLogistic` from
  `mtp_pricing_common`, so it inherits the attribute; if it defines a learner of its own that reads
  the width, that learner sets the attribute too. Switching `QuadraticLogistic` to the package's
  columns was rejected. Its `piece_indicators` are the design that mtp-pricing's learner screen
  qualified (2026-10-15, `mtp_pricing_properties.py:202-205`), and replacing them would reopen that
  screen. PR 4's implementation greps every learner passed with `ratio="classifier"` under `tests/`
  for a read of the design by width or position, and the review checks the list.
- `interventions/policy.py`: a private `_policy_steps(branches_by_fold, frame, n, bounds, observed,
  folds)` builds that callable. For fold `f` it lowers fold `f`'s branch (`by_fold[f]` where given),
  takes `[L, U]` from `declared_support_bounds(data)` (5767-5787) or from the observed doses of
  `train`, and evaluates `s_k` and `t_j`. The lowered map's tests take one value per row of the whole frame,
  so the callable scatters `dose` into a length-`n` array at `rows`, evaluates, and reads `rows`
  back. `evaluate_by_classifier` (4303-4468) passes it for each branch column (4430).
- `longitudinal/sequential.py` 2300 and 2365: the same, per node, on the node's history frame and
  its fold plans.
- Vector treatments (`_evaluate_vector`, 4470-4529) stay out of PR 4: their design already carries
  per-component indicators, and no probe measured a stall there. That is a stated limit, recorded in
  the docs.

Witnesses W11a to W11e (4.1: five laws, a mutation per column kind, the bound and fold contracts, the longitudinal steps and degenerate columns) and the reported classifier
cells of 5.1 cover it. The classifier-route cells PR 4 moves are listed in 5.3.

**Cost of the step columns (measured 2026-11-19, `probes/classifier-timing/`).** Each fit ran
single-threaded on an idle core, 3 repeats, origin/main 8950d563 against 58538bfa:

| fit | main | 58538bfa | 58538bfa, steps off |
| --- | --- | --- | --- |
| point, law G at n = 2,000, `Shift(+1)`, default stack, 5 folds | 31.5–33.7 s | 49.4–53.7 s (1.6x) | 32.2–32.5 s |
| sequential-pricing renewal, seed 1000, the page's poly-2 logistic | 3.9–4.9 s | 16.7–18.3 s (4.3x) | 3.7–4.9 s |

With the steps switched off, 58538bfa matches main's time, and its estimates are bit-identical to
main's. So the whole slowdown is the step columns: the route, the cluster check and the rest of
the fit add under 0.2 s. All the extra time is spent inside the learners' solvers on the wider design:
- The point fit's L1 `saga` lasso goes from 1.6 s to 16.3 s over the same 1,230 solver calls. The
  forest adds 3.4 s and the booster 1.5 s.
- The page's L-BFGS logistic goes from 2,297 to 10,498 loss evaluations, each about 20% more costly.

A change to the solver, the scaling or the columns would move the estimates, so no fix is
bit-identical. The cost is inherent to the steps as shipped. A cheaper design, such as leaving
steps that are nearly constant in a fold out of the standardised lasso, would change results and
need its own review and regeneration.

### 3.7 The default flips to the classifier route (PR 5)

Eric decided OQ1 on 2026-11-14 at 04:08Z: the default becomes the classifier route, with a warning
on isolated dose clusters, and the corrected density route stays as an option (8). That supersedes
his 2026-11-13 21:58 decision to keep `"density"`. This section is the plan of record for the
flip, carried by PR 5 (7). PR 1, PR 2's density cells and PR 3 still ship: an explicit
`ratio="density"` needs the fix, and so do dose-response, the continuous MSM, fits beside a declared
mechanism and `to_atom` pieces on vector doses. Review 3's section "What a default flip to
`"classifier"` would add" is the source; the items below are its delta with the plan's own numbers.

- **A resolved default, not a plain `"classifier"`.** The classifier route is refused where no
  policy ratio is estimated (`methods.py:1117-1120`, 1157-1158), beside a declared mechanism
  (`estimators/tmle.py:2261-2262`) and by several estimators' own checks. So the default becomes
  `ratio=None`, resolved once per fit by one private function, `resolve_ratio`, before any check
  reads the value. The resolved route is recorded on the result and printed by its summary. An
  explicit `ratio="density"` or `ratio="classifier"` keeps its meaning and its refusals.
  - **Public signatures that take `None`** (review 3.1, finding 2): `TMLE.__init__`
    (`estimators/tmle.py:1303`, and the check at 1536), `ModelSpec.ratio` (`methods.py:512`, check
    at 532), `LTMLE.__init__` (`longitudinal/estimator.py:7057`, check at 4506), `SDR.__init__`
    (7328), `_Baseline.__init__` (7846, for `SequentialGComputation`, `SequentialIPW` and
    `ParametricGFormula`), `SurvivalCTMLE.__init__` (`longitudinal/collaborative.py:1524`) and
    `SurvivalDRTMLE.__init__` (`longitudinal/drift.py:1587`). The internal signatures
    (`_nuisance.py:2128`, `longitudinal/estimator.py:4400`, `sdr.py:444`, `sequential.py` 1077 and
    1299, `_support_rows.py:3397`) keep `str`. They receive the resolved route and assert that it is
    `"density"` or `"classifier"`.
  - **Checks that read `"density"`, and when they run.** Four of them see the requested value and
    change. `methods.py:1157` reads `== "classifier"`, so a method whose `_ratio_refusal` is set
    (`CollaborativeTMLEMethod` 1623, `DRTMLEMethod` 1798, `AdaptiveIPTWMethod` 1944, `IPSIMethod`
    2712) refuses only an explicit classifier. `collaborative.py:1687` and `drift.py:1672` accept
    `None` and refuse only `"classifier"` (with `density_bins` as now). The longitudinal IPW check
    (`longitudinal/estimator.py:8269`) refuses a value other than `None` or `"density"`.
    `study.py:6230` (`_unused_ratio_refusal`) already reads `!= "classifier"` and needs no change.
    The others run after resolution and read the resolved value: `tmle.py` 598 and 2261,
    `_nuisance.py` 2296, 2310 and 2438, `sequential.py` 1116, 1242, 1424, 2161, 2178 and 2337,
    `sdr.py:596`, and `policy.py` 3003, 5029 and 5099.
  - **`None` resolves to `"classifier"`** for a point `TMLE` with policies on a continuous or vector
    dose, and for `LTMLE`, `SDR`, the sequential and iterated-mean fits, `survival_model="hazard"`
    and `SequentialGComputation` (its diagnostic mechanism) with a continuous or vector node.
  - **`None` resolves to `"density"`** everywhere else, and in these cases even with such a dose:
    the dose-response readers, the continuous MSM, a declared mechanism, `SurvivalCTMLE`,
    `SurvivalDRTMLE`, `SequentialIPW`, `ParametricGFormula`, every method whose `_ratio_refusal`
    is set, a fit that sets `density_bins`, and a treatment learner that declares `bin_design`. The
    last two cases follow review 3.1, finding 11: the library refuses settings that would change
    nothing, so `density_bins` must not be silently unused, and a hazard learner with
    `bin_design = "index"` must not be handed the classifier's design. The result records which
    rule chose the route. An explicit `ratio="classifier"` with `density_bins` or a `bin_design`
    learner is refused with that reason. Rev 3.1 listed vector `to_atom` pieces as resolving to
    density. That was wrong: the classifier route fits such a piece at any dose, and the density
    route refuses it before the last dose (`scope-and-refusals.md` 860). They follow the
    vector-dose rule.

  The `ratio` docstrings change with them (`methods.py:454-459`, `estimators/tmle.py`,
  `longitudinal/estimator.py` 6983, 7250, 7998, `longitudinal/sdr.py:470`,
  `longitudinal/sequential.py` 1104 and 1177, and the two survival subclasses). Any refusal text that
  names a route says which route the default resolved to.
- **Truncation curves and the band-rank placebo** (coordinator, from a refutation review). Both
  were read at `0ffb28e5` for how they get their ratio:
  - the truncation curves read the fit's cached ratio arrays (the point `truncation_curve`,
    `sensitivity/positivity.py:1397`, retargets on `nuisance.policies`, `estimators/tmle.py:4915`
    and 5026; `longitudinal_truncation_curve`, `longitudinal/estimator.py:9213`, replays each
    draw on its stored mechanism). Rev 3.2 concluded from this that they work on each route. They
    do not truncate those arrays (review 3.3, finding 1): the point curve's `g(W)` bound acts on
    the empty propensity of a policy fit on a continuous dose, and the longitudinal bound acts on
    no continuous-node ratio. Stage PR 5 refuses the point axis and makes the longitudinal curve
    sweep `ratio_trim=`, after fixing the trim so that it reaches a continuous node (3.8);
  - the band-rank placebo (`validation/_band_placebo.py`, drawn by `refute`,
    `validation/refute.py:1206-1222`) refits through `estimator.refit` (`refute.py:5164`;
    `estimators/tmle.py:1818`, `longitudinal/estimator.py:6028`), which re-learns every nuisance
    with the estimator's own settings. So a placebo refit reads its density through PR 1's reader,
    on the placebo doses, with no cached histogram. Under PR 5 a stored `ratio=None` would be
    resolved again on the placebo data. The inputs of the rule (estimator class, dose kind,
    `density_bins`, learner) do not change under a placebo, so the route would match. PR 5 still
    makes it explicit: `refute` refits a copy whose `ratio` is the route recorded on the result it
    refutes, so a placebo is always read on the route of the fit it tests. W13 has the row.

  The only registered study they feed is `refuter_calibration_band` (the band-rank placebo rule).
  Its cells set `ratio="classifier"` with a learner that opts out of PR 4's steps, so it does not
  move (5.3). No registered study reads a truncation curve on a continuous dose or sets
  `ratio_trim=` on a plan with an MTP node, so 3.8's truncation changes move no registered study.
- **A public cluster warning.** PR 1's gap rule (2.5) becomes a public helper,
  `isolated_dose_clusters(values, min_rows=3)`. It returns the clusters of doses that lie
  beyond a gap bin of the rev 3 grid and hold at least `min_rows` observations. At a longitudinal
  node it reads the at-risk doses of the node, never the filler 0 of `sequential.py:2155` (review
  3.1, finding 3). A fit whose resolved route is the classifier warns when the helper finds one, naming the cluster's range and size and
  suggesting `ratio="density"`. The minimum size comes from the clusters the rev 3 grid finds over
  20 draws per law and size (`clusters.py`):

  | law | 2,000: cluster sizes | 20,000: cluster sizes |
  | --- | --- | --- |
  | G | 1, 1, 2 (2 of 20 draws) | 1 (1 draw) |
  | T | none | none |
  | C | the far component in every draw: 1 to 6 rows (15 draws with at least 3) | 18 to 42 rows in every draw, and four clusters of 1 or 2 |
  | S | 1 row in 5 draws, 5 rows in 1 draw | 1 row (8 clusters in 7 draws) |

  `min_rows = 3` warns on C in 15 of 20 draws at 2,000 and in all 20 at 20,000, never on G or T,
  and on S in 1 of 40 draws. A one-row rule would warn on S in 13 of 40 draws, where the classifier
  is better than boosting (0.12 against 0.19). The default is therefore 3, not `TAIL_ROWS`, and the
  docs state the measured rates.
- **PR 4 is a prerequisite**, with the steps of 3.6. Without it the default route keeps the
  stall on capped shifts, caps inside the support, `ModifiedPolicy` knees and maps that move doses down
  (Table 3c). PR 5 also needs PR 1, whose gap rule the warning reuses.
- **Tests.** About 78 of the 111 test files that build policies set no `ratio=` (review 3). Those
  that pass `density_bins` or a `bin_design` learner resolve to the density route by themselves; the
  rest would switch route, including the exact-law fixtures (`discrete_law_*`) that need the density route.
  Each such test pins `ratio="density"`, or moves to the classifier on purpose where it tests the
  default. These shared-test edits are pre-approved (3.5), and the implementation review confirms
  that each pin is needed and that none weakens a validation test. The refusal of an explicit
  classifier with `density_bins` (review 3.3, finding 5) breaks these callers. An AST scan of
  `tests/` and `src/` at `0ffb28e5` lists every call that passes both, and a scan of the docs
  examples finds none:
  - `tests/e2e/test_policy_fit.py:189-208` (`test_a_cross_fitted_clustered_policy_fit_runs`) drops
    `density_bins=10`;
  - `tests/unit/test_vector_study_spine.py`: `test_a_point_dose_vector_takes_the_route_ratio_names`
    (318-322) and its mixed-node neighbour (349-357) pass `density_bins` on the density iteration
    only, and the `ModelSpec` shortcut test at 426 asserts the refusal for `ratio="classifier",
    density_bins=7` and checks the shortcut with `ratio="density"`;
  - the fit helpers of four regenerated studies pass `density_bins=oracle_bins(n)` whatever the
    route, so their classifier cells would be refused: `canonical_longitudinal_mtp.py:399`
    (`classifier_fit`, `longitudinal_mtp_properties.py:228-236`), `canonical_policy_point_mtp.py:429`
    (`point_classifier`), `canonical_mtp_boundaries.py:315` (the `DummyClassifier` cell) and
    `canonical_vector_mtp.py:579, 616` (`screen_classifier` cells). From PR 5 each passes
    `density_bins` only with `ratio="density"`. The edit is result-neutral: at `0ffb28e5` the
    classifier route ignores `density_bins`, and a point `TMLE` and an `LTMLE` fit give bit-identical
    estimates with and without it (`bins_clf.txt`). These studies regenerate in the same PR (7), and
    each design test's route assertion (5.3) still applies.

  `hazard-mtp` (#646), Fix-5's and X77's studies are not on `0ffb28e5`, so the scan is rerun after
  each rebase. New witnesses:
  - W13, the resolution table (4.1);
  - W14, the cluster warning and its eager control (4.1).
- **Studies.** The point default route gets gated calibration evidence: `mtp-density-tails` gains
  gated classifier calibration cells on G and T at 2,000 (S reported, 5.1) and a gated warning cell
  with two controls. Its classifier DR cells are reported at 2,000, because a learned ratio with a wrong `Q`
  claims consistency, not calibration (2.2). The longitudinal default route gets gated
  calibration cells on `LTMLE` and `SDR` (gating `ate_regimen[up vs natural]`) and witness W11d. The controls and budget are in 5.1. No registered cell that 5.3 regenerates moves
  route: each one sets `ratio=`, passes `density_bins`, or uses a `bin_design` learner (5.3's audit).
  Each regenerated study's design test asserts the route recorded on its results, so a cell the audit
  missed fails there rather than moving silently. Every regeneration runs on the final branch code
  and lands in the one PR (7; review 3.3, finding 3).
- **Docs.** `estimands.md` 461-476 and 610, the `ratio` docstrings, and the point and longitudinal
  technical references gain the default and the resolution table; `interventions.ipynb` gains the
  default path and is rerun; the validation grid and the method-evidence pages of every moved study
  are updated, with a release-notes entry (6). The `density_bins` docstrings say that setting it
  makes the default resolve to the density route. The warning's docs line says that a far cluster of
  1 or 2 rows is not detected: on law C at 2,000 it missed 5 of 20 draws, where the classifier's
  error is 0.73 (review 3.1, nit 3).

### 3.8 Operations on an MTP fit under each route (stage PR 5)

Eric's requirement (rev 3.3): before Fix-9's PR merges, every plot and every refute, validate or
sensitivity operation that touches an MTP fit either works on the corrected routes or refuses with a
stated reason. That covers the corrected density route, the classifier route with the steps, and
the resolved default. The inventory below was read at `0ffb28e5`. Three facts decide the rows:

- an operation that **reads** the fit reads the cached ratio arrays the fit computed
  (`nuisance.policies`, a longitudinal draw's stored `mechanism`). Those arrays come from PR 1's
  reader on the density route, or from the classifier with PR 4's steps, so the operation behaves
  the same under `ratio=None`, `"density"` and `"classifier"`. It needs no change;
- an operation that **refits** re-learns the nuisances through `estimator.refit`
  (`estimators/tmle.py:1818`, `longitudinal/estimator.py:6028`) with the estimator's own settings.
  Under `"density"` and `"classifier"` the refit keeps that route. Under `ratio=None` PR 5 makes the
  refit use the route recorded on the result it serves (3.7), so the operation never reads another
  route than the fit's. A stored `ratio=None` re-resolved on refit data would give the same route,
  since the rule's inputs do not change, but the recorded route makes that explicit.
- an operation whose **parameter** must reach the ratio does something only when it does. Review
  3.3 (finding 1) found the truncation curves running flat on every route because their bound
  never reached the ratio. Each row below says what its parameter acts on, and W15 checks that a
  bound that binds moves the estimate.

| operation | entry (`file:line`) | ratio arrays it reads | refits | under `None`, `"density"`, `"classifier"` |
| --- | --- | --- | --- | --- |
| `diagnostics.support()` | `assessment.py:3055`, `check_policy_support` `interventions/policy.py:5610` | `nuisance.policies` and, on the density route, `nuisance.density.density_at(a)` (`policy.py:5682`), which is PR 1's reader; the classifier route has no density and the report reads `nan` there by design (5686-5688) | no | works on each route from the cached arrays |
| `diagnostics.nuisance_models()` | `assessment.py:3144`, `nuisance_diagnostics` `validation/nuisance.py:886` | the density diagnostics (`DensityDiagnostics`, with PR 1's `density_reading_passes` and `density_reading_capped_rows`) or the classifier's fit summary; no arm calibration on a dose (`nuisance.py:976`) | no | works; W15 checks the classifier route's report names its classifier |
| `diagnostics.influence()`, `score_equations()`; `score_check` | `assessment.py:3167`, 3229; `validation/score.py:588` | the IC and the clever covariates built from the cached ratios | no | works on each route |
| `diagnostics.corrections()`; `correction_check` | `validation/drtmle.py:586` | a DR-TMLE fit's corrections | no | refuses by name on a TMLE MTP fit (the row is DR-TMLE's) |
| `truncation_curve` (point) | `sensitivity/positivity.py:1397`, rules `_TRUNCATION_RULES` 1313-1318, retarget `estimators/tmle.py:4915` | cached `nuisance.policies` (5026). The `g(W)` bound acts on the propensity, which is empty (`Propensity(np.zeros((n, 0)))`) on a policy fit on a continuous or vector dose; the observation bound acts on `P(Delta = 1 | A, W)` or the intermediate density | no (retarget) | the `g(W)` axis is **refused** on each route by a new rule, `policy_ratio`. The reason: the density ratio is the fit's only treatment weight, and a point fit has no bound on it, since point `ratio_trim=` is refused (`_POINT_RATIO_TRIM`). The alternative is to declare a one-node `LongitudinalTreatment` and sweep its `ratio_trim=` with `longitudinal_truncation_curve`. The observation axis **works** on each route: on law G with missing outcomes, 0.7717 at 0.05 and 0.7580 at 0.4 on the classifier route, 0.7681 and 0.7531 on the density route (`trim34.txt`). `mechanism=None` resolves to the observation axis where one is fitted, as on a natural-course fit (`truncation_axis`, 1207), and the curve is refused otherwise |
| `longitudinal_truncation_curve` | `longitudinal/estimator.py:9213`, `_refit_bound`; the trim `longitudinal/ratio_trim.py:196`, read by `Mechanism.cumulative_with_unbounded` (`sequential.py:444-469`) and `SDR`'s `trimmed_factors` (`sdr.py:182`) | each draw's stored `mechanism`; the cumulative bound acts on the categorical and censoring factors only, never on a continuous node's ratio | no (replay) | on a fit with an MTP plan the curve **sweeps `ratio_trim=`** on each route, replaying each quantile on the stored mechanism (below). Where the engine refuses `ratio_trim=` (`SurvivalCTMLE`, `SurvivalDRTMLE`, `IPSI`, the baselines), the curve on an MTP fit is refused with that engine's reason. A fit with no MTP plan keeps the bound sweep |
| `targeting_curve` | `study.py:5398`, `_curve_assessment.py:680` | none: it ranks rows by a score of a `ConditionalContrast`'s modifiers | yes | not an MTP-fit operation: it is one of `CURVE_OPERATIONS` (`assessment.py:777-783`), and `study.py:5504-5510` refuses any other estimand by name. Rev 3.3's row ("works on each route") was wrong |
| `refute` (placebo, band-rank placebo, subset, bootstrap stability, random common cause, negative controls) | `validation/refute.py:4908`; band draw `validation/_band_placebo.py`, `refute.py:1206-1222`; refit `refute.py:5164` | the refit's own nuisances | yes | `"density"` and `"classifier"`: the refit keeps the route; `None`: the refit uses the recorded route (PR 5). The band-rank placebo reads its density through PR 1's reader on the placebo doses |
| `sensitivity.omitted_confounding`, `robustness_value`, `elements`, `contour`, `evalue` | `assessment.py:5399`, 5441, 5462, 5515; policy axis `sensitivity/omitted_variable.py:592-600` | the policy's clever covariate from `nuisance.policies` as the Riesz representer (`_riesz_representer`, `omitted_variable.py:1918`), where the policy axis answers. It answers only where declared dose atoms hold every observed and shifted dose (`_atomic_policy_doses`, 613); a policy on a continuous dose is refused by name (603-609), as are mixed, fold-tuned and joint policy sets (592-602) | no | the same on each route. Fix-14's sweep records that a shift fit answers no bound row; W15 asserts each refusal's reason and, on an all-atom kind, that the representer is the cached ratio (review 3.3, finding 6) |
| `sensitivity.benchmark` | `assessment.py:5482`, `omitted_variable.py` (`.refit`) | the refit's nuisances with one covariate dropped | yes | as `refute` |
| `sensitivity.simulated_confounding` | `assessment.py:5536`; continuous replay `sensitivity/_simulated_confounding_request.py:859` | the replayed policies and the refit's nuisances | yes | as `refute` |
| `sensitivity.missingness`, `tipping_gamma` | `assessment.py:5597`, 5617; `sensitivity/missingness.py:439`, 1165 | the missingness mechanism | no | refused by name on a shift fit with missing outcomes (Fix-14's `DECLINED_TILT_KINDS`); W15 asserts the reason |
| plots of estimates: `forest`, `curve`, `bootstrap`, `repeats`, `zipper` | `plotting/_forest.py:185`, `_curves.py:178`, `_diagnostics.py:1153`, 885, `_zipper.py:83` | the estimates and their draws | no | works on each route |
| plots of the fit: `influence`, `targeting`, `learners`, `weights`, `balance` | `plotting/_diagnostics.py:1447`, `_targeting.py:146`, `_diagnostics.py:725`, `_weights.py:100` (the `mtp` weight kind, 34), 570 | the IC, the targeting path, the learner reports, the cumulative weights (under `ratio_trim=`, the trimmed ones) | no | works on each route, or refuses by name where the plot has no MTP form; W15 settles each. No parameter of these plots is meant to act on the ratio. The `weights` plot draws an MTP node as uncapped, with no limit line (`_CAPPED_KINDS`, `_weights.py:28-34`), which is true of the ratio |
| `overlap`, `calibration` plots | `plotting/_overlap.py:111` (refuses a continuous dose, 170-226), `_diagnostics.py:347` | the propensity | no | refused by name on a dose, on each route |
| `confounding`, `sensitivity` plots | `plotting/_confounding.py:1268`, `_sensitivity.py:501` | the outputs of the sensitivity rows above | no | follow those rows |

No row reads a cached histogram or names `"density"` itself. Stage PR 5's changes here are the
recorded-route refit, the point `g(W)` refusal, the trim fix and the `ratio_trim=` sweep below. W15
checks every row on every route, and its enumeration, not this table, is the completeness check: it
reads the operations from the capability rows and the plotting module.

**Truncation on an MTP fit (stage PR 5; review 3.3, finding 1).** The coordinator decided that where
an engine has a real ratio truncation, the curve on an MTP fit sweeps it, and elsewhere it refuses with
a stated reason. The only such truncation is the longitudinal engines' `ratio_trim=q`
(`estimator.py:4401`, applied at 5456-5461 and 5700-5705), which replaces each per-node ratio
above the type-7 quantile `Q_q` by `Q_q`, as `lmtp`'s `.trim` does. At `0ffb28e5` it does not reach a
continuous node:

- **The defect.** The trim enters through the cumulative mechanism it implies, `num_cum / R~_t`, and
  `g_bounds` then bounds that (`sequential.py:462-469`). On a static plan `num_cum` is an indicator, so
  the implied mechanism is a probability. At a continuous node the treatment factor is 1 and the whole
  ratio sits in `num_cum` (`sdr.py:155-157`), so on a trimmed row `num_cum / R~_t` exceeds 1, and the
  default upper bound of 1 clips it back to the untrimmed weight. `SDR` does the same through
  `trimmed_factors` and its bounded partial weights. On longitudinal-mtp's continuous law (n = 600,
  linear learners) `ratio_trim=0.9` trims 10% of the entries, yet every estimate is identical to the
  untrimmed fit's on `LTMLE` and `SDR`, on both routes. The status turns `trimmed_ratio_plugin`, so
  the fit drops its interval for a trim that never acted (`trim34e.txt`; the clever covariates match
  too). The tests of the trim check the entries (`test_longitudinal_mixed_node.py:1185-1229`) and
  the static plans' weights against `lmtp` (`test_longitudinal_ratio_trim.py`), not the estimate
  at a continuous node. So no test sees it.
- **The fix.** On the rows the trim touched, of a plan with a policy node, the upper bound of `g_bounds`
  is not applied to the implied mechanism, because there it is not a probability. The lower bound
  still is. `SDR`'s partial weights get the same rule. At the default upper bound of 1 an untouched
  row's mechanism is a product of probabilities and is unchanged. A static plan is untouched, so
  `option-ratio-trim` (`G56`, binary nodes) does not move. With the candidate patch, which drops the
  upper bound on every row of an MTP plan (the same at the default bound), `LTMLE`'s
  `ey_regimen[up]` reads 0.582717 untrimmed, then 0.583696, 0.585435 and 0.586227 at `q = 0.99`,
  0.95 and 0.9 (`trim34f.txt`). The patch does not reach `SDR`, which reads its own factors, and the
  fix covers both. The `ratio_trim` docstrings and `longitudinal-tmle.md`'s trim passage say the trim
  now acts at a continuous node, and the release note says so (6).
- **The sweep.** On a fit with an MTP plan, `longitudinal_truncation_curve(result, bounds)` reads
  `bounds` as `ratio_trim` quantiles in (0, 1). The default grid is 0.9, 0.95, 0.975, 0.99 and
  0.999, plus the fit's own value (`None`, no trim, when it has none). Each quantile is replayed
  on the stored mechanism with `trim_ratios` and the targeting re-run, with no nuisance refit. The
  fitted row must reproduce the fit (`_fitted_replay_matches`), a check that now has something to
  compare. A quantile whose `Q_q` is zero is refused with `trim_ratios`' text when given explicitly
  and left out of the default grid. Each row reports the trimmed share, and a row with a positive
  share carries the `trimmed_ratio_plugin` status (no interval), as a fit with that trim does. The
  per-node entries include the retention factor (`ratio_trim.py:183-191`), so on a censored MTP fit
  the one sweep covers censoring too.
- **Where it refuses.** The point `g(W)` axis on a policy fit with an empty propensity (above), and
  the longitudinal curve on an MTP fit from an engine that refuses `ratio_trim=`. Each reason names
  what is missing and the alternative.

W15 checks that every curve that runs moves when a bound binds, and W16 checks the trim (4.1).

## 4. Tests

A test-side law module `tests/mtp_density_tails_law.py` holds laws G, T, C, S, B and U (closed-form
`r0`, EIF, truth by quadrature), the oracle hazard, the correct and wrong outcome regressions, and
the shipped grid and histogram as a study-local reference reading. It shares no code with `src/`.

### 4.1 Witnesses (`tests/unit/test_density_reconstruction.py`, new; fast tier)

| id | witness | measured (rev 3) | mutation that must fail |
| --- | --- | --- | --- |
| W1 | IC gap falls with n. Oracle hazard, correct Q, seeds 0-4 at 2,000 and at 20,000 per law (the `ictm.py` seeds). G: the 2,000 median is at most 0.10, each 20,000 gap is at most 0.05, and the 20,000 median is at most 0.6 times the 2,000 median. C: the two bounds only (its fall at five seeds is 0.63, too close to 0.6 for a fixed-seed test; the study gates it at 80 and 30 draws). T: the 2,000 median is at most 0.05 and each 20,000 gap at most 0.02 | G 0.043; at most 0.018; ratio 0.33. C 0.027; at most 0.022 (fall 0.63). T 0.034; at most 0.0095 (`ictm_r3n.jsonl`) | equal-mass grid restored; histogram restored. Each fails at least one clause, and the design of the test records which. The shipped reading gives G 0.36, then 0.42 and 0.61, and C 2.6 |
| W2 | Tail weight at the maximum. Exact masses into a `ConditionalDensity`, five seeds. G at 20,000: the median over seeds of `r_n/r0` at the largest dose is at least 0.4, and `r_n != 1` there. G at 2,000: the median of `r_n/r0` over the top 1% is in [0.8, 1.25] for every seed. C and S: the top-1% clause on the main component | G at 20,000: median 0.645 (0.62 to 0.72), `r_n` 5.1 to 9.1. Top 1% at 2,000: G 0.86 to 1.03, C 0.88 to 1.04, S 0.95 to 1.02 (`witness5.jsonl`) | equal-mass grid; histogram on the rev 3 grid; shipped (`r_n = 1`) |
| W3a | Segment masses: `mass_between` over each segment equals its `sum p_b` to 1e-12, and the two end bins of a multi-bin segment keep the same multiple of their `p_b` (the segment's rescale factor) to 1e-9; a 16-node Gauss-Legendre rule per piece (breaks at edges and centres) matches `mass_between` on every bin to 1e-9 relative. Input: smooth random log levels (a random walk with steps of at most 1 per bin) with an empty bin, a floored bin and a one-bin segment | segment masses 2e-16; end-bin ratios agree to 9e-12; quadrature 4e-14, 22 passes (`w3gl.py`). On raw Dirichlet probabilities over widths differing 50-fold the fixed point needed 779 passes, so W3a does not use them | no rescale; second-secant end bins (end-bin ratios differ by a factor of 21, `RREAD_END=second`) |
| W3b | Exponential exactness on unequal widths (edges `0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4`, slope -1.3), every point of every bin, to 1e-12 relative; and the same edges at slope -16 (`|s w|` up to 21) with the floor set to 0, to 1e-11 within the pass cap. At slope -16 with the shipped floor, the bins with mass below `1e-10` read `p_b / w_b` | slope -1.3: 2e-15 in 24 passes; steep case with floor 0: 4e-14 in 117 passes (rev 2's end rule: 14 and 27 passes; `t_w3b2.py`) | uncorrected knots (0.22 at slope -1.3); a 4-pass cap (5.6e-4) |
| W3c | No new extremum: inside a segment, `log g^` between two centres lies between the two knots | exact | per-bin unlimited secant slopes with bin-mass preservation |
| W3d | Segments: a support bin flanked by empty bins reads `p_b / w_b` everywhere in the bin; an isolated outer bin likewise; a bin with `p_b = 1e-12` beside ordinary bins breaks only its own row | exact | empty bins treated as ordinary bins; the floor removed |
| W3e | One representation: `_lookup` equals `density_at`, and `_lookup_mean * length = mass_between` | exact | a histogram `_lookup` |
| W3f | `MixedDensity.mass_between` equals the closed form on a partial bin inside a multi-bin segment | exact | linear share |
| W3g | The pass cap (review 3, finding 7): raw Dirichlet levels over widths differing 50-fold, which need more than 200 passes; at the cap `_lookup`, `density_at` and `mass_between` agree, segment masses hold to 1e-12, and `DensityDiagnostics.density_reading_passes` and `density_reading_capped_rows` record the passes and the capped rows | needed 779 passes; at the cap segment masses within 9e-16, and the evaluated reading integrates to the closed-form bin masses within 4e-13 with a 200-node rule (16 nodes err by 3e-3 on these steep levels; `w3gl.py`) | capped rows not counted; knots recomputed past the cap by one reader only |
| W4a | Grid on G at (n, K) = (200, 20), (2,000, 26), (2,000, 320), (20,000, 55): every core edge present; every non-gap split bin holds at least `min(20, m)` rows of its stretch; `B` within the bounds of 2.5 | G: n = 200, `B` = 20; 2,000, `B` = 38, min 20 rows; `K` = 320, `B` = 320; 20,000, `B` = 92, min 24 rows (`gridcheck4.jsonl`) | dropping the floor; letting the floor remove a core edge (fails at `K` = 320) |
| W4b | Robust cap, at n = 20,000 only (review 2, finding 6): adding one dose at `c + 25` changes the count of bins starting between the 99th percentile and the clean maximum by at most one | 6 to 7, 7 to 7, 6 to 6 (`outlier5.jsonl`, 3 seeds) | range-based `h`: 5 to 2, 5 to 3, 4 to 2 |
| W4c | Gap bins: on law C at 20,000 no non-gap bin spans the empty stretch between the main tail and the far component; on law G at 20,000, seeds 0-4 of `t_g4.py`, no bin holds fewer than 5 rows | C: one gap bin in every draw; G: smallest bin 20 rows in seeds 0-4 | gap rule removed (the probe's bin [6.7, 20.0]); the relative test removed (rev 2's rule leaves 9 bins of 1 to 4 rows in seeds 0-4) |
| W4d | Explicit `edges=` used verbatim; whole-sample edges identical across folds | contract | |
| W4e | The preflight and its advice read the refined `B` | | preflight on `n_bins` |
| W4f | The thin-stretch factor (rev 3.5; design review, finding 2). (a) 20,000 Gaussian quantiles with the largest moved up so that the top empty run is `r` times the span of the 20 rows below it, and the mirror image at the bottom: at `r` = 1.5 and 2.5 the outer bin holds at least 20 rows; at `r` = 3.5 and 5 the moved dose is alone in its bin. (b) Law G at 20,000 on the seed of the review's draw 11 (`stream_seed(STUDY, "review_gappos", "G", 20000, 11)`), oracle hazard, correct Q: the top bin holds at least 20 rows and the IC gap is at most 0.08 | (a) 20 and 25 rows at `r` = 1.5 and 2.5; one row at 3.5 and 5; the same at the bottom (`w4f.txt`). (b) 26 rows, gap 0.0612 (`m2run.py`) | (i) factor 1 restored (the `b053ebca` rule): (a) one row at `r` = 1.5 and 2.5, (b) a one-row top bin and gap 0.1206. (ii) Thin stretches never cut: at `r` = 3.5 and 5 the moved dose joins a bin of 24 rows (`w4f.txt`) |
| W5 | The vector collapse path on `discrete_law_vector_density`, with a multi-bin segment, equals the closed-form integral | exact | a point read at the bin centre times the overlap |
| W6 | Remainder with wrong Q: law G, n = 8,000, fixed seed, oracle masses: `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)` within ±0.3 | mean 0.066, SD 0.028 over 8 draws (`drproxy5.jsonl`) | shipped: -2.1 (mean of 8 draws) |
| W7 | `LTMLE` and `SDR` one-node MTPs read the same ratio array as the point fit; after the rebase onto #646, so does a one-node hazard-walk MTP's loss weight | identity | |
| W8 | `flat_fraction`: 1 on a grid where a sub-bin shift lands in flat bins; 0 on law G's exact masses with the rev 3 reading | exact | `crossing_fraction` semantics |
| W9a | Covariate-dependent support, exact masses through the package's hazard clip, five seeds of law U at 2,000 with the declared support: the smallest `g^/g0` over the rows' own doses is at least 0.85, the median absolute log error at most 0.002, and the ratio error at most 0.02 | min 0.92 to 0.95, median log error 0.00066 to 0.00085, ratio error 0.0053 to 0.012 (`bnd_r4.jsonl`) | no row-wise break (rev 2's reading: min `6.8e-10`, ratio error up to `2.2e7`); declared support ignored (min 0.039, ratio error 0.068 to 0.36) |
| W9b | The same on law B at 2,000 (five seeds) and at `oracle_bins` (`K` = 320, three seeds) | min 0.92 and 0.96; ratio error at most 0.011 and 0.0033 | no row-wise break (min `1.3e-8` at the default count); declared support ignored (min 0.17) |
| W9c | A straddling bin read over its supported part: an exponential law that stops at `u` inside a bin is read exactly to 1e-12 on its support and as zero beyond it | 2e-14 on the support, 0 beyond (`w3r3.py`) | the bin read over its full width (0.52) |
| W9d | `ic_gap` on law U, oracle hazard with the declared support, seeds 0-4 at 2,000 and 0-1 at 20,000: the 2,000 median at most 0.04 and each 20,000 gap at most 0.03 | 0.019; 0.0064 and 0.0080 (`ictmb_n.jsonl`) | declared support ignored (0.085; 0.053 and 0.144) |
| W9e | A mixed dose with a declared covariate-dependent support (review 3, finding 3): law B with an atom at 0 (the shape of `mtp-boundaries`' `sample_b_atom`), exact masses for the continuous part through `fit_mixed_density`; the continuous part's smallest `g^/g0` over the rows' own doses is at least 0.85 and it reads zero above each row's `u` | contract on the `fit_mixed_density` path; the continuous part is the W9b case | support not passed to the continuous part's fit (the W9b mutation, min 0.17) |
| W10 | Occupancy travels with the edges: an SDR fit with `fit_rows=` on a grid with an isolated one-row bin that the fold's own rows do not reach; the fold density and the out-of-fold density read identical values at the fold's held-out rows | identity | occupancy computed from the fit rows |
| W11a | The classifier's policy steps (3.6), at n = 2,000 with an explicit `LogisticRegression` learner, seeds 0-4, on five laws: T (`Shift(1, cap=4.5)`, support `[-2, 4.5]`); Gcap (law G, `Shift(1, cap=3.30)`, the 0.9 quantile, a cap inside the support); Bp2 (law B, `ModifiedPolicy` p2 with the per-row knee `u(h) - 1`, declared support); Gneg (law G, `Shift(-1)`, a downward shift on an unbounded dose); Tneg (law T, a `ModifiedPolicy` that moves doses at or above -1 down by 1 and holds the rest, declared support; review 3.1, nit 1). With the steps the median ratio error is at most 0.75 times the median without them on T, Gcap and Bp2, and within 10% of it on Gneg. On Tneg the median bias over rows above `4.5 - 1` (the empty top region) is at most 0.05 with the steps. Each mutation raises the median by at least 1.3 times on its named law, or on Tneg the top-region bias to at least 0.15 | with steps against without: T 0.0425 against 0.0795 (0.53), Gcap 0.080 against 0.316 (0.25), Bp2 0.039 against 0.079 (0.49), Gneg 0.0261 against 0.0260 (1.00) (`clf4.jsonl`); Tneg top-region bias 0.000 with steps, 0.209 without (`clf5.jsonl`; 0.1 to 0.2 s per fit) | image indicators removed: Gcap 3.4 times (T 1.5); identity indicators removed: T 1.8, Gcap 1.8, Bp2 2.0 times; support bound dropped: T 1.5 times, and Tneg top-region bias 0.222 (`logitdrop_*`); rev 3's dose-only steps (bottom `1{x < min A + 1}` and the held region typed on the dose, with a pooled knee on Bp2; review 3.1, finding 9): Gcap 3.4 times (0.270), Bp2 1.87 times (0.0726) (`clf5.jsonl`, `logitrev3`) |
| W11b | Contracts on the bounds and folds (review 3.1, findings 3 and 9). (i) With `by_fold=`, fold `f`'s classifier trains and predicts with the columns of fold `f`'s own cap. (ii) Without a declared support, fold `f`'s bounds equal the minimum and maximum of the observed dose over fold `f`'s fitted training rows. (iii) On a two-node continuous law with a censoring draw after node 1 and no declared support (a fixture built on longitudinal-mtp's continuous law), a node's bounds come from the at-risk training rows and never read the filler 0 | contract | (ii) bounds over the whole sample; (iii) bounds over every training row: each changes the columns and fails |
| W11c | The column contract: a generic learner receives `[A, atoms, steps, H]`, with the retained step columns equal to `_policy_steps`' output; a learner with `policy_steps = "omit"` receives a design byte-identical to `steps=None`, checked on law P at `tau = 3` with `mtp_pricing_common.QuadraticLogistic` and `OracleRatio` and on the refuter band's `QuadraticLogistic` | contract | the attribute ignored: the received design differs from the `steps=None` design. `QuadraticLogistic` would not raise, because the two added columns keep the width even (review 3.1, finding 7) |
| W11d | The longitudinal steps (review 3.1, finding 4): on longitudinal-mtp's continuous law at `tau = 2` with its capped `up` plans, and on law P at `tau = 2` with `price_up` (knee pieces), a generic `LogisticRegression` classifier, seeds 0-4. At each node the columns passed to the learner equal the lowered map's indicators on that node's history frame and fold plans, and the steps' and no-steps' median node-ratio errors are recorded in the PR 4 handoff | contract; the error comparison is reported, not gated, because no longitudinal probe has measured it | image indicators removed at node 2: the columns differ and the contract fails |
| W11e | Degenerate columns (review 3.1, finding 8): a `Piecewise` whose pieces cover the line (its `uncovered` column is zero) and a `ModifiedPolicy` with an identity piece `[0, 0]` on a declared atom at 0. The zero column and the duplicate of the atom indicator are dropped, and the fit equals the fit without them | contract | columns kept: the design differs from the expected one |
| W12 | Speed (review 3, finding 6): law G at n = 20,000, oracle hazard. The knots of each density instance are computed once in the point fit (the instance counter reads 1 after both branch calls); the point fit takes at most 30 s on the runner; a saved result's pickle holds no memo | probe fit 2.0 to 4.9 s (median 3.3, three processes sharing the machine), 57 s without the memo; shipped 0.17 s (`ictm_r3n.jsonl`) | memo removed (fails the count, and the wall bound at 57 s) |
| W13 | The resolution table (3.7; review 3.1, finding 2): one row per estimator class with `ratio=None`, each on a continuous dose or node and on a discrete one: point `TMLE` with policies (classifier); `TMLE` with a declared mechanism (density); point CTMLE, DR-TMLE, adaptive IPTW and IPSI through `CausalStudy` (density, no refusal); `LTMLE`, `SDR`, the sequential and iterated-mean fits and `survival_model="hazard"` (classifier); `SurvivalCTMLE` and `SurvivalDRTMLE` (density, no refusal); `SequentialGComputation` (classifier), `SequentialIPW` and `ParametricGFormula` (density); dose-response and the continuous MSM (density); a fit with `density_bins=30`, and one with a `bin_design = "index"` learner (density, with that reason recorded); the study route through `ModelSpec(ratio=None)` for each method; a band-rank placebo `refute` of a `ratio=None` fit on a declared-band dose, whose refits run on the route recorded on the original result. The resolved route and its reason are on the result | contract | resolution that always returns `"classifier"`: refused on the survival subclasses, on `SequentialIPW` and beside a declared mechanism, and the `density_bins` and `bin_design` rows differ |
| W14 | The cluster warning (3.7; review 3.1, finding 5): it fires on law C at 20,000 for seeds 0-4; it stays silent on G and T at 2,000 and 20,000 for seeds 0-4; its count on S at 2,000 over seeds 0-19 is at most 2; at a longitudinal node it reads only the at-risk doses | the rev 3 grid with `min_rows = 3`: C 20 of 20 draws at 20,000; G and T 0 of 80; S 1 of 40 (`clusters.json`, `clusters2.json`) | the gap rule disabled: silent on C. The eager helper (rev 2's absolute gap test, `min_rows = 1`): fires on G in 7 of 20 draws at 2,000 and 14 of 20 at 20,000, so it fails the silent clause on G |
| W15 | Every operation on an MTP fit under every route (3.8; Eric's requirement, rev 3.3), parametrized over kind x route x operation. Kinds come from one builder module, `tests/unit/_mtp_route_kinds.py` (`MTP_ROUTE_KINDS`, names `mtp/<shape>/<route>`): a capped shift on `make_shift_dose(300, 0)`; a banded `ModifiedPolicy` with a declared row-specific `Support`, for the band-rank placebo; a two-node longitudinal fit with continuous nodes; a capped shift on a dose whose declared `dose_atoms` hold every observed and shifted dose, where the sensitivity rows' policy axis answers. Each is fitted under `ratio=None`, `"density"` and `"classifier"`, in sample, with explicit linear learners. Operations are enumerated from the code, not listed by hand: every row of `assessment_capabilities(result)` and of the sensitivity facade (called with the arguments each row waits on), each default `refute` test plus the band-rank placebo, `score_check`, `nuisance_diagnostics`, `correction_check`, `truncation_curve` or `longitudinal_truncation_curve`, and every public function of `cleverly.plotting` that takes a result. Each case must either run or raise `CapabilityError` or `MethodConfigurationError` carrying a `Refusal` with a non-empty reason, and the capability row's `available` must agree with the outcome. Route checks: every refit of a `refute`, `benchmark` or `simulated_confounding` call reads the route recorded on the result (a spy on `classifier_ratio` and `fit_conditional_density`). Truncation checks (review 3.3, finding 1): every truncation curve that runs on an MTP kind reports, per bound, the share of rows or entries the bound moved; at least one grid bound has a positive share; each bound with a positive share moves the estimate by more than 1e-8; and the fitted row equals the fit's estimate to 1e-10. The point `g(W)` axis on a policy fit with an empty propensity raises the `policy_ratio` refusal. Representer check (review 3.3, finding 6): on the all-atom kind, the `riesz_representer` of `omitted_confounding` equals the policy's clever covariate built from `nuisance.policies` times the observed-outcome indicator, to 1e-12, on each route that fits the kind | contract; twelve fits of 300 rows with linear learners, seconds each | (i) refit forced to the other route: the route spy fails; (ii) one operation patched to raise a bare `ValueError`: the stated-reason check fails; (iii) a row patched to read `available` while its call refuses: the agreement check fails; (iv) the `policy_ratio` rule removed: the point `g(W)` curve runs with a zero moved share at every bound and fails the positive-share check; (v) the shipped trim composition restored: the longitudinal sweep trims 10% of the entries with the estimate unchanged and fails the moves check (`trim34e.txt`); (vi) a constant representer: the representer check fails |
| W16 | `ratio_trim=` reaches a continuous node (3.8; review 3.3, finding 1). On longitudinal-mtp's continuous law at n = 600 with `LinearRegression` and `LogisticRegression` learners, for `LTMLE` in sample, `SDR` at 2 folds and `survival_model="hazard"`, on both routes, at `ratio_trim=0.9`: (a) the trimmed share is at least 0.05; (b) on every row where `g_bounds`' lower bound does not bind, the clever covariate at each node equals the running product of `min(r, Q_q)` (`RatioTrim.cumulative`) to 1e-12; (c) `ey_regimen[up]` differs from the untrimmed fit's by more than 1e-4. A static two-node plan with a binding trim gives bit-identical estimates before and after the fix (`G56`'s design) | shipped: trimmed share 0.10, every estimate identical to 6 decimals on `LTMLE` and `SDR`, both routes (`trim34e.txt`). Candidate patch on `LTMLE`: 0.582717 untrimmed, 0.586227 at 0.9 (`trim34f.txt`) | the shipped composition (`g_bounds`' upper bound applied to the implied mechanism): (b) and (c) fail on every engine and route |

**W15 and the coming gates.** Two gates are not on `main` yet. Fix-14's
`tests/unit/test_sweep_coverage.py` is on `origin/claude/project-thread-1i60xq` (`86ebf497`). It
asks every capability row about every kind in `tests/unit/_capability_sweep_support.py:KINDS`
(`Kind(fit, must_run, refits)`), and lists `family:mtp` in `UNSWEPT` with owner Fix-15. Fix-13's
plot matrix, which that module's docstring names `tests/unit/test_plotting_result_matrix.py`, is on
no branch. So W15 is designed neutrally. Its builders live in `_mtp_route_kinds.py` as plain
zero-argument fit functions with a name and a `must_run` set, which is the shape `Kind` takes. When
Fix-14 lands first, PR 5 registers each builder as a `KINDS` entry, its row loop is replaced by the
sweep's `problems()`, and the `family:mtp` entry leaves `UNSWEPT` in agreement with Fix-15's owner.
When Fix-13 lands, the plot cases register in its matrix and leave W15. Until then W15 runs its own
loops. Either way W15 keeps the route checks, which neither gate makes.

W1 and W9d cost about 30 s per run with the probe's reading and memo (seven 20,000-row fits at 2 to 5 s).

### 4.2 Rewritten and updated tests

- `tests/unit/test_density_bins_consistency.py`: the tail error shrinks with n on the rev 3 grid and
  reading. Keep the fixed-20 mutation, and add the equal-mass and range-cap mutations.
- `tests/unit/test_density.py`: remove the constant-within-a-bin test (100) and the crossing tests
  (196-209); W3 and W8 replace them.
- `tests/unit/test_vector_density_route.py` 1012 and 1033, `tests/e2e/test_oracle_shift.py` 278,
  and `tests/unit/test_vector_density_mutations.py` b1: re-derive from the reading or move the law
  onto a flanked grid. Never loosen a tolerance.
- The fixture tests of 3.5 pass unchanged in tolerance after the fixture edit.
- `tests/unit/test_rm18_comparator_density_diagnostic.py`: regenerate the diagnostic's committed
  rows (`tests/diagnostics/rm18_comparator_density/run.py`, about 4 CPU-hours per its README), and
  update its `crossing_fraction` stub (`run.py:69-96`) and README.
- `tests/studies/oracle_density_bins.py` 1-15: restate the docstring (2.5).
- Dose-response quadrature (review 2, finding 9): on a law whose density is exponential on each
  bin's halves, the curve's rule with the centres as breaks matches the closed form to 1e-10, and
  with the edges alone it does not.
- PR 4: the classifier-route unit tests that fix a design width (`test_density_ratio*.py`) gain
  the step columns.

### 4.3 Checks before handoff

Fast suite, `ruff`, `mypy`, `nox -s docs`, the prose procedure for every doc change, and
`tests/unit/test_study_provenance.py` for the new study.

## 5. Studies

### 5.1 New registered study `mtp-density-tails` (point TMLE, gated)

Laws G, T, C, S, B and U come from `tests/mtp_density_tails_law.py`. Unless stated otherwise, cells
use the oracle hazard at the default core count, the correct outcome regression, and no
cross-fitting. On B and U the fit declares `Support(0, u(W))` and the policy is the row-capped
shift of 1 (`DELTA = 1.0`; design review, finding 9). Primaries run at n = 2,000, the study record's one n. The gap sizes and the DR size
are property-only sizes, as X70's `ic_gap` cells are. Every family and every control has its own
seed stream. The truths are the design test's quadrature values (design review, finding 10): G 0.762500,
T 0.801801, C 0.710994, S 0.612500, B -0.407387 and U -0.270793, and S's `EFFICIENCY_SD` is its
quadrature value 2.376. The module's Monte Carlo values sat up to 2.2 Monte Carlo SEs away on B and
U, and S's SD was 6.6% high through the infinite fourth moment below (`out_truth_quad.txt`,
`truth_indep.py`). The truth test asserts the module values equal the quadrature to 1e-5, in place
of its 5-MC-SE tolerance.

| family | laws (gated) | n | R per law | rule | control, own seeds, and the clause it must fail |
| --- | --- | --- | --- | --- | --- |
| primary | G, T, C, S, B, U | 2,000 | 1,000 | reported | none |
| `ic_gap` | G, T, C, B, U gated; S reported | 2,000 and 20,000 | 80 and 30 | median at 20,000 at most 0.6 x median at 2,000; median at 2,000 at most 0.10 (G, C), 0.05 (T), 0.04 (B, U); each 20,000 gap at most 0.10 (G, C), 0.04 (T), 0.03 (B, U). The 20,000 clause's pass probability comes from the tail pilot (below) | (i) pre-fix reading (equal-mass grid, histogram, same masses and `Q*`, study-local). G: must fail the fall clause and the 2,000 bound. T: must fail the 2,000 bound only (its shipped fall is 0.45). C, B and U: must fail the 2,000 bound and the 20,000 clause. (ii) On B and U, the declared support ignored by the reading (floor only): must fail the 20,000 clause. (iii) On B and U, no row-wise break (rev 2's reading): must fail the 2,000 bound (probe medians `1.2e4` on U and 17 on B) |
| `interval_calibration` | G, T, C gated; S, B, U reported | 2,000 | 3,200 | SE-ratio 99% bootstrap interval inside [0.93, 1.07]; coverage in [0.92, 0.98] | on G, own cell `control_density_G` (1,000 draws, own stream): the shrunken SE x 0.70 and the noise control each fail the SE-ratio clause |
| `interval_calibration` (DR arms) | G, T gated | 8,000 | 3,200 | as calibration, wrong Q (OLS on `[1, A, W1, W2]`), oracle density | (a) both wrong (density ignoring W1), R = 1,000: as built, mean z +1.96 on G and +1.82 on T, coverage 0.467 and 0.550 (60 draws each), must fail coverage. (b) wrong Q with the pre-fix reading (one-step, study-local), R = 1,000: mean z -1.60 on G, coverage 0.620 (300 draws), must fail coverage (`dr_controls.py`). On T the pre-fix remainder is -0.015 SE, so (b) runs on G only |
| `interval_calibration`, classifier route | G, T gated; S reported (below) | 2,000 | 3,200 | as calibration, on the default route PR 5 resolves (the classifier, default stack, cross-fitted, with the steps of 3.6) and the correct Q | on G, own cell `control_classifier_G` (1,000 draws, own stream): the shrunken SE x 0.70 and the noise control each fail the SE-ratio clause |
| `interval_calibration`, longitudinal default route | `LTMLE`, `SDR` gated | 2,000 | 3,200 | as calibration, on longitudinal-mtp's continuous law (`tau = 2`, its four plans, `TRUTH["mtp_continuous"]`), cross-fitted at 5 folds, the study's primary outcome learners, and the default route PR 5 resolves at a continuous node (the classifier, default stack, per-node steps). The gated estimand is `ate_regimen[up vs natural]`; the other six are reported | on `LTMLE`, own cell `control_LTMLE` (1,000 draws, own stream), read on `ate_regimen[up vs natural]`: the shrunken SE x 0.70 and the noise control each fail the SE-ratio clause |
| `cluster_warning` | C at 20,000; G and T at 2,000 and 20,000 | as `ic_gap` | the `ic_gap` draws | `isolated_dose_clusters(A, min_rows=3)` (3.7) finds a cluster in at least 26 of the 30 C draws, and in at most 6 of the 220 G and T draws | (i) the helper with its gap rule disabled (every bin read as occupied): must fail the C clause. (ii) An eager helper, rev 2's absolute gap test with `min_rows = 1`: must fail the G and T clause |
| reported | | | | declared readings below | |

**Controls on their own seeds** (design review, finding 6). As built, the shrunken-SE and noise
controls on G, `G_classifier` and `LTMLE` were derived from the positive arm's rows
(`calibration_controls`), against `guide/studies.md:102`. The coordinator decided to comply. Each of
the three arms gets a control stream of 1,000 draws on its own seeds (`control_density_G`,
`control_classifier_G`, `control_LTMLE`), fitted exactly as the positive. The shrunken control
multiplies those fits' SEs by 0.70, and the noise control adds noise from its own `efficiency_noise`
stream to their estimates; the two controls of an arm share the control fits, and neither reads a
positive draw.

The verdict reads the SE-ratio clause only (`property_verdicts.py:1284-1287`, `SE_CONTROL_SIDES`),
so each control must fail that clause; rev 3.4's "fails both clauses" was wrong. The controls cost
1,000 x (0.12 + 53.09 + 121.33) s, 48.5 CPU-h at the smoke's times. The noise control is detected
only while the arm's empirical SD is below the 0.99-power bound, about 1.5 x `SD(D0)/sqrt(n)` at 1,000 control draws (design review, finding 12),
so `TestThePilot` reads each pilot's empirical SD against that bound for G, `G_classifier` and
`LTMLE`.

DR is not gated on C. With exact masses and the wrong Q, rev 3's remainder is 0.34, 0.70 and 0.48 SE at 2,000,
8,000 and 32,000 (`drproxy5.jsonl`). The far component sits where OLS misses `Q0` by tens of units,
so any ratio error there is amplified. It is reported.

The classifier route is the default from PR 5 on (3.7), so its calibration is gated, not reported
(Eric's decision of 2026-11-14; review 3's flip section). Its DR cells are reported (below): with a
learned ratio and a wrong `Q`, the remainder is linear in the ratio error, so the route claims
consistency and not interval calibration (2.2; review 3.1, finding 1). Rev 3.1 gated them at 8,000
on the reasoning that T's slow error fall would favour the larger n. That had the scaling backwards:
a slowly falling ratio error times `sqrt(n)` gives a remainder that is level or growing in SE units.
It also matched them to density DR cells that use the oracle density, which no learned route can
match at any n. Calibration is not gated on C:
the classifier cannot place the far component (Table 3: ratio error 0.73 at 2,000 against boosting's 0.27), and that law is where the warning of 3.7
tells the user to pin `ratio="density"`. The `cluster_warning` cell gates that warning instead. It
reads only the doses of the `ic_gap` draws, so it adds no fits. Its rates come from `clusters.py`
over 20 draws per law and size: the warning fired on C in 15 of 20 draws at 2,000 and in all 20 at
20,000, and never on G or T. The C clause is read at 20,000 only, because at 2,000 the far
component holds 1 to 6 rows and the 3-row minimum misses it in 5 of 20 draws.

**Classifier calibration on S is reported** (design review, finding 3). On S, `A = c + 1.5 t_5` and
`Q0` holds an `a^2` term, so the influence curve has tail index 2.5 and an infinite fourth moment.
The at-target formula assumes the SE ratio has SD `1/sqrt(2R)`. On S an oracle one-step under
perfect calibration has SD 0.0206 at R = 3,200 against 0.0125, and 73 of 80 simulated studies pass
(`s_tails.py`). More draws do not repair this: the empirical SD of an estimate with infinite fourth
moment converges at about `R^-0.2`, so SD 0.0125 would take about `(0.0206/0.0125)^5`, 12 times the
draws, about 530 CPU-h.

No robust reading is standard for this rule. A ratio of median-based or trimmed scales measures a
different functional from the SD that the SE estimates, and adopting one for the one arm that fails
the normal sizing would make that test easier to pass. So the arm is reported with its cells, seeds
and pilot unchanged, and it reads the same SE ratio and coverage without a rule; a reading outside
the band is diagnosed and reported. No normal-tailed law replaces it. Classifier G (unbounded) and T
(bounded, capped) carry the gated claim, and S stays the heavy-tailed reported case, as it is for
the density route's calibration and `ic_gap`.

Reported cells, each with its declared reading:

- `ic_gap` on law S with the oracle hazard, and `Scale(1.25)` on law G: report the gaps; no rule.
- **Boosting** (default-library settings, cross-fitted) at 2,000 (20 draws per law) and 20,000
  (10 draws on G, T, C and S), rev 3 and the pre-fix representation on the same draws. Declared
  readings: on G and C the median ratio error falls by at least a third from 2,000 to 20,000.
  **Tail reading** (review 2, finding 3; thresholds unchanged): at 2,000 at most 10% of draws
  exceed a ratio error of 1.0 and none exceeds 3.0; at 20,000 at most 10% exceed 0.5. Its pass
  probabilities are computed in the design test (below, Table 5b) and are low: the probe has
  breaches on T and B, and zero-count clauses at 10 to 60 probe draws cannot show a rare tail is
  rare. The T and B cells are therefore declared **at risk** now (review 3, finding 2). Every
  breaching draw, on any law, is diagnosed on its cached fit with `hgbdiag2.py`'s three marks
  (1.2): the exact bin probabilities on the same grid read at most 0.15; the five worst rows carry
  at least half the squared error; and at the worst row the fitted log probability of the bin of
  `A` is at least 2 below the exact one, or that of the bin of `A - delta` at least 2 above it. A
  breach with all three is reported as a learner limitation, with the docs line of 6 on the default
  booster. A breach without them is a defect suspect, diagnosed before any rerun. In the probe all
  5 draws above 1.0 carry the signature. Two guards come with the routing (review 3.1, finding 10).
  First, a ceiling: if the number of 2,000 draws above 1.0 exceeds the 0.95 predictive quantile of
  Table 5b's posterior for that law, the grid choice is reopened for that law, whatever the signature
  says. The ceilings are frozen at the probe's values, out of 20 draws: G 3, T 6, C 2, S 2, B 8 and
  U 4 (`tailpp.py`, from probe counts that predate every pilot draw; design review, finding 1). They
  are the module constant `BOOSTER_CEILINGS` in the pilot module, committed before any
  `boosting_*`, `stacked_*` or `learned_*` label runs, and `reported_readings` (below) compares
  each law's count of 2,000 draws above 1.0 with it, so the guard can fire. They apply to the
  20-draw booster cells, `boosting_<law>_n2000` and the boosters of `learned_B` and `learned_U`;
  the 5-draw stacked cells read the tail reading and the routing without a ceiling. The design test
  no longer asserts a tail-reading pass probability of at least 0.5: the reading is reported, and a
  breach-heavy pilot routes its breaches by the signature. Second, a control: the design test runs the three
  marks once on breaches made by a deliberately broken reading, occupancy taken from the wrong sample
  on the out-of-fold path. At least one mark must fail on those breaches, or the signature is not
  declared. The control fits the booster, not the pooled logistic, and first asserts that each of its draws
  breaches, with a ratio error above 1.0 (design review, finding 13).
- **Default stacked density** (`treatment_learner=None`) at 2,000, 5 draws per law on G, T, C and
  S, rev 3 reading and histogram on the same fits. The tail reading of boosting at 2,000 applies,
  and a breach is routed the same way. 20,000 is not run: one fit at 2,000 costs 820 to 2,520 s.
  The smoke's draws took 1,322 s on G and 1,257 s on T. The review's profile gives about 5,300 s on C
  and 10,000 s on S, about 80% of it in `LogisticRegressionCV(saga, l1)` (`stacked_profile.py`).
  The cells are budgeted at 1.8, 1.7, 7 and 14 CPU-h for 5 draws, 24.5 in all, and run with 4 jobs.
  The library and the lasso settings stay, since the cells measure the default learner (design
  review, finding 14).
- **Logistic learners** (pooled and per-bin slope) at 2,000 and 20,000: reported without a rule.
  They are misspecified, and Table 2 shows the refined grid can raise their error.
- **Laws B and U with learned hazards** (boosting and pooled logistic, 20 draws at 2,000), read
  with the declared support and with it ignored. Declared reading: with the support, the median
  ratio error is below the pre-fix reading's and no more than 10% above the support-ignored reading's,
  and boosting's tail reading applies, with the signature routing above (B is at risk); without it,
  the error is reported. This is the measured case
  for telling users to declare a covariate-dependent support (6).
- **The classifier route** on G, T, C and S at 2,000 (20 draws) and 20,000 (10 draws), and on
  Gcap and Bp2 (Table 3c) at 2,000 (20 draws), the default stack with and without the policy steps
  of 3.6 (PR 4). Declared readings: on T with the steps the median ratio error at 20,000 is at most
  0.8 times its 2,000 median, and without them it is at least 0.9 times (the stall of Table 3b; the
  probe measured 0.66 and 1.09); on Gcap and Bp2 the steps cut the 2,000 median by at least a
  quarter (probe: 0.45 and 0.66 times); on G, C and S at 2,000 the steps change the median
  by at most 10%. At 20,000 the steps run on T and G only, which is what the budget below counts.
- **The classifier route's DR cells** (review 3.1, finding 1): G and T at 2,000, 400 draws each, the
  default stack with the steps, cross-fitted, and the wrong `Q` (OLS on `[1, A, W1, W2]`). Reported
  readings: the bias in SE units, the remainder proxy `sqrt(n) E_n[(r_n - r0)(Q0 - Q_ols)] / SD(D0)`
  and coverage. Declared reading: on G the mean remainder lies within 0.2 SE of zero; on T it is
  negative, about 0.3 to 0.5 SE (probe: -0.10 SE on G over 4 draws, -0.39 on T over 6), with coverage
  near 0.93. A T coverage below 0.90 is reported with its remainder; it is not a red cell and not
  rerun. The both-wrong contrast (Q as above, classifier without W1, 400 draws on G) has a TMLE-limit
  bias of about 1.09 SE at 2,000 and coverage near 0.81, and shows what a ratio that misses a
  confounder does.
- The longitudinal default route is gated from rev 3.3 on (table above; 8, item 6). Rev 3.2's
  reported cells and their declared reading are replaced by the gated `interval_calibration` cells
  and their red-cell reading.

**Every reported reading is read by code** (design review, finding 7).
`reported_readings(pilot_rows, property_rows)` in `tests/studies/mtp_density_tails_pilot.py`
computes each declared reading above from the committed rows. It covers the booster's median falls
and tail reading per law, with the count against `BOOSTER_CEILINGS`, and the three-mark routing of
every breach as a learner limitation or a defect suspect. It also covers the stacked tail reading,
the B and U support readings, the classifier steps readings, the classifier DR bias, remainder and
coverage readings, and the reported calibration rows (density S, B and U, classifier S, and the six
reported longitudinal estimands). The pilot writes the three marks as columns of each breaching draw
(`mark_exact`, `mark_top5`, `mark_logp`, computed from the fit before it is discarded), so the
routing needs no cached fit. A fast test recomputes `reported_readings` from the committed
`pilot.csv.gz` and `properties.csv` and compares it with the committed `readings.json`, which the
evidence page cites.

**Gated estimands** (review 3.3, finding 2). A point fit of this study reports one estimand, its
law's policy mean, and each point arm gates it. A longitudinal fit reports seven: four
`ey_regimen` and three `ate_regimen` (`trim34.txt`). Each longitudinal arm gates one,
`ate_regimen[up vs natural]`. `up` is `Shift(0.5, cap=5.5)` at both nodes, so the steps act at each
node. The natural-course plan's ratio is one, so the contrast's ratio term is the shift's. The other six estimands are reported with the
same SE-ratio and coverage readings and no rule. A reported estimand outside the band is diagnosed
and reported, not a red row. Gating `scale at 2` as well would test a second map class, which the
default-route claim does not need; the point arms already gate capped and uncapped shifts.

**Pass probabilities, computed in the design test.** There are nine gated calibration-type arms:
density calibration on G, T and C, density DR on G and T, classifier calibration on G and T, and
the longitudinal default route on `LTMLE` and `SDR` (S's classifier arm is reported, above). Each
gates one estimand with two clauses, so the calibration family holds nine SE-ratio clauses and nine
coverage clauses.
The pilots hold 400 draws per arm, which leaves the predictive SD of an arm's SE ratio near
`1/sqrt(800) = 0.035`, half the 0.07 band. So the arm-pooled predictive rule cannot size the
family, and the plan uses the fallback of `guide/studies.md` (Sizing; review 3.1, finding 12). Each
arm is sized at target, where it passes with probability `2 Phi(0.07 sqrt(2R) - 2.576) - 1`, and
the family product must be at least 0.95. At R = 2,800 an arm passes with 0.9922 and the nine with
0.932. At R = 3,200 an arm's SE-ratio clause passes with 0.9975, and its coverage clause, at SD 0.0039
inside a band of plus or minus 0.03, fails with probability below 1e-13. So the eighteen clauses pass
with 0.978, above 0.95, and every arm runs at 3,200. Had each longitudinal arm gated all seven
estimands, the 21 SE-ratio clauses would pass with 0.949 at 3,200 and 0.984 at 3,600. If
the longitudinal pilots are large enough for the arm-pooled predictive rule, the design test uses it
instead; with 400-draw pilots they are not. The
design test implements the fallback with the extension rule below. The classifier arms are the likely ones to need an
extension, since their IC gap is 0.055 on T, and so are the longitudinal arms, whose classifier
error no probe has measured. Coverage at R = 3,200 has SD 0.0039.

**The extension rule** (design review, finding 5). The design test applies it to each gated
calibration-type arm. The plug-in pass probability at R = 3,200 is
`Phi((1.07 - r) sqrt(2R) - 2.576) - Phi((0.93 - r) sqrt(2R) + 2.576)` at the pooled pilot's SE ratio
`r`, times the coverage clause's, which is 1 to 1e-13 near 0.95. It reaches 0.90 only for `r` in
[0.978, 1.022].

1. Extend: while the plug-in is below 0.90, add 400 draws on the arm's pilot stream and pool them.
2. Stop at the first of three outcomes. Clear: the plug-in reaches 0.90. Confirmed departure: the
   pooled pilot's 99% bootstrap interval of the SE ratio excludes 1, or its 99% coverage interval
   excludes 0.95. Cap: three extensions, 1,600 draws in all.
3. A confirmed departure is a defect suspect, diagnosed before the declaration. An arm at the cap
   without a departure is diagnosed the same way. If no defect is found it runs at 3,200, and its
   plug-in pass probability, not the at-target 0.9975, enters the family and whole-study figures.

For a calibrated arm the rule extends 0.91 times on average, at least once with probability 0.525,
and up to the cap with 0.135. It ends clear with probability 0.897, at a departure with 0.026 and at
the cap with 0.076. At a true SE ratio of 0.98 those are 0.743, 0.097 and 0.159, and at 0.96 they are
0.416, 0.379 and 0.206 (`extend35.py`, 200,000 runs each). The 95% quantile of extensions is 3 in
each case, so the reserve is the cap: 3 x 400 draws on classifier G and T, `LTMLE` and `SDR`, or
3 x (5.9 + 6.5 + 13.4 + 28.0) = 161.4 CPU-h at the smoke's times, of which about 49 is the expected
spend. The density arms' extensions cost seconds. `test_each_calibration_arm_passes_with_090_or_is_extended`
implements the rule from the pooled pilot rows. `test_the_seeds_are_distinct` checks every stream at
its full count, with three extensions per pilot label and the new control, tail and dose streams,
in about 20 s (design review, nit 16).

The `cluster_warning` clauses are binomial in the draws. At rev 3.2's probe rates (Jeffreys
posterior, as Table 5b), at least 26 of 30 C draws warn with probability 0.977, and at most 6 of 220
G and T draws warn with 0.961. Rev 3.5 reads them from dose pilots instead (below), which give
0.99999 and 1.0. The disabled-gap control finds no cluster, so it fails the C clause with
probability 1. The eager control warned on 21 of the 80 probe draws of G and T
(`clusters2.json`), so it passes the G and T clause with probability 4e-9; the design test checks
this from the pilot's doses.

The controls fail with high probability. The shrunken-SE control fails with probability 1 to
machine precision. As built, the density DR controls read coverage 0.467 and 0.550 (mean z +1.96 and
+1.82), and 0.620 for the pre-fix remainder (mean z -1.60; design review, finding 11). Any bias above
0.85 SE gives power of at least 0.999 at R = 1,000 (`passprob.py`). The design test computes each
from the exact law, with the TMLE-limit bias. Its pre-fix check bounds the bias by the lower 95%
limit over 100 draws (20 before; each costs 0.02 s), which keeps clear of its 0.85 floor at a bias of
1.3.

For `ic_gap`, the pilot (80 and 30 draws per law on the `diagnostic` stream) fixes the pass
probability of each clause, and the design test requires at least 0.90 per gated law. From the rev 3
probe (`icgate4.py` on `ictm_r3n.jsonl` and `ictmb_n.jsonl`), the planned counts give, for the fall,
the 2,000 bound and the 20,000 clause (the 20,000 column is superseded by the tail pilot below):

- G: 1.0, 1.0 and 0.998;
- T: 1.0, 1.0 and 0.982;
- C: 1.0, 1.0 and 1.0;
- B: 1.0, 1.0 and 0.999;
- U: 1.0, 1.0 and 1.0 (0.9999).

At a fall rule of 0.5 the fall clause would pass with 0.999 on G and 0.962 on C.

**The 20,000 tail pilot** (design review, finding 2). The 20,000 clause reads the largest of 30
gaps, so its pass probability rests on a rare-event rate, which neither 30 pilot draws nor a
lognormal fitted to them can show. The review's draw 11 sat far beyond any lognormal fitted to the
other draws. Rev 3.4's lognormal figures (0.980 on G, 0.936 on T, 0.999 on C, 0.987 on B and 0.996
on U predictive; `gate_pred.py`) are withdrawn. A new pilot label per gated law,
`ic_gap_tail_<law>_n20000`, fits 3,000 oracle-hazard draws at 20,000 on its own stream and counts the
gaps above the law's bound.

The design test gives the clause the Jeffreys beta-binomial probability of no exceedance in 30
draws, from `k` of 3,000: 0.995 at `k = 0`, 0.985 at 1, 0.975 at 2 and 0.966 at 3 (`passprob35.py`).
Each gated law must reach 0.90; below that, the law's tail is a defect suspect, diagnosed before the
declaration. The pilots cost 3,000 x (2.25 + 1.31 + 1.27 + 2.27 + 2.58) s, 8.1 CPU-h. With the grid
fix of 2.5 the probes read no exceedance: G 0 of 435 (largest 0.083), C 0 of 60 (0.033), T 0 of 60
(0.025 against 0.04), B 0 of 60 (0.014 against 0.03) and U 0 of 60 (0.013 against 0.03; `m2run.py`).

C's fall clause, re-read with the fix, is 0.411 over 520 draws at 2,000 and 60 at 20,000 (0.398 on
the `b053ebca` grid). By resampling it passes with 1.000 at the declared 80 and 30 draws, and with
0.997 at the review's 40 and 15, whose 0.528 was a small-sample reading (`fall.py`). G's fall is
0.360 over 300 and 300 draws and passes with 1.000. The design test reads both from the pilot's 80
and 30 draws, and the 2,000 bounds likewise.

Each control fails its named clause with probability 1 to four decimals. On B the support-ignored control passes the fall clause with probability 0.75 and the 2,000 bound with 0.0001, and never passes the 20,000 clause, which is why that is its named clause. The rev 2 reading's 2,000 medians are `1.2e4` (U) and 17 (B); that control is not run at 20,000.
The counts stay at 80 and 30 for the 20,000 bound and because the fits are cheap.

**Every gated clause together** (review 3.3, finding 2; design review, finding 4). The design test
computes the whole-study designed pass from the pilot and states it in its output and in
`regenerate.py`'s declaration. It is the product of the calibration family (at target, or at the
plug-in for an arm that ended at the cap), each gated law's three `ic_gap` clauses and the two
`cluster_warning` clauses. At the planned sizes, with no exceedance in the tail pilots, it is
0.978 (nine arms) x 0.975 (five laws at 0.995) x 1.0 (falls and 2,000 bounds) x 1.0 (clusters) =
**0.954** predictive, and 0.978 plug-in. One exceedance on each of two laws gives 0.935.

The review's indicative 0.56 came from G's 20,000 tail (0.74), S's arm (0.91) and C's fall (0.917).
The grid fix, the S decision and the larger samples remove all three. The declared floors are 0.90
per gated `ic_gap` law and per calibration arm, 0.85 for the `ic_gap` family (the design test's
`family >= 0.85`, now stated; design review, nit 18) and 0.90 for the whole study. A pilot that
reads below a floor is diagnosed before the declaration: sizing may change, a threshold may not.

No count is raised. After the fix every non-calibration clause passes with at least 0.995 at its
declared count (the 20,000 clause at no tail exceedance). A larger 20,000 count would lower the
per-draw clause, which reads the largest gap. The guide forbids buying replications after a red;
sizing before the declaration is what it asks for (Sizing).

**Dose pilots for the cluster clauses.** The cluster cells read doses only, so their pilots are
cheap. `cluster_C_n20000`, `cluster_G_n2000`, `cluster_G_n20000`, `cluster_T_n2000` and
`cluster_T_n20000` each draw 3,000 dose samples on their own stream and run
`isolated_dose_clusters(A, min_rows=3)`, about 2 CPU-h in all. With the fix the probe reads C in 299
of 300 draws at 20,000, and G and T in 0 of 2,600 (`clus35.py`). So the C clause passes with 0.99999
and the G-and-T clause with 1.0 to six decimals (`passprob35.py`). The design test reads the
disabled-gap and eager controls on the same doses.

**Table 5b. Pass probabilities of the learned-hazard tail readings** (review 3, finding 2;
`tailpp.py`). For a clause "at most `c` of `m` draws exceed `t`", the probe's `k` of `M` draws above
`t` give a Jeffreys posterior on the exceedance rate, and the clause passes with the beta-binomial
probability of at most `c` exceedances in `m` draws. Boosting, rev 3 design:

| clause | G | T | C | S | B | U |
| --- | --- | --- | --- | --- | --- | --- |
| 2,000, at most 2 of 20 above 1.0: probe count | 2/60 | 2/20 | 0/20 | 0/30 | 1/10 | 0/10 |
| pass probability (plug-in at `k/M`) | 0.931 (0.972) | **0.597** (0.677) | 0.955 (1.0) | 0.979 (1.0) | **0.555** (0.677) | 0.878 (1.0) |
| 2,000, none of 20 above 3.0: probe count | 0/60 | 0/20 | 0/20 | 0/30 | 0/10 | 0/10 |
| pass probability | 0.866 | 0.709 | 0.709 | 0.776 | 0.582 | 0.582 |
| 20,000, at most 1 of 10 above 0.5: probe count | 0/2 | 0/2 | 0/2 | 0/2 | not run | not run |
| pass probability | 0.617 | 0.617 | 0.617 | 0.617 | | |

The 20,000 probe draws read 0.116 and 0.138 on G, 0.098 and 0.088 on T, 0.125 and 0.103 on C, and
0.070 and 0.074 on S (`hgb20k*.jsonl`), all far below 0.5, but two draws bound the exceedance rate
only loosely, hence 0.617. Zero-count clauses read below 0.9 for the same reason: 10 to 60 probe
draws cannot show that a rare tail is rare.

The family of these clauses passes with probability about 0.004 predictive, and 0.45 for the
2,000 clauses at the plug-in rates. That is why the tail reading
routes breaches by the misfit signature rather than reading every breach as a defect suspect. The
design test recomputes the table from the study's own pilot draws.

**Red-cell reading, declared before the run.** A red `ic_gap` row on G, T, C, B or U, and a red
`cluster_warning` row (`C_n_20000` or `GT__pooled`), is a defect suspect (design review, findings 4
and 15). It is diagnosed before any rerun: the design test's chance of that red is stated, the red
draws are re-read with the exact-mass harness, and paired fits on fresh seeds test the suspected
cause. A red `GT__pooled` row is diagnosed on each warning draw's doses. A genuine defect is fixed,
and the study reruns under a fresh declaration that records what changed. When the diagnosis finds
no defect, the row stays red in the committed artifacts and is not rerun.

The guide's finite-sample route to `reporting` with an owner exists for calibration rows only. Such
a row reaches it only if the coordinator records in `guide/decisions.md` that the route extends to
non-calibration rows (finding 4(c)); until then that law's grid row does not claim the clause. No
margin, law, budget or cell changes to make a row pass. A
calibration or DR row is a finite-sample red only when three things hold: its SE-ratio 99% interval
contains 1, its coverage is consistent with 0.95, and the diagnosis finds no defect. It then goes
to `reporting` with an owner row. A control that passes the clause it must fail is a design bug and
blocks the declaration.

**Budget (4-core cloud runner).** Per-fit times measured with the rev 3 probe implementation
(`ictm_r3n.jsonl`, `ictmb_n.jsonl`, `hgb2k.jsonl`, `hgb20k.jsonl`, `sl2k.jsonl`, `clf_*.jsonl`
`sec` fields):

- oracle hazard: 0.1 to 0.15 s at 2,000 and 1.0 to 8.6 s at 20,000 (law medians 1.2 to 4.9, three
  processes sharing the machine); budgeted at 1 s at 2,000, 3 s at 8,000 and 5 s at 20,000 with the
  IC computations;
- boosting: 16 to 31 s at 2,000 on the rev 3 grid (law means, contended), and 858 and 862 s for two
  fits at 20,000 on G, against 690 to 1,600 s on rev 2's grid and 310 s on the equal-mass grid; budgeted at
  25 s and 1,200 s;
- logistic learners: under 1 s at 2,000 and 30 to 80 s at 20,000;
- default stacked density: 822 to 2,521 s at 2,000 (one fit per law, `sl2k.jsonl`);
- classifier: 65 to 70 s at 2,000 with the default stack; with the steps, means of 90.3 s on G,
  79.4 s on S and 107 s on T (`clf_other2k.jsonl`, `clf_T2k.jsonl`); at 20,000 591 to 646 s with
  the default stack (4 fits) and 1,098 to 1,114 s with the steps (5 fits, contended). The gated and
  DR classifier cells run with the steps and are budgeted at those means (review 3.1, finding 6);
- longitudinal default route: timed with two step columns appended to every one-column dose block
  of the classifier's stack, as the capped shift's lowered map gives them (`ltime2.py`; PR 4 is not
  in the `0ffb28e5` code, so the probe patches the columns in). `LTMLE` took 109.7 and 110.6 s and
  `SDR` 223.6 s, against 125.6 and 240.2 s without the steps (`ltime.py`). Each was one run with two
  processes sharing the machine, so the pair cannot show the steps' cost (review 3.3, finding 4).
  Until the pilot re-times with PR 4's real steps, the cells are budgeted at the point stack's step
  factor, 1.65 times (T, 10 fits each), applied to the measured times: 181.8 s for `LTMLE` and
  368.9 s for `SDR`. That is the larger reading, and the design test rebudgets from the pilot.

Rev 3.5 rebudgets from the smoke of the built study (`study-cells.md`; one process per fit, 3
processes on 4 vCPU, PR 4's real steps). Its per-fit times are below the plan's: classifier 53.09 s on
G, 60.91 s on T and 49.98 s on S against 90.3, 107 and 79.4 s; `LTMLE` 121.33 s and `SDR` 244.49 s
against the 1.65-times step-factor figures of 181.8 and 368.9 s. The design test still rebudgets from
the pilot's times.

| part | CPU-h |
| --- | --- |
| primaries, density calibration and DR with their own controls, `ic_gap`, `cluster_warning` (smoke) | 2.8 |
| own-seed controls: `control_density_G`, `control_classifier_G`, `control_LTMLE`, 1,000 draws each | 48.5 |
| classifier calibration G and T, 3,200 x (53.09 + 60.91) s | 101.3 |
| classifier calibration S, reported, 3,200 x 49.98 s | 44.4 |
| reported classifier DR at 2,000: G, T and the both-wrong G, 400 draws each | 21.7 |
| longitudinal `LTMLE`, 3,200 x 121.33 s | 107.8 |
| longitudinal `SDR`, 3,200 x 244.49 s | 217.3 |
| declared run | 543.8 |
| pilot labels at the smoke's times, without `stacked_C` and `stacked_S` | 87.7 |
| `stacked_C` and `stacked_S`, 5 draws each (the review's profile) | 21.0 |
| 20,000 tail pilots, 5 laws x 3,000 draws | 8.1 |
| cluster dose pilots, 5 x 3,000 dose samples | 2.0 |
| extension reserve, the cap: 3 x 400 draws on classifier G and T, `LTMLE` and `SDR` | 161.4 |
| pilots and reserve | 280.2 |
| total | 824.0 |
| with a 25% margin | **1,030** |

Against rev 3.4's 1,089.7 (1,362 with margin), the declared run falls from 904.8 to 543.8 at the
smoke's times, and the pilots and reserve rise from 184.9 to 280.2, mostly from the reserve at the
cap. The reserve is held, not spent: the expected extension cost is about 49.

**Runner split** (design review, finding 8). A part must finish inside one cloud runner's 24 h on
its 4 cores (96 CPU-h), and is planned at 20 h (80 CPU-h) or less. `RUNNER_PARTS` gains the
classifier, classifier DR and control streams beside the longitudinal ones, so each runs as a
`--parts DIR --streams ... --replicates a:b` part whose checkpoints the declared run reuses. Draws
checkpoint one by one and each replicate has its own seed, so a split changes no draw. At the smoke's
times:

| part | streams and replicates | CPU-h | hours on 4 cores |
| --- | --- | --- | --- |
| P1 | `classifier_G` 0:3200 | 47.2 | 11.8 |
| P2 | `classifier_T` 0:3200 | 54.1 | 13.5 |
| P3 | `classifier_S` 0:3200 | 44.4 | 11.1 |
| P4 | `classifier_dr_G`, `classifier_dr_T`, `classifier_dr_G_both_wrong`, `control_density_G` and `control_classifier_G` | 36.4 | 9.1 |
| P5 and P6 | `longitudinal_LTMLE` 0:1600 and 1600:3200 | 53.9 each | 13.5 |
| P7 | `control_LTMLE` 0:1000 | 33.7 | 8.4 |
| P8 to P11 | `longitudinal_SDR` in four ranges of 800 | 54.3 each | 13.6 |
| assembly | the declared run: the parts' checkpoints, then the density, DR, `ic_gap` and `cluster_warning` cells | 2.8 | under 1 at 16 jobs |

The longest part is an `SDR` part at 13.6 h, which leaves about 6 h for the smoke's two-draw timing
to be low. If the pilot's times make a part longer than 20 h, it splits further by replicate range.
The assembly run suits the local queue: it costs under 3 CPU-h, needs every part's checkpoints copied
in, and must start from the committed declaration. Every part's brief and the assembly brief pin the
declaration SHA (design review 3, N3). The assembly run cannot tell which code wrote a checkpoint, so
its brief checks each runner's reported SHA against the declaration before it copies that part's
checkpoints, and stops on a mismatch. The eleven heavy parts go to the cloud, because the
local queue already carries the 365.5 CPU-h of R-reference regenerations on the critical path (7).
Among the pilots, the cheap labels (density, DR, `ic_gap`, the tail and dose pilots, logistic and
boosting at 2,000; about 11 CPU-h) suit the local queue or one cloud runner. `calibration_SDR` with
its three extensions at the cap (112 CPU-h) runs as two cloud parts.

### 5.2 Validation grid and evidence

New validation-grid rows cover the point-MTP density route on laws G, T, C, B and U, and the point
classifier route as the default (calibration on G and T, and the cluster warning; S's calibration is a
reported row), and the
longitudinal default route (calibration on `LTMLE` and `SDR`). The classifier DR cells are reported
rows, and the grid says so. A new evidence page, `docs/technical-reference/method-evidence/mtp-density-tails.md`, gives the laws, cells,
controls and verdicts, the theorem coverage of 2.1, the conditional rate statement of 2.6, and the
reported learned-hazard and classifier cells with their declared readings.

### 5.3 Existing registered studies the change moves (regenerate once, last)

Every study below is regenerated once, on the final branch code, and lands in the one
cleverly-tmle PR with the code (7; review 3.3, finding 3, decided by the coordinator). "PR 3" names
that regeneration stage; it is no longer a separate PR.

Every study whose fits read a binned density moves through the reading. It also moves through the
grid where it uses the default or `bin_edges`: studies that pass `edges_of` at `oracle_bins` get the
rev 3 grid at that core count, because `bin_edges` changes. Studies whose fits declare a
covariate-dependent support (`mtp-boundaries`, `mtp-pricing`) move through the declared-support
reading as well, which is where review 2's blocker would have struck them. PR 4 moves every
classifier-route fit on a dose of one column whose learner takes the policy-step columns. A learner
with `policy_steps = "omit"` (3.6) sees the pre-PR-4 design, and its cells do not move, which W11c
checks byte for byte. Those are the study learners that read the design by width or build the
breaks by hand: mtp-pricing's `QuadraticLogistic` (the screened classifier) and `OracleRatio` cells,
Fix-5's `pricing_learned_*_tau5` and `up_learned_classifier_tau5` cells (`QuadraticLogistic`),
X77's `mtp-pricing-censored`, the refuter band's own `QuadraticLogistic`, and the `OracleLogOdds`
property cells of `policy-point-mtp` and `longitudinal-mtp`. A `DummyClassifier(strategy="prior")`
control reads no feature and does not move either. Re-read against the corrected design of 3.6
(review 3, finding 1), the cells that move and the shapes whose columns they gain are:
- `mtp-boundaries`' classifier cells on a generic learner (p2's per-row knee, p1's `Scale`, the
  declared support's bound);
- `mtp-tuning`'s boosted classifier cells (a `DoseQuantile` cap inside the support, resolved per
  fold);
- mtp-pricing's `classifier_split` pair on the depth-4 boosted classifier (knee pieces with UP and
  DOWN maps, so a top bound column on the DOWN piece);
- `hazard-mtp`'s logistic `gaussian_classifier` and `gaussian_crossfit` cells.
Before the correction, all but the shift cells would have gained only a bottom step.

The budgets below are the studies' own pre-fix figures. The measured cost factors on top:

- boosting fits cost 1.6 to 2.7 times as much on the refined grid at 2,000 and 2.1 to 5.2 times at
  20,000, per draw (rev 2's grid; the rev 3 grid has cheaper fits than rev 2's grid at 2,000: G 30.5 against 47.9 s, S 17.0 against 20.4 s, C 16.4 against 17.4 s per draw, in the same runs). The logistic learners pay 1.8 to 12
  times at 20,000, on fits of seconds;
- the reading itself, with the memo of 3.1: an oracle-hazard point fit at 20,000 costs 2.0 to 4.9 s (median 3.3, three processes sharing the machine)
  against 0.17 s shipped, and W12 caps it at 8 s;
- PR 4 adds one column per piece of the lowered map (two for a capped shift or a two-piece
  `ModifiedPolicy`) to a stack whose cost is dominated by its tree members; the probe's classifier
  fits cost 90 to 110 s with the steps against 65 to 70 s without at 2,000 (`clf_T2k.jsonl`,
  `clf_other2k.jsonl`), and 70 to 124 s with the steps against 69 to 89 s without on Gcap and Bp2 (`clf4.jsonl`, `clf4b.jsonl`).

**The default flip (PR 5): which cells move route** (review 3.1, finding 4). PR 5 changes the route
of a fit that sets no `ratio=`, passes no `density_bins`, uses no `bin_design` learner, and
evaluates policies on a continuous or vector dose (3.7). An audit of the regenerated studies at
`0ffb28e5` finds no registered cell in that position:

- `longitudinal-mtp`, `policy-point-mtp`, `mtp-boundaries`, `mtp-tuning` and `vector-mtp`: each
  study's fit helper defaults to `ratio="density"` and passes it (`canonical_longitudinal_mtp.py:391`,
  `canonical_policy_point_mtp.py:418`, `canonical_mtp_boundaries.py:307`,
  `canonical_mtp_tuning.py:237`, `canonical_vector_mtp.py:572, 607`). Their classifier cells set
  `ratio="classifier"` (`longitudinal_mtp_properties.py:234`, `policy_point_mtp_properties.py:518`,
  `mtp_boundaries_properties.py:313`, `mtp_tuning_properties.py:136`, `canonical_vector_mtp.py:658`);
- `mtp-pricing` defaults to `ratio="classifier"` (`canonical_mtp_pricing.py:274`), and
  `refuter_calibration_band` and `hazard-mtp` set the route per cell (#646
  `canonical_hazard_mtp.py:98-100`);
- `shift-policies` (`canonical_shift_policies.py:221`, `shift_policy_properties.py:109`), the MTP
  scenarios of `longitudinal-sdr` (`canonical_longitudinal_sdr.py:460`, and the `mtp_fit` of
  `longitudinal_sdr_properties.py`), `support_cases.py`'s T21 and T22, and `ovb_limit_coverage`'s
  O5 (`ovb_limit_coverage.py:301`) pass `density_bins`, so they resolve to the density route;
- dose-response, the continuous MSM and fits on a declared mechanism
  (`canonical_point_survival_policies.py:251`) resolve to the density route by rule;
- Fix-5's `mtp-policy-variance` and X77's `mtp-pricing-censored` are not on `0ffb28e5`; their plans
  name each cell's route.

So no regenerated cell changes estimator route, none needs a re-sizing pilot or a design review for
a new route, and no pin is needed for the studies' results. The guard against an audit miss is
mechanical: the resolved route and its reason are recorded on every result (3.7), and PR 5 adds to
each regenerated study's design test an assertion that each cell's recorded route is the route its
row names. A cell that would move fails that assertion before the study is queued (7); it then gets
`ratio=` pinned, or a pilot and a design-review line for the classifier route, decided in PR 5's
review. The longitudinal default route therefore draws no evidence from the regenerations. Its
evidence is new: 5.1's gated `LTMLE` and `SDR` calibration cells and W11d.

Each study is re-timed under PR 1, PR 4 for its classifier cells and PR 5 for its moved route
before it is queued, and the queue entry carries the re-measured figure. That re-timing is the
budget.

| study | why it moves | pre-fix budget (CPU-h) | source |
| --- | --- | --- | --- |
| `vector-mtp` | density cells (`T33.density`, `T34`). Its classifier cells do not move: vector treatments are outside PR 4 (3.6) | 124 | `canonical_vector_mtp.py:160-215` |
| `mtp-boundaries` | `G10.*` density cells on law B with a declared covariate-dependent support; classifier-route property cells (`mtp_boundaries_properties.py:313`) | 70 | study `BUDGET` |
| `mtp-pricing` | learned density (`G40`, `SplineHazard` with exact zeros outside the declared support) and oracle-hazard cells; the canonical scenarios default to the classifier route with `OracleRatio` (`canonical_mtp_pricing.py:274, 289`) and the `*_learned_classifier_*` property cells use the screened `QuadraticLogistic`; both opt out of PR 4's steps and do not move through it, while the `classifier_split` pair on the depth-4 boosted classifier does | 148 | study `BUDGET` |
| `mtp-tuning` | oracle density at `oracle_bins`; classifier-route cells (`mtp_tuning_properties.py:90, 135`) | 26 | study `BUDGET` |
| `mtp-policy-variance` (Fix-5) | the law-B density-route cells (the `p5` calibration twins, 13.7, and any law-B primary or default-pseudo-learner cells left on `ratio="density"`: at most `sdr_default_pseudo` 5.7 and the primary twins 9.0). The learned-classifier cells `pricing_learned_*_tau5` and the `up_learned_classifier_tau5` twin use the screened `QuadraticLogistic`, which opts out of PR 4's steps (3.6), and cells on `OracleRatio` do the same, so none of them moves | at most 28.4 | `rows/Fix-5/plan.md` 6.5 |
| `dose-response` | `density_at` at fixed doses, quadrature with the centres as breaks | 50 | evidence page |
| `dose-response-npcausal` | Python side only | 3 | evidence page 256 |
| `policy-point-mtp` | `T22`; classifier-route property cells (`policy_point_mtp_properties.py:518`) | 4 | rev 1 timing, primary 0.34 to 0.40 s |
| `longitudinal-mtp` | `G10` continuous scenarios; classifier-route property cells (`longitudinal_mtp_properties.py:234`) | 6 | rev 1 timing |
| `longitudinal-sdr` | continuous SDR scenarios | 5 | rev 1 timing |
| `shift-policies` | `T21`, RM18 comparator row | 4 | rev 1 timing |
| `stratified-incremental-msm` | continuous MSM dose cells | 1.5 | rev 1 timing |
| `refuter_calibration_band` | does not move. It is the one registered study the band-rank placebo feeds (3.7). Its cells fit `ratio="classifier"` with its own `QuadraticLogistic`, which already adds the policy's knees on the declared band (`refuter_calibration_band.py:483-534, 560, 573`) and sets `policy_steps = "omit"` in PR 4 (3.6). W11c checks the design is unchanged; if a later choice gives it the package's columns, it is re-timed then | 0 | |
| `mtp-pricing-censored` (X77, on the branch since the merge with main; law P with a censoring draw after each price node, LTMLE and SDR, `tau = 3`, n = 2,400) | its cells use `OracleRatio` and the screened `QuadraticLogistic`, both with `policy_steps = "omit"`, and set `ratio="classifier"`, so neither PR 1 nor PR 4 nor PR 5 moves them. The merge also changed `_bound_reaches_a_factor` on censored panels, so the one-draw check must run: replicate 0 of each scenario is refitted and must match the registered `estimate`, `std_error` and `initial_estimate` to 1e-12, and the design-test route assertion of 5.3 applies. Run on the merged tree (rev 3.6, design review 3): both scenarios match exactly; only main's interval moves the limits, which main's screen already records. It reruns once on the final code; only a mismatch queues the study, at its own figure | at most 10, only on a mismatch | X77's declared 5 to 10 CPU-h |
| `mtp-density-tails` (new, 5.1) | registration needs its row in `tests/canonical/asymmetric-audit-screen.csv` in the same commit (`test_the_screen_lists_every_registered_study_once`); the study is born under the shipped intervals, so the row reads current with nothing to refit | 0 | design review 3, (6) 1 |
| RM18 comparator density diagnostic | **run on the first stage's code (7).** It is the one study test PR 1 moves: PR 1's implementation reads it off by 6.2e-4, so the fast suite fails until its committed rows are regenerated. A declared run of `tests/diagnostics/rm18_comparator_density/run.py` on the row branch regenerates them; then its registered-excess pin in `test_rm18_comparator_density_diagnostic.py` and the roadmap's values 0.064762 and 0.043925 are updated to the regenerated rows | 4 | its README; PR 1's implementation review |
| `hazard-mtp` (X70 part (c), cleverly-tmle #646; support rows `G61`) | through PR 1, the density cells: `G61.density` on the truncated dose (`gaussian_density`, gated) and the reported `untruncated_density` rows (800 replicates). Through PR 4, the classifier cells (`gaussian_classifier`, `gaussian_crossfit`) on a one-column dose. The hazard path reads both routes' ratios from `sequential.py`'s `RegimenFit`. The declared run regenerates the whole study (`regenerate.py` takes only `--jobs` and `--fresh`) | at most 42.9 | #646 `run.log`: 9,655 s wall on 16 cores |

The recorded figures total **526.8 CPU-h** at pre-fix rates, or 659 with a 25% margin, before the
learned-hazard factor, counting `mtp-pricing-censored`'s 10 as if its check failed. As an
illustration only, if `mtp-pricing` and `vector-mtp` paid the worst boosting factor at 20,000 in
full, the total would be 526.8 + 4.2 x (148 + 124) = 1,669 CPU-h. That figure is not a bound: `mtp-pricing`'s learned density
is a spline logistic, whose factor is the logistic learners', and the reading's own cost is left out
(review 2, finding 8). The per-study re-timing is the budget. `ovb_limit_coverage` does not move: it
declares every dose an atom and fits no continuous density. The `ipsi`, `ltmle` and `sdr` repeated
property studies name a boosting *classifier* as a learner, not the classifier ratio route, and do
not move. After the `shift-policies` regeneration, re-read the RM18 owner row (`docs/roadmap.md`
510) and close it if the gap closes.

**Asymmetric-interval screen bookkeeping** (main's PR 3; design review 3, (6) 1). Each regenerated
study (`vector-mtp`, `mtp-boundaries`, `mtp-pricing`, `mtp-tuning`, `mtp-policy-variance`,
`dose-response`, `policy-point-mtp`, `longitudinal-mtp`, `longitudinal-sdr`, `shift-policies`,
`stratified-incremental-msm`, `hazard-mtp`) replaces rows that its `tests/canonical/asymmetric-refit/`
records replay. In the commit that lands its regenerated artifacts, each study therefore gets a
`CURRENT` entry ("regenerated under the shipped intervals, Fix-9") and its screen row refreshed from
the new artifacts. Without both, the refit-record test and the screen tests fail. `mtp-density-tails`
gets its screen row at registration (table above).

**Band-rerun bookkeeping** (2026-11-20, coordinator's choice of option 1, guarded). Three
regenerated studies are planned studies of the band wave (`tests/canonical/band-rerun-plan.json`):
`dose-response`, `canonical-stratified-incremental-msm` (Q6) and `longitudinal-mtp` (Q7). A full
regeneration replaces the baseline or composite that the plan and `band-rerun-decision.json`
describe, so three `test_band_rerun.py` tests fail (one-unit install state, the plan's baseline
hash, the decision's band reading). Local commit `f0b1ad94` on `fix9/landing` (on the landing base:
`58538bfa` plus the `dose-response` result commit `465bea19`; unpushed until the landing PR is
assembled) adds `band_rerun.REGENERATED` (slug, run commit, reason) and `WAVE_INSTALL_COMMIT`
(`1fcb07ee`, the Wave 2 install). `installed_state` reads a listed study `regenerated`, and the plan
check and the decision check pass over it, only while its committed manifest has no `composite`,
no `generation_mode`, a clean tree at the listed commit, and that commit descends from
`1fcb07ee`; otherwise it raises or reports. A mutation test turns a composite, the band-rerun mode,
an older run and an unclean tree each into a failure (and a deliberate removal of the composite
check fails it). The plan, its hash and the decision are unchanged. CI's test job checks out
shallow, so there the ancestry is not read and the listed commit is held to the manifest alone;
`test_every_regenerated_study_descends_from_the_wave_install` reads it where history exists and
skips in a shallow checkout. As Q6 and Q7 land, each adds its entry to `REGENERATED` with its run
commit (`58538bfa`) in the commit that merges its artifacts.

**Landing bookkeeping per regenerated study.** In the commit that merges a study's artifacts:
1. its `CURRENT` entry and refreshed screen row (above);
2. `python -m tests.studies.evidence.document --slug <slug>` (tables, quoted values, red-cell
   ledger), then the validation-grid row's headline numbers by hand;
3. prose the generator does not write, through the docs procedure (prose check, docs build);
4. its `REGENERATED` entry if it is a band-wave planned study (`dose-response`, Q6, Q7);
5. a logit `interval-audit.parquet`, where one exists, retired as the regenerations brief says
   (`mtp-pricing`).

For `dose-response` (G1, `465bea19`; reading in `probes/regen-dose-response/`, accepted
2026-11-20): `CURRENT` "regenerated under the shipped intervals (Fix-9)" and the refreshed screen
row (trial: `test_asymmetric_audit` 42/42; the `REPLAY_CAUSES` entry stays, a unit test reads it);
the generator's 29 accuracy and 11 property lines, `max_standardized_bias` 0.0308 -> 0.0302,
`min_coverage` 0.9215 -> 0.9207; the validation-grid row "worst standardized bias 0.0302, lowest
coverage 0.9207" (counts 27/27 and 7/7 unchanged); `docs/technical-reference/dose-response.md`
192-194 (stratified pair: Kish size 136, all but 3 of 4,000 fits unlabelled, coverage 0.921, SE
ratio 0.96; tail pair 0.922 unlabelled, 0.948 labelled) and 254 (0.9207, 0.030); `docs/roadmap.md`
X95 1747-1748 (the same pair-support numbers); `method-evidence/dose-response.md` 35, where "32 at
n = 4,000" is now the core before the outer bins are refined (49 bins on replicate 0); its
`REGENERATED` entry (already in `f0b1ad94`). No red-cell ledger entry and no interval audit.
**PR text, restart note:** the declared run restarted once in its property phase; the resumed run
reused the cached Python phase and 9,702 property checkpoints under the same resume key
(`47e098e10bd5`: the same commit, clean tree and library versions), and its `run.log` covers only
the resumed segment (00:24:34 to 00:42:33 on 2026-11-20, 1,078.6 s). The first segment's start and
wall time come from the runner's report.

For `shift-policies` (K1, `09fe39c5`; reading in `probes/regen-shift-policies/`): properties
21/21 and performance 10/10 on both sides, no flip; the one verdict change is the paired
`ate_policy[+0.25 vs natural course]` row, inconclusive -> equivalent (calibration excess bound
0.064762 -> 0.012462, resolution 0.043925 -> 0.009881), all movement from Fix-9's density (a
refit at origin/main reproduces main's rows, 58538bfa the regenerated ones, lmtp rows
untouched). Bookkeeping: `CURRENT` "regenerated under the shipped intervals (Fix-9)" and the
screen row now `current`; the generator's 12 accuracy, 9 agreement and 23 property lines,
`paired_tests_passed` 4 -> 5, `max_margin_utilization` 0.2745 -> 0.1918 (bias 0.0564 and coverage
0.9437 unchanged); the evidence page's intro and the RM18 history moved from Limits to the
agreement section (eight limits); the validation-grid row "5/5 paired ... pass", "eight declared
limits; reporting, not gated". Not a band-wave study, so no `REGENERATED` entry (confirmed:
absent from `band-rerun-plan.json`). No interval audit. 320 core bins are not refined at n = 2,000
(replicates 0-2), so the page's "320 bins" stays. The regenerated manifest declares the failure bounds
(`failure_bound`), so the page's summary table gains the four `margin:*failure*` rows (0.01, 8
allowed per side); `test_method_evidence` refused the page without them.
For RM18 CD (K2, `55f922bd`): the pin in `test_rm18_comparator_density_diagnostic.py` is
(0.012462, 0.009881); reading `unresolved` (Cb's D 0.0724 -> 0.0005, D_Cb - D_L covers 0). The
owner `RM18-comparator-density` retires on the d91a8c51 and fa3f1c82 precedents: its `CLAIMS`
entry, the support-disposition owner and T21 row, `MEASURED_LIMITS["T21"]` and T21's limit line,
the roadmap owner row (replaced by a "former owner" paragraph saying the Fix-9 density closes the
calibration leg), red-cells.md regenerated (214 -> 213 cells, 45 -> 44 studies), the diagnostic
README and the point-survival-policies docstring tense. `test_red_cell_ledger`'s paired-verdict
mutations read the red row; they now read `canonical-stratified-msm-identity` `msm[W][V=2]`,
the other committed paired row red on its calibration leg alone (no failed fits).
For `mtp-policy-variance` (K4, `1aef9366`; reading in `probes/regen-mtp-policy-variance/`):
properties 94/94, performance 22/22 and coverage controls 14/14 on both sides, no flip, no
reading changes (every option row keeps `conservative`, `calibrated` or its learned label; the
`boundaries_*_p4` Wald rows keep "rms: contains 1"). Moved by Fix-9 (a refit at `a1c62db0`, the
old artifact's commit, and at `1231ef9c`, main at the Fix-9 base, reproduces the old rows to
1e-15; `58538bfa` reproduces the regenerated ones exactly): every law-B density-route cell, the
`atom_*` (p5) truth and option rows, the `p5` calibration twins, `sdr_default_pseudo`, and also
the `policy_calibration` `p4_ltmle`/`p4_sdr` cells and the `boundaries_*_p4` `policy_variance`
cells, which are law-B density cells (`Config` default `ratio="density"`) that the row above did
not name. The `p4` primaries and calibration twins (`OracleRatio`), every law-P `OracleRatio`
cell and `up_oracle_tau5_twin` did not move (max 1e-14). The `pricing_learned_*_tau5` and
`up_learned_classifier_tau5_twin` cells (`QuadraticLogistic`, steps omitted) moved, up to 8.7e-4
in an estimate on 82 to 85% and 76% of draws, but not through the code: all three trees refit
them identically and reproduce the regenerated rows, so the movement is the run machine's
floating point under an L-BFGS fit at `tol=1e-4` (the old rows came from another machine; the
summaries move in the fourth decimal). Bookkeeping: `CURRENT` "regenerated under the shipped
intervals (Fix-9)" and the screen row now `current`; the interval screen row 20,17 -> 20,18
(still neutral); the generator's 24 accuracy and 96 property lines (no red-cell block); the grid
row unchanged (22/22, 57/57, worst bias 0.0514, lowest coverage 0.9289, all law-P rows); prose
quoting moved rows in `method-evidence/mtp-policy-variance.md` 235-245,
`longitudinal-tmle.md` 2822 and 2829-2836 and `roadmap.md` X40; `_support_rows.py`
`POLICY_NOTES` (G10.continuous, G24.mtp.in_sample) and `TAIL_NOTES` (G10.continuous,
G24.mtp.in_sample); `test_the_policy_notes_quote_the_committed_option_rows` now reads the
`policy_variance` and `policy_calibration` option rows only, since its `p4_sdr__` prefix also
caught the `sdr_default_pseudo` option row that the G24 note quotes on its own. Not a band-wave
study (absent from `band-rerun-plan.json`), so no `REGENERATED` entry; no interval audit, no
ledger or disposition change. **PR text, restart note:** the declared run (jobs 4, 4 cores,
`58538bfa`, one scratch, resume key `24299861167e`) ran as 2 relay legs. Leg 1
(`fix9/relay-mtp-policy-variance-1`, `d365dd30`, `regenerate-1.log`) launched once and was
relaunched three times after its driver died (stale locks of pids 603, 250, 230 removed),
reusing 9,416, 14,073 and 14,232 checkpointed primary replicates of 14,400; it handed off 46,494
checkpointed keys (`count.txt`). Leg 2 resumed that scratch and was relaunched once as
`declared-2-r2` from its checkpoints; its `run.log` covers only that last segment (04:17:58 to
08:22:49 on 2026-11-21, 14,690.8 s), which reused the whole Python primary phase. The earlier
segments' wall times are not in the committed log; the leg-2 property checkpoint count is not
recorded.
The same commit adds `mtp-density-tails` to `EXEMPT_STUDIES` in `_support_rows.py` ("no
support row was declared before the run, so the study licenses none and moves no label"):
`test_support_rows.py::test_every_registered_study_is_row_evidence_or_exempt` failed on its
registration (`0fceaec8`), which had not run that file. A row naming it instead is a licensing
decision for the coordinator.
For `hazard-mtp` (G2, `e8b05c04`), `mtp-tuning` (G3, `dc4158b9`), `mtp-pricing` (Q1,
`4956146b`) and the notebook re-executions (`390e4787` and `92253fb4`, through
`fix9/sequential-pricing-prose`; `42bf01c5` not merged), landed on `fix9/landing` (readings in
`probes/regen-hazard-mtp/`, `probes/regen-mtp-tuning/`, `probes/regen-mtp-pricing/`). None is a
band-wave study (absent from `band-rerun-plan.json`), so no `REGENERATED` entry; `hazard-mtp` is
in `band_rerun.POST_FLIP`, whose manifest check failed after the merge, so its entry now records
`58538bfa` (as `hazard-time-varying-multinode` did at Fix-3); test_band_rerun 168 passed.
Bookkeeping commit `dc8c0872` on `fix9/landing` (pushed). Each of the three
studies: `CURRENT` "regenerated under the shipped intervals (Fix-9)" and its screen row `current`.
- [x] `hazard-mtp`: 61/61 and 48/48 on both sides, no flip. Refits of interval-calibration keys at
  `7c81ba65` (the old artifact's commit), `1231ef9c` and `58538bfa`: the density and classifier
  cells move through Fix-9 (up to 1.5e-2 on the reported untruncated rows, 1e-3 elsewhere); the
  `*_curve__pointwise_joint_control` statistics moved on main (`7c81ba65` -> `1231ef9c`), where
  the pointwise reading went to the shipped intervals' scale, as the interval screen's docstring
  predicts; `levels` and `vector` move by at most 2e-8 (floating point: the run commit's refit
  reproduces the regenerated rows exactly). Generator: 4 values; grid "worst standardized bias
  0.0418, lowest coverage 0.9404"; line 66 now names the step column without the pre-run caveat.
  The interval screen row 39,36 -> 39,0. **Open:** plan 7 step 13's re-read of the untruncated
  `ic_gap` pilot label did not run; the page's gap table (0.31, 0.26), its "does not halve"
  sentence and the `G61.density` limits note still describe the pre-fix route.
  **Step 13 re-read (2026-11-21), on the landing tree (src identical to `58538bfa` but for
  `_support_rows` text):** the six `untruncated_density` jobs of the `ic_gap` label (replicates
  30 to 35, the committed rows' seeds) through `hazard_mtp_pilot._one`, to scratch
  (`probes/regen-hazard-mtp/ic-gap-untruncated/`). Contrast: draws at 2,000 read 0.116, 0.200,
  0.139, 0.096, 0.109 (median 0.116; committed 0.31), 20,000 reads 0.029 (committed 0.26). Risk:
  median 0.068, 20,000 reads 0.018. Both arms **halve** (0.029 <= 0.058, 0.018 <= 0.034) within
  the sanity bounds (0.30, 0.10). All fits converged, no refusal. So the gating condition the
  study's design rests on no longer holds under Fix-9; per the coordinator's rule nothing was
  changed in the repository, and the decision (rerun with the fit moved to the gated FITS, or
  not) is the coordinator's. The committed gated fits' `ic_gap` rows are also pre-fix and were
  not re-read.
  **Step 13 applied (coordinator: the plan's branch, no new decision).** Declaration commit
  `6b45305f` on `fix9/hazard-mtp-declaration` (child of `fix9/landing` dc8c0872, pushed; not on
  landing because the committed artifacts predate the design and three hazard-mtp checks in
  test_method_evidence fail until the run lands: the published properties table, a description
  for the old `__reported` keys, the committed-truth cell match). `untruncated_density` moved to
  `FITS`; the reported-fit path removed. `ic_gap` refreshed on Fix-9 (all 12 arms halve; at
  n = 40,000 SD ratios 0.982 to 1.032; untruncated contrast 0.116 -> 0.029, risk 0.068 -> 0.018;
  gated fits within 0.005 of the old table). New `calibration_untruncated_density` pilot
  (8,000 draws, 6,241 s on 3 workers, 2.34 s per fit): SE ratios 0.9941 and 0.9925, coverage
  0.946, efficiency 0.975 to 0.998; the 12-arm rule keeps R = 4,400 (mean 0.996, tau 0.0059,
  family-wise 0.967), so no other count moves. Stream ("interval_calibration",
  "untruncated_density"), unique among the 21 fit sets. Halving test rewritten with the 0.313 /
  0.260 witness; mutants (large gap 0.26; IC_GAP_FALL 0.2) fail it. Budget: the Fix-9 run took
  15,361 s wall at --jobs 4 (17.1 CPU-h, with the 800 reported fits); 3,600 more fits at 2.34 s
  add 2.3 CPU-h, so about 19.4 CPU-h, 4.9 h on one 4-core runner. Tests: design 76 passed 1
  skipped, provenance 170, band_rerun 168/1, support_rows 558, dispositions 50, ledger 66,
  asymmetric 42, interval 195, links, prose; method_evidence 1640 passed, the 3 expected
  failures; mypy, ruff, sphinx -W clean. G61.density `cells` still name `gaussian_density`
  only: add `untruncated_density` when the run lands.
  Fresh stream (coordinator): the gated cells read ("interval_calibration",
  "untruncated_density_gated") through `hazard_mtp_properties.CALIBRATION_STREAMS`, so they share
  no draw with the 800 reported rows already read; new design test
  `test_the_gated_untruncated_cells_read_unseen_draws`. New declaration commit `336bac14`
  (design 77 passed 1 skipped, provenance 170).
- [x] `hazard-mtp` K5 (gated untruncated cells): run `ab87e00f` at the declaration `336bac14`
  (manifest commit 336bac14, clean tree; 4 workers, no relaunches) landed on `fix9/landing`
  (merge `323b48ba`, bookkeeping `7aff72f5`, pushed). 61/61 property rows pass and 48/48 primary;
  the gated cells read SE ratio 1.006, coverage 0.950 (contrast) and 0.976, 0.944 (risk) on 4,400
  draws each, with no failed, non-converged or warned fit. Against the `58538bfa` run every other
  property row and all 114,000 other replicate rows are bitwise equal; the primary artifacts are
  unchanged. Bookkeeping: `G61.density` cells add `untruncated_density` and its limits note; page
  through the generator (39 -> 41); grid row 41/41 with the untruncated dose; interval screen 39 -> 40
  candidate groups, neutral; asymmetric row unchanged (CURRENT); `POST_FLIP` -> 336bac14; a
  provenance note for the four recorded modules main changed (bitwise refit witness).
- [x] `mtp-tuning`: 24/24 and 2/2, no flip; every cell moves by at most 1e-3 (oracle density at
  `oracle_bins` and the boosted classifier). Generator: 3 values; grid worst bias 0.0205.
- [x] `mtp-pricing`: the Q1 reading stands (every red row was red on main or moved only through
  main's intervals; Fix-9 caused none). Verdicts 40/42 and 54/60; the `cleverly` level rows
  `ey_regimen[price_down]` at tau 5 flip green (logit interval, 0.933 and 0.935) and
  `up_learned_density_tau5` flips green (SE ratio 1.023, 0.982 to 1.067). The logit audit is
  retired (`AUDITS` entry, `_pricing_audit` and `interval-audit.parquet` removed; the docstring
  names `mtp-pricing` beside `learned-rule-arms`; `test_the_quoted_pricing_numbers` removed); the
  interval screen row reads `neutral` 32,0. `reading.csv` rebuilt: the pricing rows' `covered`
  flags now read the shipped intervals, so coverage moves (0.917 -> 0.933, 0.923 -> 0.935, 0.916
  -> 0.920, 0.919 -> 0.923) and `coverage_q1` reads 0.744 to 0.788 (was 0.696 to 0.720);
  `test_heavy_ratio_reading.py`'s cited coverages and its `coverage_q1 < 0.75` bound (now
  `< 0.80`) and `run.py`'s docstring follow. Red-cell ledger: `mtp-pricing-calibration` 8 -> 6
  (the two `cleverly` level rows left), `mtp-pricing-learned-density` 3 -> 2 (tau 5 left), total
  213 -> 210; `red_cells.CLAIMS`, `support_dispositions._X40_PRICING` (the two level rows and the
  tau 5 limit removed, the tau 2 and tau 3 texts), `_PRICE_DOWN_LIMIT`, `_support_rows`
  `SHORTFALLS` G39.*.tau5 ("red for the price_down contrast", coverage 0.9200 / 0.9230) and
  `MEASURED_LIMITS` G10.continuous, G40.tau3 (G40.tau5 removed); the roadmap owner rows and the
  owner paragraph; the evidence page (status of the logit interval, the agreement paragraph, the
  two limits) and the grid row (54/60, 40/42).
- [x] `mtp-pricing-censored`: not regenerated (G4: estimate, SE and initial estimate exact;
  limits moved only by main's intervals, already in main's screens); nothing to land.
- [x] `vector-mtp` (Q2): run `f949ed79` at `58538bfa` landed on `fix9/landing` (merge `a6a14776`,
  bookkeeping `a9cd3fbc`, pushed). Properties 36/36, performance 40/40, equivalence 20/20 on both
  sides, no flip. As predicted (table above: density cells `T33.density`, `T34`; classifier cells
  unmoved), only the density-route estimates move: the mixed-law primaries (up to 9.0e-3 estimate,
  both implementations, since `lmtp` reads the ratios `cleverly` computes) and every density,
  double-robustness and necessity property cell (up to 2.3e-2); the classifier cells and the
  categorical and ordered-classifier primaries keep estimate and SE (at most 9e-15). Attribution
  refits (2 primary samples per scenario, one replicate of every property fit set): `1231ef9c`
  reproduces the old estimates and SEs (at most 1.8e-15) and differs only in interval ends (main's
  shipped intervals since the old run at `40a39a1a`); `58538bfa` on a clean tree reproduces the new
  rows to 1.3e-15, so the manifest's `cleverly_worktree_clean: false` moved nothing (every recorded
  module matches `58538bfa`). The run commit says jobs 16; the brief said 8 workers.
  Bookkeeping: `CURRENT` entry and asymmetric row `current`; interval row 23,20,0.011 ->
  23,11,0.0145, neutral, no flip (one crossing that is no flip,
  `double_robustness/longitudinal_vector_ordered_density__outcome_wrong`); generator tables, lowest
  coverage 0.9320 -> 0.9330 on the page and the grid (worst bias 0.0464 unchanged); page status
  paragraph and largest point-pair gap 1.25e-5 -> 1.21e-5 (0.6% of margin); the 459/479
  `PositivityWarning` paragraph re-checked on the merged tree over all 1,000 samples (same two, 3 to
  20 rows); provenance note for the three recorded modules main changed. Not a band-wave study, no
  `POST_FLIP` entry; no support note, ledger or disposition change.
- [x] Notebooks: `sequential-pricing.ipynb` and `dose-response.ipynb` re-executed on `58538bfa`,
  with the sequential-pricing prose, probes and `tutorial_semantics/sequential_pricing.py`.

## 6. Docs

Every Fix-9 docs line that cites Díaz et al. (2023) names "arXiv v4 (2006.01366v4)" and its arXiv
locators (Theorem 3, Section 5.2; Lemma 1, eq. (5); Section 5.4), never the published numbering,
because the JASA main text was not read (review 2, finding 10).

- `docs/technical-reference/point-treatment-tmle.md` 2334-2440 and
  `docs/technical-reference/longitudinal-tmle.md` 756, 766-806, 1933-1935: grid, reading, declared
  support, theorem coverage and measured gaps, with numbers from the new study. Theorem 3 of arXiv
  v4 covers bounded ratios such as a capped shift on a bounded dose, including laws B and U;
  unbounded ratios rest on the package's own conditional argument, labelled so. The density
  route's evidence is oracle-hazard evidence; learned fits are reported, and they can misfit the
  outer bins (Table 2b, review 2 finding 3).
- `docs/technical-reference/natural-extension-verdicts.md` row (p): the sentence "its bin edges
  are quantiles of the dose over every row at risk" becomes the refined grid of 2.5. The row's
  existing Díaz et al. locators are left as they are; any locator Fix-9 adds there names arXiv v4.
- `docs/technical-reference/dose-response.md` 135-140 ("`1/g^` is constant there") and the
  quadrature description (centres as breaks).
- `docs/user-guide/estimands.md` 461-476 and 610, for the data-scientist reader. PR 1 carries the
  density-route lines (the first two items and the last). The classifier guidance (the middle three
  items) moves to PR 5 with the default switch, as PR 1's implementation did:
  - what the density route does, in plain words, and that it needs a flexible hazard learner. A
    parametric hazard learner can lose under the tail refinement;
  - **declare a dose support that depends on covariates** with `Support(lower, upper)`. Without it
    the reading cannot tell a row's support edge from a thin tail, and Table 5 measures the cost;
  - from PR 5 on, the classifier route is the default for policies on a continuous or vector dose
    (Eric's OQ1 decision of 2026-11-14, 8). The page leads with that path: the treatment learner
    learns to tell each row from its policy copy. Then it says where the fit uses the density
    route instead (dose-response, the MSM, a declared mechanism) and links the resolution table on
    its owning page rather than copying it;
  - **when to pin `ratio="density"`**: when the fit warns of an isolated cluster of doses, as on a
    contaminated dose (law C, where the classifier read 0.73 against boosting's 0.27 at 2,000). The
    warning's measured rates go here in plain words. The classifier was 10 to 15 times more accurate in the
    probe on a smooth dose, and with PR 4's steps it handles capped and piecewise policies
    (Table 3c). It also takes declared atoms. Without a declared support, PR 4's bound step on an
    unbounded dose comes from the training rows' range, an empirical step;
  - the examples at 461 and 610 pass `density_bins` and no `ratio=`. Under PR 5 `density_bins`
    makes the default resolve to the density route (3.7), so they keep that route. The main
    example drops `density_bins` to show the default, and the density passage (470-476) keeps it
    with `ratio="density"` written out;
  - with the default boosting hazard on a bounded dose with a cap at the support's top (law T), the
    refined grid's thinner top bins raise the chance of a poor fit (2 of 20 probe draws above 1.0,
    against none on the equal-mass grid); the study reports it (5.1);
- `docs/examples/interventions.ipynb`: under PR 5 the dose cell (1031-1090, `density_bins=40`
  and no `ratio=`) would resolve to the density route because it sets `density_bins`. It is
  rewritten to show the default classifier path without `density_bins`, with the density route as
  the pinned alternative; rerun its refit cells in the slow tier.
- `docs/technical-reference/scope-and-refusals.md` (848, 860) and `point-treatment-tmle.md:1301`,
  the pages that own the route facts: the resolution table of 3.7 (which route `ratio=None` takes
  for each composition), the cluster warning's text, and that the refusals of the classifier route
  beside a declared mechanism now arise only for an explicit `ratio="classifier"`. The user-guide
  page links these rather than copying them. `longitudinal-tmle.md` 759 and 870 and
  `natural-extension-verdicts.md` row (ac) name the default where they list both routes.
- The `ratio` docstrings (3.7's list), the `density_bins` docstrings (the setting applies only
  where the density route runs) and the `isolated_dose_clusters` docstring, with an example on the
  task spine if `EXAMPLE_TARGETS` lists it.
- The release notes of the release that carries PR 5 (`docs/development/release-notes-*.md` and
  `releases.md`): the new default, how to keep the old behaviour with `ratio="density"`, the
  cluster warning, PR 4's step columns and the `policy_steps = "omit"` opt-out.
- Truncation on an MTP fit (3.8; review 3.3, finding 1): `longitudinal-tmle.md`'s ratio-trimming
  section (1691-1699) says the trim acts at a continuous or mixed policy node, and that the
  longitudinal truncation curve on an MTP fit sweeps `ratio_trim=`. `scope-and-refusals.md` gains a
  row beside its `incremental=` row (742) for the point `g(W)` axis on a policy fit with an empty
  propensity. The row gives the `policy_ratio` reason and names the observation axis and the
  one-node `LongitudinalTreatment` alternative. The `truncation_curve` and
  `longitudinal_truncation_curve` docstrings say what their bound acts on for an MTP fit, and the
  `ratio_trim` docstrings (`longitudinal/estimator.py` 6985 and 7252) gain that sentence. The release note records that `ratio_trim=` on a continuous node now changes the
  estimate, where before it only dropped the interval.
- `docs/examples/interventions.ipynb` (bin and crossing-warning cells) and
  `docs/examples/dose-response.ipynb:364` ("cut into 12 bins"); rerun the slow refit cells.
- `docs/examples/sequential-pricing.ipynb`: it fits `ratio="classifier"` on row-specific
  `ModifiedPolicy` bands, so PR 4 moves its refit cells; rerun them in the slow tier (review 3,
  finding 4). `schedules-and-intensity.ipynb` uses a vector `JointPolicy` and does not move.
- `docs/technical-reference/validation-methods.md:841` ("On a binned density, the doubly robust
  ν̂² is often negative"): restate for the corrected reading, with the number re-read after the regenerations (7).
- The `Support` docstring (`policy.py:511-520`) and `point-treatment-tmle.md:2505`: a declared
  support now also drives the density reading (2.4), and PR 4's step columns.
- `docs/references.md` 707: Scott's eq. (5) locator and its scope (fixed-width histogram, two
  bounded derivatives). Add Díaz-van der Laan Section 2 and Kooperberg-Stone Section 2 (linear log
  tails, prior art only), and the arXiv v4 identifier for Díaz et al.
- A note that the density route's weights are unnormalised (Haneuse-Rotnitzky's self-normalised
  `mu_Q` is a different estimator).
- The classifier route's docs (`density_ratio.py` module docstring, `estimands.md`): the policy-step
  columns of PR 4, their position `[A, atoms, steps, H]`, the `policy_steps = "omit"` attribute for
  a learner that reads the design by position or builds its own breaks, and that vector treatments
  do not get them.
- The new `mtp-density-tails` evidence page reads the gated classifier calibration cells as the
  point default's evidence and the gated `LTMLE` and `SDR` cells as the longitudinal default's,
  and the validation grid gains their rows. `point-treatment-tmle.md` and `longitudinal-tmle.md`
  say that, with a wrong outcome model, a learned ratio on either route claims consistency and not
  calibrated intervals (2.2), and cite the reported classifier DR cells.
- Method-evidence pages after each regeneration: `point-modified-treatment-policies`,
  `longitudinal-modified-treatment-policies`, `continuous-modified-treatment-policies`,
  `vector-modified-treatment-policies`, `mtp-boundaries`, `mtp-pricing`, `mtp-tuning`,
  `sequentially-doubly-robust-estimation`, `dose-response`, `dose-response-npcausal`,
  `stratified-incremental-msm`, `hazard-mtp` (with its `G61.density` limits note, 7.10), the
  refuter band page and `validation-grid`. Also Fix-5's
  `mtp-policy-variance` page for its regenerated cells, and the new `mtp-density-tails`.
- `docs/technical-reference/index.md` and `evidence.md`: the new study's rows.
- `docs/roadmap.md` 510 if the RM18 row closes.
- `tests/diagnostics/rm18_comparator_density/README.md`.
- Docstrings of 3.1 to 3.6 and `tests/discrete_law_policy_point.py` 11-19.

## 7. Order of work and dependencies

Eric's project rule: a row's cleverly-tmle PR opens only once its Python studies pass and are
committed, and X82 is the only exception. The coordinator decided on review 3.3 (finding 3) that
"its studies" covers every study the row moves: main's validation grid must never describe
pre-fix code. So PR 1, PR 4 and PR 5 are stages of code on the row branch, every study of 5.3 is
regenerated on the final branch code, and one PR carries all of it. The names PR 1, PR 4, PR 5 and
PR 3 stay as labels for their scope. The order:

1. **Stage PR 1, the density representation**: sections 3.1 to 3.5 and 4 (without W11 and W13 to
   W16), the docstrings and the representation pages. Reviewed on the row branch against
   `impl-review.md`. Gate: fast suite (with the RM18 exception of item 9), docs build, prose, and
   the speed witness W12.
2. **Stage PR 4, the classifier's policy steps** (3.6, W11a to W11e), with the
   `policy_steps = "omit"` opt-out set on the study learners that read the design by width (3.6,
   W11c). Independent of PR 1 in code, reviewed as its own stage on the same branch.
3. **Stage PR 5, the default flip** (3.7, 3.8, W13 to W16). It needs PR 4, because the default
   route must carry the per-row steps before it becomes the default, and PR 1, because the cluster
   warning reuses PR 1's gap rule. It carries the resolved default `ratio=None` across every public
   signature and check of 3.7, the warning, the operation inventory of 3.8 with its truncation changes (the point
   `policy_ratio` refusal, the `ratio_trim` composition fix and the `ratio_trim=` sweep), the four
   study fit helpers that pass `density_bins` only with `ratio="density"` (3.7), the
   `ratio="density"` pins in the tests that need the density route (pre-approved, 3.5), the route assertion in each
   regenerated study's design test (5.3), the classifier guidance of `estimands.md` (moved here
   from PR 1, 6), and the default's docs and release note. It is a separate stage from PR 4
   because PR 4 changes every explicit `ratio="classifier"` fit whatever the default, while PR 5
   changes the public default and many test files.
4. **Pre-flight on the stage code**, after stage PR 5 passes review:
   - rebase onto main. If #646, Fix-5's `mtp-policy-variance` or X77's `mtp-pricing-censored` is
     now registered there, its cells join the route audit of 5.3 and the classifier-with-bins scan of
     3.7;
   - smoke each regenerated study's driver on cheap cells, two replicates per group, as the guide asks;
   - run `mtp-density-tails`' pilots. The density-grid-free set, `calibration_classifier_{G,T,S}`,
     `calibration_LTMLE`, `calibration_SDR` and the ten `classifier_*` labels, runs now at `b053ebca`
     with its cells and seeds unchanged (`runner-brief-pilots-A.md`, 76.4 CPU-h at the smoke's
     times), and any extension the rule of 5.1 calls for follows on the same streams (at most 161.4
     CPU-h). The rest waits for the grid fix of 2.5 and, for the booster-family labels, for
     `BOOSTER_CEILINGS` (brief B0, below): the density, DR, `ic_gap`, 20,000 tail and cluster dose
     pilots, and the boosting, stacked, learned and logistic labels, about 42 CPU-h. They exercise
     the reading, the steps and the default route at both levels, so a defect they find is fixed
     before the final commit and costs no regeneration.
5. **The one-draw identity check** of X77's `mtp-pricing-censored`, if it is registered, runs on
   the same code (5.3). Only a mismatch queues that study.
6. **The final commit `C1`**: the stage code after the pilots read clean, pushed. Every regeneration
   and the RM18 run pin `C1`. `mtp-density-tails`' declaration commit `C2` descends from `C1` and
   changes only that study's module, design test and declaration, so `C2` runs the same package code.
   A later change to `src/` before the PR opens is either declared result-neutral in
   `tests/canonical/provenance-revisions.md` or reruns every study it can move. A main merge that
   moves a regenerated study's inputs reruns that study before the PR merges.
7. **The runs, in parallel from `C1`.** Section 5.3's figures total 526.8 CPU-h (659 with margin),
   and `mtp-density-tails`' declared run 543.8 (its 824.0 less the 280.2 of pilots and reserve):
   - **Local queue** (16 cores, one heavy job at a time): the studies whose `regenerate.py` starts
     an R reference container, since R package downloads are blocked in the cloud. These are
     `mtp-pricing` (148), `vector-mtp` (124), `mtp-boundaries` (70), `longitudinal-mtp` (6),
     `longitudinal-sdr` (5), `policy-point-mtp` (4), `shift-policies` (4), `dose-response-npcausal`
     (3) and `stratified-incremental-msm` (1.5), 365.5 CPU-h in all. That is about 23 h at
     `--jobs 16`, or 29 h with the margin. They are filed as nine `TRACKER.md` queue items at `C1`
     when it is pushed, largest first: the three large studies hold most of the moved cells, so a red
     row there is diagnosed while the queue runs the small ones.
   - **Cloud regenerations** (no R reference), one runner each from `C1`: `dose-response` (50,
     12.5 h), `hazard-mtp` (42.9, 10.7 h, when #646 has merged), `mtp-tuning` (26, 6.5 h), Fix-5's
     `mtp-policy-variance` cells (at most 28.4, 7.1 h, when registered) and the RM18 run (4, 1 h).
   - **Cloud, `mtp-density-tails`' declared run**, on `C2` after its design review passes: the
     eleven parts P1 to P11 of 5.1 (Runner split), each at most 54.3 CPU-h. The longest is an `SDR`
     part, 13.6 h. The assembly run that reads their checkpoints and fits the cheap cells (2.8 CPU-h)
     is a local queue item after them.
8. **Briefs**, each with the header "PRIORITY: fix study", its commit and `nproc --all` jobs:
   - B0, at the stage code with the grid fix and `BOOSTER_CEILINGS`: the grid-dependent pilots of
     item 4, in two parts (the cheap labels, then `stacked_C` and `stacked_S` with 4 jobs). The
     grid-free pilots are `runner-brief-pilots-A.md`'s two parts, already briefed at `b053ebca`;
   - Q1 to Q9, at `C1`: the local queue items of item 7, in that order;
   - B1 to B5, at `C1`: the cloud regenerations and the RM18 run of item 7;
   - B6 to B16, at `C2`: `mtp-density-tails`' parts P1 to P11, and Q10, the assembly run, once
     their checkpoints are in.
   Q1 and B1 to B5 go out the hour `C1` is pushed. The design review of `mtp-density-tails` runs on
   B0's pilots at the same time, so B6 to B16 follow it.
9. **Which tests fail before the regenerations land.** Registered studies' verdicts are read from
   committed artifacts, so the moved studies of 5.3 do not fail the fast suite before their
   regeneration. Three tests compare live code with committed outputs, and the implementer runs the
   fast suite after each stage to read them:
   - `tests/unit/test_rm18_comparator_density_diagnostic.py` fails after stage PR 1 until the RM18 run of item 7 lands;
   - `tests/unit/tutorial_semantics/sequential_pricing.py` reads `sequential-pricing.ipynb`'s
     committed outputs. That notebook fits `ratio="classifier"` on banded `ModifiedPolicy` doses,
     which stage PR 4 moves, so its rerun (section 6) goes into the PR. `interventions.ipynb` and
     `dose-response.ipynb`, which PR 1 and PR 5 move, are rerun there too;
   - `tests/unit/test_policy_variance.py` compares live fits with Fix-5's committed probe draws
     (`tests/diagnostics/fix5_heavy_ratios/probe_variance.csv`). If a stage moves those draws, their
     regeneration joins the PR as RM18 does.

   `hazard-mtp`'s untruncated `ic_gap` test reads the committed pilot rows
   (`test_hazard_mtp_study_design.py:435-440` at `origin/claude/x70-part-c`), so it does not fail.
   Any other failure the stage runs find moves its regeneration into the PR on the same rule.
10. **Read and register as each study lands.** The row thread reads each study's gates, routes red
   cells by its declared reading, and updates its method-evidence page and validation-grid row from
   the regenerated artifacts on the branch (6). The notebook reruns of item 9 run on `C1`.
11. **One cleverly-tmle PR** opens when the stage code, every regeneration of 5.3, `mtp-density-tails`'
   declared results, the RM18 regeneration, the reruns of item 9, and the evidence pages and grid
   rows are committed, and the fast suite, the docs build and prose pass.

12. **Fix-5** runs `mtp-policy-variance` now on the shipped code. There is no order dependency. Its
   law-B density-route cells join Fix-9's regeneration list (5.3); its learned-classifier cells use
   the screened `QuadraticLogistic`, which opts out of PR 4's steps, and do not move,
   and nothing else in that study is touched by Fix-9. X77's `mtp-pricing-censored` is in the same
   position: it runs now on the current classifier route, and on the final code its one-draw identity
   check (5.3) decides whether it is queued (item 5).
13. **X70 part (c), cleverly-tmle #646**, which registers `hazard-mtp` with support rows `G61` and
   merges on green. If #646 merges before the final commit (item 6), Fix-9 rebases onto it, re-reads
   every cited `file:line` that #646 moved, and regenerates `hazard-mtp` in its PR. If it merges after
   Fix-9, X70 rebases #646 onto Fix-9's code and its declared run reads the corrected routes, so
   main's grid never shows `hazard-mtp` on pre-fix code either way. In #646 the hazard walk weights its loss by the policy weight `omega`
   (`hazard.py:_walk_weights` returns `HazardInputs.node_weights()`, the loss weight), and that
   weight carries the density ratio from `sequential.py`. The walk needs no code change; its density
   cells inherit the reading and the grid, and its classifier cells inherit PR 4. `hazard-mtp` joins
   the regenerations (5.3, at most 42.9 CPU-h). After PR 1, and before `hazard-mtp` is queued,
   the untruncated rows are re-read:
   - rerun the `ic_gap` pilot label of `untruncated_density` (`python -m tests.studies.hazard_mtp_pilot
     --labels ...`, 5 draws at 2,000 and one at 20,000, as #646's table reads it). Under the shipped
     route it reads 0.31, then 0.26 (`hazard-mtp.md`). This is a prediction, not a measurement:
     `TestTheInfluenceCurveGap::test_the_untruncated_density_route_does_not`
     (`tests/unit/test_hazard_mtp_study_design.py:513-518` at `origin/claude/x70-part-c`) should flip;
   - if the gap now halves and meets the study's sanity bounds (0.30 at 2,000, 0.10 at 20,000), the
     `untruncated_density` fit moves from `REPORTED_FITS` to the gated `FITS` with its
     `interval_calibration` cells, the flipped test is rewritten to assert the halving, and the
     study's design test and budget are re-read for the added gated cells before the declared run;
   - if it does not, the rows stay reported, and the gap Fix-9 measured is recorded;
   - either way the `G61.density` limits note ("the density route on a bounded dose" in
     `hazard-mtp.md`'s Limitations, and the support row's limits) is updated to say what the
     corrected route does on the untruncated dose.

No step waits on a separate approval. Eric has pre-approved the shared-test and allow-list edits
(3.5); the implementation review confirms each is needed and that none weakens a validation test.

**Critical path**, from stage PR 5 passing review, with no red cell:

| step | wall time |
| --- | --- |
| rebase, scans, smoke runs | about 0.25 day |
| `mtp-density-tails` pilots (B0) and reading them, then `C1` | about 0.5 day |
| in parallel: the local queue (23 h, 29 h with margin); the cloud regenerations (12.5 h); the design review (about 0.5 day) then the declared run (13.6 h with 11 runners free, then the assembly) | about 1.2 days |
| reading the last study to land, its evidence page, then the PR | about 1 day |
| total | **about 3 days** |

With 11 runners free, the local queue is the path. With 6 runners the declared run's eleven parts
take two rounds, about 27 h after the design review, and the total is about 3.5 days with
`mtp-density-tails` on the path. A red cell adds its diagnosis to its own branch. The whole PR
spends about 1,350.8 CPU-h, or 1,689 with margin (5.1 and 5.3).

## 8. Open questions and decisions

1. **Default `ratio`: decided by Eric, twice (`progress.md`).**
   - 2026-11-13 21:58: keep `ratio="density"`, corrected by this row, with docs on when the
     classifier route is better and the classifier's stall fixed within the row.
   - 2026-11-14 04:08Z, after rev 3's corrected numbers (below): switch the default to the
     classifier route, with a warning on isolated dose clusters; the corrected density route stays
     as an option. This supersedes the first decision. The plan of record is 3.7, carried by PR 5
     after PR 1 and PR 4 (7), with the gated classifier cells of 5.1, the regeneration delta of 5.3
     and the docs of 6.

   Table 3c adds to the comparison below: with PR 4's lowered-map steps the classifier reads 0.067
   on a cap inside the support (0.150 without) and 0.047 on law B's p2 (0.071 without), where
   boosting read by rev 3 reads 0.25 on B with the support.

   Review 2 (finding 4) found rev 2's comparison tilted toward the density route: its "best
   density" column picked, per law and with the truth, the best of three learners. The corrected
   comparison sets the default classifier stack against density routes chosen without the truth:
   the default-library booster read by rev 3, and the default stacked density (one draw per law,
   so indicative only). Ratio error in efficiency SDs at 2,000:

   | law | classifier, default stack | classifier with the steps (PR 4) | boosting, rev 3 | stacked density, rev 3 (1 draw) | best of three, chosen with the truth (rev 2's column, for the record) |
   | --- | --- | --- | --- | --- | --- |
   | G (Gaussian shift) | 0.026 | 0.025 | 0.40 | 0.25 | 0.18 |
   | T (bounded, capped) | 0.081 | 0.046 | 0.46 | 0.21 | 0.15 |
   | S (t5) | 0.12 | 0.12 | 0.19 | 0.14 | 0.11 |
   | C (contaminated) | 0.73 | 0.71 | 0.27 | 0.12 | 0.14 |

   At 20,000 the classifier reads 0.009 on G against 0.127 for boosting read by rev 3 (2 draws); on T it
   reads 0.088 with the default stack (4 draws) and 0.030 with the steps (5 draws).

   **Would the corrected numbers have changed rev 2's recommendation? Yes.** Rev 2 recommended
   keeping `"density"` because the classifier stalls on capped shifts and loses under
   contamination, and it said that a fixable stall would make option A (switch to `"classifier"`
   where it applies, with a warning when the gap rule finds an isolated cluster of doses) the
   better default. Both parts have moved. Chosen without the truth, the density route is 10 to 15
   times less accurate than the classifier on G and 3 to 6 times on T, not 7 times and 2 times. And
   the stall is a fixable design gap (Table 3b): with the steps the classifier wins G and T, is level
   on S, and loses only on C, by a factor of 2.6 to 6. By rev 2's own rule the recommendation would
   now be option A. Rev 3 reported this for Eric's information, and his 2026-11-14 decision adopts
   option A. The study's gated classifier cells and its reported stacked-density cells (5.1) firm up
   these numbers, which rest on 10 to 60 draws per cell (one for the stacked density).
2. **Fixed-dose readers share the reading.** Recommend yes (the review agrees), with the quadrature
   change of 3.4.
3. **`TAIL_ROWS` and width factor.** Recommend floor 20 and width 1. Floor 40 loses with exact
   masses on every law at 2,000 (G 0.082 against 0.044 on rev 2's design) and wins only with the
   misspecified logistic learners. Width 2 is within 10% with exact masses and 5 to 20% better with
   the logistic learners at 2,000. The booster's tail came from thin bins beyond a gap, which the
   relative gap test removes; it is not a case for a larger floor (2.5, Table 2b).
4. **`oracle_bins` studies.** Keep `bin_edges(a, oracle_bins(n))`. The core keeps its `K` bins and
   `n/K` rows each (2.5), and the refinement adds outer pieces only where the floor allows.
5. **Order with Fix-5.** Settled: no dependency (7.9).
6. **Evidence for the longitudinal default: decided, gated** (review 3.1, finding 4). Rev 3.2
   proposed reported `LTMLE` and `SDR` cells on cost. The coordinator decided this on 2026-11-14,
   under Eric's standing rule that the option best on statistical merits wins over a cheaper one,
   without a decision card. The longitudinal default route is what users get, so it ships on gated
   evidence: `interval_calibration` cells on `LTMLE` and `SDR` at R = 3,200 with a shrunken-SE
   control, piloted with PR 4's steps and sized by the at-target fallback (5.1). Each arm gates
   `ate_regimen[up vs natural]` (review 3.3, finding 2). At the smoke's times with PR 4's steps
   (121.33 s and 244.49 s per fit) they cost 524.4 CPU-h with the own-seed `LTMLE` control, the
   pilots and the reserve at the extension cap; rev 3.4 had costed 662.4 at the 1.65 step factor
   (review 3.3, finding 4). Learned
   classifiers at a longitudinal node were already gated in mtp-pricing (pooled arms
   `crossfit_ltmle_learned_classifier_tau3` and `crossfit_sdr_learned_classifier_tau3`, pilot SE
   ratios 0.984 and 1.003; `mtp_pricing_properties.py:155-157`), but with the screened
   `QuadraticLogistic`, not the default stack. With a wrong outcome model, a learned ratio on either
   route claims consistency and not calibrated intervals (2.2), and the docs say so.
