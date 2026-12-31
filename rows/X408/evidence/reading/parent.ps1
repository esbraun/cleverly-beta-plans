$p="env/Scripts/python.exe"
$ErrorActionPreference="Stop"
$enc=[System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding=$enc
foreach($name in @('inference/results','inference/influence','longitudinal/estimator')){
 $lines=git -C tmle show "3992d44c:src/cleverly/$name.py"
 if ($LASTEXITCODE -ne 0){throw $name}
 $dest="$pwd/scratch/"+($name.Split('/')[-1])+'.py'
 [IO.File]::WriteAllText($dest,($lines -join "`n")+"`n",$enc)
 if((git -C tmle rev-parse "3992d44c:src/cleverly/$name.py") -ne (git hash-object --no-filters $dest)){throw $name}
}
$env:OPENBLAS_CORETYPE="Haswell"
$env:PYTHONHASHSEED="88001"
foreach($role in 'main1','main2','build'){
 & $p scratch/actual.py $role
 if($LASTEXITCODE -ne 0){throw $role}
}
