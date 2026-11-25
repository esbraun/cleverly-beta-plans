# X109 plan review (plan rev 1, cleverly-tmle 49d57a71)

**Verdict: amend then implement.**

Counts: 1 blocker, 8 major, 9 minor, 1 nit.

Process note: the cleverly-tmle working tree on `claude/project-thread-0to3yf` already holds an
uncommitted rewrite of `docs/user-guide/capabilities.md` (`git status --short` prints
` M docs/user-guide/capabilities.md`; `git diff --stat` prints 125 insertions, 65 deletions).
This review judged the plan against `git show 49d57a71:<path>`. Finding 5 applies to that draft as
it stands.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `methods.py:437-892` holds `ModelSpec`, `CrossFitting`, `Targeting`, `Inference`, `Runtime` | true (classes at 438, 558, 643, 794, 862) |
| field counts ModelSpec 15, CrossFitting 8, Targeting 18, Inference 8, Runtime 3 | true (`dataclasses.fields`, script output below) |
| typed method objects at `methods.py:1109-2837`, 11 of them | true (`TMLEMethod` 1110 to `IPSIMethod` 2717; 11 names exported) |
| own fields: C-TMLE 15, DR-TMLE 9, adaptive IPTW 2, adaptive TMLE 4, EP 2, IPW 1, parametric g-formula 5; TMLE, SDR, IPSI, g-comp none | false for C-TMLE only: it has **14** (finding 10). The others are true |
| `available_methods()` on `TimeToEvent(grid=(1,2,3,4))` fits tmle, collaborative_tmle, drtmle, sdr, ipsi, gcomp, ipw, parametric_gformula | true (run below) |
| on `grid="continuous"` only `tmle` | true (`study.py:6502-6525`) |
| trial design takes `atmle` only | true (`study.py:6527-6555`) |
| `riesz_tmle` is unavailable with roadmap R1 "on every design" | **false** (finding 5) |
| technical matrix has 41 rows at `index.md:18-60` | true (rows at lines 20-60; count 41, script below) |
| the 41 rows all land in one of the plan's groups | true: 8 + 7 + 3 + 9 + 6 + 1 + 7 = 41 |
| roadmap: X5 mediation, R1/R2 Riesz; no item for graph identification, front-door, IV, transport | true (`roadmap.md:1013`, `:190-191`; grep for front-door and instrumental finds only X107 "front door pages" and unrelated "transport" text in DR-TMLE contracts) |
| S1: designs take `cluster=`, not `id=` | true for `PointTreatment`, `LongitudinalTreatment`, `TimeToEvent` (`inspect.signature`) |
| S2: `repeats` combines by the median, a learned-rule value by the mean | true, but at `methods.py:569-572`, not 575-577 (finding 11) |
| U4: `simultaneous=None` means a band everywhere but `SurvivalCTMLE` | **false**: `DRTMLEMethod` on a time-to-event design also gets no band (finding 1) |
| U11: `isotonic` and `survival_model` refuse a point fit | true (`methods.py:1337-1342`) |
| `DoseResponseTMLE` is engine-only until X123 (b) | true (`estimators/dose_response.py:886`; not in `study.py`) |
| `ContinuousSurvivalTMLE(hazard_library=...)` is the engine route | true (`survival/engine.py:416`, `:536`) |
| headings X107 links (`Method presets`, `Learner choices`, `Count the model fits before a long run`) exist and are kept | true (`methods-learners.md:3`, `:253`, `:303`) |
| `quickstart.md:382` links `capabilities.md` | true; its link text names the old title (finding 15) |
| `variable_importance` has an API page and a `validation-methods.md` section | true (`docs/api/results-assessment.md:42`; `validation-methods.md:4163`) |

## Findings

### 1. Blocker: the planned band-default sentence is false for drift-corrected survival TMLE

