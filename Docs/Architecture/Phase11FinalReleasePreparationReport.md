# RecordShop Phase 11 최종 릴리스 준비

**Owner Clean Build** PASS  
**Windows Cook** PASS  
**Windows Shipping 빌드** Codex 권한에서 차단  
**최종 Shipping 오디오** 실행 파일 생성 대기  
**Team PC Validation** PENDING

## Owner Clean Build

Owner의 일반 Windows PowerShell 복제본에서 Project Files 생성 **12.38초**, Development Editor 빌드 **88.61초**를 확인했다. UBA가 **9/9** 액션을 완료했으며 새 SharedPCH 컴파일, `UnrealEditor-RecordShop.dll` 링크 및 타깃 메타데이터 생성이 기록돼 있다. Engine과 Project의 `UnrealEditor.modules`는 Build ID **55116800**으로 일치한다. UE 5.8.2, CL `56702186`, MSVC `14.44.35226`, Windows SDK `10.0.22621.0`을 사용했다. Editor 로그에서 Production 메인 맵, 새 게임 진입과 PIE 흐름을 확인했다. Owner와 현재 작업 트리에서 모두 LFS 960개 경로 중 누락 또는 미복원 포인터가 **0개**였다. [Project Files 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/GenerateProjectFiles.log) · [Editor 빌드 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/DevelopmentEditor.log) · [Project Build ID](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/Binaries/Win64/UnrealEditor.modules) · [Editor 실행 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/Saved/Logs/RecordShop.log) · [작업 트리 LFS 진단](../../Saved/Phase11/working-tree-environment.json)

## 변경 파일 감사

- 원격 feature는 `b6759eff255e82b01f714afac3e995f038779869`, 로컬 HEAD는 `f53d4e418d4b4b353fadf58299920ced56034594`다. 원격 `develop`과 `feature/additional-customers`는 `5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27`이다.
- Phase 10 커밋은 **225경로**로 추가 206, 수정 19다. 게임 에셋 158, LFS 규칙 1, 런타임·서비스 3, 디자이너 원본 자료 46, 리뷰 씬 3, 검증·제작 도구 13, 보고서 1을 확인했다. 전체 감사 원장은 후속 미커밋 항목과 이 보고서를 합쳐 **230개 고유 경로**다. [전체 파일 감사 CSV](../../Saved/Phase11/phase10-to-release-files.csv)
- 변경 목록 중 런타임 `Content`와 `Source` **162경로**의 Owner 복제본 SHA-256이 현재 작업 트리와 일치했다. 미커밋 에셋은 C04·C05·C06의 BP 3개, D·E 재질 2개, D BlendSpace 1개다. `Config`와 네이티브 `Source`에 Phase 10B 이후의 미커밋 변경은 없다. [감사 요약](../../Saved/Phase11/audit-summary.json)
- `Saved/`, `Binaries/`, `Intermediate/`, DDC, IDE 파일에는 기존 Git 제외 규칙을 적용한다. 캡처, 오디오 파형, 검증 복제본, 런처 대역, UBT 로그, Git bundle은 로컬 증거로 보존한다. 기존의 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 접근 경고는 추적 파일 감사에 영향을 주지 않았으며 폴더는 건드리지 않았다.
- 현재 LFS 페이로드 960개를 SHA-256으로 대조했다. 954개는 HEAD 포인터와, 보정한 6개는 Phase 10A·10B 원장과 일치했다. 예상 밖 변경은 0개다. Unreal 소스 테스트 21개와 LLM 백엔드의 Mock·루프백 테스트 33개도 통과했다. [LFS 해시 검증](../../Saved/Phase11/lfs-content-audit.json) · [Unreal 테스트](../../Saved/Phase11/unreal-source-tests.txt) · [백엔드 테스트](../../Saved/Phase11/backend-tests.txt)

### 디자이너 기여 보존

디자이너 `laneve471`의 세 커밋과 전달 경로 194개를 확인했다. 194개 모두 Phase 10 커밋 안의 Git blob이 원본과 일치한다. 현재는 표면·접지 후속 수정 6개가 작업 트리에 있다. 원본 7종의 미리깅 ZIP과 미리보기, 리뷰 맵 3패키지는 저장소에 보존한다. Production 메인 맵 의존성 조사에서는 리뷰 씬 참조가 없었다. [디자이너 원본 이력 bundle](../../Saved/Phase11/designer-c04-c06.bundle) · [Phase 10 원본 파일 조사](Phase10FinalCustomerIntegrationReport.md)

| 원본 커밋 | 내용 |
| --- | --- |
| `91963eb7b8db7f7aaf96670f419334805055056b` | C04–C06 고객과 고유 애니메이션 |
| `4bff70f8f8c9e2ce51c6a87fbbf0c86f99bb4522` | 추가 고객 애니메이션 리뷰 씬 |
| `5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27` | 제작 원본과 미리보기 정리 |

