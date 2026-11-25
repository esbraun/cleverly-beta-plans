# X107 part (a) implementation review

**Verdict: fix then merge.** Counts: blocker 0, major 0, minor 3, nit 0.

Reviewed `git diff d30703e..HEAD` (commits `ddc961bcc`, `2db3884a3`) in `/home/user/cleverly-tmle`
against plan section 3 "Part (a)", plan-review majors 1 to 3 and minors 5, 6, 7 and 10, and the
GS-S1 to S5, GS-U1 (README spelling) and W-01 to W-05 findings. Scripts in
`/tmp/claude-0/x107-impl-review/` (`qs.py`, `wf.py`, `tm.py`), all run with `.venv/bin/python`.

## Verified claims

| claim on the page | evidence | verdict |
| --- | --- | --- |
| quickstart: `to_frame()` has a `support` column and `interval_scale` is the last column, `skew_t` | `qs.py`: columns `[estimand, psi, support, std_err, ci_lower, ci_upper, p_value, effective_df, scale, interval_scale]`; row `supported`, `skew_t`. The new fence's column selection runs | true |
| quickstart: the printed interval contains the symmetric normal interval | `qs.py`: skew-t `[1.422392, 1.603364]`, psi ± 1.96·se `[1.422454, 1.603277]`; `inference.md` Small-sample scale: contains the t interval on every sample, and t ≥ z | true |
| quickstart: canonical study measured the symmetric interval (plan-review major 1) | study page "pointwise 95% Wald"; manifest `cleverly_version 0.1.0` | addressed in both rows (`:200`, `:238`) |
| quickstart: asymmetric study row, "subgroup estimates of skewed and symmetric continuous outcomes" | study page: C1 to C3 are stratum (`V = 2`) cells, gamma, Beta and Laplace laws; "does not establish: coverage on this law" | true |
| quickstart: assumption names match the printed summary | `qs.py` prints `well-defined treatment`, `no interference`, `no hidden confounding`, `overlap`; no "positivity" or "Wald" left on the five pages outside parentheses | true |
| quickstart / README: `q_bounds=(lower, upper)` to `estimate()` | `qs.py`: cross-fitted `effect.estimate(..., q_bounds=...)` fits | true |
| workflow: `targeting=Targeting(q_bounds=...)` on the method object | `tm.py`: `TMLEMethod(..., targeting=Targeting(q_bounds=...))` cross-fitted continuous fit runs; without it `CapabilityError ... needs a declared q_bounds` | true |
| installation: extras `pandas`, `polars`, `plot`, `all` = the three | `pyproject.toml:48-51`; `pyarrow` only in `dev` | true |
| installation: ImportError names both extras | `utils/frames.py:68` "no dataframe backend found; install cleverly[pandas] or cleverly[polars]" | true |
| workflow: `effect.protocol`, kept through `result.identified_effect`, printed only by `summary(detail="full")` (plan-review major 2) | `wf.py`: `effect.protocol` is a `StudyProtocol`; `result.identified_effect.protocol == effect.protocol`; `hasattr(result, "protocol")` False; "Population" absent from `summary()`, present in `summary(detail="full")` | true |
| workflow: `result.provenance` records `cleverly`, NumPy, scikit-learn versions and data and fold fingerprints, no commit; `Runtime(run_id=)` (plan-review major 3) | `Provenance` fields include `cleverly_version`, `package_versions` (`numpy`, `scipy`, `sklearn`, `narwhals`), `data_fingerprint`, `fold_fingerprint`, `run_id`; `provenance.py:9-13` records no commit. No "settings" claim | true |
| workflow: `mechanism_law=` only with `treatment_probabilities=` and unequal weights (W-04) | review evidence `study.py:644-651`; text matches the fix verbatim | true |
| workflow: few-cluster paragraph keeps three regimes, the fold-evaluated exception and `few_cluster_plugin`, no numbers (W-02, plan-review minor 5) | `inference.md` Few clusters; `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]` is the default floor, so this page's stacked fit gets `few_cluster_plugin` below it, not the estimand status; `MINIMUM_T_REFERENCE_CLUSTERS` 3 | true |
| workflow: practice table, `make_clustered` columns renamed; `site` dropped; "40" and "differ in size" removed (W-01, plan-review minor 6) | `wf.py` runs every fence on n=400: 40 clusters, `influence_curve`, `reference_df None`, `supported`. `_WORKFLOW` deleted, `_FRAME` kept for `data-design.md`; cluster-status test docstring updated | true |
| links and anchors | `set-up-your-environment`, `known-chances-beside-weights`, `small-sample-scale`, `few-clusters`, `read-the-support-label` are headings; nothing links to the removed `#development-install`. `pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py`: 5333 passed | true |
| reader rules | new paragraphs are at most six sentences; no em dashes; owner pages linked rather than copied; no ledger rows exist for these pages, so none are stale | no finding |

## Findings

### 1. minor: the quickstart's half-width cannot be read off the printed interval, and the cause is misstated

Evidence: `quickstart.md:177-178` says "This score is close to normal, so the interval is centred to
three decimals (0.090 on each side)". From the printed bounds a reader computes 1.513 − 1.422 =
0.091 and 1.603 − 1.513 = 0.090. The true half-widths are 0.090473 and 0.090499 (`qs.py`). The
widening follows the skewness of the influence curve (`inference.md` Small-sample scale), not the
outcome's normality as such. Plan-review minor 7 asked for both changes, and neither was made.

Fix: "These data show almost no skew, so the two sides of the interval differ by less than 0.0001,
and with this many rows the t distribution is close to the normal one."

### 2. minor: the yes/no sentence claims a range-respecting interval for every binary estimate

Evidence: `quickstart.md:178-179`: "A yes/no outcome gets a different interval, which also stays
inside the possible range." `inference.md` Small-sample scale: an `att`, an `atc`, a contrast of more
than two arms and a repeated-split median of a yes/no outcome keep the identity normal interval,
which can leave the range. "also" further reads as if the continuous interval just described were
range-bound, which an unbounded score has no range for.

Fix: "For a yes/no outcome, the interval of a mean or of the ATE is built differently, so that it
stays inside the possible range."

### 3. minor: `getting-started/index.md` says installation lists an extra for each input type

Evidence: `index.md:5-6`: "([installation](installation.md) lists the extra each one needs)". For two
of the four inputs, Arrow-backed pandas and `pyarrow.Table`, `installation.md` says that no extra
installs `pyarrow` and that the reader installs it separately.

Fix: "([installation](installation.md) says what each one needs)".

## Finding coverage

GS-S1 to GS-S5, GS-U1 (README spelling, and `workflow.md` says where `Targeting` goes), W-01 to W-05,
the README `pyarrow` clause (plan-review minor 10) and plan-review majors 1 to 3 are addressed.
Nothing true was lost: the removed contributor commands sit in `development/contributing.md`, and the
removed "lower ATE-only floor" sentence is covered by the link to Few clusters, since the page's own
stacked fit has no ATE-only floor. Beyond findings 1 to 3: no finding.
