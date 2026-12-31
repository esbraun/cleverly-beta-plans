function Add-Report([string]$content) {
[IO.File]::AppendAllText((Join-Path (Resolve-Path scratch).Path 'report.md'),$content.Replace("`r",'')+"`n",[Text.UTF8Encoding]::new($false))
}
