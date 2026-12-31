from common import *
# B1: preserve the total of reference hits while swapping the codes of one hit and miss
k='C4'
x=t._rows(k,50,1,reference=.5).sample(frac=1,random_state=921)
print('shuffled',len(s.pairs(x,k)))
name=l.target(k)
bits={i:json.loads(v)[name][5] for i,v in x.loc[x.arm=='bounded','terms'].items()}
for digit in '01':
 i=next(i for i,b in bits.items() if b==digit)
 codes=json.loads(x.at[i,'terms'])
 a=codes[name]
 codes[name]=a[:5]+str(1-int(digit))+a[6:]
 x.at[i,'terms']=json.dumps(codes)
probe('equal totals, opposite references',lambda:len(s.pairs(x,k)))
v=t._rows('O',5,1)
a=json.loads(v.loc[0,'terms'])
a['msm_regimen[W]']='111111000'
v.loc[0,'terms']=json.dumps(a)
probe('W shown despite joint hit',lambda:len(s.pairs(v,'O')))
# stored truth at either endpoint where local truth would miss, on both intervals
for sign in [-1,1]:
 x=t._rows(k,6,1,hit=1,reference=1)
 base=x.truth.iloc[0]
 y=base+sign*1e-9
 while abs(y-base)>1e-9: y=np.nextafter(y,base)
 outside=np.nextafter(y,sign*np.inf)
 assert abs(outside-base)>1e-9
 x['truth']=y
 x['psi']=y+sign
 x['low']=min(y,y+2*sign);x['high']=max(y,y+2*sign)
 x['other_low']=x.low;x['other_high']=x.high
 print('inside',y-base,'local hits',sum((x.low<=base)&(base<=x.high)),'accepted',len(s.pairs(x,k)))
 probe(('outside',outside-base),lambda:len(s.pairs(x.assign(truth=outside),k)))
# Interrupt after parquet, before JSON. Run a real private C7 pair twice.
d=temp();(d/'blocks').mkdir()
b=('C7',11,12)
orig=Path.replace
actual=s.pair
def cut(self,path):
 if path.suffix=='.json': raise KeyboardInterrupt()
 return orig(self,path)
def private(k,i,ph):
 return actual(k,i,846731)
with patch.object(s,'pair',side_effect=private) as calls:
 with patch.object(Path,'replace',cut):
  try: p._fit(b,d)
  except KeyboardInterrupt: pass
 path=p._path(b,d)
 first=pd.read_parquet(path)
 assert len(first)==2 and p._record(b,d) is None
 probe('unfinished',lambda:p.read(d,[b]))
 print('replay failures',p._fit(b,d)['failures'])
 second=pd.read_parquet(path)
 pd.testing.assert_frame_equal(first.drop(columns='seconds'),second.drop(columns='seconds'),check_exact=True)
 p._fit(b,d)
 print('private phase 846731, fits',calls.call_count,'pairs',len(s.pairs(p.read(d,[b])[0],'C7')),'all columns except seconds identical')
 # corrupt arm with matching digest
 import hashlib
 second['arm']='open'
 second.to_parquet(path)
 meta=path.with_suffix('.json')
 rec=json.loads(meta.read_text())
 rec['rows']=hashlib.sha256(path.read_bytes()).hexdigest()
 meta.write_text(json.dumps(rec))
 print('duplicated arm record',p._record(b,d))
 probe('duplicated arm read',lambda:p.read(d,[b]))
