# X334 plan rev 16: check of the independent challenge

2026-12-29, of the [report](independent-challenge-rev-16.md) at `57aa9fd7`. It claims 4 blockers, 2 majors and 2 minors. **Checked: 2 blockers, 4 majors, 2 minors. Plan rev 17 answers all of them.** One question stays with Eric: whether to accept the limit whose test failed.

How: `trial.py` and `binary.py` were rerun and give the committed output in every digit. `repeatcurve.py` on the first 12 of its 40 data sets raises in 2 of 24 contrasts, with the same first case. `point95.py` on 250 of its 1,250 fits gives a mean factor of 1.41 (report: 1.41). The other claims were read in the code at `d68f6ab2`.

| finding | verdict | severity here | rev 17 |
| --- | --- | --- | --- |
| Blocker 1: the limit failed its own rule | true, and stated in rev 16. The report adds what rev 16 left out: the first rule had a fallback, F = 1, that was not taken; clause (b) does not free the count from selection; the shares are screened and are no chances for a user | **blocker until Eric answers.** It is a decision and not a defect to repair | the fallback, the limits of the search and the reviewer's own recommendation are in section 2a.3 |
| Blocker 2: a node that both plans treat alike changes the inference, and unflagged fits miss on one side | both true. The laws are two stochastic policies, a kind that always reads `experimental`. At the two binary laws tried, 480 package fits gave no `supported` interval: 65% show none, and all others are `experimental` ([script](evidence/flag_challenge_labels.py)). So no claim of the library is shown false | **major**: rev 16 gave .88 as the lowest coverage and explained the failures by few rows alone. Both were wrong | the new lows, the second kind of failure, the shift and the one-sided misses are stated for the docs. The node count stays, as a stated choice, without the identity nodes of held designs |
| Blocker 3: repeated splits can raise | true | **blocker**, a crash in a shipped route | the median combines the splits without the flag and is flagged by the median factor, with its own reason |
| Blocker 4: the gates can pass while the shown interval fails | true for the length of flagged intervals, for `supported` against unflagged fits, and for the bands | **major**: no wrong pass is shown, but the rows could not see these faults | new rows for the length, for `supported` fits and bands, and for the exact parts. The reported SE over the SD is printed as outside its band |
| Major 1: a replay can keep the reason of a flag that is gone | true by the code (`_with_support_of` takes the fitted support). The 5 cases of 59 were not rerun | major | the support without the flag is kept, and each rebuild forms the flag anew |
| Major 2: the study contradicts itself and overstates its chance to pass | true: `half_hidden` and `two_stochastic` asked one interval to pass and to fail. The chance at the primary scenario is .989 at best | major | a matrix of cells and rows, 2,000 fits as the least count, no conditional gate at the primary scenarios, and no joint chance claimed |
| Minor 1: a loaded result does not take the new rule | true | minor | the route table |
| Minor 2: the tolerance of T14, and that of the search | true. The search's absolute tolerance of 1e-8 cannot matter there, because its node weights are over .001 | minor | T14 uses values on both sides of the tolerance |
| With one node, a `supported` interval can be long | true, 1.41 on average at one sparse law | none: rev 15 states the cost, and the coverage is .994 | the docs name it beside the flag |

## The reviewer's recommendation

The report would keep the added part and mark every contrast with several nodes `experimental` until a new rule passes a new test. The plan keeps F = 1.3 as its recommendation, for the reasons in section 2a.3. Both are options for Eric. No finding of the report favours another F, a smooth transition or form B: it measured the last two, and neither repairs the selection.