The plan (PR B, "Intervals and bands") will say "the band is on by default for any fit with several
parameters except a collaborative risk-curve fit", and section 0 records U4 as confirmed from the
`Inference` docstring (`methods.py:805-808`: "no band for `SurvivalCTMLE` ... and a band everywhere
else"). The code also turns the band off for `DRTMLEMethod` on a time-to-event design:
`methods.py:1899-1900` sets `kwargs["simultaneous"] = False` when `simultaneous is None`, beside
the C-TMLE branch at `:1736-1737`.

```text
$ .venv/bin/python -c "from cleverly import DRTMLEMethod, CollaborativeTMLEMethod, TMLEMethod
  for M in (TMLEMethod, DRTMLEMethod, CollaborativeTMLEMethod):
      k=M().estimator_kwargs(longitudinal=True); print(M.__name__, k.get('simultaneous'), k.get('survival_model'), k.get('max_iter'))"
TMLEMethod True iterated_mean 20
DRTMLEMethod False hazard 200
CollaborativeTMLEMethod False hazard 20
```

The same output shows that the `ModelSpec.survival_model` docstring (`methods.py:495-500`: `"hazard"`
for `SurvivalCTMLE` only) also misstates the DR-TMLE survival route. Remediation: the page says the
band is on by default except on collaborative and drift-corrected (DR-TMLE) risk-curve fits, and it
links the inference page for the rule. Send the two docstrings to X124 (a docstring that misstates
the code), as the scope's last rule requires, and correct U4's status in section 0.

### 2. Major: the default column and its test ignore method- and design-dependent defaults

The planned test compares each default cell with the field default of the group dataclass. Several
methods and routes replace those defaults, so the test passes while the page misleads the reader of
those methods:

```text
$ .venv/bin/python /tmp/claude-0/x109-review/groups.py   (compares each method's groups with TMLEMethod())
AdaptiveTMLEMethod atmle [('cross_fitting', {'n_folds': (10, 5)})]
GComputationMethod gcomp [('cross_fitting', {'enabled': (True, False)})]
IPWMethod ipw [('cross_fitting', {'enabled': (True, False)})]
ParametricGFormulaMethod parametric_gformula [('cross_fitting', {'enabled': (True, False)})]
(all other methods: [])
```

Other resolved defaults that differ from the dataclass:

- longitudinal `g_bounds="auto"` becomes `(0.01, 1.0)` (`methods.py:90`, `:1328-1329`);
- the baselines' learners left at `None` are main-terms GLMs, not the default library
  (`methods.py:2496-2497`, `:2653`);
- DR-TMLE survival: `max_iter` 20 becomes 200, `survival_model` becomes `"hazard"` (finding 1
  output; `methods.py:1901-1903`);
- continuous time: `max_iter` 500, `step_size` 0.1, `tol` None (`survival/data.py:285-292`).

The plan also adds a second "an argument default" row to "Facts a reader page borrows", beside the
existing one that names the API docstring signature (`writing-for-readers.md:85`), which gives one
fact two owners. Remediation: (a) each group table gets a note or column "differs on" naming these
cases; (b) the test iterates the 11 method classes, compares each group with `TMLEMethod()`'s, and
asserts every difference is named on the page, and it reads `estimator_kwargs(longitudinal=True)`
of DR-TMLE and C-TMLE for the resolved survival defaults; (c) edit the existing borrowed-facts row
to "an argument default | the API signature, and for the five groups the settings reference |
the signature; `test_documentation_settings.py`", not a second row.

### 3. Major: the planned "read by" mapping is incomplete where the code states it exactly

The plan marks `conditional_form` as the point-only `Targeting` field. The code's point-only list
(`methods.py:1037-1052`, `_LONGITUDINAL_POINT_ONLY`) also holds `fluctuation`, `nuisance_bound`,
`target_weights`, and in `CrossFitting` `stratify_by`, `targeting_scheme`, `fold_evaluation` and
`split_plan`. A continuous-time fit reads 17 group fields and refuses the rest
(`survival/data.py:190-210`). It does not read `outcome_learner` or `band_reference`. The trial
method reads 11 (`methods.py:2040-2058`; `ATMLE_FIELDS` printed: `enabled, learner_folds, n_folds,
split_plan, alpha, missingness_learner, outcome_learner, treatment_learner, random_state, run_id,
g_bounds`). SDR, IPW and the parametric g-formula refuse named fields (`methods.py:2310-2318`,
`:2554-2555`, `:2634`). Remediation: give "read by" design tokens (point, over time, grid survival,
continuous time, trial) and have the test derive the expected tokens from these code sets, so a
newly routed field fails the test. Keep the grep-and-ledger check for the learner-level semantics.
This answers open question 3.

### 4. Major: the tables list field names, but four keyword shortcuts are spelled differently

The page tells the reader to "pass a group object or the keyword shortcut". `SHORTCUTS`
(`methods.py:965-1028`) spells `enabled` as `cross_fit`, `stratify_by` as `stratify_folds`,
`algorithm` as `targeting`, and `fold_evaluation` as `cv_evaluation`. A reader who passes
`fold_evaluation=True` to `estimate()` uses a name the shortcut map lacks. Remediation: add a
shortcut column (or a shortcut in the setting cell where it differs), and have the test compare it
with `SHORTCUTS`.

### 5. Major: "`riesz_tmle` ... with that reason on every design" is false

The R1 reason appears only on the general record list (`study.py:6475-6485`). A trial design lists
`riesz_tmle` with the trial refusal (`study.py:6527-6555`). A continuous-time design lists it with
`CONTINUOUS_METHOD_REFUSAL` (`:6502-6525`). A `ConditionalContrast` replaces it with "no projection
target for a conditional contrast", roadmap P1 (`:6653-6664`). The working-tree draft's qualifier
("on a point, longitudinal or grid time-to-event design its reason names R1") is still wrong for a
conditional contrast. Remediation: "lists `riesz_tmle` as unavailable on every design; where direct
Riesz learning is the only missing piece, the reason names R1", or name the exceptions.

### 6. Major: two planned tables copy full case lists that the borrowed-facts rule forbids

The C-TMLE strategy table's interval column restates, for seven strategies, the fact whose drift is
the guide's own cautionary example (`writing-for-readers.md:69-75`: "the results guide came to say
every collaborative strategy withholds its interval ..."). The owner is the inference status table
(`writing-for-readers.md:81`), not collaborative-tmle.md. The 11 methods by 5 designs table in
"Method presets" is a refusal case list that no test ties. Remediation: drop the interval column,
state the common case in one sentence and link the owner; tie the designs column with a fast test
that calls `available_methods()` on the five designs through `identify` (no fitting; the grid run
below takes under 10 s), or reduce it to the three facts UG-U3 needs.

### 7. Major: the settings page will fail the gated word budget, and the plan does not say how it passes

The mechanical report counts table text as main-path words
(`scripts/render_for_reader_review.py:399-421`). The current pages measure:

```text
$ .venv/bin/python scripts/render_for_reader_review.py <49d57a71 methods-learners.md> --output /tmp/claude-0/x109-review/mr
methods-learners.md: FAIL: main-path words; 4170 main-path words of 2000
capabilities.md (49d57a71): PASS; 920 main-path words of 2000
capabilities.md (working-tree draft): PASS; 1826 main-path words of 2000
```

The settings page has about 105 table rows (62 group fields, 37 method fields, plus prose), and at
the plan's four columns it will exceed 2,000. Remediation: state in the plan a `--budget` for
`settings.md` with its reason (a lookup reference, not a main path), get the accuracy reviewer to
approve it with the answer key, and record it in the PR body. Alternatively, add `settings` to the
script's `BUDGETS` in the same PR. Do not move lookup rows into dropdowns to meet the number.

### 8. Major: the structural nested mean model is engine-only too, and the plan flags only the dose curve

`StructuralNestedMean` lives in `cleverly.longitudinal` and has no study route. X123 (c)
(`roadmap.md:705-706`) adds that route. The plan's "what to ask cleverly for" says
"engine only until X123 (b)" for `DoseResponseTMLE` alone. Remediation: the SNMM map row names the
engine call in plain words, links longitudinal.md "Estimate structural blips", and links no study
route. Add X123 (c) to the plan's neighbour list, since it will change that row.

### 9. Major: matrix coverage: the acceptance text, and a tie test that can pass for the wrong reason

The roadmap contract asks for "one row per row of the implementation matrix" (`roadmap.md:745`).
The plan merges matrix rows into single map rows, such as three repeated-outcome rows in one. Open
question 2's test ("every matrix theory link appears in capabilities.md") cannot see 5 of the 41
rows, because their links all appear in other rows:

```text
$ .venv/bin/python - (parse index.md rows 20-61; first-column link sets)
41
{'point-treatment-tmle.md#known-regimes': 2, 'point-treatment-tmle.md#incremental-propensity-score-interventions': 2}
covered by others: Deterministic and dynamic regimes / Known stochastic regimes /
  Incremental propensity-score interventions / Incremental interventions over time /
  Categorical incremental interventions
```

A new matrix row that reuses an existing anchor would also pass. Remediation: either give each
matrix row its own map row, or record the many-to-one deviation in the plan and scope. Key the test
on the matrix's first-column family names: a dict in the test maps each family to its map row (or
a marker per map row), and the test asserts that the families equal the matrix's set. Add a
mutation control that removes one family from a doctored page and expects a failure.

