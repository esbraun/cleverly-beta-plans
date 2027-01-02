**Verdict on rev 2 (e6cda08d): the plan is clear to build after X424. Change one gate of the study before it is declared.** 0 blockers, 0 majors, 2 minors.

## The plan

- M1 is repaired as I tried it: only the PAF and only cuts without a responder get the linear sum, with cluster noise. The PAR is unchanged. Rev 2 covers 448 of 450 in `extrap` with 5 folds; my own 390 fits gave 388.
- The four minors of [the first reading](independent-plan-review.md) are in: widths in the user impact and a reported cell, X424's helpers, 300 draws of `mixed`, and `poor_overlap` in the docs sentence.
- I did not rerun the plan's probes. I ran `mixed` with my own code on new draws (below).

## The study: how to judge `mixed`

The plan asks whether to report this cell instead of gating it. **Gate the part the rule acts on, and report the whole.**

1,360 new fits with [my code](independent-plan-review/mixed.py), on X413's caution code:

| responders in the small group | fits | PAF main | PAF plan | PAR main | PAR plan |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 843 | 148 | 843 | 38 | 843 |
| all the same outcome | 168 | 0 | 168 | 0 | 168 |
| both outcomes | 349 | 259 | 259 | 263 | 263 |
| all | 1,360 | 407 | 1,270 (.934) | 301 | 1,274 (.937) |

With the plan's 300 draws the PAF covers 1,549 of 1,660 (.933, 95% interval .920 to .945). The gate at 3,724 of 4,000 would pass with a probability of about .7: close to a coin toss, whatever the quality of the build.

Every miss is a fit with both outcomes in the group. The plan excludes those by design and says so in the docs, so the cell would test a limit we already state. All 349 such fits carry `poor_overlap`, so no miss is silent.

Declare, before any registered draw:

1. **Gate** cell 4, both targets, on the fits with no responder or with agreeing responders (`study.py` columns 9 and 10: no cluster, or at most one outcome). The bar stays: the 99% exact lower bound reaches .92 for the realised number of fits, about 2,774 hits of 2,974. Its control, cell 10, must fail the same test on the same subset.
2. **Report** the coverage of all 4,000 with its exact interval, and of the fits with both outcomes, beside the sentence on the remaining gap. Expect about .93 and .74. Name both in the evidence page, not only in the study.
3. Write the reason and these numbers in the declaration. This is a choice made after a screen, so a reader must see it. The line itself does not move, and the other cells keep theirs.

## Minors

1. `merge` in `study.py` tests `(n>=K)==(j<7)` over cells 0 to 12. Take cells 4 and 10 out and test them as above. Update `design`, §5, §4 ("Keep the gate") and the runner brief.
2. The plan gives the widths for poor overlap (median 1.26 and 1.43, 95% quantile 2.13 and 3.06). Put those numbers in the release note too, not only "some limits grow severalfold".

The study design is clear once points 1 to 3 are in. I will check them with the build; no further reading of the plan is needed.
