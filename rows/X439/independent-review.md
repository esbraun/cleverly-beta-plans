# X439: independent review of f0e2e3db

Verdict: clear. 0 blockers, 0 majors, 0 minors. Scripts and outputs are in `review/`.

- **Rule.** The simulation draws from the declared factors on simulated histories, as before. Only the diagnostics now read the tilted law on the observed history. Clearing `node_factors` on the diagnostic copy is needed: the numerator holds q(A|H), so the denominator must hold g(A|H). Only IPSI cancels it.
- **Three visits, one or two tilts** ([three.py](review/three.py), 4,000 rows, a policy that reads the baseline covariate, six plans including two with a fixed visit): an own enumeration over all histories and `LTMLE` with the same declared probabilities agree to five digits. The g-formula is within 0.0001 of both, its simulation error. Cumulative numerator and denominator equal hand products to 2e-16, and the clever covariates equal those of `LTMLE` to 6e-15.
- **Other readers** ([ess.py](review/ess.py)): the overlap report has the same followers, assigned shares, largest weights and effective sizes as `LTMLE`. `assess`, `validate`, `run_all`, influence, summary, table, plot, covariance, two bootstrap draws, and the subset and random-common-cause refuters run. Operations that refuse do so with a structured error.
- **Plans without the mix** ([readers.py](review/readers.py)): fixed, policy only, three tilts, tilt with fixed visits, policy with fixed visits, and all five in one fit. Estimates, intervals, curves, products, policies, warnings, summaries and tables give the same digest before and after.
- **Mutation of my own.** Keeping `node_factors` on the diagnostic copy fails both orders of `test_policy_beside_tilt`.
- **Docs.** True as written. Docs impact passes with the three waivers.

## Found beside the change

A g-formula fit with an odds tilt and **no** policy still raises a bare `IndexError` in `diagnostics.support()`, `diagnostics.run_all()` and `assess()`. It is the same on main, so the change did not cause it. It has its own row.
