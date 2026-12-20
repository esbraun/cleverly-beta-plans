"""Whole-attempt bootstrap. Never reads or evaluates coverage."""
from collections import Counter
import math

import numpy as np

from primary_main import canonical, rates, require
from f6_sample import CELLS, KEYS, close


def emit(**record):
    print(canonical(record).decode(), flush=True)


def ratio(psi, se, eligible):
    # Same calculation for point values and each row of a bootstrap batch.
    m = eligible.sum(axis=-1)
    require(np.all(m > 1), "undefined bootstrap size")
    center = np.where(eligible, psi, 0.).sum(axis=-1) / m
    variance = np.where(eligible, (psi-center[..., None])**2, 0.).sum(axis=-1)/(m-1)
    require(np.all(variance > 0), "undefined empirical variance")
    out = np.sqrt(np.where(eligible, se**2, 0.).sum(axis=-1)/m) / np.sqrt(variance)
    require(np.isfinite(out).all(), "undefined ratio")
    return out


def guarded(summary, threshold):
    if min(summary["lower"], summary["low70"], summary["low130"]) > threshold:
        return "above"
    if max(summary["upper"], summary["high70"], summary["high130"]) < threshold:
        return "below"
    return "unresolved"


def limits(point, draws):
    ordered = np.sort(draws)
    require(ordered.shape == (20000,), "bootstrap size")
    low, high = np.quantile(ordered, [.005, .995], method="linear")
    return dict(point=float(point), mcse=float(np.std(draws, ddof=1)),
                lower=float(low), upper=float(high), low70=float(ordered[69]),
                low130=float(ordered[129]), high70=float(ordered[-70]),
                high130=float(ordered[-130]))


def triplet(psi, se, eligible, indices):
    return [ratio(psi[indices], (se * factor)[indices], eligible[indices])
            for factor in (1., 2., .4)]


def bootstrap(psi, se, eligible, seed):
    require(len(psi) == len(se) == len(eligible) == 1500, "incomplete bootstrap population")
    # Reset to the same stream for every version and key of this cell.
    rng = np.random.default_rng(np.random.SeedSequence(seed))
    point = triplet(psi, se, eligible, np.arange(1500))
    batches = []
    for _ in range(200):
        index = rng.integers(0, 1500, size=(100, 1500), dtype=np.int64)
        batches.append(triplet(psi, se, eligible, index))
    estimates = np.concatenate(batches, axis=1)
    return [limits(p, b) for p, b in zip(point, estimates, strict=True)]


def controls(raw, high, low):
    scales = all(close(item[k], factor*raw[k]) for factor, item in ((2., high), (.4, low))
                 for k in raw)
    return bool(scales and guarded(high, 1.07) == "above" and guarded(low, 1.) == "below")


def versions(rows, success):
    issued = np.array([r["state"] == "issued" for r in rows])
    yield "historical", success
    yield "public", issued
    if not np.array_equal(success, issued):
        yield "matched_historical", success & issued
        yield "matched_public", success & issued


def comparison(rows, version, eligible, seed, primary, holds):
    m = int(eligible.sum())
    out = dict(version=version, primary=primary, m=m, holds=list(holds),
               screen="held" if primary else "descriptive")
    if m < 1425:
        out["holds"].append("retention")
    psi, se = np.zeros(1500), np.zeros(1500)
    for i in np.flatnonzero(eligible):
        r = rows[i]
        if r["psi"] is None or (version.endswith("historical") and r["v3"] is None):
            out["holds"].append("invalid successful record")
            return out
        psi[i] = r["psi"]
        se[i] = math.sqrt(r["v3"]) if version.endswith("historical") else r["se"]
    if m < 2 or np.std(psi[eligible], ddof=1) <= 0:
        out["holds"].append("undefined SD")
        return out
    out.update(sample_sd=float(np.std(psi[eligible], ddof=1)),
               rms_se=float(np.sqrt(np.mean(se[eligible]**2))))
    try:
        raw, high, low = bootstrap(psi, se, eligible, seed)
    except ValueError as exc:
        out["holds"].append(str(exc))
        return out
    require(close(raw["point"], out["rms_se"]/out["sample_sd"]), "point ratio discrepancy")
    out.update(raw=raw, doubled=high, shortened=low)
    if not controls(raw, high, low):
        out["holds"].append("failed SE mutation")
    if primary and not out["holds"]:
        out.update(screen=guarded(raw, 1.), upper_edge=guarded(raw, 1.07))
    return out


