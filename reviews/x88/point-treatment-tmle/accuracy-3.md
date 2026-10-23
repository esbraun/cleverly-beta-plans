# Accuracy review 3: docs/examples/point-treatment-tmle.ipynb (third draft, e9e3f013)

Scope: the diff from 24701674 to e9e3f013, which touches only the notebook. The reader's view is
/tmp/claude-0/persona3/page.md. I edited no repository file.

## Verdict: APPROVE WITH CHANGES

N1 to N4 and the optional slope note are resolved, and every flagged addition is accurate. Three
findings remain, all low severity and all wording only. The main path is at 1,996 of 2,000 words.

## What changed in code and outputs

The cell ids and their order are unchanged. Code changes:

- `data`, `protocol`, `identify`, `estimate` and `sensitivity` gained comments only.
- The `generated-outcomes` comment was reworded.
- `assessment` gained one print, `outcome model R^2: 0.67`.

Apart from that line, no output changed, so no fit or estimate moved.

## The items you asked about

- **The `StudyProtocol` keywords in the protocol comment are correct.** The ten keywords match the
  init fields of `StudyProtocol` in `src/cleverly/protocol.py` (lines 94–103), in the same order,
  and `schema_version` is `init=False`. `cleverly.StudyProtocol` is exported. The five fields
  typed `Sequence[str]` are the five shown as tuples.
- **Outcome R² is out of fold.** `validation/nuisance.py` computes `r2 = 1 − mse/variance` on
  `nuisance.outcome.observed`. Those are the first-stage predictions at each patient's observed
  offer, before the correction step. They are out of fold whenever the fit cross-fits (line 984),
  so they are out of fold here. "Explains 0.67 of the score's variation" is accurate. To be
  precise in two words: "on patients it was not trained on".
- **The overlap reading ("even the true probabilities stay above 0.05") is accurate.** The true
  propensity is 0.05 + 0.90·expit(·) (`nonlinear_dgp`), and the callback asserts that min g ≥ 0.05.
  The sentence carries "here", so it does not suggest a real analysis can know this.
- **At a glance, the "eight times" claim is true but could be sharper.** The 0.24 crossing is for
  the one-sided 95% lower limit at rho = 1. I re-ran the fit. To move the point estimate itself to
  zero at cf_y = 1, the bound needs about 0.264 (lower end 0.0014 at 0.26 and −0.0007 at 0.265),
  about 9.4 times 0.0282. So "more than eight times ... to erase the effect" holds under either
  reading of "erase", and the worst-case rho makes "would need" conservative. Finding R1 below
  covers what remains.
- **The robustness value "far above both recorded characteristics on the weight side" is true:**
  0.445 against 0.0282 and 0.0587. See R2.
- **The stress-surface takeaway "at most 0.0578 here" is true over the grid.** See R3.

## Remaining findings

### R1. LOW: At a glance, "a link to the offer more than eight times as strong as `discharge_risk` has"

The "link to the offer" here is the bound's weight-side strength. On that scale `discharge_risk`
is not the strongest recorded characteristic. I ran `benchmark()` for all four:

| characteristic | weight-side strength |
| --- | --- |
| `discharge_risk` | 0.0282 |
| `age` | 0.0308 |
| `medication_burden` | 0.0587 |
| `prior_utilization` | 0.0766 |

A reader who knows `discharge_risk` as the main driver of the offer will read "eight times
`discharge_risk`" as more reassuring than it is. Against the strongest recorded characteristic,
the margin is about three times.

The sentence is not false, and the sensitivity section defines the scale. Two options:

- **Word-neutral:** anchor on a covariate the reader can compare. "Erase" can stay, since erasing
  the point estimate takes even more (about 9.4 times).
- **Precise:** "more than eight times `discharge_risk`'s (and about three times that of any
  recorded characteristic)". This needs all four benchmarks printed, or an UNPRINTED entry with
  this re-run as its source.

The same point applies to "far above both recorded characteristics". That phrase should read
"both benchmarked characteristics", because the page records four. A clause such as "though
`discharge_risk` exceeds it on the score side" would stop a reader from over-reading the
comparison.

### R2. LOW: `failure-reading` drops the flexible-model caveat entirely

The second draft moved "Flexible models make a right model more likely without guaranteeing it"
to the main path and removed it from Details (round-1 finding 6). The third draft removes it from
the main path too, so the page no longer says it anywhere. The ledger records it as "moved to
Details".

The sentence "Other simulated data, another sample size, or other learners can change this
pattern" was also cut from the probe Details. The conclusion's one-sample caveat covers that
second cut. Fix: restore the clause in Details at no main-path cost, for example "Flexible models
make a right model more likely, and they do not guarantee one." Or update the ledger with a reason.

### R3. LOW: `simulated-confounding-reading`, "moves the estimate by at most 0.0578 here"

The number is the largest move over the grid tried, at outcome strength 2.0, not a ceiling. A
larger outcome strength would move the estimate further. The move also comes from the variable's
chance association of 0.0146 with the offer, which the Details explains. Fix: "by at most 0.0578
over the strengths tried". The rest of the takeaway is correct: the treatment-axis drops come
from relabeled offers (misclassification), and the bound remains the number to report.

### Notes, not findings

- **`estimate-reading` Details.** The sentence "This checks the page, and it is not a validation
  study of the method" is gone. "A simulation we ran for this page" still implies it. Acceptable.
- **`refutation-heading`.** It no longer says that each check runs 20 refits, so the reader learns
  the count only from the Details' "with 100 refits" contrast. Not an accuracy issue.
- **The rest of the new prose is accurate:** the propensity definition, the protocol-field reading,
  the identify reading, the assessment heading, the sensitivity-heading worst case, the
  generated-outcome comment and where-next.
