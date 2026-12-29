"""The refits of plan section 5: which registered contrasts take the new interval, and what moves.

Run from the root of a full cleverly-tmle checkout at the row's head, with one thread per process:

    python contrast_refits.py scan  --lists EVIDENCE --output OUT --jobs J [STUDY ...]
    python contrast_refits.py plan  --lists EVIDENCE --output OUT
    python contrast_refits.py full  --lists EVIDENCE --output OUT --jobs J [STUDY ...]

`scan` refits replicates 0 to 19 of every listed group. `plan` reads the scans: it writes
OUT/full.csv, the groups that take the new rule and have a gate that can turn, and prints the
projected cost. `full` refits all replicates of those groups. EVIDENCE holds audit-groups.csv,
se-length-refits.csv and low-r-overlap.csv. A finished study is skipped, so a stopped run goes on.
"""

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
SCAN = 20


def listed(lists):
    audit = pd.read_csv(lists / "audit-groups.csv")
    wide = pd.read_csv(lists / "se-length-refits.csv")
    low = pd.read_csv(lists / "low-r-overlap.csv")
    names = pd.concat([d[["study", "group"]] for d in (audit, wide, low)]).drop_duplicates()
    turn = audit.loc[audit.smallest_factor.notna(), ["study", "group"]]
    se = wide.loc[wide.refit != "none", ["study", "group"]]
    need = pd.concat([turn.assign(why="verdict"), se.assign(why="se")])
    return names, need.groupby(["study", "group"]).why.agg("+".join).reset_index()


def refit(slug, selected, jobs, output):
    from tests.studies.evidence import asymmetric_refit as r

    return r.run_study(slug, stage="scope", jobs=jobs, cache=None, output=output, selected=selected)


def takes_new_rule(rows):
    """The groups of one scan, with the share of replicates on the new rule and with an added part."""
    out = []
    for group, d in rows.groupby("group"):
        out.append(
            dict(
                group=group,
                replicates=len(d),
                new_rule=float((d.scale == "skew_t").mean()),
                shared=float(d.shared_rows.eq(True).mean()),
                unknown=float(d.shared_rows.isna().mean()),
                added=float((d.added_variance > 0).mean()),
                median_correlation=d.correlation.median(),
                replay_mismatch=int((d.replay == "mismatch").sum()),
            )
        )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("scan", "plan", "full"))
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--lists", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=1)
    a = parser.parse_args()
    names, need = listed(a.lists)
    scans, fulls = a.output / "scan", a.output / "full"
    if a.stage == "plan":
        table, cost = [], 0.0
        for path in sorted(scans.glob("*/contrast.csv*")):
            slug = path.parent.name
            capture = json.loads(next(path.parent.glob("*.json")).read_text())["scope"]
            rows = pd.DataFrame(takes_new_rule(pd.read_csv(path))).assign(study=slug)
            table.append(rows)
            print(slug, len(rows), "groups,", int((rows.new_rule > 0).sum()), "on the new rule", flush=True)
            chosen = rows.merge(need[need.study == slug], on=["study", "group"])
            if (chosen.new_rule > 0).any():
                from tests.studies.evidence import band_rerun

                per_key = capture["seconds_fit"] * capture["jobs"] / max(1, capture["keys_fitted"])
                share = min(1.0, chosen.loc[chosen.new_rule > 0].shape[0] / len(rows))
                reps = band_rerun.record_for(slug).replicates
                cost += per_key * share * capture["keys_fitted"] / SCAN * reps / 3600
        table = pd.concat(table)
        table.to_csv(a.output / "scan.csv", index=False)
        full = table[table.new_rule > 0].merge(need, on=["study", "group"])
        full.to_csv(a.output / "full.csv", index=False)
        print(len(table), "groups scanned,", int((table.new_rule > 0).sum()), "on the new rule,",
              len(full), "to refit in full, in", full.study.nunique(), "studies")
        print(f"projected CPU-hours of the full refits, roughly: {cost:.1f}")
        return 0
    if a.stage == "scan":
        wanted, keys, output = names, set(range(SCAN)), scans
    else:
        wanted, keys, output = pd.read_csv(a.output / "full.csv"), set(range(100_000)), fulls
    status = 0
    for slug, groups in wanted.groupby("study").group:
        if a.studies and slug not in a.studies:
            continue
        if list((output / slug).glob("contrast.csv*")):
            print(slug, "done before", flush=True)
            continue
        started = time.time()
        try:
            summary = refit(slug, dict.fromkeys(groups, keys), a.jobs, output)
        except Exception:
            print(slug, "CRASH\n" + traceback.format_exc(), flush=True)
            status = 1
            continue
        print(json.dumps(dict(summary, wall=round(time.time() - started, 1)), sort_keys=True), flush=True)
        status = status or int(bool(summary["failed_keys"]))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
