[CmdletBinding()]
param([string]$GameDirectory)
$ErrorActionPreference = 'Stop'
if (-not $GameDirectory) { $GameDirectory = $PSScriptRoot }
$exe = (Resolve-Path -LiteralPath (Join-Path $GameDirectory 'RecordShop.exe')).Path
$url = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'playtest-endpoint.txt') -Raw).Trim()
if ($url -cnotmatch '\Ahttps://[a-z0-9-]+\.trycloudflare\.com/v2/npc-reaction\z') {
    throw 'Get the current playtest-endpoint.txt from the host.'
}
$code = Read-Host 'Personal playtest code' -AsSecureString
$pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($code)
try {
    $text = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
    if ($text -cnotmatch '\A[A-Za-z0-9_-]{24,128}\z') { throw 'The playtest code format is invalid.' }
    $start = New-Object Diagnostics.ProcessStartInfo
    $start.FileName = $exe
    $start.WorkingDirectory = Split-Path -Parent $exe
    $start.UseShellExecute = $false
    foreach ($name in @('EXAONE_API_KEY','RECORDSHOP_PLAYTEST_INVITES','RECORDSHOP_DEV_LIVE',
                         'RECORDSHOP_EXTERNAL_LIVE_APPROVED','RECORDSHOP_EXAONE_DAILY_LIMIT')) {
        $start.EnvironmentVariables.Remove($name)
    }
    $start.EnvironmentVariables['RECORDSHOP_LLM_URL'] = $url
    $start.EnvironmentVariables['RECORDSHOP_PLAYTEST_CODE'] = $text
    $process = [Diagnostics.Process]::Start($start)
    $process.Dispose()
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
    $code.Dispose()
}

