"""Committed few-cluster cells of point fits: lowest coverage at each cluster count (reported interval, positive cells)."""
import csv,re,glob,collections
R="/home/user/cleverly-tmle/tests/canonical/"
for f in sorted(glob.glob(R+"few_cluster*/properties.csv")+glob.glob(R+"clustered*/properties.csv")):
    if "longitudinal" in f or "ltmle" in f: continue
    b=collections.defaultdict(list)
    for a in csv.DictReader(open(f)):
        m=re.search(r"__j(\d+)",a.get("cell",""))
        if not m or a.get("role")!="positive": continue
        for k in ("all_draw_coverage","coverage","shown_coverage"):
            if a.get(k): b[int(m[1])].append((float(a[k]),a["cell"])); break
    if b:
        print(f.split("/")[-2]); 
        for lo,hi in((0,9),(10,14),(15,19),(20,29),(30,999)):
            v=[x for j in b if lo<=j<=hi for x in b[j]]
            if v: v.sort(); print("  ",lo,hi,"cells",len(v),"under .90",sum(x[0]<.9 for x in v),"under .92",sum(x[0]<.92 for x in v),"lowest",v[0][0],v[0][1][:90])
print("point estimands without learned rules, shown share >= .98"); b=collections.defaultdict(list)
for a in csv.DictReader(open(R+"few_cluster_point_estimands/properties.csv")):
    m=re.search(r"__j(\d+)__t_reference",a["cell"])
    if not m or "learned" in a["cell"] or "optimal" in a["cell"]: continue
    sh=(float(a["replicates"])-float(a["withheld_draws"] or 0))/float(a["requested_draws"])
    if sh<.98: continue
    b[int(m[1])].append((float(a["all_draw_coverage"])/sh,a["cell"]))
for j in sorted(b): v=sorted(b[j]); print(j,len(v),"under .90",sum(x[0]<.9 for x in v),"under .925",sum(x[0]<.925 for x in v),"lowest",round(v[0][0],3),v[0][1][:110])
