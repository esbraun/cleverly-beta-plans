"""pytest plugin: names the tests whose fits the rev 2 rule would withhold (nothing is changed)."""
import os, proto2 as proto, cleverly.longitudinal.sequential as S
_m=proto.patched
def log(d,p,h,f):
    proto.LOG.clear()
    try: proto.MODE="hazard"; _m(d,p,h,f)
    except S.LongitudinalError: raise
    except Exception as e:
        proto.LOG.clear(); proto.MODE="iter"; _m(d,p,h,f)
    for a,u,n in proto.LOG:
        if u*n**.5>=.5: open("flag.txt","a").write(f"{os.environ.get('PYTEST_CURRENT_TEST')} {a} {u:.3f} {u*n**.5:.2f}\n")
S.preflight_policy_support=log
