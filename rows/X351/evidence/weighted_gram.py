"""target_weights=True: `sample_size` with G from the scoring columns (P_n w H H'), one definition for every route but the dose form, by the unit of one column."""
import sys;sys.path.insert(0,"../evidence-review")
import findings as F,fix,prototype as P,codings
from multiprocessing import Pool
old="Gm=toscore(Gm,submodel,w,target_weights)"
assert old in fix.src
exec(fix.src.replace(old,"Gm=whiten(H,w*mask) if submodel.fitting is None else Gm").replace(" and norm<=cap",""),P.__dict__);fix._solve=P.solve;P.solve=fix.solve
if __name__=="__main__":
    with Pool(4) as p:
        for t,r in p.imap(F.b2,[("fix",b,r,7) for r in("sample_size","scaled_var","relative") for b in(1,10,.1)]): print("four cells",*t,r,flush=True)
        for t,r in p.imap(codings.col,[("fix","dose",b,r) for r in("sample_size","scaled_var","relative") for b in(1,1e-3)]): print("one dose column",*t,r,flush=True)
