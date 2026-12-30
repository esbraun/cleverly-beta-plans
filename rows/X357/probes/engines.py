"""Check the label on the same stay laws, tilting at the first node for IPSI."""

from repro import one, Path, csv, sys, pd

path = Path(__file__).with_name("engines.csv")
done = set()
if path.exists():
    d = pd.read_csv(path)
    done = set(zip(d.engine, d.seed))
for seed in range(4300000, 4300000 + int(sys.argv[1])):
    for engine in ("iterated_mean", "sdr", "ipsi"):
        if (engine, seed) in done:
            continue
        try:
            rows, r, w = one(seed, engine=engine)
        except Exception as err:
            print(engine, seed, type(err).__name__, str(err)[:200], flush=True)
            if (
                "no unit" in str(err)
                or "only one class" in str(err)
                or "one value" in str(err)
            ):
                continue
            raise
        for row in rows:
            row.update(engine=engine)
        if seed == 4300000:
            print(
                engine,
                rows[0],
                r.estimates["risk_regimen[stay @ t=1]"].support.reason[:175],
                flush=True,
            )
        with path.open("a", newline="") as stream:
            writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
            if stream.tell() == 0:
                writer.writeheader()
            writer.writerows(rows)
