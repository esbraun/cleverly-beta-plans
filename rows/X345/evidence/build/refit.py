"""Run in the selected library worktree. Use the count's driver discovery."""
import sys, time, json, traceback, functools, hashlib
from pathlib import Path
import cleverly
here=Path(__file__).resolve().parent
root=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(root)
print(root.name,Path(cleverly.__file__).relative_to(root),flush=True)
sys.path.insert(0,str(here.parent/'count'))
import inventory as inv
from cleverly.inference.influence import ParameterEstimate
inv.D=root.parent/'count-data/count'
cases="""adaptive_iptw G 3
adaptive_iptw_pairing P 4
band_t_reference G 2
tmle_cde P 0
default_bands G 9
known_score_att G 4
projection_thin_cells P 2
replicate_thin_projections P 3
targeting_curves P 0
categorical_incremental G 11
longitudinal_incremental_dropout G 2
longitudinal_repeated_crossfit P 3
option_stopping_point G 2
ovb_limit_plain G 0
sequential_baselines_study G 0 4
learner_assessment_point P 0
learner_assessment_longitudinal P 0
learner_assessment_families P 0
learner_assessment_reassignment P 0""".splitlines()
def clean(obj):
    if isinstance(obj,dict):
        return {str(k):clean(v) for k,v in obj.items() if 'time' not in str(k) and 'second' not in str(k)}
    if isinstance(obj,(list,tuple)):return list(map(clean,obj))
    if isinstance(obj,inv.pd.DataFrame):return clean(obj.to_dict('records'))
    return obj
def run(k,phase,i,part='0'):
    mod=inv.R[k].runner()
    if k=='adaptive_iptw_pairing':mod.gate.truths=functools.cache(mod.gate.truths)
    if phase=='G':inv.import_module(inv.R[k].properties_module)
    keys,fit,draw,_=inv.loops(k,phase)[int(part)]
    own=list(inv.groups(keys).values())[int(i)]
    file=here/f'{k}.{root.name}.jsonl'
    done=len(file.read_text().splitlines()) if file.exists() else 0
    for j,key in enumerate(own[:20]):
        if j<done:continue
        if time.process_time()>float(sys.argv[1]): raise SystemExit('CPU limit')
        seen={}
        get=ParameterEstimate.__getattribute__
        def capture(e,name):
            if name in ('psi','std_error','ci','plugin_interval'):seen[id(e)]=e
            return get(e,name)
        sample=draw(key) if draw else None
        ParameterEstimate.__getattribute__=capture
        try: out=fit(key,sample)
        finally:ParameterEstimate.__getattribute__=get
        estimates=sorted(set((e.name,float(e.psi).hex(),e.inference,str(getattr(e.support,'label',None)),str(getattr(e.support,'row',None)),bool(e.supplies_inference)) for e in seen.values()))
        data=json.dumps(clean(out),sort_keys=True,default=str)
        digest=hashlib.sha256(data.encode()).hexdigest()
        with file.open('a',newline='\n') as stream: print(json.dumps([str(key),digest,estimates],default=str),file=stream)
        print(k,j,len(estimates),round(time.process_time(),2),flush=True)
for case in cases:
    if sys.argv[2:] and case.split()[0] not in sys.argv[2:]:continue
    try: run(*case.split())
    except Exception:traceback.print_exc()
print('CPU',time.process_time())
