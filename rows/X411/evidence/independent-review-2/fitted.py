import numpy as np
from tests.studies import few_cluster_longitudinal_designs as S, clustered_panel_laws as L
def count(f,D,m,r,a):
 c=np.ones(len(f)); out=[]
 for t in range(D.nodes):
  g=m.treatment[t][r]*m.censoring[t][r]; z=c>0
  v=c[z]**2/g[z]; k=np.argsort(-v); s=v[k].cumsum()
  out.append(g[z][k][:s.searchsorted(s[-1]/2)+1].sum())
  on=(f['A'+str(t+1)].values==a)&(f['C'+str(t+1)].values==1)
  c=np.where(on,c/g,0)
 return min(out)
for j,l in [(10,3),(10,2),(39,2),(20,3)]:
 D=L.DESIGNS_BY_NAME[f'k2_l{l}_censored_end']
 for family in ['ltmle_in_sample','ltmle_cross_fitted']:
  rows=[]
  for i in range(40):
   f=L.draw(D,j,'equal40',842000+i)
   r,drop=S.fit_draw(D,f,j,family,'estimated',exclude=('first','middle','rule','adverse','stochastic'))
   if drop:continue
   x=count(f,D,r.mechanism,'never',0); y=count(f,D,r.mechanism,'always',l-1)
   rows.append([x,y,min(x,y)])
  z=np.array(rows)
  print(j,l,family,len(z),np.median(z,axis=0).round(2),(z<20).sum(axis=0),flush=True)
