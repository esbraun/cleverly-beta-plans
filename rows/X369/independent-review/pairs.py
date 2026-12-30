from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
script={**SCRIPT,"fixed":(1,2)}
for rev in (True,False):
    def made(refits):
        regs=scripted_regimens(script,refits=refits)
        return regs[::-1] if rev else regs
    for ref in ("p","fixed","q"):
        r=assert_held(made,reference=ref)
        m=record_of(r).covariance
        vals=dict(zip(m.names,m.leave_one_out.T))
        levels=[n for n in vals if n.startswith("ey_")]
        ok=0
        for name in vals:
            if not name.startswith("ate_"): continue
            left,right=["ey_regimen["+n+"]" for n in name[12:-1].split(" vs ")]
            se=np.sqrt(14*(vals[left]-vals[right]).var())
            after=r.contrast(lambda a:a[0]-a[1],[left,right])
            assert np.isclose(after.std_error,se) and np.isclose(r[name].std_error,se)
            assert after.support.reason.count(POLICY_TIE)==1
            ok+=1
        print(rev,ref,len(m.failures),ok)
