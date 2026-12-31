from pathlib import Path
import os
import runpy
import cleverly
assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
probe=Path(__file__).resolve().parents[2]/"probes"/"studies.py"
os.chdir("..")
runpy.run_path(str(probe), run_name="__main__")

