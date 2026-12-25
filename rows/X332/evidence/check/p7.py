import pandas as pd,numpy as np
from scipy.stats import beta,binom
def low(k,n): return beta.ppf(.005,k,n-k+1)
def high(k,n): return beta.ppf(.995,k+1,n-k)
def need(n,f=.92):
    k=int(f*n)
    while low(k,n)<f: k+=1
    return k
def pas(p,n,f=.92): return binom.sf(need(n,f)-1,n,p)
print("required",{n:need(n) for n in (4000,8000,12000,20000)}); 
for p in (.917,.922,.925,.927,.93,.932,.935,.939,.945): print(p,[round(float(pas(p,n)),4) for n in (4000,8000,12000,20000)])
def upperbelow(p,n,f=.92):
    k=int(f*n)
    while high(k,n)>=f: k-=1
    return binom.cdf(k,n,p)
print("contrast flagged when its upper end is below .92, 8000 draws:",{p:round(float(upperbelow(p,8000)),4) for p in (.84,.88,.90,.905,.91,.915,.92,.93)})
def avg(p,se,n):
    x=p+se*np.linspace(-5,5,401); w=np.exp(-.5*((x-p)/se)**2); return float(np.sum(w*pas(x,n))/w.sum())
print("pass chance with the pilot's error averaged in")
for p,m in ((.9322,64448),(.9319,9400),(.935,4000),(.938,4000),(.942,4000),(.935,1500),(.94,1500),(.927,4000)):
    se=(p*(1-p)/m)**.5; print("  pilot",p,"draws",m,{n:round(avg(p,se,n),3) for n in (8000,12000,20000,80000)})
rows=[]
for f,nm in (("d10","B1"),("d5","B4"),("dwk","B2"),("dtc","B3"),("dn500","B5"),("dst","P1"),("dp2","P2")):
    d=pd.read_csv(f"{f}.csv"); V=d.folds[0]
    for t in ("value","none","all"):
        e,v=d[t+"_err"],d[t+"_var"]; z=v<1e-14
        for mut,c in (("shipped",d.raw.clip(lower=0)),("no term",0*d.raw),("V^-1",V*d.raw.clip(lower=0)),("half term",.5*d.raw.clip(lower=0)),("three times",3*d.raw.clip(lower=0)),("no clip",np.maximum(d.raw,-v))):
            w=np.where(z,0,v+c); cov=np.mean(np.where(z,e.abs()<1e-9,e**2<=3.8415*w)); se=np.sqrt(np.maximum(w,0))
            rows.append((nm,len(d),t,mut,cov,se.mean()/e.std(),np.sqrt(w[~z].mean()/np.mean(e[~z]**2)),np.std(se)/se.mean()))
r=pd.DataFrame(rows,columns="cell draws target rule cover study_ratio pilot_ratio cv_se".split()).round(3)
print(r.pivot_table(index=["cell","draws","target"],columns="rule",values="cover").to_string()); print(r.pivot_table(index=["cell","draws","target"],columns="rule",values="study_ratio").to_string()); print(r[r.rule=="shipped"].to_string())
