# Two answers for the build of X385

By the independent reviewer, 2026-12-31. Read: `dad3c02d` and the two commits after it, up to `1efaeaa7`, on branch `codex/x385-build-report`. Library: cleverly-tmle `edd7cb45`.

## 1. The amended floor steps: cleared

The new text of sections 5 and 8 closes all four points of the [check against main](../after-x353/README.md). The floor tables may change. No second reading is needed. Four leftovers go in with the same commit:

- Step 4 ends with "measured, inherited and precautionary floors". Say "unmeasured" for the last, and that it is kept in the unmeasured lists and not as a raise.
- The test line T9f and the line on `roadmap.md` and the release note still say "precautionary". Use the reason "floor not verified for this version".
- `floor-count.md` still speaks of "measured static raises under X353". There are none.
- Where step 3 leaves an entry at 40 because a follow share lies outside the shipped limit, that 40 is unmeasured too and carries the mark.

## 2. A band that lacks a declared member: a miss, with four conditions

**The rule is right.** The gate asks whether the band covers the whole declared family. A band without two of its ten members makes no statement about them, so it does not do that. The library's studies already count a band that is refused, or skipped over a constant arm, as a miss and not as a lost draw (`tests/studies/evidence/simultaneous.py`, module text and `joint_coverage_rows`). The [gate list](../../replay-gates.md) counted these draws that way before the first fit: 2,264 hits go to 2,262 in `survival_crossfit`. So the rule is not fitted to what draw 1082 shows.

**The reason given for it is not right.** "It can only cost, never save, a gate" fails in two ways.

- The gate of a band has two sides: the 99% interval of the coverage must lie in [.92, .98]. With 2,400 draws that means 2,242 to 2,332 hits ([output](bandgate.out)). A band that covers too often fails, and a miss can bring it back inside.
- The pointwise control passes when it covers too *little*. A miss helps it.

Hence the conditions:

1. **A gate stands only if it holds in both readings:** with every incomplete band as a miss, and with those draws left out. This is step 4 of section 5, now also for the fitted draws. A gate that passes in only one of them stops the replay and is reported.
2. **The miss is for the band's row alone.** The control keeps reading the retained plug-in intervals. In draw 1082 it is the same with the rule off and on: statistic 1.89999, a hit ([output](band1082.out)). Every control row must be equal on both sides. Any other control that would gain a miss (identity scale, normal reference) stops the replay. None of these has a flagged draw so far.
3. **Only members with the status `constant_node_plugin` may be missing.** The reader checks that the missing names are exactly those. Any other difference between the band and the family still raises. A band that is not built because too few members are left counts as a miss under the same check.
4. **What is reported beside it, without a verdict:** the number of incomplete bands, the coverage over the complete ones, and how often an incomplete band covers the members it does have. In draw 1082 it covers all eight. For the critical value in the row take the one of the whole family from the retained curves (2.5840 there, against 2.5586 for the eight).

In section 5 the example in the stop rule, "a band that misses a declared member is such a case", goes out, and this rule takes its place. No gate, threshold, seed or count changes. A study whose rows change gets its line in `recorded-before.md`.

## Before the replay starts

The driver at `1efaeaa7` knows two studies. The replay needs the others of the gate list that wait for fits, and a class for each of the four result folders new since `3447345d`. The runner brief comes after that.
