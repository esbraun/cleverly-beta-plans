from tests.unit import test_msm_cumulative_bound_design as t
s,p,l,r=t.study,t.pilot,t.law,t.properties
print(p._code()[:12])
for phase in (1,2):
 print(phase,sum(s.draws(k,phase) for k in l.STREAMS))
print(len(p.blocks(p.STREAMS)),len(p.blocks(p.STREAMS,(1,8))))
import numpy as np, pandas as pd, math
from scipy.stats import beta,binom
from scipy.special import betaln,gammaln,logsumexp
def probe(label,fn):
 try: print(label,fn())
 except Exception as e: print(label,type(e).__name__,str(e)[:100])
def judge(x):
 return dict(zip((a:=s.gate_table(x)).gate,a.verdict))
def verdict(x):
 return r.cell_verdicts(t._property_rows(x))
x=t._rows('C4',16000,**t.GOOD['C4'])
y=t._rows('S1',16000,**t.GOOD['S1'])
probe('off',lambda:judge(t._rows('C4',16000)))
probe('all hidden S1',lambda:judge(t._rows('S1',16000,caught=1)))
probe('all hidden Mix',lambda:judge(t._rows('Mix',80000,caught=1)))
probe('wrong status',lambda:judge(x.assign(shown=1)))
probe('wrong term',lambda:verdict(x.assign(terms='{"msm_regimen[never]":"110011000","msm_regimen[first]":"101101000"}')))
probe('C4 as C5',lambda:verdict(x.assign(stream='C5')))
bad=t._rows('S1',16000,hit=.7)
probe('bad coverage',lambda:verdict(bad))
probe('missing hits and ratio',lambda:verdict(bad.assign(covered=np.nan,ratio=np.nan)))
probe('O missing terms',lambda:verdict(t._rows('O',16000,**t.GOOD['O']).assign(terms='{}')))
for ph in (0,1,2,3,4):
 probe(('C4 alone',ph),lambda:verdict(x.assign(phase=ph)))
probe('partial',lambda:verdict(x[x.replicate!=5]))
probe('repeat',lambda:verdict(pd.concat([x,x])))
probe('mixed stream phases',lambda:verdict(pd.concat([x,y.assign(phase=4)])))
probe('shift id',lambda:verdict(x.assign(replicate=x.replicate+100)))
probe('mixed phase',lambda:verdict(x.assign(phase=np.where(x.replicate==1,4,2))))
probe('failed metadata',lambda:r.summarize_properties(t._property_rows(x).assign(requested_replicates=16001,failed_replicates=1)).passed.tolist())
for base,g in [(y,s.gates('S1')[1]),(x,s.gates('C4')[2])]:
 for k in (g.minimum,g.minimum-1):
  z=base.copy()
  event=(z.replicate<k)|(z.replicate>=15000)
  z.loc[z.arm=='bounded','covered']=(event if g.event=='hit' else ~event).astype(int)
  raw=z[(z.arm=='bounded')&(z.replicate<15000)].covered.sum()
  row=s.gate_table(z).set_index('gate').loc[g.name]
  print(g.name,raw,'hits',15000-raw,'misses',beta.ppf(.005,k,15001-k),binom.sf(k-1,15000,g.null),row['first'],row.required,row.verdict)
print('gates',sum(len(s.gates(k)) for k in l.STREAMS))
for g in { (g.n,g.minimum):g for k in l.STREAMS for g in s.gates(k)}.values():
 n,k=g.n,g.minimum
 if g.null: assert binom.sf(k-1,n,g.null)<=.005<binom.sf(k-2,n,g.null)
 print(n,k,g.null,g.adverse,binom.sf(k-1,n,g.adverse))
g=s.gates('Mix')[-1]
h,m=47800,52560
a,b=h+.5,m-h+.5
j=np.arange(g.minimum,g.n+1)
print('predictive',h,m,np.exp(logsumexp(gammaln(g.n+1)-gammaln(j+1)-gammaln(g.n-j+1)+betaln(a+j,b+g.n-j)-betaln(a,b))),g.read(pd.DataFrame(dict(added=True,hit=np.arange(m)<h)))['predictive'])
print('E2 overlap',sum(1 for key,start,stop in p.blocks(p.STREAMS) if key=='E2' for i in range(start,stop) if 2000<=i<6000 and list(l.seeds(key,1,i)[0].entropy)==[338903,1,19,i,1]))
