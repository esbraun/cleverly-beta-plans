# Implementation review: events in point fits

Fresh-context Opus 5.6 review, 2026-12-23, of cleverly-tmle `ddc695a96`, the docs of `c2aa44772` and the merge of main `4c15890c7`.
No blocker. Two majors, four minors, three nits. All are fixed in the commit after `444a61813`.

| finding | fix |
| --- | --- |
| major: a learned rule past the event limit was told to cross-fit, without the note that this changes its target | `DesignWidth.learned` selects its own advice, with a test of the text |
| major: `summary()` and the tilt note named rows or clusters for a fit held back by events | both say "rows, clusters or events", with a test |
| minor: six broken branches passed every test | cases for the treated arm, weighted arm counts, the pooled count of a product model, a learned rule by arm, one past its size, and the text of a studied pair |
| minor: the point docs and point rows did not say that the count can miss a concentrated variance | the reference, the guide and the limits of every in-sample row of a binary outcome say it |
| minor: "200 events allow 16 columns, however many rows" is false on few rows | "at most 16, even with many thousands of rows" |
| minor: the learned-rule pages gave only the size of the studies | they give the 12.5 events too |
| nits: "(inf per event)", two stale docstrings, a long line | fixed |

Checked and right: the counts under weights, missing outcomes, arms, clusters and doses, and every conflict resolution of the merge.
