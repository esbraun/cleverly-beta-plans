import numpy as np,sys,json,time; sys.path.insert(0,".")
import fast as F
from tests.studies import _msm_cumulative_bound_law as law
z=1.959964; out={}
def tab(name,hit,ref,R,H):
    sh=~((R<.95)&(H>=.65)); d={}
    d["n"]=len(hit)
    for g,m in dict(all=np.ones_like(sh),shown=sh,caught=~sh,added=sh&(R<.95),Honly=(R>=.95)&(H>=.65)).items():
        k=int(m.sum()); d[g]=dict(n=k,share=k/len(sh),hit=float(hit[m].mean()) if k else None,ref=float(ref[m].mean()) if k else None,lost=float((ref&~hit)[m].mean()) if k else None,gain=float((hit&~ref)[m].mean()) if k else None)
    print(name,json.dumps(d),"R",np.quantile(R,[0,.01,.5,.99,1]).round(4),"H",np.quantile(H,[0,.01,.5,.99,1]).round(3),flush=True); out[name]=d
rng=np.random.default_rng(20261230)
def run(tag,a0,d,n,des,plans,b,terms,total,infl):
    p=F.probs(a0,d); acc={t:[] for t in terms}; bad=0
    for _ in range(total//4000):
        c=rng.multinomial(n,p.ravel(),4000).reshape(4000,*p.shape)
        with np.errstate(all='ignore'):
            o=F.fitF(c,des,plans,b,n); r=F.fitF(c,des,plans,1e-6,n)
        for t,(j,tr) in terms.items():
            ok=np.isfinite(o[0][:,j])&np.isfinite(r[1][:,j])&np.isfinite(o[2][:,j]); bad+=int((~ok).sum())
            e=np.abs(o[0][:,j]-tr); acc[t].append(np.column_stack([e<=z*o[1][:,j]*infl,e<=z*r[1][:,j]*infl,o[2][:,j],o[3][:,j],o[0][:,j],r[1][:,j]])[ok])
    for t in terms:
        x=np.concatenate(acc[t]); tab(tag+":"+t,x[:,0]>0,x[:,1]>0,x[:,2],x[:,3]); print("    ref SE ratio",np.sqrt((x[:,5]**2).mean())/x[:,4].std(),"empty-cell draws dropped",bad)
T=law.truth
t0=time.time()
run("E1",.4,0,6000,F.dose,F.plans4,.055,{"dose":(1,T("E1")["dose"])},200000,1.0015)
run("C5",.4,0,6000,F.dose,F.plans4,.12,{"dose":(1,T("E1")["dose"])},40000,1.0015)
run("C4",.4,0,6000,F.four,F.plans4,.12,{"never":(0,T("C4")["never"]),"S4second":(2,T("C4")["second"])},60000,1.0015)
run("C1",-.15,.8,16000,F.strat,[(0,0),(1,1)],.08,{"S1":(1,T("C1")["S1"]),"S1always:S0":(2,T("C1")["always:S0"])},60000,1.003)
run("N1",-.15,.8,16000,F.strat,[(0,0),(1,1)],0.0040834,{"always:S1":(3,T("C1")["always:S1"])},60000,1.003)
H=[]
for _ in range(100):
    H.append(np.column_stack(F.mix(rng=rng,B=10000)))
x=np.concatenate(H); x=x[np.isfinite(x).all(1)]
tab("Mix",np.abs(x[:,0]-.024)<=z*x[:,1]*1.00017,np.abs(x[:,4]-.024)<=z*x[:,5]*1.00025,x[:,2],x[:,3])
sh=~((x[:,2]<.95)&(x[:,3]>=.65)); print("Mix shown over/under",((x[:,0]-.024>z*x[:,1])[sh]).mean(),((x[:,0]-.024<-z*x[:,1])[sh]).mean())
json.dump(out,open("rates.json","w")); print(time.time()-t0)
