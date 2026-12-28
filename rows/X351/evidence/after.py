"""X351: the prototype at every coding. python after.py [gram|sigma|info]. The log-ratio alternation also takes the shift test of the plan."""
import inspect, sys
from multiprocessing import Pool
import cleverly.estimators.tmle  # noqa: F401
import probe, prototype

T = sys.modules["cleverly.estimators.targeting"]
M = sys.modules["cleverly.estimators.tmle"]
OLD = "shift = float(np.max(np.abs(solved - beta))) / (1.0 + float(np.max(np.abs(beta))))"
NEW = "shift = float(np.max(np.abs(contrast.design @ (solved - beta)))) / (1.0 + float(np.max(np.abs(contrast.design @ beta))))"
METRIC = sys.argv[1] if len(sys.argv) > 1 else "info"
prototype.install(METRIC)
source = inspect.getsource(T.solve_with_projection)
assert OLD in source
exec("from __future__ import annotations\n" + source.replace(OLD, NEW), T.__dict__)
M.solve_with_projection = T.solve_with_projection

if __name__ == "__main__":
    jobs = [
        (k, n, ax, sc, ru, "one_step", 0, c)
        for k, n in (("binary", 300), ("age", 1000))
        for ax in ("difference", "identity", "log_ratio", "log")
        for sc in ("pooled", "in_sample", "fold")
        for ru in ("relative", "scaled_var", "sample_size")
        for c in probe.CODE[k][:3]
        if not (k == "age" and ax in ("log_ratio", "log"))
    ]
    out = {}
    with Pool(4) as pool:
        for r in pool.imap(probe.job, jobs, 4):
            out.setdefault(r[0][:5], []).append(r[1:])
    for key, rows in out.items():
        if any(len(v) == 1 for v in rows):
            print(*key, [v[0] for v in rows if len(v) == 1][0][:200])
            continue
        psi = [v[0] for v in rows]
        print(*key, f"{psi[0]:.6f} spread {max(psi) - min(psi):.1e} se {rows[0][1]:.4f}", ["conv" if v[3] else "NOT" for v in rows], [v[4] for v in rows])
