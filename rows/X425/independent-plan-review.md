# X425: reading of the stopped plan

2027-01-01, tilt code of the library at d42d2eef, X399 rev 4 as the rule to shorten.

**Verdict: close the row. The probes reproduce, and no shorter rule keeps the coverage.** On the plan's 150 tree fits I get its numbers exactly: PAR 137 to 133 and PAF 144 to 142.

I tried two more rules ([rules.py](independent-plan-review/rules.py)):

- **empty**: drop the slope only on groups without any responder.
- **arm**: cap the slope at what the whole arm can still hide, its share of missing outcomes at a change of 1 plus its responders at the bound q. This cap does not depend on where a group ends, so it was the best candidate for groups with both outcomes.

PAR covered and median width, each rule on the same fits at tilt 2:

| law | fits | X399 | finite change | cut cap | empty | arm |
| --- | ---: | --- | --- | --- | --- | --- |
| `multi`, tree | 450 | 409, 1.42 | 393, .30 | 393, .33 | 408, 1.42 | 403, .77 |
| `multi`, logistic | 300 | 288, .83 | 288, .32 | 288, .33 | 288, .83 | 288, .65 |
| `three` arms, tree | 50 | 48, 1.27 | 44, .27 | 47, .28 | 48, 1.25 | 48, .49 |
| `two_p2` | 100 | 97, 1.41 | 97, .31 | 97, .32 | 97, 1.41 | 97, .77 |
| `few` | 100 | 98, .20 | 98, .19 | 98, .19 | 98, .20 | 98, .20 |
| `ref_p2` | 100 | 100, .28 | 100, .25 | 100, .25 | 100, .28 | 100, .28 |

- The tree law stands at .909 under X399. Every rule that shortens noticeably takes it below .90: .873, .873 and .896. The PAF loses 11, 11 and 3 of 423 hits.
- In `multi` all losses are in groups with both outcomes, where X399's wide slope helps by accident. In `three` the finite rule also loses 4 of 24 groups whose outcomes agree.
- The logistic fits lose nothing. But the library must not choose the rule by the learner, so that is no way out.
- **empty** is safe and useless: it shortens 28 of 450.

The cost of closing: an interval after a large tilt can be up to five times as wide as it needs to be when the few responders agree. It covers, and it does not mislead. X399's docs should say that such a width means "no information", not a possible change.

Reopen only if a rule protects groups with both outcomes by itself. Then the arm cap is the first to try.
