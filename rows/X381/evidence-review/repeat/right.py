from sweep import *
from scipy.special import expit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LogisticRegression
orig=ec._log_ratio_numerators
def fix(scores,b):
 t,r=orig(scores,b)
 s,z=[a.raw for a in scores];h=s-z
 t[:,5]=ec._softplus_change(-z,-h)/np.max(abs(h))
 r[:,5]=ec._softplus_change(z,h)/np.max(abs(h))
 return t,r
def one(n,i,scale,eps):
 d=frame(pattern(n,0.,1.),seed=i)
 w=d.W.to_numpy();b=(abs(w)>.5)*1.;s=.15+.25*w;z=s+eps*(2*b-1)
 d.Y=np.random.default_rng(700+i).binomial(1,expit(-.4+.6*w+d.A*(.3+.8*b)))
 run=hold(d.assign(S=b),scale,outcome_learner=make_pipeline(PolynomialFeatures(2,include_bias=False),LogisticRegression(C=100)),cross_fit=True,n_folds=3)
 a=run(s,z);e=list(a.rows())[-1][-1];se=e.plugin_std_error
 w=np.arange(-10000,10000,dtype=float)/10000+.00005
 b=(abs(w)>.5)*1.;s=.15+.25*w;z=s+eps*(2*b-1)
 if scale=="difference":
  x,y=-2*(s-z),2*(s-z);v=(s-z)*(s+z)
 else:
  x=np.log1p(expit(-z)*np.expm1(z-s))
  y=np.log1p(expit(z)*np.expm1(s-z));v=0.
 t=expit(-.1+.6*w+.8*b);r=expit(-.4+.6*w)
 truth=np.mean(t*x+r*y+v)
 return [a.status==a.compared.status=="supported",a.span["rank"],a.span["out_of_span"],truth/eps,e.psi/eps,se/eps,abs(e.psi-truth)/(se or 1e-99),not e.plugin_interval[0]<=truth<=e.plugin_interval[1]]
for scale in ["log_ratio","difference"]:
 for mode in (["base"] if BASE else ["trial","fix"]):
  ec._log_ratio_numerators=fix if mode=="fix" else orig
  if mode=="fix" and scale=="difference":
   raw=ec._difference_columns
   def corrected(a):
    c=raw(a);h=c[:,1]-c[:,2];c[:,2]=h/max(abs(h));return c
   ec._difference_columns=corrected
  for eps in [1e-11]:
   a=np.array([one(1200,i,scale,eps) for i in range(40)])
   print(scale,mode,eps,"support,misses",int(sum(a[:,0])),int(sum(a[:,-1])), "sd,mean se",a[:,4].std(ddof=1),a[:,5].mean(),"first",a[0],"max gap",round(max(a[:,-2]),3))




