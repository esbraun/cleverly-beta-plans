# Implementation review of X110 part a (af1f7356 on 0649a94f)

**Verdict: fix then merge.**

Counts: **blocker 0, major 2, minor 11.**

Scope: `git diff 0649a94f..af1f7356`: the new section `## Confidence intervals, the bootstrap and bands`
(`docs/user-guide/results-assessment.md:76-182`), the edited lines at `results-assessment.md:35-37`,
`:311`, `:338-340`, `data-design.md:46-53`, `reading-output.md:137-140`, `settings.md:123` and
`technical-reference/method-evidence/clustered-few-cluster-tmle.md:7-12`. Runs used `.venv/bin/python`
on the runtime prelude (`make_binary_outcome(n=200, seed=101)`, `study` as in
`tests/unit/test_documentation_runtime.py:_STUDY`). Scripts are in `/tmp/claude-0/impl-review/`; each
took under a minute.

Checks run on the branch:

- `pytest tests/unit/test_documentation_runtime.py -k "results-assessment or data-design or reading or settings"`: 4 passed.
- `pytest tests/unit/test_documentation_links.py test_documentation_prose.py test_documentation_settings.py test_documentation_examples.py`: 5513 passed (anchors resolve, prose ledger current).

## Status of the plan-review findings

| finding | status | evidence |
| --- | --- | --- |
| B1 bootstrap label | fixed | `fence.py`: the page's fence prints `supported`, reason "Row T01.binary covers this configuration."; `cross_fit=True` reads `experimental` with `CROSS_FITTED_BOOTSTRAP_REASON` (`estimators/tmle.py:685`). Prose `:130-134` agrees. A new false refusal claim was added in the same paragraph (major 1) |
| B2 band label | fixed | `fence.py`: `CounterfactualMean` default band `supported` (T02.binary); `cross_fit=False` band `experimental` while both rows read `supported`; `cross_fit=False, band_reference="t"` band `supported`; `multiplier_kind="rademacher"` `experimental`. `:176-182` matches |
| M1 df column | mostly fixed | `:91-93` now names clusters; misses the fold-evaluated case at 40+ clusters (minor 1) |
| M2 "TMLE, without clusters" | fixed | `:80`, `:83`, `:86`; `clus.py`: clustered ATE and means read `interval_scale == "identity"` at 40, 12, 8, 5 clusters |
| M3 option table | fixed (dropped) | `:168` links `settings.md#intervals-and-bands-inference` |
| M4 alpha and label | partly fixed | `:127-128` states the 95% fact but far from `alpha` and without saying the label ignores the level (minor 2) |
| M5 dose curve and no-band cases | fixed | `refuse2.py`: `simultaneous=False` on the dose curve raises `MethodConfigurationError` "the curve always reports its band"; `:162-169` |
| m1 line numbers | n/a | |
| m2 anchors | fixed | H3 headings; `#clusters` resolves (link test passed) |
| m3 "t reference" jargon | fixed, incomplete | `:166` drops fold-evaluated clustered fits (minor 1) |
| m4 `simultaneous=False` reason | fixed | `:160-161` "because each reads one estimate" |
| m5 roadmap ids | fixed | none on the page |
| m6 exception list | fixed | `:84-85` names `att`, `atc` only |
| m7 `clustered-few-cluster-tmle.md:7` | fixed in this PR | statement now matches `CLUSTER_INTERVAL_FLOORS` (`_inference_status.py:173-181`) |
| m8 `settings.md:123` | fixed | `ci.py` of the plan review; `fence.py` shows the Wald CI unchanged beside the bootstrap table |
| m9 reader review | done here | section below |

## Claims verified true

- `:78-86`: range-logit on an unclustered yes/no mean, MOVER for a difference, skew-t for a continuous outcome, identity for `att`/`atc` and clustered fits: `inference.md:41-114`, `:141-146`; `fence.py` ATE note [1] "built from the two proportions' log-odds intervals"; `clus.py` clustered `identity`.
- `:88-96`: the four `interval_scale` values, `effective_df`, the 250 cut (`_summary/_estimates.py:196-205`, `DF_SHOWN_BELOW`), and the two withheld cases (`inference.md:148-162`).
- `:100-128`: `alpha=0.1` gives a "90% CI" column; the "Bootstrap (iid resampling, 20 usable replicates)" table with "bootstrap SE" and "percentile 90% CI"; the Wald CI unchanged; `bootstrap_resampling="auto"` (`inference/bootstrap.py:718`).
- `:136-137`: `bootstrap_interval="bca"` raises `MethodConfigurationError` "...The point-treatment TMLE's bootstrap reports the percentile interval only." (`refuse.py`). Dose curve and learned-rule `n_bootstrap` refusals each name an alternative (`refuse2.py`).
- `:143-153`: `clus.py`, in-sample, binary prelude, `cl = household % J`:
  - J=12: ATE and means `supported`, `reference_df` 10, `df` column printed, no band.
  - J=8: ATE `supported` (floor 6), means `experimental` (`few_cluster_estimand_plugin`).
  - J=5: `few_cluster_plugin`, all experimental.
  - J=2: `no_cluster_variance_plugin`, no interval.
