"""Run at workspace root. Count reader slots, not independent fits."""
from pathlib import Path
from collections import Counter
import re,csv
here=Path(__file__).parent
base=Path("tmle/tests/canonical")
def read(p):
    with p.open(encoding="utf8") as f:
        yield from csv.DictReader(f)
# Directory, primary scenarios, property prefixes, planning CPU seconds for one ID
cases=[
 ("blip_projection",".",".",5),
 ("blip_projection_ladder",".",".",5),
 ("projection_thin_cells","blip|ltmle|competing|hazard","blip|ltmle|competing|hazard|rows_sdr|regimen_gap",1),
 ("replicate_thin_projections","ltmle","ltmle",1),
 ("working_model_few_events",".","^(blip|ltmle|survival|hazard|sdr|competing|dose_spread|cost_12|average|loss_)",2),
 ("hazard_msm",".",".",4),
 ("hazard_multinode","^msm","^msm",4),
 ("ltmle_msm",".",".",1),
 ("lmtp_ltmle_msm",".",".",2),
 ("longitudinal_sdr","^$","^msm",2),
 ("longitudinal_mtp","^$","^msm",2),
 ("stochastic_categorical_ltmle","^$","^msm",2),
 ("longitudinal_repeated_crossfit","law_m","^m_",6),
 ("long_horizon_ltmle","msm","^msm",90),
 ("in_sample_design_width_longitudinal","^$","^msm",2),
 ("default_bands","^$","^longitudinal_msm",1)]
lines=["# Registered reader inventory","","From summary.csv (distinct cleverly scenarios) and properties.csv (each property and cell, including controls). P and Q count primary scenario and property rows respectively. The distribution is rows × recorded replicates. IDs may overlap, include constructed statistics or require several fits and retries. Use actual requested IDs upstream of a summary, including failures. Seconds are planning allowances per reader ID for one build, not measured timings. Budget columns price 20 IDs per row and all recorded slots, one build, before reuse.", "", "|Directory|P|Primary|Q|Property|s|20 CPU h|All CPU h|","|---|---:|---|---:|---|---:|---:|---:|"]
seconds=total=ids=allids=remaining=priced=0
def fmt(a):
    return ", ".join(f"{v} × {k}" for k,v in sorted(Counter(a).items())) or "—"
for name,pa,qa,t in cases:
    p=base/name
    a=list({i["scenario"]:int(i["replicates"]) for i in read(p/"summary.csv") if i["implementation"].startswith("cleverly") and re.search(pa,i["scenario"])}.values())
    b=[int(i["replicates"]) for i in read(p/"properties.csv") if re.search(qa,i["cell"])]
    plan={
        "replicate_thin_projections": "^$",
        "projection_thin_cells": "^blip_censored",
        "working_model_few_events": "^(loss_nodes|loss_confounded|hazard_dose|hazard_causes)"
    }.get(name)
    if plan:
        kept=sum(int(i["replicates"]) for i in read(p/"properties.csv") if re.search(plan,i["cell"]))
        if name=="projection_thin_cells":
            kept+=2000
    else:
        kept=sum(a+b)
    remaining+=kept
    priced+=t*kept
    count=sum(min(20,r) for r in a+b)
    ids+=count
    allids+=sum(a+b)
    seconds+=count*t
    total+=sum(a+b)*t
    lines.append(f"|{name}|{len(a)}|{fmt(a)}|{len(b)}|{fmt(b)}|{t}|{count*t/3600:.2f}|{sum(a+b)*t/3600:.1f}|")
lines+=["",f"First {ids:,} slots, {seconds/3600:.2f} CPU h. Full ledger {allids:,} slots, {total/3600:.1f} CPU h. These are workload scenarios, not bounds.","",f"If the three known-design exclusions in the plan are verified, {remaining:,} slots remain, {priced/3600:.1f} CPU h on one build, {priced/1800:.1f} on two before reuse. These counts still include multiple readings per fit.", "", "## X54","","|Phase|Mechanism|Configurations|Timed draws|CPU h|10 IDs per configuration, CPU h|","|---|---|---:|---:|---:|---:|"]
for phase in ("registered","l3-rerun","l3-rerun2"):
    path=base/"few_cluster_longitudinal_msm/property-timing.csv" if phase=="registered" else here.parents[1]/"X54/diag"/phase/"timing.csv"
    rows=[i for i in read(path) if float(i.get("share",1))>0]
    for mech in ("known","estimated"):
        a=[i for i in rows if mech in i["fit"]]
        sec=sum(float(i["cpu_seconds"]) for i in a)
        small=sum(10*float(i["cpu_seconds"])/int(i["replicates"]) for i in a)
        lines.append(f"|{phase}|{mech}|{len(a)}|{sum(int(i['replicates']) for i in a):,}|{sec/3600:.1f}|{small/3600:.2f}|")
lines+=["","Only registered uses property-run timings. Follow-up rows are positive allocations with pilot times. Never use those timed draws as completed reruns."]
print(*lines,sep="\n")
(here/"readers.md").write_text("\n".join(lines)+"\n", encoding="utf8",newline="\n")
