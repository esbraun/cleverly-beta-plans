import sys,pandas as pd,numpy as np
from read import *
from scipy.stats import t
out=[]
for k in sys.argv[1:]:
    try: d=pd.read_csv(k+".csv")
    except FileNotFoundError: continue
    x=d[d.shown==1].copy()
    if not len(x): continue
    T=np.log(x.truth);r,on=rules(x);S=(x.lab=="supported").values
    y=np.log(x.psi);s=x.se;q=t.ppf(.975,x.ref.fillna(np.inf));m=x.mar;a=x.acc
    c=a*K-(x.v1-x.v0)/(2*np.sqrt(x.v))*s/np.sqrt(x.v)*z*z
    def R(c): return y-s*(q+np.maximum(0,-c))-m,y+s*(q+np.maximum(0,c))+m
    V=dict(old=r["old"],plan=r["plan"],sw_a=R(np.where(on,a*K,0)),sw_c=R(np.where(on,c,0)),ramp=r["ramp"])
    L0,H0=r["old"]; row=dict(law=k,N=len(d),sup=int(S.sum()),on=on.mean())
    for n,(l,h) in V.items():
        hit=np.asarray((l<=T)&(h>=T)); row[n+"_cs"]=hit[S].mean() if S.any() else np.nan; row[n+"_all"]=hit.sum()/len(d); row[n+"_len"]=np.mean((h-l)/(H0-L0)); row[n+"_rej"]=np.mean((l>0)|(h<0)); row[n+"_mx"]=max(np.mean(l>T),np.mean(h<T))
    out.append(row)
o=pd.DataFrame(out).set_index("law")
print(o[["N","sup","on"]].round(3).T.to_string())
for f in("cs","all","len","rej","mx"): print("==",f);print(o[[n+"_"+f for n in("old","plan","sw_a","sw_c","ramp")]].round(4).to_string())
