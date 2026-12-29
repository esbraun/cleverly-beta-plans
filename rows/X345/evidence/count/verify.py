"""Use registered fit callbacks as witnesses. Match by full identifiers, never by position."""
from point import *
import pyarrow.parquet as pq
from cleverly.inference.influence import ParameterEstimate
V=D/'verify';V.mkdir(exist_ok=True)
def rows(obj):
    if isinstance(obj,dict):
        if 'estimate' in obj:yield obj
        else:
            for value in obj.values():yield from rows(value)
    elif isinstance(obj,(tuple,list)):
        for x in obj:yield from rows(x)
    elif isinstance(obj,pd.DataFrame) and 'estimate' in obj:
        yield from obj.to_dict('records')
def match(k,p,key,fit,draw):
    seen={}
    original=ParameterEstimate.__getattribute__
    def watch(self,name):
        if name in ('psi','ci','std_error','plugin_interval'):seen[id(self)]=self
        return original(self,name)
    sample=draw(key)
    ParameterEstimate.__getattribute__=watch
    try:out=fit(key,sample)
    finally:ParameterEstimate.__getattribute__=original
    ids=['replicate','scenario','estimand'] if p=='P' else ['replicate','property','cell']
    new=pd.DataFrame(list(rows(out)))
    assert all(col in new for col in ids),new.columns
    old=pq.read_table(D/'freeze'/f'{k}.{p}.parquet',filters=[('replicate','in',new.replicate.unique().tolist())],use_threads=False).to_pandas()
    both=new.merge(old,on=ids,suffixes=('_new','_old'))
    checks=[]
    for rec in both.to_dict('records'):
        a,b=rec['estimate_new'],rec['estimate_old']
        if not np.isfinite(b):continue
        matches=[]
        for e in seen.values():
            if np.isclose(e.psi,a,rtol=0,atol=1e-13):
                matches.append((e.name,e.inference,getattr(getattr(e,'support',None),'label',None),bool(e.supplies_inference)))
        checks.append([*[rec[col] for col in ids],a,b,abs(a-b),matches])
    assert checks,'no estimates'
    return checks
def run(k,p,part,ix,n=3):
    path=V/f'{k}.{p}.{part}.{ix}.json'
    if path.exists():return
    keys,fit,draw,kw=loops(k,p)[part]
    own=list(groups(keys).values())[ix]
    for j in range(n):
        file=path.with_suffix(f'.{j}.json')
        if file.exists():continue
        result=match(k,p,own[j],fit,draw)
        file.write_text(json.dumps(result,default=str),newline='\n')
    dif=max(z[5] for j in range(n) for z in json.loads(path.with_suffix(f'.{j}.json').read_text()))
    path.write_text(json.dumps({'max_abs':dif,'n':n}),newline='\n')
    print(k,p,ix,n,dif,round(time.process_time()),flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        k,p,i,x=(arg+'.P.0.0').split('.')[:4] if '.' not in arg else arg.split('.')
        try:run(k,p,int(i),int(x))
        except Exception:traceback.print_exc()
