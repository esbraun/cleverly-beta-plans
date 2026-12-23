# X238 plan: qualify clustered intervals for a population of clusters

Rev 6, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b`. The finding is EFA-055 ([scope](scope.md)).

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| EFA-055, its study report and its independent challenge (linked in [scope](scope.md)) | 4,502 of 5,000 supported intervals covered at 26 unequal sites, 61 of 350 when no responsive site was drawn |
| [pilot 1](pilot/main-pilot.txt), 1,000 draws a cell on `4940e26b`, fresh seeds | the finding holds on main, and is not specific to unequal sizes or to the t tier |
| [pilot 2](pilot/sizing.txt), 1,000 draws a cell, and [pilot 3](pilot/extend.txt), 1,000 or 4,000 | sizing readings for section 5 |
| [plan review 1](plan-review.md), appendix A | the gate simulation and the rows-per-cluster readings of section 2 |
| `docs/technical-reference/inference.md`, "Clusters" and "Few clusters" | the shipped rules, and why no label may read the cluster totals |

No paper is cited. The theory below is elementary and derived here.

Pilot 1, in-sample ATE, binary outcome, treatment randomized by row, response `.10 + effect × A × type`.
Every interval was supported except in the 10-row cell, where the sparse-arm rule made all of them
experimental.

| cell | row | types | coverage (MCSE) | draws with no responsive cluster, and their coverage |
| --- | --- | --- | --- | --- |
| 26 unequal clusters (EFA-055) | T11.in_sample | 10% respond, effect .60 | .885 (.010) | 6.6%, .121 |
| 26 equal clusters of 42 | T11.in_sample | same | .906 (.009) | 7.4%, .122 |
| 40 equal clusters of 42 | T12 | same | .916 (.009) | 1.8%, 0 |
| 60 equal clusters of 42 | T12 | same | .920 (.009) | 0.1%, 0 |
| 100 equal clusters of 42 | T12 | same | .941 (.007) | none |
| 26 unequal clusters | T11.in_sample | half respond, effect .12 | .957 (.006) | none |
| 26 unequal clusters | T11.in_sample | constant effect .06 | .968 (.006) | none |
| 26 equal clusters of 42 | T11.in_sample | half respond, effect .12 | .952 (.007) | none |
| 26 equal clusters of 10 | T11.in_sample | 10% respond, effect .60 | .947 (.007) | 6.2%, .710 |
| 60 equal clusters of 42 | T12 | 3% respond, effect .60 | .931 (.008) | 15.2%, .697 |

Pilot 2 adds stacked cross-fitted TMLE (`T11.stacked`) on the EFA-055 design. It fails too.
[Pilot 3](pilot/extend.txt) extends the cells that pilot 2 left unsettled or did not run, and a
[6,000-draw run](pilot/un26.txt) settles the EFA-055 design: `ate` .898, `ey1` .879.

## 1. Scope

**Ships**

1. A stated condition on every clustered interval: support assumes that the sampled clusters
   represent the population of clusters, and a kind of cluster can be absent or rare in the sample.
   It joins `Support.reason`, so it reaches the summary, the exported tables, the assessment and
   the plots, as the outcome conditions of EFA-001 already do.
2. The number behind it: the largest share of the clusters that a kind of cluster can make up and
   still be absent from 1 in 20 samples of the fit's cluster count, always beside a warning that it
   is not a safe limit (section 2).
3. A registered study, `clustered-site-composition`, that measures the interval by site composition.
4. The measured readings in the limits of `T11.in_sample`, `T11.stacked` and `T12`, and the docs.

**Does not change:** any estimate, standard error, interval, reference, floor, imbalance limit,
cluster count limit, convergence hold, or the arm checks. The label stays `"supported"` where it is
now (section 2 gives the reason). Eric decided this on 2026-12-22: "Keep supported, state the limit"
(section 9, question 1).

**Out of scope:** replicate-weight fits (their design, not a cluster sample, defines the
population), unclustered fits, and a new interval construction.

## 2. Theory

**Estimand.** The patient-average effect in the population of clusters, unchanged. With cluster
type `B` independent of size it is `E[effect(B)]`. The effect conditional on the sampled clusters is
a different target, and conditioning on their types is not offered.

**Why the interval fails.** Under independent clusters the influence curve and its cluster-robust
variance are right, and the interval is consistent as the number of clusters `J` grows. The failure is
in the finite-`J` approximation. When a share `p` of clusters carries the effect, the cluster totals
are a skewed two-point mixture, and a sample holds few or none of the responsive clusters. The
estimate and its standard error then fall together, so the interval is short and sits too low.

- *None drawn.* This has probability `(1-p)^J`, whatever the cluster sizes. The data then have the
  law of a study without that type, so no statistic can signal it.
- *Too few drawn.* The estimate is low and the standard error is too small. This dominates as `J`
  grows: at 52 unequal clusters absence is 0.6% of draws and misses are about 10%.

Review 1's approximation puts absence at 47% of the misses at 26 unequal clusters, 62% at 26 equal, 4%
at 52 unequal and none at 104.

**Why the label does not change.**

- *A cluster floor.* For every `J` there is a `p` for which the interval fails, so no count removes
  the problem.
- *A gate on the cluster totals.* No single gate works across the supported designs. Flagging fits
  where one cluster holds over 25% of the squared totals gives this coverage (20,000 draws a row):

  | rare type | all fits | kept as supported | flagged |
  | --- | --- | --- | --- |
  | 26 equal | .905 | .685 | .949 |
  | 26 unequal | .883 | .686 | .914 |
  | 52 unequal | .898 | .876 | .907 |
  | 52 equal | .924 | .965 | .867 |
  | 60 equal | .930 | .968 | .839 |
  | 104 equal | .938 | .945 | .503 |

  It helps where the bad draws hold one or two responsive clusters, and does harm where the bad draws
  hold none, because those look like a constant effect.
- *The `UNDECLARED_BOUNDS` precedent.* That condition also says that something may be absent, and it
  makes the interval experimental. A user can lift it by declaring true bounds. Nothing a user can
  declare lifts this one, so the label would fall on every clustered fit, the common and constant
  types included, where the interval works. A label that never varies carries no information. The
  condition is treated as `BOUNDS_ASSUMPTION` is: a standing assumption, stated on the interval.
- *A gate on rows per cluster.* The licensing cells of `T11` and `T12` drew at most 18 rows a cluster.
  More rows shrink the within-cluster noise that hides the problem: at 26 equal clusters the rare type
  covers .944, .936, .928 and .905 at 5, 10, 18 and 42 rows. The gate reads the design only, so it
  would not select on the outcome. It narrows the failure and does not remove it, and the new study
  measures sites of 30 to 140 rows, where the common and constant types pass. Not recommended.
  Eric chose against it on 2026-12-22.

**The number.** `p* = 1 - .05^(1/J)` solves `(1-p)^J = .05`: 25.9% at `J = 10`, 10.9% at 26,
7.2% at 40, 4.9% at 60, 3.0% at 100, 1.5% at 200. `p` is a share of clusters, not of patients. It
describes absence only. A more common type can still be drawn too few times: at 52 unequal clusters
`p*` is 5.6%, and a 10% type covers .90 for the `ate` and .89 for `ey1`. The note says so next to the number.

**Which `J`.** A type that responds to treatment shows only in clusters that hold rows of that arm. So
`J` is the smallest, over the arms the estimate reads, number of positive-mass clusters with at least
one row in the arm that has an observed outcome, within the estimate's stratum. (Rev 6: the
observed outcome was missing. A cluster whose outcomes in the arm are all missing or censored shows no
response.) A longitudinal regimen counts clusters with a row that follows it to an observed outcome. With treatment assigned by row this is
practically the cluster count. With 26 clusters assigned whole it is 13, and `p*` is 20.6%.

**Linear-remainder check.** Not applicable: no estimator, nuisance or interval changes.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/_support.py:266-317` | add `CLUSTER_POPULATION`, the condition text. Keep `outcome_conditions` for the outcome texts and add `support_conditions`, which returns those and this one. `_joined_reasons` keeps each condition once |
| `src/cleverly/_support.py:289` | add `_cluster_condition(key, kind)`: the text when `key.dependence` is `"clustered"`, `"t"` or `"below_floor"` and `kind != "point"`, for every engine |
| `src/cleverly/_support.py:3774-3800` | `support_for` appends it after the outcome condition and before the rate sentence, on supported and experimental records. It is never a reason for the experimental label |
| `src/cleverly/_support.py:409-440` | `_combine` compares records with the cluster text removed, as it does for the rate sentence, so a point-only and an interval record of one row still combine as supported |
| `src/cleverly/_support.py:380-387` | `combine_support` restores the text when the new estimate has an interval, its row is clustered and its parents were point-only. The text joins the returned record's `reason`, before the rate sentence. It never enters the local `reasons` list, whose entries make a record experimental |
| `src/cleverly/effect_curves.py:1278-1292` | `_score_support` takes whether the fit is clustered and adds the text: `score_assessment` builds its record outside `support_for`. The implementer checks `targeting_curves` and every other `Support(` constructor that a clustered fit reaches |
| `src/cleverly/inference/cluster.py` | `sampled_clusters(cluster, weights, rows, arms)`, the `J` of section 2, separate from the Kish record: `fit_effective_clusters` takes the smallest value over every arm and stratum, which is not one estimate's count. `absent_cluster_share(n_clusters, level=0.05)`, which refuses `J < 1` and a level outside (0, 1) |
| `src/cleverly/inference/influence.py:775-812`, `:2054` | `ClusterReference` calls the helper for each estimate, with that estimate's stratum rows (`_rows(name)`) and the arms it reads: one for `ey1` or `ey0`, two for a pairwise contrast, all for a natural-course or working-model estimate, none for a continuous treatment, and the follow indicators (`_follow_arms`) for a regimen. `ParameterEstimate.sampled_clusters: int \| None` holds it. A derived estimate takes the smallest of its inputs. `None` prints the condition without a number. The arms for this count live in their own mapping, never in `arms_of`: `effective()` and `reference_df` read that one (`:798`), so using it would move the df and the interval. The helper tells "no arms by design" (a continuous treatment: count every positive-mass cluster) from "arms not known" (`None`) |
| `longitudinal/estimator.py:6097`, `:6625`, `structural.py:2686`, `blip.py:1604`, `effect_curves.py:2220`, and point regimes | these callers pass no arms today. `:6097` calls `_follow_arms`. Each other one supplies its arms or passes "arms not known", so no note counts every cluster when only some carry the arm |
| `src/cleverly/_summary/_estimates.py:409-452`, `_summary/vocabulary.py` | a note `cluster_population`, separate from `outcome_assumption`, grouped by `sampled_clusters` |
| `src/cleverly/inference/_summaries.py:211-249` | the marks become "binary only", "rare costs" and "see cluster note", and these condition marks are dropped before the interval is. The `experimental` mark is never dropped. The condition stays in `support.reason` and the summary |
| `src/cleverly/inference/_summaries.py:555`, `:687`, `sensitivity/_summaries.py:1012` | the band, bootstrap and E-value summaries print the cluster text under `cluster_population`, not `outcome_assumption` |
| `src/cleverly/_summary/_estimates.py:133` | `additional_support_reason` strips the text only where the estimates note carries it |
| `src/cleverly/estimators/tmle.py:851` | keeps `outcome_conditions`, so no Python warning is added |
| exported rows, rebuilt reasons, assessment, simulation and plots (the callers that review 1 marks "right") | read `support_conditions` |
| `src/cleverly/_support_rows.py:2912` | `MEASURED_LIMITS` for `T11.in_sample`, `T11.stacked` and `T12`, from the committed study: every rare-cell coverage, and that 13 clusters are not cleared |
| `src/cleverly/_support_rows.py:8888` | `EXEMPT_STUDIES` entry: the study qualifies rows and licenses none |
| `tests/studies/evidence/support_dispositions.py:53,1497,1574`, `red_cells.py`, `tests/unit/test_support_dispositions.py:380,440` | `ROW_STUDY` maps a study to one or more studies, here `clustered-few-cluster-tmle` and `clustered-in-sample-tmle`, and the test reads it so. Each red gets a `DISPOSITIONS` entry, "supported with a stated limit", and the owner joins `LIMIT_OWNERS` and `red_cells.OWNERS`. A red cell that matches no support row (the 104 unequal cells) is exempt from the disposition rule by a named reason, and stays in the owner ledger |

