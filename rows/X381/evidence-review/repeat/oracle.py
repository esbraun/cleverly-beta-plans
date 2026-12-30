from sweep import *
from scipy.special import expit
from collections import Counter
def q(w,a):
 return .5*(expit(-.4+.6*w+a*.3)+expit(-.4+.6*w+a*1.1))
def loading(s,z):
 return np.log1p(expit(-z)*np.expm1(z-s)),np.log1p(expit(z)*np.expm1(s-z))
w,g=np.polynomial.legendre.leggauss(48)
e,h=np.polynomial.hermite.hermgauss(12)
W=np.concatenate([(w-1)/2,(w+1)/2]);P=np.outer(np.tile(g,2)/4,h/np.sqrt(np.pi))
W=W[:,None];E=e[None,:]*np.sqrt(2)
def law(name):
 kind,amount=name.split();u=float(amount)
 s=1.*(W>0) if kind.startswith("binary") else .15+.25*W
 a,b=loading(s,s+u*(1 if kind=="shift" else E))
 t,r=q(W,1),q(W,0);v=a*t+b*r
 mu=(P*v).sum()
 var=(P*((v-mu)**2+2*(a*a*t*(1-t)+b*b*r*(1-r)))).sum()
 return mu,var
def oracle(n,i,name):
 d=frame(pattern(n,0.,1.),seed=i)
 s,z=next((s,z) for key,s,z in designs(d,np.random.default_rng(1000+i)) if key==name)
 x,y=loading(s,z);t,r=q(d.W,1),q(d.W,0)
 v=x*(t+2*d.A*(d.Y-t))+y*(r+2*(1-d.A)*(d.Y-r))
 return v.mean(),v.std()/np.sqrt(n)
def read(f):return [json.loads(x) for x in open("scratch/"+f+".jsonl")]
A,B=read("old"),read("new")
win=[];lose=[];moved=[];counts=Counter()
for a,b in zip(A,B,strict=True):
 assert a[:3]==b[:3]
 counts["old failures"]+=not a[4];counts["new failures"]+=not b[4]
 if b[3] and not a[3]:win.append(b)
 if a[3] and not b[3]:lose.append(b[:7])
 if a[3] and b[3] and b[2].startswith("shift") and not b[6] and not a[6]:
  x,y=np.array(a[-1]),np.array(b[-1]);gap=np.max(abs(x-y)/y[:,1:])
  if gap>1e-6:moved.append((gap,b[:7],a[4]))
print(len(A),counts,len(win),Counter(r[2] for r in win),lose,"moved",len(moved),sorted(moved,reverse=True)[:3])
out=[]
for b in win:
 n,i,name=b[:3]
 if not name.startswith(("binary+noise","noise","shift")):continue
 mu,var=law(name);sd=np.sqrt(var/n)
 p,se=b[-1][-1];o,os=oracle(n,i,name)
 out.append([name,n,i,b[4],b[5],p,se,o,os,mu,sd,abs(p-mu)<=1.96*se,abs(o-mu)<=1.96*os,se/sd,(p-o)/sd])
import pandas as pd
df=pd.DataFrame(out,columns="name n i rank distance p se oracle ose truth sd hit ref ratio gap".split())
df.to_csv("scratch/wins.csv",index=False,lineterminator="\n")
for name,g in [("all",df),*df.groupby("name")]:
 print(name,len(g),g.hit.sum(),g.ref.sum(),(g.ratio<.5).sum(),np.round(np.percentile(g.ratio,[0,50,100]),4),round(g.gap.abs().max(),3))
print(df.nsmallest(4,"ratio").to_string(index=False,lineterminator="\n"))

