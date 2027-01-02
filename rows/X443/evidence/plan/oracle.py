from trial import *
from time import process_time
warnings.simplefilter("ignore")
start=process_time()
unit,at=spaced.__wrapped__()
keys=["risk_regimen["+k+" @ t=1]" for k in ("mix","fixed")]
ref=unit["ate_regimen[mix vs fixed @ t=1]"]
assert ref._added>0
for d in [1e-150,1e-110,1e-90,1e-75,.5,1.,2.]:
    r=loads(dumps(at(d)))
    for kind,sign in [("rmst",-1),("rmtl",1)]:
        p=r[kind+"_regimen[mix vs fixed @ t=2]"]
        target=np.sort(np.array(ref.ci)*sign)
        assert p.supplies_inference
        np.testing.assert_allclose(np.array(p.ci)/d,target,rtol=2e-12,atol=1e-14)
        np.testing.assert_allclose([p.psi/d,p.std_error/d,p._added/d**2,p.small_sample_df,p.acceleration*sign],
                                   [sign*ref.psi,ref.std_error,ref._added,ref.small_sample_df,ref.acceleration],rtol=2e-12,atol=1e-15)
        print(d,kind,"normalized endpoint error",max(abs(np.array(p.ci)/d-target)))
    for order in [keys,keys[::-1]]:
        p=r.contrast(lambda x:x[0]-x[1],order)
        assert p.supplies_inference
        np.testing.assert_allclose(p.ci,ref.ci if order==keys else -np.array(ref.ci)[::-1],atol=1e-14,rtol=1e-12)
print("passed, CPU seconds",process_time()-start)
