# X107 plan: front door pages (getting started and workflow)

Rev 2, 2026-11-25 (rev 1 plus the remediation section at the end). Code at cleverly-tmle main `d30703e` (0.2.8), the same commit the reviews read,
so every review citation still points at the right line. Docs only: no estimator, engine, target,
option or study changes, so plan sections 2, 4 (beyond doc-runtime tests), 5 and 6 of the template
reduce to "none" and say why below.

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| `rows/X107/scope.md` | parts (a) to (c) | the finding lists per part |
| `rows/X107/reviews/getting-started.md` | GS-S1..S5, GS-U1..U5, GS-P1 | evidence and proposed fixes |
| `rows/X107/reviews/workflow.md` | W-01..W-18 | evidence and proposed fixes |
| cleverly-tmle `CLAUDE.md`, `docs/development/writing-for-readers.md` | "Documentation writing", "Facts a reader page borrows" (`:67-95`) | reader rules, owner pages |
| `src/cleverly/_support_rows.py` | `:61-63` (`CONTINUOUS`), `:340-398` (`_plugin_evidence`), `:401-420` (`T01`) | what row `T01.continuous` covers |
| `docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md` | `:27`, `:58` | ATE coverage 0.9481 on a bounded continuous law |
| `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md` | `:1-40` | the skew-widened t was measured on unbounded skewed (C1 gamma, C2 Beta) and symmetric (C3 Laplace) continuous laws |
| `docs/technical-reference/method-evidence/omitted-variable-bound-plugin-standard-error.md` | `:1-30` | that study's cells calibrate omitted-variable bounds, not the ATE interval |
| `src/cleverly/provenance.py:1-18`, `src/cleverly/methods.py:852-872` | `Provenance`, `Runtime(run_id=)` | what a result records (no commit) |
| `pyproject.toml:48-51,74` | extras | `pandas`, `polars`, `plot`, `all`; `pyarrow` only in `dev` |
| `tests/unit/test_documentation_runtime.py:156-235,296-315` | `_FRAME`, `_WORKFLOW`, `PRELUDES` | how the fast tier runs the fences of these pages |
| `tests/unit/test_cluster_status.py:681-718` | `TestTheWorkflowPageRunsOnUnequalClusters` | pins the workflow fit's settings and calls |

Checked by running the quickstart at `d30703e` (`/tmp` script, `.venv` 3.13): the fit prints
estimate 1.513, interval [1.422, 1.603], note [1] on the skew-widened t; `result.to_frame()` has
`support = supported`, `interval_scale = skew_t`, `effective_df = 1766.8`; `result["ate"].support`
is `Support(label='supported', reason='Row T01.continuous covers this configuration.',
evidence=('canonical-tmle', 'omitted-variable-bound-plugin-se'), row='T01.continuous')`.

## 1. Scope

Three PRs, in order, each merging on its own: (a) accuracy, (b) the real-data path and routing on
the getting-started pages, (c) workflow coverage. (b) and (c) touch different files except the
README lines (only (a) touches README), so they do not conflict. Nothing is refused; no code
changes. A finding that needs code goes to X124 or X123 (scope rule).

GS-S2 resolution (read off the row, as the scope asks). The fit's label is `supported` by row
`T01.continuous`, whose ATE-interval evidence is the canonical study on a *bounded* continuous law;
the second study on that row calibrates omitted-variable bounds, not the ATE interval. The
skew-widened t that this fit prints was measured separately on unbounded continuous laws
(asymmetric-wald-intervals, C1 to C3). So the page's "No study covers this unbounded law" is false
as a statement about the label and true only in the narrow sense that no ATE-coverage study used a
linear-Gaussian law. The rewrite states: the package labels this fit supported
(`result.to_frame()` shows `support`), names the label's owner by link (results guide "Read the
support label" and the canonical study page), and says the interval construction has its own
study, linked. Whether a `T01.continuous` label on an unbounded law should rest on a bounded-law
coverage study is a code/evidence question: send it to X124 as a question, not fixed here.

## 2. Theory

None: no estimand, identification or interval changes. Every statistical sentence the pages keep
or add is checked against the owner page named next to it.

## 3. Changes, by part

### Part (a): accuracy (PR 1)

Files: `docs/getting-started/index.md`, `installation.md`, `quickstart.md`, `docs/workflow.md`,
`README.md`, the doc-runtime prelude and the cluster-status page test if the workflow fence changes.

