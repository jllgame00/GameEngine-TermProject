# RecordShop Phase 11·11B 최종 릴리스 및 Shipping 검증

- **Owner Clean Build** PASS
- **Windows Cook** PASS
- **Windows Shipping 패키징 및 무결성** PASS · OwnerRC-Retry
- **Shipping 오디오** RS001 부분 재생 확인 · 감상 중 단절 0건 관측
- **Shipping 전체 12 Cycle** 미검증
- **Team PC Validation** PENDING

## Owner Clean Build

Owner의 일반 Windows PowerShell 복제본에서 Project Files 생성 **12.38초**, Development Editor 빌드 **88.61초**를 확인했다. UBA가 **9/9** 액션을 완료했으며 새 SharedPCH 컴파일, `UnrealEditor-RecordShop.dll` 링크 및 타깃 메타데이터 생성이 기록돼 있다. Engine과 Project의 `UnrealEditor.modules`는 Build ID **55116800**으로 일치한다. UE 5.8.2, CL `56702186`, MSVC `14.44.35226`, Windows SDK `10.0.22621.0`을 사용했다. Editor 로그에서 Production 메인 맵, 새 게임 진입과 PIE 흐름을 확인했다. Owner와 현재 작업 트리에서 모두 LFS 960개 경로 중 누락 또는 미복원 포인터가 **0개**였다. [Project Files 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/GenerateProjectFiles.log) · [Editor 빌드 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/DevelopmentEditor.log) · [Project Build ID](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/Binaries/Win64/UnrealEditor.modules) · [Editor 실행 로그](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/Saved/Logs/RecordShop.log) · [작업 트리 LFS 진단](../../Saved/Phase11/working-tree-environment.json)

## 변경 파일 감사

- 원격 feature는 `b6759eff255e82b01f714afac3e995f038779869`, 로컬 HEAD는 `af6be0aa852c5ab7a824ba3e104df76700e09153`이다. 원격 `develop`과 `feature/additional-customers`는 `5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27`이다.
- Phase 10의 `f53d4e4`는 **225경로**로 추가 206, 수정 19다. 게임 에셋 158, LFS 규칙 1, 런타임·서비스 3, 디자이너 원본 자료 46, 리뷰 씬 3, 검증·제작 도구 13, 보고서 1을 확인했다. `af6be0a`의 변경 11개를 포함한 두 커밋의 감사 범위는 **230개 고유 경로**다. [전체 파일 감사 CSV](../../Saved/Phase11/phase10-to-release-files.csv)
- 감사 시점에 런타임 `Content`와 `Source` **162경로**의 Owner 복제본 SHA-256이 작업 트리와 일치했다. C04·C05·C06 BP 3개, D·E 재질 2개, D BlendSpace 1개의 후속 보정은 `af6be0a`에 반영돼 있다. 이번 Phase 11B의 추적 변경은 아래 보고서 한 파일이다. [감사 요약](../../Saved/Phase11/audit-summary.json)
- `Saved/`, `Binaries/`, `Intermediate/`, DDC, IDE 파일에는 기존 Git 제외 규칙을 적용한다. 캡처, 오디오 파형, 검증 복제본, 런처 대역, UBT 로그, Git bundle은 로컬 증거로 보존한다. 기존의 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 접근 경고는 추적 파일 감사에 영향을 주지 않았으며 폴더는 건드리지 않았다.
- Phase 11에서 LFS 페이로드 960개를 SHA-256으로 대조했다. 954개는 당시 `f53d4e4`의 포인터와, 보정한 6개는 Phase 10A·10B 원장과 일치했다. 예상 밖 변경은 0개다. 같은 단계에서 Unreal 소스 테스트 21개와 LLM 백엔드의 Mock·루프백 테스트 33개를 통과했다. [LFS 해시 검증](../../Saved/Phase11/lfs-content-audit.json) · [Unreal 테스트](../../Saved/Phase11/unreal-source-tests.txt) · [백엔드 테스트](../../Saved/Phase11/backend-tests.txt)

### 디자이너 기여 보존

