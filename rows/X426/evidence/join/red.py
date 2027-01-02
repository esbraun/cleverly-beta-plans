import runpy,sys,cleverly
print(cleverly.__file__.split("/")[-4])
p=runpy.run_path(sys.argv[1])
for name,args in [('mar_direct',('rr',False)),('empty_linear_reach',('level',False)),('empty_linear_reach',('difference',False)),('empty_interior_logit_reach',())]:
    try: p['test_'+name](*args)
    except (AttributeError,AssertionError,ImportError,TypeError) as e: print(name,args,type(e).__name__,str(e)[:140])
    else: print(name,args,'green')
