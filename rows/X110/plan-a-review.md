# Review of X110 plan-a rev 1

**Verdict: amend then implement.** The structure is right: one section, link-outs, and the cluster and band paragraphs collapsed. But the plan would put two false label statements on the page, and its own planned fence would print output that contradicts one of them.

Counts: **blocker 2, major 5, minor 9.**

Base: cleverly-tmle `0649a94f` (HEAD). The working tree at `/home/user/cleverly-tmle` has uncommitted edits to `results-assessment.md`, `data-design.md` and `reading-output.md`, apparently an implementation in progress. Every doc line number below comes from `git show HEAD:<path>`, not from the working tree. Scratch scripts are in `/tmp/claude-0/review/`. Each run used `.venv/bin/python` and took under a minute.

## Verified plan claims

| plan claim | verdict | evidence |
| --- | --- | --- |
| UG-01: `data-design.md:46-50` and `results-assessment.md` state 10/20 as universal; the page contradicts itself | true; line numbers partly off (m1) | HEAD `data-design.md:46-48`, `results-assessment.md:239-245` (universal), `:205-212` (exception) |
| Floors: defaults 10 and 20; in-sample TMLE 6, stacked 10, fold-evaluated 8, DR-TMLE declared mechanism 8, LTMLE in-sample 6, cross-fitted 4, measured contrast only | true | `_inference_status.py:118,142,173-181,190-205` |
| below 3 clusters no interval; t with J-2 below 40; fold-evaluated J-V | true | `MINIMUM_T_REFERENCE_CLUSTERS = 3` (`:137`), `FEW_CLUSTER_THRESHOLD = 40` (`:111`); `inference.md:526-536` |
| `inference.md#few-clusters` holds the floor table | true | `### Few clusters` at `inference.md:522`, table at `:636-640` before `### Cluster jackknife` (`:710`) |
| `inference.md:527-528` repeats the simplification (X115) | true | HEAD `inference.md:527-528` |
| `simultaneous=None` = band except C-TMLE / DR-TMLE on an event outcome over time | true as the docstring states it; incomplete for point fits (M5) | `methods.py:866-872` |
| default `CounterfactualMean` fit prints a band | true | `cont.py` run: "Simultaneous 95% bands" block, `ey[0]`/`ey[1]` |
| continuous run: `skew_t`, `effective_df` 363/303, no df column, band experimental, rows supported | true | `cont.py`: `('ey[0]','supported','skew_t',362.7), ('ey[1]','supported','skew_t',302.7)`, `band experimental`, note [2] text matches |
| interval-scale exceptions keep `identity` | true | `inference.md:84-89` |
| df column appears below 250 | **incomplete** (M1) | `_summary/_estimates.py:200-205` |
| `alpha=0.1` gives a "90% CI" column | true | `boot.py` summary header `90% CI` |
| support code never reads `alpha` | true (grep) | `grep -n alpha src/cleverly/_support.py src/cleverly/_support_rows.py`: no output |
| `n_bootstrap` adds a Bootstrap table and leaves the Wald `ci` unchanged | true | `ci.py`: `0 0.0677 (0.0345, 0.2552) None` / `20 0.0677 (0.0345, 0.2552) 0.0613` |
| `bootstrap_resampling="auto"` resamples clusters when the data has them | true | `inference/bootstrap.py:718` |
| `bootstrap_interval="bca"` refused on a point fit | true | `boot.py`: `MethodConfigurationError bootstrap_interval='bca' reads ... The point-treatment TMLE's bootstrap reports the percentile interval only.` |
| "On a point-treatment fit the bootstrap reads `experimental`" | **false** (B1) | `boot.py`: `cross_fit False ... boot supported \| Row T01.binary covers this configuration.` |
| owner row for the bootstrap label is `point-treatment-tmle.md:353` | **wrong owner** (B1) | `:353` is in the refusal table of `### PAR and PAF with missing outcomes` (`:287`) |
| "only the default band is measured, any other option reads experimental" | **false** (B2) | `band.py`: in-sample `band_reference='t'` → supported; in-sample default → experimental |
| no band on a fit with a t reference | true | `inference.md:1111-1118` and `:544` |
| `simultaneous=False` → `result.simultaneous is None` | true | `band.py`: `ATE alone simultaneous: None` (one estimate); plan run |
| `settings.md#intervals-and-bands-inference` exists and lists every `Inference` setting | true | `settings.md:118-142`; already linked from other pages |
| `_RESULT` prelude outcome is binary | true | `test_documentation_runtime.py:176` `make_binary_outcome(n=200, seed=101)` |

## Findings

### B1 (blocker). The bootstrap label sentence is false, and the planned fence contradicts it