디자이너 `laneve471`의 세 커밋과 전달 경로 194개를 확인했다. 194개 모두 Phase 10 커밋 안의 Git blob이 원본과 일치한다. 표면·접지 후속 수정 6개는 `af6be0a`에서 추적된다. 원본 7종의 미리깅 ZIP과 미리보기, 리뷰 맵 3패키지는 저장소에 보존한다. Production 메인 맵 의존성 조사에서는 리뷰 씬 참조가 없었다. [디자이너 원본 이력 bundle](../../Saved/Phase11/designer-c04-c06.bundle) · [Phase 10 원본 파일 조사](Phase10FinalCustomerIntegrationReport.md)

| 원본 커밋 | 내용 |
| --- | --- |
| `91963eb7b8db7f7aaf96670f419334805055056b` | C04–C06 고객과 고유 애니메이션 |
| `4bff70f8f8c9e2ce51c6a87fbbf0c86f99bb4522` | 추가 고객 애니메이션 리뷰 씬 |
| `5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27` | 제작 원본과 미리보기 정리 |

원본 커밋은 `origin/develop`과 `origin/feature/additional-customers`에 있으며 현재 feature HEAD의 조상에는 포함되지 않는다. 로컬 bundle은 공통 커밋 `e85369c2bcecd154f75fae638d9f289894b56252` 이후 세 커밋을 담았고 `git bundle verify`가 통과했다. LFS 원본의 바이트는 기존 Git LFS 저장소와 복원된 작업 트리에 있다. `HEAD..5a2ed68`에는 위 세 커밋이 있다. [Git bundle 공식 문서](https://git-scm.com/docs/git-bundle) · [Git merge 공식 문서](https://git-scm.com/docs/git-merge)

### 승인 대상과 메시지

원격 feature 이후의 기존 로컬 커밋은 `f53d4e4` 및 `af6be0a`다. 전 단계의 11개 경로는 모두 `af6be0a`에 있다. [기존 11개 경로 CSV](../../Saved/Phase11/final-commit-files.csv)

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

이번 추가 커밋 대상은 `Docs/Architecture/Phase11FinalReleasePreparationReport.md` 한 파일이다. 제안 메시지는 `docs(recordshop): 최종 Shipping 검증 및 배포 결과 기록`이다. `Saved/Phase11B/`의 ZIP, 로그, 해시 원장, 검증 도구와 복제본은 로컬 산출물이다.

Owner 승인 뒤 이 보고서를 먼저 커밋한다. 이어 `git merge --no-ff -s ours 5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27 -m "merge: 디자이너 C04~C06 원본 기여 이력 연결"`로 검증한 원본 이력을 연결한다. `git diff --exit-code HEAD^1 HEAD`로 파일 트리 일치를 확인하고, 위 세 원본 SHA 각각에 대해 `git merge-base --is-ancestor <SHA> HEAD`의 종료 코드 0을 확인한다. 이 연결은 검증된 에셋과 기존 feature 트리를 유지하면서 원본 작성자와 세 커밋을 포함한다.

## 최종 Windows Shipping 검증

최종 후보는 **`OwnerRC-Retry-20261207-211836-417`**이다. Owner의 일반 Windows PowerShell 첫 실행은 새 Shipping EXE·receipt를 만들었고, `-SkipCookingEditorContent`를 적용한 Cook에서 Landmass 참조의 대상 패키지가 제외돼 ExitCode 25를 반환했다. 재시도는 같은 Win64 Shipping 바이너리로 해당 옵션을 제거해 Cook·Stage·Pak·IoStore·Archive까지 완료했으며 **UAT ExitCode 0**이다. Cook 요약은 오류 0건, 경고 217건이다. 로그에는 엔진 버전 메타데이터가 비어 있는 에셋의 `LogLinker` 경고가 기록됐다. 앞선 Codex 관리 실행은 UBT 추적 파일 백업의 접근 거부로 중단됐다. [Owner 첫 실행](../../Saved/Phase11/OwnerRC-20261207-210650-223/uat-output.txt) · [Owner 재시도](../../Saved/Phase11/OwnerRC-Retry-20261207-211836-417/uat-output.txt) · [관리 실행 로그](../../Saved/Phase11/RC-20261207-195012-629/uat-output.txt)

- **Receipt와 실행 파일.** Owner 빌드 receipt는 `RecordShop / Win64 / Shipping / x64`, UE 5.8.2 CL `56702186`, Build ID `55116800`이다. 부트스트랩과 네이티브 EXE의 PE 헤더가 x64이며, 네이티브 EXE는 Owner 빌드본 및 두 녹음 세션 해시와 일치한다. [Shipping receipt](../../Saved/OwnerCleanBuild/RecordShop-20261207-193404-108/Binaries/Win64/RecordShop-Win64-Shipping.target)
- **Archive 무결성.** **35개 파일, 882,180,635바이트**다. SHA-256 전수 재계산 결과 Owner 원장과 Stage에서 불일치 **0개**였다. UnrealPak 검사와 목록 열람은 성공했다. Pak 4,537개 파일, IoStore `global` 1개와 `RecordShop-Windows` 2,847개 청크를 열람했다. 메인 맵, 고객 A~F BP, D BlendSpace 및 LP 12종의 필수 경로 20개가 모두 확인됐다. [SHA-256 전체 원장](../../Saved/Phase11B/archive-sha256.csv) · [Archive 감사](../../Saved/Phase11B/archive-audit.json) · [IoStore 인덱스](../../Saved/Phase11B/iostore-list.csv)
- **콘텐츠 범위.** 프로젝트 `Dev`·`Developers` 리뷰 패키지는 0개다. 엔진 `Editor*`·Slate 에디터 경로 등 후보 경로 62개와 Landmass 경로 12개는 들어 있다. 이는 경로 분류이며 개별 에셋의 런타임 필요성을 판정한 수치는 아니다. 엔진의 패키지 삭제 규칙이나 콘텐츠는 이 단계에서 변경하지 않았다. 원본 Archive의 PDB는 220,172,288바이트다. [엔진 에디터·Landmass 경로 목록](../../Saved/Phase11B/archive-audit.json)
- **라이선스 고지.** 풀버전 NanumGothic OFL 1.1, 별도 NanumGothic 고지, 외부 에셋 크레딧, 엔진 `NOTICES.txt`를 확인했다. 네 파일은 외부 플레이테스트 ZIP에도 포함된다. 이번 확인 범위는 배포 파일의 고지와 내용이다. [Archive 감사](../../Saved/Phase11B/archive-audit.json)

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
    '-cook','-stage','-pak','-iostore','-package','-archive','-prereqs',
    '-unattended','-NoP4','-utf8output','-map=/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox',
    "-stagingdirectory=$candidate/Stage","-archivedirectory=$candidate/Archive")
