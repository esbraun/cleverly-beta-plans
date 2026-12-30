"""Check both paths of the saved driver smoke using no new fits."""

from pilot import json, pd, cache, out
from tests.studies.x334_fits import RECORDS, cells, c, h, m, mp
from tests.studies.x334_gates import summarize
from tests.studies.x334_driver import SHARDS
from dataclasses import replace
import traceback


def main():
    table = []
    for slug in RECORDS:
        groups = {}
        for x in cells(slug):
            path = cache / "smoke" / slug / "smoke" / (x.key + ".jsonl")
            if path.exists():
                a = [json.loads(l) for l in path.read_text().splitlines()]
                assert len(a) == 2 and all(r["data"] is not None for r in a)
                sec = sum(r["seconds"] for r in a) / 2
                groups[replace(x, count=2)] = [r["data"] for r in a]
                for r in a:
                    for d in r["data"][2]:
                        if d.get("parts") == False:
                            print("MISMATCH", x.key, d)
            else:
                assert slug == m.STUDY.slug
                d = pd.read_csv(out / "mtp-smoke.csv")
                sec = d.loc[
                    (d.phase == ("primary" if x.family == "primary" else "property"))
                    & (d.group == x.label),
                    "seconds",
                ].item()
                # Exercise the inherited summary on the old smoke records, without any new draw.
                phase = "primary" if x.family == "primary" else "property"
                a = pd.read_parquet(out / (phase + "-" + x.label + ".parquet"))
                values = []
                for rep, frame in a.groupby("rep"):
                    if phase == "primary":
                        base = [
                            m._row(
                                x.label
                                if j < len(m.TWINS[x.label][1])
                                else m.policy_scenario(x.label),
                                rep,
                                x.n,
                                row.name,
                                row.truth,
                                row.estimate,
                                row.se,
                            )
                            for j, row in enumerate(frame.itertuples())
                        ]
                    else:
                        roles = mp.own_cells(x.family, x.label)
                        base = [
                            mp._row(
                                x.family,
                                row.name,
                                roles[row.name],
                                rep,
                                x.n,
                                2,
                                row.truth,
                                row.estimate,
                                row.se,
                            )
                            for row in frame.itertuples()
                        ]
                    values.append((base, base, []))
                groups[replace(x, count=2)] = values
            table.append(
                dict(
                    study=slug,
                    group=x.key,
                    draws=x.count,
                    seconds=sec,
                    hours=sec * x.count / 3600,
                    shards=SHARDS[slug],
                    hours_per_shard=sec * x.count / 3600 / SHARDS[slug],
                )
            )
            pd.DataFrame(table).to_csv(out / "costs.csv", index=False, lineterminator="\n")
        assert len(groups) > 0
        try:
            artifacts = summarize(groups)
            print(slug, len(artifacts["gates.csv"]))
        except Exception:
            traceback.print_exc()
    print(pd.DataFrame(table).groupby("study")[["hours", "hours_per_shard"]].sum())


if __name__ == "__main__":
    main()
