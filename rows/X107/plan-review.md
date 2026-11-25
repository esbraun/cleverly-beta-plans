# X107 plan review (rev 1)

**Verdict: amend then implement.** Counts: blocker 0, major 4, minor 7, nit 0.

Reviewed against cleverly-tmle `d30703e` with `git show d30703e:<path>` (base copies in
`/tmp/claude-0/x107-review/base/`). The shared working tree at `/home/user/cleverly-tmle` gained
uncommitted part (a) edits to seven files while this review ran (`git status`: README.md, the
three getting-started pages, `docs/workflow.md`, `tests/unit/test_cluster_status.py`,
`tests/unit/test_documentation_runtime.py`). Nothing below reviews those edits, but finding 1 is
already visible in them.

Commands used for numbers (all with `.venv/bin/python` from `/home/user/cleverly-tmle`):

- `scripts/qs.py`: runs every base quickstart fence except `assess()`. Output: `psi 1.512865...
  ci (1.42239..., 1.60336...) lo_w 0.090473 hi_w 0.090499`, `skew_t 1766.85`,
  `Support(label='supported', reason='Row T01.continuous covers this configuration.',
  evidence=('canonical-tmle', 'omitted-variable-bound-plugin-se'), row='T01.continuous')`.
- `scripts/wf.py N SIZE`: runs every base workflow fence on
  `make_clustered(n=N, cluster_size=SIZE, seed=7, family="binomial")`, then the plan's added calls.
  At `200 10` (the doc test's shrink of n=400): fences ok in 1.6 s, `clusters 20`,
  `status influence_curve`, `support experimental` ("Nearest row: T10.cluster_average ...,
  differing on dependence"), overlap and `result.plot()` ok, `notes` gives the experimental note,
  `refute ok 1.6 s`, `benchmark ok`, `PlannedFits(fits=20, candidate fits=360, exact)`,
  `study.summary()` prints the design table. At `400 10`: `clusters 40`, `support supported`
  ("Row T10.cluster_average covers this configuration."), `notes: ()`, `refute ok 1.7 s`, and
  `-W always` counts 0 PositivityWarnings (10 at n=200).
- `scripts/band.py`: the page's method with `simultaneous=False` and with `None` on the
  clustered ATE gives the same `ci (-0.08378, 0.23789)`, the same `to_frame()` columns and no band.
- `scripts/proto.py`: default `result.summary()` has no protocol line. `summary(detail="full")`
  prints `Population: Adults discharged home ...`. `result.identified_effect.protocol is not None`
  is True and `hasattr(result, "protocol")` is False.
- `make_clustered(n=400, cluster_size=10, seed=7, family="binomial")` has columns
  `['Y', 'A', 'W1', 'W2', 'cluster']`, 40 clusters, all of size 10. At n=200 it has 20 clusters.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_support_rows.py:61-63` `CONTINUOUS = ("gaussian", "unbounded")`; `:340-398` plug-in rows and `_plugin_evidence`; `:401-420` `T01` | true. "unbounded" means no `q_bounds` declared (`_support.py:725-729`), not an unbounded law |
| canonical study `:27` bounded continuous law, `:58` ATE coverage 0.9481, 1,600 replications at n = 1,000 | true. Its manifest records `cleverly_version 0.1.0`, and the page lists "pointwise 95% Wald" intervals |
| the omitted-variable plug-in study calibrates the bounds, not the ATE interval | true (`_plugin_cells` names `interval_calibration/..._lower/_upper`) |
| the skew-t was measured on unbounded laws C1 to C3 | partly false: C2 is a Beta outcome, which is bounded, and C1 to C3 are stratified TMLE fits (`asymmetric_wald_laws.py:602-603`) |
| quickstart prints 1.513, [1.422, 1.603], note [1], `skew_t`, df 1766.8, `supported` by `T01.continuous` | true (`qs.py`) |
| GS-S1 interval wording scoped to "continuous outcome, no clusters"; binary takes range-logit or MOVER | true (`inference.md` Small-sample scale, lines 41-118). The widening follows the influence curve's skewness |
| `provenance.py:1-18` records no commit; `Runtime(run_id=)` at `methods.py:852-872` | true |
| `pyproject.toml:48-51,74` extras; pyarrow only in `dev` | true |
| `test_documentation_runtime.py:156-235` `_FRAME`/`_WORKFLOW`, `:296-315` `PRELUDES` | true. `_FRAME` is also the `data-design.md` prelude, so only `_WORKFLOW` can go |
| `test_cluster_status.py:681-718` pins its own settings | true. It builds `unequal_clusters(make_clustered(...))` with `W1, W2` |
| sphinx-design dropdown enabled; doc test runs fences inside it | true: `sphinx_design` and `colon_fence` in `docs/conf.py:29,54`. `FENCE` (`tests/documents.py:115`) matches a column-0 `` ```python `` inside a `:::{dropdown}` |
| `PointTreatment` keywords `missingness`, `treatment_missingness`, `strata`, `treatment_kind`, `outcome_family`, `weights`, `mechanism_law` | true (`study.py:622-642`, the class starts at 489) |
| `mechanism_law` only beside `treatment_probabilities` (W-04) | true (`study.py:644-651`) |
| five designs exported | true |
| `CrossFitting` defaults 10 and 5 | true (`methods.py:598-599`) |
| `Inference(simultaneous=None)` means the engine default (a band for multi-parameter results) | true (`methods.py` docstring). For one ATE, `False` and `None` give the same result (`band.py`) |
| `cleverly.plotting.overlap(result)`, `result.plot()`, `notes(fig)` | true. The doc test needs no extra headless setup: `docs/api/plotting.md` already draws in the same test |
| `refute()` affordable in the fast tier | true: 1.6 s at test size |
| `effect.planned_fits(random_state=...)` | true (`study.py:6597`) |
| `assess(arguments=, random_state=)` | true (signature printed) |
| anchors `learner-choices`, `count-the-model-fits-before-a-long-run`, `method-presets`, `read-the-support-label`, `sensitivity-analysis`, `observation-weights-are-not-estimand-weights`, `set-up-your-environment`; `user-guide/capabilities.md` exists | true |
| `variable_importance` has its own section in `methods-learners.md` | false: it is a paragraph under "Count the model fits before a long run" (line 341) |
| W-11: each family has an exported class | false for the dose curve (`cleverly.dose_response.DoseResponse`, `cleverly.estimators.DoseResponseTMLE`) and for competing events (`causes=` on a design) |
| the last PR removes X107 from the roadmap's documentation table | false: `docs/roadmap.md` at `d30703e` has no X107 section and no documentation table |
| quickstart 1,790 words, workflow 1,331 | true (`wc -w`) |

## Findings

### 1. major: GS-S2 skips the gap the reviewer flagged, and the X124 question is too narrow

Evidence: the label's ATE coverage evidence is `canonical-tmle`. Its manifest
(`tests/canonical/tmle3/manifest.json`) records `cleverly_version 0.1.0`, and its page says
"intervals | pointwise 95% Wald". That run predates the skew-t default, so it measured the
symmetric normal interval. `support_for` gives every unclustered interval the kind `"wald"`
(`_support.py:1515`: `"wald_t" if reference_df is not None else "wald"`), so the skew-t
interval reads `supported` under a row whose study never computed it. The asymmetric study is not
on the row. Its C laws are stratified fits (`asymmetric_wald_laws.py:602-603`), and
`inference.md` (lines 112-117) says the tail clause covers stratified level means and stratum
effects, while every other target has only the containment. The plan sends X124 only the
bounded-versus-unbounded question. The scope says to send "any regeneration question" to X124,
and the reviewer named this one. The uncommitted working-tree quickstart already says "the
coverage study behind this fit's `supported` label | the ATE interval covers the true ATE in
94.81%", which implies the printed interval was measured.

Remediation: (a) In the GS-S2 rows, say the canonical study measured the symmetric 95% interval.
The printed interval contains the t interval, which contains that symmetric interval
(`inference.md` line 104), so its coverage is at least the symmetric interval's coverage on the
same samples. That sentence is true and short. Say the asymmetric study measured the widening on
stratified fits, not on this one. (b) Widen the X124 message: does `T01.continuous` license a
skew-t interval through kind `"wald"` when its study measured the symmetric interval, and should
`canonical-tmle` be rerun under the current default? Keep "the label's study used a bounded law"
too. State that the support key's "unbounded" means no declared `q_bounds`.

### 2. major: W-03's replacement sentence is false

Evidence: `proto.py` shows the default `result.summary()` prints no protocol, and only
`summary(detail="full")` prints its fields. The base page (lines 84-85) already says so. The plan's
text "so every fitted result's summary prints it" contradicts that.

Remediation: "onto the identified effect, so `result.summary(detail="full")` prints it and a
program reads `result.identified_effect.protocol`".

### 3. major: W-05's replacement names "settings" that `Provenance` does not record

Evidence: `Provenance` fields (`provenance.py:186-198`) are the `cleverly`, Python and package
versions, platform, time, `n`, covariate and cluster counts, data and fold fingerprints,
`random_state`, `run_id` and the protocol fingerprint. They include no learner or method settings.

Remediation: "the package version, data and fold fingerprints and seed that `result.provenance`
records; `Runtime(run_id=...)` ties the fit to your own commit or job". Report the method settings
from the method object, which the page already shows.

### 4. major: GS-P1 would route "mediation" to a guide that has none

Evidence: `docs/roadmap.md` X5 says "`cleverly` reports controlled direct effects only". Natural
and interventional mediation are open roadmap work. The plan's family list has
"mediation/direct effects".

Remediation: list "controlled direct effects" only, linking `estimands.md#controlled-direct-effects`.
Do not use the word mediation unless the line says those effects are not available.

### 5. minor: W-02 drops the middle regime of the few-cluster rule

Evidence: `inference.md` Few clusters, and `wf.py` at 20 clusters: `status influence_curve` with a
t reference. The plan keeps two cases ("few clusters: a labelled experimental interval; fewer than
three: no interval"). A reader with 20 households would expect an experimental label from the
status and would not get one. CLAUDE.md: "A condition a claim needs stays."

Remediation: three plain cases with no numbers: with fewer households the interval uses a wider
t reference; below a floor that depends on the method it is labelled experimental
(`few_cluster_plugin`); with very few it is withheld. Link `inference.md#few-clusters` once.

### 6. minor: the W-01 practice table has consequences the plan leaves open

Evidence: `make_clustered` has two covariates and equal clusters of 10. The doc test rewrites
`n=400` to 200 (`Shrink`, `test_documentation_runtime.py:127-144`), which gives 20 clusters, and
the support label then reads `experimental` where the reader's n=400 reads `supported`
(`wf.py`). `TestTheWorkflowPageRunsOnUnequalClusters` says the page's "households differ in
size". With the generator, they will not.

Remediation: state the decision, not "if": the adjustment set becomes two named covariates
(`age`, `baseline_score`) and `site` goes. Any W-07 sentence that reads the label must describe
the reader-size fit (or use `cluster_size=5` so the shrunk table keeps 40 clusters). Update that
test's docstring to say it covers unequal households beyond the page, or rename the class.
`_WORKFLOW` goes and `_FRAME` stays (data-design uses it).

### 7. minor: GS-S1's numbers cannot be read off the printed output

Evidence: the printed interval is [1.422, 1.603] around 1.513, so a reader computes 0.091 below
and 0.090 above. The true half-widths are 0.090473 and 0.090499, so the upper side is the wider
one (`qs.py`). The widening follows the influence curve's skewness (`inference.md` lines 95-105), not
the outcome's normality alone.

Remediation: say the two sides differ by less than 0.0001 on this fit (or print four decimals in
the fence). Say the data show almost no skew rather than "because the outcome is close to normal".

### 8. minor: the roadmap step is based on an entry that does not exist

Evidence: `git show d30703e:docs/roadmap.md | grep X107` returns nothing, and the roadmap has no
documentation table. The X107 to X125 rows live only in `TRACKER.md`.

Remediation: no `docs/roadmap.md` edit. If the owner wants a record, add one
`roadmap-delivered.md` row that says "X107 never had a roadmap section", as X104's row does.
Otherwise close the row in the plans repo only.

### 9. minor: the test list misses the handoff gate and an edited test

Evidence: CLAUDE.md makes `pytest -q -n auto --dist loadgroup` the handoff gate, and it holds the
prose-ledger check. Plan section 4 lists only `-k` selections and `test_documentation_api.py`.
Part (a) may edit `tests/unit/test_cluster_status.py` (finding 6).

Remediation: each PR runs the fast suite, plus `pytest -q tests/unit/test_cluster_status.py -k
Workflow` when part (a) touches it.

### 10. minor: GS-S4 citations and coverage

Evidence: base `installation.md` has 69 lines. The extras sentence is at lines 11-18, and the
contributor block is at lines 40-58 and 68-69, not at `:27-34` and `:56-85`. `README.md:36` also
advertises `pyarrow.Table` input. The review cited it, and the plan leaves it out.

Remediation: correct the line references. In part (a), add the "Arrow input needs `pyarrow`" clause
at `README.md:36`, or link the installation sentence from there.

### 11. minor: part (c) details that will not hold as written

Evidence: W-09 in the scope includes vector treatments, and the plan's list leaves them out
(`treatment=` tuple and `continuous_treatment=`, `study.py:624,640`). In W-11, the dose curve and
competing events have no top-level class (see the claims table). W-16 has no heading to link.

Remediation: add one W-09 line on a vector treatment. In W-11, name the import path
(`cleverly.dose_response.DoseResponse`) or the design keyword (`causes=`) where no exported class
exists. Link W-16 to `methods-learners.md#count-the-model-fits-before-a-long-run`.

## Scope coverage (check 4)

Every scope finding has a change in the right part: GS-S1 to S5, W-01 to W-05 and the README
`q_bounds` spelling in (a); GS-U1 to U5 and GS-P1 in (b); W-06 to W-18 in (c). The only gap is
W-09's vector treatment (finding 11). Beyond that: no finding.

## Open questions

1. W-01 practice data: use the dropdown with `make_clustered`, with the two-covariate adjustment
   and the follow-ups in finding 6. A dropdown fence runs in the fast tier.
2. `Inference(simultaneous=False)`: drop it. For one ATE it changes nothing (`band.py`), and
   explaining a band on a single estimate costs words for no use. `test_cluster_status.py` can keep
   its own `simultaneous=False`.
3. GS-S2: send it to X124, but with the wider question in finding 1. The page wording in (a) is
   true either way only once it says the canonical study measured the symmetric interval.
