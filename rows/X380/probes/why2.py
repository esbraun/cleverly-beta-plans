"""After the reading: the shown errors over 10 times the median under the second rule, and the first-order, main and capped values beside them."""
import glob,pickle,numpy as np
for f in sorted(glob.glob('/tmp/x380/cf2~ltmle*k3_l*')):
    ok=[r for r in pickle.load(open(f,'rb')) if len(r)>3 and r[3]]; c=lambda k,i:np.array([np.concatenate([z[k][i] for z in r[3]]) for r in ok]); d=np.array([np.concatenate([z["df"] for z in r[3]]) for r in ok])
    m,n,L,a,s=c("main",0),c("none",0),c("main",1),c(.01,0),c(.01,2); sh=(d>=2)&(L<=.01); new=a/np.sqrt(1-np.minimum(s,.1)); ok2=sh&(s<=.1)&(c(.01,1)<=.01)
    print(f.split('~')[2],"new/first-order over 3, 5, 10 in shown:",[int((new/n)[ok2].__gt__(x).sum()) for x in(3,5,10)],"of",ok2.sum())
    q=np.where(ok2,new/np.median(new,0),0); print("  capped share where withheld, quantiles .1 .5 .9",np.quantile(s[sh&(s>.1)],[.1,.5,.9]).round(2),"df there",np.quantile(d[sh&(s>.1)],[.1,.5,.9]).round(1))
    for i,j in np.argwhere(q>10)[:9]: print(f"   draw {ok[i][0]} coef {j}: se/median {q[i,j]:.1f} first-order/median {(n/np.median(n,0))[i,j]:.1f} new/first-order {(new/n)[i,j]:.1f} main/first-order {(m/n)[i,j]:.1f} capped {s[i,j]:.3f} df {d[i,j]:.1f}")
