"""Reconstruct the two pilot assignments from RNG states and observe their actual refits."""
import copy
import json
from hashlib import sha256
from time import monotonic
from unittest.mock import patch

import numpy as np

from cleverly.validation._band_placebo import PanelBands, PointBands
from band_pilot_checks import require

N = 2000
ROWS = np.arange(N)


def digest(*items):
    record = sha256()
    for item in items:
        if isinstance(item, np.ndarray):
            data = (str(item.shape) + item.dtype.str).encode() + item.tobytes()
        else:
            data = json.dumps(item, sort_keys=True).encode()
        record.update(len(data).to_bytes(8, "big"))
        record.update(data)
    return record.hexdigest()


def positions(dose, lower, width):
    return (dose - lower) / ((lower + width) - lower)


def recover(population, observed):
    order = population.argsort()
    sorted_u = population[order]
    high = np.searchsorted(sorted_u, observed).clip(0, N-1)
    low = np.maximum(0, high-1)
    left = abs(observed - sorted_u[low]) <= abs(observed - sorted_u[high])
    return order[np.where(left, low, high)]


def transition(previous, given, rng):
    # Sort a ten-candidate neighborhood by distance. Ties go to the lower position.
    order = previous.argsort()
    middle = np.searchsorted(previous[order], given)
    ranks = middle[:, None] + np.arange(-5, 5)
    source = order[ranks.clip(0, N-1)]
    delta = abs(previous[source] - given[:, None])
    delta[(ranks < 0) | (ranks >= N)] = np.inf
    closest = np.lexsort((ranks, delta), axis=1)[:, :5]
    nearest = source[ROWS, closest[:, 0]]
    selected = np.sort(np.take_along_axis(ranks, closest, axis=1), axis=1)
    # On the complete panel the implementation still consumes a fallback marginal choice.
    rng.choice(N, size=N, replace=True)
    offset = np.floor(5 * rng.random(N)).astype(int)
    return order[selected[ROWS, offset]], nearest


class Oracle:
    def __init__(self, frame, panel):
        self.panel = panel
        if panel:
            self.own = frame[["A1", "A2", "A3"]].to_numpy(dtype=float)
            self.engage = frame[["L1", "L2", "L3"]].to_numpy(dtype=float)
            self.lower = 2 + self.engage + .5 * np.column_stack((np.full(N, 6.), self.own[:, :2]))
            self.width = 2 + self.engage
        else:
            self.own = frame.A.to_numpy(dtype=float)
            self.lower = (frame.W1 + .5 * frame.W2).to_numpy(dtype=float)
            self.width = (2 + .75 * frame.W1).to_numpy(dtype=float)
        self.u = positions(self.own, self.lower, self.width)
        for col in self.u.reshape(N, -1).T:
            require(np.unique(col).size == N and np.all((col >= 0) & (col <= 1)),
                    "ambiguous donor identity or invalid position")

    def mapped(self, u):
        if not self.panel:
            return self.lower + ((self.lower + self.width) - self.lower) * u
        prev = 6.
        out = np.empty_like(u)
        for t in range(3):
            lo = 2 + self.engage[:, t] + .5 * prev
            prev = lo + ((lo + self.width[:, t]) - lo) * u[:, t]
            out[:, t] = prev
        return out

    def invert(self, dose):
        lo = self.lower
        if self.panel:
            lo = 2 + self.engage + .5 * np.column_stack((np.full(N, 6.), dose[:, :2]))
        return positions(dose, lo, self.width)

    def predict(self, rng, mode):
        if not self.panel:
            ids = rng.integers(0, N, size=N) if mode == "draw" else rng.permutation(N)
            return ids, self.u[ids], None
        ids = np.empty((N, 3), int)
        ids[:, 0] = rng.choice(N, size=N, replace=True)
        closest_ids = ids[:, 0].copy()
        for j in (1, 2):
            prev = self.u[:, j-1]
            ids[:, j], closest = transition(prev, prev[ids[:, j-1]], rng)
            # With unique previous positions, nearest-only repeats its first donor.
            require(np.array_equal(closest, ids[:, j-1]), "closest donor inconsistency")
        return ids, self.u[ids, np.arange(3)], self.u[closest_ids]

    def compare(self, ids, u, dose, drawn):
        inverse = self.invert(dose)
        err = max(float(np.max(abs(inverse-u))), float(np.max(abs(self.mapped(u)-dose))),
                  float(np.max(abs(drawn-u))))
        recovered = np.column_stack([recover(p, x) for p, x in
                                     zip(self.u.reshape(N, -1).T, inverse.reshape(N, -1).T,
                                         strict=True)])
        return err <= 1e-10 and np.array_equal(recovered, ids.reshape(N, -1)), err

    def check(self, rng, mode, dose, drawn):
        ids, u, nearest = self.predict(rng, mode)
        ok, err = self.compare(ids, u, dose, drawn)
        require(ok, f"wrong recipient, donor or mapped dose (max error {err})")
        if not self.panel and mode != "draw":
            require(np.max(abs(np.sort(self.invert(dose))-np.sort(self.u))) <= 1e-10,
                    "clean permutation multiset")
        bad = {"identity": (self.own, self.u)}
        if self.panel:
            bad["nearest_only"] = self.mapped(nearest), nearest
            bad["wrong_history"] = self.lower + self.width * u, u
        else:
            raw = self.own[ids]
            bad["raw_doses"] = raw, self.invert(raw)
        for label, (fake, pos) in bad.items():
            require(np.any(abs(fake-dose) > 1e-10) and not self.compare(ids, u, fake, pos)[0],
                    f"undetected mapping mutation {label}")
        return err, tuple(bad)


