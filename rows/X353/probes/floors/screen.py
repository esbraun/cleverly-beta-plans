"""Step A of plan section 5a: refit the run's first draws and read each standard error twice.

    python screen.py --output D --shard I/K [--jobs 4] [--draws 100] [--limit N]

Run it from a cleverly-tmle checkout that holds the study's committed rows, with PYTHONPATH=. Each
configuration is one parquet file in D, so a rerun resumes.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import argparse, dataclasses, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from cleverly import _longitudinal_floors as L
from cleverly.longitudinal import estimator as E
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as S
from tests.studies import few_cluster_longitudinal_looks as K

D = Path("tests/canonical/few_cluster_longitudinal_designs")


def shipped():
    f = pd.read_csv(D / "point-floors.csv")
    up = {(fam, f"k{d[0]}_l{'c' if d[1] == 'continuous' else d[1]}_{d[2]}_{d[3]}", k): v
          for fam, d, k, v in L.ENTRY_RAISES}
    f["ship"] = [up.get((a, b, c), v) for a, b, c, v in zip(f.family, f.design, f.kind, f.floor)]
    return f


def configurations():
    """(cost, fit, design, sizes, clusters) of every configuration at or above a shipped floor."""
    f = shipped()
    low = f[f.ship < 40].groupby(["family", "design"]).ship.min()
    t = pd.read_csv(D / "property-timing.csv")
    out = []
    for r in t.itertuples():
        floor = low.get((S.family_of(r.fit), r.design))
        if floor is not None and r.clusters >= floor:
            out.append((r.cpu_seconds / r.replicates, r.fit, r.design, r.sizes, int(r.clusters)))
    return sorted(out, reverse=True)


def former(result):
    """A function that returns an estimate of ``result`` with the supplement's binomial part alone,
    from the package's own builder on the same fits."""
    made = {}

    def binomial(*args, **kwargs):
        out = ship(*args, **kwargs)
        return None if out is None else dataclasses.replace(out, loadings=out.decision)

    ship = E.boundary_loadings

    def read(e, reference):
        if reference not in made:
            args, kwargs = getattr(result, S.COMPOSITION)
            spec = next(f.regimen for f in args[1].values() if f.regimen.label == reference)
            E.boundary_loadings = binomial
            try:
                made[reference] = E._estimates(*args[:3], spec, *args[4:], **kwargs)
            finally:
                E.boundary_loadings = ship
        return made[reference].estimates[e.name]

    return read


def one(fit, name, sizes, clusters, draws, left, path):
    warnings.simplefilter("ignore")
    key = (name, sizes, clusters)
    design = law.DESIGNS_BY_NAME[name]
    drawn, latent = (S.STEP_LAWS[sizes], "step") if sizes in S.STEP_LAWS else (sizes, "scaled")
    truths, rows, start = S.estimand_truths(name), [], time.process_time()
    for i in range(draws):
        frame = law.draw(design, clusters, drawn, S.draw_seed(name, sizes, clusters, i, K.stream_of(key)), latent=latent)
        try:
            result, dropped = S.fit_draw(design, frame, clusters, S.family_of(fit), S.mechanism_of(fit), exclude=left)
        except (MemoryError, OSError):
            raise
        except Exception as error:
            rows.append(dict(estimand="", replicate=i, lost=f"{type(error).__name__}: {error}"[:120]))
            continue
        before = former(result)
        for e in S.estimands(name):
            if {e.regimen, e.versus} & {*dropped, *left}:
                continue
            est = result.estimates.get(e.name)
            est = S.compose(result, e) if est is None else est
            was = est if est.node is None else before(e, str(e.versus) if e.versus else e.regimen)
            lo, hi = est.plugin_interval
            low, high = was.plugin_interval
            rows.append(dict(
                estimand=e.name, replicate=i, kind=e.kind, flagged=est.node is not None, psi=float(est.psi),
                shown=bool(est.supplies_inference), was_shown=bool(was.supplies_inference),
                se=float(est.plugin_std_error), old=float(was.plugin_std_error),
                covered=bool(lo <= truths[e.name] <= hi), was_covered=bool(low <= truths[e.name] <= high), lost=""))
    out = pd.DataFrame(rows).assign(fit=fit, design=name, sizes=sizes, clusters=clusters)
    out.attrs = {}
    out["cpu"] = time.process_time() - start
    out.to_parquet(path.with_suffix(".tmp")); path.with_suffix(".tmp").replace(path)
    return path.name


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True); p.add_argument("--shard", default="1/1")
    p.add_argument("--jobs", type=int, default=4); p.add_argument("--draws", type=int, default=100)
    p.add_argument("--limit", type=int)
    a = p.parse_args(); i, k = map(int, a.shard.split("/")); a.output.mkdir(parents=True, exist_ok=True)
    spec = S.S_L2
    from tests.studies.few_cluster_longitudinal_record import gates_path
    gates = K.gates_of(pd.read_csv(gates_path(spec), low_memory=False), spec)
    todo = configurations()[i - 1 :: k][: a.limit]
    print(len(todo), "configurations,", round(sum(c[0] for c in todo) * a.draws / 3600, 2), "CPU-hours", flush=True)
    jobs = []
    for _, fit, name, sizes, clusters in todo:
        path = a.output / f"{fit}-{name}-{sizes}-{clusters}.parquet"
        if not path.exists():
            left = K.excluded((name, sizes, clusters), spec, gates).get(fit, ())
            jobs.append(delayed(one)(fit, name, sizes, clusters, a.draws, left, path))
    start = time.time()
    for n, done in enumerate(Parallel(a.jobs, return_as="generator_unordered")(jobs), 1):
        if n % 20 == 0 or n == len(jobs):
            print(n, "of", len(jobs), done, round((time.time() - start) / 60, 1), "min", flush=True)


if __name__ == "__main__":
    main()
