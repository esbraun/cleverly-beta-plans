$env:PYTHONDONTWRITEBYTECODE='1'
foreach ($v in 'OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS') {Set-Item "Env:$v" 1}
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:PYTEST_ADDOPTS=''
$env:TEMP=$env:TMP=(Resolve-Path tmp).Path
function Invoke-ReviewPython($tree,$scriptName) {
$root=(Resolve-Path $tree).Path
$env:PYTHONPATH="$root\src;$root"
& env/Scripts/python.exe -c "import cleverly,sys,runpy,pathlib; assert pathlib.Path(cleverly.__file__).resolve()==(pathlib.Path(sys.argv.pop(1))/'src/cleverly/__init__.py').resolve();print('verified',pathlib.Path(sys.argv[1]).name,flush=True);sys.argv.pop(0);runpy.run_path(sys.argv[0],run_name='__main__')" $root $scriptName @args
}

