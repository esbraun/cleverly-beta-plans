"""Main's plug-in elements against the rev-2 streamed prototype (stream2), on fitted results."""
import pickle, sys, time
import numpy as np, pytest
import cleverly.sensitivity.omitted_variable as ov
import tests.unit.test_omitted_variable_plugin_second_order as t
import stream2 as stream


def elements(result, key, streamed):
    with pytest.MonkeyPatch.context() as patch:
        if streamed:
            stream.install(patch)
        t0 = time.perf_counter()
        e = ov.sensitivity_elements(result, key, nu2_estimator="plugin")
        return e, time.perf_counter() - t0


def rel(a, b):
    if a is None or b is None:
        return "-" if a is None and b is None else "MISSING"
    a, b = np.asarray(a, float), np.asarray(b, float)
    return f"{float(np.max(np.abs(a - b)) / max(np.max(np.abs(b)), 1e-300)):.1e}"


def check(name, result, key):
    m, tm = elements(result, key, False)
    s, ts = elements(result, key, True)
    km = getattr(m.limit_refusal, "key", None)
    ks = getattr(s.limit_refusal, "key", None)
    print(f"{name:26s} refusal {km}/{ks} {'same' if km == ks else 'DIFFERENT'}  nu2 {rel(s.nu2, m.nu2)}  "
          f"correction {rel(s.nu2_correction, m.nu2_correction)}  psi_nu2 {rel(s.psi_nu2, m.psi_nu2)}  "
          f"main {tm:.2f}s stream {ts:.2f}s", flush=True)


for cf in (False, True):
    for est in ("ate", "att"):
        check(f"wiring cf={int(cf)} {est}", t.wiring_fit(cf), est)
for m, g1, bounds in [(400, (0.2, 0.5), (0.3, 0.7)), (400, (0.2, 0.5), (0.15, 0.85)), (400, (0.2, 0.5), (0.1, 0.9))]:
    check(f"cell {bounds}", t.cell_fit(m, g1, bounds), "ate")
for path in sys.argv[1:]:
    with open(path, "rb") as fh:
        res = pickle.load(fh)
    arms = res.repeats[0].nuisance.arms
    keys = ["ate", "att", "atc"] if len(arms) == 2 else ["ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]"]
    for key in keys:
        try:
            check(path.rsplit("/", 1)[-1].replace(".pkl", "") + " " + key, res, key)
        except Exception as exc:  # an estimand the fit did not request
            print(path.rsplit("/", 1)[-1], key, type(exc).__name__, str(exc)[:80])
