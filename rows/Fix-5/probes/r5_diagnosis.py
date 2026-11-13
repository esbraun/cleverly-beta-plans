"""Rev 5 diagnosis: LTMLE and SDR paired on the same fresh draws (diagnostic stream).

law P price_down at two nodes, n = 5,000, both variances; law P price_down at three nodes,
n = 5,600, Wald.  Usage: r5_diagnosis.py START STOP OUTDIR (draws START..STOP-1, chunks of 50).
"""
import sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import pandas as pd
from tests.studies import canonical_mtp_policy_variance as study
from tests.studies import mtp_policy_variance_properties as m
from tests.studies.evidence.seeds import stream_seed

CONFIGS = {
    "tau2": (2, 5_000, True),
    "tau3": (3, 5_600, False),
}


def one(tag, r):
    tau, n, option = CONFIGS[tag]
    seed = stream_seed(m.STUDY, "diagnostic", "r5_diagnosis", tag, r)
    out = []
    frame = None
    for est in ("ltmle", "sdr"):
        config = study.Config("pricing", est, tau, study.DOWN)
        if frame is None:
            frame = config.sample(n, seed)
        t0 = time.process_time()
        with m.quiet():
            res = config.fit(frame, m.OPTION if option else m.DEFAULT)
        sec = time.process_time() - t0
        vals = study.readings(res, config.names)
        truth = config.truth()
        for name in config.names:
            v = vals[name]
            out.append({"tag": tag, "rep": r, "est": est, "estimand": name, "truth": truth[name],
                        "psi": v["psi"], "se_ic": v["se_ic"], "se": v["se"], "cpu_s": sec})
    return out


if __name__ == "__main__":
    start, stop, outdir = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    for c0 in range(start, stop, 50):
        path = outdir / f"diag_{c0:05d}.parquet"
        if path.exists():
            continue
        rows = [row for r in range(c0, min(c0 + 50, stop)) for tag in CONFIGS for row in one(tag, r)]
        pd.DataFrame(rows).to_parquet(path)
        print(c0, flush=True)
