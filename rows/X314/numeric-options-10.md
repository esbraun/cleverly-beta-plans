# X314 numerical options for orchestration

Finding 2 of independent review 3 at plans 97d9c1a6c03d. Library a0e7ec11fe2. This note is a planning input only.

## Where the miss occurs

In src/cleverly/fluctuation/, _treatment_fit.py:118–139 already passes TreatmentBlock.qualifies to solve_bounded_mechanism. The callback projects the coefficient onto the original row space, reconstructs the actual clipped prediction including exact identity for zero change, checks the floating gradient, then the certified gradient, projection and strict margins (_treatment_step.py:145–170). The numerical offset guard is inactive for admissible treatment entries. The solver and caller can still differ by rounding, including logit versus log minus log1p.

mechanism.py:770–875 already rejects apparent plain or shortcut successes missing qualification, tries clipped warm then hybrid when applicable, and sends unresolved proposals to recovery. The defect is deeper. _bounded_root.py:374–438 tests normalized and original coordinates (also the gradient where required) inside verified, and asks for mapped qualification only after all connected solves have stopped. An otherwise promising zero or early BFGS iterate then fails without spending the remaining search budget. Tightening tol globally cannot account for arbitrary leverage or rescaling.

## Small repair if retaining the bounded equation

* Add a private opt-in passed from treatment through solve_bounded_mechanism to recover_bounded_root, requiring a deterministic qualification callback. Keep existing defaults, including missingness and arbitrary callers of qualify, unchanged. The existing disconnected-block callback test in tests/unit/test_treatment_qualification.py expects one assembled call even for a permanent veto. Keep that test. Update treatment fakes with fixed signatures to assert the opt-in.
* Preserve proposal order and explicit failures. A skipped tiny column that fails either check goes to recovery. A false plain success retains require_gradient. If the plain trial clips, try warm then hybrid under both checks, then recovery. An internal miss is permission to continue the search, never to consume the endpoint.
* In opt-in recovery solve all active columns jointly from zero in one existing _solve call, using rows with any active support, full mass normalization and full-array verification. Inactive columns stay zero. This avoids testing a partially solved vector with a callback that can couple columns. Only disconnected supports change search ordering, so pin those separately including flat tails. Retain the current target and budgets (100 BFGS steps per active column and 20 restart sweeps, existing scalar line and plateau probes). No new optimizer or retries from alternative roots.
* In check_block, after mapping theta / scale into a fresh full vector, require verified(candidate, all_columns) AND qualify(candidate). This covers zero, ordinary iterates, neighbors and plateau probes before any exit, including plateau_root. Failed qualification stays inside the solve. For zero active columns verify identity directly. Keep final full-vector and endpoint checks, then independent mapped finish checks. If no certified candidate within budget, fail closed. A scalar line already searches to roughly machine precision and may still fail. No guarantee for ill conditioning, singularities, roundoff or infeasible moments.
* Keep the original score and scaled tests and any required Newton gradient. Preserve the exact absolute bar tol times min(full n, sum w), max absolute projected residual at most tol, every adjusted margin strictly positive, and exact fallback. No change to the outer or closing residual criteria. A veto at finish or carry ends the transaction. Never pass likelihood, displacement or carry checks into the optimizer as selection criteria.

## What was actually checked

One deterministic in-memory diagnostic, no repository edits to the library, test runner, study, canonical draw or fit_probe panel. The local interpreter lacked cloudpickle for full package initialization. The successful stdin probe used the existing cleverly-tmle venv Python with -B and OPENBLAS_NUM_THREADS=1 from the library root, setting namespace package paths for cleverly, cleverly.fluctuation and cleverly.inference directly to their source directories to bypass package initializers. It imported the actual mechanism, _bounded_root and TreatmentBlock. The complete numerical body after imports (numpy as np, _bounded_root as br) follows.

~~~python
orig = br._solve
def harness(*args):
    v = args[-1]
    return orig(*args[:-1], lambda theta: v(theta) and q(theta / scale))

for scale in (1., 2.**-45):
    a = (np.arange(1000) % 10 < 4).astype(float)
    p = np.full(1000, .4 - 2.e-9)
    h = scale * (np.arange(1000)[:, None] < 10)
    w = np.ones(1000)
    b = (.01, .99)
    bl = TreatmentBlock(a, p, h, w, len(a), 1.e-10)
    def q(e):
        ok = bl.qualifies(e, b)
        print('check', e * scale, bl.certificate.max_correction, ok)
        return ok
    for br._solve in [orig, harness]:
        res = mechanism.solve_bounded_mechanism(
            a, p, h, w, bounds=b, tol=1.e-10, qualify=q)
        print(scale, res.converged, res.failure, res.score, res.propensity[0])
~~~

Both original solves returned max_iter_reached at zero. Mean scores were about 2e-11 and 5.68e-25, certified maximum correction about 2e-9. Both wrapped solves returned success at first-row probability .4 with increment 8.33333306e-9 and correction bound 4.33e-16. This exercises the plain and tiny shortcut cases with one active column only. The exact reason is dilution by 10/1000 in the mean but no dilution on the supported rows of the projection. It does not establish availability or validate a coupled implementation.

Additional proposed fixtures, unrun. Add an intercept to this design and set remaining offsets to .4, then compare to exact two-group means. Replace the intercept with the complementary support indicator for disconnected blocks. Require the full callback never sees a partially solved vector failing the existing coordinate tests. Force clipped warm and hybrid to return zero coefficients using a stubbed clipped plain proposal and hybrid result, so both apparent successes miss the same projection before real recovery. Keep separate true clipping, separation, permanent rejection, plateau, tiny-scale, dependent-column, carry-only and no-reselection controls. Include a forced last-budget success and a permanent miss.

## If projecting a free fit instead

Replacing the bounded equation removes this recovery path from treatment entirely. Do not patch shared recovery solely for a retired route. Require the certified free solve to iterate through a gradient-only pass, including at zero and the last update. Retain the diluted and tiny fixtures as free-step and end-to-end controls with inactive bounds. Confirm the bounded dispatcher is bypassed. A free root may be numerically inadmissible or absent even if projection would be safe. Specify whether the raw solution is only an internal direction and how certification and explicit failure work before any projection. Distinguish the raw design on which it is certified from any redesigned divisor.

A projected or shortened step generally loses the full inner root. For clipped expit(logit(p) + t H e), the likelihood derivative between knots is the sum of w times H e times (A minus prediction) over **unclipped** rows only. It is nonincreasing there, but can jump either way at knots. For a declared compact interval compare both endpoints, knots and every segment's interior stationary maximum, with deterministic ties and exact identity at zero. A single global bisection is unsound. If projecting once then interpolating in log odds between feasible endpoints instead, the fixed direction is their actual log odds difference and the likelihood is concave throughout. Neither scalar optimum proves the original vector equation. State the changed estimand argument and require independent final restated scores and closing convergence. A zero-length or flat step cannot manufacture convergence.

The log 3 veto in _treatment_step.py:247 and _treatment_fit.py:88 is independent of qualification. A fully solved unchanged plateau can fail it (test_treatment_step.py:186–195). Report production and carry vetoes separately from solver misses. For a new projected rule specify exactly which raw, scaled and realized changes are recorded and gated, including carry-only clipping. Removing a raw overshoot veto requires its own safety argument and paired availability checks. No scalar likelihood optimum controls an individual row, repeated displacement, or unseen carry. The 44/60 canonical losses reported in review 3 motivate verification on all three regimes. Neither this probe nor a projection argument establishes that those losses vanish.
