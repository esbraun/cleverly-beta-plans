$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$pwd\tmle\src;$pwd\tmle"
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
$env:TEMP="$pwd\tmp"
$env:TMP=$env:TEMP
function Invoke-CheckedPython {
 & env/Scripts/python.exe -c 'import cleverly,sys,runpy,pathlib; assert pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path("tmle/src").resolve()); print("verified cleverly source"); sys.argv.pop(0); runpy.run_path(sys.argv[0],run_name="__main__")' @args
 if ($LASTEXITCODE -ne 0) {throw "check failed"}
}
