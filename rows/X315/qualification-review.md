# X315 qualification search implementation review

Independent §5 review of `tests/diagnostics/x315_safety/qualify*.py`
and `tests/unit/test_x315_qualify.py` through f02d6cdce89 against the
amended declaration. Merge after fixes. Zero blockers and majors.
Verified immutable inputs, a single support-count charge, envelope
calculations, monotone hazard reduction, complete calibration products,
cost frontier and tie order, numerical brackets and fixed-vector reporting.
No archived calculations or sampling in review.

| Finding | Resolution |
|---|---|
| Minor, test_x315_qualify.py:90–106. Both envelope misses perturbed the same required calculation. A mutation multiplying minima by law could survive. | 5b77cea20b5 adds opposing misses on required keys for 11 and 13. Both numerical brackets must select V0. The correct synthetic product clears .95 at .9560818 while the wrong order gives .9369138. Targeted test and Ruff passed. |

Tier entries in 15d6718dc9f include both audit and qualification tests.
Archive implementation and prospective clearance require their own
reviews. X317 #1309 went first as agreed. The new structural targets,
rate sentence preservation and dose formatting are outside these
point-treatment calculations. Keep f56f55498c6 source for exact pilot
verification and integrate later before the library PR.
