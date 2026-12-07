# RecordShop Windows 팀 개발 환경

검증 기준 엔진은 Epic Games Launcher의 **Unreal Engine 5.8.2**다. 이 PC의 엔진 Changelist는 `56702186`, Compatible Changelist와 `UnrealEditor.modules`의 Build ID는 `55116800`이다. 각 팀원은 실제 설치 경로의 `Engine/Build/Build.version`과 `Engine/Binaries/Win64/UnrealEditor.modules`를 확인한다. `.uproject`의 `EngineAssociation: 5.8`은 설치 계열을 가리키며, 모듈 호환성은 선택한 엔진과 빌드된 모듈의 매니페스트에 달려 있다. [Epic의 바이너리 버전 관리 설명](https://dev.epicgames.com/documentation/unreal-engine/how-to-version-binaries-in-unreal-engine)

## 설치

- Epic Games Launcher에서 UE 5.8.2를 설치한다.
- Visual Studio Installer에서 **Game development with C++** 워크로드, **MSVC v143 x64/x86 빌드 도구**, **Windows SDK 10.0.22621.0**을 설치한다. 이 PC에서 UBT가 사용한 조합은 Visual Studio 2022 Community 17.14, MSVC 디렉터리 `14.44.35207`, Windows SDK `10.0.22621.0`이다. [UE 5.8 빌드 설정](https://dev.epicgames.com/documentation/en-us/unreal-engine/build-configuration-for-unreal-engine)
- Git for Windows와 Git LFS를 설치한다. 엔진에 `ModelingToolsEditorMode`와 `GameplayStateTree`가 있어야 한다. Python 및 Geometry Script는 일부 검증 도구를 실행할 때만 필요하다.

## 첫 빌드와 실행

PowerShell에서 아래를 실행한다. 기존 프로젝트를 보존하려면 새 폴더에 클론한다. 원격에서 제공되는 커밋은 팀에서 전달받은 최종 SHA와 대조한다. Phase 10A 조사 시 원격 feature는 `b6759ef`, 작업 장비의 Phase 10 통합 기준은 `f53d4e4`였다.

```powershell
git clone --branch feature/final-game-completion https://github.com/jllgame00/GameEngine-TermProject.git RecordShop-clean
Set-Location RecordShop-clean
git lfs install --local
git lfs pull
git lfs fsck HEAD

$engineRoot = 'C:/Program Files/Epic Games/UE_5.8'
$project = (Resolve-Path RecordShop.uproject).Path
& ./Scripts/Unreal/Test-RecordShopEnvironment.ps1 -EngineRoot $engineRoot
& "$engineRoot/Engine/Build/BatchFiles/Build.bat" -ProjectFiles "-Project=$project" -Game -CurrentPlatform
& "$engineRoot/Engine/Build/BatchFiles/Build.bat" RecordShopEditor Win64 Development "-Project=$project" -WaitMutex
```

진단 스크립트는 Phase 10A의 파일이다. 해당 파일이 포함된 커밋에서 사용할 수 있다. 솔루션에서는 **Development Editor / Win64 / RecordShop**을 빌드한다. 성공 후 다음 명령으로 동일한 엔진의 에디터를 시작한다.

```powershell
& "$engineRoot/Engine/Binaries/Win64/UnrealEditor.exe" "$project"
```

`/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox`를 열고 Blueprint Compile 후 PIE를 시작한다. 먼저 Title에서 새 게임을 시작해 Prologue, Tutorial, 첫 손님을 확인한다. 외부 LLM 설정이 없는 개발 PC에서는 게임의 Offline 경로로 플레이할 수 있다.

## 모듈 버전 오류 대응

1. 오류 전문과 `Saved/Logs/RecordShop.log`를 기록한다. 정확한 엔진 버전, Changelist, 엔진과 프로젝트의 `.modules` Build ID, Visual Studio·MSVC·SDK 및 Git SHA도 함께 기록한다.
2. 프로젝트에 모듈 DLL이 없으면 위 Development Editor 빌드를 실행한다. DLL이 있고 Build ID가 다르면 에디터를 종료하고 동일 엔진에서 다시 빌드한다. 다른 엔진 또는 오래된 체크아웃의 DLL이 남아 있다면 본인 작업을 보존한 별도 체크아웃에서 검증한다.
3. Visual Studio나 SDK 미탐지 오류는 Visual Studio Installer에서 해당 구성 요소를 설치한 후 다시 빌드한다. LFS 포인터 또는 누락 경로가 발견되면 `git lfs pull` 이후 실제 파일을 확인한다.
4. UBA 실행이나 파일 쓰기 권한 오류는 로그의 첫 실패 경로를 확인한다. Phase 10A에서 확인한 경로는 사용자 `%LOCALAPPDATA%/UnrealBuildTool/Trace.uba`와 엔진 `Engine/Intermediate/ProjectFiles`였다. 관리형 터미널의 쓰기 제약이 있다면 일반 사용자 PowerShell 또는 팀 개발용 빌드 환경에서 다시 실행한다. 엔진 설치 경로 자체가 쓰기를 거부하면 팀에서 관리하는 쓰기 가능한 위치에 동일한 엔진 빌드를 설치하고 `$engineRoot`를 갱신한다. UBA 캐시 및 디투어 문제에는 `-NoUBA`를 사용할 수 있다. UE 5.8.2에서는 이 옵션으로도 로컬 실행기가 내부에서 UBA를 사용할 수 있다. 팀원은 엔진 Build ID 조작 없이 실제 빌드 결과를 확인한다.

`develop`에는 별도 게임 C++ 모듈이 없다. Feature는 `RecordShop` Runtime 모듈과 Editor/Game 타깃을 추가하며, 모듈은 HTTP와 Json에 의존한다. 두 브랜치 모두 `Binaries`와 `Intermediate`를 제외하므로 엔진 설치만 끝난 상태에서는 Feature의 프로젝트 모듈을 먼저 빌드해야 한다.

## 플레이 검증만 하는 경우

Owner가 배포한 Shipping ZIP을 별도 폴더에 모두 압축 해제한 뒤 패키지 루트의 `RecordShop.exe`를 실행한다. 개발용 `.uproject`나 Visual Studio가 필요하지 않다. 배포본의 빌드 날짜와 커밋을 확인한다. Phase 10A가 포함된 Shipping은 후속 단계에서 제공된다.

외부 LLM 참가자용 패키지는 Owner가 함께 제공한 `Play-RecordShop.ps1`을 실행하고 참가 코드를 입력한다. [기존 참가자 런처 안내](Phase9BExternalLLMDeploymentReport.md)

## Owner의 현재 작업 트리 클린 빌드

Phase 11에서 Owner는 아래 절차로 Project Files 12.38초, Development Editor 88.61초, 새 PCH 포함 9/9 액션, DLL 생성 및 Build ID 일치, Editor 시작을 확인했다. 별도 팀원 PC의 상태는 각 PC에서 확인한다. [Owner 검증 및 Shipping 절차](Phase11FinalReleasePreparationReport.md)

아직 커밋되지 않은 변경을 포함해서 검증하려면 RecordShop 루트의 **일반 Windows PowerShell**에서 아래 명령을 실행한다. 이 프로젝트의 네이티브 빌드·PIE 입력인 `.uproject`, `Config`, `Content`, `Source`를 새 폴더로 복제한다. `Binaries`, `Intermediate`, `Saved`, 프로젝트 PCH는 생성된 새 폴더에서 시작한다. 복제본의 빌드와 기동이 끝날 때까지 기존 에디터를 종료한 상태를 유지한다.

```powershell
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path .).Path
$engineRoot = 'C:/Program Files/Epic Games/UE_5.8'
& "$repo/Scripts/Unreal/Test-RecordShopEnvironment.ps1" -EngineRoot $engineRoot

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$cleanRoot = Join-Path $repo 'Saved/OwnerCleanBuild'
New-Item -ItemType Directory -Path $cleanRoot -Force | Out-Null
$clean = Join-Path $cleanRoot "RecordShop-$stamp"
New-Item -ItemType Directory -Path $clean | Out-Null
Copy-Item -LiteralPath (Join-Path $repo 'RecordShop.uproject') -Destination $clean
foreach ($dir in 'Config','Content','Source') {
    robocopy (Join-Path $repo $dir) (Join-Path $clean $dir) /E /R:1 /W:1 /XJ /XD Binaries Intermediate Saved
    if ($LASTEXITCODE -ge 8) { throw "Copy failed for $dir (robocopy $LASTEXITCODE)" }
}
foreach ($dir in 'Binaries','Intermediate','Saved') {
    if (Test-Path -LiteralPath (Join-Path $clean $dir)) { throw "Unexpected pre-existing $dir" }
}

$project = Join-Path $clean 'RecordShop.uproject'
$build = "$engineRoot/Engine/Build/BatchFiles/Build.bat"
& $build -ProjectFiles "-Project=$project" -Game -CurrentPlatform "-Log=$clean/GenerateProjectFiles.log"
if ($LASTEXITCODE) { throw "Project files failed ($LASTEXITCODE)" }
& $build RecordShopEditor Win64 Development "-Project=$project" -WaitMutex "-Log=$clean/DevelopmentEditor.log"
if ($LASTEXITCODE) { throw "Development Editor failed ($LASTEXITCODE)" }

$moduleManifest = Join-Path $clean 'Binaries/Win64/UnrealEditor.modules'
$module = Get-Content -LiteralPath $moduleManifest -Raw | ConvertFrom-Json
$engine = Get-Content -LiteralPath "$engineRoot/Engine/Binaries/Win64/UnrealEditor.modules" -Raw | ConvertFrom-Json
if ($module.BuildId -ne $engine.BuildId) { throw 'Engine / project Build ID mismatch' }
if (!$module.Modules.RecordShop) { throw 'RecordShop module is absent from the manifest' }
if (!(Test-Path -LiteralPath (Join-Path "$clean/Binaries/Win64" $module.Modules.RecordShop))) { throw 'RecordShop module DLL is absent' }
& "$engineRoot/Engine/Binaries/Win64/UnrealEditor.exe" "$project" /Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox
```

환경 진단에서 `MissingFilesOrLfsPointers` 또는 `MissingPlugins`가 나오면 복제 전에 해소한다. UE 5.8.2 빌드가 UBA 실행 또는 디투어에서만 실패하면 새 폴더를 사용해 같은 Development Editor 명령에 `-NoUBA`를 추가한다. `Trace.uba` 백업 또는 엔진 `Intermediate/ProjectFiles`의 쓰기 오류는 실패 경로에서 발생한 권한 문제로 다룬다. 프로젝트 파일 생성 로그, Development Editor 로그, 새 `.modules` Build ID, 메인 맵 로드·Blueprint Compile·PIE 결과를 함께 보관한다.
