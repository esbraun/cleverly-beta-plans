"""Own D, O, E for blip coefficients after several prefix steps. Weights, clusters, optional events."""
import os,sys
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.longitudinal import BlipProjection
from cleverly.learners import GLM
seed=int(sys.argv[1]); events=sys.argv[2]=="ev"; bound=float(sys.argv[3]); folds=int(sys.argv[4])
g=np.random.default_rng(seed); n=30000 if events else 6000; T=4
W=g.normal(size=n); d={"W":W}; alive=np.ones(n,bool); L=W; Lag=np.zeros(n); Yp=np.zeros(n)
lab={}
for t in range(1,T+1):
    if t>1:
        L=(g.random(n)<expit(-.2+.5*W+.6*Lag)).astype(float); d[f"L{t}"]=np.where(alive,L,np.nan)
    A=(g.random(n)<expit(-.3+.5*W+.4*L*(t>1))).astype(float); d[f"A{t}"]=np.where(alive,A,np.nan)
    C=(g.random(n)<expit(.9+.8*W+.3*A)).astype(float); d[f"C{t}"]=np.where(alive,C,np.nan)
    alive=alive&(C==1)
    if events:
        E=(g.random(n)<expit(-1.6+.4*W+.5*A)).astype(float)
        y=np.where(alive,E,np.nan); d[f"Y{t}"]=np.where(Yp==1,1.,y); 
        dead=alive&(E==1); Yp=np.where(dead,1.,Yp); alive=alive&~dead
    Lag=A
if not events: d["Y"]=np.where(alive,2+W+.7*A+.5*A*W+.4*L+g.normal(size=n),np.nan)
d["w"]=g.uniform(.2,1.8,n); d["w"][::23]=0; d["id"]=np.arange(n)%300
d=pd.DataFrame(d)
kw=dict(outcome=[f"Y{t}" for t in range(1,T+1)] if events else "Y",treatment=[f"A{t}" for t in range(1,T+1)],censoring=[f"C{t}" for t in range(1,T+1)],
 baseline=["W"],time_varying=[[]]+[[f"L{t}"] for t in range(2,T+1)],weights="w",id="id")
f=BlipProjection(features={3:["W"],4:["W"]},g_bounds=(bound,1.),n_folds=folds,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=3,q_bounds=None if events else (-12.,16.)).fit(d,**kw)
w=f.data.weights; cen=f.data.cluster
def V(x):
    S=np.bincount(cen,x); s=np.bincount(cen,w); s=s/s.sum(); m=len(S)
    return (m-1)/(m*n**2)*np.sum(((S-s*S.sum())/(1-s))**2)
def size(res,h,raw,b,obs):
    h=np.where(obs,h,0.); c=raw<b; out=[0.]
    for x in (h,np.where(c&(raw>0),h*(b/np.where(raw>0,raw,1)-1),0),np.where(c&(raw==0),h*b,0),np.where(c,h*b,0)):
        if x.sum()>0: out.append(np.sqrt((x*res**2).sum()/x.sum()))
    return max(out)