Condition text:

> A clustered interval assumes that the sampled clusters represent the population of clusters. A kind
> of cluster that responds differently may be absent, which the data cannot show, or drawn too few
> times. The interval can then miss the population effect, however many rows each cluster has.

Note text (26 clusters, treatment assigned by row):

> ate: this interval describes a population of clusters from 26 sampled ones. A kind of cluster that
> makes up 10.9% of the clusters in the population is absent from 1 in 20 such samples. This is not a
> safe limit. A more common kind can be drawn too few times, and the interval can still miss too
> often: in simulations where 10% of clusters responded, 95% intervals covered as little as {X}%
> (26 clusters of unequal size). More rows in the same clusters do not help.

`{X}` is the lowest coverage over `ate` and `ey1` of every issued interval in the rare cells of the
committed study, whatever its label. A test reads the value and its design from the artifact. With
treatment assigned by cluster the note says "from 13 sampled clusters in the smaller treatment group",
for one arm "from 32 sampled clusters in that treatment group", and for a regimen "from 13 sampled
clusters that follow the regimen".

**No Python warning.** `BOUNDS_ASSUMPTION` is the precedent: a standing assumption stays silent
(`estimators/tmle.py:852`), and nothing the user does would clear this one.

**Switching the label rule (not needed: Eric kept the label, 2026-12-22).** With the size gate, one design option is added beside
`CLUSTER_SIZE` and `CLUSTER_COUNT`: the rows of the largest positive-mass cluster, with a
`CLUSTER_ROWS` limit of 18 on `T11.in_sample`, `T11.stacked` and `T12`, the largest cluster their
licensing cells drew. `test_cluster_limits.py` recomputes it. The card names a mean of 18 rows, and this
reading is stricter, so it would need Eric's confirmation. The switch also changes the
labels of every study cell to experimental, so the dispositions become "experimental" (with the row shortfall or `NO_SHORTFALL` entries that needs), the supported
counts in `composition.csv` and the row limits change, and tests that pin a supported label above
18 rows move. The condition, the note with `{X}`, the study's laws, gates and replications do not
change. The switch costs no rerun: labels are recomputed from the design.

