param(
    [Parameter(Mandatory)]
    [string]$EngineRoot
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$engine = (Resolve-Path -LiteralPath $EngineRoot).Path
$project = Get-Content -Raw -LiteralPath (Join-Path $repository 'RecordShop.uproject') | ConvertFrom-Json
$version = Get-Content -Raw -LiteralPath (Join-Path $engine 'Engine/Build/Build.version') | ConvertFrom-Json
$engineModules = Get-Content -Raw -LiteralPath (Join-Path $engine 'Engine/Binaries/Win64/UnrealEditor.modules') | ConvertFrom-Json
$projectModulesPath = Join-Path $repository 'Binaries/Win64/UnrealEditor.modules'
$projectModules = if (Test-Path -LiteralPath $projectModulesPath) {
    Get-Content -Raw -LiteralPath $projectModulesPath | ConvertFrom-Json
}
$expectedDll = Join-Path $repository 'Binaries/Win64/UnrealEditor-RecordShop.dll'
$moduleState = if (!$projectModules -or !(Test-Path -LiteralPath $expectedDll)) {
    'Missing; build RecordShopEditor Win64 Development'
} elseif ($projectModules.BuildId -ne $engineModules.BuildId) {
    'Build ID mismatch; rebuild using the selected engine'
} else {
    'Build ID matches; source freshness requires a build'
}

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
$visualStudio = if (Test-Path -LiteralPath $vswhere) {
    & $vswhere -all -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -format json |
        ConvertFrom-Json | ForEach-Object {
            [pscustomobject]@{
                Version = $_.installationVersion
                Path = $_.installationPath
                MSVC = @(Get-ChildItem -LiteralPath (Join-Path $_.installationPath 'VC/Tools/MSVC') -Directory -ErrorAction SilentlyContinue |
                    ForEach-Object { [string]$_.Name })
            }
        }
}
$sdkRoot = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits/10/Include'
$windowsSDKs = @(Get-ChildItem -LiteralPath $sdkRoot -Directory -ErrorAction SilentlyContinue |
    ForEach-Object { [string]$_.Name })
$installedPlugins = @(Get-ChildItem -LiteralPath (Join-Path $engine 'Engine/Plugins') -Recurse -Filter '*.uplugin' -File |
    ForEach-Object BaseName)
$requiredPlugins = @($project.Plugins | Where-Object Enabled | ForEach-Object Name)

$lfsVersion = & git -C $repository lfs version
if ($LASTEXITCODE -ne 0) { throw 'Git LFS is required.' }
$lfsPaths = @(& git -C $repository lfs ls-files --name-only)
if ($LASTEXITCODE -ne 0) { throw 'Unable to enumerate Git LFS paths.' }
$pointerPrefix = 'version https://git-lfs.github.com/spec/v1'
$incompleteLfs = foreach ($path in $lfsPaths) {
    $file = Join-Path $repository $path
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
        $path
        continue
    }
    $stream = [IO.File]::OpenRead($file)
    try {
        $bytes = [byte[]]::new($pointerPrefix.Length)
        $count = $stream.Read($bytes, 0, $bytes.Length)
        if ($count -eq $bytes.Length -and [Text.Encoding]::ASCII.GetString($bytes) -eq $pointerPrefix) {
            $path
        }
    } finally {
        $stream.Dispose()
    }
}

[pscustomobject]@{
    EngineAssociation = $project.EngineAssociation
    EngineVersion = "$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)"
    EngineChangelist = $version.Changelist
    CompatibleChangelist = $version.CompatibleChangelist
    EngineBuildId = $engineModules.BuildId
    ProjectBuildId = $projectModules.BuildId
    ProjectModuleState = $moduleState
    ProjectModules = @($project.Modules | ForEach-Object Name)
    VisualStudio = @($visualStudio)
    WindowsSDKs = $windowsSDKs
    RequiredPlugins = $requiredPlugins
    MissingPlugins = @($requiredPlugins | Where-Object { $_ -notin $installedPlugins })
    GitLfsVersion = $lfsVersion
    LfsPathsChecked = $lfsPaths.Count
    MissingFilesOrLfsPointers = @($incompleteLfs)
} | ConvertTo-Json -Depth 6
