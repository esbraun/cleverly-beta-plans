import sys
sys.argv=["x","hz","6","1"]
exec(open("disc.py").read())
import inspect
e=[r.estimates[k] for k in r.estimates][2]
import cleverly.inference.influence as I
for nm in ("_asymmetric_interval",):
    print(e._asymmetric_interval(.05,0.0))
print(e._half_width_interval(e.psi,1.0,.05,df=e._test_df(),margin=0.0), e._curve_df())
