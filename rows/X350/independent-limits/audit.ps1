function Audit-Probe($tree,$name,$n=60,$threads=1,$hash='random',$rng='off',$seed=88000,$model='hazard'){
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS="$threads"
$env:PYTHONHASHSEED="$hash"; $env:RNG="$rng"
$env:PYTHONPATH=(Resolve-Path "$tree/src").Path+';'+(Resolve-Path $tree).Path
$which=if($tree -eq 'tmle'){'main'}else{'proto'}
./env/Scripts/python.exe scratch/audit.py $which $model $seed $n "scratch/$name"
if ($LASTEXITCODE) {throw 'run failed'}
}; 


