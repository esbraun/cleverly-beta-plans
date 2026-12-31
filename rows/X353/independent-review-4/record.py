from pathlib import Path
import hashlib,json,csv,collections,datetime
r=Path('scratch/read')
log=Path('record/six-floors.log').read_bytes()
lines=log.splitlines(keepends=True)
prefix={}
for n in range(len(lines)+1):
 p=b''.join(lines[:n])
 prefix[hashlib.sha1(b'blob %d\0'%len(p)+p).hexdigest()]=n
print('prior log prefixes',[prefix.get(h) for h in Path('scratch/logs.txt').read_text().splitlines()])
code=json.loads((r/'run.json').read_text())
streams=collections.Counter()
assert len(lines)==219 and lines[-1].strip()==b'finished' and lines[111].strip()==b'106 property keys'
print(lines[72])
times=[]
for phase,base,start,count in [('pilot',r/'pilot',0,72),('step',r/'step',73,38),('key',r/'union/keys',112,106)]:
 seen=set()
 cpu=0
 prev=0
 draws=0
 for j,line in enumerate(lines[start:start+count],1):
  w=line.decode().split()
  assert w[:4]==[phase,str(j),'of',str(count)] and w[-1]=='min' and len(w)==7 and float(w[5])>=prev
  prev=float(w[5])
  label=w[4]
  assert label not in seen
  seen.add(label)
  folder=base/label
  seal=folder/'seal.json'
  times.append(seal.stat().st_mtime)
  a=json.loads(seal.read_text())
  s=a['stamp']
  assert all(s[k]==v for k,v in code.items())
  assert s['stream']==(phase if phase!='key' else 'property-step' if '_step' in label else 'property')
  streams[s['stream']]+=1
  for name,h in a['files'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==h
  for row in csv.DictReader((folder/'key.csv').open()):
   cpu+=float(row['cpu_seconds'])
   n=int(row['replicates'])
   draws+=n
   ranges=[]
   lo=0
   for end in ([400] if phase!='key' else [1000,2000,3000,5000,8000]):
    ranges.extend([[i,min(i+400,end)] for i in range(lo,end,400)])
    lo=end
    if n==end:break
   assert a['draws'][row['fit']]==ranges
  for loss in csv.DictReader((folder/'property-lost.csv').open()):
   print(phase,label,loss['replicate'],loss['error'],repr(loss['estimand']))
 assert seen=={p.name for p in base.iterdir()}
 print(phase,count,prev,'min',round(cpu/3600,3),'CPU h',draws,'fit draws')
print(streams,'out of order seals',sum(x>y for x,y in zip(times,times[1:])))
print('run.json to last seal min',(times[-1]-(r/'run.json').stat().st_mtime)/60)

