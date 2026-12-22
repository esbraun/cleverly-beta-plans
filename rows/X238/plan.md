# X238 plan: qualify clustered intervals for a population of clusters

Rev 1, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b`. The finding is EFA-055 ([scope](scope.md)).

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| EFA-055, its study report and its independent challenge (linked in [scope](scope.md)) | 4,502 of 5,000 supported intervals covered at 26 unequal sites, 61 of 350 when no responsive site was drawn |
| [pilot 1](pilot/main-pilot.txt), 1,000 draws a cell on `4940e26b`, fresh seeds | the finding holds on main, and is not specific to unequal sizes or to the t tier |
| [pilot 2](pilot/sizing.txt), 1,000 draws a cell | sizing readings for section 5 |
| `docs/technical-reference/inference.md`, "Clusters" and "Few clusters" | the shipped rules, and why no label may read the cluster totals |

No paper is cited. The theory below is elementary and derived here.

Pilot 1, in-sample ATE, binary outcome, treatment randomized by row, response `.10 + effect × A × type`.
Every interval of these seven cells was supported.

| cell | row | types | coverage (MCSE) | draws with no responsive cluster, and their coverage |
| --- | --- | --- | --- | --- |
| 26 unequal clusters (EFA-055) | T11.in_sample | 10% respond, effect .60 | .885 (.010) | 6.6%, .121 |
| 26 equal clusters of 42 | T11.in_sample | same | .906 (.009) | 7.4%, .122 |
| 40 equal clusters of 42 | T12 | same | .916 (.009) | 1.8%, 0 |
| 60 equal clusters of 42 | T12 | same | .920 (.009) | 0.1%, 0 |
| 100 equal clusters of 42 | T12 | same | .941 (.007) | none |
| 26 unequal clusters | T11.in_sample | half respond, effect .12 | .957 (.006) | none |
| 26 unequal clusters | T11.in_sample | constant effect .06 | .968 (.006) | none |

Pilot 2 adds stacked cross-fitted TMLE (`T11.stacked`) on the EFA-055 design. It fails too.

## 1. Scope

**Ships**

1. A stated condition on every clustered interval: support assumes that the sampled clusters
   represent the population of clusters, and a kind of cluster can be absent or rare in the sample.
   It joins `Support.reason`, so it reaches the summary, the exported tables, the assessment and
   the plots, as the outcome conditions of EFA-001 already do.
2. The number behind it: the largest share of the population that a kind of cluster can have and
   still be absent from 1 in 20 samples of the fit's cluster count (section 2).
3. A registered study, `clustered-site-composition`, that measures the interval by site composition.
4. The measured readings in the limits of `T11.in_sample`, `T11.stacked` and `T12`, and the docs.

**Does not change:** any estimate, standard error, interval, reference, floor, imbalance limit,
cluster count limit, convergence hold, or the arm checks. The label stays `"supported"` where it is
now (section 2 gives the reason).

**Out of scope:** replicate-weight fits (their design, not a cluster sample, defines the
population), unclustered fits, and a new interval construction.

## 2. Theory

**Estimand.** The patient-average effect in the population of clusters, unchanged. With cluster
type `B` independent of size it is `E[effect(B)]`. The effect conditional on the sampled clusters is
a different target, and conditioning on their types is not offered.

**Why the interval fails.** Under independent clusters the influence curve and its cluster-robust
variance are right, and consistency holds as the number of clusters `J` grows. The failure is in
the finite-`J` normal approximation. When a share `p` of clusters carries the effect, a sample holds
none of them with probability `(1-p)^J`, whatever the cluster sizes. On those draws the data have
the law of a study with no such type, so no statistic of the data can signal it. The interval is
short and centred on the wrong value.

**Why no gate.** For every `J` there is a `p` with `(1-p)^J` well above .05, so no cluster floor
removes the failure. A gate that reads the observed cluster totals would fire on draws that did
include a responsive cluster and pass the draws that did not, which lowers coverage among supported
fits. `inference.md` ("The effective number of clusters") gives the same argument for `T_w`. The
label therefore keeps reading the design, and the untestable part is stated as an assumption, as
`BINARY_ASSUMPTION` is.

**The number.** `p* = 1 - .05^(1/J)` solves `(1-p)^J = .05`: 25.9% at `J = 10`, 10.9% at 26,
7.2% at 40, 4.9% at 60, 3.0% at 100, 1.5% at 200. `J` is the raw count of positive-mass clusters the
estimate reads (the smallest over strata), not the effective count, because absence depends on how
many independent clusters were drawn and not on their mass. The text says that this is a statement
about absence, not a coverage guarantee: at 60 clusters a 10% type is almost never absent, and
coverage is still about .92 because few such clusters are drawn.

**Linear-remainder check.** Not applicable: no estimator, nuisance or interval changes.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/_support.py:266-317` | add `CLUSTER_POPULATION`, the fixed condition text. Replace `outcome_conditions` with `support_conditions`, which returns the outcome conditions and this one, and rename every caller (no alias) |
| `src/cleverly/_support.py:289` | keep `_outcome_condition(key)`; add `_cluster_condition(key, kind)`: the text when `key.dependence` is `"clustered"`, `"t"` or `"below_floor"` and `kind != "point"`, for every engine and key kind |
| `src/cleverly/_support.py:3774-3800` | `support_for` appends the cluster condition after the outcome condition, on supported and experimental records alike. It is never a reason for the experimental label |
| `src/cleverly/_support.py:306-317` | `_joined_reasons` keeps each condition once in a derived or combined estimate |
| `src/cleverly/inference/cluster.py` | `absent_cluster_share(n_clusters, level=0.05)`, returning `-expm1(log(level)/J)`; refuses `J < 1` and a level outside (0, 1) |
| `src/cleverly/inference/_summaries.py:211-249` | a short mark for the repr, `"cluster types may be absent"` |
| `src/cleverly/_summary/_estimates.py:409-452`, `_summary/vocabulary.py` | a note `cluster_population`, separate from `outcome_assumption`, grouped by `n_clusters`, with the share from the helper |
| `src/cleverly/estimators/tmle.py:847` | `_warn_outcome_tail` reads outcome conditions only, so the new condition raises no Python warning |
| the other callers of `outcome_conditions` (assessment, plotting, E-value, positivity, omitted variable, simulation, bootstrap, restricted means) | take the new name; each shows the condition once |
| `src/cleverly/_support_rows.py:2912` | `MEASURED_LIMITS` entries for the three rows, from the committed study. `EXEMPT_STUDIES` entry: the study qualifies rows and licenses none |

