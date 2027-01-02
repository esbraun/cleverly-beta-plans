"""Run once per checkout. Only synthetic fixtures and the plan's example."""
import hashlib,json,warnings
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"probes"))
from repro import data,fit,point,np
from tests.unit.test_constant_level import _transform_fit, panel, fit as panel_fit
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.multiplier import band_member,constant_arm_members
from cleverly.longitudinal import SDR
def digest(a):
    return hashlib.sha256(np.asarray(a,dtype='<f8').tobytes()).hexdigest()
def record(item):
    return [digest([item.psi,item.variance]),digest(item.influence_curve),item.inference,
            item.support.label,item.support.reason,band_member(item),digest([item.plugin_std_error,*item.ci,item.pvalue]) if item.supplies_inference else digest([item.plugin_std_error]),item._added]
f=data(np.random.default_rng([387170011,1,1,1,1]))
for name,fn in [
    ('point',lambda:point(f).single()),('long',lambda:fit(f)),
    ('five',lambda:fit(f,k=5)),('weighted',lambda:fit(f.assign(H=1.+f.W),weights='H')),
    ('cost',lambda:fit(f.assign(Y=f.Y*100.))),
    ('empty',lambda:fit(f.assign(A=np.where(f.W>.98,0,f.A)))),
    ('cluster',lambda:fit(f.assign(G=f.index//5),id='G')),
    ('singletons',lambda:fit(f.assign(G=f.index),id='G')),
    ('SDR',lambda:panel_fit(panel(0,True),engine=SDR,binary=True)),
    ('repeat',lambda:panel_fit(panel(0,True),binary=True,folds=5,repeats=2)),
    *[(route+str(hit),lambda route=route,hit=hit:_transform_fit(route,hit)) for hit in (False,True) for route in ('rule','coin','long')]]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        r=fn()
        for saved in (False,True):
            if saved:r=loads(dumps(r))
            names=[k for k,v in r.estimates.items() if v.scale=='level']
            out={k:record(v) for k,v in r.estimates.items()}
            out['band']=list(constant_arm_members(r.estimates))
            for i,order in enumerate([names,names[::-1]]):
                if len(order)!=2:continue
                for key,calc in [('diff',lambda:r.contrast(lambda p:p[0]-p[1],order)),('ratio',lambda:r.ratio(*order)),('scale',lambda:r.contrast(lambda p:2*p[0],[order[0]]))]:
                    try:out[key+str(i)]=record(calc())
                    except (ValueError,NotImplementedError) as err:out[key+str(i)]=[type(err).__name__,str(err)]
            out['warnings']=[[w.category.__name__,str(w.message)] for w in caught]
            print(json.dumps([name+str(saved),out]),flush=True)
