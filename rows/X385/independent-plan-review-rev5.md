# X385: independent review of plan rev 5

**Verdict: the rule is ready to build. Both findings of the [review of rev 4](independent-plan-review-rev4.md) and its four minors are closed.** Two majors remain, both in section 5 (studies). Finding 1 is new: nine floors of
one-visit fits need the same treatment as the 281. Finding 2 is partly my own doing: the replay as written costs more than the floor runs, and most of it cannot decide anything. Tested text for both is below. The hold is narrowed to those
two edits. The build waits for X345 and X353 anyway.

Read: the amendments of rev 5 at plans `dbe30d9f` and `0519072e`, library `3447345d`. Scripts and outputs: [evidence-review/rev5](evidence-review/rev5/).

## Closed

| finding of rev 4 | how checked |
| --- | --- |
| 1, blocker: groups lost under centred or scaled codes | section 2.2 takes the floating-point partition as tested. `challenge.py` was run in its default, `review` and `frozen` modes: every assertion holds, and the 1,680 rows of `checks.csv` come out the same. No varying group was withheld |
| 2, major: the floors and X353 | 281 entries frozen at `3447345d`, a complete route replaces a screen raise of X353, inheritance comes last and keeps the static raises, and a check at the handoff |
| minors | the fourth question is back, "no validated rule" is said as such, the limit for small groups is in the docs plan, and the seven labels are named |
| draws of the old floor studies | equal, and X337 explains the changed fits ([replay check](probes/rev5/results.md#replay-check)). No old look or sum enters a new floor |

`ledger.py` passes too (585 CPU-hours at 8,000 draws). `replay_check.py` was not run again. My own comparison of the draws gave the same answer.

## 1. Major: nine floors of one-visit fits are missing

Scope item 3 withholds the mean of a rule in `TMLE` when its followers in one arm share one outcome. `few-cluster-point-estimands` counts a withheld interval as a miss, and its floors ship in `POINT_ESTIMAND_FLOORS` (`_inference_status.py:659`).
Section 5 treats only the longitudinal tables. An earlier screen passed over this study because its arms were taken to hold hundreds of rows. At 8 clusters a draw has about 80.

Share of the study's own property draws in which a rule is newly flagged while the whole arm varies, largest over five rules and seven laws, 300 draws each ([script](evidence-review/rev5/pointfloors.py)):

| clusters | 8 | 9 | 10 | 15 | 20 | 30 | 39 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| share | .083 | .070 | .053 | .010 | .007 | .003 | 0 |

The contrast of a rule has floor 8 (fold-evaluated), 9 (stacked) and 15 (in sample). [Fits of the flagged draws](evidence-review/rev5/pointfits.py) (first 400 property draws) show that most of these intervals cover today, so each is a lost hit. Taking that loss
from the committed coverage gives, against the gate "99% lower end at least .90" ([numbers](evidence-review/rev5/gate.out)):

| fit, clusters | law | rule against "treat" | lower end today | with the rule |
| --- | --- | --- | --- | --- |
| fold-evaluated, 8 | `equal10_share` | w1 > .84 | .921 | **.853** |
| fold-evaluated, 8 | `equal10_crd` | w1 > .84 | .926 | **.874** |
| fold-evaluated, 8 | `equal10_share` | w1 > -.84 | .926 | **.876** |
| stacked, 9 | `equal10_share` | w1 > .84 | .935 | **.896** |
| stacked, 9 | `equal10_share` | w1 > -.84 | .919 | **.896** |

The stacked cells are close to the line and the loss has a standard error near .01. The fold-evaluated ones are not close. Leaving the floors as they are would keep a measured label that the shipped method no longer earns.

**Fix, the plan's own rule (b).** Set these entries of `POINT_ESTIMAND_FLOORS` to 40 in the same change, with the reason "precautionary": `regime_mean` and `regime_contrast` in `tmle_in_sample`, `tmle_stacked` and `tmle_fold_evaluated` (six), and
`learned_rule_contrast_static` (30) and `learned_rule_mean` (39) in `tmle_fold_evaluated` and `learned_rule_contrast_static` (39) in `tmle_stacked` (three). Other learned-rule entries are at 40 already. `known_regime_mean` was measured on a static plan
only and does not move. Add the study to section 5's list and the entries to the record and docs. Only a label changes. Only a complete new run may lower an entry. The option that measures the six regime entries cost 62 CPU-hours for its property phase. It
is not in the queue, and I do not recommend it now.

## 2. Major: the replay is far too wide, and it has no price

Steps 2 and 3 fit **every** draw of every gate that a flagged result can reach. Taken literally that includes the three few-cluster floor studies. Their recorded property phases alone took 2,054, 786 and 1,228 CPU-hours, **4,068** together, before any other study.
Their reachable entries go to 40 whatever the replay says. My message on the draws asked for this pairing without excluding them. That was my mistake.

What is true of the code and makes most of the rest unnecessary:

- `reported_inference` returns the same numbers under any status for a longitudinal estimate, so a row read through it cannot move.
- Under `constant_arm_cell_plugin` the plug-in limits are **empty** ([check](evidence-review/rev5/empty_limits.py)), so a row of a one-visit fit does move, also through `reported_inference`.
- The rule changes no estimate and no kept limit. Its only effect on a gate that reads availability is a hit that becomes a miss, or a draw left out.

**Fix: replace steps 2 and 3 by the following.**

1. *Leave out* the three floor studies. Default 40 decides their entries. Entries not reachable by the rule are unaffected.
2. *Class A, fixed values.* Every gate input is a longitudinal estimate read through `reported_inference` or a reader that will be switched to it, with no use of status, availability, bands, or design inference. No gate can move. Fit only the flagged draws found, twice, rule off and
   on, and require equal rows.
3. *Class B, all others*, including every one-visit rule mean, band, replicate or jackknife design, and any input whose class is uncertain. For a known rule, evaluate the data mask on **all** registered draws, without fits. No flag means no effect. Where the flag needs a fit (learned rules,
   tuned policies, tilts, working-model loadings), fit the first 400 registered draws of the cell.
> Current instruction for this historical proposal. The [sampled-gate rule](evidence-review/sampled-gates/README.md) supersedes the sampled reading and price below. It adds automatic screen extensions under the same cap.

4. *Worst case first.* For a class B gate compute, on its committed rows, the verdict when every flagged draw is a miss, and again when every flagged draw is left out. With a sampled mask use the one-sided 99% upper limit of the share (1.15% at 0 of 400). If the verdict holds both times, the gate is closed.
   Rows of bias or standard-error gates that can lose a draw take the more adverse of the two.
5. *Only a gate that could turn* is fitted in full: all its draws on the frozen main, each side with its own stopping rule, as step 3 now says. No committed row is spliced into such a run. Price each such gate and report it before starting.

The worst-case step does not mix libraries. It asks whether the *committed* verdict survives the largest loss that the rule can cause.

**The gate list can be made now.** Readers, designs, kinds and data masks are fixed code at `3447345d`. X345 and X353 change statuses and floors, not registered laws or seeds. So the list, the classes and the counts of the known-rule masks need no merged main. After both merges, a
diff of the study modules and readers confirms the list. Only step 3's fits, the paired fits and the timings wait.

**Upper limit: 160 CPU-hours.** Of 256 study folders, 130 name a mixed plan. Without the three floor studies 127 remain, with 825 groups of property and sample size ([count](evidence-review/rev5/price.py)). At most 400 draws in every group, and in four scenarios of each primary run, is **493,000 fits**. The rate is .1 to 1.1 CPU-seconds
per draw in the five studies timed here, and .1 to .75 in the floor studies' records. At 1.1 for every fit that is 151 CPU-hours. The flagged pairs add less than 5. This is a ceiling on the screen, since most groups use a known rule or a static plan and need no fit. My name search can miss a study that takes its plans from a shared
module, so the list must be made from the declarations. Set 160 as the hard cap for this work. A full fit under step 5 is **not** included. If one is needed, its price is known then, and it needs its own decision.

The money question for the owner is therefore: 342 CPU-hours of floor runs under the cap of 384, plus at most 160 for the replay. All 43 floor combinations would be 3,336 plus the 160.

## What clears the hold

Section 5 takes the two fixes above. I will compare the text only. No further round on the rule or the floors of longitudinal fits is needed.

**Compared, 2026-12-30.** Section 5 at plans `6edc48de` has both fixes, with the nine entries and their old values right. The reviewer changed two phrases of the text for clarity and corrected 1.1% to 1.15%. This review holds nothing any more.
