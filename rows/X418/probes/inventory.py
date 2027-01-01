def ranges(ids):
    spans=[]
    for i in ids:
        if not spans or i>spans[-1][1]+1: spans.append([i,i])
        else: spans[-1][1]=i
    return " ".join(str(a) if a==b else f"{a}-{b}" for a,b in spans) or "none"

from collections import Counter
import csv,sys
from cleverly import _inference_status as I
from cleverly import _longitudinal_floors as F
from tests.studies.clustered_panel_laws import DESIGNS_BY_NAME
from tests.studies.evidence.registry import registered,property_record_files

studies=registered()
summary=Counter()
for study in studies:
    summary["registered"]+=1
    for filename in ("summary.csv","properties.csv","equivalence.csv"):
        path=study.artifact(filename)
        if not path.exists(): continue
        with path.open() as stream:
            cols=next(csv.reader(stream),[])
            related=set(cols)&{"cautions","few_clusters","effective_clusters","poor_overlap"}
            if related: print(study.artifacts.name,filename,related,file=sys.stderr)
            summary["tables"]+=1
            summary["data lines"]+=sum(1 for line in stream)
    if any(not study.artifact(k).exists() for k in property_record_files(study)):
        summary["incomplete property data"]+=1
keys=set()
for suffix in ("designs","msm"):
    name="few_cluster_longitudinal_"+suffix
    study,=[s for s in studies if s.artifacts.name==name]
    print(name)
    groups={k:[] for k in ("red","raised","pending","below40","replay")}
    with study.artifact("point-floors.csv").open() as src:
        for line,r in enumerate(csv.DictReader(src),2):
            d=DESIGNS_BY_NAME[r["design"]].package
            k=r["package_family"],d,r["kind"]
            assert k not in keys
            keys.add(k)
            live=I.LONGITUDINAL_ESTIMAND_FLOORS[k]
            red=int(r["reds"])
            raised=r["route"]!="kept"
            pending=k in I.UNMEASURED_LONGITUDINAL_ENTRIES
            summary["red keys"]+=bool(red)
            summary["red cells"]+=red
            summary["raised"]+=raised
            summary["pending"]+=pending
            summary[live]+=1
            summary["would exceed 20"]+=int(r["floor"])>20
            summary["changed vs csv"]+=live!=int(r["floor"])
            replay=any((f,I.PanelDesign(*z),v)==k for f,z,v,_ in F.ENTRY_RAISES)
            if suffix=="msm":
                replay=any((f,I.PanelDesign(*z))==k[:2] and u[F.MODEL_KINDS.index(k[2])] is not None
                           for f,z,u in F.MODEL_ENTRY_RAISES)
            for key,flag in zip(groups,(red,raised,pending,live<40,replay)):
                if flag: groups[key].append(line)
    for key,ids in groups.items(): print(key,len(ids),ranges(ids))
assert keys==set(I.LONGITUDINAL_ESTIMAND_FLOORS)
print(summary,file=sys.stderr)
print(F.ENTRY_RAISES,file=sys.stderr)
