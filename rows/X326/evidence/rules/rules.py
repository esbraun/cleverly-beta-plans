"""Outer half-width of each candidate rule. P3 is the shipped one; P2 and proj are the ellipse with and without the offset cap; M1 and M2 are maxima of others."""
import sys, math, numpy as np, pandas as pd
from scipy import stats
from scipy.special import expit, logit
from sim import LAWS,S,truth
def h(x): return np.where(x<=1,np.exp(np.minimum(x,1)),math.e*np.maximum(x,1))
PH=np.linspace(0,2*np.pi,721)[None,:-1]
def outer(d,S_,side,lev):
    """outer half-width of each rule"""
    psi=d.psi.values; so=np.sqrt(d.vo.values); b=S_*d.b.values; sb=S_*np.sqrt(d.vu.values); rho=np.clip(d['cov'].values/np.sqrt(d.vo.values*d.vu.values),-1,1)
    z=stats.t.ppf(lev,d.df.values.astype(float)); zn=stats.norm.ppf(lev)
    end=psi+side*b; se=np.sqrt(np.maximum(0,so**2+sb**2+2*side*rho*so*sb))
    g=so/(psi*(1-psi)); lim=expit(logit(psi)+side*z*g); D=np.abs(lim-psi)
    q=b*(h(z*sb/b)-1); r=-side*rho
    j=np.sqrt(np.maximum(0,(q-r*D)**2+(1-r**2)*D**2))
    ok=(end>0)&(end<1); e2=np.where(ok,end,.5); old=np.where(ok,np.abs(expit(logit(e2)+side*z*se/(e2*(1-e2)))-e2),z*se)
    u=np.cos(PH); v=rho[:,None]*np.cos(PH)+np.sqrt(1-rho**2)[:,None]*np.sin(PH)
    X=expit(logit(psi)[:,None]+(z*g)[:,None]*u); B=b[:,None]*h((z*sb/b)[:,None]*v)
    val=side*(X+side*B); P=val.max(1)-side*end
    a=(z*g)[:,None]*u; un=side*a  # un>0: the mean moves outward
    up=np.abs(expit(logit(psi)[:,None]+np.abs(a))-psi[:,None]); dn=np.abs(expit(logit(psi)[:,None]-np.abs(a))-psi[:,None])
    out_=up if side>0 else dn; mv=np.where(un>=0,out_,-np.minimum(up,dn))
    P2=(mv+B-b[:,None]).max(1)
    return end,dict(P2=P2,P3=np.maximum(P2,D*se/so),old=old,normal=z*se,joined=j,floor=np.maximum(j,D*se/so),proj=P,M1=np.maximum(P,D*se/so),M2=np.maximum(np.maximum(j,P),D*se/so),carry=D*se/so),rho
def run(d,levels=(.95,.975)):
    out=[]
    for (l,k),x in d.groupby(['law','name']):
        c1,c0,n=LAWS[l]; T,B=truth(c1,c0)[k]
        for s in S:
            for side in (-1,1):
                for lev in levels:
                    e,w,rho=outer(x,s,side,lev); t=T+side*s*B
                    row=dict(law=l,name=k,S=s,side=side,lev=lev,N=len(x),psi=T,rho=rho.mean())
                    for a,q in w.items(): row[a]=np.mean(side*(t-e)<=q); row['len_'+a]=np.median(q/w['normal'])
                    out.append(row)
    return pd.DataFrame(out)
if __name__=="__main__":
    d=pd.read_parquet('parts.parquet'); print(d.groupby(['law','name']).status.value_counts().unstack().fillna(0))
    for tag,x in (('interval reported',d[(d.scale=='range_logit')&(d.status=='influence_curve')]),('supported',d[(d.scale=='range_logit')&(d.label=='supported')])):
        r=run(x); R=['old','normal','joined','floor','proj']
        print(tag); print(r[r.N>400].groupby(['lev','law'])[R].min().round(3).to_string()); print(r[r.N>400].groupby(['lev','law'])[['N']+['len_'+a for a in R]].mean().round(2).to_string()); r.to_csv(f'{tag[:3]}.csv',index=False)
