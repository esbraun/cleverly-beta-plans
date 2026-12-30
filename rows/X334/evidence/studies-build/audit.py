"""Run from tmle, audit.py cost [slugs] then audit.py fit [slugs]."""

from pilot import out, cache, np, pd, sys, time, json
from tests.studies.evidence import asymmetric_refit as r, asymmetric_audit as a, band_rerun
import traceback
from collections import defaultdict
from contextlib import contextmanager

tab = pd.read_csv(out.parent / "registered-margins.csv")
gates = pd.read_csv(out.parent / "se-length-refits.csv").set_index(["study", "group"])
slugs = "long-horizon-sdr long-horizon-categorical-ltmle long-horizon-ltmle vector-mtp hazard-multinode mtp-pricing longitudinal-repeated-ipsi longitudinal-incremental-dropout longitudinal-mtp longitudinal-sdr mtp-boundaries stochastic-categorical-ltmle weighted-ltmle weighted-ltmle-crossfit canonical-ltmle canonical-ltmle-crossfit longitudinal-repeated-crossfit".split()
orig = r._estimate_entry


def log(e, f):
    v = orig(e, f)
    v.update(
        multiple=e._several_decisions,
        flag=bool(e._flag),
        label=e.support.label,
        base=np.sqrt(e.variance),
    )
    return v


r._estimate_entry = log


@contextmanager
def timing(record):
    seeds = record.seed, record.resampling_seed
    try:
        object.__setattr__(record, "seed", 33419301)
        object.__setattr__(record, "resampling_seed", 33419302)
        yield
    finally:
        object.__setattr__(record, "seed", seeds[0])
        object.__setattr__(record, "resampling_seed", seeds[1])


def one(j, k, names, record):
    v = r.Logged(j.fit_one, j.rows_at, record.margins.alpha)(k, j.draw(k) if j.draw else None)
    if v["error"]:
        raise RuntimeError(v["trace"])
    rows = {}
    for x in v["rows"]:
        key = r._group(j.phase, x)
        if key not in names:
            continue
        e = r.match(x, v["log"], alpha=record.margins.alpha)
        rows[key] = {
            c: e.get(c)
            for c in (
                "multiple",
                "flag",
                "label",
                "base",
                "std_error",
                "shipped_lower",
                "shipped_upper",
                "psi",
                "scale",
                "acceleration",
                "curve_df",
                "shared_rows",
                "no_gap",
                "correlation",
            )
        }
        rows[key]["rep"] = int(x["replicate"])
    return rows


def work(slug, mode):
    dest = out / ("cost-" + slug + ".csv")
    if mode == "cost" and dest.exists():
        return
    record = band_rerun.record_for(slug)
    names = set(tab[tab.study == slug].group)
    groups = {g.key: g for g in a._load(record).groups if g.key in names}
    costs = []
    partial = cache / dest.name
    if mode == "cost" and partial.exists():
        costs = pd.read_csv(partial).to_dict("records")
    for j in r.capture_primary(record) + (
        r.capture_properties(record) if any(g.kind == "property" for g in groups.values()) else []
    ):
        sets = defaultdict(list)
        for k in j.keys:
            subset = tuple(sorted(j.names_of(k) & groups.keys()))
            if subset:
                sets[subset].append(k)
        for subset, keys in sets.items():
            if mode == "cost":
                if set(subset) <= {x["group"] for x in costs}:
                    continue
                try:
                    with timing(record):
                        start = time.process_time()
                        info = one(j, keys[0], subset, record)
                        sec = time.process_time() - start
                    print(
                        slug,
                        subset[0],
                        len(keys),
                        round(sec, 3),
                        round(sec * len(keys) / 3600, 3),
                        flush=True,
                    )
                    for name in subset:
                        g = groups[name]
                        gate = (
                            gates.loc[(slug, name), "gate"]
                            if (slug, name) in gates.index
                            else "unspecified"
                        )
                        ids, _, reason = a.contrast_replicates(
                            g, g.rows, alpha=record.margins.alpha, gate="se"
                        )
                        x = info.get(name, {})
                        costs.append(
                            dict(
                                study=slug,
                                group=name,
                                gate=gate,
                                keys=len(keys),
                                required=len(ids),
                                reason=reason,
                                multiple=x.get("multiple"),
                                scale=x.get("scale"),
                                label=x.get("label"),
                                seconds=sec,
                                hours=sec * len(keys) / 3600,
                            )
                        )
                    pd.DataFrame(costs).to_csv(cache / dest.name, index=False, lineterminator="\n")
                except Exception:
                    traceback.print_exc()
            else:
                costs0 = pd.read_csv(dest if dest.exists() else cache / dest.name)
                chosen = costs0[
                    (costs0.hours <= 3) & (costs0.multiple == True) & costs0.group.isin(subset)
                ]
                chosen = chosen[
                    chosen.group.map(lambda name: gates.loc[(slug, name), "refit"] != "none")
                ]
                if chosen.empty:
                    continue
                if all(x == "rejection" for x in chosen.gate):
                    screens = pd.read_csv(out.parent / "audit-groups.csv")
                    needed = screens[(screens.study == slug) & screens.group.isin(chosen.group)]
                    if len(needed) == len(chosen) and needed.smallest_factor.isna().all():
                        continue
                import os, re

                if not re.search(os.environ.get("AUDIT_INCLUDE", "."), subset[0]):
                    continue
                import hashlib

                stem = slug + "-" + hashlib.sha256(str(subset).encode()).hexdigest()[:10]
                path = cache / (stem + ".jsonl")
                done = {}
                if path.exists():
                    with path.open("rb+") as f:
                        while line := f.readline():
                            if not line.endswith(b"\n"):
                                f.truncate(f.tell() - len(line))
                                break
                            idx, v = json.loads(line)
                            done[idx] = v
                with path.open("a", newline="\n") as f:
                    for idx, k in enumerate(keys):
                        if idx in done:
                            continue
                        v = one(j, k, set(chosen.group), record)
                        f.write(json.dumps([idx, v], default=lambda x: x.item()) + "\n")
                        f.flush()
                        done[idx] = v
                for name in chosen.group:
                    df = pd.DataFrame([v[name] for v in done.values()])
                    assert set(df.rep) == set(groups[name].rows.index) and df.rep.is_unique
                    df.assign(group=name, study=slug).to_parquet(
                        out / (stem + "-" + str(subset.index(name)) + ".parquet"), index=False
                    )
                print(stem, len(done), flush=True)
    if mode == "cost":
        print(slug, "missing", groups.keys() - {x["group"] for x in costs}, flush=True)
        pd.DataFrame(costs).to_csv(dest, index=False, lineterminator="\n")


if __name__ == "__main__":
    for slug in sys.argv[2:] or slugs:
        try:
            work(slug, sys.argv[1])
        except Exception:
            traceback.print_exc()