## 4. Tests

New `tests/unit/test_cluster_population.py`, plus updates to the pinned texts in
`test_outcome_tail_grid.py`, `test_support_label.py` and `test_support_surfaces.py`.

- **Where it applies.** Every row on the three clustered tiers carries the condition on each interval
  kind and not on `point`. Every `iid` and replicate row does not.
- **No relabelling.** Label, row, evidence and limits of every registered key equal those with
  `_cluster_condition` patched to return nothing.
- **Combinations.** For every clustered row, a point-only and an interval record combine as supported
  and keep the text once, and a derived interval of point-only parents carries it. One mutation removes
  each step, and the test fails on it. The derived record's label, row, evidence and limits equal those of
  `4940e26b` on every clustered row with a derived kind.
- **Entry points.** A walk over the public estimators and functions that accept clusters
  (`score_assessment` and `targeting_curves` included) finds the condition on every clustered interval.
- **No outcome reading.** A sample with no responsive cluster and one with some carry the same
  condition and note.
- **The count.** 26 clusters with 6 at zero weight read 20. Strata of 10 and 30 read 10 and 30, each on
  its own estimate, and 40 on the pooled one. With 8 clusters treated whole and 32 control, `ey1` and
  `ate` read 8 and `ey0` reads 32. A pairwise contrast of three arms ignores the third. A regimen
  few clusters follow reads those. A caller that passes no arms prints no number.
