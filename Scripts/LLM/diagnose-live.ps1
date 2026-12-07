param(
    [string]$Database = (Join-Path $PSScriptRoot '..\..\Saved\phase6-dev-live.sqlite3'),
    [ValidatePattern('^RS00[1-9]$|^RS01[0-2]$')][string]$RecordId = 'RS001',
    [ValidatePattern('^RS00[1-9]$|^RS01[0-2]$')][string]$PriorRecordId = 'RS003'
)

$ErrorActionPreference = 'Stop'
if (-not $env:EXAONE_API_KEY) {
    throw 'Run in the PowerShell session where EXAONE_API_KEY is already set.'
}
if ($env:RECORDSHOP_LLM_MODE -ne 'live' -or $env:RECORDSHOP_DEV_LIVE -ne '1' -or
        $env:RECORDSHOP_EXTERNAL_LIVE_APPROVED -eq '1' -or -not $env:RECORDSHOP_PLAYTEST_INVITES) {
    throw 'Use the developer Live environment with the existing private developer invite.'
}
if (-not (Test-Path -LiteralPath $Database -PathType Leaf)) {
    throw 'Point -Database at the existing developer Live ledger.'
}

python -B (Join-Path $PSScriptRoot 'backend.py') --database $Database --diagnose $RecordId $PriorRecordId
exit $LASTEXITCODE
