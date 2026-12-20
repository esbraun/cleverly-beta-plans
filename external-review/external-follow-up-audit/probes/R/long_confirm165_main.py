"""One fixed 4R tail draw using the original conditional generator and fit."""
from collections import Counter
import gzip
import json

import long_sampling as pilot
from long_confirm165_worker import CELLS, OUT, STEP
from long_sampling_main import attempts, validate
from long_sampling_transport import AUDIT, BLOBS, check, log, run

# The original driver is reused only for attempt generation and validation.
# stamp() validates these immutable inputs before each command, including verification.
PRIOR = {
    "R-long-sampling.md": "eabc951264d3d6274734b3367594d47228dacbff",
    "briefs/R-long-sampling-pilot.md": "ecdbfc9e4c3257019e3ef34cf1b95ecc35faddc9",
    "briefs/R-long-sampling-x165.md": "4a92bbc46d632c67b3c3ae03a97de8354dbbe8b7",
    "probes/R/long_sampling_main.py": "30f731b1609f6683ad0bea6370a22559ad84b422",
    "probes/R/long_sampling_transport.py": "0bbe7bff1501d0a41062692991abb1345b19de09",
    "probes/R/long_sampling_worker.py": "ebc66853b593c8a4e04ab70758009ce3e0c11d38",
    "probes/R/long_sampling_read165.py": "538ee09c5f51217151d661ee8cf16297b696b04c",
    "runs/R-long-x165/read165.jsonl": "9ea7d235f6eb830459466c6943e0215527245e59",
    "runs/R-long-x165/read165.status": "573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    "runs/R-long-x165/main/tail/00008.json.gz": "252b0a793c267af8af3ad79e7c3e36c69535cb6f",
    "runs/R-long-x165/main/tail/00027.json.gz": "35104469f242733c785d90ded6e0994b64a2e71d",
}
FILES = ("briefs/R-long-confirm165.md", "probes/R/long_confirm165_worker.py",
         "probes/R/long_confirm165_main.py", "probes/R/long_confirm165_read.py")


def check_trigger():
    folder = AUDIT/"runs/R-long-x165"
    check((folder/"read165.status").read_text().strip()=="0", "first readout failed")
    first = [json.loads(line) for line in (folder/"read165.jsonl").read_bytes().splitlines()]
    targets = ["blip[A1:1:intercept]", "blip[A2:1:A1]"]
    check(first[0]["worker"]=="89e12e53d3abb79a8ae1d79d8271e8552b6fa438"
          and first[-1]["event"]=="complete" and first[-1]["attempts"]==10200
          and first[-1]["confirmation_review"]==[dict(cell="tail", targets=targets,
              attempts=16000, data_seed=35700000, fit_seed=36700000, bootstrap_seed=37700000)]
          and first[-1]["control_failures_by_distinct_mask"]=={}, "wrong confirmation")
    for i in (406, 1372):
        path = folder/"main"/"tail"/f"{i//50:05d}.json.gz"
        row = json.loads(gzip.decompress(path.read_bytes()))["rows"][i%50]
        check(row["case"]=="tail" and row["seed"]==30700000+i
              and row["fit_seed"]==31700000+i and row["k"]==row["counts"][2]==6
              and row["refusal"]=="DataError" and "estimates" not in row
              and "all fall in fold 4" in row["message"]
              and "node 2 (A2) no row with A1 != 0 takes the level(s) 0" in row["message"],
              "first-look split refusal")


def summarize(cell,rows,truth):
    from scipy.stats import binomtest
    check(len(rows)==CELLS[cell][0],"incomplete inventory")
    holds = []
    if cell=="tail":
        k = sum(r["k"]==6 for r in rows)
        p = truth["conditional_k6"]
        observed = binomtest(k,len(rows),p,alternative="two-sided").pvalue
        stuck = binomtest(len(rows),len(rows),p,alternative="two-sided").pvalue
        log("sampler",cell=cell,total=len(rows),six=k,expected=p,
            exact_p=observed,stuck_p=stuck,below_six=sum(r["k"]<6 for r in rows))
        if observed<=.001 or stuck>.001 or any(r["k"]<6 for r in rows):
            holds.append("tail sampler")
    refusals, warning_counts, flags = Counter(), Counter(), Counter()
    states = {k:Counter() for k in pilot.SN_KEYS}
    for r in rows:
        warning_counts.update(r["warnings"])
        if "refusal" in r:
            if (r["refusal"]=="DataError" and "node 2 (A2)" in r["message"]
                    and "A1" in r["message"] and r["information"]<5
                    and ("not identified" if r["k"]==0 else "too weakly identified") in r["message"]):
                refusals["missing" if r["k"]==0 else "floor"]+=1
            else:
                refusals[r["refusal"]]+=1
                flags["review refusal"]+=1
            continue
        if r["information"]<5 or r["k"]<6:
            flags["below floor accepted"]+=1
        for name,e in r["estimates"].items():
            states[name][e["label"]+"/"+e["status"]+("/issued" if e["issued"] else "/withheld")]+=1
            if not (e["label"]=="supported" and e["row"]=="G42.two_nodes" and
                    e["status"]=="influence_curve" and e["issued"]):
                flags["review reporting"]+=1
    log("inventory",cell=cell,total=len(rows),refusals=refusals,states=states,
        warning_events=warning_counts,flags=flags,holds=holds,
        review_required=bool(holds or flags),performance="deferred until global reconciliation")


if __name__=="__main__":
    check_trigger()
    BLOBS.update(PRIOR)
    run(OUT,CELLS,STEP,FILES,attempts,validate,summarize)
