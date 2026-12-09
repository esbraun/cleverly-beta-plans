"""X164 alarm A1 declared study driver: in-sample and cross-fitted SDR and LTMLE on the five-node
repeated law (``probes/_law5.py``), paired on the same draws.

Usage::

    python a1_driver.py --n 2000 --seeds 200000:203000 --out DIR [--law dense|dense-never] [--jobs J]

Writes ``DIR/fits-n<N>-<first>-<last>.csv``, one row per (replicate, arm, estimator, estimand at
horizon 5, plus horizons 1 to 4 as readings), in chunks of 100 replicates
(``DIR/chunks/n<N>-<seed>.csv``). A finished chunk is never refit, so a relaunch with the same
arguments resumes. A refusal (any ``CleverlyError``) is a failed replicate, written to
``DIR/failed-<tag>.csv``. ``--law dense`` fits the dense control law for ``always`` (that regimen
only), ``--law dense-never`` the one for ``never``; their files carry the law as a prefix.
"""
from __future__ import annotations

import argparse
import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probes"))
import _law5  # noqa: E402

ARMS = {"insample": 1, "crossfit": 5}
CHUNK = 100


def fit_one(args):
    n, seed, law = args
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly import Repeated
    from cleverly.exceptions import CleverlyError
    from cleverly.inference.sparse import SPARSE_INFLUENCE_THRESHOLD, influence_report
    from cleverly.longitudinal import LTMLE, SDR

    dense = {"dense": "always", "dense-never": "never"}.get(law)
    frame = _law5.draw(n, seed, dense=dense)
    # A dense control fits only the regimen it makes dense (the other has almost no followers).
    regimens = (({dense: {"always": 1, "never": 0}[dense]}, {}) if dense else
                ({"always": 1, "never": 0}, {"reference": "never"}))
    rows = []
    for arm, folds in ARMS.items():
        for est in (SDR, LTMLE):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    r = est(regimens[0], **regimens[1], n_folds=folds,
                            outcome_learner=LogisticRegression(max_iter=1000),
                            pseudo_learner=LinearRegression(),
                            treatment_learner=LogisticRegression(max_iter=1000),
                            censoring_learner=LogisticRegression(max_iter=1000),
                            random_state=seed, simultaneous=False).fit(
                        frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
                except CleverlyError as exc:   # a refusal is a failed replicate, not a crash
                    return [dict(n=n, law=law, seed=seed, arm=arm, est=est.__name__, failed=repr(exc)[:300])]
            sparse = " ".join(str(w.message) for w in caught
                              if type(w.message).__name__ == "SparseInfluenceWarning")
            report = {row.name: row for row in influence_report(r.estimates).rows}
            for name, e in r.estimates.items():
                if "@ t=" not in name:
                    continue
                m = report.get(name)
                rows.append(dict(
                    n=n, law=law, seed=seed, arm=arm, est=est.__name__, estimand=name,
                    horizon=int(name.rsplit("t=", 1)[1].rstrip("]")),
                    psi=e.psi, se=e.std_error, lo=e.ci[0], hi=e.ci[1], scale=e.interval_scale,
                    warned=name in sparse, sparse_fired=bool(sparse),
                    variance_rel_sd=getattr(m, "variance_rel_sd", np.nan),
                    edgeworth_loss=getattr(m, "edgeworth_loss", np.nan),
                    kish=getattr(m, "kish", np.nan),
                    over_threshold=getattr(m, "variance_rel_sd", np.nan) > SPARSE_INFLUENCE_THRESHOLD,
                    failed=""))
    return rows


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--seeds", required=True, help="first:stop (stop exclusive)")
    p.add_argument("--out", required=True)
    p.add_argument("--law", choices=("law5", "dense", "dense-never"), default="law5")
    p.add_argument("--jobs", type=int, default=os.cpu_count())
    a = p.parse_args(argv)
    first, stop = map(int, a.seeds.split(":"))
    out = Path(a.out)
    tag = f"n{a.n}" if a.law == "law5" else f"{a.law}-n{a.n}"
    (out / "chunks").mkdir(parents=True, exist_ok=True)
    with Pool(a.jobs) as pool:
        for c0 in range(first, stop, CHUNK):
            path = out / "chunks" / f"{tag}-{c0}.csv"
            if path.exists():
                continue
            seeds = range(c0, min(c0 + CHUNK, stop))
            rows = [r for rs in pool.map(fit_one, [(a.n, s, a.law) for s in seeds]) for r in rs]
            d = pd.DataFrame(rows)
            fail = d[d.failed.astype(bool)] if "failed" in d else d.iloc[:0]
            if len(fail):
                fail.to_csv(out / f"failed-{tag}.csv", mode="a",
                            header=not (out / f"failed-{tag}.csv").exists(), index=False)
            tmp = path.with_suffix(".tmp")
            d.to_csv(tmp, index=False, float_format="%.17g")
            tmp.rename(path)
            print(f"{tag} chunk {c0} done ({len(seeds)} replicates)", flush=True)
    parts = sorted((out / "chunks").glob(f"{tag}-*.csv"),
                   key=lambda q: int(q.stem.rsplit("-", 1)[1]))
    parts = [q for q in parts if first <= int(q.stem.rsplit("-", 1)[1]) < stop]
    pd.concat([pd.read_csv(q) for q in parts]).to_csv(
        out / f"fits-{tag}-{first}-{stop - 1}.csv", index=False, float_format="%.17g")
    print(f"DONE {tag}", flush=True)


if __name__ == "__main__":
    main()
