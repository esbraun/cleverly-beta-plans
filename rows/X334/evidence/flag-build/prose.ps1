# Run in tmle with the environment of checks.py.
$pages = git diff --name-only -- docs
foreach ($page in $pages) {
    Write-Output $page
    & ../env/Scripts/python.exe -m tests.prose --path $page
}