& "$engine/Build/BatchFiles/RunUAT.bat" @argsForUat 2>&1 | Tee-Object "$candidate/uat-output.txt"
if ($LASTEXITCODE -ne 0) { throw "BuildCookRun failed ($LASTEXITCODE)" }
```

1. 새 `RecordShop-Win64-Shipping.target`의 `Configuration`과 `Platform`, Archive의 앱·Pak·IoStore, NanumGothic OFL 고지 및 기존 외부 에셋 고지의 포함 여부를 확인한다. Production 맵, D/E/F 및 LP 12종이 있고 리뷰 맵·검증 자료 폴더가 빠졌는지 Cook Registry와 스테이징 목록으로 대조한다.
2. 배포 후보의 루트 `RecordShop.exe`로 시작한다. 자동 캠페인 검증이 가능한 환경에서는 Offline 상태에서 Title → New Game, Tutorial부터 12 Cycle, Ending → Credits → Title을 기록한다. [기존 참가자 실행 절차](RecordShopTeamSetup.md)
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

## Shipping 오디오 실측

Owner는 최종 Shipping에서 게임 기동과 음악 청취를 확인했다. 두 1080p WASAPI 녹음의 세션 SHA-256은 최종 배포본 네이티브 EXE와 일치했다. WAV는 44.1kHz 스테레오 16-bit PCM이다. [첫 녹음](../../Saved/Phase11/ShippingAudio-20261207-212144-893/RecordShop.wav) · [둘째 녹음](../../Saved/Phase11/ShippingAudio-20261207-212357-773/RecordShop.wav) · [PCM·원곡·패킷 비교](../../Saved/Phase11B/shipping-audio-audit.json)

| 세션 | 실제 출력 확인 | 단절 판정 |
| --- | --- | --- |
| `212144-893`, 63.39초 | RS001이 44.80–48.04초 및 48.97–57.55초에 재생됐다. 전체 활성 PCM은 11.95초였다. | 연속 재생 중 검출된 단절 0건, 최대 지속 시간 해당 없음. 두 재생 구간 사이 약 0.93초 무음 뒤 원곡의 앞부분부터 다시 시작했다. 재생 재시작 경계로 분리했으며 게임 조작 시점과 의도는 녹음에서 확인할 수 없다. |
| `212357-773`, 111.76초 | 최대 진폭 1/32,768로 유효 음악 신호가 없었다. | 단절 건수 및 최대 지속 시간 산정 불가. |

RS001 식별은 원곡 12곡과 두 재생 구간의 1초 창 5개를 비교했으며, 일치 구간 상관계수는 0.98430–0.99946이었다. 재생 중 10–500ms 무음 후보는 0건이고 캡처 패킷의 불연속 플래그도 0건이었다. 첫 녹음의 시작부 3.34초에 재생 구간 밖 QPC 간격 이상값 100ms가 있었다. 두 RS001 활성 구간의 패킷 간격은 정상 10ms였다. 엔진 언더런 로그는 **미관측**이다. [단절 후보 CSV](../../Saved/Phase11B/ShippingAudio-20261207-212144-893-candidates.csv) · [PCM 분석기](../../Saved/Phase11B/audit-audio.py) · [녹음 스크립트](../../Saved/Phase11/Record-ShippingAudio.ps1) · [프로세스 루프백 API](https://learn.microsoft.com/en-us/samples/microsoft/windows-classic-samples/applicationloopbackaudio-sample/)

Phase 10B PIE는 C2·B3·F1 탐색 복귀에서 단절 **3건**, 최대 **39.91ms**를 기록했다. 이번 Shipping 녹음에서 확인된 것은 RS001의 두 부분 재생이다. 동일한 C2·B3·F1 복귀나 BGM 인계, RS010 82.44초 완곡, Ending·Credits 전환은 미검증으로 남긴다. 두 측정 사이의 개선율은 산정하지 않았다. [Phase 10B 실측](Phase10BFinalReleaseBlockerReport.md)

## Shipping 전체 12 Cycle 및 배포 ZIP

ZIP을 새 폴더에 풀고 Offline 환경에서 부트스트랩을 실행했다. `-d3d11 -NoSplash` 실행에서 Win64 Shipping 자식 프로세스와 OS의 `RecordShop` 창 제목을 확인했다. 자동화 도구가 해당 창을 입력 대상으로 반환하지 않아 자동 플레이를 시작할 수 없었다. 기존 12 Cycle 도구도 Unreal Editor Python에 의존한다. **Shipping 전체 12 Cycle, Ending·Credits·재시작 및 새 PC 실행은 미검증**이다. Owner의 부분 플레이와 Phase 10B의 PIE 결과를 각자의 검증 범위로 기록한다. [ZIP 부트스트랩 확인](../../Saved/Phase11B/zip-smoke-result.json) · [기존 12 Cycle 도구](../../Scripts/Unreal/validate_day_week.py) · [Epic Editor Python 실행 범위](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python)

외부 플레이테스터용 ZIP은 **33개 파일, 515,363,927바이트**다. 압축을 풀면 **661,481,882바이트**이며 ZIP 전체의 각 항목을 해제해 대조한 결과 불일치가 0개다. Owner Archive에서 PDB 한 개와 스테이징 목록 세 개를 뺀 런타임 31개 파일에 기존 `Play-RecordShop.ps1`과 한국어 실행 안내를 넣었다. 참가자 코드와 운영 접속 설정은 별도 전달 항목이다. 외부 서버 연결은 이번 단계에서 시험하지 않았다. [플레이테스트 ZIP](../../Saved/Phase11B/RecordShop-Win64-Shipping-Playtest-20261207.zip) · [ZIP SHA-256](../../Saved/Phase11B/RecordShop-Win64-Shipping-Playtest-20261207.zip.sha256) · [실행 안내](../../Saved/Phase11B/README-Playtest.md) · [ZIP 무결성 원장](../../Saved/Phase11B/tester-zip-audit.json)