- GS-S1, `quickstart.md:113` and `:162-166`. Replace "The Wald interval from that influence curve"
  with: the interval is built from the influence curve; for a continuous outcome without clusters
  the package uses a t interval that widens on the side the outcome's skew points to (printed note
  [1]); on this fit it is nearly symmetric (0.0905 each side) because the outcome is close to
  normal. Keep the three validity conditions. Link `inference.md#small-sample-scale`. Do not claim
  this for binary outcomes (they take range-logit/MOVER; say "for a continuous outcome").
- GS-S2, `quickstart.md:178` and `:214`. As in section 1. Add `print(result.to_frame())` to the
  estimate fence (or a separate one-line fence) so the `support` column is visible; one sentence
  reads it. Table row `:178` keeps the canonical study's numbers (they are its page's numbers) and
  says its law is bounded; row `:214` becomes "supported by the package's label; the label's
  coverage study used a bounded continuous law, and one sample cannot show coverage".
- GS-S3, `quickstart.md:62-70`, `:69`, `:177`. Use the printed names: well-defined treatment
  (consistency), no interference, no hidden confounding (no unmeasured confounding), overlap
  (positivity). Textbook name in parentheses once. "overlap" throughout the page.
- GS-S4, `installation.md:27-34`, `index.md:3-5`, `quickstart.md` opening. Name the extras
  `pandas`, `polars`, `plot`, and `all` (the three together). Say the quickstart needs a data-frame
  library (`cleverly[all]` or `cleverly[pandas]`); core alone raises `ImportError` naming them.
  One sentence: Arrow input (`pyarrow.Table`, Arrow-backed pandas) needs `pyarrow` installed
  separately.
- GS-S5, `installation.md:56-85`. Replace "Development install" and the conftest sentence with one
  sentence linking `development/contributing.md#set-up-your-environment`. Keep "Verify the import".
- W-01, `workflow.md:48-62`, `:176-178`. Add a short "The data" fence before the step 2 fence,
  inside a `{dropdown}` (sphinx-design is enabled; check `docs/conf.py`) titled "Build a practice
  table", that makes `data` from `make_clustered(n=400, cluster_size=10, seed=7, family="binomial")`
  plus a uniform `sampling_weight` and renames to the page's columns. The prose says "`data` is
  your table; to follow along, build a simulated one". If the adjustment set must shrink to the
  generator's two covariates, change the step 2 fence to two named covariates. Remove the
  page-specific "40" and "households differ in size" claims (W-02 makes them conditions).
  `PRELUDES["docs/workflow.md"]` drops `_WORKFLOW` if the page now builds `data` itself (the
  binary-outcome `_FRAME` prelude is then unused by this page; delete `_WORKFLOW` if no other page
  uses it).
- W-02, `workflow.md:180-186`. Keep the status name `few_cluster_plugin` and the two plain
  conditions (few clusters: a labelled experimental interval; fewer than three: no interval and the
  reason in its place), drop the numbers 39 and 10, link `inference.md#few-clusters` once.
- W-03, `workflow.md:83`: "onto the identified effect, so every fitted result's summary prints it
  (`result.identified_effect.protocol`)".
- W-04, `workflow.md:70-71`: "With `treatment_probabilities=` and weights that are not all equal,
  the design also names `mechanism_law=`".
- W-05, `workflow.md:174-176`: replace "package version or commit" with "the package version, data
  fingerprint and settings that `result.provenance` records; `Runtime(run_id=...)` ties the fit to
  your own commit or job".
- GS-U1 spelling, `README.md:119`: "`q_bounds=(lower, upper)` in `estimate()`" (one spelling, the
  keyword the quickstart uses). `workflow.md:140` keeps `Targeting(q_bounds=...)` but says it goes
  in `TMLEMethod(targeting=...)`, matching that page's method object.

### Part (b): real-data path and routing on getting started (PR 2)

Files: `docs/getting-started/index.md`, `quickstart.md`. Whole-page rewrite of both, so the reader
review runs.

- GS-P1: `index.md` becomes a short "pick your path" page: the quickstart for one treatment and one
  outcome, then one line per other family (time-to-event, repeated treatments, policies and doses,
  effects that vary with covariates, trial with external data, mediation/direct effects), each
  linking its user guide page and its example notebook. No copy of the examples table; link
  `examples/index.md` for the full list. Keep the toctree.
