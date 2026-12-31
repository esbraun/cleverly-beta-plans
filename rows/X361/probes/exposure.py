"""python exposure.py, run beside studies.py. Count committed table rows, no row-level replay."""
from studies import classify, registered, Path, csv, Counter
from rule import simple,declare
from tests.studies import canonical_drtmle as D, drtmle_foldwise as F, drtmle_one_wrong as L
from tests.studies import drtmle_foldwise_properties as P
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
import subprocess, time

# Primary configuration and property overrides from the runners, as indexed in the plan.
all_cells={'drtmle','multi_arm_drtmle','drtmle_stratified','drtmle_foldwise',
           'drtmle_foldwise_n1500','stratified_drtmle_foldwise','multi_arm_drtmle_foldwise'}
paper={cell:spec for group in P.GROUPS.values() for family,cell,role,spec in group.fits}
def profile(d,kind,r):
    cell=r.get('cell','')
    if classify(d,kind,r)=='arm':
        if d=='drtmle_one_wrong': return 'known','cubic'
        if d.startswith('few_cluster'): return 'known','column'
        if d=='clustered_arm_reference': return 'known','GLM'
        return 'known','linear'
    if kind=='primary' and not r.get('implementation','').startswith('cleverly'): return
    if d in all_cells:
        if d=='drtmle_foldwise' and cell in paper:
            return 'estimated',paper[cell]
        return 'estimated','linear' if d in ('multi_arm_drtmle','multi_arm_drtmle_foldwise') or cell.startswith('multi_arm_drtmle') else 'column'
    if kind!='property': return
    if d=='drtmle_one_wrong' and cell.startswith('q_'): return 'estimated','cubic'
    if d=='small_sample_wald' and cell.startswith(('drtmle_v2','nonh1_')):
        return 'estimated','column' if cell.startswith('drtmle') else 'cubic'
    if d=='default_bands' and cell.startswith(('drtmle__','multi_arm_drtmle__')):
        return 'estimated','linear' if cell.startswith('multi') else 'column'
    if d=='refuter_calibration_point' and cell.startswith('D2__'): return 'estimated','linear'
    if d=='ltmle_few_cluster' and cell.startswith('drtmle_crossfit'): return 'estimated','column'
    if d=='clustered_unequal_cvtmle' and cell.endswith('_drtmle'): return 'estimated','column'

def wide(spec):
    a,b,c={
        'linear':(LinearRegression(),LogisticRegression(),LinearRegression()),
        'GLM':(GLM(family='gaussian'),GLM(family='binomial'),GLM(family='gaussian')),
        'column':(LinearRegression(),D.ColumnLogistic(),LinearRegression()),
        'cubic':(L.CubicLeastSquares(),L.CubicLogistic(),L.CubicLeastSquares())
    }[spec] if isinstance(spec,str) else F._reduced_learners(spec)
    bi=getattr(spec,'reduction',None)=='bivariate'
    return not (simple(a,1) and simple(b,2 if bi else 1) and (bi or simple(c,1)))

def scan():
    start=time.process_time()
    registry=registered()
    base=Path(D.__file__).parents[2]
    skipped=subprocess.check_output(['git','ls-files','-t','tests/canonical'],cwd=base,text=True)
    excluded=Counter(s.split('/')[2] for s in skipped.splitlines() if s.startswith('S '))
    bystudy={}
    moves=[]
    for item in registry:
        counts=Counter()
        d=Path(item.artifacts)
        for kind,name in [('primary','summary.csv'),('property','properties.csv')]:
            with (d/name).open(encoding='utf-8-sig',newline='') as h:
                for r in csv.DictReader(h):
                    target=profile(d.name,kind,r)
                    if target: counts[(*target,kind)]+=1
        bystudy[item.slug]=(d.name,counts)
    specs=set(k[1] for _,rows in bystudy.values() for k in rows)
    raw={k:wide(k) for k in specs}
    declare()
    final={k:wide(k) for k in specs}
    with open('exposure.csv','w',newline='') as h:
        out=csv.writer(h,lineterminator='\n')
        out.writerow('study known_primary known_property estimated_primary estimated_property unmarked_known unmarked_estimated fallback label_candidate sparse_files'.split())
        for slug,(d,rows) in bystudy.items():
            counts=Counter()
            for (mode,spec,kind),n in rows.items():
                counts[mode,kind]+=n
                counts['raw',mode]+=n*int(raw[spec])
                counts['end',mode]+=n*int(final[spec])
                if final[spec]: moves.append((slug,str(spec),kind,n))
            out.writerow([slug,*[counts[m,k] for m in ('known','estimated') for k in ('primary','property')],
                *[counts[t,m] for t in ('raw','end') for m in ('known','estimated')],excluded[d]])
    print(len(registry),moves,'scan CPU',time.process_time()-start)
if __name__=='__main__':scan()
