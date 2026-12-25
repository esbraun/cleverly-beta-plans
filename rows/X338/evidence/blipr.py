"""R of a blip coefficient and of the inner coefficient of its visit, at a bound, with the unclipped fit on the same draws.
python blipr.py OUT LAW BOUND C0 A2 N REPS SEED [jobs]
LAW: K (law N with a constant retention expit(C0)), Q (law N with .8 (A2-.5) W^2 that the GLMs leave out), H (blip_exact.py), N (kap.py: normal W, GLM learners, visit 2 with log-odds a2+W or a coin), S (law N with a binary stratum in place of W as feature).
Omitted curve: raw retention and raw cell probabilities, residuals, beta and Gram matrix held."""
import sys; A=sys.argv[:]; out,lawn,bound,c0,a2,n,reps,seed=A[1:9]; J=int(A[9]) if len(A)>9 else 4
EV="/home/user/cleverly-beta-plans/rows/X338/evidence/"; SRC="/home/user/cleverly-tmle/src"
sys.argv=["x",SRC,bound,c0,a2,n,reps]; exec(open(EV+"blip_exact.py").read().split("def big(")[0])
from cleverly.learners import GLM
from cleverly.longitudinal._prefix import _observed_after
from cleverly.longitudinal.msm import cell_terms
seed=int(seed); G=lawn!="H"
if G:
    pcn=1.2
    def law(n,g):
        W=g.normal(size=n); S=(g.random(n)<.3).astype(int); A1=(g.random(n)<.5).astype(int); C1=(g.random(n)<(expit(c0) if lawn=='K' else expit(c0+pcn*W-(1.5*S if lawn=="S" else 0)))).astype(float)
        L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(float); p2=.5 if a2 is None else expit(a2+1.0*W); A2=(g.random(n)<p2).astype(int)
        Y=(g.random(n)<expit(-.5+.7*W+.4*A1+.5*A2+.6*L+.8*A2*W+(.8*(A2-.5)*W*W if lawn=='Q' else 0))).astype(float); m=C1==0
        return pd.DataFrame(dict(W=W,S=S,A1=A1,C1=C1,L2=np.where(m,np.nan,L),A2=np.where(m,np.nan,A2),C2=np.where(m,np.nan,1.),Y=np.where(m,np.nan,Y)))
def qtruth():
    x,wt=np.polynomial.hermite_e.hermegauss(80); wt=wt/wt.sum(); M=np.zeros((2,2)); v=np.zeros(2)
    for a,l in itertools.product((0,1),(0,1)):
        p=expit(-.2+.6*x+.8*a); p=wt*.5*(p if l else 1-p); y=lambda t: expit(-.5+.7*x+.4*a+.5*t+.6*l+.8*t*x+(.8*(t-.5)*x*x if lawn=='Q' else 0)); f=np.stack([np.ones_like(x),x]); M+=(f*p)@f.T; v+=f@(p*(y(1)-y(0)))
    return np.linalg.solve(M,v)
