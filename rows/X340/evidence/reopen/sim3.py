"""sim.py LAW N BOUND FOLDS REPS key=val.. : clipped & unclipped fits; R, C(cap.py max), C with accumulated s, C with raw omega"""
import sys,os,warnings; sys.path[:0]=['/tmp/ev','.']; warnings.simplefilter('ignore'); os.environ["CLEVERLY_NUM_THREADS"]="1"
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier,DummyRegressor
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.longitudinal import LTMLE,SDR
from cleverly.inference.influence import influence_variance
from tests.discrete_law_hazard_time_varying import CellProbabilities,CellMeans
from cap3 import caps
L,N,B,F,RP=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); P=dict(kv.split('=') for kv in sys.argv[6:]); E=P.pop('eng','LTMLE'); P={k:float(v) for k,v in P.items()}
def pieces(fit,data):
    W=np.asarray(data.weights,float); n=W.size; before=np.ones(n,bool); gb=np.ones(n); gr=np.ones(n); M=[];MR=[];S=[];SO=[]
    for s in sorted(fit.steps,key=lambda s:s.time):
        t=s.time-1; raw=fit.cumulative_unbounded[:,t]; b=fit.cumulative[:,t]; f=np.asarray(s.trained_on,bool); ok=before&np.isfinite(raw)
        M.append(np.sum(W[ok]/gb[ok]*(1-raw[ok]/b[ok]))/n); MR.append(np.sum(W[ok]/np.maximum(gr[ok],1e-9)*(1-raw[ok]/b[ok]))/n)
        e=s.pseudo_outcome-s.targeted; w=W[f]/b[f]; r=np.sqrt(np.sum(w*e[f]**2)/w.sum()); c=f&(raw<b); S.append(max(r,np.sqrt(np.mean(e[c]**2)) if c.any() else 0))
        ow=W*(1/np.maximum(raw,1e-9)-1/b); SO.append(max(r,np.sqrt(np.sum(ow[c]*e[c]**2)/ow[c].sum()) if c.any() else 0))
        before=before&f; gb=b; gr=raw
    M,MR,S,SO=map(np.array,(M,MR,S,SO)); global CO; CO=M@np.cumsum(SO[::-1])[::-1]; return M@np.cumsum(S[::-1])[::-1], MR@S, M@S, M, S
if L=='stay': # treatment at visit 1 is rare in S=1, and those who start stay on
    p,g1,st,py1,py0=P.get('p',.05),P.get('g1',.02),P.get('stay',.95),P.get('y1',.75),P.get('y0',.35)
    truth=p*py1+(1-p)*py0
    def law(g):
        S=(g.random(N)<p)*1; a=(g.random(N)<np.where(S==1,g1,.6))*1; b=(g.random(N)<np.where(a==1,st,.3))*1; y=(g.random(N)<np.where(S==1,py1,py0))*1
        return pd.DataFrame(dict(W=S*1.,A1=a,A2=b,Y=y))
    ol,pl=(CellMeans(),CellMeans()) if P.get('right',0) else (DummyClassifier(),DummyRegressor()); tl=CellProbabilities(); tr=["A1","A2"]; tv=[[],[]]
if L in('tail','tailb'): # one visit, normal covariate, logistic propensity, a nonlinear tail that a linear model misses
    a0,sl,c=P.get('a0',0.),P.get('sl',1.),P.get('c',1.); z=np.random.default_rng(1).standard_normal(4_000_000)
    mu=(lambda w:P.get('k',1.)*np.maximum(-w-c,0)**2) if L=='tail' else (lambda w:np.where(w<-c,P.get('y1',.8),P.get('y0',.03)))
    truth=mu(z).mean()
    def law(g):
        w=g.standard_normal(N); a=(g.random(N)<expit(a0+sl*w))*1; m=mu(w); y=(m+g.standard_normal(N)) if L=='tail' else (g.random(N)<m)*1
        return pd.DataFrame(dict(W=w,A1=a,Y=y))
    ol,pl=(LinearRegression() if L=='tail' else LogisticRegression(C=1e6)),LinearRegression(); tl=LogisticRegression(C=1e6); tr=["A1"]; tv=[[]]
if L=='mix': # big group just under the bound, small group far under with a different outcome
    p1,g1,p2,g2=P.get('p1',.1),P['g1'],P.get('p2',.01),P.get('g2',.1); D,sd=P.get('D',5.),P.get('sd',1.); 
    truth=p2*D+(1-p2)*P.get('bin',0)
    def law(g):
        G=g.choice(3,N,p=[1-p1-p2,p1,p2]); a=(g.random(N)<np.array([.6,g1,g2])[G])*1; y=(D*(G==2)+sd*g.standard_normal(N)) if not P.get('bin') else (g.random(N)<np.where(G==2,D,P['bin']))*1
        return pd.DataFrame(dict(W=G*1.,A1=a,Y=y))
    ol,pl=(DummyClassifier() if P.get('bin') else DummyRegressor()),DummyRegressor(); tl=CellProbabilities(); tr=["A1"]; tv=[[]]
def fit(d,b,f):
    T=len(tr); return (LTMLE if E=='LTMLE' else SDR)({"never":(0,)*T,"always":(1,)*T},reference="never",g_bounds=(b,1.),n_folds=f,outcome_learner=ol,pseudo_learner=pl,treatment_learner=tl,simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=tr,baseline=["W"],time_varying=tv)
rows=[]
for r in range(RP):
    d=law(np.random.default_rng([11,r]))
    try: f=fit(d,B,F); u=fit(d,1e-7,F)
    except Exception as e:
        if r<3: print(repr(e)[:300])
        continue
    nm="ey_regimen[always]"; x=f[nm]; o=u[nm]; K=caps(f)[nm]; fr=[q for q in f.fits.values() if q.regimen.label=="always"][0]
    acc,rawo,own,M,S=pieces(fr,f.data); se=np.sqrt(influence_variance(fr.influence_curve_scaled,f.data.cluster)); lo,hi=x.plugin_interval; l2,h2=o.plugin_interval
    rows.append(dict(R=x.bound_ratio,C=K['max'],Cacc=acc/se,Craw=rawo/se,Comit=CO/se,own=own/se,clip=f._max_truncated(fr)[0],cov=int(lo<=truth<=hi),open=int(l2<=truth<=h2),z=(x.psi-truth)/x.plugin_std_error,m1=M[0],m2=M[-1],s1=S[0],s2=S[-1]))
D=pd.DataFrame(rows); q=lambda s:f"{s.mean():.3f}:{D[s]['cov'].mean():.3f}/{D[s].open.mean():.3f}" if s.any() else '0'
b=D.R<.95; print(' '.join(sys.argv[1:]),'n',len(D),'all',q(b|True),'| R',q(~b),*[f"| {c} {q(~(b&(D.C>=c)))}" for c in (.329,.65)],'| only by .65',q(b&(D.C<.65)),'| med C %.2f bias/se %.2f'%(D.C.median(),D.z.median()),flush=True)
