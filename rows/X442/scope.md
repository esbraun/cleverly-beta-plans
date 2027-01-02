# X442: DR-TMLE refuses, or fails late on, an arm without weight that the request does not need

Found on 2027-01-02 by the last reading of cleverly-tmle PR 1413, at `f001187c`. [X437](../X437/scope.md) made one shared refusal for an arm that only rows of weight 0 hold. Around it, DR-TMLE still does too much. No wrong number is shown.

1. **An unused arm is refused** (`drtmle.py:2143-2159`). After the shared check an older loop runs over all arms. Seen with `ey0`, arm B without weight, declared chances and flexible reductions, also in a loaded retarget.
2. **An unused arm is trained** (`reduced.py:706, 751, 815-847`, `tmle.py:11692-11704`). Guarded DR-TMLE fits reductions for every arm. B against A with C weightless ends in a `ValueError` after 13 fits, where `TMLE` and `CTMLE` succeed.
3. **A needed arm is found missing too late** (`_strata.py:335-345`, `drtmle.py:1333-1339`). Without weight in one stratum's training part of a fold, it ends in a `ValueError` after 156 fits. The shared refusal should come first.
4. **A narrowed request** (`drtmle.py:1333, 2116, 2140`) reads `self.estimands` and not `config.estimands`. Only an internal bootstrap request can do this.
5. **A test without teeth** (`test_drtmle_flexible.py:548-556`) passes with the helper removed and with every arm required. It needs an unused arm that succeeds.

**Severity.** S3.

**The work.** One source for the arms that a request needs, read by the check, the reductions and the folds. Remove the older loop. Fits without weights of 0 stay bit for bit.
