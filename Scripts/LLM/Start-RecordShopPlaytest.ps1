[CmdletBinding()]
param(
    [ValidateSet('Start','Status','Stop','CopyInvite')][string]$Action = 'Start',
    [ValidateSet('Mock','Live')][string]$Mode = 'Mock',
    [switch]$Public,
    [ValidateRange(1,20)][int]$Participant = 1,
    [string]$Nginx,
    [string]$Cloudflared,
    [string]$Catalog,
    [string[]]$ClientLog = @()
)
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$homePath = Join-Path $project "Saved/Phase9B/$($Mode.ToLowerInvariant())"
$origin = 'http://127.0.0.1:8766'
$route = '/v2/npc-reaction'
$vault = Join-Path $homePath 'invites.dpapi'
$ledger = Join-Path $homePath 'attempts.sqlite3'
$endpointFile = Join-Path $homePath 'playtest-endpoint.txt'
$stopFile = Join-Path $homePath 'stop.request'

function Read-Secret([Security.SecureString]$Value) {
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Value)
    try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
}

function Probe([string]$Url) {
    if ($Url.StartsWith('https://')) {
        $status = & python -B (Join-Path $PSScriptRoot 'playtest-metrics.py') --probe $Url
        return [int]$status
    }
    $request = [Net.HttpWebRequest]::Create($Url)
    $request.Method = 'POST'
    $request.ContentType = 'application/json'
    $request.ContentLength = 0
    $request.AllowAutoRedirect = $false
    $request.Timeout = 5000
    try { $response = $request.GetResponse() }
    catch [Net.WebException] { $response = $_.Exception.Response }
    if ($null -eq $response) { return 0 }
    try { return [int]$response.StatusCode } finally { $response.Close() }
}

