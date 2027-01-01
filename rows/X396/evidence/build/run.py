import os,sys, pathlib
import cleverly
print("import", pathlib.Path(cleverly.__file__).parts[-4:],flush=True)
assert pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path.cwd()/"src")
import pytest
tag,*args=sys.argv[1:]
args += ["-q","--disable-warnings","--tb=short","-p","no:cacheprovider"]
if "--collect-only" not in args:args+=["--basetemp=../tmp/test"+tag]
sys.exit(pytest.main(args))
