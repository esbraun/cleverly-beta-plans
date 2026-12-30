from pathlib import Path
source = Path(__file__).with_name("compare.py").read_text()
exec(source[:source.index("with _first_order_curves()")].replace("return point, (D", "reference.update(values); return point, (D").replace("nu = r.nuisance", "library['result']=r; nu = r.nuisance"))
reference, library = {}, {}
def capture(frame, event, arg):
    if event == "return" and frame.f_code.co_name == "solve_projection_once":
        library.update(frame.f_locals)
    if event == "return" and frame.f_code.co_name == "span_fit":
        reference.setdefault("moves", []).append(arg)
        reference.setdefault("scores", []).append(frame.f_locals["_"])
    return capture
base_estimated = estimated
def estimated(args,info):
    original = sys.setprofile
    try:
        sys.setprofile = lambda func: original(lambda *xs: (capture(*xs),func(*xs)) if func else None)
        return base_estimated(args,info)
    finally:
        sys.setprofile = original
        original(None)
with _first_order_curves(), warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for law,seed,n in [("strata",0,1000), ("two",0,300), ("two",1,300)]:
        reference.clear()
        sys.setprofile(capture)
        print(check(law, seed, "estimated",n))
        r=reference.copy()
        l=library
        print("reference outcome scores",r["scores"])
        print("basis free",l["submodel"].free_basis,"first",l["first"].score,"joint",l["fit"].score)
        print("tilt",l["mechanism"].converged, l["mechanism"].failure, l["mechanism"].score)
        print("ref tilt",r["sol"].converged,r["sol"].failure)
        def gap(a,b):return abs(a-b).max()
        print("first Q",*[gap(l["first"].targeted.arms[a],expit(r["q"][a]+r["moves"][0][a])) for a in (0,1)])
        print("qr",*[gap(l["reduced"].qr[:,a,:],r["Qr"][a] @ np.linalg.inv(r["T"])) for a in (0,1)])
        print("g*",gap(l["current"].bounded_propensity(l["bounds"])[:,1],r["gs"]))
        print("second Q",*[gap(l["fit"].targeted.arms[a],r["Q"][a]) for a in (0,1)])

        print("raw complement",gap(l["nuisance"].propensity.arm(0),1-r["g"]))
        h = r["H"]
        print("singular values", np.linalg.svd(h/np.sqrt((h*h).mean(0)),compute_uv=False))
        point, D = base_estimated((r["A"],r["y"],r["span"],r["phi"],r["q"],r["g"],r["T"],"cubic"),{})
        se=D.std(0,ddof=1)/np.sqrt(n)
        from cleverly.fluctuation._span import span_basis
        from cleverly.fluctuation.reduced import reduced_mechanism_covariate
        from cleverly.fluctuation.mechanism import solve_bounded_mechanism
        H = reduced_mechanism_covariate(l["reduced"],l["raw"],bounds=l["bounds"])
        U,B = span_basis(H,l["weights"])
        print("library singular",np.linalg.svd(H/np.sqrt((H**2).mean(0)),compute_uv=False))
        print("rank",U.shape[1],r["U"].shape[1],"backmap max",gap(H@B,U))
        repeat=solve_bounded_mechanism(r["A"],r["raw"],U,np.ones(n),bounds=l["bounds"])
        print("replaying library tilt max gap",gap(repeat.propensity,l["mechanism"].propensity))
        print("library score on span",abs(U.T@(r["A"]-repeat.propensity)).max()/n)
        ref9.solve_bounded_mechanism = lambda *a,**kw: repeat
        try:
            c,F=base_estimated((r["A"],r["y"],r["span"],r["phi"],r["q"],r["g"],r["T"],"cubic"),{})
            es=list(l["result"].estimates.values())
            print("same tilt build vs reference",max(abs(np.array([e.psi for e in es])-c)/se),np.max(abs(np.column_stack([e.influence_curve for e in es])-F)/se))
        finally:
            ref9.solve_bounded_mechanism=solve_bounded_mechanism
        args = r["A"],r["y"],r["span"],l["nuisance"].effect_modification.design,r["q"],r["g"],np.eye(3),"cubic"
        print("raw design vs transformed",gap(args[3],r["phi"] @ np.linalg.inv(r["T"])))
        for label, newargs in [("same basis as fit", args), ("roundtrip Q", (*args[:3],r["phi"],[logit(expit(q)) for q in r["q"]],r["g"],r["T"],"cubic"))]:
            info={}
            b, E=base_estimated(newargs,info)
            print(label,"reference vs reference",max(abs(b-point)/se),np.max(abs(D-E)/se),info)
            es=list(l["result"].estimates.values())
            print(label,"build vs reference",max(abs(np.array([e.psi for e in es])-b)/se),np.max(abs(np.column_stack([e.influence_curve for e in es])-E)/se))
