# X420: two misuses of `transform_estimate` change an interval without a word

Found by the [reading of X352's merge](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/merge-reading.md) on 2026-12-31, "Parent behavior worth distinguishing", at cleverly-tmle `aa07f609`. Both are older than X352 and the same on main. The function is exported from `cleverly.inference.results`. No docs page shows it, and the library's own path (`results.py:1909-1930`, each split transformed before the median) is right. So the row is S4.

**What happens** ([script](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/merge-reading/maps.py))

1. **A median that is already pooled over repeats.** Transforming it (`results.py:1758-1768`) rescales the variance and drops `_split_added` and `_split_withheld`. In a control case the source changed from `split_hidden_variance` to `influence_curve`, and a tilt refusal was lost: an interval shows that should not.
2. **A second transform.** The docstring asks for an estimate without one (`results.py:1660-1665`), and nothing checks it. Log and then logit gave a variance 5.28 times that of logit alone.

**To settle**

1. The simplest repair: refuse both inputs with a sentence that says what to call instead.
2. Whether any public route hands a pooled median to the function. If one does, carry both markers and the skew reference instead of refusing, and raise the priority.
