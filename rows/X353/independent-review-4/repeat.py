from pathlib import Path
import sys,os,contextlib,io,runpy
s=Path('scratch').resolve()
f=Path('plans/rows/X353/probes/floors').resolve()
os.chdir('tmle')
sys.argv=[str(f/'measure_six.py'),'read','--commit','71d6b4120bbce45a4f6be67b2636145dbbbda861','--output',str(s/'read')]
def capture(frame,event,arg):
 if event=='return' and frame.f_code.co_name=='verdicts' and frame.f_code.co_filename==sys.argv[0]:
  data=arg[0].sort_index()
  data.to_csv(s/'all.csv')
out=io.StringIO()
with contextlib.redirect_stdout(out):
 sys.setprofile(capture)
 runpy.run_path(sys.argv[0],run_name='__main__')
 sys.setprofile(None)
print(out.getvalue())
(s/'read.out').write_bytes(out.getvalue().encode())
for a,b in [('read.out','six-floors.out')]:
 print(a,(s/a).read_bytes()==(f/b).read_bytes(),(s/a).read_text()==(f/b).read_text())
