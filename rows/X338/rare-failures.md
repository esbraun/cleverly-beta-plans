# X338: failed draws of the stream Rare

Shards 2 and 6 of the declared run stopped in their first four minutes, at Rare draws 501 and 2516. Both report `DataError`: the information matrix of the outcome regression of `always` at visit 2 is singular.

**The cause is the law, not the code.** Rare is O with the first treatment at a logit of -2.2. In 4,000 rows about 80 to 120 people follow `always`, and only 12 to 30 of them have the outcome 0. In some draws a line in the visit's covariates W and L2 separates the two outcomes. Then no finite maximum likelihood fit exists, and the library refuses with the reason.

**Check, on 1,200 fresh draws of phase 3.** 6 fail (.5%), all with this message. A linear program that reads only the data finds the separated draws among the 1,200. It names the same 6 (24, 139, 387, 536, 639, 908) and no other. In 4,000 declared draws about 20 are expected.

**What it changes.**

- Rare has no gate and had no pilot, so this was not seen before. The stop at the first failure was meant for draws that a gate counts.
- The run script now records such a draw and goes on, up to 15 a shard. A shard expects 2.5. Any other failure still stops it: another stream, another message, or a failed comparison.
- No draw is repeated or replaced. The library, the study's code, its commit (cleverly-tmle ba043e62), laws, sizes, seeds and gates stay. The change was made before any result of the run was read.
- The study's own reading handles it: with one planted failure in Rare, the property step finishes, counts 1 failed draw of Rare, and leaves the other cells as they are.
- The study page must give the count and say that Rare's coverage is read on the draws that could be fitted.