- `:171-174`: dose curve band on the identity scale (`inference.md:829-833`).
- `data-design.md:46-53` and `clustered-few-cluster-tmle.md:7-12`: match `_inference_status.py:111-181` and the table at `inference.md:636-643`.

## Findings

### 1 (major). Collaborative TMLE does not refuse `n_bootstrap` on a single-treatment fit

`results-assessment.md:135`: "Some fits refuse `n_bootstrap`, such as collaborative TMLE, treatment
rules and the dose-response curve, and the error says what to use instead."

Evidence: `/tmp/claude-0/impl-review/refuse2.py`,
`study.estimate(ATE(), method="collaborative_tmle", n_bootstrap=5, cross_fit=False, ...)` is accepted
and prints:

```
Bootstrap (iid resampling, 5 usable replicates)
      bootstrap SD (diagnostic)   percentile range (diagnostic)
ate                       0.039                  [0.075, 0.166]
[2] The bootstrap range of ate is a diagnostic, not a confidence interval, as
    the fit withholds that interval.
```

The refusal the plan review cited (`scope-and-refusals.md:798`, `collaborative-tmle.md:584`) belongs to
the hazard C-TMLE over time. `collaborative-tmle.md:684` lists `n_bootstrap` among admitted
configurations of a point C-TMLE, and `:800-806` describes the diagnostic bootstrap range.

Replacement for `:135-136`:

> Some fits refuse `n_bootstrap`, such as a treatment rule and the dose-response curve, and the
> error says what to use instead. Collaborative TMLE runs the bootstrap but prints its spread as a
> diagnostic, not as an interval, because the fit reports no interval.

### 2 (major). The new contrast sentence is false on two counts

`results-assessment.md:338-340`: "A contrast gets the same kind of interval as the estimates it reads,
including the cluster rules and the band described in [...]."

Evidence: `/tmp/claude-0/impl-review/contrast.py` on the `_RESULT` prelude (`CounterfactualMean`,
inputs `ey[0]`, `ey[1]` on `range_logit`):

```
ParameterEstimate mover supported None (-0.2836, -0.0071)      # values[0] - values[1]
sum identity (0.7808, 1.0745)                                   # values[0] + values[1]
[]                                                              # no band attribute on the contrast
```

The inputs carry `range_logit`. Their difference carries `mover`, and any other contrast carries
`identity` (`inference.md:79-82`). A contrast is one `ParameterEstimate` with no band, and the next
paragraph (`:344`) says "The fit builds no simultaneous band." The cluster part is right: the contrast
takes the smallest `reference_df` of its inputs (`inference.md:533`).

Replacement:

