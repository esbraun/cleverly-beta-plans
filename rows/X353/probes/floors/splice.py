"""Section 5a: the static cells of few-cluster-longitudinal-designs with X353's standard error put into the
committed run. Run in the cleverly-tmle checkout with PYTHONPATH=. (each configuration is one file).

A draw is refitted only when some static plan has a node at which its followers all hold one value (`possible`).
The refit uses the outcome limit of the run, and gives both standard errors off one fit: as shipped, and with the
binomial part alone, which is what the run recorded. Draws past the run's last look have no committed sums: `--extend`
fits all of them (`full`)."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import argparse, math, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from joblib import Parallel, delayed
sys.path.insert(0, str(Path(__file__).resolve().parent))
from screen import D, E, K, S, former, law, shipped
from tests.unit._recorded_floor import recorded_limit

STATIC = ("static", "shift")


def frame_of(key, r):
    name, sizes, j = key
    drawn, latent = (S.STEP_LAWS[sizes], "step") if sizes in S.STEP_LAWS else (sizes, "scaled")
    return law.draw(law.DESIGNS_BY_NAME[name], j, drawn, S.draw_seed(name, sizes, j, r, K.stream_of(key)), latent=latent)


def possible(d, f):
    """The static plans of design ``d`` with a node of frame ``f`` whose followers all hold one value."""
    k, out = d.nodes, []
    for g in law.regimens(d):
        if g.kind not in STATIC:
            continue
        on, hit = np.ones(len(f), bool), False
        for t in range(1, k + 1):
            a = f[f"A{t}"].to_numpy()
            on &= np.isfinite(a) if g.kind == "shift" else a == g.level[t - 1]
            if d.censoring == "censored":
                on &= f[f"C{t}"].to_numpy() == 1
            cols = {"end": ["Y"] if t == k else [], "survival": [f"Y{t}"], "competing": [f"R{t}", f"D{t}"]}[d.outcome]
            hit |= not on.any() or any(f[c].to_numpy()[on].mean() in (0.0, 1.0) for c in cols)
            if d.outcome != "end":
                on &= sum(f[c].to_numpy() for c in cols) == 0
        if hit:
            out.append(g.name)
    return out


def old_bound_rule(result, fit_name):
    """A reader of the withholding rule of the cumulative bound that the run had (before X340): more than 5% of a scored
    node's rows clipped, or a small admitted chance with a heavy-tailed curve. A contrast takes the rule of its levels."""
    from cleverly.inference.sparse import SPARSE_INFLUENCE_THRESHOLD, influence_row
    fits, auto = S._fits_by_index(result), S.mechanism_of(fit_name) == "estimated"
    names, memo = {v: k for k, v in S._level_names(result).items()}, {}

    def heavy(name, curve):
        return influence_row(name, np.asarray(curve, float), cluster=result.data.cluster).variance_rel_sd > SPARSE_INFLUENCE_THRESHOLD

    def level(index):
        if index not in memo:
            fit = fits[index]
            admits = auto and E._admits_small(fit)
            clipped = any((x := E._clipped_prefix(fit.cumulative_unbounded, fit.cumulative, t.time, t.trained_on)).size and float(np.mean(x)) > 0.05
                          for t in fit.scored_nodes)
            name = S._level_names(result)[index]
            memo[index] = (clipped or (admits and heavy(name, result.estimates[name].influence_curve)), admits)
        return memo[index]

    def read(e, est):
        pair = [level((g, e.cause, e.horizon)) for g in (e.regimen, e.versus) if g]
        return any(x for x, _ in pair) or (any(a for _, a in pair) and heavy(e.name, est.influence_curve))

    return read


#: What the run could withhold for beside its bound rule. The other statuses came later (X340, X355) or show an interval.
RUN_TRIGGERS = {"no_cluster_variance", "out_of_range", S.ZERO_SE}


def configurations():
    """(cpu, fit, design, sizes, clusters, draws) of every configuration at or above a static entry below 40."""
    f = shipped()
    f = f[(f.ship < 40) & ~f.kind.str.contains("rule|stochastic")]
    low = f.groupby(["family", "design"]).ship.min()
    out = []
    for r in pd.read_csv(D / "property-timing.csv").itertuples():
        floor = low.get((S.family_of(r.fit), r.design))
        if floor is not None and r.clusters >= floor:
            out.append((r.cpu_seconds, r.fit, r.design, r.sizes, int(r.clusters), int(r.replicates)))
    return sorted(out, reverse=True)


