# A withheld interval is an observed status

Declare a rule for every coverage gate before the run, including gates where withholding is forbidden. No default. A row without explicit status, a shown hit outside numeric {0,1} (including missing or infinite), or contradictory status/limits is corrupt. Refuse it. A withheld row has no shown hit. Accept an absent value or the declared storage sentinel zero only for this status. Never cast truthiness or manufacture a hit. A failed fit is neither status. Reconcile its record separately.

Let N be successful requested fits, W deliberately withheld, S=N−W shown and H genuine hits. Before losses, delivered coverage is H/N. Among shown intervals it is H/S. A missing counterfactual interval might have hit or missed, giving the identification region [H/N,(H+W)/N] for hypothetical coverage of all fits. The shown fraction lies between those endpoints since H≤S. With selective withholding, it need not equal the hypothetical fraction.

| Predeclared rule | Passing condition |
|---|---|
| forbidden | W must be zero, then use the original gate |
| delivered_floor | Require the lower end at (H,N) ≥ floor. W contributes no successes. |
| shown_upper | Require S>0 and the upper end at (H,S) ≤ ceiling. Keeps withholding from directly supplying misses. This claims only an upper bound among shown intervals. |
| split | Both preceding legs with their own denominators and confidence calculations |
| worst_upper or worst_band | Require S>0 and upper at (H+W,N) ≤ ceiling, plus delivered lower for band. Use for an unconditional control robust to selective withholding. The upper count is a sensitivity bound only. |
| shown_only | A conditional gate such as X353. Require S>0, apply both requested legs to shown, separately enforce the declared availability criterion. Never claim delivered coverage. |
| report | Publish N,S,W,H and both rates, undefined shown rate when S=0. No pass. |

Use the study's exact confidence function at each count or the raw fraction for a raw gate, preserving strict inequalities. No rounding before comparison. For monotone binomial bounds the endpoints suffice. With S=0 fail coverage gates, with N=0 stop. Re-evaluate each leg inside every failure completion required by the existing accounting rule, including all hits and all misses, keeping W separate. For a nonmonotone contrast retain the study's joint rule and tests.

X405 independent-plan-review.md:14–51 uses delivered lower and shown upper, exactly asymmetric_wald_properties.py:591–594, with failure sensitivity as in evidence/property_failures.py:1061. Agree for that claim. At 915 hits, 10 withheld and 1,000 requested, .915 passes a raw <.92 control but 915/990 and .925 both fail. At 909 hits instead, 909/990 passes while .919 also passes. At 910 hits, 910/990 passes but .920 fails. That last distinction is why the unconditional upper rule exists. The review's .92 pass frequency in 200 trials for one wrong control is its result, not a simulation here.

Refuse “Missing withheld rule for {gate}.”, “Invalid coverage at {id}: {field}.” and “Row mismatch: missing {ids}, repeated {ids}, foreign {ids}.” Name every bad identity in the structural comparison before checking values. Report on the raw saved values before any drop, join, group or dictionary conversion.
