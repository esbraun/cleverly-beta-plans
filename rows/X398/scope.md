# X398 scope: registered studies whose results X337 moved without a record

X337 (cleverly-tmle `15be3f69`, PR 1359) made targeting take its outcome limit from the outcome. It gave a row in `tests/canonical/recorded-before.md`
to each registered study that its screen saw move. `few-cluster-longitudinal-designs` moved and has no such row, and the shipped few-cluster floors of
the longitudinal designs rest on it.

**Severity S2.** The shipped floors are read from fits that the library no longer makes, and nothing says so. No wrong interval is known.

**In scope**

1. A paired reading of `few-cluster-longitudinal-designs` just before (`0bee25ff`) and just after (`15be3f69`) the merge, on the same draws and packages.
2. Why X337's screen missed it.
3. The same reading for every other registered study without an X337 record that the change can reach, on draws chosen to reach the changed code.
4. A record of each study that moved in cleverly-tmle, with what a rerun would cost and whether a label, floor or gate could change.

**Out of scope:** a rerun of a study, and any change to a floor, threshold, label or library code.
