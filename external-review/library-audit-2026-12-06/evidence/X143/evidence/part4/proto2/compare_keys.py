"""Agreement cell: main's sensitivity_elements against the rev-2b head's, key by key.

  compare_keys.py <pickle> <key,key,...>
Prints refusal keys, the relative difference of nu2, nu2_correction (also when one side refuses
after computing it: the raw corrections are read from the term), psi_nu2 (relative to its largest
entry), and each side's wall time.
"""
import pickle, sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pytest
import cleverly.sensitivity.omitted_variable as ov
import stream2


def elements(res, key, head):
    with pytest.MonkeyPatch.context() as patch:
        if head:
            stream2.install(patch)
        t0 = time.perf_counter()
        e = ov.sensitivity_elements(res, key, nu2_estimator="plugin")
        return e, time.perf_counter() - t0


def rel(a, b):
    if a is None or b is None:
        return "-" if a is None and b is None else "MISSING"
    a, b = np.asarray(a, float), np.asarray(b, float)
    return f"{float(np.max(np.abs(a - b)) / max(np.max(np.abs(b)), 1e-300)):.1e}"


with open(sys.argv[1], "rb") as fh:
    res = pickle.load(fh)
name = sys.argv[1].rsplit("/", 1)[-1].replace(".pkl", "")
for key in sys.argv[2].split(","):
    m, tm = elements(res, key, False)
    h, th = elements(res, key, True)
    km, kh = getattr(m.limit_refusal, "key", None), getattr(h.limit_refusal, "key", None)
    print(f"{name} {key:16s} refusal {km}/{kh} {'same' if km == kh else 'DIFFERENT'}  "
          f"nu2 {rel(h.nu2, m.nu2)}  correction {rel(h.nu2_correction, m.nu2_correction)} "
          f"({m.nu2_correction!r})  psi_nu2 {rel(h.psi_nu2, m.psi_nu2)}  main {tm:.2f}s head {th:.2f}s",
          flush=True)