- **The interval does not move.** On the 8 and 32 example, `reference_df`, status and `ci` of `ate`, `ey1` and
  `ey0` equal those of `4940e26b`. The mutation that puts the arms in `arms_of` fails it.
- **The number.** `absent_cluster_share` against `(1-p)^J = level` and against simulated absence. The
  note always holds "This is not a safe limit".
- **Surfaces.** One fit each for in-sample, stacked, fold-evaluated and `LTMLE`: the condition appears
  once in the summary, exported row, assessment, interval plot and E-value, and again after a derived
  contrast, a save and load, a cluster bootstrap and a retarget. With a binary outcome both
  conditions show once, under their own notes. The repr keeps its interval in the binary, unbounded continuous,
  experimental and stratum-named cases.
- **Distinct checks.** Treatment assigned by cluster, one arm in few clusters, and one dominant cluster
  each give the label and reason they give on `4940e26b`, with the condition beside them.
- **Silence control.** With `_cluster_condition` patched, the EFA-055 fit is supported and says nothing,
  and the surface tests fail.
- No new Python warning on a clustered fit. Review 1 saw two `test_smoke_cells_run_and_checkpoints_load`
  failures on its prototype and did not diagnose them, so the branch runs those tests.

## 5. Study: `clustered-site-composition`

