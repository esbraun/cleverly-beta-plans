"""Map committed split cells to real study writers. Fresh small smoke, no verdicts."""
import csv
from pathlib import Path
from time import process_time
from types import SimpleNamespace
from tests.studies import longitudinal_repeated_crossfit_properties as p
from view import view

start=process_time()
with Path(__file__).with_name("screen.csv").open() as f:
    inventory=list(csv.DictReader(f))
candidates=[s for s in inventory if s["possible_readers"] and s["possible_readers"]!="structural_nested_mean_repeated_properties"]
print(len(candidates),"candidate studies",sum(int(s["available_rows"]) for s in candidates),"rows")
print("explicit changed fields",sum(int(s["check_fields"])>0 for s in inventory),"studies")
with (p.STUDY.artifacts/"properties.csv").open() as f:
    rows=[r for r in csv.DictReader(f) if r["cell"].endswith(("__draw_0","__single_draw","__second_draw_control"))]
assert sum(r["property"]=="single_draw_reading" for r in rows)==sum(int(s["single_draw_reading"]) for s in inventory)
n=1000
moved=broken=checked=0
for i,scenario in enumerate(p.study.SCENARIO_LAW):
    frame=p.study.sample(p.study.SCENARIO_LAW[scenario],n,40310+i)
    fit=p.study.fit_scenario(scenario,frame)
    new=SimpleNamespace(_repeats=fit.repeats,repeats=tuple(SimpleNamespace(estimates=view(r)) for r in fit.repeats))
    for r in rows:
        label,arm=r["cell"].split("__")
        if arm=="single_draw":
            owner,name="law_s",p.study.s_contrast(int(label[1:]))
        else:
            _,owner,name=(p.STABILITY if arm==p.CONTROL_ARM else p.CALIBRATION)[label]
        if owner!=scenario:
            continue
        def read(records):
            return p.replicate_row(property_name=r["property"],cell=r["cell"],role=r["role"],
                replicate=0,n=n,requested=int(r["replicates"]),truth=(p.study.I_TRUTH if scenario=="law_i" else p.study.TRUTHS[scenario])[name],
                estimate=records[int(arm==p.CONTROL_ARM)].estimates[name],alpha=p.STUDY.margins.alpha)
        before=read(fit.repeats)
        moved+=int(before!=read(new._repeats))
        checked+=1
        try:
            read(new.repeats)
        except AttributeError:
            broken+=1
    print(scenario,checked,moved,broken)
    del fit,new
print("cpu",process_time()-start)
assert checked==broken==len(rows) and moved==0
