import sys,importlib.util,pathlib
class Patch:
 def find_spec(self,name,*args):
    if name in ('cleverly.longitudinal.estimator','cleverly.longitudinal.regimen'):
        return importlib.util.spec_from_file_location(name,'scratch/src/'+name.replace('.','/')+'.py')
sys.meta_path.insert(0,Patch())
