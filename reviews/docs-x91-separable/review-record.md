# Review record: docs/examples/separable-effects.ipynb

Branch `claude/project-thread-1nxiuy` of cleverly-tmle. Answer key and claim ledger:
[answer-key.md](answer-key.md).

## Rounds

| round | reviewer | result |
| --- | --- | --- |
| accuracy 1 | Opus, repo access | Q7 rejected (copied Q2), replaced; 9 findings, all fixed: where-next links, separable weight factor, order meaning, missing conditions, "affects both", "shift both", subset SE for 70% samples, placebo wording, experimental reason |
| implementation | Opus, repo access | no correctness bug; truth matches the library's separable composition in both orders to 6e-17. Fixed: exact library witness for both orders, Monte Carlo at every check day, callback pins given rounding slack, `n` refusal, public names, backend docstring |
| persona 1 | fresh, reader view only | quiz Q1 to Q7 correct; page-specific blocking flags fixed (supplement death +1.0 in At a glance, why the absent arrows identify the plan, standard dose, identify/RegimeMean meaning, condition count, correction-step purpose, nuisance_models, order meaning) |
| accuracy 2 | same reviewer | two new errors (plan clauses swapped; "an error in the hazard models" overstated) and three minors, all fixed |
| persona 2 | fresh | quiz correct; fixed: what the supplement figures compare against, follow-up framing, `followed`, month-by-month fit, manager bottom line, order heading |
| accuracy 3 | same reviewer | no scientific error; "study design" renamed "study description"; ledger rows refreshed |
| persona 3 | fresh | quiz correct; fixed: the order sentence in At a glance, why a common cause of both events breaks the plan, the `t=3` hint |

Mechanical report: PASS, 1,999 of 2,000 main-path words.

## Open flags after three persona rounds

The guide says to stop after three rounds without a full pass and report the open flags. Every
quiz answer was correct in all three rounds, At a glance gave the answer each time, and the
accuracy reviewer has no open finding. The remaining blocking flags come from shared tutorial
structure or from library output, which every tutorial prints, rather than from this page:

- `StudyProtocol` output labels ("Intercurrent events", "hypothetical strategy", "Interference
  unit") and no constructor example in the protocol cell. Same in every tutorial.
- The `identify` summary: "ey_regime", "Answered by: adjusting for history", the six-method table
  and its note [2]. Same in every longitudinal tutorial.
- `cif_regimen` and `ate_regimen` are never expanded; the meaning table in the output explains
  each row.
- The `supported` label and the "licenses" wording in library warnings.
- The E-value has no yardstick on this page beyond the leave-one-out refits.

Recommendation: fix these once, in the library's summary text or a shared "reading cleverly
output" page linked from every tutorial, rather than spending this page's 2,000-word budget.

## Retained tells

- At a glance lists the untestable conditions in one sentence (stacked qualifiers): the accuracy
  review requires every condition the headline needs in the lead.
- Effects and conclusion cells repeat the headline numbers: the conclusion is the stand-alone
  answer for a reader who skips to it.
- "works month by month on the checks, not on exact days" (X, not Y): the contrast is the point.
