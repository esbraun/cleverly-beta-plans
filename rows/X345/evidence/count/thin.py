"""First attempts only. Aggregate attempts.csv identifies complete property streams."""
from point import *
from tests.studies import projection_thin_cells as thin,replicate_thin_projections as rep
from tests.studies.evidence.seeds import replicate_seed
from scipy.stats import binom
def count(mod,phase,name,n):
    k=mod.STUDY.artifacts.name
    cell=mod.CELLS[name];law=cell.law
    if getattr(law,'binary',False) or law.family in ('blip','hazard'):return
    if phase=='G' and cell.kind not in ('thin','dense'):return
    path=D/f'{k}.{phase}.first.{name}.tsv'
    attempts=pd.read_csv(mod.STUDY.artifacts/'attempts.csv').set_index('cell').attempts
    old=path.read_text().splitlines() if path.exists() else []
    if old and not path.read_bytes().endswith(b'\n'):
        old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
    start=int(old[-1].split('\t')[1]) if old else 0
    if start==n:return
    with path.open('a',newline='\n') as out:
        for j in range(start,n,500):
            hits=[];low=10**9;ex=0
            for b in range(j,min(j+500,n)):
                rng=mod.sample_rng(name,b,0) if phase=='G' else mod._primary_rng(replicate_seed(mod.STUDY,name,b),0)
                f=mod.laws.draw(law,rng)
                y=f.Y.to_numpy()
                tol=8*np.finfo(float).eps*np.max(abs(y))
                if law.family=='ltmle':
                    pairs=[(0,0),(1,1)]+([(1,0)] if mod is thin else [])
                    cells=[(f.A1.to_numpy()==a)&(f.A2.to_numpy()==z) for a,z in pairs]
                else:
                    a=f.A.to_numpy()
                    cells=[a==0,a==1]
                    if law.family in ('msm','score') or (mod is rep and law.terms==('V',)):
                        v=f.V.to_numpy()
                        cells.extend([(a==i)&(v==z) for i in range(2) for z in range(2)])
                        m=int(v.sum())
                        # Conditional on the modifier counts, exactly one in an arm.
                        for size in (m,len(y)-m):
                            ex+=sum(size*p*(1-p)**(size-1) for p in (.4,.6))
                for c,mask in enumerate(cells):
                    values=y[mask]
                    low=min(low,len(values))
                    if len(values)==0 or np.ptp(values)<=tol:hits.append([b,c,len(values)])
            print(name,b+1,low,json.dumps(hits),time.process_time(),b-j+1,ex,file=out,sep='\t',flush=True)
    print(k,phase,name,n,attempts.get(name) if phase=='G' else '?',round(time.process_time()),flush=True)
if __name__=='__main__':
    for p in ('P' if 'primary' in sys.argv else 'PG'):
        for mod in (thin,rep):
            if len(sys.argv)>1 and sys.argv[1:]!=['primary'] and mod.STUDY.artifacts.name not in sys.argv[1:]:continue
            for name,cell in mod.CELLS.items():
                if p=='P' and name not in mod.STUDY.scenarios:continue
                count(mod,p,name,mod.STUDY.replicates_of(mod.STUDY.implementation,name) if p=='P' else cell.kept)
