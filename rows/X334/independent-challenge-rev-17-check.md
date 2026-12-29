# X334 plan rev 17: check of the second round

2026-12-29, of the [report](independent-challenge-rev-17.md) at `d82a5ae0`. It claims 1 blocker, 6 majors and 1 minor. **Confirmed: 1 blocker, 4 majors, 3 minors. Plan rev 18 answers all of them, and the rule and F do not change.** This was the last round. The hold stays until Eric answers on the failed test of the limit.

How: `derived.py`, `narrow.py`, `laws.py` and `mut.py` were rerun and give the committed output. The routes were read in the code at `d68f6ab2`. The arithmetic of the pass chances was repeated.

| finding | verdict | severity here | rev 18 |
| --- | --- | --- | --- |
| Blocker: a contrast of a repeated contrast raises | true: `_derived_support` (`inference/results.py`) combines the shown supports of each split, and the second median refuses them | **blocker**, a crash. It is the same fault as in the first round, at another route | the plan now fixes the cause: the flag is a record beside the ordinary support, and every route that combines supports reads the ordinary one. A table lists the routes |
| Major 1: a label is put on simulated intervals | true of one sentence, which also compared a selected set with an unselected one | minor: wording | same draws for both, no label |
| Major 2: the docs promise the added part for repeated fits | true. A flagged median covers .655 at `two_stochastic`. At one node, 200 fits of `hidden_side` cover .82 ([script](evidence/median_one_node.py)). All of these read `experimental` | **major** for the docs | the docs state the exception. A median that holds the part is a new rule with its own search, so it is a new row, [X384](../X384/scope.md) |
| Major 3: support crosses from a report to a member | true: `carry_support` copies the report's record to a split, and the two narrowed bands reuse the band's record | **major** | the same table of routes |
| Major 4: a right T can go with a wrong interval | true: `__parts` did not read the applied part or the ends | **major** | it reads both, and the matrix names it for each cell |
| Major 5: the joint chance to pass is not known | true: rev 15's .95 and .02 cannot carry the new cells | minor: a claim, no gate | both claims are gone. The builder computes the joint chance before the declaration |
| Major 6: the declarations understate which gates get easier | true. Coverage limits and the efficiency gate were not named, and three SEs of the pricing study were mixed | **major** for an honest declaration | a table of each displaced check with the pilot value, and the three intervals kept apart |
| Minor: SE against length | true | minor | wording |

**What Eric's choice still rests on.** Neither round found a fit that reads `supported` and covers too little. Neither found a limit that repairs the selection. The first round recommends `experimental` for every such contrast, and the second leaves the choice to Eric.
