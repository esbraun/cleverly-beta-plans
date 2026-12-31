import os,sys,time,threading
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve()==Path.cwd()/'src/cleverly/__init__.py'
print('tmle/src/cleverly/__init__.py',flush=True)
import pytest
def stop():
    print("One hour limit",flush=True)
    os._exit(124)
timer=threading.Timer(max(1,float(os.environ['M4_END'])-time.time()),stop)
timer.daemon=True
timer.start()
sys.exit(pytest.main(sys.argv[1:]))
