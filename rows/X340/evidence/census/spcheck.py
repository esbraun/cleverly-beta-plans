"""spcheck.py I K N : draws I::K of check_sp_f10 (seeds of the registered run); records p-value and per-contrast R on every split."""
import sys; I,K,N=map(int,sys.argv[1:4]); sys.argv=["x","structural-nested-mean","1","/tmp/census/t1"]
src=open("/tmp/census/census2.py").read().split('KEY[0]="noseam"')[0]; exec(src)
import tests.studies.structural_nested_mean_properties as SP_; rows=[]
for r in range(I,N,K):
    n0=len(REC); KEY[2]=r
    try: v=SP_._fit_key(("check_sp_f10",r),SP_.draw("check_sp_f10",r)); x=[y for y in v if "check" in str(y.get("cell"))][0]
    except Exception as e: print(r,repr(e)[:200],flush=True); continue
    D=REC[n0:]; c=[z for z in D if z[3].startswith("ate")]
    rows.append(dict(r=r,**{k:x.get(k) for k in x},Rmin=min(z[6] for z in c),splits=len(c)//2,wh=any(z[9] for z in c),old=any(z[8]==STATUS for z in c)))
    pd.DataFrame(rows).to_pickle(f"/tmp/census/sp_{I}.pkl")
