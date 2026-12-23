# X290 implementation review 2

**Verdict: merge after the run** (cleverly-tmle `446b049c`, against plan rev 3.1). The library diff is correct, and every finding
of [review 1](impl-review-1.md) is fixed or kept by its own advice, one of them only in part. The findings below need no further review.

Counts: blocker 0, major 0, minor 1, nit 5. The study modules are another reviewer's and were not read.

## Verified, no finding

**Review 1, one by one**

| finding | state |
| --- | --- |
| 1 major, tutorial width and length | fixed: cell 24 says 0.072, as cell 23 prints. The notebook's tests in `test_documentation_runtime.py` pass, with the two decimal tests and the reader measures among them |
| 2 lower-side shortfall | fixed: both one-sided mutations of `_past_band` now fail |
| 3 structural copy test | fixed for a literal: `False` in `_strata.py` and at both `_tilt_targeting.py` sites now fails. A wrong expression still passes (finding 1) |
| 4 pilot coverage wording | fixed. The pilot's miss columns support "most misses had the truth above the interval" |
| 5 one pair's own summary | fixed: it prints the dose cause, and the mutation back to the old cause fails |
| 6 absent test changes | fixed: `_facts` compares the limits, df, few-rows pairs and shortfalls. The flagged `rule_widened` case fails when the flag is ignored |
| 7 docstrings | fixed at the four places named; the warning text stays, as accepted. One more is finding 4 |
| 8 contrast reason | unchanged by its own advice |
| 9 "names the few carrying rows" | fixed |

**The library diff, read afresh**

- **Rule.** `_takes_skew` holds each old exclusion plus the MOVER one, which `interval_scale` already read first, so no gaussian estimate changes scale.
  It reads no df. A flagged estimate has a df exactly where its scale is `skew_t`. The interval, the test, `interval_reference`, `to_dict`
  and the table read that one rule.
- **Signs.** `acceleration` above 0 widens the upper side. The replay agrees with a hand computation, and the $1 - Y$ fit reflects it. On the tutorial's
  25% pair the acceleration is -0.047 and the lower side is the longer one.
- **Copies.** Same-estimate copies pass the flag, medians, mixtures and identity contrasts take `all`, ratios and transforms drop it, `bound_limits` clears it.
- **Limits and band.** The few-rows limit is attached after the band's label, and only to supported pairs. The shortfall reads all pairs, those below the floor
  included. The band's fixed limits come first, and the limits hold no `;`, which `to_dict` uses as the separator.
- **Serialization.** The field is a plain default. Both properties are computed on read, so a saved copy cannot disagree with its frame. No compatibility code.
- **User text.** Read in full on the tutorial's fit: fit summary, one-pair summary, band label and pair label. They agree with each other and with the table.

**Tutorial and docs**

- The code cells up to the support table were re-run. Each interval, width, df, multiplier and count printed there equals the stored output and the prose.
- "A few heavily weighted subscribers" at 25% off is true: one subscriber carries 38% of the variance at bandwidth 2.5 and three carry 52% (24% and 33% at bandwidth 5).
- "About 2 for most bars" and "more than 250 at the other supported pairs" hold.
- `dose-response.md`, `inference.md`, both user guides, both **Recorded before** notes, X95 and `references.md` agree with the code. The envelope claim is right.

**Checks run.** Six changed test modules (skew, intervals, study route, rule-widened, dose response, assessment): 358 passed on a scratch copy. Notebook and
dose-response runtime tests: 10 passed. Prose, links and recorded-before: 8,103 passed. Ruff is clean on `src` and `tests`, and so is mypy on the three changed core
modules. Mutations: 10 run, 8 killed (the other two are finding 1).

**Not checked:** the docs site build, Python 3.11 and 3.12, the `slow` refit test, and the prose that quotes the probe being re-run.

## Findings

### 1. Minor: the structural copy test still accepts a wrong expression

`tests/unit/test_skew_interval.py:323-325`, `_copy_sites`. Anything that is not a literal counts as `"read"`. In `estimators/tmle.py`,
`skew_interval=estimate.rule_widened` (stratum embedding) and `skew_interval=bool(0)` (`_carry_cell_status`) both pass the file. The likely slip is a line copied
from its neighbour, such as `skew_interval=part.curve_t_reference`. No shipped site is wrong.

Fix: return `"read"` only when `any(isinstance(n, ast.Attribute) and n.attr == "skew_interval" for n in ast.walk(value))`, else `"constant"`, and add
the neighbour case to `test_the_structural_check_sees_a_copy_that_drops_the_flag`.

### 2. Nit: one pair's own summary does not say that its coverage can fall short

`src/cleverly/inference/_summaries.py:150`. `result.estimate(2.5, 25.0).summary()` prints df 12.6 and explains the t. The few-rows caveat is
only in `support.limits` and in the fit's summary. Plan section 2 says a pair "says so wherever it is reported". No estimate summary prints limits today.

Fix: optional. Print the few-rows limit in the full form when the estimate carries it.

### 3. Nit: the tutorial lost a definition and a referent

`docs/examples/dose-response.ipynb`.

- Cell 27 (`assessment-reading`) no longer says what a calibration slope is, on a page for readers new to it. Fix: "near 1, the value when predictions are neither
  too spread out nor too bunched".
- Cell 29 (`support-reading`): "The other ten pairs read `supported`" now follows the sentence on the finer grid, two paragraphs after the two flagged pairs.
  Fix: "The ten pairs above the floor".

### 4. Nit: one docstring still limits the df cell to a continuous outcome

`src/cleverly/_summary/_estimates.py:258-261`, `df_cell`. Fix: "of a continuous outcome, of a dose-response pair".

### 5. Nit: the probe's docstring names no commit

`reviews/notebook-review/probes/dose-response/sweep.py:16`: "Re-run for X290 ..., with cause.py and oracle_onestep.py at the same commit", but no commit is given, and the
logs beside it are still the old run's. Fix: write the commit when the new logs land, in the same change.

### 6. Nit: raw line lengths in edited docs

`docs/technical-reference/inference.md`, `docs/user-guide/inference.md` and `docs/user-guide/policies.md` have edited paragraphs with one very long or very short source line.
No gate reads this. Fix: rewrap when next touched.
