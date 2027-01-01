import sys; src=open("../../evidence/build/mutate.py").read()
head=src[:src.index("for label,old,new in [")]
exec(head.replace("print(Path(cleverly.__file__).parts[-4:])",""))
def go(*a):
    try: run(*a)
    except RuntimeError as e: print("SURVIVED",e,a[5].__name__,*a[6:],flush=True)
    except Exception as e: print("ERR",a[0],type(e).__name__,str(e)[:150],flush=True)
if sys.argv[1]=="old": 
    exec(src[len(head):])
else:
    import inspect as I
    av=I.getsource(hidden.adaptive_variance); print(av) if 0 else None
    ws=[(flag.test_adaptive_prefixes,),(refit.test_reduced_keys,"targeted"),(refit.test_policy_replay,"stochastic")]
    for label,old,new in eval(open("mutations.txt").read()):
        for w in ws: go(label,hidden,"adaptive_variance",old,new,*w)
