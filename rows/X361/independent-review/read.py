import csv,sys,collections,numpy as np
g=collections.defaultdict(list)
for f in sys.argv[1:]:
    for r in csv.reader(open(f)):
        g[tuple(r[:4])].append(r)
for k,v in sorted(g.items()):
    ok=[r for r in v if r[5]!='']
    if not ok: print(k,len(v),v[0][11]);continue
    a=np.array([[float(x) for x in r[5:12]] for r in ok]); n=len(a)
    print(k,"n",len(v),"err",len(v)-n,"cov ey0/ey1/ate %.3f %.3f %.3f"%tuple(a[:,3:6].mean(0)),"mcse %.3f"%np.sqrt(max(a[:,5].mean()*(1-a[:,5].mean()),.01)/n),"SE/SD %.3f"%(a[:,1].mean()/a[:,0].std(ddof=1)),"bias/SD %.2f"%(a[:,0].mean()/a[:,0].std(ddof=1)),"SD %.4f width %.4f"%(a[:,0].std(ddof=1),a[:,2].mean()),"supp",int(a[:,6].sum()))
