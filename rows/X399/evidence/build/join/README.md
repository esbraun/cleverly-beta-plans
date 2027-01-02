# Repair comparison

Keep the original and repaired lean trees separate when reproducing the comparisons.
Run capture.py in each library root, passing a destination JSON filename outside the
checkout. Use the source and tests of that tree on the import path. Compare the files
with compare.py. The capture records calls exercised by the three test modules and their
warning categories. The tests also check saved results, orderings, no missing direction
at an empty prefix, pooled folds, finite differences and public limits.

For the direct candidate comparison, copy the old src directory to prejoin-src, then run
compare-moves.sh from the parent of both trees. The old iterator is read only for that
comparison. benchmark.sh takes the same working directory with main at 3fc04a60b.
One fresh process per fit reports wall time, CPU time, and the process high-water mark
in MiB (Linux ru_maxrss). Setup and imports precede the timers. The peak includes them.

For the complete independent smoke comparison run smokes.sh from the same directory.
The study driver is never launched. Only its smoke=True branch is called. The saved
prejoin-mutations.py describes the original mutation sites. The current mutations.py
in the parent uses the repaired array expressions. For the historical comparison
keep base at 12affa5ef. The library worktree now starts at b41286958.
