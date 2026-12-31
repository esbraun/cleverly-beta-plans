from common import *
for key,i,phase in [('E2',2361,1),('C3',3101,2)]:
 print(key,'data identity',l.identity(key,phase,i),'split and learner',[int(seed.generate_state(1)[0]) for seed in l.seeds(key,phase,i)[1:]])
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 b=('C5',0,3)
 p._fit(b,d)
 x,f=p.read(d,[b,b])
 print('repeat read',len(x),len(f))
 probe('repeat pairs',lambda:len(s.pairs(x,'C5')))
x=t._rows('C4',6000,1,caught=5998/6000,reference=.95,hit_caught=.80,hit=1)
mask=(x.arm=='bounded')&(x.shown==1)
x.loc[mask,'psi']=x.truth[0]
x['se']=.01
x['psi']=x.truth+np.where(x.covered==1,0.004,0.03)*np.sign(x.psi-x.truth)
for col,sign in [('low',-1),('high',1)]:
 x[col]=x.psi+sign*s.NORMAL*x.se
 x['other_'+col]=x[col].where(x.shown==1)
with patch.object(p,'STREAMS',('C4',)):
 print('two equal shown',x.loc[mask,['psi','low','high','se']].values.tolist(),p.decisions(x).decision.tolist())
 probe('equal diagnostic',lambda:s.reading_table(x).shape)
 # true failure on reference gate, replace only open intervals with coherent intervals from a good draw set
 v=t._rows('C4',6000,1,caught=1,hit_caught=.80,reference=.85)
 w=t._rows('C4',6000,1,caught=1,hit_caught=.80,reference=.95)
 print('reference mismatch before',p.decisions(v).decision.tolist())
 m=v.arm=='open'
 v.loc[m]=w.loc[m]
 print('reference mismatch after',p.decisions(v).decision.tolist(),s.term_table(v).open_hits.unique(),s.pairs(v,'C4').reference.sum())
for k in ['C4','S1','E2','O','Mix']:
 x=t._rows(k,3,1)
 x.loc[0,'ratio']=np.nextafter(.95,0)
 x.loc[0,'reach']=np.nextafter(.65,0)
 codes=json.loads(x.terms[0])
 name=l.target(k)
 codes[name]=codes[name][:2]+'10'+codes[name][4:]
 x.loc[0,'terms']=json.dumps(codes)
 x.to_parquet('scratch/precise.parquet')
 print(k,'near cut survives',s.pairs(pd.read_parquet('scratch/precise.parquet'),k).added.tolist())
for fault in ['smoke','short','mixed']:
 t.test_only_a_whole_and_sound_declared_stream_can_pass(fault)
 print(fault,'test passed')
