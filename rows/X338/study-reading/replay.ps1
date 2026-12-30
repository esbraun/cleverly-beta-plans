$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
$env:TEMP=$env:TMP="$(Resolve-Path tmp)"
& env/Scripts/python.exe -B -c "import cleverly,sys,pathlib,runpy; assert pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path('tmle/src').resolve()); sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')" scratch/run.py check control seeds state full more