The plan says (item 3): "On a point-treatment fit the bootstrap reads `experimental` (link the owner row, `point-treatment-tmle.md` table at `:353`, and X55, F2)". Section 2 then plans the fence as `study.estimate(ATE(), ..., alpha=0.1, n_bootstrap=..., cross_fit=False, ...)` on the binary prelude.

Evidence:

- `_support_rows.py:415-424`: row `T01.binary` (ordinary in-sample TMLE, binary outcome) lists the `bootstrap` kind for the `P1` family (ATE), with evidence `full-refit-bootstrap-and-derived-contrasts`. That study's page, `method-evidence/full-refit-bootstrap-and-derived-contrasts.md:183`, reports coverage 0.9377 for `boot_ate_point_tmle`.
- Run `/tmp/claude-0/review/boot.py` (binary prelude, logistic learners, `alpha=0.1, n_bootstrap=20`):
  ```
  cross_fit False wald supported boot supported | Row T01.binary covers this configuration.
  cross_fit True wald supported boot experimental | The bootstrap redraws the cross-fitting split ... (roadmap F2) ...
  ```
  The fence the plan specifies therefore prints a `supported` bootstrap beside text that says `experimental`.
- The cited owner row is out of scope. `point-treatment-tmle.md:353` is a row of the refusal table under `### PAR and PAF with missing outcomes` (`:287`), the natural-course route. It is not a general statement about point-treatment bootstrap.
- Several point fits refuse `n_bootstrap` outright, so "the bootstrap reads experimental" is wrong there too:
  - the dose curve (`dose-response.md:208`, `implementation_gap`, X95 (e));
  - a declared rule (`point-treatment-tmle.md:753`);
  - the stacked learned rule (`:2135`, `:2640` row 9);
  - the arm-indexed missing-outcome stacked contract (`:392`, `n_bootstrap=0`);
  - the C-TMLE selector paths (`scope-and-refusals.md:798`).

Remediation: state the case the page shows and link the owners, without a blanket label.

- Example wording: "The bootstrap carries its own label in `estimate.bootstrap.support`. A [registered study](../technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md) measured the percentile interval of the in-sample TMLE effect on a yes/no outcome. A cross-fitted fit's bootstrap reads `experimental`, because a resample can put copies of one row on both sides of a fold. Some fits refuse the bootstrap ([scope and refusals](../technical-reference/scope-and-refusals.md))."
- Drop the `point-treatment-tmle.md:353` link and the X55/F2 ids (see m5).
- Choose the fence's `cross_fit` on purpose. Then check that the printed label agrees with the prose, and that the stored output carries the label line.

### B2 (blocker). The band label sentence is false on the fit the fence uses

The plan says (item 5): "only the default band (Mammen, logit, normal reference, 10,000 draws) is measured, any other option reads experimental".

Evidence:

- `_support_rows.py:2981-3008` (`T_BAND_CELLS`) licenses `band_reference="t"` on rows `T01.binary`, `T13`, `T14`, `T18`, `T30`, `G08.*` and `G23.cross_fitted`. `inference.md:1035` lists the default band of `T01.binary` as `experimental: unlisted` (0.9496).
- `_support_rows.py` names `D09` licensing at 1,000 draws (`inference.md:867`).
- Run `/tmp/claude-0/review/band.py` (binary prelude, `CounterfactualMean`):
  ```
  prelude default: band supported | Row T02.binary covers this configuration.
  {'cross_fit': False} band experimental | Row T01.binary measured its simultaneous band with ... band_reference='t' only ...
  {'cross_fit': False, 'band_reference': 't'} band supported | Row T01.binary covers this configuration.
  {'band_reference': 't'} band experimental | Row T02.binary measured ... band_reference='normal' only ...
  ```
- The plan's source, `point-treatment-tmle.md:392`, is the inference row of the arm-indexed missing-outcome stacked contract (`### Stacked CV-TMLE for arm-indexed targets`, `:361`). It is not a statement about all point fits.

