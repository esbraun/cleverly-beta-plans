# Fix-3 PR 1: the small-sample Wald rule's inputs and its registered study

**Title:** Add the small-sample df and register the small-sample-wald study

## Claim

PR 1 adds the inputs a small-sample Wald rule reads, and it registers the study that measured the
rule before any default reads it. **The shipped interval does not change.** The study supports
the rule for bounded binary means only. It refutes the rule for a bounded difference with one arm
near its bound and for skewed continuous outcomes. Binary working-model coefficients keep the
normal reference, and their small-stratum SE shortfall stays with its owner.

Read first: `docs/technical-reference/method-evidence/small-sample-wald-intervals.md`, then
`tests/studies/small_sample_wald.py`.

## What changed

- `cleverly.inference` gains `kish_count`, `satterthwaite_df` and `constant_outcome_cells`.
  `ParameterEstimate` gains `outcome_family`, `small_sample_df`, `effective_df` and
  `interval_scale`. The delta-method helpers take a float df, where `inf` means the normal.
  `wald_statistic`, `two_sided_pvalue` and `one_sided_quantile` refuse NaN and df below 1.
- The structural model check's one-split df reads `satterthwaite_df`, and the simultaneous
  evidence reads the shared `kish_count`. Property rows gain `small_sample_columns`.
- The study `small-sample-wald` (Fix-3 plan rev 4, section 5): the owner and diagnosis laws, the
  held-out laws H1 to H3, the rule computed from public functions (`rule_interval`), the property
  rows, verdicts, falsifiers and the declared run script. It is declared at `34ed366` and its run
  is committed at `550f4ae`.
- Post-run diagnosis (review M1): `tests/diagnostics/fix3_postrun/` (`run.py` and its committed
  rows) refits each red cell's law on fresh seeds (`2**40 + offset + r`, disjoint from the run),
  and `tests/unit/test_fix3_postrun_reading.py` rebuilds every number the page and the roadmap
  quote from it: H3's curve against the exact EIF at n = 400,000 and its SE ratios at 2,000 and
  8,000, H1's variance share 0.907, and H2's hand-built curve and leverage (0.934 to 0.966).
- Registration (this PR's last commit): the study joins `registered()`, its primary and all 79
  property rows are described, and the evidence page, the validation-grid row and the method
  evidence toctree entry are added. `small-sample-wald` is exempt from support rows, because no
  shipped fit reports the interval it measures. The roadmap gains the owners
  `F3-difference-near-bound` and `F3-skewed-continuous`, and `X8-logit-small-stratum` gains H3's
  two coefficient cells. The `document.py` measured column prints both coverage legs and the
  paired gain for this study's families. The summary normalizes the withheld trigger, which the
  committed Parquet file reads back as null rather than `""`, so the fast tier's recomputed
  summary, accounting and falsifiers equal the committed ones.

## Evidence

The declared run at `34ed366` (`run.log`: clean tree, 4 cores, 11,135 s wall time) is committed at
`550f4ae`, which changes only `tests/canonical/small_sample_wald/`.

| reading | value |
| --- | --- |
| primary tests (rule's interval, R = 1,000, n = 2,000) | 2 of 2 pass. `ey[1][V=2]` covers 0.954 against 0.917 for the shipped interval on the same fits; `ate[V=2]` 0.957 against 0.955 |
| gated property cells | 12 of 17 pass, 5 red under `reporting`, 62 rows reported |
| bounded means | `boundary_mean` 0.951 (paired gain 110 against 55, lower bound 0.565), n = 8,000 0.952, `rare_ey0` 0.9525, held-out `ho_sparse_treat_ey1` 0.9595; constant-cell witness 0 of 191 |
| failed fits | 2 of 2,000 in `ho_hurdle` (empty design cell; 3.1 expected) |

Red cells and owners (post-run review: no estimator or design defect, so no re-run):

| cell | reading | owner |
| --- | --- | --- |
| `heldout_coverage/ho_logit_msm_a`, `ho_logit_msm_w` | 0.935 and 0.8835, SE ratios 0.941 and 0.889, coverage at the empirical SD 0.949 and 0.9495; the curve is the EIF at n = 400,000 and the shortfall vanishes at n = 8,000 | `X8-logit-small-stratum` |
| `heldout_coverage/ho_sparse_treat_ate` | 0.9285, SE ratio 0.985, one-sided misses; today's identity interval is as red (0.930) | `F3-difference-near-bound` (new) |
| `heldout_coverage/ho_hurdle_ey1`, `diagnosis_continuous/lognormal06_ey1` | 0.9304 and 0.9335, one-sided misses from skewness | `F3-skewed-continuous` (new) |

Each new owner closes when a re-declared correction with its own registered study and new
held-out laws passes. Three declared falsifiers fired, each on a red cell (composition on the
difference, df on H2, binary coefficient on H3). None fired on a bounded mean.

The `strata-boundary-mean` pointwise cells keep their owner. They close only when PR 2 makes the
default read the rule for bounded means and `canonical-stratified-tmle` is regenerated.

## What did not move

No shipped interval, estimate or status changes, so no other registered study's result can move
and none was regenerated. Two paths outside the study change: the structural model check's
one-split df now calls `satterthwaite_df`, pinned to the old formula at relative 1e-12
(`test_small_sample_reference.py`, T11), and `delta.py` now refuses NaN and df below 1 in the Wald
test and one-sided limit. The implementation review's base and head fits were bit-identical on
36 estimates, so no study evaluates a changed result. No result, margin, seed or cell of `small-sample-wald` changed after the
declaration. The registration commit regenerates only this study's page and the red-cell ledger
(5 rows added, 211 to 216 across 42 studies).

## Checks

- Targeted (1,568 passed, 12 skipped): `test_method_evidence.py` (this study's ids and every
  unparametrized or non-study id), `test_red_cell_ledger.py`, `test_support_rows.py`,
  `test_support_dispositions.py`, `test_study_provenance.py`, `test_evidence_framework.py`,
  `test_small_sample_wald_design.py`, `test_small_sample_reference.py`,
  `test_documentation_api.py`, `test_property_failures.py`; and `test_documentation_links.py`,
  `test_documentation_prose.py`, `test_roadmap_layout.py` (4,353 passed). Ruff and mypy clean.
- `python -m tests.prose`: no new gated finding; the ledger is unchanged.
- `sphinx-build -W --keep-going -b html docs <out>`: clean.
- The full fast suite was not run in the cloud session; CI runs it.

Known harness gap, not changed here: `declared_run.publish_run` does not copy the property
failure files. The committed run carries `property-failures.csv`,
`property-failure-accounting.csv` and `property-failure-witnesses.parquet` from the run's output
directory.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CpECLP3etbrSG5eGXG
