# X438: build review of codex/x438 191e7b72 on 4c56fd8f: CLEAR, 0/0/1
- Rule: right. A fixed nonzero scale maps the limits, and a negative one swaps them. The pair is now read from the signed components, so both directions share one decision and one addition.
- Checked on real fits (one and five folds, spacing 1 and 30): the stored RMTL and RMST differences, `rmtl`, `rmst` and direct contrasts at weights 1, d and -d, in both orders of the plans. All are shown, and each pair is an exact mirror. 918 near tests pass on the commit.
- A usable ordinary sibling no longer vetoes: right, since the pair still needs its own decision on the fresh calculation. Disagreeing pairs now withhold the exact spacing too: stricter, and no fit of mine holds such pairs.
- Limit 1, explicit `gradient=` only: accept. A numerical slope can't show that a function is a subtraction, and both tests that refuse it stay. The docs name the way out.
- Limit 2, which bootstrap a hand-made mapping gives: accept. The interval does not depend on it, and the bootstrap is of the right pair and sign or absent.
- Minor: inference.md, paragraph "For a non-unit scale", has one line of about 150 characters. I reflow it when I join the branch with main.
- Open before the merge: the 48-file selection on Google (runner-brief-tests.md), or the PR's CI in its place. CI is enough for me.
Next: when PR 1392 has merged, I join codex/x438 with main, open its PR and merge it on green.
