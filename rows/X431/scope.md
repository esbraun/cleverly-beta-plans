# X431: give an event curve its interval back when everyone at a treatment level had the event

Opened on 2027-01-01 by the [independent plan review of X387](https://github.com/esbraun/cleverly-beta-plans/blob/6e7f2a6c6aca013f50221324ddeb9f1d0004faeb/rows/X387/independent-plan-review.md), section 4.

**What is lost.** X385 hides the interval of an event risk when everyone at risk at one treatment level had the event. In four thin laws of `thin-node-supplement` that is 7% to 24% of the samples at the gated visit ([reading](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/evidence-review/event-draws/README.md)). Hiding is right today: X353 adds variance for paths without an event and nothing for paths where everyone had it. At earlier visits such intervals cover badly.

**First try.** X387's repaired rule, SE = sqrt(V) + D/z, with X353's supplement in V and D for the levels it does not pay. On 250 fresh draws a law at visit 3 it covers 17 of 17 (`light`), 50 of 50 (`rare`) and 58 of 59 (`rare_high`), but only 14 of 18 in `rare_mid`, where the ordinary interval covers 9 of 18 ([script](events.py)).

**To settle**

1. What is missing in `rare_mid`. The likely part is the variance hidden at earlier visits by paths where everyone had the event, the mirror of X353.
2. Whether the mirror of X353 pays it, without paying twice for a row.
3. A registered study with its design review.

X385 and X387 have merged (cleverly-tmle PRs 1392 and 1423), so it can start.
