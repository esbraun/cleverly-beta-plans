# X88 wave B: accuracy review 4 of the cross-fitting rewrite

Branch `claude/project-thread-ejbx32`, HEAD `fd6c20f` (round 3 reviewed `a009f60`). The reviewer
read round 3 (`accuracy-3.md`), the amended key, the reader's view (`render/r5`, report "PASS;
2000 main-path words of 2000"), and `git diff a009f60..fd6c20f -- docs/examples/cross-fitting.ipynb`.
Changed claims were checked against `src/cleverly` and the stored outputs. Working tree clean; no
tracked file edited.

Checks run by this reviewer: `ruff check` and `ruff format --check` on the notebook (clean),
fast tier `tests/unit -k cross-fitting` (11 passed), `tests/unit -k prose` (27 passed).

**Verdict: APPROVE.** Round 3's three findings are fixed, every changed sentence is correct, and no
fit, seed or draw changed. Two optional nits follow; neither touches the main-path word count.

## Round 3 findings

| # | status | current text / evidence |
| --- | --- | --- |
| 1 grid "says more" | fixed | surface-reading: "about half the patients got the offer, so flipping offers in the hidden variable's top tail barely ties the two together at any strength." Matches the `simulated_confounding` docstring and the printed association falling from 0.0142 to 0.0084 |
| 2 nu^2 label | fixed | label "nu^2, estimated average squared weight: 4.5363"; comment "nu^2, the estimated average squared weight, sets how far ...". "Estimated" covers the doubly robust estimate (4.5363) against the plug-in mean of squared weights (4.7652) |
| 3 key rows | fixed | rcc rows (key lines 119-120) give the Go-deeper placement and why 0.2008/0.0950 left the prose; note 1 now says the plan keeps the first half only; plasmode row says plasmode-heading; "both cover 0.104" row says left to the output column; q_bounds row (line 72) describes the code-comment refusal; calibration row says "printed 0.96, prose near 1"; the amendments section records findings 1 and 2 |

## Outputs: no fit, seed or draw changed

Cell order and ids are identical (52 cells). Comparing every cell's source and stored output
between `a009f60` and `fd6c20f`, the only output changes are the estimate cell's provenance
timestamp (14:17:20 to 14:28:02) and the `sensitivity` nu^2 label. Every number is byte-identical.
Source changes in code cells: the estimate comment, and the sensitivity comment and label. The
rest are markdown cells: title, plan, estimate-heading, team-clusters-heading, assessment-reading,
refutation-reading, surface-reading.

## Changed claims checked and correct

- estimate-heading: "The correction step works on the score rescaled to 0 to 1, which keeps its
  predictions inside the possible range." `TMLE._scaler` maps a continuous outcome onto [0, 1]
  through `OutcomeScaler.from_outcome(observed, q_bounds)`, and the default `fluctuation="logistic"`
  "keeps targeted predictions inside the outcome's range" (`tmle.py` parameter docs). Correct.
  "A range taken from the data's minimum and maximum would let held-out patients help set it" matches
  `_outcome_scale_refusal` (endpoints from the whole sample's outcomes).
- estimate code comment: a cross-fitted continuous fit with `q_bounds=None` is refused
  (`_outcome_scale_refusal`, `INVALID_DECLARATION`), and the refusal names the in-sample fit as
  the remedy. "the too-narrow interval shown in the next section" is right: the next `##` section
  is "Why predicting on the training rows misleads", whose standard error is 0.73 times the
  out-of-fold one. See nit 1 for one loose phrase.
- title: "(from models trained without that patient)" is the right gloss of out-of-fold.
- plan: the point-treatment link is removed. The page still links that example in
  method-evidence and where-next, so key rows 38, 42 and 44 ("the linked example") still hold.
- team-clusters-heading: "Its effect is a change in the share of top-box patients." Correct (risk
  difference on a binary outcome).
- assessment-reading (merged): the numbers (0.0239, no cap, 83%/90%, slope near 1, PASS) and the
  in-sample ESS clause are unchanged in substance from round 3; "staff" for "the program staff"
  loses nothing.
- refutation-reading (trimmed): "-0.165 standard errors on average, less than a new split alone
  moves it" (printed seed spread 0.2008), "steady across the five refits" (printed paired spread
  0.0950), "The 70% refits spread about as the standard error predicts (the ratio `rho` is near
  1)" (0.0035 against 0.0036, ratio 0.986). Correct; the outputs still print each number.
- surface-reading clause: see round 3 finding 1 above.
- sensitivity comment and label: see round 3 finding 2 above.

## Findings (optional nits)

### 1. "the range would then come from the held-out patients" (nit, code comment only)

- Cell: `estimate`, the comment "because the range would then come from the held-out patients."
- Loose: with `q_bounds=None` the endpoints come from the whole sample, held-out patients
  *included*, not from them alone. The estimate-heading says it right ("would let held-out
  patients help set it").
- Fix (comment only, no prose budget, no re-execution needed): "because the held-out patients
  would then help set the range."

### 2. Key row for team-clusters-heading says "kept" for "not the score ATE" (nit, key only)

- Key line 88: "risk difference; not the score ATE | kept". The explicit "on a different scale
  from the score effect" clause was cut; the separation is now carried by "switches to a second
  simulated dataset" and "Its effect is a change in the share of top-box patients". Mark it
  "simplified: implied by the second dataset and the top-box effect".