> A contrast's interval follows the same rules. A difference of two yes/no means of one fit is built
> from their two intervals, and any other contrast keeps the ordinary interval centred on it. With
> clusters it uses the t distribution of the input with the fewest clusters. A contrast has no band
> of its own; [bands](#bands-that-cover-several-estimates-at-once) cover the fit's own estimates.

### 3 (minor). The df column and no-band cases leave out the fold-evaluated clustered fit

At `:91-93`, "and on a fit with few clusters" omits a fold-evaluated clustered estimate. That
estimate takes $t_{J-V}$ at every cluster count (`inference.md:528-529`, `:534`), so it gets the column
and loses the band at 40 or more clusters too (`inference.md:541`). `:166` ("a clustered fit with
fewer than 40 clusters") has the same gap. Readers may also take "few clusters" to mean the floor.

Replacement at `:92-93`:

> ...and on a clustered fit below 40 clusters or one that averages per-fold estimates
> (`cv_evaluation=True`) ([clusters](#clusters)).

At `:166`, replace "a clustered fit with fewer than 40 clusters" with "a clustered fit below 40
clusters or one that averages per-fold estimates".

### 4 (minor). The alpha sentence is detached from `alpha` and does not say what it implies

`:127-128`, "The studies behind a `supported` label check the coverage of 95% intervals", sits at the
end of the bootstrap paragraph. The `alpha` sentence is at `:100`. A reader will not connect the two,
or infer that a 90% interval keeps the label of the 95% studies (`fence.py`: `alpha=0.1`, Wald and
bootstrap both `supported`).

Move it after the first sentence of `:100` as:

> The support label does not change with the level: the studies behind a `supported` label checked
> 95% intervals.

### 5 (minor). "The summary then says why" holds only for the full summary

`:166`. In `band3.py` (12 clusters, `CounterfactualMean`), `summary()` prints no band and no reason.
`summary(detail="full")` prints "No simultaneous bands: an estimate of this fit uses a t reference,
...".

Replacement: "...; `summary(detail="full")` then says why."

### 6 (minor). The link text does not match its target

`:167`: `[Simultaneous bands](../technical-reference/inference.md#evidence-for-the-default-band)`. The
reader expects the `## Simultaneous bands` heading, which `:181` links separately.

Replacement: `[Evidence for the default band](../technical-reference/inference.md#evidence-for-the-default-band)`.

### 7 (minor). Band scale: a difference is not on the plain log-odds scale, and "by default" is missing

`:171-172`. A difference of two probabilities takes the logit of its rescaled range $(-1, 1)$, the
$\operatorname{atanh}$ band (`inference.md:890-891`). That holds only under the default
`band_scale="logit"`; `band_scale="identity"` is symmetric (`:54-55`).

Replacement:

> By default, the band of a probability of a yes/no outcome is built on the log-odds scale, and the
> band of a difference of two on the matching scale for differences, so its limits stay inside the
> possible range and can sit unevenly around the estimate.

### 8 (minor). "Share scale" is undefined

`:173`. Replace "its band stays on the share scale" with "its band is built on the scale of the
outcome itself".

### 9 (minor). The "count the fits" link misses its heading

`:125` links `methods-learners.md` with no anchor. The content is at `methods-learners.md:365`
`## Count the model fits before a long run`.

Replacement: `[count the fits](methods-learners.md#count-the-model-fits-before-a-long-run)`.

### 10 (minor). `reading-output.md:137-140`: "most often" is unsupported and leaves out the commonest note

No source or count backs "The note you will meet most often". The sentence names the skew-t and
MOVER notes and omits the range-logit note. That note is the one the guide's own `_RESULT` prelude
prints (`fence.py`: "[1] The interval of ey[0], ey[1] is built on the log-odds scale and turned
back...").

Replacement:

> On a fit without clusters a note often says that an interval need not be centred on the estimate:
> it was built on the log-odds scale of a proportion, from two proportions' intervals, or widened on
> the side where a skewed outcome makes misses more likely
> ([confidence intervals](results-assessment.md#confidence-intervals-the-bootstrap-and-bands)).

### 11 (minor). Terms the data-scientist reader has not met

The reader rules (`CLAUDE.md` "Documentation writing") ask for a plain definition at first use.

- "in-sample TMLE fit" (`:131`, `:150`) and "with out-of-fold predictions" (`:134`). Gloss once at
  `:131`: "the in-sample fit above (`cross_fit=False`, where the models are fitted and scored on the
  same rows)". At `:134`, write "with cross-fitting (`cross_fit=True`, the default)".
- "single-treatment fit" (`:134`, `:136`, `:148`, `data-design.md:49`) and "fits over time"
  (`:138`, `:149`). The user guide's own phrase is "a treatment given once" (6 uses); use it, or
  write "a fit of one treatment decision".
- "registered study" (`:131`, `:149`, `:177`) comes before the support-label section defines it
  (`:250`). At `:131`, write "A simulation study (see [the support label](#read-the-support-label))".
- "clusters with positive weight" (`:144`, `data-design.md:46`). Write "clusters that hold at least
  one row with a nonzero weight".
- "percentile interval" (`:123`). Write "a percentile interval (the middle 90% of the replicate
  estimates)".

### 12 (minor). The page's links land on the old universal floor sentence

`inference.md:525-527` still says "A fit with $J$ below 10 ($20$ for `LTMLE`) carries the experimental
label". The new links at `:152`, `data-design.md:53` and `clustered-few-cluster-tmle.md:12` all land
there, a few lines above the table that corrects it. The plan routes the sentence to X115. Name it in
the PR description so the X115 thread picks it up.

### 13 (minor). "With 95% probability" ignores `alpha` and overstates

`:158`. The band's level follows `alpha`, and its coverage is approximate: a multiplier bootstrap
passes at joint coverage 0.92 to 0.98 (`inference.md:1088-1090`).

Replacement: "The band is built to cover all the estimates at once in 95% of samples (at the default
`alpha`), so it is wider than each interval...".

## Reader review (data-scientist reader)

- Paragraph length: every paragraph in `:76-182` has six sentences or fewer. The longest are
  `:88-96` and `:130-139`, at six each.
- Machine-writing tells: none of substance. There are no em dashes and no boilerplate openers.
  `:37` ("says which interval each row gets and how to change it") and the link-closers
  ("...gives each formula and every case", "...states the rule") are acceptable pointers. Do not add
  more of them.
- Lead with the answer: the section opens with the default and its exceptions. The fence comes in
  the first subsection. The order works.
- Misreadings a reader is likely to make: majors 1 and 2, plus minors 4, 5 and 10. Each is fixed by
  the replacement text above.
- Undefined jargon: minor 11, with "share scale" in minor 8. "t distribution", "log-odds" and
  "standard error" are fine for this reader; the page defines standard error at `:31`.
