# Candidate configurations from the two X54 plans tables, positive allocated share only.
$rows = foreach ($r in "l3-rerun","l3-rerun2") {
    Import-Csv "plans/rows/X54/diag/$r/timing.csv" | Where-Object {[double]$_.share -gt 0}
}
$keys=$rows | Sort-Object design,sizes,clusters,fit -Unique
$keys | Group-Object g_bounds | Select-Object Name,Count
$keys | Where-Object g_bounds -eq auto | Group-Object design | Sort-Object Name | Select-Object Name,Count
$keys | Where-Object g_bounds -eq auto | Group-Object fit | Select-Object Name,Count
$keys | Where-Object g_bounds -eq auto | Group-Object clusters | Select-Object Name,Count
# Directory evidence even when key.csv blobs are absent.
$env:GIT_NO_LAZY_FETCH='1'
$paths = foreach ($stage in "","2") {
    $part=if ($stage) {"V"} else {"W"}
    foreach($i in 0..7) {
        git -C plans ls-tree -r --name-only "origin/claude/x54-l3-rerun$stage-$part$i" "rows/X54/diag/l3-rerun$stage/run" |
            Where-Object { $_.EndsWith('/key.csv') } | ForEach-Object { $_.Split('/')[-2] }
    }
}
$selected=$keys | Where-Object { "$($_.design)__$($_.sizes)__j$($_.clusters)" -in $paths }
"visible paths $($paths.Count), selected $($selected.Count)"
$selected|Group-Object g_bounds|Select-Object Name,Count
