#!/bin/bash
# B cells (plan rev 2.1): one untimed pair each, digests compared.
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
for c in default2 default5 wide logratio tensor bspline fixed learner weights clusters missing size0 schedule interactions clip folds3 folds10 widetensor rule ep_cate; do
  $D $c 10000 1 bitwise --arms base,cand --seed 531 --budget 300
done
$D default2 100000 1 bitwise --arms base,cand --seed 531
$D rule 100000 1 bitwise --arms base,cand --seed 531 --budget 300
echo BITWISEDONE
