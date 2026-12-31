$run="./plans/rows/X393/evidence/build/run.ps1"
$dir="../plans/rows/X393/evidence/build"
& $run tmle ruff-check ruff check .
& $run tmle ruff-format ruff format --check .
& $run tmle mypy mypy
& $run tmle selection "$dir/selection.py"
& $run tmle impact "$dir/docs.py" impact
foreach($page in "inference","longitudinal-tmle","replicate-weights"){
    & $run tmle "prose-$page" tests.prose --path "docs/technical-reference/$page.md"
}
