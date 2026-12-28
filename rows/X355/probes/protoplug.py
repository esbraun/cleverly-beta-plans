import proto; proto.N0=10.; 
import cleverly.longitudinal.estimator as E, cleverly.longitudinal.sequential as S
_m=proto.patched
def both(d,p,h,f):
    # the route is not known here: run the observed form, and the path form where the design has one
    try: proto.MODE="hazard"; _m(d,p,h,f)
    except S.LongitudinalError: raise
    except Exception: proto.MODE="iter"; _m(d,p,h,f)
S.preflight_policy_support=both
