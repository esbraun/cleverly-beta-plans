"""Three independent serial workers, no subprocesses. 'read' waits for complete files."""
import hashlib
from pathlib import Path
import sys
import time
import warnings
import numpy as np
from cleverly.exceptions import CleverlyError
import guard as G
from guard import L
import oracle as O

HERE=Path(__file__).resolve().parent
E="ltmle_cross_fitted_estimated_"
K="ltmle_cross_fitted_known_"
CASES=[
 (E+"identity","k3_l2_none_end","unequal40",10),
 (E+"log","k3_l3_none_end","unequal40",12),
 (E+"identity","k3_l3_censored_survival","unequal40",32),
 (K+"identity","k3_l2_censored_competing","unequal40",30),
 (K+"logit","k3_l3_none_competing","equal40",64),
 (E+"identity","k2_l3_censored_competing","unequal40",24),
 ("point:tmle_stacked_known:msm_identity","equal10_share","cl",10),
 ("point:tmle_stacked_estimated:msm_logit","unequal_informative","cl",10)]
START=70000
N=4000
# Each run has a heavy panel and some shorter cells.
LANES=[[4,0],[3,1,7],[2,5,6]]
METHODS=["main","first","oracle","guard"]


def draw(t,x,check=False):
    probs,fit,names=O.prepare(t,x)
    calls=[]
    broken=[]
    def wrapped(pieces,jac,n,**kw):
        first=G.REAL(pieces,jac,n,**kw)
        try:
            raw=L.first_order_curve(pieces,jac,n,kw.get("fixed"))
            b,f,w,a=G.stats(first,raw,kw)
            new=G.apply(first,raw,kw,a)
            j=len(calls)
            pc=O.replace_last(pieces,probs[j],t[0].startswith("point:"))
            oracle=G.REAL(pc,jac,n,**kw)
            def error(c):
                return np.sqrt(np.maximum(np.diag(c),0.))
            se=np.array([error(c) for c in (b,f,G.cov(oracle.curve,kw),G.cov(new.curve,kw))])
            E=np.eye(len(b))
            # Only the silent-row denominator can change eligibility.
            silent=new.design.silent_shares(E)
            orig=first.design.silent_shares(E)
            calls.append((se,silent,orig,a))
        except Exception as exc:
            broken.append(exc)
            raise
        return first
    G.install(wrapped)
    try:
        r=fit()
    except (CleverlyError,ValueError,RuntimeError,np.linalg.LinAlgError) as exc:
        if broken: raise
        return type(exc).__name__,None
    est=[r.estimates[name] for name in names]
    show=np.array([e.supplies_inference for e in est])
    if not calls:
        assert not show.any()
        return "no correction",None
    assert len(calls)==len(probs)
    se,sil,prev,a=zip(*calls)
    se=np.concatenate(se,axis=1)
    sil,prev=map(np.concatenate,(sil,prev))
    alpha=min(a)
    np.testing.assert_allclose(se[0],[e.plugin_std_error for e in est],rtol=1.e-7,atol=1.e-10)
    assert np.isfinite(se).all() and np.isfinite(alpha)
    assert not np.any(show & (prev>L.WITHHELD_SHARE))
    keep=show & (sil<=L.WITHHELD_SHARE)
    ci=np.array([e.ci if e.supplies_inference else (np.nan,np.nan) for e in est])
    psi=np.array([e.psi for e in est])
    assert np.isfinite(psi).all()
    assert np.all(se[0,show]>0)
    h=np.divide((ci[:,1]-ci[:,0])/2,se[0],out=np.zeros_like(psi),where=show)
    np.testing.assert_allclose(ci[show].mean(1),psi[show],rtol=1.e-8,atol=1.e-10)
    assert np.isfinite(h).all()
    hnew=h.copy()
    if check or alpha<1:
        G.install()
        alt=fit()
        for i,name in enumerate(names):
            v=alt.estimates[name]
            np.testing.assert_allclose(v.plugin_std_error,se[-1,i],rtol=1.e-7,atol=1.e-10)
            np.testing.assert_allclose(v.psi,psi[i],rtol=1.e-9,atol=1.e-11)
            keep[i]=show[i] and v.supplies_inference
            if keep[i]:
                lo,hi=v.ci
                np.testing.assert_allclose(.5*(hi+lo),psi[i],rtol=1.e-8,atol=1.e-10)
                hnew[i]=(hi-lo)/2/se[-1,i]
    assert np.isfinite(hnew).all()
    return "fit",(np.vstack((psi,h,show,keep,se,hnew)),alpha)


def file(i):
    return HERE/f"test3-{i}.npz"


def signature():
    return hashlib.sha256(b"".join(p.read_bytes() for p in (
        HERE.parent/"confirmation-3.md",HERE/"guard.py",HERE/"oracle.py",Path(__file__)))).hexdigest()


