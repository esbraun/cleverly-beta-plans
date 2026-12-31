from common import *
saved=[]
original=l.fit
def capture(*a,**kw):
 f=original(*a,**kw)
 saved.append(f)
 return f
with patch.object(l,'fit',capture):
 draw=s.pair('C7',41,712349)
rows=s.arm_rows(draw)
print('pairs',len(s.pairs(pd.DataFrame(rows),'C7')))
for row,fit in zip(rows,reversed(saved)):
 d=json.loads(row['detail'])
 raw=fit.retention.factors[:,0]; bounded=fit.retention.cumulative[:,0]
 print(row['arm'],'actual prefix (total, clipped, zeros, min)',len(raw),int((raw!=bounded).sum()),int((raw==0).sum()),float(raw.min()))
 print('detail keys',list(d),'row clipped',row['clipped'],'node histories',d['history'],'warnings',d['warnings'])
 print('terms',len(d['terms']),row['shown'],row['reads'],row['other_covered'])
# two possible public intervals with opposite coverage of the same non-target
name='blip_projection[A2:1.0:intercept]'
value=draw['reference']['values'][name]
truth=s.truth_of('C7',name)
outputs=[]
for delta in (-1e-10,1e-10):
 value['public']=[truth+delta,truth+.1]
 record=s.arm_rows(draw)[1]
 outputs.append(record['detail'])
 print('public hit',s._covers(value['public'],truth),json.loads(record['detail'])['terms'][name][6])
print('same detail',outputs[0]==outputs[1])
