# Run from the directory containing the three checkouts, with scratch/merge4 as the script folder.
. "$PSScriptRoot/setup.ps1"
foreach ($tree in 'tmle','before','main') {
    Set-CheckTree $tree
    & $py "$s/fits.py"
    if ($LASTEXITCODE) {throw "Fit check failed in $tree"}
}
Set-CheckTree tmle
& $py "$s/compare.py"
