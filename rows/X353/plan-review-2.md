# X353 plan review 2

A fresh reviewer read the change from rev 1 (`d2a7f459`) to rev 2 (`4bb15dd1`) of the plan, on cleverly-tmle `e5b8b2c1`. This file keeps the findings and numbers of the report, shortened.

**Verdict: amend then implement.** Counting followers, the reach, and the cells for empty paths are sound. The order of the cuts is not: with cuts by share the restated claim is false.

**Counts:** 1 blocker, 4 majors, 6 minors, 2 nits.

## Verified

| claim | result |
| --- | --- |
| table of 2.2 | same numbers in a rerun |
| never narrower | true: algebra, and 7 stored pilots at 3 horizons |
| largest error of an empty path | true: the mass at the first empty node bounds all later nodes together |
| `constant_nodes` unchanged | no inconsistency (`sequential.py:5145`, `estimator.py:6663`, `:11957`) |
| the state is at hand; readers of the cells | true (`hazard.py:4822`, `:4842`, `:5229`); all uses in `src` and `tests` keep working |
| X355 | consistent |
| pilots and pass probabilities | recomputed: lowest floor `rare_mid` .991, all floors and controls together .987 |
| lost fits | the chance of more than 24 of 2,400 is .007 at the worst cell's own rate |

## Findings

1. **Blocker: the claim is false when the hidden risk sits with the smaller share.** The cuts run from the largest share down. If many followers have the large share and no risk, and few have the small share and all of it, every cut that reaches the few also counts the many. One visit, share .5 / .2, treated .3 / .003, hazard 0 / .3: the miss rate is .405 against .025. In the package (q .6 / .15, p .3 / .004, h 0 / .4, 2,000 rows, horizon 1) the 64 flagged `supported` estimates of 300 fits cover .000, today and with rev 2. "No event" limits the sum of p g d and the error is the sum of p q d, so the part with the largest q/g can hide the most. *Remediation:* order the cuts by the clever weight that the regimen would give each row. On the random laws this leaves 3 of the policy laws over .03 in place of 21, and in the package the flagged estimates cover 1.000. Restate the claim, add the law to 2a.3 and T1, tell X334, and say what a continuous dose does.
2. **Major: "there is nothing to order by" is wrong for static plans.** The fitted chance of treatment orders them. Cuts by weight leave 0 of 1,256 static laws over .03, one limit leaves 96 that read `supported`. *Remediation:* use the order for every regimen, and measure `boundary-node-ltmle` again.
3. **Major: the key set for empty paths counts rows, while the rule counts followers.** If only units of weight 0 hold a path and one of them has an event, nothing is flagged. q .2 / 0, p .005 / .1, h .4 / .1: coverage .077 at horizon 2 (26 samples) and .473 at horizon 3 (93), all `supported`. *Remediation:* define the set by followers, and add the law to T9.
4. **Major: the classification of the few-cluster studies is wrong.** 16 of the 30 designs of `few-cluster-longitudinal-designs` are event curves fitted by `LTMLE`, and up to 20 of 20 replayed samples hold flagged cells with 1 to 6 clusters. Other studies are not listed. *Remediation:* classify them.
5. **Major: the study cannot see finding 1.** `unequal` gives the hidden risk to the larger share. *Remediation:* a gated cell with the shares swapped, with today's form and cuts by share as controls.
6. Minor: horizon 1 of the gated cells is weaker (`rare_high` .878 on 98 flagged samples) and is not named.
7. Minor: the claim is for the plain scale and the shipped interval is on the logit scale. Cells held at 1 miss 12 times there against 7.
8. Minor: smoothly varying weights cost length: 1.07 to 1.18 times in the median, 1.34 to 1.68 at the 95% point. The plan does not say so.
9. Minor: empty levels on held designs were never run.
10. Minor: two vectors a cell double the stored size on long grids.
11. Minor: the table compares all misses for policies with `supported` misses for static plans.
12. Nit: the docstring of `boundary_node_parameters` and the warning say "read as a constant 0 or 1".
13. Nit: the prototype spreads an empty cell over rows of weight 0 too. T5 should pin it.

Of the 14 findings of the [first review](plan-review.md), 1, 2 and 9 were not closed, 3 only partly, and the others were.

Not checked: `boundary-node-ltmle` and the iterated mean with cuts by weight, a continuous dose, and cross-fitted fits with an empty path.

## What rev 3 of the plan does with each finding

| finding | rev 3 |
| --- | --- |
| 1 blocker | fixed: cuts by the weight at the plan, the reason for it and a narrower claim (2.2), both directions in 2a.3 and T1. X334 had met the fault too and orders by weight since its rev 6. A continuous dose has one cut, stated as a limit |
| 2 major | fixed: static plans, rules and the iterated mean take the same order. `boundary-node-ltmle` measured again: the primary's SE ratio is .980, and the declared red legs move to 1.75 and 1.51 |
| 3 major | fixed: the key set counts followers. On such a law coverage goes from .22 to .94 and from .52 to .78. T9 has the case |
| 4 major | fixed: `few-cluster-longitudinal-designs` classified with measured widths, the point-treatment and cross-fitted studies replayed, the rest named with the rule for each |
| 5 major | fixed: cell `swapped`, piloted, with both controls |
| 6, 7 minor | stated in section 5 and limit (f) |
| 8 minor | in "Changes for a user", and the weight is rounded before cutting |
| 9 minor | run: a held three-level treatment (results, section 5) |
| 10 minor | constants stored as scalars, vectors shared between horizons |
| 11 minor | the table shows both counts for both kinds |
| 12, 13 nits | in the code table and T5 |
