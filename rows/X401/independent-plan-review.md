# X401: independent review of plan rev 1

**Verdict: implement, with the amendments below.** 0 blockers, 0 majors, 5 minors. Plan read at plans `7207b49c`, library at
`ce2f794c`. Scripts are in [review/](review/); run them with `probes/` and the library on the path.

The rule of rev 1 stays: withhold every SDR or IPSI coefficient that reads the visit. In every law tried it withholds the bad intervals.
A first version of this review (`540d357c`) called for a narrower rule that hides only where the visit matters (finding 1). That rule
passed every law with correct models, and then failed without a caution when the treatment model was wrong, so it is rejected.

## Claims checked

| claim | result |
| --- | --- |
| 105 exposed hard panels, all shown, 29 cover | confirmed (`final.py hard`) |
| 17 and 16 of 200 ordinary intervals lost, all covering | same law, more draws: 134 SDR and 134 IPSI in 1,500, of which 126 and 125 cover (.94, .93) |
| the silent share reads 0 in the hard law, so it cannot be used | the number is right, the reason is another one (finding 1) |
| direct SDR difference is withheld at such a visit | confirmed |
| theory: the node's term is 0, the missing variance is the squared multiplier times p(1 − p) | derived separately, agrees |
| LTMLE refusal stays | agree; no invariance argument exists for the pooled fit |
| code sites | the 19 opened are at the lines cited |
| no new study for rev 1 | agree |
| routes | the list is complete except for the points in findings 2 and 3 |

## Findings

### 1. Minor: the reason against an exemption, and the price, need correcting

**Why the share reads 0.** The library already has a rule for this defect: `inference/_silent_outcomes.py` withholds a
coefficient when more than a tenth of its variance may lie in rows of one outcome value. `_set_variance` takes the size
of a missed value from the other rows of the visit. When nobody in any plan has the event there are no other rows, and
it returns the block's own variance, which is 0. So the hard law is a gap in that rule, not a limit of it. For an event the size of a
missed value is known: it is 1.

**The sized rule.** At a visit whose regression is constant, take each independent unit's multiplier η in the
coefficient, summed over the flagged cells. The missing variance is min(1/4, 3/m) Ση²/n², with m = (Ση²)²/Ση⁴. Withhold when it
is more than a tenth of itself plus the reported variance. That is the shipped line, without its netting.

| law | exposed intervals shown today | sized rule withholds | it shows, and they cover |
| --- | --- | --- | --- |
| hard law of the plan, difference | 105, of which 29 cover | 105 | 0 |
| ordinary law, SDR | 134 | 0 | 134, 126 cover |
| ordinary law, IPSI with tilt 2 | 134 | 0 | 134, 125 cover |
| 600 rows, hazards .02 then .01 in both arms, difference | 387 | 386 | 1, covers |
| 1,000 rows, a tenth treated | 63 | 63 | 0 |
| 200 rows, hazard .03 | 208 | 5 | 203, 194 cover |
| a tenth of the rows holds all the risk (.5) and is rarely treated | 274 | 161, of which 46 miss | 113, 103 cover |
| 2% of the rows hold all the risk (.5) | 150 | 0 | 150, 141 cover |
| 60 clusters of 10 that share one fate, risk .05, counted in clusters | 55, of which 43 cover | 55 | 0 |
| the same counted in rows (`clus.py`) | 55 | 0 | 55, 43 cover |

The last two lines matter: the count must be in clusters. No law with correct models breaks the rule once it is. The shown intervals cover .91 to
.96 given that the visit had no event, which is a little under .95. That is what the line allows: at a share of a tenth the
missed part is at most a third of the reported standard error. These are screens, not a study.

**Why it is rejected.** The multipliers come from the fitted treatment model. When that model misses who is rarely treated, a few
followers in a risky group look like ordinary ones, the count m is too large and the share is small. `wrong.py`, SDR, a treatment model that ignores W,
only panels whose visit had no event:

| law | treatment model | withheld | shown, and they cover | shown without a caution, and they cover | other panels of the law cover |
| --- | --- | --- | --- | --- | --- |
| 2,000 rows, 5% of a group of 30% treated, 60% elsewhere, risk .06 and .0005 | wrong | 0 | 44, 33 cover | 40, 31 cover | 82 of 100 |
| the same | right | 29 of 29 | 0 | 0 | 95 of 100 |
| 600 rows, 10% of a group of 10% treated, 50% elsewhere, all risk (.5) in the group | wrong | 0 | 149, 126 cover | 126, 115 cover | 137 of 150 |
| 600 rows, 10% of a group of 20% treated, 50% elsewhere, risk .1 and 0 | wrong | 0 | 129, 113 cover | 100, 94 cover | 90 of 100 |

Two laws with milder confounding (`conf`, `mild`) held: 45 of 46 and 49 of 50 shown intervals cover. The wrong model also lowers the coverage of the other panels, but on the first law the sized rule stops all 29 panels with the right model and none with the
wrong one, and nothing tells the user. A wrong outcome model did no such harm: in the two laws that finished, 24 of 25 and 0 of 0 uncautioned intervals shown covered. `constant_nodes` reads the outcomes alone, so rev 1's
rule does not depend on either model.

**The price of rev 1 is understated.** A working model usually spans several visits, and then one empty visit in one
plan reaches nearly every coefficient. With 600 rows, five visits, hazards .01 and .03 and terms 1, a, t, 92 of 400 panels (23%) have
such a visit. In the first 60 of them rev 1 withholds 151 of 180 coefficients, of which 145 cover (.96). (`price.py`)

**Remediation.** In §2a.3 and the first decision of §9, give this reason in place of the silent share of 0 and the counterexamples to a supplement. Give the five-visit price
beside the 17 and 16 of 200, in the plan and in the user guide. Put the table above in the row as the tried alternative, so that nobody builds it again.

### 2. Minor: a visit at which every follower has the event

§2 step 2 filters `constant_nodes` to endpoint 0. The direct difference withholds on 0 and on 1. In 226 single-cause panels
(`ones2.py`) and 123 panels with a competing cause (`comp.py`) the older rule already withheld every such coefficient, so no bad interval was found. But nothing
in the plan says so, and the filter makes one visit read differently by route. Drop `zero_only` and use both endpoints, with the matching sentence
("every follower had the event"). It also removes a new argument.

### 3. Minor: X417 changes the helper this plan reuses

X417 raises the cutoff in `_row_support` from 1e-9 to 1e-6, for products stored in single precision. The plan's example at ε = 1e-6 sits
on the new line. Build on that version, and state the limit from the code rather than as a number.

### 4. Minor: T4 needs a clustered law that can fail

"120 groups of five" has independent rows within groups, so it cannot tell a count in rows from a count in clusters. Use whole-cluster events.

### 5. Minor: "followers" under IPSI

A tilt at every visit has no followers: all rows at risk train the regression. Say "people at risk" there.

## Does the X385 repair touch this plan?

No. From `ce2f794c` to the final head `3433b5da` nothing changes in `longitudinal/estimator.py`, `sequential.py`, `_model_scope.py`
or `_silent_outcomes.py`. `inference/influence.py` changes, so the lines cited there need a second look. X417 does touch it (finding 3).