Condition text:

> Clustered interval support assumes that the sampled clusters represent the population of clusters.
> A kind of cluster that responds differently may be rare or absent in this sample, and the data
> cannot show that. The interval can then miss the population effect, however many rows each
> cluster has.

Note text (26 clusters):

> ate: read for a population of clusters, this interval rests on 26 sampled clusters. A kind of
> cluster that makes up 10.9% of the population is absent from 1 in 20 samples of 26 clusters. If
> clusters like that respond differently, the interval can miss the population effect. More rows in
> the same clusters do not help.

**No Python warning.** The condition holds for every clustered fit, so a warning would fire on each
one and say nothing about the data at hand. The summary note, the support reason, the assessment
and the exported table carry it.

## 4. Tests

New `tests/unit/test_cluster_population.py`, plus the callers' existing tests under the new name.

- Every registered row on the `clustered`, `t` and `below_floor` tiers carries the condition on each
  interval kind and not on `point`; every `iid` and replicate row does not.
- The label, row, evidence and limits of every registered key equal those with the condition
  function patched to return nothing. This proves that the change qualifies and does not relabel.
- Mutation control: with the function patched, the EFA-055 fit is supported and silent, and the
  presentation tests fail.
- A sample with no responsive cluster and one with some, same design: both carry the same condition
  and note. This pins that no text reads the outcome.
- One end-to-end fit each for in-sample, stacked, fold-evaluated and `LTMLE`: the condition appears
  exactly once in the summary, the exported row, the assessment, the interval plot and the E-value,
  and again after a derived contrast, a saved and loaded result, a cluster bootstrap and a retarget.
