# Review record: `treatment-rules` (X68 N3)

Page: `docs/examples/treatment-rules.ipynb` on cleverly-tmle branch `claude/project-thread-mwx8ka`.
Thread: "Write the treatment-rules example". Plan: `X68-plan.md` rev 2.1, section 2.3.

## Label probe (rule 3.2), on the page's own law

Law: `cleverly.datasets.make_treatment_rules` (new module, `src/cleverly/datasets/treatment_rules.py`),
n = 2,000, seed 7. Learners: the gated study's outcome learner
(`PolynomialFeatures(2, interaction_only=True)` + `LogisticRegression(C=1e6)`) and
`LogisticRegression(C=1e6)` for the treatment.

| part | configuration | printed label | row |
| --- | --- | --- | --- |
| learned rule | `LearnedRuleValue`, `CrossFitting(n_folds=10, fold_evaluation=True)` | supported | T24 |
| learned rule (probe only) | the same with `n_folds=5` | supported | T24 |
| lottery | `RegimeMean((Static(0), Stochastic(..., density_kind="known")))`, `CrossFitting(enabled=False)` | supported | T20 (both rows) |
| lottery (first draft) | the same with `Static(1)` and a known `Rule` in `RegimeContrast` | supported | T20 |

The callback pins both rows (`_check_learned`, `_check_lottery`).

## Deviations from plan section 2.3, with reasons

| plan | page | reason |
| --- | --- | --- |
| `CrossFitting(n_folds=5, fold_evaluation=True)` | `n_folds=10` | both registered studies (`learned-rule-cvtmle`, `-boundary`) fit ten folds of 200 rows at n = 2,000, so ten folds put the page on the studied configuration. T24 prints at either count; runtime is under a second |
| "`refute` and every sensitivity analysis read `unavailable` on the learned-rule fit (`estimands.md:238-240`)" | the page runs `placebo`, `subset` and `random_common_cause` on both fits | the cited sentence was stale. X82 (for example `dff51417`) made `subset`, `random_common_cause` and `simulated_confounding` hold each row's realized rule; `validation-methods.md:3152-3158` and `point-treatment-tmle.md` "Learned rules" say so, and the code runs them. The page PR rewrites `docs/user-guide/estimands.md` to match. The omitted-variable bound, E-value and tilt still read `unavailable`, so "What if a confounder is missing?" runs on the lottery only, and the conclusion says the rule has no bound |
| lottery compared with offer-to-none (and implicitly offer-to-all) | the lottery fit holds `offer to none` and the lottery only | the first draft also fitted `Static(1)`. Its contrast against none read -2.0 per 100 (95% CI -6.3 to +2.2) against a true +2.4, an interval that missed on this seed; the 400-draw probe of that draft gave coverage 0.9225 (SE over SD 0.9518). Offering to everyone is not the page's question and its true value is already printed in the data step, so the fit was dropped for focus and word budget. Recorded here so the reviewer can judge it: the seed was not changed |
| sensitivity: `omitted_confounding()` on the contrast and `simulated_confounding()` (example-notebooks.md table, regime row) | `robustness_value()` and a `benchmark()` bound on `lives_alone`; no `simulated_confounding()` | on this fit the flip surface is not monotone in strength (probe: treatment 0.1 moves -1.65 SE, outcome 0.1 moves -1.52 SE, both at 0.1 move +0.63 SE), and its cells move the estimate by misclassifying the offer or the outcome, not by confounding. It would cost about 120 words to read honestly and teach the newcomer nothing the bound does not. The benchmark cannot leave out `need`, which the lottery reads (CapabilityError names this). `simulated_confounding()` also runs on the learned-rule fit, holding each row's rule; the page skips it there for the same reasons, and because it is a stress test rather than a bound, the page's "no such bound for the learned rule" stays true |
| naive value "as the plain average of full-sample predictions under the rule learned on the full sample" | the same, with the page's logistic model and with a random forest (`min_samples_leaf=5`, the gated study's `fold_locality` learner class) | with the correctly specified logistic model the optimism is small (probe mean +0.0036), so the forest shows the failure (probe mean +0.0871, positive in all 400 draws). Neither is passed to `Rule(rule_kind="known")` |

Main-path budget: `--budget 2600`, because the page carries two analyses (the learned rule and the
lottery), as `interventions` does. Measured 2,251 words.

## Review probe

`reviews/notebook-review/probes/treatment-rules/probe.py` and `probe.log` in cleverly-tmle: 400 draws
(seeds 30000 to 30399) at n = 2,000 with the page's settings.

```text
learned rule: mean error 0.0010, SD 0.0136, mean SE 0.0135, SE over SD 0.9918, coverage 0.9475
best rule minus true value of the fold rules: mean 0.0013, largest 0.0087
in-sample score minus true value, logistic: mean 0.0036, SD 0.0127, share above zero 0.6100
in-sample score minus true value, forest: mean 0.0871, SD 0.0121, share above zero 1.0000
lottery minus none: mean error 0.0005, SD 0.0080, mean SE 0.0077, SE over SD 0.9585, coverage 0.9375
```

The learned-rule truth is `learned_rule_truth`, which refits each fold's outcome learner through the
package's own `fit_on_rows`, checks the refit rule equals the fit's rule on every validation row, and
integrates each rule's exact value (the study harness's construction).
