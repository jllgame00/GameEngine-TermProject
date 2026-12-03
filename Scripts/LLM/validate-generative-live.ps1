param(
    [string]$Database = (Join-Path $PSScriptRoot '..\..\Saved\phase6-dev-live.sqlite3'),
    [ValidateSet('first-visits', 'revisits')][string]$Suite = 'first-visits',
    [ValidateRange(1024, 65535)][int]$Port = 8765,
    [switch]$Serve
)

$ErrorActionPreference = 'Stop'
if (-not $env:EXAONE_API_KEY) {
    throw 'Run in the PowerShell session where EXAONE_API_KEY is already set.'
}
if ($env:RECORDSHOP_EXTERNAL_LIVE_APPROVED -eq '1' -or
        $env:RECORDSHOP_PLAYTEST_INVITES -cnotmatch '^[A-Za-z0-9_-]{24,128}$') {
    throw 'Use the existing single developer invite and disable external mode for local validation.'
}
if (-not (Test-Path -LiteralPath $Database -PathType Leaf)) {
    throw 'Point -Database at the existing developer Live ledger.'
}

$previousMode = $env:RECORDSHOP_LLM_MODE
$previousDevLive = $env:RECORDSHOP_DEV_LIVE
$previousEncoding = [Console]::OutputEncoding
try {
    $env:RECORDSHOP_LLM_MODE = 'live'
    $env:RECORDSHOP_DEV_LIVE = '1'
    [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
    $backend = Join-Path $PSScriptRoot 'backend.py'
    if ($Serve) {
        python -X utf8 -uB $backend --database $Database --port $Port
    } else {
        python -X utf8 -uB $backend --database $Database --sample-generative $Suite
    }
    $code = $LASTEXITCODE
} finally {
    $env:RECORDSHOP_LLM_MODE = $previousMode
    $env:RECORDSHOP_DEV_LIVE = $previousDevLive
    [Console]::OutputEncoding = $previousEncoding
}
exit $code
