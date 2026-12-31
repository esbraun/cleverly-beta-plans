from common import *
from threadpoolctl import threadpool_info
print([(lib.get('architecture'),lib['num_threads']) for lib in threadpool_info()])
print('digest',p._code())
for key in ('C8','I8','C9','S4','O','C4'):
 y,f=p.read(Path('scratch/cross'),[(key,0,50)])
 probe((key,float(y.truth[0]),float(s.truth_of(key,l.target(key)))),lambda:len(s.pairs(y,key)))
for lost in [None,7]:
 with pytest.MonkeyPatch.context() as m:
  t.test_one_lost_draw_turns_every_gated_cell_of_its_stream_red(m,temp(),lost)
  print('shared accounting passed',lost)
for lead in (180,181):
 x=t._rows('C4',6000,1,caught=1,reference=5600/6000,hit_caught=(5600-lead)/6000)
 with patch.object(p,'STREAMS',('C4',)):
  print(lead,p.decisions(x).decision.tolist())
with patch.object(p,'STREAMS',('C4','S1')):
 y=t._rows('S1',6000,1,**t.GOOD['S1'])
 f=pd.DataFrame(dict(stream='C4',replicate=range(6000)))
 print('all failed C4',p.decisions(y,f)[['stream','predictive','decision']].values.tolist())
# endpoint equal to truth on either side
v=t._rows('C4',10,1,reference=1,hit_caught=1,caught=1)
v['low']=np.minimum(v.psi-2,v.truth)
v['high']=np.maximum(v.psi+2,v.truth)
v.loc[v.psi>v.truth,'low']=v.truth
v.loc[v.psi<v.truth,'high']=v.truth
v.to_parquet('scratch/edge.parquet')
print('both edges',s.pairs(pd.read_parquet('scratch/edge.parquet'),'C4')[['hit','reference']].sum().tolist())
# withheld reference
v.loc[v.arm=='open',['shown','other_covered','other_low','other_high','ratio','reach','status']]=[0,-1,np.nan,np.nan,.9,1.,s.TRUNCATED]
print('withheld',s.pairs(v,'C4')[['reference','reference_shown','reference_public_hit']].sum().tolist())
# only two shown with equal point among 6000, rest caught
x=t._rows('C4',6000,1,caught=5998/6000,reference=.95,hit_caught=.80,hit=1)
x.loc[(x.arm=='bounded')&(x.shown==1),'psi']=x.truth[0]
with patch.object(p,'STREAMS',('C4',)):
 print('equal centers decision',p.decisions(x).decision.tolist())
 probe('equal centers tables',lambda:list(p.tables(x,pd.DataFrame(columns=['stream','replicate']))))
# missing term names versus terms with no truth
v=t._rows('E2',4,1)
print('E2',json.loads(v.terms[0]))
d=json.loads(v.terms[0]);d.pop(next(iter(d)))
v.loc[0,'terms']=json.dumps(d)
probe('missing required name',lambda:len(s.pairs(v,'E2')))

