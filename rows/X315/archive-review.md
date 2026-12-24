# X315 archive and prospective calculation implementation reviews

Independent §5 reviews before any compute. No new data or local replay.

## Archive inspection

Reviewed 5b77cea20b5. Merge after fixes. Zero blockers and majors.
Verified plans checkpoint root and pin, pilot schema, repair,
guard and control calculations, search interface and justified tier
registrations. X317 #1309 does not change the measured point-treatment
routes. Keep f56f55498c6 source intact for replay.

| Finding | Resolution |
|---|---|
| Minor. x315_safety/audit_fits.py:32–48,78–104 admitted impossible group counts within samples and arm-region cells. | 19c1d9c304f bounds each sample and region by group inventory, accounts for whole and split groups and imposes 20 rows at most per group and law 22 identity. Mutation fixtures included. Fifteen synthetic tests and Ruff passed. |

## Prospective clearance

Reviewed c3ed47e7552. Needs another review. Zero blockers, one major.
The signs, count gates, suffix minima, renewal charges, simultaneous
event, audit binding and both ONCE registrations match the declared design.

| Finding | Resolution |
|---|---|
| Major. test_x315_certify.py:10–20,35–54,99–136 stubs success throughout threshold and renewal tests. test_x315_certify_math.py:29–41 only checks a saturated aggregate miss. An endpoint substitution or omitted component might survive. | 19982e5de59 adds direct sums including negative design terms, nonsaturated component failure and a positive clearance witness failing only at the predictive intersection. Synthetic gates and perfect component evidence isolate count uncertainty in joint fixtures. All seven added cases and Ruff passed. |

No clearance until independent repeat and study design review.
