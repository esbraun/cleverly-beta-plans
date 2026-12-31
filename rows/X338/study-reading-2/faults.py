from common import *
print(pd.__version__)
for key in ['S1','C4']:
 x=t._rows(key,6,1,**t.GOOD[key])
 for idx in [0,6]:
  passed=[]; refused=[]
  for col in x:
   v=x.copy()
   v.loc[idx,col]=np.nan
   try: s.pairs(v,key)
   except Exception as e: refused.append(col)
   else: passed.append(col)
  print(key,x.arm[idx],'accepted missing',passed,'refused',refused)
probe('zero smoke',lambda:len(r.payloads(0)))
x=t._rows('C4',6000,1,**t.GOOD['C4'])
with patch.object(p,'STREAMS',('C4',)):
 for tag,v in [('baseline',x),('shift',x.assign(replicate=x.replicate+50)),('repeat',pd.concat([x,x])),('short',x[x.replicate>0]),('missing hits',x.assign(covered=np.nan)),('missing status',x.assign(status=np.nan)),('missing terms',x.assign(terms=np.nan))]:
  probe(tag,lambda:p.decisions(v).decision.tolist())
 z=x.copy()
 code=json.loads(z.terms[0])
 code['msm_regimen[never]']='110011-00'
 z.loc[0,'terms']=json.dumps(code)
 probe('only first withheld, never shown in code',lambda:p.decisions(z).decision.tolist())
 for field in ['other_covered','status','before']:
  z=x.copy()
  z.loc[z.arm=='open',field]=0 if field=='other_covered' else s.TRUNCATED
  probe('wrong open '+field,lambda:p.decisions(z).decision.tolist())
 f=pd.DataFrame([dict(stream='C4',replicate=1,error='failed')])
 probe('one failure',lambda:p.decisions(x[x.replicate!=1],f).decision.tolist())
 probe('unknown failure',lambda:p.decisions(x,f.assign(stream='bad')).decision.tolist())
# Make 2% gross losses for W only
x=t._rows('O',16000,1,**t.GOOD['O'])
mask=(x.arm=='bounded')&(x.replicate<320)
def loss(v):
 d=json.loads(v);d['msm_regimen[W]']='101111000'
 return json.dumps(d)
x.loc[mask,'terms']=x.loc[mask,'terms'].map(loss)
with patch.object(p,'STREAMS',('O',)):
 for fault in ['intact','missing','invalid']:
  y=x.copy()
  if fault=='missing': y.loc[mask,'terms']=np.nan
  if fault=='invalid': y.loc[mask,'terms']=y.loc[mask,'terms'].str.replace('101111000','x01111000')
  probe('O '+fault,lambda:(s.ordinary(y),p.decisions(y).decision.tolist(),s.term_table(y).draws.tolist()))
for k in ['C6','I8','E2','C5','Mix']:
 v=t._rows(k,6,1)
 probe(k+' expected names / known',lambda:(len(l.names(k)),s.term_table(v).known.sum()//6))
for key in ['C4','C9','O','E2','Mix']:
 v=t._rows(key,4,1)
 a=v.truth[0]
 v.to_parquet('scratch/test.parquet')
 probe(key+' parquet',lambda:len(s.pairs(pd.read_parquet('scratch/test.parquet'),key)))
 z=pd.read_csv(io.StringIO(v.to_csv(index=False)))
 probe((key,'csv',float(a),float(z.truth[0])),lambda:len(s.pairs(z,key)))
 probe(key+' one ulp',lambda:len(s.pairs(v.assign(truth=np.nextafter(a,np.inf)),key)))

