"""X162 p05: Monte Carlo smoke on the committed study laws (C2 smoke, T7 null paths).

Run from the cleverly-tmle root (it imports ``tests.studies``):
``python -I <plans>/rows/X162/probes/p05_smoke.py [reps]``. 200 replicates at n = 2,000, the
study's correctly specified learners, cross-fitted, 4 worker processes. Seeds 9_162_000 + r,
disjoint from the study's streams. Alarm rule (plan C2): coverage below 0.90, or |bias| above
4 MC SE and above 0.1 outcome SD. Laws: null_iie (indirect effect zero), null_ide (direct effect
zero), S0 natural, S interventional, S incremental at the study deltas.
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.getcwd())

import numpy as np  # noqa: E402

from tests.studies import _mediation_incremental_law as inc  # noqa: E402
from tests.studies import _mediation_static_law as st  # noqa: E402

N = 2000
SEED0 = 9_162_000


def one(job):
    kind, law_name, rep = job
    import warnings
    warnings.simplefilter("ignore")
    law = st.LAWS[law_name]
    frame = law.draw(N, SEED0 + rep)
    try:
        if kind == "static":
            r = st.fit(law, frame, "truth", seed=SEED0 + rep)
        else:
            r, _ = inc.fit(law, frame, "truth", seed=SEED0 + rep)
    except Exception as exc:  # a refusal is recorded, not hidden
        return kind, law_name, rep, None, f"{type(exc).__name__}: {str(exc)[:120]}"
    return kind, law_name, rep, {k: (v.psi, v.std_error) for k, v in r.items()}, None


def main() -> None:
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    plan = [("static", "null_iie"), ("static", "null_ide"), ("static", "S0"), ("static", "S"),
            ("incremental", "S")]
    jobs = [(k, law, r) for k, law in plan for r in range(reps)]
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(one, jobs, chunksize=4))
    for kind, law_name in plan:
        law = st.LAWS[law_name]
        rows = [o for o in out if o[0] == kind and o[1] == law_name]
        fails = [o[4] for o in rows if o[3] is None]
        ok = [o[3] for o in rows if o[3] is not None]
        if kind == "static":
            blocks = st.truth(law)
            truth = dict(zip(st.block_names(), blocks))
            truth.update(zip(st.effect_names(law), st.effects(blocks)))
        else:
            blocks = inc.truth(law)
            truth = dict(zip(inc.block_names(), blocks))
            truth.update(zip(inc.effect_names(), inc.effects(blocks)))
        print(f"== {kind} {law_name}: {len(ok)} fits, {len(fails)} failed {fails[:2]}")
        for name, true in truth.items():
            est = np.array([o[name][0] for o in ok])
            se = np.array([o[name][1] for o in ok])
            bias = est.mean() - true
            mcse = est.std(ddof=1) / np.sqrt(len(est))
            cover = np.mean(np.abs(est - true) <= 1.959964 * se)
            ratio = se.mean() / est.std(ddof=1)
            alarm = cover < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * 0.5)
            print(f"  {name:42s} truth={true:+.4f} bias={bias:+.4f} ({bias / mcse:+.1f} MCSE) "
                  f"cover={cover:.3f} se/sd={ratio:.2f}{'  ALARM' if alarm else ''}")


if __name__ == "__main__":
    main()
