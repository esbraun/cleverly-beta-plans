from tests.studies import targeting_curves as s,targeting_curves_properties as p
import numpy as np
for k in ("B","U","D"):
 group=s.GROUP_BY_LABEL[k]
 hits=0
 probs=[]
 for i in range(group.replicates):
  f,_=p._draw(k,i)
  order=np.argsort(-f.S.to_numpy())
  a=f.A.to_numpy()[order];y=f.Y.to_numpy()[order]
  score=f.S.to_numpy()[order]
  w=f[["W1","W2","W3"]].to_numpy()[order]
  g=s.propensity(w)
  starts=np.searchsorted(-score,-score[::200])
  ends=np.searchsorted(-score,-score[199::200],side="right")
  take=np.r_[np.zeros(10,int),starts[1:],starts[::2]]
  stop=np.r_[ends,np.full(9,len(f)),ends[1::2]]
  def total(v):
   vals=np.r_[0,np.cumsum(v)]
   return vals[stop]-vals[take]
  def none(v):return np.exp(total(np.log1p(-v)))
  flat=False
  rows=[]
  for j,pr in enumerate([1-g,g]):
   q=s.binary_mean(w,j)
   rows.append(none(pr*q)+none(pr*(1-q))-none(pr))
   flat|=bool(np.any((total((a==j)&(y==1))==0)|(total((a==j)&(y==0))==0)))
  hits+=flat
  probs.append(rows)
 x=np.sum(probs,axis=0)
 print(k,len(probs),hits,x.max(),np.unravel_index(x.argmax(),x.shape),x.sum())
 np.savetxt("scratch/cut"+k+".txt",x)
