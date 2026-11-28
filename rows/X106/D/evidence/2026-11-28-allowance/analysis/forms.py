import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-28-allowance/analysis/check.py").read())
allrows=[(k,c,v,s,MARGIN if k=="traced" else FLOOR) for k,c,v,s,fl in rows]+[(k,c,v,s,MARGIN if k=="traced" else FLOOR) for k,c,v,s in chk]
D=lambda c:c.bins*(c.bins+c.width+1)
F={"ntrain":[lambda c:1.0,lambda c:g.training_rows(c)*D(c)],
   "n":[lambda c:1.0,lambda c:c.n*D(c)],
   "ntrain+n":[lambda c:1.0,lambda c:g.training_rows(c)*D(c),lambda c:c.n*D(c)],
   "ntrain+folds":[lambda c:1.0,lambda c:g.training_rows(c)*D(c),lambda c:c.n*D(c)*max(c.folds,1)/3]}
def fit(terms,sel,est):
    Aub=[];bub=[];obj=np.zeros(len(terms))
    for kind,c,v,s,fl in sel:
        if c.estimator!=est: continue
        m=MARGIN*fitting(c); x=np.array([m*t(c) for t in terms]); bare=g.predicted_bytes(c)
        Aub.append(-x); bub.append(bare-fl*v); obj+=x/v
    return linprog(obj,A_ub=Aub,b_ub=bub,bounds=[(0,None)]*len(terms)).x
for nm,terms in F.items():
    for setname,sel in (("base",[r for r in allrows if r[3] in [x[3] for x in rows]]),("base+check",allrows)):
        worst=[];over=[]
        for est in ("LTMLE","SDR"):
            x=fit(terms,sel,est)
            for kind,c,v,s,fl in allrows:
                if c.estimator!=est: continue
                p=(g.predicted_bytes(c)+MARGIN*fitting(c)*sum(xi*t(c) for xi,t in zip(x,terms)))/v
                worst.append((p/fl,s)); 
                if kind=="traced": over.append((p,s))
        w=min(worst); o=max(over)
        print("%-13s fit on %-10s worst floor ratio %.3f (%s)  max traced %.2f (%s)"%(nm,setname,w[0],w[1],o[0],o[1]))
