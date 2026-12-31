# X338: failed fits in the declared run

Amendment to section 5 of the [plan](plan.md), written on 2026-12-31. The declared run had begun. No result of it had been read: this row had seen only the printed lines of the failed draws 501, 2516 and 2517 of Rare.

## The rule

| Streams | Failures that are expected | What a failed draw does |
| --- | --- | --- |
| The 20 streams with a gate, 412,000 pairs | None | It stops the shard. The draw is not repeated, replaced or left out. The stream lacks a declared draw, so all its gated cells are red. This is the rule from before the run (`FAILURE_BOUND = 0`) |
| Rare, no gate, 4,000 pairs | The 21 draws below | It is recorded, and the shard goes on |
| Rare, any other draw or message | None | It stops the shard and comes to this row |
| The 400 primary fits | None | It stops the shard and comes to this row |

A failed comparison of the study's second calculation stays a defect stop in every stream.

**The 21 draws of Rare**: 150, 352, 501, 858, 1195, 1323, 1667, 1690, 1764, 1864, 1901, 2516, 2517, 2639, 2805, 3024, 3112, 3382, 3387, 3485, 3498.

**How they count.** Rare has no gate, so they turn no verdict. They don't drop out of sight either. The study page tells the order of events below, says that the missing draws depend on the data, and labels each summary that reads only fitted draws. It gives the number of failed draws, the coverage on the draws that were fitted, and the two bounds on all 4,000: each failed draw as a miss, and each as a hit. If one of the 21 is fitted after all, or another draw fails, the page says so.

## Why these draws can't be fitted

Rare is O with the first treatment at a logit of -2.2. In 4,000 rows about 75 to 125 people follow `always`, and 10 to 30 of them have the outcome 0. In some draws a plane in the covariates W and L2 separates the two outcomes. In 501, 2516 and 2517 L2 alone does: every follower at its lower level has the outcome 1. Then no finite maximum likelihood fit exists, and the library refuses. It uses two messages, a singular information matrix or no convergence in 100 steps. Both name separation as the usual cause. Which of the two appears depends on rounding.

[rare_separated.py](rare_separated.py) finds these draws by a linear program on the data. It fits no model and reads no result. The list above is its output for the declared draws.

| Check | Result |
| --- | --- |
| 1,200 fresh draws of phase 3, fitted | 6 fail: 24, 139, 387, 536, 639, 908 |
| The linear program on the same draws | The same 6, and no other |
| The three failures of the declared run that are known | All three are in the list |

## Order of events

1. The run began under the rule that a shard stops at its first failed draw.
2. Shards 2 and 6 stopped at draws 501 and 2516.
3. A first form of this amendment allowed up to 15 singular fits of Rare a shard. Shards could go on under it.
4. Shard 6 stopped at 2517, with the second message. A rule on the message was too narrow and a rule on a count too loose.
5. The list replaced it. It was made during the run, after these three failures had been seen, and before any estimate or interval was read.
6. An [independent reading](rare-reading.md) found the same 21 draws, saw all 21 fail and seven neighbours fit, and cleared the rule. On its advice the script now compares the full message.

Before the shards are merged, the final script reads every recorded failure of every shard, because the first form could have let another singular fit of Rare through.

## What the pilot met

The pilot had no draws of Rare, because Rare has no gate to size. That is why this was not seen. In the 20 streams with a gate, 339,999 of 340,000 pairs were fitted. The one failure (I8, 5737) was the study's own comparison, [explained and repaired](pilot-failed-draw.md). No model fit failed, so the 95% upper limit of the failure rate is about 1 in 113,000 pairs.

## What does not change

The library, the study's code and commit (cleverly-tmle ba043e62), laws, sizes, seeds, gates and quotas. The change is in [run_shard.py](run_shard.py), which decides only whether a shard goes on. A failure has the same record under both versions of the script. So a shard that ran on under an earlier version holds the same draws. With one planted failure in Rare, the study's property step finishes, counts it and leaves the other cells as they are.
