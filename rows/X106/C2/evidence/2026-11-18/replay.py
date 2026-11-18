"""Section 7 replay: refit committed study keys in one arm and record each fit's numbers.

Usage: python replay.py <arm-tree> <study> <first> <count> <out.jsonl> [--instrument] [--one-block] [--grid-off]

``study`` is ``continuous_survival`` (cell ``both_cf_1k``) or ``continuous_survival_functionals``
(cell ``functionals_cf_1k``).  Each key is drawn and fitted exactly as the study's own
``draw_scenario`` and ``fit`` do, in this process, with ``PYTHONPATH`` set to the arm's ``src``
and the arm's tree first on ``sys.path`` for ``tests.studies``.  One JSON row per key: the output
hash, every estimate and standard error, steps, halvings, and with ``--instrument`` (baseline
only) the smallest relative distance of each discrete decision to its threshold: a trial's
acceptance (``trial_length >= length``), the stopping statistic against the cutoff, the freeze
test (``survival < floor``) and the off-grid test (``|score| <= cutoff * sigma``).  Resumes: keys
already in ``out.jsonl`` are skipped.  ``--one-block`` (candidate only) makes the block size ``n``
(``CHUNK_CELLS`` huge) and ``--grid-off`` turns the event-support grid off, to isolate a
difference from the baseline (plan R-2.2c).
"""
import hashlib, inspect, json, os, sys, time, warnings

tree, study, first, count, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
instrument = "--instrument" in sys.argv
sys.path.insert(0, tree)
import numpy as np
import cleverly

assert cleverly.__file__.startswith(tree), (cleverly.__file__, tree)
if "--one-block" in sys.argv or "--grid-off" in sys.argv:
    from cleverly.survival import _chunked

    if "--one-block" in sys.argv:
        _chunked.CHUNK_CELLS = 2**62
    if "--grid-off" in sys.argv:
        _chunked.REDUCE_GRID = False
module = __import__(f"tests.studies.{study}", fromlist=["fit"])
cell = module.GATED_CELL
n = module.SCENARIOS[cell] if isinstance(module.SCENARIOS[cell], int) else module.SCENARIOS[cell][1]
margins: dict[str, float] = {}


def note(kind: str, value: float, threshold: float) -> None:
    if not np.isfinite(value) or not np.isfinite(threshold) or threshold == 0:
        return
    distance = abs(value - threshold) / abs(threshold)
    margins[kind] = min(margins.get(kind, np.inf), distance)


if instrument:
    from cleverly.survival import _targeting, engine as E

    assert not hasattr(_targeting, "Plan") and not os.path.exists(os.path.join(tree, "src/cleverly/survival/_chunked.py")), "instrument the baseline only"
    source = inspect.getsource(_targeting.walk)
    source = source.replace(
        "        low = trial.survival[..., -1] < survival_floor\n",
        "        low = trial.survival[..., -1] < survival_floor\n"
        "        _note_floor(trial.survival[..., -1], survival_floor)\n",
    )
    source = source.replace(
        "        trial_length = float(np.sqrt(trial.score @ metric @ trial.score))\n",
        "        trial_length = float(np.sqrt(trial.score @ metric @ trial.score))\n"
        "        _note('accept', trial_length, length)\n",
    )
    source = source.replace(
        "        converged = history[-1] <= cutoff\n",
        "        converged = history[-1] <= cutoff\n        _note('stop', history[-1], cutoff)\n",
    )
    assert source.count("_note") == 3, "the baseline walk changed; update the instrumentation"

    def note_floor(survival, floor):
        values = np.asarray(survival).ravel()
        values = values[np.isfinite(values)]
        if values.size and floor > 0:
            margins["freeze"] = min(margins.get("freeze", np.inf), float(np.min(np.abs(values - floor)) / floor))

    namespace = dict(vars(_targeting), _note=note, _note_floor=note_floor)
    exec(compile(source, _targeting.__file__, "exec"), namespace)
    E.walk = namespace["walk"]
    off = inspect.getsource(E._off_grid_share)
    off = off.replace(
        "    ok = np.abs(evaluation.score[informative]) <= cutoff * sigma[informative]\n",
        "    ok = np.abs(evaluation.score[informative]) <= cutoff * sigma[informative]\n"
        "    for _s, _b in zip(np.abs(evaluation.score[informative]), cutoff * sigma[informative]):\n"
        "        _note('off_grid', float(_s), float(_b))\n",
    )
    assert "_note('off_grid'" in off
    namespace = dict(vars(E), _note=note)
    exec(compile(off, E.__file__, "exec"), namespace)
    E._off_grid_share = namespace["_off_grid_share"]

done = set()
if os.path.exists(out):
    done = {json.loads(line)["replicate"] for line in open(out)}
with open(out, "a") as sink:
    for replicate in range(first, first + count):
        if replicate in done:
            continue
        margins.clear()
        frame, _ = module.draw_scenario(cell, n, replicate)
        started = time.perf_counter()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                result = module.fit(frame, cell)
                status = "completed"
            except Exception as exc:  # recorded: a refusal must match across arms
                result, status = None, f"{type(exc).__name__}: {str(exc)[:200]}"
        row = {"replicate": replicate, "status": status, "seconds": time.perf_counter() - started}
        if result is not None:
            h = hashlib.sha256()
            estimates = {}
            for name, e in result.estimates.items():
                h.update(name.encode()); h.update(np.float64(e.psi).tobytes()); h.update(np.float64(e.std_error).tobytes())
                estimates[name] = [float(e.psi), float(e.std_error)]
            r = result.record
            for f in ("steps", "halvings", "converged", "standardized_score", "initial_psi",
                      "bounded_share", "last_time_floor_share", "frozen_share", "off_grid_share", "grid_size"):
                h.update(repr(getattr(r, f)).encode())
            row.update(hash=h.hexdigest(), estimates=estimates, steps=int(r.steps), halvings=int(r.halvings),
                       converged=bool(r.converged), frozen_share=float(r.frozen_share),
                       bounded_share=float(r.bounded_share), off_grid_share=float(r.off_grid_share))
        if instrument:
            row["margins"] = {k: float(v) for k, v in margins.items()}
        sink.write(json.dumps(row) + "\n"); sink.flush()
print("done", out, file=sys.stderr)
