"""Apply one in-memory change at a time and restore the original namespace."""
from pathlib import Path
from cleverly.inference import _hidden as h
from tests.unit.test_tilted_attributable import test_whole_prefixes
source=Path(h.__file__).read_text()
mutations=[
 ("initial reference","F[rows],","prediction[rows,a],"),
 ("initial natural","D[rows],","prediction[rows,a],"),
 ("G for received","K[rows],","g[rows,a],"),
 ("swapped chances","*response_pair, float","*response_pair[::-1], float"),
 ("common tilt","float(natural.tilt[a])","float(natural.tilt[0])"),
 ("double tilt","logit(target) + t","logit(target) + 2*t"),
 ("drop slope","max(small, large)","large"),
 ("drop endpoint","max(small, large)","small"),
 ("linear PAF","b[touched] / o[touched]","b[touched] / O[:n][touched] + B[:n][touched]*(O[:n][touched]-o[touched])/O[:n][touched]**2"),
 ("drop PAR","abs(change))","0.0)"),
 ("empty up only","(0.0, 1.0) if np.isnan(v)","(1.0,) if np.isnan(v)"),
 ("empty down only","(0.0, 1.0) if np.isnan(v)","(0.0,) if np.isnan(v)"),
 ("wrong sign","q if v == 0 else 1 - q","1 - q if v == 0 else q"),
 ("double credit","(best / z) ** 2 - credit","(best / z) ** 2 - 2*credit"),
 ("early credit","np.sum(amount**2) / total**2","np.sum(((left*arm.residuals[0])**2+(right*natural.residuals[0])**2)[f])/total**2"),
]
test_whole_prefixes()
for name,old,new in mutations:
    assert old in source, old
    previous=h.__dict__.copy()
    try:
        exec(compile(source.replace(old,new),h.__file__,"exec"),vars(h))
        test_whole_prefixes()
    except AssertionError as e:
        print(name,"killed",str(e).splitlines()[2:4],flush=True)
    else:
        raise AssertionError(name)
    finally:
        vars(h).update(previous)
test_whole_prefixes()
print("clean pass")