Python only, `reporting`, no comparator: no implementation claims this interval under rare types.

**Law.** `W ~ N(0,1)`, `A ~ Bernoulli(.5)` by row, `Y(a) = 1[V < .10 + effect × a × B_j]`, `B_j`
independent of size. Truths are exact. Both nuisances are main-terms logistic regressions in `W`
and `A`, correctly specified.

| factor | levels |
| --- | --- |
| type | rare (10%, effect .60), common (50%, effect .60), constant (every cluster, effect .06) |
| sizes | equal (42 each), unequal (blocks of 140, 70, 5 × 30, 6 × 31, ratio 3.33) |
| clusters, in-sample | 26, 52, 104 |
| clusters, stacked | 26 |

Each fit reports `ate`, `ey1` and `ey0`, so 24 draw cells give 72 positive cells. `ey0` is a
constant-risk target inside every draw. The unequal cells at 104 clusters match no row today, and
are read as experimental intervals.

**Arms and gates**

| arm | role | rule |
| --- | --- | --- |
| reported interval | positive, every cell | the registered few-cluster rule: exact 99% lower end of coverage at least .90, and bias inside .25 SD |
| reported interval at 104 equal clusters | positive, all nine cells | also the calibration band that `T12`'s own study gates at 100 clusters: the 99% SE-ratio interval inside .93 to 1.07 and the exact 99% coverage interval inside .92 to .98 |
| IID SE on the same point | control, on `ate` and `ey1` of the rare and common types | the registered paired rule: IID to cluster SE ratio upper end below .80, and the positive's SE-ratio upper end at most 1.20 |

The band is reported and not gated at 26 and 52 clusters, as in the registered studies, where the t
reference is conservative. The constant type and `ey0` have no within-cluster correlation, so an IID
control there could not fail, and none is declared.

**Declared red reading.** The cells marked "red" below are a predicted finite-sample shortfall, under
`guide/studies.md` "Sizing". They stay gated and red, owned by a new `X238-rare-clusters` row under F28.
The declared cause is that few or no responsive clusters are drawn. It is tested, not assumed: the
reading holds only if

