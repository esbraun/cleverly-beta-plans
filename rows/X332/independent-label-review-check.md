# X332 check of the independent review of the support label

Checked: `5af1a8ba` against the merge base `581e1a3a`. The report is [independent-label-review.md](independent-label-review.md). The change was read as a diff,
and the labels were read on real fits (2,000 rows, binary outcome, logistic learners, in sample and with ten folds).

**Recommendation: merge after two corrections of text. No hold and no repeat.** Every fit of the learned rule's value and of its contrast reads
experimental, as the owner decided, and no label has to change.

| finding | their rating | verdict | checked severity | before the merge |
| --- | --- | --- | --- | --- |
| 1. A fit saved before the change loads with its old label | blocker | true, and it is the rule of the library | not a defect | no |
| 2. The fixed comparator beside a learned rule loses its label, with a wrong explanation | major | the label is the plan's choice, the explanation is wrong | minor (text) | yes, two sentences |
| 3. The docstring asks for cross-fitting | minor | confirmed, older than the change | minor (text) | yes, same docstring |

## 1. Saved fits

cleverly keeps no compatibility for saved results. `CLAUDE.md`, "Compatibility", forbids re-stamping a saved artifact and any migration on
load. A result carries the label of the version that wrote it, and a new fit or a refit gets the new one. The report found that both work.
The warning on a different version does not fire here, because both commits carry the version 0.2.12. That holds for
every change between two releases and is not a matter for this row.

## 2. The comparator

Section 2b of the plan says that all `P11` rows leave the registry, and the owner chose "every fit". So the loss is intended. It is also consistent. The value of
`Static(1)` requested alone reads the same label on the same ten folds:

| fit | estimate of always 1 | label |
| --- | --- | --- |
| beside a learned rule, ten folds | .482 (.451 to .512) | experimental |
| alone, ten folds | .482 (.451 to .512) | experimental |
| alone, in sample | not compared | supported, row T19 |

What is wrong is the text:

- `LearnedRuleContrast` says that every row of the fit is experimental "for the reason `LearnedRuleValue` gives". For the comparator that is false, since its rule is fixed.
- The summary says "No validation study covers this kind of fit" of the comparator. A study did measure it (coverage .950). Its row was withdrawn with the others.

**Smallest fix.** In the docstring: "The learned rule's value and the contrast read experimental for the reason `LearnedRuleValue` gives. The comparator's own value reads
experimental because no registered row covers a fit with a learned rule. Request the regime in a fit of its own to read its label there." Give the comparator a support reason with
the same content in place of the general sentence, and assert it in the test that already separates these names (`_learned_rule_support.py`).

## 3. The docstring

An in-sample fit runs, and `available_methods()` says so. Replace "The fit needs cross-fitting with at least two folds" by: "A cross-fitted fit needs at least two folds.
Without cross-fitting the target is the value of the one rule learned on all rows."

## The other questions

- No registered row of family `P11` is left.
- The labels of retargeted fits of the optimal rule now follow their parent fit. That is a correction, and the plan's X331 decision is separate.
- Not repeated here: weights, clusters, strata, repeats and intermediates. The report ran them, and all read experimental.
