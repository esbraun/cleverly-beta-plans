# X408: independent reading of plan rev 2

2026-12-31. **Verdict: implement [rev 3](plan.md).** Read: only the amendment, rev 2 at plans `da702476`, against cleverly-tmle `65054849`.

**The eight findings on rev 1 are closed. The amendment had 0 blockers, 2 majors, 1 minor.** The reviewer wrote the three repairs into rev 3, with the numbers below. The build may start from rev 3. Whoever builds checks the new text of §2.1a, §3 and §4 first, since its author is the reviewer, and sends a disagreement back before writing code. The reserved seed was not drawn.

## The findings on rev 1

| finding | in rev 2 |
| --- | --- |
| M1 working models | closed for the identity link: 0 of 22 false totals, 22 of 22 differences kept. Open for the other links (R1) |
| M2 static hazard total | closed. The test for "supplemented" asks for the cell, its mass, its people and the loading that the interval really carries. It is stricter than the one I tried, and leaves nothing to another plan |
| M3 part A | closed. The limit now rests on the shipped decision. The second count shares no code with it |
| M4 one machine | closed |
| m1 to m4 | closed. The summed width is stated as optimistic, which is right |

**The new cost is acceptable.** For a design that varies between people, the rule reads the sum of a cell's slopes. It can withhold a covering interval of a combination over the causes, and it can let a subgroup total through. Coefficients of one cause are never touched. The plan states both limits for the docs. All such fits read `experimental`.

## Majors

**R1. The false total stays for the log and logit links.** Rev 2 keeps the rule by term there and documents the gap. `r_link.py`, the 22 full samples of M1, total rebuilt from an intercept and a slope:

| link | leaves | false total shown | covers | difference of plans kept |
| --- | --- | --- | --- | --- |
| logit | rev 2 | 22 of 22 | 0 | 22 |
| logit | with the link's derivative | 0 of 22 | | 22 |
| log | rev 2 | 22 of 22 | 0 | 22 |
| log | with the link's derivative | 0 of 22 | | 22 |

The repair is the same formula with the link's slope inside the matrix, $L_{ic}=w_ih_{ic}D_{ic}\big(\sum w h\sigma D^TD\big)^{-1}$. It matches finite differences of the projection to 1e-9 (`r_leaf.py`). It also removes the separate rule by term, so the code gets shorter. *Rev 3, §2.1a and T6.*

**R2. A correct build would almost surely miss the table limit and end the row.** Limit 3 and B2 want the availability of each table row unchanged. But §3 changes a test that main uses: main blanks the public standard error of a `sparse_arm_plugin` row as soon as another row of the table is withheld, though the contrast of the same row shows its interval. Both ways of building it move a row that the rule does not touch. `r_table.py`, development seed 408999:

| compared | iterated mean, 420 samples | hazard, 40 samples |
| --- | --- | --- |
| main against a build with the test of §3 | 4 | 2 |
| main against a build that keeps main's test | 12 | 0 |
| both sides with the test of §3 | **0** | **0** |

At 4 of 420 a run of 400 misses with probability .98, before the hazard part. This is how X350 ended: a limit missed for a reason outside the rule. *Repair:* correct main's test first, in its own commit, and use that commit as the base of all three runs. No limit changes. *Rev 3, §3 and §4.*

## Minor

**r1. Part A could still end by chance, with probability .008,** on a path where nobody is at risk at the last visit. By §2.1.3 such a path is not full, so it is no trial of the rule. Rev 3 passes over it and reports the count.

## Rehearsal of part B

Development seed 408999, prototype of rev 2 on `65054849`, B3 and B4 as rev 2 declares them: 200 iterated-mean and 50 hazard samples beyond those of the row gave no disagreement on the total, its complement, its logarithm and the sum of the seen causes. In five of them (hazard 57 and 64, iterated mean 64, 197 and 222) the table and the contrast disagree, on main as well, which is R2. With all runs, 700 iterated-mean samples on main gave no error, no refusal and no nonfinite number.

## Not checked

Rerun with rev 3's leaves: only the constant intercept and slope design, one fold. The variance replacements of §2.2 were read, not run.
