"""Five-fold supplement to reads.py. Check both possible owners without any gate change."""
from pathlib import Path
import inspect
from cleverly.estimators._estimand_kinds import _codes_read
import sys
source=(Path(__file__).resolve().parents[2]/"review-probes"/"reads.py").read_text(encoding="utf8")
hook="""e=o[0][f"ate[{A[i]} vs {A[ref]}]"]"""
assert source.count(hook)==1
source=source.replace("n_folds=3","n_folds=5").replace(".single().estimates)",".single())")
source=source.replace(hook,'''name=f"ate[{A[i]} vs {A[ref]}]"
            fit=o[0]
            assert fit.config.reference_arm==ref
            codes=_codes_read(name,fit.data,{},ref) if "reference" in inspect.signature(_codes_read).parameters else _codes_read(name,fit.data,{})
            print(seed,ref,name,codes,"expected",(i,ref))
            pairs.append((codes,(i,ref)))
            e=fit.estimates[name]''').replace("h=o[1][","h=o[1].estimates[")
pairs=[]
for ref in (1,2,3):
    sys.argv=["reads.py",str(ref)]
    exec(compile(source,"reads.py","exec"),globals().copy())
print("correct",sum(x==y for x,y in pairs),"of",len(pairs))
assert len(pairs)==18
if "reference" in inspect.signature(_codes_read).parameters:
    assert all(x==y for x,y in pairs)
