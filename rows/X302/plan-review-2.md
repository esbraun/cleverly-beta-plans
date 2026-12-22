# Review 2: audit batch B plan (X302/plan.md, Rev 2)

Code at cleverly-tmle 6afacaede. Probes: /tmp/planrev/r2.py, r3.py, r4.py, run on an export of that commit.

## Verdict

**Revise three points, then implement; no third full review needed.** No blocker. R1-R3, R7, R9, R11, R12, R14
and R15 are fixed. R4, R6, R8, R10 and R13 are partly fixed. Three majors (N1-N3) would each ship or keep a
false sentence. No step changes an estimate, variance, interval, threshold or status; only X225 moves a label.

## Findings

### N1 (major, X284): `effective_df` is not always the df the interval uses
`effective_df` returns the capped reference only when `n_clusters < n` (`inference/influence.py:2131-2152`).
The interval and the summary's df column read `_capped_reference()` (`_summary/_estimates.py:225`). With one row
per cluster they differ. Probe, n = J = 30, in-sample, status `few_cluster_estimand_plugin`:

| fit | estimate | reference_df | leverage_df | effective_df | df column = interval |
| --- | --- | --- | --- | --- | --- |
| binary | ey[0] | 11 | 12.76 | None | 11 |
| continuous | ey[0] | 11 | 12.76 | 12.76 | 11 (half-width / SE = 2.20099 = t(11)) |

The exported row also has no `effective_df` for a clustered estimate (`influence.py:2995-2998`), so a frame reader
is sent to an absent column. (Review 1's R4 recommended this field; that advice was wrong.)
**Fix:** name the summary's df column, and for a frame "the smaller of `reference_df` and `leverage_df`" (`reference_df` alone
without the latter). Do not name `effective_df`. Add a one-row-per-cluster fit to the tests. The property itself
contradicts its docstring ("`reference_df` on a clustered estimate"): a separate row, not this batch.

### N2 (major, X302): the band of a no-count fit keeps the false claim
`band_support` calls `support_for(classification, status, None, kind=kind)` (`_support.py:5038`), which appends the
record's `shown_reason`. The plan overrides that text in `_sparse_support` only. Probe: a default Riesz
`CounterfactualMean` fit (no option set) has a band whose reason says "weights ... sit on fewer effective rows than
the arm support floor". After the plan it would say that and "no count is available" together.
**Fix:** in `band_support`, when a covered estimate's reason holds `ARM_COUNT_UNAVAILABLE_REASON`, use that text
in place of the sparse record's `shown_reason`. Test the Riesz two-mean band. The bootstrap path (`inference/results.py:2069`)
has the same call, but the Riesz engine refuses the bootstrap; check whether a `nan` composition reaches it.

### N3 (major, X302): there is a fifth case, a concentrated arm above the floor
`with_arm_leverage` also labels when the count is at or above the floor but one row or cluster holds over half the
leverage (`_arm_leverage.py`, `elif record.concentrated`). Probe, 60 clusters, one of 100 rows, cross-fitted: `ate` is
`sparse_arm_plugin` at count 46.7 against floor 20, with variance factor 1.84. "Few rows, widened" and the
`shown_reason` "fewer effective rows than the arm support floor" are both false there. The plan's table says "below
floor" in every measured case and calls the texts true in all of them, though its tests list "concentrated".
**Fix:** add the row. Word the shared record texts to cover both ("few effective rows, or mostly one row or cluster"),
for `shown_reason`, `reason`, `plain_reason` and `assessment_note`. In the summary either use that wording in the widened
sentence or add a branch on `leverage.concentrated`. The test must hold a count above the floor.

### N4 (minor, X225): the reason is false for an unknown row id
The rule now also covers a row id the registry does not hold, but the sentence says "inputs carry no support row".
**Fix:** "This estimate's inputs name no registered support row, so ..." Test both inputs.

### N5 (minor, X233): `n_constant_fits` is misdescribed
It counts classification regressions that have a fold with one class, and a repeated fit reports the largest count over
splits (`longitudinal/structural.py:967-969, 1112`). It does not count "one-class folds".
**Fix:** "counts classification regressions with a one-class fold". Also add R10's omitted clause to the docs: a
blip fit's held-out report covers stage A; stage B keeps only the Super Learner record.

### N6 (minor, X227/X305): two formatter details
- The concentrated note prints `{count:.2f}, floor 2`, so 1.996 reads "2.00, floor 2". The plan's list names only the
  `.0f` notes. Add it.
- Tilt ratios and deltas, and the dose floor, use `:g` (six digits) now. Pass `spec="g"` there; the default `.4g`
  would change ordinary text, which the plan promises not to do.

### N7 (nit, X302): the no-count test reads `support.reason`
With `classification=None` (a classifier failure) the support is `UNCLASSIFIED` and holds no marker, so a no-count
estimate falls into "few rows, not widened". Fall back to the record's own all-case `plain_reason` when the support is
`UNCLASSIFIED` and `leverage` is None.

### N8 (nit, tests)
- X214: the page will hold the previous run's 3,350 and 650, which the current CSV cannot confirm. The parser must read the
  current-run passage only, or it fails on true text.
- X302: compare the stored variances with a relative tolerance; library versions float.

## Checked and correct

- Formatter: rounding at one common precision is monotone, so once every unequal pair differs the printed order is
  the true order; 17 digits always separate two doubles. The `.0f` rule gives 19.6 against 20. Printing all returned
  texts removes R3's three failures.
- X214: every number, and both runs' splits, match the CSVs at `465bea196` and `6afacaede`; the roadmap paragraph is at
  lines 1955-1960.
- X215: the text holds for raised floors, lowered floors and window-count failures. The acceptance claim matches
  `dose-response.md:328-331`. The control in the test is real.
- X225: `ratio_contrast` refuses inputs not on the level scale, so `derives` cannot license a ratio of two effects. The
  E-value's derived calls read row-carrying fits.
- X284: both records' evidence sentences are true for their reasons, including a fit outside every family and the
  floor of 40. J - 2 is an upper bound under effective counts, the cap and fold evaluation.
- X302: derived estimates inherit the marker, because `combine_support` joins the reasons of experimental inputs. Reading
  `scales_variance` separates the replicate and jackknife routes.
- X233: the first-split statement matches `structural.py:1095-1113`; `_combine` strips at two places (387, 390).
- Vacuity: the tests of X214, X215, X225 and X284 have real controls. X302's become sufficient with N2 and N3.

## Remediation (plan rev 3)

All findings adopted: N1 in X284, N2, N3, N7 and N8 in X302 (N8 also in X214), N4 in X225, N5 in
X233, N6 in X227 and X305.