def summarize(stage, cell, attempts):
    pilot = stage == "pilot"
    n = 7 if pilot else 1500
    offset = 100000 if pilot else 0
    require([a["rep"] for a in attempts] == list(range(offset, offset+n)), "replicate series")
    success = np.array([not a["archive_error"] for a in attempts])
    seed = [20261220, 151, 6, 1, list(CELLS).index(cell)]
    emit(stage=stage, cell=cell, attempts=n, treated=sorted(Counter(
         a["treated"] for a in attempts).items()), archive_errors=int((~success).sum()),
         discarded_count_adaptations=sum(len(a["discarded_count_errors"]) for a in attempts),
         bootstrap_seed=None if pilot else seed)
    for key in KEYS:
        rows = [a["estimates"][key] for a in attempts]
        totals = {}
        for field in ("state", "label", "fit_status", "status", "reason"):
            tally = Counter(r[field] for r in rows)
            if field == "state":
                for state in ("issued", "withheld", "invalid", "error"):
                    tally.setdefault(state, 0)
            if field == "label":
                for label in ("supported", "experimental"):
                    tally.setdefault(label, 0)
            totals[field] = [dict(value=v, **rates(h, n)) for v, h in
                             sorted(tally.items(), key=lambda pair: str(pair[0]))]
        holds = []
        if not success.all():
            holds.append("archived failure")
        for field in ("error", "invalid", "withheld"):
            if any(r["state"] == field for r in rows):
                holds.append(field)
        if any(r["problems"] for r in rows):
            holds.append("record anomaly")
        emit(stage=stage, cell=cell, key=key, totals=totals, holds=holds)
        if not pilot:
            for version, mask in versions(rows, success):
                primary = (cell, key, version) == ("fixed", "att", "historical")
                emit(stage=stage, cell=cell, key=key,
                     **comparison(rows, version, mask, seed, primary, holds))


def fixtures():
    # Three eligible psi values have sample SD one, population SD sqrt(2/3).
    x, s = np.array([1., 2., 3., 99.]), np.array([1., 2., 3., 99.])
    mask = np.array([True, True, True, False])
    expected = math.sqrt(14/3)
    r = ratio(x, s, mask)
    require(close(r, expected) and not close(r, 2.) and not close(r, math.sqrt(7.)),
            "RMS or sample SD mutation")
    idx = np.array([[2, 1, 3, 0], [0, 1, 0, 3]])
    raw, high, low = triplet(x, s, mask, idx)
    require(close(raw[0], expected) and close(raw[1], math.sqrt(6.)) and
            close(high[1], 2*math.sqrt(6.)) and close(low[0], .4*expected), "bootstrap mask")
    raw, high, low = [limits(p, np.full(20000, p)) for p in (1., 2., .4)]
    require(controls(raw, high, low) and not controls(raw, raw, low), "directional control")
    test = dict(high, low70=1.06)
    require(guarded(test, 1.) == "above" and guarded(test, 1.07) == "unresolved" and
            not controls(raw, test, low) and not controls(raw, high, dict(low, high70=1.)),
            "strict rank separation")
    groups = list(versions([dict(state=s) for s in ("issued", "withheld", "issued")],
                           np.array([True, True, False])))
    require([m.tolist() for _, m in groups] == [[True, True, False], [True, False, True],
                                                [True, False, False], [True, False, False]],
            "intersection")
