# X88 wave B: accuracy review 3 of the cross-fitting rewrite

Branch `claude/project-thread-ejbx32`, HEAD `a009f60` (round 2 reviewed `07f6115`). The reviewer
read round 2 (`accuracy-2.md`), the amended key, the reader's view (`render/r4`, byte-identical to
a fresh render of HEAD: "PASS; 1995 main-path words of 2000"), and
`git diff 07f6115..a009f60 -- docs/examples/cross-fitting.ipynb tests/`. Changed claims were
checked against `src/cleverly`, the technical reference and the stored outputs, plus one scratch
refit of the estimate cell (`scratchpad/acc3/nu2.py`). Working tree clean; no tracked file edited.

Checks run by this reviewer: `ruff check .` (all passed), `ruff format --check .` (1648 files
already formatted), fast tier `-k cross-fitting` (5 passed), `tests/unit -k prose` (27 passed).

**Verdict: REVISE.** Every round 2 finding is fixed, and no fit, seed or draw changed. One new
Go-deeper clause implies something false about this grid (finding 1). One new print label
misnames the printed number (finding 2). The key has a few stale rows (finding 3). None of the
fixes touches the main-path word count.

## Round 2 findings

| # | status | current text / evidence |
| --- | --- | --- |
| 1 ruff | fixed | `ruff check` and `ruff format --check` clean; the two long prints are now in ruff's wrapped form |
| 2 shuffled-offer check | fixed | "The point-treatment example runs the shuffled-offer check (`placebo`), so this page leaves it out. A check on an outcome the offer cannot affect needs such a second outcome, and these data hold only the score." |
| 3 in-sample ESS | fixed | assessment-reading: "The in-sample fit's larger effective sample sizes come from overfit probabilities near each patient's actual offer." The estimate-reading team sentence is cut |
| 4 team confounding | fixed | surface-heading: "Then the team would be a confounder, and declaring the team column would not remove that bias." (Key note 1 is half stale; finding 3) |
| 5 "on purpose" | fixed | "The outcome model is deliberately too simple, and the estimate stays right because ..."; the Details sentence uses round 2's wording |
| 6a | fixed | "The estimate uses two helper models (`required nuisances`)" |
| 6b | fixed | "so an offer must mean one thing" |
| 6c | fixed | the 0.39 clause is deleted |
| 6d | fixed | "a standard error 0.73 times the out-of-fold one" |
| 6e | fixed | "The bound scales with $\sqrt{\nu^2}$, where $\nu^2$ is the expected squared weight" |
| 6f | fixed | "a level that gives a verdict" |
| 6g | fixed | "so the result depends less on any one split" |
| 6h | fixed | callback comment is now "The median-rule fit prints the limit line." |

## Outputs: no fit, seed or draw changed

I compared every code cell's source and stored output between `07f6115` and `a009f60`
(`scratchpad/acc3/cells.py`). The cell order and ids are the same. The only output changes are
three:

- the estimate cell's provenance timestamp;
- `assessment`: "outcome model R^2: 0.67" became "share of score variation the outcome model
  explains (R^2): 0.67";
- `sensitivity`: "nu^2, which scales the bound:      4.5363" became "nu^2, the average squared
  weight:   4.5363".

The source changes are those two labels, two comments (estimate, sensitivity) and ruff's
re-wrapping of three prints (`team-clusters`, `assessment`, `bounded-truth`). Every number in every
output is byte-identical. The only test change is the round 2 6h comment.

## Changed claims checked and correct

- estimate-heading, the q_bounds sentence: "If the code instead took the data's own minimum and
  maximum, held-out patients would help set the range and so shape their own predictions."
  `TMLE._outcome_scale_refusal` says that with `q_bounds=None`, `_scaler` takes the endpoints from
  the whole sample's outcomes, "so the split no longer separates what a fold saw from what it is
  scored on". Correct, and the code comment states the refusal.
- estimate code comment: "Lines such as ATT/ATC, fluctuation, and (Levy) record settings you need
  not change." The ATT/ATC bound does not apply to an ATE, and the fluctuation and stacked-Levy
  lines are the method's defaults. Fair.
- assessment-reading, the in-sample ESS sentence: with $w = 1/g$, overfit probabilities pushed
  towards each patient's own arm give weights closer to 1 and more even, so the ratio rises. This
  matches the printed 0.90/0.92 against 0.83/0.90 and the Details "on all 200 draws".
- `R^2` label: `validation/nuisance.py` computes `1 - mse / variance`, the share of variation
  explained. Correct.
- team-clusters-heading, "deliberately too simple": correct (round 2 finding 5).
- team Details mechanism sentence: correct as round 2 proposed it.
- team-clusters-reading: "trained on teammates, whose results move with the patient's" holds for
  the shared $0.6u + 8.0\,au$ term. The new link resolves, and the linked page's properties
  rows give 0.8413 and 0.9475.
