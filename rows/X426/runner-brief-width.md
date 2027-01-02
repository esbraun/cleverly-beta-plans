# X426 width probe

Place: Google. Use the reviewed build, locked environment and one numerical
thread. Run `python width.py S` from evidence/build-2 with both library roots
on PYTHONPATH. Assign S from 1 to 3, one shard per process. Save stdout
by shard. Verify 150 unique indices from 0 to 149 before combining.
These are the original probe keys, separate from all registered keys.

Report the count of increases above 1e-12, the mean increase and maximum
increase in ATE standard error. The plan found zero increases. Investigate
any difference before relying on that observation. Check the projected ratio
against the existing 1.07 limit. A threatened verdict requires a rerun review.
This check cannot establish coverage or replace the registered study.

Use the same repaired revision as the 16-group MAR run. Keep this probe
separate from cells 14 and 15 and from the review's four width examples.
Check that an empty prefix adds noise for means and differences in production.
Use the unmodified missing_2k law and keys. Project from .984228 by multiplying
by the ratio of mean new to mean prior standard errors. Report both means.
If the projection approaches or exceeds 1.07, hold the standing verdict for
review. No claim about small12 follows from this probe.