FE=(lambda h: np.column_stack([1-h["S"],h["S"]])) if lawn=="S" else None
def fit(d,b):
    l=(lambda:GLM()) if G else None; feat=["S"] if lawn=="S" else ["W"]
    return BlipProjection(features={2:feat},g_bounds=b if b=="auto" else (float(b),1.),n_folds=2,outcome_learner=GLM() if G else C(),pseudo_learner=GLM() if G else R(),treatment_learner=GLM() if G else C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"]+(["S"] if G else []),time_varying=[[],["L2"]])
def ratio(D,O):
    m=len(D); return D.std(ddof=1)/np.sqrt((D+O).var(ddof=1)+m*O.mean()**2)
def om(cell):
    add=np.zeros(len(cell.obs_weights))
    for st in cell.steps:
        i=st.time-1; u,b=cell.cumulative_unbounded[:,i],cell.cumulative[:,i]; c=st.trained_on&(u!=b)
        add[c]+=(st.clever*(b/u-1)*(st.pseudo_outcome-st.targeted))[c]
    return add
def read(f,d):
    rows=(d.C1==1).to_numpy(); N=len(d); raw=f.retention.factors[:,0]; b=f.retention.cumulative[:,0]; k,kr=1/b,1/raw
    nf=f.node_fits[1]; m=nf.msm_fits[0]; st=f.prefix_fits[1]; X=np.asarray(d["S" if lawn=="S" else "W"],float); phi=np.column_stack([np.ones(N),X])
    rg=nf.scaler.range if hasattr(nf.scaler,"range") else 1.; O1=om(m.fits[1])-om(m.fits[0]); r1=np.zeros(N); 
    _,res=cell_terms(nf.data,[c.steps for c in m.fits],nf.scaler); df=np.zeros(N); df[rows]=res[:,1]-res[:,0]; dO=np.zeros(N); dO[rows]=O1*rg
    q=2; b0=st.means[:q]; Mv=st.means[q:]; M=np.array([[Mv[0],Mv[1]],[Mv[1],Mv[2]]]); be=np.linalg.solve(M,b0)
    e=np.where(rows[:,None],st.target-st.targeted[0],0.)   # residual of the stage before the visit
    eb=e[:,:q]-np.stack([e[:,2]*be[0]+e[:,3]*be[1],e[:,3]*be[0]+e[:,4]*be[1]],1)
    ex=np.where(rows,kr-k,0.)[:,None]*eb; po=np.where(rows,kr*(df+dO)-k*df,0.)[:,None]*phi
    O=np.linalg.solve(M,(ex+po).T).T; Oc=np.linalg.solve(M,(np.where(rows,k*dO,0.)[:,None]*phi).T).T; o=[]
    es=[(x,y) for x,y in f.items() if x.startswith("blip_projection[A2")]; ins=list(nf.estimates.items())[-2:]
    DD=np.linalg.solve(M,(st.curve[:,:q]-np.stack([st.curve[:,2]*be[0]+st.curve[:,3]*be[1],st.curve[:,3]*be[0]+st.curve[:,4]*be[1]],1)+np.where(rows,k*df,0)[:,None]*phi).T).T
    L=np.linalg.inv(m.projection.jacobian); Lc=np.einsum("jk,ick->icj",L,np.asarray(m.model.weighted_design)); rr=(kr/k)[rows]; J=np.asarray(m.projection.jacobian); Xd=np.asarray(m.model.design); Wd=np.asarray(m.model.weighted_design); ow=np.asarray(m.fits[0].obs_weights); Jr=np.einsum('i,icj,ick->jk',ow*rr,Wd,Xd)/len(rr); J0=np.einsum('i,icj,ick->jk',ow,Wd,Xd)/len(rr); assert np.allclose(J0,J); allO=sum(Lc[:,c,:]*(om(x)*rg)[:,None] for c,x in enumerate(m.fits)); Dr=np.linalg.solve(Jr,(J@(rr[:,None]*(m.influence_curves+allO)).T)).T
    for j,(nm,z) in enumerate(es):
        D=DD[:,j]; lev=np.abs(np.asarray(z.influence_curve)-D).max(); jj=2+j; Di=m.influence_curves[:,jj]; Oi=sum(Lc[:,c,jj]*om(x)*rg for c,x in enumerate(m.fits))
        shr=Dr[:,jj]-Di
        o.append(dict(k=nm[-9:],psi=z.psi,se=z.plugin_std_error,lo=z.plugin_interval[0],hi=z.plugin_interval[1],s2=(D+O[:,j]).var(ddof=1)/D.var(ddof=1),R=ratio(D,O[:,j]),Rcell=ratio(D,Oc[:,j]),chk=abs(D.mean())/D.std()*N**.5,lev=lev,
          Bs=O[:,j].mean()/D.std()*N**.5,Ri=ratio(Di,shr),Ricell=ratio(Di,Oi),psii=ins[j][1].psi,sei=ins[j][1].plugin_std_error,loi=ins[j][1].plugin_interval[0],hii=ins[j][1].plugin_interval[1],ck=(raw[rows]<b[rows]-1e-12).mean()))
    return o
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([seed,s])); a=read(fit(d,bound),d); z=fit(d,"1e-6")
    for x,(k,y) in zip(a,[t for t in z.items() if t[0].startswith("blip_projection[A2")]): x.update(s=s,psi0=y.psi,se0=y.plugin_std_error,lo0=y.plugin_interval[0],hi0=y.plugin_interval[1])
    return a
if __name__=="__main__":
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    D["Bs"]=D.Bs; D.to_parquet(out); T=truth() if not G else (qtruth() if lawn in 'NQ' else [None,None]); print(A[2:9],"curve check",D.chk.max())
    for j,(k,g) in enumerate(D.groupby("k",sort=False)):
        t=T[j] if T[j] is not None else g.psi0.mean(); cov=lambda lo,hi,q: f"{((q[lo]<=t)&(q[hi]>=t)).mean():.3f}" if len(q) else "none"; w=g.R<.95; ti=g.psii.mean()
        print(f"{k} cov {cov('lo','hi',g)} unclipped {cov('lo0','hi0',g)} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.2f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f}; ret clipped {g.ck.mean():.3f}; R median {g.R.median():.3f} (cells only {g.Rcell.median():.3f}) withheld {w.mean():.3f} max R {g.R.max():.3f}; shown cov {cov('lo','hi',g[~w])} vs {cov('lo0','hi0',g[~w])}; inner R {g.Ri.median():.3f} (cells only {g.Ricell.median():.3f}) withheld {(g.Ri<.95).mean():.3f}, blip withheld inner shown {(w&(g.Ri>=.95)).mean():.3f}, reverse {(~w&(g.Ri<.95)).mean():.3f}; inner cov {((g.loi<=t)&(g.hii>=t)).mean():.3f} mean inner-blip/SD {(ti-g.psi.mean())/g.psi.std():+.2f}")
