import pickle,pandas as pd,numpy as np
exec(open('pre.py').read())
tr=b.drop_duplicates(['law','term']).set_index(['law','term']).truth
D={}
for v in('rec','base','build'):
  r=[x for x in pickle.load(open(f'dg_{v}.pkl','rb'))]
  print(v,'errors',[x[5][:90] for x in r if x[4]=='ERR'][:3])
  d=pd.DataFrame([x[:10] for x in r if x[4]!='ERR'],columns='fit law J j k psi se st sup ci'.split());d['term']=d.k.str.extract(r'\[(.*)\]')[0]
  t=[tr[l,m] for l,m in zip(d.law,d.term)]
  d['cov']=[int(c is not None and c[0]<=x<=c[1]) for c,x in zip(d.ci,t)];d['w']=[c[1]-c[0] if c is not None else np.nan for c in d.ci];d['err']=(d.psi-t).abs()
  D[v]=d.set_index(['fit','law','J','k','j'])
x=D['rec'].join(D['base'],rsuffix='_b').join(D['build'],rsuffix='_n')
print('status base',x.st_b.value_counts().to_dict());print('status rec',x.st.value_counts().to_dict());print('status build',x.st_n.value_counts().to_dict())
print('max |psi rec-build|/se',((x.psi-x.psi_n).abs()/x.se).quantile([.5,.99,.999]).tolist(),'base-build pts',(x.psi_b-x.psi_n).abs().max())
e=x[x.index.get_level_values(0).str.contains('estimated')];print('estimated base==build',(e.se_b.fillna(-1)==e.se_n.fillna(-1)).all(),(e.sup_b==e.sup_n).all())
y=x.reset_index();y['shownmiss']=0
g=y.groupby(['fit','term','law','J']).agg(rec=('cov','mean'),base=('cov_b','mean'),build=('cov_n','mean'),shr=('sup','mean'),shb=('sup_b','mean'),shn=('sup_n','mean'),wr=('w','median'),wb=('w_b','median'),wn=('w_n','median'))
print(g.loc[g.index.get_level_values('term')=='W1'].round(3).to_string())
k=y[y.fit.str.contains('known')]
print('build v base known: lost',(k.sup_b&~k.sup_n).sum(),'gained',(~k.sup_b&k.sup_n).sum(),'hits',k.cov_b.sum(),k.cov_n.sum(),len(k))
lost=y[y.sup&~y.sup_n];kept=y[y.sup&y.sup_n]
print('lost since record',len(lost),'their old coverage',lost['cov'].mean(),'med old width',lost.w.median(),'med abs err',lost.err.median(),'kept width',kept.w.median(),kept.err.median(),'status',lost.st_n.value_counts().to_dict())
lost[lost.st_n=='few_deciding_units_plugin'].head(400).to_pickle('lost.pkl')
