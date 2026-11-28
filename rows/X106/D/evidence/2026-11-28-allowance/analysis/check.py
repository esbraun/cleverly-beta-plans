exec(open("/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-28-allowance/analysis/lp2.py").read())
def pred(c,K=None,a=None,Xf=X,fit=fitting):
    K0,a0=out[c.estimator]; K=K0 if K is None else K; a=a0 if a is None else a
    return g.predicted_bytes(c)+MARGIN*fit(c)*(K+a*Xf(c))
for kind,c,v,s,fl in rows:
    if c.estimator=="LTMLE" and pred(c)/v<fl*1.001: print("LTMLE binds:",kind,c.n,c.bins,s)
print("--- check cells (frozen constants)")
chk=[]
for f in sorted(glob.glob(A+"c*.json")):
    r=json.load(open(f)); c=fc(r["counts"]); v=r["peak"] if r["mode"]=="traced" else r["rise"]
    chk.append((r["mode"],c,v,r["id"]))
for f in glob.glob(G+"heldout-case-*.jsonl"):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"])
        if not(c.n_times==2 and c.folds==3): chk.append(("traced",c,r["peak"],"h1127 T%d F%d b%d"%(c.n_times,c.folds,c.bins)))
for f in glob.glob(G+"rss-?.jsonl"):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"])
        if not(c.n_times==2 and c.folds==3 and c.jobs==1): chk.append(("rss",c,r["rise"],"rss1126 T%d F%d b%d j%d"%(c.n_times,c.folds,c.bins,c.jobs)))
for kind,c,v,s in chk:
    fl=MARGIN if kind=="traced" else FLOOR; p=pred(c)/v
    print("  %-6s %-34s %.3f %s"%(kind,s,p,"FAIL" if p<fl else ("OVER" if kind=="traced" and p>3.5 else "")))