### 10. Minor: C-TMLE has 14 own fields, not 15

`dataclasses.fields` output above: `strategy, preorder, ordering, candidates, selection_folds,
selection_inner_folds, loss, penalty, selection_estimand, oat_design, lambdas,
treatment_candidates, selection_split, patience`. Fix the count. The test would catch the table
either way.

### 11. Minor: the S2 citation points at the wrong lines

`methods.py:575-577` is `stratify_by`. `repeats` is at `:569-572`. Fix the citation in the claim
ledger.

### 12. Minor: a PRELUDES entry is required even for a self-contained fence

`test_every_documented_example_is_registered` (`tests/unit/test_documentation_runtime.py:365-376`)
fails for any reader-facing Markdown with a Python fence and no `PRELUDES` key. The plan's "or no
free names" reads as optional. Remediation: add `"docs/user-guide/settings.md": ""`.

### 13. Minor: the test cannot locate seven method tables under one heading by a heading map

"Method options" holds seven tables. Remediation: give each method a `###` subheading named for the
object (R13 allows a plain noun phrase), or a marker sentence, and map subheading to class in the
test.

### 14. Minor: the learned-rule map row omits the shipped contrasts

`LearnedRuleContrast` and `OptimalRuleContrast` ship (X123 (d), `roadmap.md:707-711`; exported at
`src/cleverly/__init__.py:104`, `:113`). The matrix row also covers a learned two-node regimen
(`index.md:27`). Add them to the "value of a learned rule" row.