원본 커밋은 `origin/develop`과 `origin/feature/additional-customers`에 있으며 현재 feature HEAD의 조상에는 포함되지 않는다. 로컬 bundle은 공통 커밋 `e85369c2bcecd154f75fae638d9f289894b56252` 이후 세 커밋을 담았고 `git bundle verify`가 통과했다. LFS 원본의 바이트는 기존 Git LFS 저장소와 복원된 작업 트리에 있다. 현재 feature와 원본 SHA의 차집합에도 위 세 커밋만 있다. 승인 뒤 최종 11개 경로를 커밋하고, **검증한 원본 SHA**를 `git merge --no-ff -s ours 5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27`로 연결하면 feature 트리를 유지하면서 원본 작성자와 세 커밋을 계보에 포함할 수 있다. 연결 후 `git diff --exit-code HEAD^1 HEAD`와 각 SHA의 `git merge-base --is-ancestor <SHA> HEAD`로 확인한다. [Git bundle 공식 문서](https://git-scm.com/docs/git-bundle) · [Git merge 공식 문서](https://git-scm.com/docs/git-merge)

### 승인 대상과 메시지

Phase 10의 `f53d4e4`는 이미 로컬에 있으므로 그대로 올릴 대상이다. 후속 커밋 화이트리스트는 정확히 **11개**다. [커밋 대상 CSV](../../Saved/Phase11/final-commit-files.csv)

- `Content/RecordShop/Animation/Customers/Customer04/A_C04_BS_Idle_Walk_Run.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Blueprints/BP_Customer04.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Materials/M_C04_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Blueprints/BP_Customer05.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Materials/M_C05_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Blueprints/BP_Customer06.uasset`
- `Docs/Architecture/Phase10ACharacterPolishReport.md`
- `Docs/Architecture/Phase10BFinalReleaseBlockerReport.md`
- `Docs/Architecture/Phase11FinalReleasePreparationReport.md`
- `Docs/Architecture/RecordShopTeamSetup.md`
- `Scripts/Unreal/Test-RecordShopEnvironment.ps1`

후속 커밋 메시지 `fix(recordshop): 최종 고객 접지·재질 보정 및 릴리스 검증 문서화`  
원본 이력 연결 메시지 `merge: 디자이너 C04~C06 원본 기여 이력 연결`

## 최종 Windows Shipping 준비

기존 Shipping 실행 파일은 2026-12-03 산출물이다. `f53d4e4`에서 런타임 C++ `RecordShopNpcReaction.cpp`에 F의 `AM_Clapping` 매핑이 추가됐으므로 Win64 **Game Shipping** 타깃을 새로 빌드해야 한다. Owner의 Win64 **Development Editor** DLL은 동일 소스의 쿠킹에 사용했다. 격리 후보의 정식 UAT 명령은 Game Shipping 빌드 단계에서 `Log.BackupLogFile`/`FileSystem.MoveFile` 접근 거부, 종료 코드 `-532462766`으로 중단됐다. Shipping 실행 파일과 Archive가 생성되지 않았다. [UAT 원본 로그](../../Saved/Phase11/RC-20261207-195012-629/uat-output.txt) · [결과 JSON](../../Saved/Phase11/shipping-result.json)

별도 Windows Cook은 첫 실행에서 1,097개 패키지를 처리했고, 설치본 DDC 쓰기 오류로 종료 코드 1을 반환했다. 작업 폴더의 로컬 DDC로 재시도한 증분 Cook은 **1,097/1,097, 오류 0개, 종료 코드 0**을 확인했다. 명령 요약의 경고 1건은 Windows ROOT 인증서 저장소 접근이었다. 결과에서 Production 맵, D의 최종 BlendSpace, D/E/F BP, LP 12곡의 누락은 0개였다. `Dev`와 `Developers` 패키지는 0개였다. [첫 Cook 로그](../../Saved/Phase11/RC-20261207-195012-629/cook-only.log) · [로컬 DDC 재시도 로그](../../Saved/Phase11/RC-20261207-195012-629/cook-ddc-retry.log) · [Cook 에셋 감사](../../Saved/Phase11/cook-audit.json)

아래는 Owner 일반 Windows PowerShell에서 실행할 Windows x64 배포 후보 절차다. Owner Clean Build 복제본의 `.uproject`, `Config`, `Content`, `Source` 전체 **1,034개 파일**이 현재 작업 트리와 SHA-256으로 일치한다. 새 출력 폴더를 사용한다. [복제본 입력 해시 대조](../../Saved/Phase11/owner-snapshot-audit.json) · [Epic UAT 빌드·쿠킹·패키징 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/build-operations-cooking-packaging-deploying-and-running-projects-in-unreal-engine)

```powershell
$repo = (Resolve-Path .).Path
$engine = 'C:/Program Files/Epic Games/UE_5.8/Engine'
$project = Join-Path $repo 'Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/RecordShop.uproject'
$candidate = Join-Path $repo ('Saved/Phase11/OwnerRC-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $candidate -Force | Out-Null
$env:uebp_LogFolder = Join-Path $candidate 'UATLogs'
$env:uebp_EngineSavedFolder = Join-Path $candidate 'EngineSaved'
$env:RECORDSHOP_LLM_URL = 'disabled://offline'
$env:RECORDSHOP_PLAYTEST_CODE = ''
$env:EXAONE_API_KEY = $null
$argsForUat = @("-ScriptsForProject=$project",'-NoCompileUAT','BuildCookRun',"-project=$project",
    '-target=RecordShop','-platform=Win64','-clientconfig=Shipping','-build','-NoCompileEditor',
    '-cook','-stage','-pak','-iostore','-package','-archive','-prereqs','-SkipCookingEditorContent',
    '-unattended','-NoP4','-utf8output','-map=/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox',
    "-stagingdirectory=$candidate/Stage","-archivedirectory=$candidate/Archive")
& "$engine/Build/BatchFiles/RunUAT.bat" @argsForUat 2>&1 | Tee-Object "$candidate/uat-output.txt"
if ($LASTEXITCODE -ne 0) { throw "BuildCookRun failed ($LASTEXITCODE)" }
```

1. 새 `RecordShop-Win64-Shipping.target`의 `Configuration`과 `Platform`, Archive의 앱·Pak·IoStore, NanumGothic OFL 고지 및 기존 외부 에셋 고지의 포함 여부를 확인한다. Production 맵, D/E/F 및 LP 12종이 있고 리뷰 맵·검증 자료 폴더가 빠졌는지 Cook Registry와 스테이징 목록으로 대조한다.
2. 배포 후보의 루트 `RecordShop.exe`를 실행해 Title → New Game과 재실행을 확인한다. 실제 네트워크 호출 없는 Offline 상태에서 Tutorial부터 12 Cycle, Ending → Credits → Title을 검증한다. 외부 LLM 참가자 런처의 실제 서버 테스트는 이 오디오 확인 범위 밖이다. [기존 참가자 실행 절차](RecordShopTeamSetup.md)
3. 확인한 Archive 전체에 SHA-256을 남긴다. 원본 Shipping 아카이브와 검증 산출물은 별도 보존한다.

```powershell
$archive = Join-Path $candidate 'Archive/Windows'
$receiptPath = Join-Path (Split-Path -Parent $project) 'Binaries/Win64/RecordShop-Win64-Shipping.target'
$receipt = Get-Content -LiteralPath $receiptPath -Raw | ConvertFrom-Json
if ($receipt.Platform -ne 'Win64' -or $receipt.Configuration -ne 'Shipping') { throw 'Unexpected target receipt' }
Copy-Item -LiteralPath $receiptPath -Destination $candidate
Get-ChildItem -LiteralPath $archive -Recurse -File | Sort-Object FullName | ForEach-Object {
    [pscustomobject]@{ Path = $_.FullName.Substring($archive.Length + 1); SHA256 = (Get-FileHash -LiteralPath $_.FullName).Hash }
} | Export-Csv -LiteralPath "$candidate/archive-sha256.csv" -NoTypeInformation -Encoding UTF8
```

## Shipping 오디오 확인 절차

Phase 10B에서 화면 캡처 없이도 C2·B3·F1 탐색 복귀 구간에서 출력 링 버퍼 고갈과 실제 PCM 단절 3건이 재현됐다. 최단 19.95ms, 최장 39.91ms였다. 과거 측정은 PIE 조건이다. [Phase 10B 원장](Phase10BFinalReleaseBlockerReport.md)

최종 Archive가 만들어지면 아래 도구로 **Shipping 프로세스만** WASAPI 루프백을 기록한다. 원래 음원 출력 장치와 볼륨을 고정한 상태에서 캡처·다른 Unreal 실행 없이 1080p Offline 전체 캠페인을 진행한다. C2·B3·F1 감상과 퇴장 이후 BGM 인계, End-Credits 전환, 가능하면 RS010 82.44초 완곡을 각각 구분해 기록한다. 엔진이 Shipping 오디오 로그를 출력하지 않는 경우 경고 횟수는 `미관측`으로 남기고 PCM과 청취 관찰을 사용한다. [프로세스 루프백 API](https://learn.microsoft.com/en-us/samples/microsoft/windows-classic-samples/applicationloopbackaudio-sample/)

```powershell
& ./Saved/Phase11/Record-ShippingAudio.ps1 -Archive "$candidate/Archive/Windows"
```

현재 최종 Win64 Shipping EXE가 생성되지 않아 **Shipping 실제 오디오 재검증은 미수행**이다. 실제 재생 중 단절 건수와 최대 지속 시간, 단절 위치, 완곡 시간, 청취 결과를 남긴다. 감상과 오디오 전환 검증 구간에서 의도하지 않은 단절이 0건일 때 통과로 기록한다.

녹음 스크립트는 실행 파일 해시, 녹음 WAV, 시간 패킷과 PCM 단절 후보 CSV를 새 증거 폴더에 남긴다. 후보의 실제 단절 여부는 곡 내 휴지와 전환 시점을 대조해 판정한다. 분석기는 기존 실제 녹음의 39.91ms 단절을 다시 찾아냈다. [녹음 스크립트](../../Saved/Phase11/Record-ShippingAudio.ps1) · [분석기 사전 검증](../../Saved/Phase11/audio-scanner-preflight.csv)
