# Implementation review of X121 part (c) (`conditional-effects`)

Reviewed `git diff origin/main...HEAD` in cleverly-tmle (branch `claude/project-thread-gz6521`, head
9b348153) against `rows/X121/plan-c.md` rev 2, `plan-c-review.md` and
`reviews/ex-conditional-effects.md`. Probes ran in the notebook's own namespace (all code cells
except the refit cells, executed from the committed notebook). The scripts and logs are under
`/tmp/claude-0/impl-review/probe/` (`p1` to `p3`).

**Verdict: fix first.** The page is a large improvement and almost every number checks out. One
blocker: `interpret` reads the robustness value as the strength a confounder needs, which the guide
forbids and a probe shows is false. Two majors: the new sensitivity-table row in the guide is wrong
about `refute` on a log-ratio projection, and the simulated-confounding lesson fails the checks rule.
The rest are minor items and nits.

## Gates run

| check | result |
| --- | --- |
| `pytest -q -p no:cacheprovider tests/unit/test_documentation_runtime.py -k conditional-effects` | 10 passed (26 s) |
| same, `-m slow` | 1 passed (43 s) |
| `tests/unit/test_documentation_links.py -k conditional-effects` | 8 passed |
| `tests/unit/test_documentation_prose.py` | 25 passed (ledger current) |
| `python -m tests.prose --path docs/examples/conditional-effects.ipynb` | 41 advisory long sentences, nothing gated |
| `scripts/render_for_reader_review.py` | PASS, 1,884 of 2,000 main-path words, 3 dropdowns |
| `scripts/execute_notebook.py ... --check` | every cell reproduced its stored non-image output. With `MPLBACKEND=Agg` set, it reports a spurious difference: the figure display outputs are missing, so do not set it for this check |

## Findings

### B1 (blocker): `interpret` reads the robustness value as the strength a confounder needs

`interpret`: "A left-out common cause would have to explain about 8% of both the purchases left
unexplained and the variation in the fit's weights to erase the net gain." The guide's
omitted-variable rule (`example-notebooks.md` L279) says: "Read the robustness value as a floor ...
Do not read it as the strength a confounder needs, since one strong on a single side can erase the
effect with the other side below it." The probe confirms the sentence is false here (`p2.log`,
`scored.sensitivity.omitted_confounding`, net = lower end minus `coupon_cost` 0.0530):

| cf_y | cf_d | lower end of the net gain |
| --- | --- | --- |
| 0.5 | 0.03 | -0.036 |
| 0.03 | 0.5 | -0.077 |
| 0.05 | 0.3 | -0.054 |
| 0.078 | 0.078 | 0.000 |

A cause at 0.03 on one side, well below 8%, erases the net gain once the other side is strong. The
sensitivity lesson reads the floor correctly, but the conclusion, which is the sentence a team
quotes, overstates how robust the decision is. That is what plan-review B1 was meant to prevent.
Two further gaps: the callback pins no value near 0.078 (`_check_sensitivity` asserts only
`0 < to_cost < to_zero < 1`), and `interpret` quotes a Go deeper lesson with no
`NARRATION_SOURCES` entry (guide L89 to L90; the mechanical check misses it because "8%" is not a
decimal).

Fix: write something like "a left-out common cause weaker than about 8% on both sides (the
purchases left unexplained and the variation in the fit's weights) cannot erase the net gain;
one strong on a single side can." Add `0.075 < to_cost["rv"] < 0.085` to `_check_sensitivity`,
and record the source in `NARRATION_SOURCES`, or say in the dict's comment why a percentage needs
no entry.

### M1 (major): the new sensitivity-table row is wrong about `refute` on a log-ratio projection

The row in `docs/development/example-notebooks.md` (L314) says: "on the EP curve and a log-CRR
projection, none: every sensitivity entry and `refute` refuse. On a difference-scale
`cate_projection` coefficient, `robustness_value(estimand=...)` and `omitted_confounding(estimand=...)`."
I ran every entry (`p1.log`):

| fit | `robustness_value` | `omitted_confounding` | `contour` | `evalue` | `simulated_confounding` | `refute` |
| --- | --- | --- | --- | --- | --- | --- |
| EP curve (difference and log ratio) | refuses | refuses | refuses | refuses | refuses | refuses |
| `log_crr_projection[severity]` | refuses | refuses | refuses | refuses | refuses | **runs** (3 tests, no verdict) |
| `cate_projection[cos1(age)]` | runs | runs | **runs** | refuses | refuses | **runs** (3 tests, no verdict) |

