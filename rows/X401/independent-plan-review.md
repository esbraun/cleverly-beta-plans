# X401: independent review of plan rev 1

**Verdict: amend then implement.** 0 blockers, 1 major, 4 minors. Plan read at plans `7207b49c`, library at
`ce2f794c`. Scripts are in [review/](review/); run them with `probes/` and the library on the path.

Rev 1 is safe: in every law tried it withholds the bad intervals. The major is that its answer to the main question is
wrong. The loss can be limited, and its price is larger than the plan says. Which rule ships changes what users see,
so Eric chooses between the two forms in finding 1.

## Claims checked

| claim | result |
| --- | --- |
| 105 exposed hard panels, all shown, 29 cover | confirmed (`final.py hard`) |
| 17 and 16 of 200 ordinary intervals lost, all covering | same law, more draws: 134 SDR and 134 IPSI in 1,500, of which 126 and 125 cover (.94, .93) |
| the silent share reads 0 in the hard law, so it cannot be used | the number is right, the conclusion is not (finding 1) |
| direct SDR difference is withheld at such a visit | confirmed |
| theory: the node's term is 0, the missing variance is the squared multiplier times p(1 − p) | derived separately, agrees |
| LTMLE refusal stays | agree; no invariance argument exists for the pooled fit |
| code sites | the 19 opened are at the lines cited |
| no new study for rev 1 | agree. The sized rule needs the check named in finding 1 |
| routes | the list is complete except for the points in findings 2 and 3 |

## Findings

### 1. Major: the loss can be limited, and it is larger than stated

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

The last two lines matter: the count must be in clusters. No law tried breaks the rule once it is. The shown intervals cover .91 to
.96 given that the visit had no event, which is a little under .95. That is what the line allows: at a share of a tenth the
missed part is at most a third of the reported standard error. These are screens, not a study.

**The price of rev 1 is understated.** A working model usually spans several visits, and then one empty visit in one
plan reaches nearly every coefficient. With 600 rows, five visits, hazards .01 and .03 and terms 1, a, t, 92 of 400 panels (23%) have
such a visit. In the first 60 of them rev 1 withholds 151 of 180 coefficients, of which 145 cover (.96). The one-line form of the sized rule
(`patch.py`) keeps all 151 (`price.py`).

**What speaks for rev 1.** It is simpler. It agrees with the direct SDR difference and with X385, which withholds a coefficient that
reads one constant treatment level whatever its size. X385 dropped a share because it borrowed the variance from other levels. Here nothing is borrowed.

**Remediation.** Put the choice to Eric with these numbers. Correct §2a.3 ("No exemption"), §9 first decision and the cost in the report either way. If the
sized rule is chosen:
- keep `_msm_event_hits` and compute the share there, in clusters with `id=`. Do not change `_set_variance` for every fit: a hazard model over many visits also passes through it, and was not tested;
- give each derived contrast its own share, from its own multipliers, as `DecidingCombination` does now;
- keep the explanation of §2.5 for withheld rows, and show the event-free visit as a note on rows that stay;
- test the clustered law above, where a count in rows fails, and the hard law, where today's size of 0 fails;
- a small gated study of the shown intervals is needed, because the rule now licenses them. Design it before the build.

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
