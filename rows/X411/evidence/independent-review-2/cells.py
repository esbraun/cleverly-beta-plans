import csv,re,numpy as np, pandas as pd
from tests.studies import clustered_panel_laws as L
def dec(c,g):
 if not len(g): return 0.
 v=c*c/g; i=np.argsort(-v); s=v[i].cumsum()
 return g[i][:s.searchsorted(s[-1]/2)+1].sum()
def count(f,D,r):
 c=np.ones(len(f)); m=np.inf
 for t,a in enumerate(r.level,1):
  l=f['L'+str(t)].values if t>1 else 0
  g=L.treatment_probabilities(D,f.W2,l)[:,a]
  on=f['A'+str(t)].values==a
  if D.censoring=='censored':
   g*=1-L.censoring_probability(f.W1,l)
   on &= f['C'+str(t)].values==1
  z=c>0; m=min(m,dec(c[z],g[z])); c=np.where(on,c/g,0)
 return m
pat=r'(.+?)-(k\d_l[23]_(none|censored)_end)-(ey|ate)_regimen\[(never|always|middle|first)(?: vs (never|always))?\]__equal40__j(\d+)__t_reference'
rows=[]
with open('tmle/tests/canonical/few_cluster_longitudinal_designs/properties.csv') as h:
 for a in csv.DictReader(h):
  m=re.fullmatch(pat,a['cell'])
  if not m: continue
  e,d,c,k,r,b,j=m.groups()
  if c=='none' and (k!='ey' or r=='first'): continue
  assert a['role']=='positive'
  shown=(int(a['replicates'])-int(a['withheld_draws']))/int(a['requested_draws'])
  if shown>=.98: rows.append((d,int(j),c,k,e,r,b or r,float(a['all_draw_coverage'])/shown))
p=pd.DataFrame(rows,columns='d j c k e r b cov'.split())
for (d,j),q in p.groupby(['d','j']):
 D=L.DESIGNS_BY_NAME[d]; v={r.name:[] for r in L.regimens(D) if r.kind=='static'}
 for i in range(20):
  f=L.draw(D,j,'equal40',(70000 if D.censoring=='none' else 834100)+i)
  for r in L.regimens(D):
   if r.name in v:v[r.name].append(count(f,D,r))
 for idx,a in q.iterrows():
  w=np.minimum(v[a.r],v[a.b]); p.loc[idx,'cnt']=np.median(w);p.loc[idx,'fire']=(w<20).mean()
p.to_csv('scratch/cells.csv',index=False)
for (c,k),q in p.groupby(['c','k']):
 print(c,k,len(q),q.duplicated(['d','j','e','r','b']).sum())
 for n in (10,20):
  z=q.cnt<n; bad=q['cov']<.90
  print(n,'bad flagged/all',sum(z&bad),sum(bad),'other flagged/all',sum(z&~bad),sum(~bad),'min unmarked',q['cov'][~z].min(),'flagged >=.94',sum(z&(q['cov']>=.94)),sum(q['cov']>=.94))
 print('bad lowest fire',q[bad].nsmallest(2,'fire').to_string(index=False))
 print('low count high cov',q[z].nlargest(1,'cov').to_string(index=False))
 if c=='none':print('over20',sum(q.cnt>20),sum((q.cnt>20)&(q.j<20)))