The EP-curve half of the row is right. The log-CRR half is false for `refute`. The difference-scale
half is incomplete: `contour` also reads the bound, `refute` runs, and `evalue` and
`simulated_confounding` refuse ("a working-model coefficient of a conditional contrast has no
derivation of it"). The "bound runs on a difference-scale `cate_projection` coefficient" claim
itself is right: rv 0.091, range 0.069 to 0.133 at 0.03.

Fix: rewrite the row. EP curve: none, every entry and `refute` refuse. Log-CRR projection: every
sensitivity entry refuses (the linearized bound is not derived), and `refute` runs with no verdict.
Difference-scale coefficient: `robustness_value`, `omitted_confounding` and `contour` on one
coefficient; `evalue` and `simulated_confounding` refuse. Keep the sentence about a decision taken
from the curve.

### M2 (major): the simulated-confounding lesson fails the checks rule, and its reading misdescribes the flip

`example-notebooks.md` L338 to L341: "a simulated-confounder surface whose induced treatment
association stays near zero measures mislabeled treatments rather than confounding, so it qualifies
only when it is the only sensitivity output that reads the page's own fit. Otherwise name the check
in one sentence and link `point-treatment-tmle.ipynb`." Here the induced association is at most
0.056 in size, and the omitted-variable bound already reads `scored`, so the cell does not qualify.
Plan-review M4 asked for the cell but allowed "a true reason it does not apply". This rule is that
reason, and I missed it in the plan review.

The reading is also wrong in a statistical point. "Here it barely changes who got a coupon" is
false: a treatment strength of 0.25 flips a quarter of the coupon labels, in the latent tail and
independently of W and A (`simulated_confounding.py` L1253 to L1270, L1908 to L1914). What stays
small is the latent's correlation with the coupon. "At most -0.056" should be "at most 0.056 in
size".

Fix: drop the `simulated-confounding` cell and its reading. Remove the cell from `REFIT_CELLS` and
remove the `surface` assertion from `check_refits`. Add one sentence to `sensitivity-reading` that
names the stress test and links `point-treatment-tmle.ipynb`. If the author keeps the cell
instead, rewrite the reading: the surface flips coupon and purchase labels in the same latent tail,
the flip is barely linked to the coupon, so the surface shows mislabeling, not confounding of a
stated strength.

### m1 (minor): the trial EP curve names one of its two `experimental` reasons

`trial-reading`: "reads experimental, since no study measures it at a fixed size." `ep_status`
gives two reasons: the pooled outcome regression, and the fixed log-ratio size, which also says
"at a fixed size its debiasing does not solve the projection's efficient score"
(`ratio_curve.status_reason`). The plan named the same omission for the headline. Fix: add
`outcome_by_arm=True` to the trial EP fit. I ran it: the printed ratios are identical (1.03, 0.92,
0.70, 0.54, 0.48), and the only remaining reason is the fixed size. Otherwise name both reasons.

### m2 (minor): three readings claim slightly more than the draw shows

- `assessment-reading`: "the five groups ... sit within 3 points of their stand-ins". The largest
  gap is 0.0311 (shown as 0.006 against 0.037), and the callback allows 0.035. Say "about 3
  points", or tighten the assertion to match.
- `estimate-reading`: "runs high from 20 to 60". At 40 the curve reads 0.159 against 0.163, and
  the callback allows -0.01 ("high, or about right"). Say "runs high from 20 to 60 except near 40",
  or "high or about right".
- `projection-reading`: "a draw that runs high everywhere". At 80 the estimate, -0.001, is below the
  shape's truth of 0.006. Say "at every age up to 70".

### m3 (minor): the EP gap sentence leaves out the outcome type and the conditions the label rests on

`method-evidence`: "The EP study ran 1,000 to 4,000 rows with ensemble learners, so this page's
8,000 rows, six waves and logistic models rest on its theory there." The ep-cate laws have
continuous outcomes (normal noise, `ep-cate.md` "What was tested"); the page's binary outcome is not
measured either. "Rest on its theory there" does not tell the reader anything they can act on.
Plan-review M2 asked for the conditions in plain words. The label's own reason says the claim
rests on EPL Theorem 5, "whose conditions C1 to C6 the user must judge". Fix: name the binary
outcome, and say that outside the study's sizes the label rests on the method's theory and on
conditions about the models the reader must judge.

### m4 (minor): `interpret` leaves out the projection bound and uses an unswept multiplier

- Plan-review M3 asked `interpret` to summarize the bound on the first cosine wave (rv 0.091), since
  "the effect falls with age" is half the conclusion. It is not there.
- "Nearly twice the gain of a coupon for everyone" (0.0524 against 0.0286). Guide L273 says to
  quote the printed numbers rather than a multiplier unless the relation holds on at least 90% of
  swept draws, and the sweep does not record it. Quote the two numbers, or add the ratio to
  `sweep.py`.

### m5 (minor): one projection assertion cannot fail

`_check_projection` asserts `bounds.lower < slope < bounds.upper`. Any bound at positive strengths
brackets its estimate, so this is the §5 witness plan-review B1 called unable to fail. The reading's
"up to 0.091" is pinned only by `0 < rv < 1`. Fix: pin `0.085 < slope_robustness["rv"] < 0.097`, or
assert that `slope_bounds.lower > 0` (the fall survives at 0.03), which is what the reading
implies.

### nits

- `score` comment: "support is its status (validated or experimental)". The values are `supported`
  and `experimental`.
- `sensitivity-reading`: "the net gain stays between 0.042 and 0.093" is the range of the estimate
  under that bias, with no sampling error (the confidence limits give 0.020 to 0.116). Say "the
  estimated net gain would lie between".
- `title`: "That interval is the page's measure of uncertainty for the decision" (CE-S7). The
  learned rule also prints an interval for a decision. Say "for the rule's value on new customers"
  or drop.
- `learned-rule-heading`: "a cross-fit" is not defined. `assessment-heading` uses "held-out folds"
  before any plain definition of a fold (render report, first-use table).
- `refute-heading`: "The curve itself cannot be refuted or bounded" could add "the projection
  lesson bounds a simpler shape" (plan-review M3's pointer).
- `example-notebooks.md` L11: the X88 removal leaves "The" alone on a line before the link. It
  renders correctly; reflow it.

## Checks with no finding

- **1. Accuracy, otherwise.** Every other number in every markdown cell matches the stored outputs,
  and a fresh run reproduces them. The `refute` reading matches `check_refits`, and `descriptive`
  is read correctly (no `VERDICT_EVIDENCE` row covers the fit). The sensitivity lesson names both
  sides and reads the floor correctly. `null_hypothesis=coupon_cost` fixes plan-review B1. The
  projection's truth (a 4-column `evaluate`, asserted) matches 0.1096, 0.0871, 0.0095, -0.0043.
  Every coefficient interval covers it, only the age-20 pointwise interval misses, and the band
  covers. The sweep (`summary.log`, 200 draws, seeds 1000 to 1199, the notebook's configuration)
  gives 0.945 and 0.955, which supports "sampling variation" under guide L274. The sweep's cutoff
  quantiles (42, 50, 60) show this draw's cutoff of 60 is late, as the callback asserts. The spend
  coefficient is the change from spend 0 to 1 (`Linear` evaluates raw spend, which I checked). The
  learned-rule reading states the fold-rule estimand and the 0.054 ceiling (plan-review m1). The
  trial treatment-model sentence is true: declaring the probabilities turns both the EP curve and
  the line `experimental` (`p2.log`; the line reads -0.997, -1.444 to -0.549). The headline label
  sentence matches `ep_status`: a cv size or a pooled outcome model adds a reason. The study links
  all resolve. The nearest-study rows match the support reasons (`T02.binary` and
  `T02.continuous`, differing on family). `compare=` reads `experimental` because of the continuous
  outcome, and `assess_score` reads `supported`.
- **3. Callback, otherwise.** No assertion in `check()` reads a refit-bound name: `refutation`,
  `rule_support`, `surface` and `stability` are read only in `check_refits`. The cost-null witness
  is real. If `null_hypothesis` is dropped, `to_cost < to_zero` fails. If a different null (such as
  `COST`) is used, the recomputation at `coupon_cost` fails. `REFIT_CELLS` is in notebook order and
  passes the derived-refit test.
- **4. Page rules, otherwise.** The outline order is right. There is exactly one level-two Go
  deeper, after `interpret`, opened by refutation, sensitivity and "How we know the method works"
  (plan-review m5). `interpret` says what refutation found and what no check covers, and says once
  that the page is one draw. Each figure is paired with printed values: the calibration bins, the
  band table, the gain at 40% and the AUTOC. Every seed is set or defaults deterministically to 0
  (the `calibration`, `risk_comparison`, `modifier_stability` and `stability` diagnostics; `--check`
  reproduces). No refusal is shown as a lesson.
- **5. Writing.** The main path is 1,884 words. On the main path, "regime", "label", "stand-in",
  "TMLE" and "CATE" are defined where they first appear, and "projection" and "AUTOC" are defined
  in their Go deeper lessons. No paragraph has more than five sentences, and there are no em
  dashes. The 41 long sentences are advisory. The longest (64 words, `protocol-reading`) could be
  split.
- **6.** All the gates above pass.
