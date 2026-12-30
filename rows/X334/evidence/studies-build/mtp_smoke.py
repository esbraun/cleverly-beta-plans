"""Two pilot samples per fit set, at full sample size. The second run reuses complete fit sets."""

from pilot import out, run, m, pd
from tests.studies import canonical_mtp_policy_variance as study
from unittest.mock import patch


def smoke(key, seed, i):
    phase, label = key.split("-", 1)
    if phase == "primary":
        n = study.SCENARIO_N[label]
        d = study.draw_from_seed(label, n, seed)
        rows = study._replicate((label, i, n), d)
        r = study.PRIMARY_REPLICATES
        names = study.TWINS[label][0].names
    else:
        family, _, n = next(x for x in m.FIT_SETS if x[1] == label)
        r = m.REPLICATES[label]
        d = m.draw_frame(family, label, n, seed)
        rows = m._fit((family, label, i, n, r), d)
        names = m.config_of(family, label).names
    return [
        dict(
            name=x.get("estimand", x.get("cell")),
            size=n,
            reps=r,
            lost=0,
            estimate=x["estimate"],
            se=x["std_error"],
            truth=x["truth"],
        )
        for x in rows
    ]


if __name__ == "__main__":
    table = []
    for phase, labels in [("primary", study.TWINS), ("property", m.REPLICATES)]:
        for label in labels:
            key = phase + "-" + label
            run(key, smoke, 2)
            df = pd.read_parquet(out / (key + ".parquet"))
            sec = df.groupby("rep").seconds.first().mean()
            table.append(
                dict(
                    phase=phase,
                    group=label,
                    n=df["size"].max(),
                    reps=df.reps.max(),
                    seconds=sec,
                    hours=sec * df.reps.max() / 3600,
                    lost=df.lost.sum(),
                )
            )
            pd.DataFrame(table).to_csv(out / "mtp-smoke.csv", index=False, lineterminator="\n")
