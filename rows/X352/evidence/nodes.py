"""Package fits: the ratio of two longitudinal policies that part at the FIRST of two nodes, with an outcome at the end or an event at either time.

"always" treats at both nodes. "adapt" treats at node 1 only outside S, and everybody at node 2. The two share the rows outside S. The
added variance has a group at node 1 per level (slope of the policy that gives the level) and one group of shared rows, read by full weight."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from pathlib import Path
from multiprocessing import get_context
sys.path[:0]=[str(Path(__file__).parents[2]/"X334/evidence")]
from hidden_variance import group,reach,Z
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
PX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression())
#       kind, rows, share of S, P(A1=1) outside and in S, P(A2=1), risk of the event at time 1 and at time 2 (0 in the first place: one outcome at the end)
#       as (outside S untreated, treated), (in S untreated, treated); the untreated row outside S is on neither policy
LAWS={"part_first":("end",6000,.10,(.5,.05),.5,((0,0),(0,0)),((.01,.01),(.70,.15))),
      "early_event":("event",6000,.10,(.5,.05),.5,((.007,.007),(.40,.07)),((.003,.003),(.50,.08))),
      "shared_event":("event",4000,.106,(.1,.1),.5,((.0036,.0036),(.0267,.60)),((.0036,.0036),(.0267,.68)))}
def adapt(h): return (np.asarray(h["S"])==0).astype(float)
def one(a):
    c,i=a;kind,n,pw,g1,g2,h1,h2=LAWS[c];rng=np.random.default_rng([3523,list(LAWS).index(c),i]);S=rng.binomial(1,pw,n);A1=rng.binomial(1,np.array(g1)[S]);A2=rng.binomial(1,g2,n);h1,h2=np.array(h1),np.array(h2)
    Y1=rng.binomial(1,h1[S,A1]);Y2=np.maximum(Y1,rng.binomial(1,h2[S,A1]));f=pd.DataFrame(dict(S=S,A1=A1,A2=A2,Y=Y2));out="Y"
    if kind=="event": f=pd.DataFrame(dict(S=S,A1=A1,Y1=Y1,A2=np.where(Y1==1,np.nan,A2),Y2=Y2));out=("Y1","Y2")
    risk=1-(1-h1)*(1-h2);t1=pw*risk[1,0]+(1-pw)*risk[0,1];t0=pw*risk[1,1]+(1-pw)*risk[0,1]
    r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(adapt,1),rule_kind="known")},reference="always",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=PX(),treatment_learner=LR()).fit(f,outcome=out,treatment=("A1","A2"),baseline=("S",))
    try: ks=[k for k in r.estimates if k.startswith("ey") or k.startswith("risk_")];nm=[[k for k in ks if x in k][-1] for x in("adapt","always")];e=r.ratio(*nm)
    except Exception as x: return c,type(x).__name__,*[np.nan]*16
    e1,e0=(r.estimates[k] for k in nm);p1,p0=e1.psi,e0.psi;l1,l0=1/p1,1/p0;tr=np.log(t1/t0);v=e._default_variance();I=np.asarray(e1.influence_curve)*l1-np.asarray(e0.influence_curve)*l0
    x=replace(e,psi=np.log(p1/p0),scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=I,variance=v,components=None,transform=None)
    G1=pd.Series(A1).groupby(S).transform("mean").to_numpy();risky=Y1==0;G2=np.where(risky,A2[risky].mean(),1.);fol=(Y1==1)|(A2==1);H=np.where(A1==1,1/G1,1/(1-G1))/np.where(risky,G2,1.)*fol
    # the part of the curve from node 1 on, at the saturated fit: H (Y - Q2) + (Q2 - Q1) / g1
    k=S*2+A1;at2=risky&(A2==1);Q2=np.where(risky,pd.Series(np.where(at2,Y2,np.nan)).groupby(k).transform("mean").fillna(0).to_numpy(),1.);m1=pd.Series(Y1).groupby(k).transform("mean").to_numpy();q2=pd.Series(np.where(at2,Y2,np.nan)).groupby(k).transform("mean").fillna(0).to_numpy();Q1=m1+(1-m1)*q2;res=H*np.where(risky,Y2-q2,0.)+np.where(A1==1,1/G1,1/(1-G1))*(Q2-Q1)
    last=np.where(risky,q2,m1)  # the prediction at the last node that a row reached
    def full(d,w): y=Y2[w].astype(float);return max(reach(d,d,y,n),reach(-last[w],d,y,n,0),reach(last[w],d,y,n,1))
    def early(lv,sl):
        ga=G1 if lv else 1-G1;took=(S==1)&(A1==lv);y=np.where(took&fol,Y2.astype(float),np.nan);mass=sl*(S==1).astype(float)
        c_=mass/ga;use=S==1;R=reach(c_[use],mass[use],y[use],n);w=took&fol
        # the prediction at node 1 takes one value in S at a level, so the cuts by prediction are the first set's
        if w.any(): R=max(R,full(sl*H[w],w))
        return max(0.,(R/Z)**2-np.sum((sl*res*took)**2)/n**2)
    def shared():
        w=(S==0)&(A1==1)&fol;d=abs(l1-l0);R=full(d*H[w],w);return max(0.,(R/Z)**2-np.sum((d*res*((S==0)&(A1==1)))**2)/n**2)
    M=lambda z,q=tr:(float(z[0]>q),float(z[1]<q));sh=shared();h=early(1,l0)+early(0,l1);sw=early(1,l1)+early(0,l0);lim=lambda h:replace(x,variance=v+h)._interval_limits(.05,0.)
    now=np.log(e.plugin_interval);L=lim((np.sqrt(h)+np.sqrt(sh))**2)  # the totals of the two nodes add as standard errors
    return c,e.support.label+("" if e.supplies_inference else " withheld"),max(p0/p1,p1/p0),int(Y2[(S==1)&(A1==1)&fol].sum()),int(Y2[(S==1)&(A1==0)&fol].sum()),int(Y2[(S==0)&(A1==1)&fol].sum()),*M(now),*M(lim(0.)),*M(L),*M(lim((np.sqrt(sw)+np.sqrt(sh))**2)),*M(lim(h)),(L[1]-L[0])/(now[1]-now[0]),(L[1]-L[0])/np.diff(lim(0.))[0]
if __name__=="__main__":
    N=int(sys.argv[1]);names=sys.argv[2:] or list(LAWS)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in names for i in range(N)],chunksize=10),columns="c label ratio e1 e0 es wl wh nl nh al ah sl sh ol oh len lenn".split())
    for c,g in D.groupby("c",sort=False):
        f=g.dropna();cov=lambda a:"%.4f (below %.4f above %.4f)"%(1-f[a+"l"].mean()-f[a+"h"].mean(),f[a+"l"].mean(),f[a+"h"].mean())
        print(c,len(f),"of",len(g),g.label.value_counts().to_dict(),"ratio of means %.2f, events: S treated %.1f, S untreated %.1f, shared %.1f"%(f.ratio.median(),f.e1.mean(),f.e0.mean(),f.es.mean()))
        print("   today",cov("w"),"| skew-t",cov("n"),"| chosen",cov("a"),"| early slopes swapped",cov("s"),"| no shared group",cov("o"),"| length over today, mean %.3f; over nothing added, mean %.3f SD %.3f"%(f.len.mean(),f.lenn.mean(),f.lenn.std()))
