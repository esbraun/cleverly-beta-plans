import json,sys,glob,collections
import numpy as np
recs=collections.defaultdict(dict)
for fn in sys.argv[1:]:
    for l in open(fn):
        r=json.loads(l); recs[r["draw"]][r["variant"]]=r
vs=sorted({v for d in recs.values() for v in d})
print(len(recs),"draws")
for v in vs:
    g=np.array([recs[d][v]["gap"] for d in recs if v in recs[d]])
    thin=sum(1 for d in recs if v in recs[d] and min(recs[d][v]["top_rows"],recs[d][v]["bottom_rows"])<20)
    mr=np.array([recs[d][v]["max_ratio_rel"] for d in recs if v in recs[d]])
    print(v,"n",g.size,"exceed>0.10",int((g>0.10).sum()),"mean %.4f med %.4f q95 %.4f max %.4f"%(g.mean(),np.median(g),np.quantile(g,.95),g.max()),
          "thin-end",thin,"maxratio med %.3f min %.3f"%(np.median(mr),mr.min()))
ch=[(d,recs[d][vs[0]]["gap"],recs[d][vs[1]]["gap"],recs[d][vs[0]]["top_rows"],recs[d][vs[1]]["top_rows"]) for d in sorted(recs) if len(recs[d])==2 and recs[d][vs[0]]["gap"]!=recs[d][vs[1]]["gap"]]
print("changed draws",len(ch))
for c in ch: print(c)