- A fit with both a binary outcome and clusters shows both conditions, each once.
- `absent_cluster_share` against `(1-p)^J = level` and against simulated absence. A stratified fit
  reads its smallest stratum, and zero-weight clusters do not count.
- No new Python warning on a clustered fit.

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
| reported interval | positive | the registered few-cluster rule: exact 99% lower end of coverage at least .90, and bias inside .25 SD |
| IID SE on the same point | control, on `ate` and `ey1` of the rare and common types | the registered paired rule: IID to cluster SE ratio upper end below .80, and the positive's SE-ratio upper end at most 1.20 |

The constant type and `ey0` have no within-cluster correlation, so an IID control there could not
fail, and none is declared.

**Declared red reading.** The rare-type `ate` and `ey1` cells marked red in the table below are predicted
red. The cause is section 2's absence argument and no defect: the matched common and constant cells use the
same code, sizes and counts and pass. They stay gated and red, owned by a new `X238-rare-clusters`
row under F28. The same reading covers any other red coverage clause on a rare `ate` or `ey1` cell. A red common, constant or `ey0`
cell, or any red bias or control clause, is a defect suspect, and nothing is registered until it is
diagnosed. No cell is re-sized, dropped or relabelled after a verdict.

**Reported beside the gates**, in `composition.csv` per cell: attempts, failed fits, issued,
supported and experimental intervals, warnings by class, convergence holds, and coverage with its
exact 99% interval overall, among supported, with no responsive cluster, with one, and with more.
The conditional rows are descriptive and never gated.

**Replications.** 10,000 per draw cell.

A positive passes the coverage gate at 9,078 or more hits. At the pilot 2 readings the chance that any
common, constant or `ey0` cell, or any control, misses its gate sums to below 1e-10, so the study
passes with probability above .99 outside the declared shortfall. The design test recomputes this
from the committed pilot, with the bias clause.

| rare cells (pilot 2 coverage, MCSE about .010) | `ate` | `ey1` | predicted verdict |
| --- | --- | --- | --- |
| 26 unequal, in-sample | .878 | .858 | red |
| 26 unequal, stacked | .862 | .854 | red |
| 26 equal, in-sample | .913 | .897 | `ate` green, `ey1` red |
| 52 unequal | .891 | .888 | red |
| 52 equal | .938 | .931 | green |
| 104 unequal | .924 | .920 | green |
| 104 equal | .939 | .941 | green |

A green cell here clears the .90 floor. It does not show nominal coverage, so the page and the row
limits quote every rare-cell coverage, green or red. No sample of the 52 unequal clusters needs to
lack the type for the interval to fail: only 0.6% did, and coverage was .89.

**Budget.** Pilot 2 ran 19,000 fits in 211 s on 4 cores. The study is 240,000 fits, 60,000 of them
cross-fitted, so it takes about 1 to 2 hours on one 4-core cloud session. One runner, one shard.

**Existing studies.** All stand. No estimate, interval or gated statistic changes, and none is
rerun. The pending rerun of `clustered-few-cluster-tmle` stays with its owner.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added, and no sweep kind.
Every plot and operation keeps its answer. Those that already print outcome conditions (interval
plots, zipper, diagnostics, sensitivity curves, E-value, omitted variable, positivity,
`result.assess()`, simulation) print the cluster condition for a clustered fit, tested in section 4.

## 7. Docs

- `docs/user-guide/inference.md` "Clusters": what an interval says about a population of sites, what
  it cannot say when a kind of site is absent, the `p*` table, and what to do (compare the
  sampled sites with the target sites; report the result for sites like those sampled).
- `docs/technical-reference/inference.md` "Clusters": the absence argument, why no gate, the
  readings.
- `docs/user-guide/reading-output.md`: the new note and mark.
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

1. *Should the label fall to experimental below some cluster count?* No. Section 2: no count
   removes the failure, and T12 at 60 equal clusters shows it. The condition states it at every count.
2. *Should the fit raise a Python warning?* No, for the reason in section 3.
3. *Should every clustered row carry the condition, or only T11?* Every one. The argument uses
   only independent clusters, and pilot 1 shows it on T12 and pilot 2 on `T11.stacked`.