def run(i):
    sig=signature()
    t=CASES[i]
    path=file(i)
    if path.exists():
        with np.load(path) as z:
            assert z["sig"]==sig
            done=int(z["done"])
            rows,alpha,status,seconds=[z[name] for name in ("rows","alpha","status","seconds")]
    else:
        rows=np.zeros((N,9,len(O.truth(t))))
        alpha,seconds=np.ones(N),np.zeros(N)
        status=np.full(N,"",dtype="U48")
        done=0
    for m in range(done,N):
        start=time.process_time()
        status[m],data=draw(t,START+m)
        if data is not None: rows[m],alpha[m]=data
        seconds[m]=time.process_time()-start
        if (m+1)%25==0:
            tmp=path.with_suffix(".part")
            with tmp.open("wb") as f:
                np.savez_compressed(f,rows=rows,alpha=alpha,status=status,
                                    seconds=seconds,done=m+1,sig=sig)
            tmp.replace(path)
            if (m+1)%100==0: print(i,m+1,round(seconds.sum(),1),flush=True)


def read():
    for i in range(len(CASES)):
        with np.load(file(i)) as z:
            assert z["sig"]==signature() and int(z["done"])==N and np.all(z["status"]!="")
    report=["# X380 third confirmation results","",f"Run signature `{signature()}`. See [declaration](confirmation-3.md).",""]
    fails=[]
    cpu=0.
    for i,t in enumerate(CASES):
        fit,name,sizes,j=t
        with np.load(file(i)) as z:
            kinds,nums=np.unique(z["status"],return_counts=True)
            s=z["status"]=="fit"
            rows=z["rows"][s]
            a=z["alpha"][s]
            sec=z["seconds"].sum()
        cpu+=sec
        info=", ".join(f"{k} {n}" for k,n in zip(kinds,nums))
        if fit.startswith("point:"):
            terms=list(O.S.truths(fit.split(":")[-1],O.S.law(name)))
        else:
            terms=[q.name for q in O.M.estimands(name)]
        report.extend([f"## {i+1}. `{name}`, {sizes}, {j}, `{fit}`","",
                       f"{info}. {sec/3600:.3f} CPU-hours. Weight below one on {(a<1).sum()} fits.",
                       "", "Term order " + ", ".join(f"`{n}`" for n in terms)+".",
                       "", "| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |",
                       "| --- | --- | --- | --- | --- | --- | --- |"])
        if s.sum()<2000: fails.append(f"{i+1} insufficient fits")
        if not s.any(): continue
        psi,h,shown,keep=rows[:,:4].transpose(1,0,2)
        shown,keep=shown.astype(bool),keep.astype(bool)
        tr=O.truth(t)
        if not shown.any():
            fails.append(f"{i+1} no intervals")
            continue
        for b,label in enumerate(METHODS):
            use=keep if label=="guard" else shown
            se=rows[:,4+b]
            q=np.where(use,se/np.median(se,axis=0),0)
            critical=rows[:,8] if label=='guard' else h
            cover=((np.abs(psi-tr)<=critical*se)&use).sum(0)/use.sum(0)
            rms=np.sqrt((se**2*use).sum(0)/use.sum(0))/np.nanstd(np.where(use,psi,np.nan),0)
            counts=[int((q>r).sum()) for r in (5,10,30)]
            if label=="main": base,large=cover,counts[2]
            if label=="first": raw=q
            delta=cover-base
            p=" / ".join(map(str,counts))
            c=" ".join(f"{v:.5f}" for v in cover)
            report.append(f"| {label} | {use.sum()} | {p} | {q.max():.3f} | {c} | {min(delta):+.6f} | {min(rms):.3f}–{max(rms):.3f} |")
        lost=shown.sum()-keep.sum()
        adj=int(((q>10)&(raw<=10)).sum()) if fit.startswith("point:") else counts[1]
        checks=[np.all(delta>=-.005-1e-14),100*lost<=shown.sum(),
                not fit.endswith("identity") or adj==0,counts[2]<=large]
        if not all(checks): fails.extend(f"{i+1} clause {j+1}" for j,v in enumerate(checks) if not v)
        report.extend(["",f"Lost {lost}/{shown.sum()} ({lost/shown.sum():.4%}). Largest coverage loss at term {delta.argmin()+1} (minimum signed change {min(delta):+.6f}).",
                       f"Changes {' '.join(f'{d:+.6f}' for d in delta)}. " +
                       (f"Count for clause 3 is {adj}. " if fit.endswith("identity") else "")+
                       "Clauses "+" / ".join("pass" if v else "fail" for v in checks)+".",""])
    verdict=", ".join(fails) if fails else "pass"
    report.extend([f"**Verdict** {verdict}. Total {cpu/3600:.3f} CPU-hours excluding imports and checkpoint writes.",""])
    dest=HERE.parent/"results-3.md"
    with dest.open("x",encoding="utf-8",newline="\n") as f:
        f.write("\n".join(report))
    print(dest.read_text(encoding="utf-8"))


if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="read": read()
    elif sys.argv[1]=="smoke":
        from pilot import USED
        for i,x in [(0,33547),(0,33467),(1,30001),(2,30000),(3,30000),(3,30883),(4,30000),
                    (5,5193),(5,598),(5,4485),(6,1755),(6,3532)]:
            tag,v=draw(USED[i],x,True)
            print(i,x,tag,None if v is None else (v[1],v[0][4:8,-1]))
        for x in range(30000,30010):
            tag,v=draw((E+"logit","k3_l2_none_competing","unequal40",18),x,True)
            if v is not None:
                print("two causes checked",x)
                break
    else:
        assert time.time()-(HERE.parent/"confirmation-3.md").stat().st_mtime>=180
        for i in LANES[int(sys.argv[1])]: run(i)
