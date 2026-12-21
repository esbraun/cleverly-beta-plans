implement

Reviewed X207 rev 2 at plans `3be09ff539882994b324f54d1e2d0ec4d961c108` against
code `fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd` and scope.md. This repeat covers
the remediation table in plan-review.md and the affected claims in
`git diff 7aa84dc11e34 3be09ff53988 -- rows/X207/plan.md`.

Blocker 0 · major 0 · minor 0 · nit 0

| Claim checked | Verdict |
| --- | --- |
| Finding 1, §§3.2 and 4, omitted keys | Resolved. Inference bootstrap.py:882–926 still has every successful mapping before choosing names. The fitted inventory can therefore recover later values and retain paired missing slots even for the first success. Padding at attachment covers wholly absent precollected targets. The finite filter at bootstrap.py:336–350 gives missing limits there. All throws still raise. The tests distinguish all these paths and check saved alignment for derivation. |
| Finding 1, collector scope | No finding. Point and both longitudinal paths can supply fitted names before collection. Longitudinal estimator.py:10085–10112 selects band members using SE keys, so preserving the first success separately is necessary and covered. BCa and bare draws retain their scope. |
| Finding 1, §5, study neutrality | No finding. Point refits reuse the resolved tuple (tmle.py:4855–4865,10536–10590). For the projection evidence, follow effect_modification.py:675–688 through the actual row slice and projection_compositions.py:332–350,678–693,739–750 for fixed terms, basis and readers. Fixed regimens and times in canonical_full_refit_bootstrap.py:290–315 and full_refit_bootstrap_properties.py:114–131,298–301 feed the full mapping or fitted-name loop (longitudinal estimator.py:10038–10070,10596–10632 and frequency.py:491–504). With those keys unchanged, padding adds no numerical input. The plan requires fixture checks and reassessment if this fails. No study run or new coverage claim. |
| Finding 2, §§1, 3 and 4, derived reasons | Resolved. Inference results.py:1726–1795 supplies aligned rows, input names, original failures and the derived estimate. The revised rule counts incomplete rows once and counts transformation losses only on complete rows. It bypasses neither the derived-kind decision nor weaker inputs when _support.py:381–404 drops a row or merges reasons. The disjoint-loss and transformation witnesses require named, distinct counts on object, report and export. Separate outcome notes preserve assumptions. |
| Affected controls and confidence level | No finding. test_ltmle_bootstrap.py:257,291–327 includes the small default and literal title. Moving the positive and kind mutation together isolates kind removal. The defaults at estimators/tmle.py:1839 and longitudinal/estimator.py:6547 and explicit margin at known_mechanism_properties.py:188 are separate checks. |
| Finding 3, §5, control | Resolved. canonical_full_refit_bootstrap.py:81–91 and full_refit_bootstrap_properties.py:246–250 put the shrunken controls on both end-of-study cells and omit them for point ATE. Aggregate failures do not establish per-target usability or conditional coverage. |
| Finding 4, §7, guidance | Resolved. The revised list includes the binary example in user-guide/inference.md:91–100 and both projection claims in user-guide/conditional-effects.md:425–430,448–451 and technical-reference/conditional-effects.md:658–673,959–976. Per-coefficient eligibility and partial failures are explicit, with separate Wald, band, F2 and X55 qualifications. |
| Consequences for scope | No finding. The repairs add no estimand, learner, theory claim, support key, plot or assessment operation. The prior nuisance review stands. No new open decision. |

## Findings

None.
