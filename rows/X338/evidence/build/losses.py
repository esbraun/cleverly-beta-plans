"""Emit every loss by ID for the two paired study checkpoints."""

from pathlib import Path
import sys, json, csv
import cleverly
from tests.studies import _msm_cumulative_bound_law as law

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
folder = Path(sys.argv[1])
with Path(__file__).with_name("pinned-losses.csv").open("w", newline="") as sink:
    writer = csv.writer(sink, lineterminator="\n")
    writer.writerow(["stream", "id", "side", "name", "R", "H"])
    for key in law.STREAMS:
        total = losses = 0
        for index in range(20):
            stem = folder / f"{key}-{index}"
            old = json.loads(stem.with_suffix(".json").read_text())
            now = json.loads(stem.with_suffix(".changed").read_text())
            for side in old:
                for name, ref in old[side].items():
                    row = now[side]["values"][name]
                    total += 1
                    if ref[1] and row["public"] is None:
                        assert row["R"] < 0.95 and row["H"] >= 0.65
                        writer.writerow([key, index, side, name, row["R"], row["H"]])
                        losses += 1
        print(key, total, losses)


if len(sys.argv) > 2:
    import sqlite3

    conn = sqlite3.connect(Path(sys.argv[2]) / "ledger.sqlite")
    for family, i, left, right in conn.execute("""SELECT c.family,c.number,c.data,b.data
        FROM jobs c JOIN jobs b ON b.family=c.family AND c.number=b.number
        WHERE c.side='change' AND b.side='base'"""):
        request=json.loads(left)["job"]
        before,after=json.loads(right)["fits"],json.loads(left)["fits"]
        if len(before)!=len(after):
            print("attempt counts",family,i,request,len(before),len(after))
        for j, (old, new) in enumerate(zip(before,after,strict=False)):
            for name, r in new["terms"].items():
                if old["terms"][name]["public"] and not r["public"]:
                    shared = [
                        k
                        for k, (ratio, h, status) in new["matched"][name].items()
                        if status == "truncated_cumulative_plugin" and ratio < 0.95 and h >= 0.65
                    ]
                    print(family, i, request,j, name, r["ratio"], r["reach"], "shared", shared)
