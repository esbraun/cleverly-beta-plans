"""probes/real.py unchanged, with the plan's controller installed first."""
import sys,runpy
sys.path.insert(0,sys.argv[1]); 
if sys.argv[2]=="fix": import fix as proto
else: import prototype as proto
proto.install(); runpy.run_path(sys.argv[1]+"/real.py",run_name="__main__"); print("real.py passed with",sys.argv[2])
