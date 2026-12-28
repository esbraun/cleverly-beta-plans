"""Routes that the review left out, plus those it tried, on fits with few events in some groups only."""
from sweep import *
import tempfile
def go(tag, f, extra=True):
    t0=time.time()
    try: r=f()
    except Exception as x: print("  fail",tag,type(x).__name__,str(x)[:260]); return None
    o=check(tag,r,t0)
    bb=getattr(r,"bootstrap_band",None)
    if bb is not None: print("    bootstrap band support:", bb.support.label, "few in reason:", FLOOR_OPENING in str(bb.support.reason))
    if r.simultaneous is not None: print("    band support:", r.simultaneous.support.label, FLOOR_OPENING in str(r.simultaneous.support.reason))
    kinds={type(x.bootstrap).__name__+"/"+type(x.jackknife).__name__ for x in r.estimates.values()}; print("    kinds",kinds, "inference", {str(x.inference) for x in r.estimates.values()})
    if extra:
        for b in (r.config.g_bounds,(0.05,1.0),(0.2,1.0)):
            try: u=[m._refit_bound(r,dr,b) for dr in r.repeats]; e=m._curve_estimates(r,u)
            except Exception as x: print("    replay fail",b,type(x).__name__,str(x)[:120]); continue
            wrong=[]
            for n in e:
                own=any(fl.few_events for v in u for f in v.contributors[n] for fl in m._solve_floors((f,)))
                if r.config.isotonic: 
                    keys={(f.regimen.label,f.cause) for v in u for f in v.contributors[n]}
                    own=any(fl.few_events for v in u for f in v.fits.values() if (f.regimen.label,f.cause) in keys for fl in m._solve_floors((f,)))
                if own and e[n].support.label=="supported": wrong.append(n)
            print("    replay",b,"few",sum(map(few,e.values())),"of",len(e),"supported on few:",wrong)
        try: r.truncation_curve(bounds=[(0.05,1.0)]) if hasattr(r,'truncation_curve') else m.longitudinal_truncation_curve(r,bounds=[(0.05,1.0)]); print("    truncation curve ok")
        except Exception as x: print("    curve:",type(x).__name__,str(x)[:150])
        N=list(r.estimates)
        A=next((n for n in N if o[n] and r.estimates[n].scale=="level"),None); B=next((n for n in N if not o[n] and r.estimates[n].scale=="level"),None)
        if A and B:
            for how,x in (("ratio",lambda:r.ratio(A,B)),("ratio2",lambda:r.ratio(B,A)),("contrast",lambda:r.contrast(lambda a:a[0]-a[1],[A,B])),("renamed",lambda:r.contrast(lambda a:a[0]-a[1],[A,B],name=B))):
                try: y=x(); print("    ",how,y.support.label,few(y))
                except Exception as z: print("    ",how,type(z).__name__,str(z)[:80])
        p=tempfile.mkdtemp()+"/s"
        try:
            r.save(p); v=cl.load(p); print("    save/load same labels",labels(v)==labels(r), comps(v)==comps(r))
        except Exception as z: print("    save",type(z).__name__,str(z)[:100])
        finally:
            import shutil; shutil.rmtree(os.path.dirname(p),ignore_errors=True)
    return r
e,d,k=case("G13.cross_fitted")
go("folds",lambda:fit(e,d,k))
go("restricted",lambda:fit(e,d,k,restricted_horizons=(1,2)))
go("isotonic",lambda:fit(*sparse_iso(1)))
go("isotonic+band",lambda:fit(*sparse_iso(0),simultaneous=True))
go("isotonic+restricted",lambda:fit(e,d,k,isotonic=True,restricted_horizons=(2,)))
go("policy_weighted",lambda:fit(e,d,k,variance="policy_weighted"))
go("g_bounds .05",lambda:fit(e,d,k,g_bounds=(.05,1.0)))
go("repeats",lambda:fit(e,d,k,repeats=2,random_state=0))
go("band",lambda:fit(e,d,k,simultaneous=True))
for iv in ("percentile","bca"):
    go("boot "+iv,lambda:fit(e,d,k,n_bootstrap=40,bootstrap_interval=iv,simultaneous=True,random_state=1),False)
b,f,g=sparse_iso(1)
go("isotonic boot",lambda:fit(b,f,g,n_bootstrap=40,random_state=1,simultaneous=True),False)
for c in CASES:
    if c.row.startswith("G67") or "jack" in c.row:
        try: ee,dd,kk=study_fit(c)
        except Exception as x: print("skip",c.row,str(x)[:80]); continue
        go(c.row,lambda:ee.fit(dd,**kk),False)
