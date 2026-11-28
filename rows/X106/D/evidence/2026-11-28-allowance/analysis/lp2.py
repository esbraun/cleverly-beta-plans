exec(open("/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-28-allowance/analysis/lp.py").read().split("Aub=[]")[0])
out={}
for est in ("LTMLE","SDR"):
    Aub=[];bub=[];obj=np.zeros(2)
    for kind,c,v,s,fl in rows:
        if c.estimator!=est: continue
        bare=g.predicted_bytes(c); m=MARGIN*fitting(c)
        x=np.array([m,m*X(c)]); Aub.append(-x); bub.append(bare-fl*v); obj+=x/v
    K,a=linprog(obj,A_ub=Aub,b_ub=bub,bounds=[(0,None)]*2).x
    out[est]=(K,a)
    rs=[(kind,(g.predicted_bytes(c)+MARGIN*fitting(c)*(K+a*X(c)))/v) for kind,c,v,s,fl in rows if c.estimator==est]
    print(est,"K=%.4g a=%.3f"%(K,a),"traced %.2f-%.2f"%(min(r for k,r in rs if k=="traced"),max(r for k,r in rs if k=="traced")),"rss %.3f-%.3f"%(min(r for k,r in rs if k=="rss"),max(r for k,r in rs if k=="rss")))