- GS-U1: new section "On your own data" after the result reading: one cross-fitted call on a
  binary outcome (needs no `q_bounds`) with small explicit learners so it runs in the fast tier;
  one sentence naming the default library (three scikit-learn candidates, `learners/library.py:32`)
  and its cost (tens of seconds to minutes per fit); one `q_bounds` spelling for a continuous
  outcome. Link `methods-learners.md#learner-choices` and `#count-the-model-fits-before-a-long-run`.
- GS-U2: after the 0.514 paragraph, the `result.sensitivity.benchmark(covariates=["discharge_risk"])`
  call with one reading sentence; one sentence reading the E-value row; links to
  `results-assessment.md#sensitivity-analysis` and `examples/plots.ipynb`.
- GS-U3: one paragraph on the methods table: the other listed methods answer the same question,
  when one is the reason to switch (one clause each, from `methods-learners.md#method-presets`),
  and `effect.available_methods()`.
- GS-U4: link `reading-output.md` at the first printed table; replace the inline explanation of
  the Checks, Results and Not-run tables (`:189-193`) with two sentences and the link. Add
  `data-design.md` and `capabilities.md` (check the file name) to "Choose the next path".
- GS-U5: comment beside the rename, "With your own data, load your table here, such as
  `pd.read_csv(...)`", and a link to `data-design.md`.

Word budget: the quickstart is 1,790 words; (b) must not push it past about 2,200. Trim repeated
caveats to pay for the new sections.

### Part (c): workflow coverage (PR 3)

File: `docs/workflow.md`. Whole-page rewrite, so the reader review runs. Headings lose their
numbers (R13) and become landmarks: "Write down the question", "Describe the data", "Pick the
estimand", "Check what the question needs", "Configure the fit", "Check the fit", "Report the
result and its limits", "Over time and survival", "Where next".

- W-09: a short list under the design fence: `missingness=` (outcome-observed indicator) and
  `treatment_missingness=`, `strata=`, `treatment_kind="continuous"`, `outcome_family=`; one line
  on what `weights=` means (probability weights that restore the target population) linking
  `data-design.md#observation-weights-are-not-estimand-weights`. Verify each keyword at
  `study.py:518-585` before writing it.
- W-10: `print(study.summary())` after the `CausalStudy(...)` fence, one sentence on what it shows.
- W-11: replace the target-family sentence with a two-column table (question | estimand and guide)
  covering arm contrasts, counterfactual means, policies (MTP, incremental), dose curves, treatment
  rules, conditional effects, population attributable risk, natural course, controlled direct
  effects, regime contrasts, survival risks and RMST, competing events, trial with external data.
  Each row names the exported class and links the guide section. Verify each class is exported.
- W-12: one sentence naming all five designs with links.
- W-13: two sentences on other methods: `available_methods()` lists them; when to switch, linking
  `methods-learners.md#method-presets`.
- W-14: "Learners and cost" paragraph: the default library and its cost, the fold defaults (10 and
  5, verify at `methods.py` `CrossFitting`) and why the page uses 5 and 3 (speed on a small
  table), and `effect.planned_fits(random_state=...)` with a link to
  `methods-learners.md#count-the-model-fits-before-a-long-run`.
