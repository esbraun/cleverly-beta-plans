"""The direct cells draw inside the fit callback."""
from point import *
from tests.studies import learner_assessment_longitudinal as s
from tests.studies import _learner_assessment_longitudinal_laws as laws
k='learner_assessment_longitudinal'
for ix,z in enumerate(json.loads((D/f'{k}.G.json').read_text())):
    tag=z[1];kind,pipeline,stream=tag
    if kind!='direct':continue
    name,n=pipeline.split('@')
    law=laws.PIPELINES[name].law
    p=D/f'{k}.G.0.{ix}.tsv'
    old=p.read_text().splitlines() if p.exists() else []
    if old and not p.read_bytes().endswith(b'\n'):
        old.pop();p.write_text(''.join(x+'\n' for x in old),newline='\n')
    start=int(old[-1].split('\t')[1]) if old else 0
    with p.open('a',newline='\n') as out:
        for j in range(start,z[2],250):
            low=int(n);hits=[]
            for b in range(j,min(j+250,z[2])):
                f=laws.draw(law,int(n),s.draw_seed(stream,pipeline,b))
                y=f.Y.to_numpy();m=np.isfinite(y)
                sets=[m]
                if law=='LC' and 'IPSI' not in name:
                    sets=[m&(f.A1.to_numpy()==a)&(f.A2.to_numpy()==a)&(f.A3.to_numpy()==a) for a in (0,1)]
                for i,rows in enumerate(sets):
                    v=y[rows];low=min(low,len(v))
                    if len(v)==0 or np.ptp(v)<=8*np.finfo(float).eps*np.nanmax(abs(y)):hits.append([b,i])
            print('/'.join(tag),b+1,low,json.dumps(hits),time.process_time(),file=out,sep='\t',flush=True)
    print(name,z[2],time.process_time(),flush=True)
