import sys,json
import cleverly._inference_status as s
import cleverly._longitudinal_floors as f
out={}
for (fam,des,kind),v in s.LONGITUDINAL_ESTIMAND_FLOORS.items():
    out['L|'+fam+'|'+str(des)+'|'+kind]=[v,(fam,des,kind) in s.UNMEASURED_LONGITUDINAL_ENTRIES]
for (fam,kind),v in s.POINT_ESTIMAND_FLOORS.items():
    try: r=list(s.estimand_interval_floor(fam,None,kind)) 
    except Exception as e: r=str(e)[:50]
    out['P|'+fam+'|'+kind]=[v,(fam,kind) in getattr(s,'_UNMEASURED_POINT_ENTRIES',())]
json.dump(out,open(sys.argv[1],'w'))