bad=0; seen=[]
for nd in (3,4):
    pos=nd-1; node=f.config.nodes[pos]
    inner=f.node_fit(nd); st=f.prefix_fits[pos]; m=inner.msm_fits[0]
    # own masks, from the frame alone
    un=[np.ones(n,bool)]+[np.all([d[f"C{u}"].values==1 for u in range(1,t+1)],axis=0) for t in range(1,T+1)]
    ev=[np.ones(n,bool)]+[(~np.any([d[f"Y{u}"].values==1 for u in range(1,t+1)],axis=0) if events else np.ones(n,bool)) for t in range(1,T+1)]
    # C1=1 may be NaN after an event; an event row stays observed at its event visit
    if events:
        obs=[None]+[ (d[f"C{t}"].values==1)&ev[t-1] for t in range(1,T+1)]
        for t in range(2,T+1): obs[t]&=obs[t-1]
    else: obs=[None]+un[1:]
    risk=[None,np.ones(n,bool)]+[obs[t]&ev[t] for t in range(1,T)]
    rows=risk[nd]; assert rows.sum()==inner.data.n
    raw=np.cumprod(f.retention.factors[:,:nd-1],axis=1); b=np.maximum(raw,bound)
    x=m.model.design; phi=np.column_stack([np.ones(rows.sum()),W[rows]])
    slots=node.slots; p=2; q=st.means.size; nb=len(slots)
    G=np.array([[st.means[nb*p],st.means[nb*p+1]],[st.means[nb*p+1],st.means[nb*p+2]]]); Gi=np.linalg.inv(G)
    R=[np.where(rows[:,None],0,0)]
    names=list(f.blip(nd)["name"])
    for bl,sl in enumerate(slots):
        beta=Gi@st.means[bl*p:bl*p+p]
        # find this slot's cells
        cells=[c for mm in inner.msm_fits for c in mm.fits]
        if events:
            hz=sl[1]-nd+1; cells=[c for c in cells if c.horizon==hz]
        assert len(cells)==2,(len(cells),sl)
        cells={str(c.regimen.label):c for c in cells}; labs=sorted(cells); ref,act=cells[labs[0]],cells[labs[1]]
        rng=inner.scaler.range
        def U(c,rawc):
            u=np.zeros(inner.data.n)
            for s in c.steps:
                k=(c.cumulative[:,s.time-1]/c.cumulative_unbounded[:,s.time-1]) if rawc else 1.
                u+=np.where(s.trained_on,rng*s.clever*k*(s.pseudo_outcome-s.targeted),0)
            return u
        for j in range(p):
            it=f[names[bl*p+j]]
            def F(v): 
                vb=v[...,bl*p:bl*p+p]; vg=v[...,nb*p:]
                M=np.stack([vg[...,0]*beta[0]+vg[...,1]*beta[1],vg[...,1]*beta[0]+vg[...,2]*beta[1]],-1)
                return (vb-M)@Gi[j]
            Q=list(st.targeted)+[st.target]
            def curve(K,rawc):
                D=F(st.targeted[0]-st.means).copy()
                for s in range(1,nd):
                    nxt=np.where((obs[s]&~ev[s])[:,None],0.,Q[s])
                    D+=np.where(obs[s],F(np.where(obs[s][:,None],nxt-Q[s-1],0.))/K[:,s-1],0)
                l=phi@Gi[j]
                D[rows]+=l/K[rows,-1]*(U(act,rawc)-U(ref,rawc))
                return w*D
            D=curve(b,False); O=curve(raw,True)-D
            l=phi@Gi[j]; mass=w[rows]/b[rows,-1]
            later=0.;E=0.
            for c in (act,ref):
                suf=0.
                for s in reversed(c.steps):
                    t=s.time-1; r0,b0=c.cumulative_unbounded[:,t],c.cumulative[:,t]; res=rng*(s.pseudo_outcome-s.targeted)
                    suf+=size(res,mass*abs(l)*s.clever,r0,b0,s.trained_on); later+=size(res*l,mass*s.clever,r0,b0,s.trained_on)
                    inc=inner.data.at_risk(c.assignment,s.time)
                    if s.time>1: # on-plan so far, own check
                        arm=float(labs[1]) if c is act else float(labs[0]); assert not np.any(inc&(d[f"A{nd}"].values[rows]!=arm))
                    prev=1/c.cumulative[:,t-1] if t else 1.
                    E+=suf*np.sum((mass*abs(l)*prev*np.maximum(0,1-r0/b0))[inc])/n
            for s in range(nd-1,0,-1):
                nxt=np.where((obs[s]&~ev[s])[:,None],0.,Q[s]); res=np.where(obs[s],F(np.where(obs[s][:,None],nxt-Q[s-1],0.)),0)
                later+=size(res,w/b[:,s-1],raw[:,s-1],b[:,s-1],obs[s])
                kp=1/b[:,s-2] if s>1 else 1.
                E+=later*np.sum((w*kp*np.maximum(0,1-raw[:,s-1]/b[:,s-1]))[risk[s]])/n
            Rr=np.sqrt(V(D)/(V(D+O)+O.mean()**2)); H=E/np.sqrt(V(D))
            sc=np.abs(D).max()
            e=[np.abs(D-it.first_order_curve).max()/sc,np.abs(O-(0 if it.omitted_curve is None else it.omitted_curve)).max()/sc,abs(Rr/it.bound_ratio-1),abs(H/it.omission_reach-1) if H else it.omission_reach]
            ok=max(e)<1e-8 and (it.inference=="truncated_cumulative_plugin")==(Rr<.95 and H>=.65); bad+=not ok
            print(nd,sl,j,"clip",(raw<b)[obs[nd-1]].mean().round(3),"R %.4f H %.3f"%(Rr,H),it.inference,"err",["%.1e"%z for z in e],"OK" if ok else "BAD")
print("bad",bad)
