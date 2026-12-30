"""From tmle run pilot.py LABEL ... . One complete JSON line per draw in scratch."""

import sys, time, warnings, json, os
from pathlib import Path
from copy import copy
import cleverly

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
print(cleverly.__file__, flush=True)
import numpy as np, pandas as pd
from cleverly.validation._failures import recordable
from tests.studies import mtp_policy_variance_properties as m

warnings.filterwarnings("ignore")
out = Path(__file__).resolve().parent
cache = Path("../scratch")


def bare(e):
    b = copy(e)
    object.__setattr__(b, "_added", 0.0)
    return b


def read(e, t):
    b = bare(e)
    ok = e.supplies_inference and np.isfinite(e.ci).all()
    return dict(
        estimate=e.psi,
        truth=t,
        se=b.std_error if ok else None,
        reported=e.std_error if ok else None,
        T=e._hidden,
        applied=e._added,
        flag=bool(e._flag),
        label=e.support.label if ok else None,
        lower=b.ci[0] if ok else None,
        upper=b.ci[1] if ok else None,
        lo=e.ci[0] if ok else None,
        hi=e.ci[1] if ok else None,
        scale=e.interval_scale,
        lost=int(not ok),
    )


def mtp(label, seed, i):
    family, _, n = next(x for x in m.FIT_SETS if x[1] == label)
    c = m.config_of(family, label)
    d = m.draw_frame(family, label, n, seed)
    t = c.truth()
    r = c.fit(
        d,
        m.OPTION if family not in ("interval_calibration", "reporting_calibration") else m.DEFAULT,
    )
    v = m.readings(r, c.names)
    return [dict(name=k, curve=v[k]["se_ic"], **read(r[k], t[k])) for k in c.names]


def run(label, fn, count):
    path = cache / (label + ".ndjson")
    saved = {}
    if path.exists():
        with path.open("rb+") as f:
            while line := f.readline():
                if not line.endswith(b"\n"):
                    f.truncate(f.tell() - len(line))
                    break
                x = json.loads(line)
                saved[x[0]["rep"]] = x
    with path.open("a", newline="\n") as f:
        for i in range(count):
            if i in saved:
                continue
            seed = int(np.random.SeedSequence([33419291, *label.encode(), i]).generate_state(1)[0])
            start = time.process_time()
            try:
                rows = fn(label, seed, i)
            except Exception as err:
                if not recordable(err):
                    raise
                rows = [dict(lost=1, error=type(err).__name__)]
            sec = time.process_time() - start
            data = [dict(cell=label, seed=seed, rep=i, seconds=sec, **r) for r in rows]
            if i == 0:
                print(label, data[-1], flush=True)
            line = json.dumps(data, default=lambda x: x.item())
            f.write(line + "\n")
            f.flush()
            saved[i] = data
    df = pd.DataFrame([r for x in saved.values() for r in x])
    df.to_parquet(out / (label + ".parquet"), index=False)
    print(label, len(saved), df.lost.sum(), df.groupby("rep").seconds.first().mean(), flush=True)


if __name__ == "__main__":
    for label in sys.argv[1:]:
        run(label, mtp, 1000 if label in m.RMS_SETS | m.NOMINAL_SETS else 40)
