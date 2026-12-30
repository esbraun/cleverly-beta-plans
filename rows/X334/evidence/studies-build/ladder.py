"""Include the control rung in the SE slope. No second fit of positive cells."""

from audit import band_rerun, r, a, out, cache, one, timing, pd, np, time, sys, json
from verdicts import summarize


def run(slug):
    dest = out / ("slope-" + slug + ".csv")
    if dest.exists():
        return
    record = band_rerun.record_for(slug)
    rows = a._load(record).committed
    group = pd.read_csv(out / "readings.csv")
    name = (
        group[(group.study == slug) & group.group.str.startswith("root_n_rate/")]
        .group.item()
        .split(" ")[0]
    )
    label = name.split("/")[1].split("__")[0]
    ladder = rows[
        (rows["property"] == "root_n_and_efficiency") & rows.cell.str.startswith(label + "__n_")
    ]
    assert ladder.n.nunique() >= 3
    data = rows.copy()
    parts = []
    for cell, block in ladder.groupby("cell"):
        key = "root_n_and_efficiency/" + cell
        if block.role.iloc[0] == "control":
            path = out / ("small-" + slug + ".parquet")
            if not path.exists():
                jobs = [
                    (j, [k for k in j.keys if key in j.names_of(k)])
                    for j in r.capture_properties(record)
                ]
                [(job, keys)] = [(j, k) for j, k in jobs if k]
                tmp = cache / ("small-" + slug + ".jsonl")
                sec = tmp.with_suffix(".seconds")
                if not sec.exists():
                    with timing(record):
                        begin = time.process_time()
                        test = one(job, keys[0], {key}, record)[key]
                        cost = time.process_time() - begin
                    assert test["multiple"]
                    sec.write_text(str(cost))
                hours = float(sec.read_text()) * len(keys) / 3600
                print(slug, key, len(keys), hours, flush=True)
                if hours > 3:
                    raise ValueError("over budget")
                saved = {}
                with tmp.open("ab+") as f:
                    f.seek(0)
                    while line := f.readline():
                        if not line.endswith(b"\n"):
                            f.truncate(f.tell() - len(line))
                            break
                        i, v = json.loads(line)
                        saved[i] = v
                    for i, k in enumerate(keys):
                        if i in saved:
                            continue
                        v = one(job, k, {key}, record)[key]
                        f.write((json.dumps([i, v], default=lambda v: v.item()) + "\n").encode())
                        f.flush()
                        saved[i] = v
                d = pd.DataFrame(list(saved.values())).assign(group=key, study=slug, hours=hours)
                d.to_parquet(path, index=False)
            d = pd.read_parquet(path)
        else:
            [d] = [
                x
                for p in out.glob(slug + "-*.parquet")
                if (x := pd.read_parquet(p)).group.iloc[0] == key and x.study.iloc[0] == slug
            ]
        assert d.rep.is_unique and set(d.rep) == set(block.replicate)
        d = d.set_index("rep").loc[block.replicate]
        assert d.multiple.all() and (d.base > 0).all()
        factor = (d.std_error / d.base).to_numpy()
        data.loc[block.index, "std_error"] = block.std_error.to_numpy() * factor
        parts.append(
            dict(
                study=slug,
                group=key,
                role=block.role.iloc[0],
                refitted=len(d),
                factor=factor.mean(),
                flags=int(d.flag.sum()),
                hours=d.hours.iloc[0] if "hours" in d else None,
            )
        )
    ix = tuple(name.split("/"))
    before = summarize(record, rows).loc[ix, "passed"]
    after = summarize(record, data).loc[ix, "passed"]
    pd.DataFrame(parts).assign(slope=name, before=before, after=after).to_csv(
        dest, index=False, lineterminator="\n"
    )
    print(slug, before, after, flush=True)
    if before and not after:
        raise SystemExit("Stop")


for slug in sys.argv[1:]:
    run(slug)