if ($Action -eq 'Status') {
    $target = if (Test-Path -LiteralPath $endpointFile) { (Get-Content -LiteralPath $endpointFile -Raw).Trim() } else { "$origin$route" }
    $lockHeld = $false
    if (Test-Path -LiteralPath (Join-Path $homePath 'operator.lock')) {
        try { $statusLock = [IO.File]::Open((Join-Path $homePath 'operator.lock'), 'Open', 'ReadWrite', 'None'); $statusLock.Dispose() }
        catch [IO.IOException] { $lockHeld = $true }
    }
    "Operator running: $lockHeld"
    if ($lockHeld) { "Endpoint: $target"; "Unauthenticated response: $(Probe $target)" }
    & python -B (Join-Path $PSScriptRoot 'playtest-metrics.py') $homePath @ClientLog
    if ($LASTEXITCODE -ne 0) { throw 'Metrics failed.' }
    return
}
if ($Action -eq 'Stop') {
    if (Test-Path -LiteralPath $homePath) { [IO.File]::WriteAllText($stopFile, '') }
    return
}
if ($Action -eq 'CopyInvite') {
    $items = @(Get-Content -LiteralPath $vault)
    if ($items.Count -ne 20) { throw 'The private invite vault is incomplete.' }
    Set-Clipboard -Value (Read-Secret (ConvertTo-SecureString $items[$Participant - 1]))
    "Participant $Participant code copied to the clipboard. Deliver it privately."
    return
}
if ($Mode -eq 'Live' -and (-not $Public -or $env:RECORDSHOP_EXTERNAL_LIVE_APPROVED -cne '1' -or
    $env:RECORDSHOP_DEV_LIVE -eq '1' -or -not $env:RECORDSHOP_EXAONE_DAILY_LIMIT -or
    -not $env:RECORDSHOP_PLAYTEST_EXPIRES_UTC)) {
    throw 'Live requires public mode, confirmed provider permission, a daily quota and a UTC expiry. Developer Live is unavailable here.'
}
if (-not $Catalog) { $Catalog = Join-Path $PSScriptRoot 'catalog.json' }
$Catalog = (Resolve-Path -LiteralPath $Catalog).Path
if (-not $Nginx) {
    $Nginx = Join-Path $project 'Saved/Phase9B/tools/nginx.exe'
    if (-not (Test-Path -LiteralPath $Nginx)) { $Nginx = (Get-Command nginx.exe -ErrorAction Stop).Source }
}
$Nginx = (Resolve-Path -LiteralPath $Nginx).Path
if ($Public) {
    if (-not $Cloudflared) {
        $Cloudflared = Join-Path $project 'Saved/Phase9B/tools/cloudflared.exe'
        if (-not (Test-Path -LiteralPath $Cloudflared)) { $Cloudflared = (Get-Command cloudflared.exe -ErrorAction Stop).Source }
    }
    $Cloudflared = (Resolve-Path -LiteralPath $Cloudflared).Path
}
$python = (Get-Command python.exe).Source
[void][IO.Directory]::CreateDirectory($homePath)
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if ($Mode -eq 'Live') {
    if ((Get-Item -LiteralPath $homePath -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'The Live state directory cannot be a junction or symbolic link.'
    }
    & icacls.exe $homePath /inheritance:r /grant:r "*${sid}:(OI)(CI)F" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not restrict the Live state directory to the operator.' }
    $rules = (Get-Acl -LiteralPath $homePath).GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
    $allowedSids = @($sid, 'S-1-5-18', 'S-1-5-32-544')
    if ($rules | Where-Object { $_.AccessControlType -eq 'Allow' -and $_.IdentityReference.Value -notin $allowedSids }) {
        throw 'Another identity has access to the Live state directory.'
    }
}

$lock = [IO.File]::Open((Join-Path $homePath 'operator.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$backend = $proxy = $tunnel = $null
$prefix = $homePath.Replace('\','/') + '/'
# Keep Live credentials out of proxy/tunnel child environments.
$originalKey = $env:EXAONE_API_KEY
$originalInvites = $env:RECORDSHOP_PLAYTEST_INVITES
$originalMode = $env:RECORDSHOP_LLM_MODE
$originalDev = $env:RECORDSHOP_DEV_LIVE
$originalApproval = $env:RECORDSHOP_EXTERNAL_LIVE_APPROVED
try {
    Remove-Item -LiteralPath $stopFile,$endpointFile -ErrorAction SilentlyContinue
    if (Probe "$origin$route") { throw 'Port 8766 is already serving requests.' }
    if (Probe "http://127.0.0.1:8765$route") { throw 'Port 8765 is already serving requests.' }
    if (-not (Test-Path -LiteralPath $vault)) {
        if (Test-Path -LiteralPath $ledger) { throw 'The ledger exists but its invite vault is missing.' }
        $random = [Security.Cryptography.RandomNumberGenerator]::Create()
        try {
            $encrypted = foreach ($number in 1..20) {
                $bytes = New-Object byte[] 32
                $random.GetBytes($bytes)
                $plain = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+','-').Replace('/','_')
                ConvertFrom-SecureString (ConvertTo-SecureString $plain -AsPlainText -Force)
            }
        } finally { $random.Dispose() }
        [IO.File]::WriteAllLines("$vault.new", [string[]]$encrypted)
        [IO.File]::Move("$vault.new", $vault)
    }
    $items = @(Get-Content -LiteralPath $vault)
    if ($items.Count -ne 20) { throw 'The private invite vault is incomplete.' }
    $env:RECORDSHOP_PLAYTEST_INVITES = ($items | ForEach-Object { Read-Secret (ConvertTo-SecureString $_) }) -join ','
    $env:RECORDSHOP_LLM_MODE = $Mode.ToLowerInvariant()
    $env:RECORDSHOP_DEV_LIVE = $null
    $env:EXAONE_API_KEY = $null
    if ($Mode -eq 'Mock') { $env:RECORDSHOP_EXTERNAL_LIVE_APPROVED = $null }
    else { $env:EXAONE_API_KEY = Read-Secret (Read-Host 'EXAONE key (server only)' -AsSecureString) }
    try {
        $backend = Start-Process $python -ArgumentList @('-u','-B',('"'+(Join-Path $PSScriptRoot 'backend.py')+'"'),
            '--playtest','--database',('"' + $ledger + '"'),'--catalog',('"' + $Catalog + '"')) -WindowStyle Hidden -PassThru `
            -RedirectStandardOutput (Join-Path $homePath 'backend.jsonl') -RedirectStandardError (Join-Path $homePath 'backend.stderr')
    } finally { $env:EXAONE_API_KEY = $null; $env:RECORDSHOP_PLAYTEST_INVITES = $null }
    New-Item -ItemType Directory -Path @((Join-Path $homePath 'logs'),(Join-Path $homePath 'temp')) -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'playtest-nginx.conf') -Destination (Join-Path $homePath 'proxy.conf')
    $proxyArgs = @('-p',('"' + $prefix + '"'),'-c','proxy.conf','-g','"daemon off;"')
    $proxy = Start-Process $Nginx -ArgumentList $proxyArgs -WindowStyle Hidden -PassThru -WorkingDirectory $homePath
    $deadline = [DateTime]::UtcNow.AddSeconds(15)
    while ((Probe "$origin$route") -ne 401) {
        if ($backend.HasExited -or $proxy.HasExited -or [DateTime]::UtcNow -ge $deadline) { throw 'Local backend/proxy startup failed.' }
        Start-Sleep -Milliseconds 250
    }
    if ($Public) {
        for ($attempt = 1; $attempt -le 3; $attempt++) {
            $logName = if ($attempt -eq 1) { 'tunnel' } else { "tunnel-attempt-$attempt" }
            $tunnelLog = Join-Path $homePath "$logName.stderr"
            $tunnel = Start-Process $Cloudflared -ArgumentList @('tunnel','--no-autoupdate','--url',$origin) -WindowStyle Hidden -PassThru `
                -RedirectStandardOutput (Join-Path $homePath "$logName.stdout") -RedirectStandardError $tunnelLog
            $deadline = [DateTime]::UtcNow.AddSeconds(45)
            do {
                if (Test-Path -LiteralPath $stopFile) { return }
                $tunnelText = '' + (Get-Content -LiteralPath $tunnelLog -Raw)
                $urlMatch = [regex]::Match($tunnelText, 'https://[a-z0-9-]+\.trycloudflare\.com')
                if ($tunnel.HasExited -or [DateTime]::UtcNow -ge $deadline) { break }
                if ($urlMatch.Success -and $tunnelText -match 'Registered tunnel connection') { break }
                Start-Sleep -Milliseconds 500
            } while ($true)
            if (-not $urlMatch.Success -and $tunnel.HasExited) {
                # Read again after exit so a just-written provisioning failure is included.
                $tunnelText = '' + (Get-Content -LiteralPath $tunnelLog -Raw)
                if ($tunnelText -match 'quick tunnel provisioning failed with status 429\b') {
                    if ($attempt -eq 3) { throw "Cloudflare Quick Tunnel provisioning returned HTTP 429 on all 3 attempts. See $logName.stderr." }
                    Write-Warning "Cloudflare Quick Tunnel provisioning returned HTTP 429. Retrying in $(5 * $attempt) seconds. See $logName.stderr."
                    for ($tick = 0; $tick -lt (10 * $attempt); $tick++) {
                        if (Test-Path -LiteralPath $stopFile) { return }
                        Start-Sleep -Milliseconds 500
                    }
                    continue
                }
            }
            if (-not $urlMatch.Success) { throw "Quick Tunnel did not allocate a public URL. See $logName.stderr." }
            if ($tunnel.HasExited -or $tunnelText -notmatch 'Registered tunnel connection') {
                throw "Quick Tunnel received a public URL but did not register a running connector. See $logName.stderr."
            }
            break
        }
        $endpoint = "$($urlMatch.Value)$route"
        $deadline = [DateTime]::UtcNow.AddSeconds(60)
        do {
            if (Test-Path -LiteralPath $stopFile) { return }
            if ($backend.HasExited -or $proxy.HasExited -or $tunnel.HasExited) {
                throw "A deployment process exited during the public HTTPS check. See backend.stderr and $logName.stderr."
            }
            $check = & $python -B (Join-Path $PSScriptRoot 'playtest-metrics.py') --probe-detail $endpoint | ConvertFrom-Json
            if ($LASTEXITCODE -ne 0 -or -not $check) { throw 'Public HTTPS probe failed to run.' }
            if ($check.tls -and $check.status -eq 401 -and $check.invite_required) { break }
            if ($check.stage -in @('certificate','tls') -or
                $check.status -notin @(0,502,503,504,530) -or [DateTime]::UtcNow -ge $deadline) {
                throw "Public HTTPS probe failed (stage: $($check.stage), status: $($check.status), TLS: $($check.tls)). Expected verified HTTP 401 invite_required. See $logName.stderr."
            }
            Start-Sleep -Milliseconds 500
        } while ($true)
        [IO.File]::WriteAllText($endpointFile, "$endpoint`r`n")
    } else { $endpoint = "$origin$route" }
    "Endpoint: $endpoint"
    'The operator is running. Use -Action Status or -Action Stop in a second PowerShell window.'
    while (-not (Test-Path -LiteralPath $stopFile)) {
        if ($backend.HasExited -or $proxy.HasExited -or ($tunnel -and $tunnel.HasExited)) { throw 'A deployment process exited.' }
        if ($Mode -eq 'Live' -and [DateTimeOffset]::UtcNow -ge [DateTimeOffset]::Parse($env:RECORDSHOP_PLAYTEST_EXPIRES_UTC)) { break }
        Start-Sleep -Milliseconds 500
    }
} finally {
    if ($tunnel -and -not $tunnel.HasExited) { $tunnel.Kill(); [void]$tunnel.WaitForExit(5000) }
    Remove-Item -LiteralPath $endpointFile -ErrorAction SilentlyContinue
    if ($proxy -and -not $proxy.HasExited) {
        $quit = Start-Process $Nginx -ArgumentList ($proxyArgs + @('-s','quit')) -WindowStyle Hidden -PassThru -WorkingDirectory $homePath
        [void]$quit.WaitForExit(5000)
        if (-not $proxy.WaitForExit(45000)) {
            Start-Process $Nginx -ArgumentList ($proxyArgs + @('-s','stop')) -WindowStyle Hidden -Wait -WorkingDirectory $homePath
            if (-not $proxy.WaitForExit(5000)) { $proxy.Kill() }
        }
    }
    if ($backend -and -not $backend.HasExited) { $backend.Kill(); [void]$backend.WaitForExit(5000) }
    $env:EXAONE_API_KEY = $originalKey
    $env:RECORDSHOP_PLAYTEST_INVITES = $originalInvites
    $env:RECORDSHOP_LLM_MODE = $originalMode
    $env:RECORDSHOP_DEV_LIVE = $originalDev
    $env:RECORDSHOP_EXTERNAL_LIVE_APPROVED = $originalApproval
    $lock.Dispose()
}