### 15. Minor: the quickstart link text names the old title

`quickstart.md:382` reads "Read [capabilities and refusals](...)". X107 (b) (#758, open) owns
quickstart. Remediation: tell the X107 thread the new title in PR A, or fix the text in PR A if #758
has merged.

### 16. Minor: the plan's owner list for dropped claims misses two pages

The `T35`/`G43` sentence belongs to `method-evidence/categorical-incremental.md`. The trial's
"17 simulated settings" belongs to `method-evidence/adaptive-tmle-trial.md`. Add both to the list
the implementer checks before dropping a claim. The other owners the plan names hold their claims:
`parametric-gformula.md:314-315` (`n_folds > 1`, `msm=`), `longitudinal.md:762-764` (SNMM folds),
`adaptive-iptw.md:342` (evidence label) and `structural-dynamic-effects.md` (support label).

### 17. Minor: the adapted quiz needs the accuracy reviewer's approval before round 1

`writing-for-readers.md:178-192` requires the accuracy reviewer to approve the key and Q7 before
the first persona round. The adaptation is acceptable for two reference pages. State that the
adapted Q1 to Q6 and each page's Q7 go through that approval, and write Q7 for each page.

### 18. Minor: implementation started before the review verdict

See the process note at the top. Commit nothing from that draft until rev 2 carries findings 5, 8,
9 and 14.

### 19. Nit: the MSM row sits only under "Treatments over time"

The matrix row covers point and longitudinal projections. A point-treatment reader looks under "One
treatment decision". Mention it there too, or name both in the row.

## Checks with no finding

- Docs rules: the restated blocks the plan drops have owning pages (finding 16 lists two
  additions). Linking the matrix's theory anchors satisfies R14, because the matrix anchors are
  headings meant to stay.
- Registration: the toctree entry is planned, `tests/prose.py` covers `docs/user-guide/` by prefix
  (`tests/prose.py:205-212`), and no other test keeps a list of guide pages (grep of `tests/` for
  `user-guide/`).
- Neighbours: the anchors X107 links stay. X110's band sentence in results-assessment.md is not
  touched. X114 also edits the `index.md` toctree, a one-line rebase. Branching PR B from PR A is
  sound.
- What is not implemented: the X5, R1/R2 and no-roadmap claims hold (table above), apart from
  finding 5.

## Open questions

1. **New page or methods-learners.md.** A new page is the better choice: methods-learners.md
   already measures 4,170 main-path words, and the test ties one file. Record the deviation from
   scope.md's wording in progress.md. The new page must settle finding 7.
2. **Matrix tie test.** Yes, keyed on family names, not theory links (finding 9).
3. **Read-by accuracy.** Grep alone is too weak. Tie the design-level part to the code sets in
   finding 3, and keep the ledger check for the semantics of each learner slot.

## Commands

Scratch scripts: `/tmp/claude-0/x109-review/fields.py` (field lists and defaults),
`groups.py` (group defaults by method), `am.py` (`available_methods()` on the grid design), whose
output was:

```text
tmle True | adaptive_iptw False | collaborative_tmle True | drtmle True | sdr True | ipsi True |
gcomp True | ipw True | parametric_gformula True | riesz_tmle False (R1) | ep False | atmle False
```