- sensitivity code comment: "the bound grows with its square root" matches
  `max_bias = sqrt(sigma2 * nu2)` (`omitted_variable.py`).
- refutation-reading: "(their spread is 0.0950 standard errors)" matches the printed
  "spread of the paired differences (SE units): 0.0950".
- plasmode heading, "Check the team interval when teammates are independent": matches
  plasmode-reading ("the simulated outcomes have no team effect at all").
- surface-heading confounder sentence: correct (round 2 finding 4).

## Findings

### 1. The grid cannot "say more" at higher strengths here (should fix, Go deeper)

- Cell: `surface-reading`.
- Text: "This grid therefore says little about confounding; it would say more at strengths that
  make the hidden variable track the offer."
- Wrong: the clause implies that larger treatment strengths would tie the hidden variable to
  the offer. For a binary offer they do not. The flip is $A' = A$ XOR $1\{U \ge c\}$ with $U$
  independent of $A$, so $\mathrm{Cov}(U, A') = E[U\,1\{U\ge c\}](1 - 2p)$. That is near zero
  for a near-even split at every strength. Here $p = 0.488$ (`make_clustered(n=3000, seed=34,
  cluster_size=15, family="binomial")`, mean of `A`), and the output already shows the association
  falling as strength rises: 0.0142 at 0, 0.00905 at 0.1, 0.00839 at 0.2.
- Evidence: the `simulated_confounding` docstring (`sensitivity/simulated_confounding.py`, around
  line 1782): "For binary treatment, the flip is non-differential misclassification. Its induced
  association depends on the treated fraction. A balanced design reports an association near
  zero." The `_baseline_treatment_association` docstring says the same. `_flip_binary` is
  `np.where(mask, 1.0 - values, values)`.
- Fix (Go deeper, no budget): "This grid therefore says little about confounding: about half the
  patients got the offer, so flipping offers in the hidden variable's top tail barely ties the two
  together at any strength." Or delete the clause after the semicolon.

### 2. The printed $\nu^2$ is not this sample's average squared weight (minor)

- Cell: `sensitivity`, the label and comment ("nu^2, the average squared weight:   4.5363";
  "# nu^2, the average squared weight, sets how far ...").
- Wrong: the default estimator is doubly robust, $E_n[2m(O,\hat\alpha) - \hat\alpha^2]$
  (`omitted_variable.py`, `nu2_estimator` docs), not the mean of the squared weights. On this fit
  the mean of the squared fitted weights is **4.7652** (`elements.riesz_representer`, also the
  `"plugin"` estimate), while 4.5363 is printed under that name. The sensitivity Details describes
  the doubly robust estimate correctly, so the page contradicts itself for a reader who squares
  the weights.
- Evidence: scratch refit of the estimate cell (`scratchpad/acc3/nu2.py`): psi 0.157313 as stored;
  `nu2 dr 4.5363`, `mean alpha^2 4.7652`, `plugin 4.7652`.
- Fix (code only, no prose budget): label "nu^2, estimated average squared weight:" and comment
  "# nu^2 estimates the average squared weight; the bound on how far a confounder of given strength
  can move the estimate grows with its square root." The label change needs a re-execution, which
  changes no fit. No callback asserts the label.

### 3. Key amendments: a few rows lag the page (minor, key only)

The key matches the page on the quiz answers and on most round 2 amendments: Q5, the Q-misspecified
row, the fingerprint row, the placebo and negative-control rows, the five-folds and 10,000-row
rows, the construction-line row and the in-sample ESS row. These rows lag:

- `23c93e87` rcc row: "kept (main: -0.165 vs 0.2008) and Details (the rest)". The refutation is
  under Go deeper, the dropdown is gone, the mean-in-SEs claim is now "steady ... (their spread is
  0.0950 standard errors)", and "five refits estimate both spreads imprecisely" was dropped with no
  reason recorded.
- Note 1: the amendment is prepended, but the body still says "The plan cell keeps both halves ...
  if it did, declaring teams would not remove the bias". The plan keeps only the first half.
- `affef4ed` "no plasmode on the boosted fit": "kept: bounded-reading". It is in
  `plasmode-heading` ("400 boosted refits would take over half an hour").
- `team-clusters-reading` "both cover 0.104": "kept". It is now only in the output's
  `covers truth` column.
- estimate-heading q_bounds row: "refusal implied: 'you must state it'". That phrase is gone. The
  refusal is now implied by the code comment ("cannot use out-of-fold predictions in cleverly")
  and the new hypothetical sentence.
- assessment-reading "calibration slope 0.9611: kept (0.96)". The prose says "near 1"; 0.96 is
  printed.
- Add rows for findings 1 and 2 if the fixes are taken.