- coverage among draws with fewer responsive clusters than expected (`J × p`) is below coverage among
  the other draws, with disjoint exact 99% intervals, and the other draws reach .95,
- the upper end of the 99% interval of the root-mean-square SE over the empirical SD is at least 1, so a
  standard error that is too small is a defect suspect and not this shortfall. (Rev 5: the gated SE
  ratio reads the mean SE. The pilots read the root mean square, and in the rare cells the mean is up
  to .1 lower with a right variance, so a clause on the mean would fail a correct standard error.)
- the coverage is not below the pilots' 99% predictive interval in the table, so a red far deeper than
  predicted is a suspect (a .005 chance per cell when nothing is wrong, about .04 over the eight declared red),
- the bias clause and both control clauses pass on the same cell,
- the absolute standardized bias plus its 99% Monte Carlo margin is at most .10 (rev 6, design
  review S2: the gate's .25 would let a wrong target pass as this shortfall),
- the mean leverage multiplier is within .012 of the value worked out by hand for the design, and every
  row reads the design's reference degrees of freedom (rev 6, S1: a lost correction or a normal
  reference would look like the shortfall). A row with a wrong SE or reference, or an interval that
  does not use that reference, stops the run, and
- the common and constant cells of the same sizes, count and splitting pass.

The design test applies the reading to simulations at 26 equal and 52 unequal clusters. It holds with
the right standard error, and fails with every standard error multiplied by .9. The SE clause is also
asserted alone, on `ate` at 52 unequal clusters with standard errors multiplied by .95, which no other
clause catches.

A cell marked "not predictable" takes the same reading if it is red. Any other red, a rare cell marked
"green" included, is a defect suspect, and nothing is registered until it is diagnosed. No cell is
re-sized, dropped or relabelled after a verdict.

Predictions pool every draw of the same law over all the pilots, with the pilot's own error counted (a beta predictive draw).
A cell is "red" below a .10 chance of passing, "green" above .95, and otherwise "not predictable".

| rare cell | draws | `ate`: coverage, chance to pass, predictive interval | `ey1`: the same | declared |
| --- | --- | --- | --- | --- |
| 26 unequal, in-sample | 9,000 and 8,000 | .897, .01, .886 to .908 | .879, .00, .866 to .892 | both red |
| 26 unequal, stacked | 2,000 | .886, .00, .864 to .904 | .866, .00, .844 to .886 | both red |
| 26 equal, in-sample | 5,000 | .915, .92, .902 to .927 | .899, .05, .886 to .912 | `ate` not predictable, `ey1` red |
| 26 equal, stacked | 2,000 | .910, .59, .890 to .926 | .897, .06, .876 to .915 | `ate` not predictable, `ey1` red |
| 52 unequal | 2,000 | .897, .07, .877 to .915 | .890, .01, .869 to .908 | both red |
| 52 equal | 1,000 | .938, 1.00 | .931, .99 | both green |
| 104 unequal | 6,000 | .924, 1.00 | .914, .92, .902 to .926 | `ate` green, `ey1` not predictable |
| 104 equal, with the band | 5,000 | .943, 1.00 | .936, 1.00 | both green |

The [split pilot](pilot/split.txt) checks that the declared reading can hold: over five rare designs
coverage is .77 to .86 with fewer responsive clusters than expected and .98 to 1.00 otherwise.

A green cell clears the .90 floor. It does not show nominal coverage, so the page and the row limits
quote every rare-cell coverage, green or red.

**Reported beside the gates**, in `composition.csv` per cell: attempts, failed fits, issued,
supported and experimental intervals, warnings by class, convergence holds, and coverage with its
exact 99% interval overall, among supported, and by number of responsive clusters. The conditional
rows are descriptive. A cell is flagged for a convergence hold only when over 1% of its draws warn
(rev 6, S3), and the flag means that no conclusion on its bias is drawn.