- W-15: one sentence on `result.to_frame()` and `result["ate"]`; either explain
  `Inference(simultaneous=False)` (verify the default's meaning in the `Inference` docstring) or
  drop it from the fence; name `restored.replayability.summary()`. Dropping it requires updating
  `test_cluster_status.py:706` only if that test mirrors the page; it pins its own settings, so it
  can stay.
- W-06: a "Look at it" fence: `cleverly.plotting.overlap(result)` in the checks step and
  `result.plot()` with `cleverly.plotting.notes(fig)` in the report step; "most results" (the
  adaptive TMLE result has no `plot()`). Verify the call signatures in `docs/api/plotting.md`.
  The doc test must run them headless (matplotlib Agg; check how `plots.ipynb` tests do it).
- W-07: a paragraph in the report step on the support label, `to_frame()["support"]`, linking
  `results-assessment.md#read-the-support-label` and `reading-output.md`.
- W-08: one fence with `result.diagnostics.refute()` and
  `result.sensitivity.benchmark(covariates=[...])`, one sentence on `assess(arguments=...,
  random_state=...)`, link `results-assessment.md#sensitivity-analysis`. Refute refits: keep its
  cost small on the practice table and check the fast-tier time (target under 20 s for the page).
- W-16: one optional sentence in the configure step naming `variable_importance` with a link to
  its section in `methods-learners.md`. Low priority; include only if it fits in one sentence.
- W-18: "Over time and survival": steps from the estimand on are the same for
  `LongitudinalTreatment` and `TimeToEvent`; what differs is the design (node-ordered roles,
  censoring, horizon) and the estimand (`RegimeContrast`, survival risks). One short fence or
  none; link `longitudinal.md`, `survival.md`, `trial-with-external-data.md`.
- W-17: closing "Where next" list keyed to the reader's situation.

Word budget: 1,331 words now; target at most about 2,300 after (c), using tables where rows are
compared and links instead of explanations.

## 4. Tests

- The fast tier already executes every fence of these pages (`test_documentation_runtime.py`,
  `PRELUDES`). Each PR runs `pytest -q tests/unit/test_documentation_runtime.py -k "quickstart or
  workflow or installation or getting or readme"` and `tests/unit/test_documentation_api.py`.
- The link test resolves anchors against headings; every new anchor is checked by
  `python -m tests.prose` and `nox -s docs` (`-W`).
- New code fences need a `PRELUDES` entry or must run standalone (project memory: "new doc code
  fences need a PRELUDES entry"); the existing keys for these pages cover added fences on the same
  page.
- No exact-law witness applies: no sign, mask or guard changes.

## 5. Studies

None. Docs only; no result-determining change.

## 6. Plots and assessment

None added. The pages only call existing operations; the plot result matrix and sweep kinds do
not change.

## 7. Docs procedure per PR

`python -m tests.prose`, judge each finding, `python -m tests.prose --update`, record `accepted:
<reason>` in `tests/prose-report.md`; `nox -s docs`; ruff format over the tree; reader review
(writing-for-readers.md) for (b) and (c). No `docs/roadmap.md` edit until the last PR, which
removes X107 from the roadmap's documentation table and adds it to the delivered page (check how
`docs/roadmap.md` lists docs-tier rows).

## 8. Order and dependencies

(a) then (b) then (c); (b) and (c) can be written in parallel after (a) merges. No dependency on
other rows. X124 gets the GS-S2 label question (message to its thread). No overlap with X124's or
X123's files (grep of their scopes finds only the README-quickstart e2e docstring in X124).

## 9. Open questions

1. Workflow practice data (W-01): dropdown with `make_clustered` (recommended: a real clustered
   law, matches the page's household story) versus keeping the hidden prelude and rewording.
2. `Inference(simultaneous=False)` in the workflow fence (W-15): drop it (recommended if the
   default band does not apply to a single ATE) or explain it.
3. GS-S2: X124 question, as above. The docs wording in (a) is true either way.

## Rev 2: remediation of plan-review.md

- M1 (GS-S2): the quickstart says the canonical study measured the symmetric normal interval and
  that the printed skew-widened t contains it (it is the hull over the t interval,
  `src/cleverly/inference/delta.py:429-442`, so it only widens). The asymmetric study is described
  as subgroup (stratum) estimates of skewed and symmetric continuous outcomes, not "unbounded laws".
  X124 answered that `T01.continuous` is deliberate (`_support_rows.py:7093-7097`) and got the
  wider question (canonical study at 0.1.0, kind "wald" licensing skew-t) as information.
- M2 (W-03): the wording keeps "`summary(detail="full")` also prints the protocol"; the default
  summary is not said to print it. The protocol is reached at `effect.protocol` and
  `result.identified_effect`.
- M3 (W-05): `result.provenance` is described as versions and data and fold fingerprints, with no
  "settings"; `Runtime(run_id=...)` ties a fit to the reader's commit.
- M4 (GS-P1, part b): the routing line names controlled direct effects only, no mediation.
- Minor: W-02 wording keeps three regimes (normal, t, experimental below a floor) plus the
  withheld case; W-01 uses `make_clustered` with two covariates and the
  `test_cluster_status.py` docstring is updated; README line 36 gets the pyarrow sentence; the
  roadmap edit is checked against `docs/roadmap.md` at the last PR (X107 has no entry there today;
  if the docs tier lands first through cleverly-tmle #753, the last PR removes the row from it);
  each PR also runs the targeted tests of the files it touches and leaves the fast suite to CI.
- Part (c): W-09 adds vector treatments; W-11 rows without a top-level class name the call or
  guide section instead; W-16 links the methods-learners section that holds it, or is dropped.
- Open questions answered: dropdown with `make_clustered` (done); drop `simultaneous=False` in
  part (c) (same result on a single ATE); GS-S2 handled as above.