Remediation: drop the "only the default band ... any other option" sentence. Write instead: "The band carries its own label, `result.simultaneous.support`. Which band settings a study measured depends on the kind of fit, so read the label. A band can read `experimental` while each interval reads `supported`." Then link [simultaneous bands](../technical-reference/inference.md#simultaneous-bands), which owns the per-row rule (`inference.md:837-845`).

### M1 (major). "The summary prints a `df` column only when some estimate's df is below 250" is false

`_summary/_estimates.py:200-205`: `df_column = t_reference or any(effective_df < 250 ...)`. Any clustered estimate on a t reference also produces the column: fewer than 40 clusters, or fold-evaluated at any count.

Run `/tmp/claude-0/review/cont.py`, 12 clusters, binary ATE in sample:

```
clustered 12: scale identity reference_df 10 label supported
      estimate   std. error            95% CI    p-value         df
ate      0.147        0.075   [-0.019, 0.314]     0.0773         10
```

Remediation: "The summary adds a `df` column when an interval uses a t distribution with fewer than 250 degrees of freedom, or when a clustered fit uses one (item 4)." Mention the column in the cluster paragraph as well. The current `:241` does this ("and the summary prints a `df` column"), and the deletion must not lose it.

### M2 (major). Item 1 drops the "without clusters" and "TMLE" conditions on the asymmetric intervals

Item 1 says: "Yes/no outcome means on a scale that stays in range, their difference built from the two means' intervals; continuous outcomes the skew-widened t." The current page (`results-assessment.md:35`, `:38`) says "In a TMLE fit of a yes/no outcome without clusters" and "without clusters". The plan's text loses both conditions.

The owner page states the conditions:

- `inference.md:41-42`: range-logit applies to an *unclustered* estimate with `bounds` (0, 1), the `"level"` scale and no `transform`.
- `:69`: MOVER applies to an unclustered difference whose components are recorded (point-treatment TMLE family, longitudinal, `contrast()`; `:78-82`).
- `:91`: skew-t applies to an *unclustered* gaussian outcome.

The `cont.py` run above shows a clustered binary ATE on `interval_scale == "identity"` with a t(10) reference. Under the plan's wording, a reader with clustered data would expect an asymmetric interval.

Remediation: keep "for a TMLE fit without clusters" in the item-1 sentence. Add that a clustered fit keeps the ordinary symmetric interval, on a t reference below 40 clusters, with a link to item 4.

### M3 (major). Item 6's "option, what changes, label" table cannot be right per option, and it duplicates `settings.md`

B1 and B2 show that the label of the bootstrap and of the band depends on the fit, not on the option. For example, `band_reference="t"` reads supported on in-sample binary TMLE and experimental on stacked TMLE. A label column keyed by option is therefore wrong on some rows by construction. It is also the "full list of cases" that `writing-for-readers.md` "Facts a reader page borrows" says not to copy; the owner is `_support_rows.py` and the study pages. The "what changes" column repeats `settings.md:122-132`. The table also omits `bootstrap_interval`, the option that item 3 says is refused.

Remediation: drop the table. Items 2, 3 and 5 already show the options in use. Close with one sentence: each interval, bootstrap and band reports its own label (`estimate.support`, `estimate.bootstrap.support`, `result.simultaneous.support`), and [intervals and bands](settings.md#intervals-and-bands-inference) lists every setting and default. If the table stays, its label column should read "see `.support`" and nothing else.

### M4 (major). "The support label does not change with `alpha`" is an unowned statistical claim that can mislead

The plan's evidence is that the support code never reads `alpha`, which is true by grep (see the table). No owner page states the rule: `git grep -i -E "label.{0,60}alpha|alpha.{0,80}(label|support)|95% coverage" HEAD -- docs/technical-reference/inference.md .../validation-grid.md .../evidence.md docs/user-guide/*.md` returns nothing.

The registered studies measure nominal 95% coverage; for example, `full-refit-bootstrap-and-derived-contrasts.md:183` reports coverage against 0.95. A reader will take "the label does not change" to mean a 90% or 99% interval is validated, and no study measured that.

Remediation: drop the sentence, or replace it with an accurate one with a source: "The label is not recomputed for the level you choose; the studies behind a `supported` label measured 95% intervals." If kept, route the rule to X124 or X115 so that an owner page and a test state it.

### M5 (major). "`simultaneous=False` turns it off" is false for the dose curve, and the no-band cases are incomplete

`dose-response.md:211`: `simultaneous=False` is refused with `invalid_declaration` ("the band is always reported"). The same table (`:208`) refuses `n_bootstrap` and `bootstrap_resampling`. Item 5 names the dose-response exception only for the band's scale, so the section would state an absolute rule that one of its own named fits breaks.

`simultaneous=None` also gives no band on several point fits:

- a declared or learned rule over a known value or a contrast (`point-treatment-tmle.md:2211`);
- a clustered fit on a t reference;
- a status that withholds its interval.

`inference.md:1111-1118` ("These fit shapes publish no default band") lists them and owns the list.

Remediation:

- Say "`simultaneous=False` turns the band off, except on the dose curve, which always reports it ([dose-response](../technical-reference/dose-response.md))".
- For when no band is built, link the `inference.md` table instead of naming fits. Item 5 currently says both "name the fits" and "link rather than restating"; pick linking.

### m1 (minor). Line citations off by a few lines

- `results-assessment.md` cluster paragraph: plan `:236-243`, HEAD `:239-245`.
- Duplicated floors in "Result structure": plan `:202-206`, HEAD `:205-212` (the sentence with the numbers is `:209-211`).
- "Read the support label" clause: plan `:176-182`, HEAD `:177-182`.

None changes what to edit. Fix them so the implementer edits the right paragraph; the working tree is already moving.

### m2 (minor). The anchor target is a placeholder, and item 4 has no heading

The plan writes "below the fit's floor (see [clusters](#...))". Item 4 is "one paragraph", not a heading, and the link test resolves anchors only against headings (`CLAUDE.md`; `myst_heading_anchors = 3`, `docs/conf.py:61`). The working tree already links `results-assessment.md#clusters` from `data-design.md:52` and `results-assessment.md:304`.

Remediation: give items 1 to 5 H3 headings that a reader recognizes (for example "The interval you get", "Clusters", "Bands"), or link the H2 slug `#confidence-intervals-the-bootstrap-and-bands`. Then run the anchor test.

### m3 (minor). "No band on a fit with a t reference" is jargon that collides with `band_reference="t"`

A reader will confuse the per-estimate cluster t reference with the band option `band_reference="t"`, which *does* build a band (`inference.md:977-994`). Write "a clustered fit with fewer than 40 clusters, or a fold-evaluated clustered fit, builds no band".

### m4 (minor). The reason given for `simultaneous=False` in the examples must not imply it is required

The examples at HEAD `:1137` (PAR), `:1191` (stratified ATT) and `:1233` (two shift policies) each fit several estimates and then read one. Nothing in `src/cleverly/sensitivity/` reads `simultaneous`: `grep -rn simultaneous src/cleverly/sensitivity/` has no non-adverb hit. The flag only skips the band. Say "they read one estimate, so they skip the band"; do not write "must".

### m5 (minor). Roadmap ids on a data-scientist page

Item 3 links "X55, F2". The reader rules (`CLAUDE.md` "Documentation writing") steer away from library vocabulary. Link the bootstrap study page and say in plain words why the cross-fitted bootstrap is unmeasured (B1 wording). The roadmap link can sit on the owner page.

### m6 (minor). Item 1 copies the full list of interval-scale exceptions

The five-item exception list (`att`, `atc`, more than two arms, a median over repeated splits, a survival risk difference) is the kind of list that drifts ("do not copy a full list of cases"). UG-03 asks for it, but a reader of a point-treatment page needs the common case. Write "some effects, such as `att` and `atc`, keep the ordinary symmetric interval; `estimate.interval_scale` says which", and link `inference.md#small-sample-scale`.

### m7 (minor). A stale floor sentence the plan does not route

`git grep -n -E "Below 10 |below 10 such|or 20 for|20 for longitudinal|\(20 for LTMLE\)|floor is 10" HEAD -- 'docs/*.md' 'docs/*.ipynb' README.md` finds:

- the two in-scope reader lines;
- `inference.md:527` (routed to X115);
- `method-evidence/clustered-few-cluster-tmle.md:7` ("Below 10 clusters a fit carries the experimental label, and an `LTMLE` fit below 20"), which has the same simplification and is **not** routed.

`workflow.md:296` ("Below 10 households, for a fit like this one") is correct: the fit is weighted and stacked, family `tmle_stacked`, floor 10 (`_inference_status.py:262`, `:177`). `longitudinal-tmle.md:2664` is consistent with the code. `roadmap.md:521` is consistent.

Remediation: add `clustered-few-cluster-tmle.md:7` to the X115 note in the PR description, next to `inference.md:527-528`.

### m8 (minor). `settings.md`'s `n_bootstrap` row implies the bootstrap replaces the standard error

`settings.md:123`: "`0` uses the standard error from each row's contribution". This implies a nonzero value uses another standard error, but the `ci.py` run shows the Wald SE and CI are unchanged with `n_bootstrap=20`. The new section links this table as the owner of defaults.

Remediation: reword it to "`0` runs none; a positive count adds a bootstrap SE and percentile interval beside the usual interval", in this PR (it is a user-guide line), or route it to the row that owns `settings.md`.

### m9 (minor). Skipping the reader review

The plan says the section is not a page rewrite, which `CLAUDE.md` allows. The section is about 100 lines on the page's main path, though, and every blocker above is a reader-facing statistical claim. Run the reader review on the section anyway, or at least have the implementation review check each label sentence against a run.

## What to change in the plan (summary)

1. Item 3: replace the blanket bootstrap label with the in-sample/cross-fitted statement and the refusal link (B1). Fix the fence/prose agreement.
2. Item 5: remove the "only the default band" sentence and point to the owner (B2). Add the dose-curve exception and link the no-band table (M5). Reword "t reference" (m3).
3. Item 1: keep "TMLE, without clusters" (M2). Fix the df-column condition (M1). Shorten the exception list (m6).
4. Item 2: drop or source the `alpha`/label sentence (M4).
5. Item 6: drop the table (M3).
6. Edits elsewhere: correct the line numbers (m1), name the anchor (m2), route `clustered-few-cluster-tmle.md:7` (m7), reword `settings.md:123` (m8).