class Observe:
    """One refute call only. References to draw arrays never leave this process."""
    def __init__(self, oracle, count, independent, baseline, seed, row, inspect_fit):
        self.oracle, self.count, self.independent = oracle, count, independent
        self.baseline, self.seed, self.row = baseline, seed, row
        self.inspect_fit = inspect_fit
        self.trace = []
        self.arrays = []
        self.actual = []
        self.states = {}
        self.audit_time = 0.
        self.fit_time = 0.
        self.changed = []
        self.max_error = 0.

    def bind(self, stack, estimator):
        cls, method = ((PanelBands, "placebo") if self.oracle.panel else (PointBands, "draw"))
        original_draw = getattr(cls, method)
        original_refit = type(estimator).refit

        def capture(bands, data, rng, mode=None):
            state = copy.deepcopy(rng.bit_generator.state)
            expected = np.random.Generator(type(rng.bit_generator)(0))
            expected.bit_generator.state = copy.deepcopy(state)
            if self.oracle.panel:
                dose, drawn = original_draw(bands, data, rng)
            else:
                dose = original_draw(bands, data, rng, mode)
                drawn = None
            start = monotonic()
            try:
                return self.observe(state, expected, rng, mode, dose, drawn)
            finally:
                self.audit_time += monotonic() - start

        def observe_refit(fitter, data, *args, **kwargs):
            j = len(self.actual)
            require(j < self.count and len(self.trace) == self.count + j + 1, "refit sequence")
            require(np.array_equal(data.treatment, self.arrays[-1][0]), "actual refit dose mismatch")
            start = monotonic()
            returned = original_refit(fitter, data, *args, **kwargs)
            self.fit_time += monotonic() - start
            require(np.array_equal(returned.data.treatment, data.treatment), "refit changed dose")
            record = self.inspect_fit(returned)
            if self.baseline is not None:
                require(record["folds"] == self.baseline.actual[j]["folds"], "plant fold change")
            self.actual.append(record)
            return returned

        stack.enter_context(patch.object(cls, method, capture))
        stack.enter_context(patch.object(type(estimator), "refit", observe_refit))

    def observe(self, state, expected, rng, mode, dose, drawn):
        key = digest(state)
        i = len(self.trace)
        j = i % self.count
        require(i < self.count * 2 and (mode == "draw") == self.independent, "wrong draw mode")
        if i < self.count:
            require(key not in self.states, "duplicate preflight state")
            self.states[key] = j
        else:
            require(self.states.get(key) == j, "replay order")
        dose = np.array(dose, dtype=float, copy=True)
        drawn = self.oracle.invert(dose) if drawn is None else np.array(drawn, dtype=float, copy=True)
        err, mutations = self.oracle.check(expected, mode, dose, drawn)
        require(digest(expected.bit_generator.state) == digest(rng.bit_generator.state),
                "RNG consumption")
        self.max_error = max(err, self.max_error)
        mask = np.zeros(N, dtype=bool)
        if self.baseline is not None:
            clean_dose, clean_pos = self.baseline.arrays[i]
            require(self.baseline.trace[i]["state"] == key and np.array_equal(clean_dose, dose)
                    and np.array_equal(clean_pos, drawn), "mismatched paired clean precursor")
            mask_size = 300 if self.oracle.panel else 200
            mask[np.random.default_rng(self.seed + 10 + self.states[key]).choice(
                N, size=mask_size, replace=False)] = True
            dose[mask] = self.oracle.own[mask]
            drawn[mask] = self.oracle.u[mask]
            changed = int(np.count_nonzero(np.any((dose != clean_dose).reshape(N, -1), axis=1)))
            require(changed > 0 and mask.sum() == mask_size and
                    np.array_equal(dose[mask], self.oracle.own[mask]) and
                    np.array_equal(drawn[mask], self.oracle.u[mask]) and
                    np.array_equal(dose[~mask], clean_dose[~mask]) and
                    np.array_equal(drawn[~mask], clean_pos[~mask]), "stale-row mask")
            self.changed.append(changed)
        self.arrays.append((dose.copy(), drawn.copy()))
        self.trace.append(dict(state=key, dose=digest(dose), position=digest(drawn),
                               mask=digest(mask), controls=mutations))
        return (dose, drawn) if self.oracle.panel else dose

    def finish(self):
        r = self.count
        a, b = self.trace[:r], self.trace[r:]
        require(len(a) == len(b) == len(self.actual) == r and a == b, "draw/replay/refit count")
        require(a != [b[1], b[0], *b[2:]], "swapped replay passed")
        if self.baseline is not None:
            require(len(self.changed) == 2*r and self.changed[:r] == self.changed[r:],
                    "plant replay")
        self.row.update(swapped_rejected=True, complete_passes=2, verified_assignments=2*r,
                        controls=a[0]["controls"], administered_masks=len(self.changed),
                        per_mask=(300 if self.oracle.panel else 200) if self.changed else 0,
                        verified_refits=r, route="classifier", folds=[x["folds"] for x in self.actual])

    def record(self):
        self.row.update(draws_seen=len(self.trace), refits_seen=len(self.actual),
                        max_error=self.max_error, changed=self.changed,
                        draw_digest=digest(self.trace[:self.count]),
                        replay_digest=digest(self.trace[self.count:]),
                        audit_seconds=self.audit_time, inner_refit_seconds=self.fit_time)
