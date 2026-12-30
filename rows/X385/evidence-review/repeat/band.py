import cleverly.longitudinal.estimator as E
old=E._parameter_status; project=E._project_fits
pooled=set()
def projection(fits):
 out,moves=project(fits)
 pooled.update(id(f) for f in out.values() if f.horizon in (1,2) and f.regimen.label=="r")
 return out,moves
def status(s,*fits,**kw):
 if mode and any(f.regimen.label=="r" and (f.horizon==2 or (mode==2 and id(f) in pooled)) for f in fits):
  return "constant_node_plugin"
 return old(s,*fits,**kw)
E._project_fits=projection; E._parameter_status=status
for mode in (0,1,2):
 pooled.clear()
 exec(open('scratch/iso.py').read().split(" if not r.isotonic_moves")[0].replace("range(60)","[8]").replace('{"r":d}','{"r":d,"never":0}'))
 print(mode,r.isotonic_moves,[k for k,e in r.estimates.items() if not e.supplies_inference],list(r.simultaneous.bands) if r.simultaneous else None)