**Primary scenario.** The plan named none. It is `common_unequal_j52` at 2,000 replicates.

**13 clusters.** The audit's 13-site cells keep their convergence holds: no conclusion on bias, and no
clearance of the interval. This study has no 13-cluster cell and does not lift them. The study page and
the row limits say so.

**Replications.** 10,000 per draw cell, and 20,000 for the three at 104 equal clusters, where the band is
gated. A positive passes the coverage gate at 9,078 hits of 10,000, or 18,110 of 20,000.

**Pass probability.** Over every cell declared green, rare ones included, the misses of the coverage
gate, the band and the control ceiling sum to .055 at the pilot readings, so those cells all pass
with probability at least .94. The largest term is the band of `ey0` at 104 equal clusters of the
constant type (.043). At an SE ratio of 1 and coverage .95 the sum is below .001. With the declared
shortfall the chance that every cell is green is 0. The bias clause and the paired IID ratio are far
from their limits (largest bias .08 SD against .25, largest ratio .51 against .80), and the design test
computes both. It recomputes every number here from the committed pilots
([the script](pilot/predict.py)).

**Budget.** 270,000 fits, 60,000 of them cross-fitted. Pilot 3 ran 25,000 fits in 362 s on 4 cores,
so the study takes about 1 to 2 hours on one 4-core cloud session. One runner, one shard.

**Existing studies.** All stand. No estimate, interval or gated statistic changes, and none is
rerun. The pending rerun of `clustered-few-cluster-tmle` stays with its owner.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added, and no sweep kind.
Every plot and operation keeps its answer. Those that already print outcome conditions (interval
plots, zipper, diagnostics, sensitivity curves, E-value, omitted variable, positivity,
`result.assess()`, simulation) print the cluster condition for a clustered fit, tested in section 4. Review 1's caller table was
checked against the code and is adopted.

## 7. Docs

- `docs/user-guide/inference.md` "Clusters": what an interval says about a population of sites, what
  it cannot say when a kind of site is absent, `p*` beside the measured coverage, and what to do (compare the
  sampled sites with the target sites; report the result for sites like those sampled).
- `docs/technical-reference/inference.md` "Clusters": the absence argument, why no gate, the
  readings.
- `docs/user-guide/reading-output.md`: the new note and mark.
- `docs/user-guide/longitudinal.md` ("Clustered units and survey weights") and
  `docs/user-guide/data-design.md` (the cluster bullets).
- `docs/technical-reference/scope-and-refusals.md:440`, beside the outcome conditions.
- `docs/api/exceptions.md`: the cluster condition raises no warning.
- `docs/technical-reference/method-evidence/clustered-site-composition.md`, and the evidence, index,
  validation-grid and red-cell pages.
- `docs/roadmap.md`: F28 names the limit; the `X238-rare-clusters` owner row.
- Then `python -m tests.docs_impact`, as `guide/process.md` step 6 says.

## 8. Order of work

1. Condition, helper, note and tests. 2. Implementation review. 3. Study module, design test and
declaration. 4. Design review, run, read. 5. Limits, docs, docs review. 6. PR, after the 0.2.12
release PR is in.

X237 (EFA-054) also adds a qualification to a support record. Whichever row lands second merges
main and reuses `support_conditions`.

## 9. Open questions

1. *Should a clustered interval read experimental above the 18 rows a cluster that the licensing cells
   drew?* No. Eric chose "Keep supported, state the limit" on the decision card, 2026-12-22, for the
   reasons in section 2.
2. *Should the label fall below some cluster count?* No. No count removes the failure.
3. *Should the fit raise a Python warning?* No, for the reason in section 3.
4. *Should every clustered row carry the condition?* Yes. The argument uses only independent clusters,
   and the pilots show it on `T11.in_sample`, `T11.stacked` and `T12`.
