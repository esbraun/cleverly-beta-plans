"""wide.py with two of the high doses moved to OUT (environment). A few high doses while the others are spread out: LTMLE(msm=), two nodes, never and always, the coefficient of the dose v.
usage: wide.py <draws> <law,...>; law: <fit>_<rows>_<high doses>_<top of the other doses>_<risk at 0>_<slope>[_wt|_cl]
fit: lt  a yes/no outcome at the end, model 1, d, v
     sv  survival with the node risk <risk at 0> + <slope> v, horizons 1 and 2, model 1, d, v, h
wt: survey weights of log SD .5. cl: pairs as clusters. silent: at some node the high doses that follow a regimen share one value"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../probes']
import sim; from sim import *
OUT=float(__import__("os").environ.get("OUT","1"))
def one(law,s):
    warnings.simplefilter('ignore'); z=law.split('_'); n,k=int(z[1]),int(z[2]); c,r0,b=map(float,z[3:6]); mod=z[6] if len(z)>6 else ''; r=np.random.default_rng(s)
    dose=lambda n,k: np.r_[r.uniform(.9,1,k),r.uniform(0,c,n-k)]
    v=dose(n,k); v[:2]=OUT; a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; p=r0+b*v; f=dict(V=v,X=r.normal(size=n)); hi=v>=.9; sim.CL=None; sim.SC=1.; kw={}
    if mod=='wt': f['WT']=np.exp(.5*r.normal(size=n)); kw['weights']='WT'
    if mod=='cl': f['ID']=np.arange(n)//2; kw['id']='ID'; sim.CL=f['ID']
    y=r.binomial(1,p)*1.; fol=hi&(a==a2)
    if z[0]=='lt':
        f.update(A=a,A2=a2,Y=y); silent=np.ptp(y[fol])==0; tv=b
        des=lambda label,h,data: np.column_stack([np.ones(n),np.full(n,1. if 'always' in str(label) else 0.),np.asarray(data['V'],float)])
        terms=('1','d','v'); hz={}; out='Y'; learn=LinearRegression()
    else:
        y2=np.where(y==1,np.nan,r.binomial(1,p)); f.update(A=a,A2=np.where(y==1,np.nan,a2),Y1=y,Y2=y2); silent=np.ptp(y[hi])==0 or np.ptp(y2[fol&(y==0)])==0
        w=np.r_[dose(400*n,400*k)]; q=r0+b*w; R=np.r_[q,1-(1-q)**2]; tv=np.linalg.lstsq(np.c_[np.ones(len(R)),np.r_[w,w],np.repeat([0,1],len(w))],R,rcond=None)[0][1]
        des=lambda label,h,data: np.column_stack([np.ones(n),np.full(n,1. if 'always' in str(label) else 0.),np.asarray(data['V'],float),np.full(n,float(h==2))])
        terms=('1','d','v','h'); hz=dict(horizons=[1,2]); out=['Y1','Y2']; learn=LogisticRegression(C=1e6)
    try:
        d=LongitudinalData.from_frame(pd.DataFrame(f),outcome=out,treatment=['A','A2'],baseline=['V','X'],**({} if z[0]=='sv' else dict(time_varying=[[],[]])),**kw)
        res=LTMLE({'never':0,'always':1},outcome_learner=learn,pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=terms,design_kind='known',link='identity'),**hz).fit(d)
        o=summ(res,np.eye(len(terms))[[2]],[tv])[0]
    except Exception as e: return dict(law=law,err=repr(e)[:150])
    return dict(law=law,silent=bool(silent),shown=o['shown'],cov=float(o['cov']),s=o['c0.9'],s0=o['c-0.9'] if 'c-0.9' in o else np.nan)
def both(law,s):
    """the decision with the clause on the separated top group and without it, on the same fit"""
    k=sim.share2
    def two(B,rep): B=list(B); g=sim.GAP; x=k(B,rep)[-1]; sim.GAP=0.; w=k(B,rep)[-1]; sim.GAP=g; return [w,x]
    sim.share2=two; o=one(law,s); sim.share2=k; return o
if __name__=='__main__':
    import outlying_dose as X
    sim.CUTS=(-.9,.9); N=int(sys.argv[1])
    def go(l,s): X.sim.CUTS=(-.9,.9); return X.both(l,s)
    t=pd.DataFrame(Parallel(4)(delayed(go)(l,s) for l in sys.argv[2].split(',') for s in range(N)))
    if 'err' in t: print(t.err.value_counts().head().to_string()); t=t[t.err.isna()]
    t=t[t.shown.astype(bool)]; q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for l,d in t.groupby('law',sort=False):
        z=d.silent.astype(bool); w=d.s>.1; w0=d.s0>.1; print(l,'| today',q(d),'| without the clause: withheld',q(d[w0]),'silent and shown',q(d[z&~w0]),'| withheld',q(d[w]),'| kept',q(d[~w]),'| silent',int(z.sum()),'withheld',int((w&z).sum()),'| varies',int((~z).sum()),'withheld',int((w&~z).sum()))
