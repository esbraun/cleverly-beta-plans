import pandas as pd, numpy as np, re
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=1.959964
def wilson(p,s,h='binom'):
    p=np.clip(p,1e-9,1-1e-9)
    if h=='binom':
        k=z*z*s*s/(p*(1-p)); a=1+k; b=-(2*p+k); c=p*p
    else: # poisson: (p-F)^2 = k F, k=z^2 s^2/p
        k=z*z*s*s/p; a=1; b=-(2*p+k); c=p*p
    disc=np.sqrt(b*b-4*a*c); return (-b-disc)/(2*a), (-b+disc)/(2*a)
def parse(e):
    m=re.match(r'(\w+)\[(.*?), (cause\d) @ t=([\d.]+)\]',e); return m.groups()
d[['kind','arm','cause','t']]=pd.DataFrame([parse(e) for e in d.estimand],index=d.index)
out=[]
for tq in [True,False]:
  for (sc,cause,t),g in d[d.first_quartile==tq].groupby(['scenario','cause','t']):
    w=g.pivot(index='replicate',columns='arm',values=['estimate','S','ic_std_error','truth']).dropna()
    rd=g[g.kind=='ate_regimen'].set_index('replicate').loc[w.index]
    p1,p0=w.estimate.treated.values,w.estimate.control.values
    t1,t0=w.truth.treated.iloc[0],w.truth.control.iloc[0]
    for arm,p,s,tr in [('treated',p1,w.S.treated.values,t1),('control',p0,w.S.control.values,t0)]:
        r=dict(sc=sc[:6],row=f'F {arm[:3]} {cause} {t}',wald=np.mean(abs(p-tr)<=z*s))
        for h in ['binom','pois']:
            l,u=wilson(p,s,h); r['wil_'+h]=np.mean((l<=tr)&(tr<=u)); r['wid_'+h]=np.mean(u-l)/np.mean(2*z*s)
            r['lomiss_'+h]=np.mean(l>tr); r['himiss_'+h]=np.mean(u<tr)
        out.append(r)
    # RD MOVER
    i1,i0,ird=w.ic_std_error.treated.values,w.ic_std_error.control.values,rd.ic_std_error.values
    rho=np.clip((i1**2+i0**2-ird**2)/(2*i1*i0),-1,1)
    srd=rd.S.values; trd=rd.truth.iloc[0]; e=p1-p0
    r=dict(sc=sc[:6],row=f'RD {cause} {t}',wald=np.mean(abs(e-trd)<=z*srd),rho=np.median(rho))
    for h in ['binom','pois']:
        l1,u1=wilson(p1,w.S.treated.values,h); l0,u0=wilson(p0,w.S.control.values,h)
        L=e-np.sqrt(np.maximum((p1-l1)**2+(u0-p0)**2-2*rho*(p1-l1)*(u0-p0),0))
        U=e+np.sqrt(np.maximum((u1-p1)**2+(p0-l0)**2-2*rho*(u1-p1)*(p0-l0),0))
        r['wil_'+h]=np.mean((L<=trd)&(trd<=U)); r['wid_'+h]=np.mean(U-L)/np.mean(2*z*srd)
        r['lomiss_'+h]=np.mean(L>trd); r['himiss_'+h]=np.mean(U<trd)
    out.append(r)
pd.set_option('display.width',250)
o=pd.DataFrame(out).round(3); print(o.to_string())
o.to_csv('explore3.csv',index=False)