def one(fit, name, sizes, clusters, first, last, path=None, every=False, full=False):
    """The static estimates of draws ``first`` to ``last - 1`` whose standard error X353 changes (or ``every`` one)."""
    warnings.simplefilter("ignore")
    key, d, start = (name, sizes, clusters), law.DESIGNS_BY_NAME[name], time.process_time()
    kinds = {g.name: g.kind for g in law.regimens(d)}
    static = {g for g, kind in kinds.items() if kind in STATIC}
    ends = {"natural"} if d.continuous else {"never", "always"}
    truths, rows, counts = S.estimand_truths(name), [], dict(scanned=0, fitted=0, lost=0)
    arms = [arm for arm, _ in S.ARMS]
    for i in range(first, last):
        frame = frame_of(key, i)
        hit = set(static) if full else set(possible(d, frame))
        counts["scanned"] += 1
        if not hit:
            continue
        keep = static if hit & ends else hit | ends
        try:
            with recorded_limit():
                result, dropped = S.fit_draw(d, frame, clusters, S.family_of(fit), S.mechanism_of(fit),
                                             exclude=tuple(g for g in kinds if g not in keep))
                counts["fitted"] += 1
                before, bound = former(result), old_bound_rule(result, fit)
                for e in S.estimands(name):
                    reads = {e.regimen, e.versus} - {None}
                    if not reads <= keep or reads & set(dropped) or not reads & hit:
                        continue
                    est = result.estimates.get(e.name)
                    est = S.compose(result, e) if est is None else est
                    was = est if est.node is None else before(e, str(e.versus) if e.versus else e.regimen)
                    if not (every or full) and float(was.plugin_std_error) == float(est.plugin_std_error):
                        continue
                    new, old = (S.readings(x, clusters) for x in (est, was))
                    a, b = new[arms[0]], old[arms[0]]
                    if a.trigger != b.trigger:
                        raise AssertionError(f"{fit} {key} {i} {e.name}: the status moved")
                    trigger = a.trigger if a.trigger in RUN_TRIGGERS else "other" if bound(e, est) else ""
                    rows.append(dict(status=str(est.inference), cell=K.stem_of(fit, name, e.name, sizes, clusters), replicate=i, truth=truths[e.name],
                                     estimate=a.psi, new=a.std_error, old=b.std_error, df=a.reference_df, trigger=trigger,
                                     iid=old[arms[1]].std_error, iid_new=new[arms[1]].std_error))
        except (MemoryError, OSError, AssertionError):
            raise
        except Exception:
            counts["lost"] += 1
    out = pd.DataFrame(rows, columns="status cell replicate truth estimate new old df trigger iid iid_new".split())
    counts["cpu"] = time.process_time() - start
    if path is None:
        return out, counts
    for k, v in counts.items():
        out.attrs[k] = v
    out.to_parquet(path.with_suffix(".tmp"))
    path.with_suffix(".tmp").replace(path)
    return path.name


def audit(cells):
    import pyarrow.compute as pc, pyarrow.parquet as pq
    parts = [pq.read_table(p, filters=pc.field("estimate_cell").isin(cells)).to_pandas() for p in sorted(D.glob("property-audit*parquet"))]
    return pd.concat(parts, ignore_index=True)


def check(configs, draws, jobs):
    """Every estimate that X353 can touch, against the audit rows of the run."""
    got = Parallel(jobs)(delayed(one)(*c[1:5], 0, draws, None, True, True) for c in configs)
    print("CPU", round(sum(c["cpu"] for _, c in got)), {k: sum(c[k] for _, c in got) for k in ("scanned", "fitted", "lost")})
    mine = pd.concat([g for g, _ in got], ignore_index=True)
    ref = audit(sorted(set(mine.cell)))
    m = mine.merge(ref, left_on=["cell", "replicate"], right_on=["estimate_cell", "replicate"], how="left", suffixes=("", "_r"))
    print("rows", len(m), "without an audit row", int(m.estimate_cell.isna().sum()), "widened", int((m.new != m.old).sum()))
    m = m[m.estimate_cell.notna()]
    ref_trigger = m.trigger_r.fillna("")
    for a, b in (("estimate", "estimate_r"), ("old", "std_error"), ("iid", "iid_std_error"), ("df", "reference_df")):
        gap = (m[a] - m[b]).abs()
        print(a, "unequal", int(((m[a] != m[b]) & ~(m[a].isna() & m[b].isna())).sum()), "largest", gap.max())
    print("trigger", pd.crosstab(m.trigger, ref_trigger).to_string())
    bad = m[((m.trigger == "") != (ref_trigger == "")) | ((ref_trigger == "") & (m.df != m.reference_df))]
    print("shown sets or degrees of freedom unequal", len(bad)); print(bad[["cell", "replicate", "status", "trigger", "trigger_r", "df", "reference_df"]].head(12).to_string())
    print("iid moved", int((m.iid != m.iid_new).sum()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path); p.add_argument("--shard", default="1/1"); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--check", type=int, default=0, help="compare this many draws with the audit rows"); p.add_argument("--limit", type=int)
    p.add_argument("--extend", type=Path, help="table fit,design,sizes,clusters,first,last of looks that the run did not reach")
    a = p.parse_args()
    i, k = map(int, a.shard.split("/"))
    todo = configurations()[i - 1 :: k]
    if a.check:
        rng = np.random.default_rng(353)
        return check([todo[x] for x in rng.permutation(len(todo))[: a.limit]], a.check, a.jobs)
    a.output.mkdir(parents=True, exist_ok=True)
    jobs = []
    for _, fit, name, sizes, clusters, draws in todo[: a.limit]:
        for first in range(0, draws, 1000):
            path = a.output / f"{fit}-{name}-{sizes}-{clusters}-{first}.parquet"
            if not path.exists():
                jobs.append(delayed(one)(fit, name, sizes, clusters, first, min(first + 1000, draws), path))
    if a.extend:
        more = [r for r in pd.read_csv(a.extend).itertuples()][i - 1 :: k]
        jobs = [delayed(one)(r.fit, r.design, r.sizes, r.clusters, first, min(first + 250, r.last), path, False, True)
                for r in more for first in range(r.first, r.last, 250)
                if not (path := a.output / f"{r.fit}-{r.design}-{r.sizes}-{r.clusters}-{first}-full.parquet").exists()]
    start = time.time()
    print(len(jobs), "parts", flush=True)
    for n, done in enumerate(Parallel(a.jobs, return_as="generator_unordered")(jobs), 1):
        if n % 50 == 0 or n == len(jobs):
            print(n, "of", len(jobs), done, round((time.time() - start) / 60, 1), "min", flush=True)


if __name__ == "__main__":
    main()
