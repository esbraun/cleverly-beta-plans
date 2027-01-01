# X419 independent review check, 2027-01-01

1. Major confirmed. Serial mirror.py reproduced six majority coverages .683/.650/.650 and .720/.660/.763, with rev 1 firing in only two. fix.py caught all three targets and 20/600 in one stratum, unchanged estimates and intervals. Warn by arm.
2. Confirmed. sweep.py gave three fit warnings and 21 extra sweep warnings. probes/rev2.py gave one covering three repeats and zero extra, with equal estimates and limits in nine pairs.
3. Confirmed. TMLE()._updates_by_fold is False and calling it raised TypeError. Read the property at estimators/tmle.py:9035-9038.
4. Confirmed. mirror.py constant-share coverage and bias matched the majority cases to three decimals with neither warning. State the limit in scope and docs.
5. Confirmed. Renamed row.md. Prototype warning readers passed 259 cases plus 2 worker cases separately with multiprocessing disabled. No old count needed changing.
