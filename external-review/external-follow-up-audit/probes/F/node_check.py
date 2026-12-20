"""Localize the nonzero discrete response error. Preserve the original failed comparison."""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from public_memory import ARMS, CAUSES, N, TOL, error, fit, log, records


def main():
    previous = [json.loads(line) for line in Path("runs/F-public-memory/check.jsonl").read_text().splitlines()]
    assert previous[-1]["passed"] == [True, True, False]
    rows = [item for item in previous if "errors_H_response_mean_EIF" in item]
    assert len(rows) == 8 and rows[:4] == rows[4:]
    prior = {r["regimen"]: r["errors_H_response_mean_EIF"] for r in rows}
    assert len(prior) == 4
    # One additional fixed discrete call at the original default, only for localization.
    data = records()
    result = fit("discrete", None)
    assert set(result.fits) == set(prior)
    log(event="start", n=N, tolerance=TOL, regimes=sorted(prior))
    conclusions = []
    for key, r in result.fits.items():
        a = ARMS[r.regimen.label]
        cause = {label: k for k, label in CAUSES.items()}[r.cause]
        assigned = data.a.to_numpy() == a
        p = np.asarray(data.p if a else data.q)
        clock, event = data.t.to_numpy(), data.event.to_numpy()
        initial = np.asarray(r.steps[0].targeted)
        influence = initial-initial.mean()
        h_error = response_error = raw_error = 0.
        mismatch = active_mismatch = outside = incorrect_masks = 0
        competitor = repeated = changed = 0.
        assert len(r.steps) == 3
        for time, step in enumerate(r.steps, 1):
            assert step.time == time
            alive = clock > time-1
            risk = alive & (assigned if time > 1 else True)
            used = alive & assigned
            h = used/p
            incorrect_masks += int(np.count_nonzero(step.at_risk != risk))
            incorrect_masks += int(np.count_nonzero(step.trained_on != used))
            mine = (clock <= time) & (event == cause)
            later = clock > time
            next_risk = later & assigned
            future = np.asarray(r.steps[time].targeted) if time < 3 else np.zeros(N)
            carried = np.where(next_risk, future, .5) if time < 3 else np.zeros(N)
            expected = mine + later*carried
            raw = mine + later*future
            actual = np.asarray(step.pseudo_outcome)
            bad = alive & (np.abs(raw-actual) > TOL)
            eligible_gap = (later & ~assigned) if time < 3 else np.zeros(N, bool)
            active_mismatch += int(np.count_nonzero(bad & used))
            mismatch += int(bad.sum())
            outside += int(np.count_nonzero(bad & ~eligible_gap))
            raw_error = max(raw_error, error(raw[alive], actual[alive]))
            response_error = max(response_error, error(expected, actual))
            h_error = max(h_error, error(h, step.clever))
            competitor = max(competitor, error(expected[used], (mine+(~mine)*carried)[used]))
            repeated = max(repeated, error(h, h/p**(time-1)))
            altered = expected.copy()
            altered[np.flatnonzero(used)[-1]] += .01
            changed = max(changed, error(h*(expected-step.targeted), h*(altered-step.targeted)))
            influence += h*(expected-step.targeted)
            log(event="node", regimen=key, time=time, observed=int(alive.sum()), risk=int(risk.sum()),
                followers=int(used.sum()), raw_mismatch=int(bad.sum()),
                follower_error=error(actual[used], raw[used]), full_error=error(expected, actual),
                zero_weight_on_mismatch=bool(np.all(step.clever[bad] == 0)))
        mean_error = error(initial.mean(), r.psi_scaled)
        eif_error = error(influence, r.influence_curve_scaled)
        reproduction = error([h_error, raw_error, mean_error, eif_error], prior[key])
        ok = (mismatch > 0 and active_mismatch == outside == incorrect_masks == 0
              and max(h_error, response_error, mean_error, eif_error, reproduction) <= TOL
              and min(competitor, repeated, changed) > TOL)
        conclusions.append(bool(ok))
        log(event="regimen", regimen=key, original_error=raw_error, archived_distance=reproduction,
            mismatches=mismatch, mismatches_on_followers=active_mismatch, unexplained=outside,
            mask_disagreements=incorrect_masks, corrected_error=response_error, h_error=h_error,
            mean_error=mean_error, influence_error=eif_error, competitor_control=competitor,
            repeated_control=repeated, changed_control=changed, localized=bool(ok))
    log(event="complete", localized=conclusions)
    raise SystemExit(int(not all(conclusions)))


if __name__ == "__main__":
    main()
