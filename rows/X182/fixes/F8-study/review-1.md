# X182-F8 study: design review 1 (not clean)

Review of the Rev 1 declaration (`7ea4b395`) and brief; remediated in Rev 2 (see plan.md "Rev 2 changes").

- **M1:** Keep G1/G2 (T11's rule) as the gate at J = 40 and 60, and also gate the calibration band (`_clustered_positive_rule`: SE ratio 0.93-1.07, coverage 0.92-0.98) at J = 100; compute that family in the design test, size R from the larger need, and quote the measured J = 40/60 coverage and SE-ratio readings in the row's limits.
- **M2:** A band miss at J = 40/60 is reported only, with no route (say so in the docstring, drop "some J = 40 cells read finite-sample"); a band miss at J = 100 is red under the gate and routes per guide/studies.md.
- **M3:** Replace the tautological cluster-sum check with an independent hand computation (`bincount` sums, `J var(s, ddof=1) / n^2`); add design-test mutations that must raise (shuffled cluster labels; `cluster_sums` patched to the row curve); fix the plan sentence; assert that G1 rejects the IID arm on unequal `ey0`.
- **M4:** Add a cluster-randomized law (treatment constant within cluster) at J = 40, 60, 100 with its own cells and truths; add limit lines for what stays unmeasured (no cluster-level covariates beyond the latent; sizes at most 18 with mild imbalance; dominant or heavy-tailed sizes).
- **M5:** Any G1 red is a defect suspect and a red at any count means no row (the finding stays open); drop the unreachable finite-sample route and the "counts at or above the largest red" wording.
- **M6:** Size P2 from a short smoke-stream pilot of `rr`/`or` at J = 40 on each law (1,000-2,000 draws), not from P1 readings.
- **M7:** Compute the primary's pass probability in the design test; raise the primary to R = 2,000 if that brings it to about 1.
- **B1:** Source an env file in every shell block of the brief.
- **B2:** Track the run with a PID file and `kill -0`, not `pgrep -f`.
- **B3:** Wait with `timeout 240 tail -f /dev/null || true`.
- **B4:** Wrap the checkpoint block in `( set -e; cd ...; ... )`.
- **B5:** Set `J=$(nproc --all)`.
- **B6:** Time a short driver smoke at `--jobs 4` and state one keys-per-minute rate and a consistent wall estimate; keep NOT READY and the placeholder commit.
- **T12:** Use row id `T12` for the new support row.
