"""sp4.py I K N : draws I::K of check_sp_f10 (seeds of the registered run) with no interval withheld; p-value and per-contrast R."""
import sys; I,K,N=map(int,sys.argv[1:4]); sys.argv=["x","structural-nested-mean","1","/tmp/census/t1"]
exec(open("/tmp/census/census4.py").read().replace("exec(tail)","exec(tail.split('KEY[0]=\"noseam\"')[0])"))
E.BOUND_RATIO_CUT=-1.
import tests.studies.structural_nested_mean_properties as SP_; rows=[]
for r in range(I,N,K):
    n0=len(REC); KEY[2]=r
    try: v=SP_._fit_key(("check_sp_f10",r),SP_.draw("check_sp_f10",r)); x=[y for y in v if "check" in str(y.get("cell"))][0]
    except Exception as e: print(r,repr(e)[:200],flush=True); continue
    c=[z for z in REC[n0:] if z[3].startswith("ate")]
    rows.append(dict(r=r,**{k:x.get(k) for k in x},Rmin=min(z[6] for z in c),raw0=any(z[7] for z in c),old=any(z[8] for z in c),t2=any(z[9] for z in c)))
    pd.DataFrame(rows).to_pickle(f"/tmp/census/sp4_{I}.pkl")
