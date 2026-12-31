import sys,random,math,itertools
sys.path.append('scratch')
from gates import r,f,parse,kurt,pd,np
from scipy.special import betaincinv,ndtr
from math import sqrt,exp
looks=[1000,2000,3000,5000,8000]
flags=pd.read_csv('scratch/flags.csv',index_col=0)
def limits(v,n,z,k,impute=False):
 def bias(e=None):
  l=v['nb']+(e is not None)
  u=(v['be1']+(e or 0))/l
  sd=sqrt((v['be2']+(e or 0)**2-l*u*u)/(l-1))
  return u,sd,z*sd/sqrt(l)
 mu,sd,half=bias()
 low,high=(mu-half)/sd,(mu+half)/sd
 def ratios(e=0,c=0,i=0,add=0):
  q=v['nq']+add
  I=v['qi1']+i
  C=v['qc1']+c
  paired=(v['qi2']+i*i)/I**2+(v['qc2']+c*c)/C**2-2*(v['qic']+i*c)/(I*C)
  p=v['np']+add
  a,b,d,h=[(v['pe'+str(j)]+e**j)/p for j in range(1,5)]
  var=b-a*a
  fourth=h-4*a*d+6*a*a*b-3*a**4
  s=(v['ps1']+c)/p
  cross=(v['pse2']+c*e**2-2*a*(v['pse1']+c*e))/p+a*a*s
  vl=(v['ps2']+c*c)/p/s**2-1+(fourth/var**2-1)/4-(cross/(s*var)-1)
  return I/C*exp(z*sqrt(paired)),s*sqrt((p-1)/(p*var))*exp(z*sqrt(vl/p))
 c1,c2=ratios()
 if impute and k:
  assert k==1
  choices=[v['emin'],v['emax']]
  lo,hi=[],[]
  for e in choices:
   m,_,h=bias(e)
   lo.append((m-h)/sd)
   hi.append((m+h)/sd)
  low,high=min(lo),max(hi)
  opts=[ratios(e,c,v['sitmax'],1) for e,c in itertools.product(choices+[mu],[v['scmin'],v['scmax']])]
  c1,c2=map(max,zip(*opts))
 hits=v['hits__t_reference']
 cov=betaincinv(hits,n-hits+1,ndtr(-z))
 loss=betaincinv(k+1,n-k,ndtr(3.89))
 return [cov,low,high,c1,c2,loss]
def margins(x,licensed):
 g,l,h,i,s,_=x
 return [.0+g-.90,l+.25,.25-h,.8-i if licensed else 1,1.2-s]
def passes(x,lic):
 y=margins(x,lic)
 return min(y)>=0 and y[3]>0
results={}
checks=0
for path in sorted((r/'union/keys').glob('*/property-moments.parquet')):
 t=pd.read_parquet(path)
 l=pd.read_csv(path.with_name('property-lost.csv'),keep_default_na=False)
 for c,g in t.groupby('cell'):
  if c not in flags.index:continue
  lic,heavy=flags.loc[c]
  for block,n in enumerate(looks,1):
   group=g[g.block<=block]
   v=group.sum(numeric_only=True).to_dict()
   for k in ['emin','scmin','emax','scmax','sitmax']:v[k]=getattr(group[k],k[-3:])()
   lost=int(n-v['present'])
   assert lost==sum((l.fit==c.split('-')[0])&(l.replicate<n)&l.estimand.isin(['',parse(c)[4]]))
   final=n==8000
   z=2.584 if final else 3.89
   x=limits(v,n,z,lost)
   y=limits(v,n,z,lost,True) if lost else x
   checks+=1
   ok=lost<=80 if final else x[-1]<=.01 and not heavy and kurt(v)<=20
   if ok and v['nonfinite']==0 and passes(y,lic):
    results[c]=[n,lost,*x,*y,min(margins(y,lic)),lic]
    break
   assert not final and (n<3000 or (not v['nonfinite'] and passes(limits(v,n,-3.29,lost),lic) and (not lost or betaincinv(lost,n-lost+1,ndtr(-3.29))<=.01))),c
  assert c in results
csv=pd.read_csv(f/'six-cells.csv',index_col=0)
names=list(csv.columns[3:])
out=pd.DataFrame.from_dict(results,orient='index',columns=['look','lost',*names,*['worst_'+k for k in names],'gap','licensed']).sort_index()
out.to_csv('scratch/independent.csv')
print(len(out),'cells',checks,'looks',out.look.value_counts().to_dict())
assert list(out.index)==list(csv.index) and (csv.decision=='pass').all()
assert (out.look==csv.look).all() and (out.lost==csv.lost).all()
export=out.assign(decision='pass')[csv.columns].round(5).rename_axis('cell').to_csv(float_format='%.4f',lineterminator='\n')
print('exact CSV',export.encode()==(f/'six-cells.csv').read_bytes())
full=pd.read_csv('scratch/all.csv',index_col=0).loc[out.index]
print('max error',(full[names]-out[names]).abs().max().to_dict())
assert np.allclose(full[names],out[names],atol=1e-10,rtol=0)
print('worst',out.G1_pass_bound.min(),out['worst_G2-_pass_bound'].min(),out['worst_G2+_pass_bound'].max(),out.loc[out.licensed,'worst_C1_pass_bound'].max(),out.worst_C2_pass_bound.max())
out['line']=range(2,2+len(out))
for group in [out.nsmallest(5,'gap'),out.nlargest(5,'C2_pass_bound'),out.loc[random.Random(353).sample(list(out.index),10)],out[out.lost>0]]:
 print(group[['line','look','lost',*names,'gap','licensed']].round(7).to_string(index=False))
print(out[out.lost>0].filter(regex='^worst').round(7).to_string(index=False))

