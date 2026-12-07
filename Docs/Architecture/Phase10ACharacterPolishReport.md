# RecordShop Phase 10A 캐릭터 폴리시 및 성능 검증

**Team PC Validation** PENDING  
**Owner Visual Approval** 모델 디자인 채택 · 10A 보정 화면 검수 대기  
**Owner Clean Build** PASS · Phase 11 확인  
**Shipping Packaging** Phase 11 격리 시도 권한 차단

## 기준 상태와 원본 증거

작업 시작 시 `feature/final-game-completion`의 로컬 HEAD는 `f53d4e4`였다. 원격 feature는 `b6759ef`, 원격 develop은 `5a2ed68`이었다. 기존 Phase 10의 캡처·검증 JSON·런타임 로그를 별도 경로에 원본 그대로 복사하고 SHA-256을 기록했다. [원본 보존 목록](../../Saved/Phase10A/PresentationEvidence/before-sha256.csv)

| 기존 동시 렌더링에서 관측한 항목 | 값 |
| --- | ---: |
| VRAM 예산 최대 초과 경고 | 544.539 MB |
| E1 Result 예산 초과 경고 | 69.594 MB |
| B2의 RS010 원본 길이 | 82.44초 |
| B2의 재생 완료까지 측정한 시간 | 107.58초 |
| 길이 대비 시간 오차 | +30.49% |
| 기존 Mock 전체 로그의 Audio Buffer Underrun 기록 | 31건 |

화면 경고는 사용량이 예산을 넘은 차이다. 이 캡처에는 실제 총 VRAM 사용량이 기록되지 않았다. 팀 발표에서 이 초과량을 총사용량이나 절감량으로 사용할 수 없다. 기존 Phase 8C의 중앙 프레임 시간 24.40ms → 21.71ms는 별도 사례다. [경고 캡처](../../Saved/Phase10A/PresentationEvidence/BeforeOriginal/offline-final-E1-line1.png) · [E1 Result](../../Saved/Phase10A/PresentationEvidence/BeforeOriginal/offline-final-E1-result.png) · [동시 Mock 로그](../../Saved/Phase10A/PresentationEvidence/BeforeOriginal/mock-final.log)

## 성능 원인과 검증 조건

이 PC는 RTX 3070 8,192 MiB, NVIDIA 드라이버 610.88이다. 실행 전 Unreal/ShaderCompileWorker는 0개였고, WDDM에서 데스크톱 및 다른 앱을 포함한 어댑터 사용량은 1,263 MiB였다. 통제 측정은 단일 UE 5.8.2 D3D12 Offscreen PIE, 실제 Production 매장과 고정 대화 카메라에서 E를 표시하고 동일 RS010을 완곡 재생한다. 5초 및 120프레임 워밍업 이후, 프레임 지표는 첫 30초, DXGI 로컬 세그먼트의 프로세스 사용량과 예산은 1Hz로 곡 종료까지 샘플링한다. 1% Low는 가장 느린 1% 프레임 시간의 평균을 FPS로 환산했다. [GPU 인벤토리](../../Saved/Phase10A/PresentationEvidence/gpu-inventory.txt)

### 리소스와 병목 조사

- D/E/F LOD0 스킨 정점은 각각 74,622 / 53,202 / 72,732개이며 모델마다 LOD0가 하나다. 원본 PBR 텍스처는 각 2,048×2,048이고 `NeverStream`은 꺼져 있다. 기동 직후 조회된 상주 mip 크기와 원본 해상도를 구분했다.
- Production 자산 레지스트리의 `/Game` 의존성에 Texture2D 109개, Skeletal Mesh 9개, Material 82개, Material Instance 28개가 잡혔다. 해당 의존성에 `TextureRenderTarget`은 없었다. 런타임에 생기는 턴테이블 화면과 렌더링 리소스는 이 목록의 범위 밖이다. [자산 의존성 원장](../../Saved/Phase10A/PresentationEvidence/phase10-asset-dependency-baseline.json)
- 이전 E/H/J 임시 방문과 6·7일 차의 비활성 일정은 Production 맵 의존성에 없다. 현재 편성 고객 클래스에는 하드 참조가 있으며 레지스트리만으로 각 고객의 GPU 상주량을 확정할 수 없다. 추가 7종의 ArtSource는 Production 큐에 등장하지 않는다. 벤치마크는 기존 맵 의존성을 로드하고 성능 측정 구간에서 E 한 명을 표시했다.
- 단일 실행에서 VRAM 초과는 나타나지 않았다. 개별 그림자 패스나 고객별 GPU 할당을 병목으로 특정할 근거는 확보하지 못했다. 텍스처 크기, LOD, 렌더 타깃, 조명·그림자 및 전역 그래픽 설정에는 성능 변경을 적용하지 않았다.
- 기존 사고는 에디터 렌더링이 겹친 검증 중 발생했다. VRAM 예산 초과와 오디오 언더런이 함께 기록됐다. 단일 에디터에서는 가끔 언더런이 나왔지만 예산 초과와 107.58초 완곡 지연은 재현되지 않았다. 당시 동시 실행의 프로세스별 VRAM은 기록되지 않았다. 해당 조건의 재현은 생략했다.

### 단일 실행 Before / After 실측

해상도와 보정 단계별로 에디터 프로세스를 다시 시작해 3회씩, 총 12회 측정했다. 표의 평균은 3회 실행값의 평균이고, 최대 VRAM은 전체 1Hz 표본의 최대다. 언더런은 해당 세 실행의 엔진 경고 합계다. [실행별 CSV](../../Saved/Phase10A/PresentationEvidence/performance-comparison.csv) · [평균과 표준편차](../../Saved/Phase10A/PresentationEvidence/performance-summary.csv) · [PPT 그래프](../../Saved/Phase10A/PresentationEvidence/performance-comparison.png)

| 지표 | 720p Before | 720p After | 1080p Before | 1080p After |
| --- | ---: | ---: | ---: | ---: |
| 최소 GPU 로컬 메모리 예산 (MiB) | 7,250 | 7,250 | 7,250 | 7,250 |
| 평균 프로세스 VRAM (MiB) | 4,001.4 | 4,003.8 | 4,173.9 | 4,171.1 |
| 최대 프로세스 VRAM (MiB) | 4,092.1 | 4,090.2 | 4,235.8 | 4,263.3 |
| 최대 VRAM 예산 초과 (MiB) | 0 | 0 | 0 | 0 |
| 평균 FPS | 26.94 | 27.30 | 27.00 | 27.50 |
| 1% Low FPS | 16.28 | 16.02 | 16.35 | 16.86 |
| Frame Time P50 (ms) | 36.79 | 36.31 | 36.73 | 36.11 |
| Frame Time P95 (ms) | 42.88 | 42.11 | 42.70 | 41.75 |
| Frame Time P99 (ms) | 47.40 | 47.17 | 47.75 | 45.66 |
| Audio Underrun 경고 | 2 | 1 | 0 | 1 |
| RS010 원본 (초) | 82.44 | 82.44 | 82.44 | 82.44 |
| 실제 완곡 평균 (초) | 82.612 | 82.613 | 82.609 | 82.663 |
| 평균 시간 오차율 | +0.209% | +0.210% | +0.205% | +0.271% |

720p와 1080p에서 평균 FPS는 각각 1.32%, 1.86% 높았고 P95 프레임 시간은 1.80%, 2.24% 짧았다. P95의 반복 표준편차는 720p 0.94/1.07ms, 1080p 0.61/0.48ms였다. 720p 1% Low는 1.58% 하락했고, 1080p 최대 VRAM은 27.6 MiB 높았다. 12회 완곡 범위는 82.556~82.745초로 최악 오차도 +0.370%였다. 이 차이는 캐릭터 보정 전후의 관측값이다. 성능 절감이나 언더런 제거의 효과로 판단할 근거는 없다. [지표별 관측 변화율](../../Saved/Phase10A/PresentationEvidence/observed-deltas.csv)

## 캐릭터 조명과 접지

Production 대화 카메라에서 D·E의 얼굴과 손이 밝게 뭉쳤다. 대화용 보조 Rect Light `Phase8D_ConversationBounce`(강도 68)를 잠시 끄고 얼굴 영역을 비교했다. 평균 밝기(Y 0–255)는 D 222.3 → 202.5, E 218.1 → 168.5였다. 미세한 포즈 차이가 있으므로 화면 밝기의 근사치다. 높은 피부 Base Color에 보조광이 더해지는 경로를 확인했다. `Shop_Exposure`의 노출 보정은 −0.70이고 기존 재질에 Emissive 연결은 없었다. [D 보조광 진단](../../Saved/Phase10A/PresentationEvidence/before1080-C04-fill-off.png) · [E 보조광 진단](../../Saved/Phase10A/PresentationEvidence/before1080-C05-fill-off.png)

D·E 피부의 원본 텍스처 표본은 밝은 황적색 Base Color, Metallic 1/255와 10/255, Roughness 144/255와 142/255였다. 첫 보정에서 Base Color 전체를 낮추자 옷감도 어두워지고 일부 얼굴 명부가 여전히 강했다. 최종 재질은 기존 Base Color의 밝은 황적색 범위를 부드럽게 분리해 선형 공간에서 D는 최대 0.30배, E는 최대 0.43배로 보정한다. 기존 텍스처에서 바로 계산하므로 텍스처와 Normal·Roughness·Metallic 연결을 그대로 사용한다. 화면 같은 부위의 평균 밝기(Y 0–255)는 D 이마 244.19 → 222.66, 손 244.20 → 223.10, E 볼 224.03 → 194.70, 손 230.90 → 213.42였다. D의 볼과 E의 손에는 강한 하이라이트가 일부 남아 있다.

F 헬멧은 기존 재질에서 하이라이트, 윤곽, 재질색을 구분할 수 있었다. 매장의 조명·노출과 A–C·플레이어 재질도 기존 파일을 사용한다. [캐릭터 Before / After 이미지](../../Saved/Phase10A/PresentationEvidence/README.md) · [표본 위치와 색값](../../Saved/Phase10A/PresentationEvidence/skin-highlight-samples.csv)

Geometry Script로 현재 포즈가 적용된 Skeletal Mesh의 월드 좌표 정점을 복사했다. 캐릭터 가까이의 바닥 높이 Z 0.7000cm에서 가장 낮은 신발 메시 정점을 비교했다. Walk에서는 약 108cm/s 이동 구간의 18프레임 중 3프레임마다 표본을 뽑았다. Idle의 밑창 최저점과 기존 발가락 조인트 위치가 달라 자식 BP의 Mesh 상대 Z를 D +1.0cm, E +4.8cm, F +5.0cm 올렸다. 기존 Skeleton, Montage, 이동 캡슐을 사용한다.

| 고객 | 720p Idle 전 → 후 | 1080p Idle 전 → 후 | 720p Walk 최저 전 → 후 | 1080p Walk 최저 전 → 후 |
| --- | ---: | ---: | ---: | ---: |
| D | −1.28 → −0.19 cm | −1.29 → −0.28 cm | −8.59 → −7.52 cm | −8.66 → −7.56 cm |
| E | −5.04 → −0.24 cm | −5.06 → −0.27 cm | −7.13 → −3.22 cm | −7.43 → −2.87 cm |
| F | −5.37 → −0.44 cm | −5.44 → −0.42 cm | −8.33 → −3.02 cm | −8.32 → −3.36 cm |

표는 각 조건의 첫 독립 실행이다. 음수는 바닥 아래다. Idle에서 세 고객의 밑창 최저점이 바닥 0.5cm 이내에 들어왔다. 보행 중 일부 프레임에서 여전히 관통하며, D의 반복 표본 최대 관통은 7.67cm였다. 정지 자세와 보행의 다른 구간에서 뜨는 발을 피하기 위해 동일 높이를 더 올리는 방식은 적용하지 않았다. 전체 보행 주기와 발별 지지 구간은 미검증이다. [접지 원자료](../../Saved/Phase10A/PresentationEvidence/foot-contact.csv)

## 팀 빌드 호환성

두 원격 브랜치의 `EngineAssociation`은 5.8이다. Develop에는 게임 C++ 모듈이 없고 feature에는 `RecordShop` Runtime 모듈, HTTP·Json 의존성, Editor/Game 타깃이 있다. Binaries와 Intermediate는 두 브랜치에서 Git 제외 대상이다. 기준 PC의 설치 엔진은 UE 5.8.2, Changelist `56702186`, Compatible Changelist `55116800`이다. 기존 로컬 Editor DLL의 프로젝트 매니페스트와 엔진 매니페스트 Build ID는 모두 `55116800`이다. 이 정보만으로 다른 PC의 오래된 DLL, 다른 엔진 설치 또는 컴파일러 누락 중 어느 항목이 실제 실패 원인인지 확정할 수 없다. [환경 조사 결과](../../Saved/Phase10A/PresentationEvidence/environment-check.json)

HEAD의 1,881개 추적 경로를 별도 폴더에 복원했고 LFS 960개를 SHA-256으로 대조했다. 기존 Binaries, Intermediate, PCH는 복사하지 않았다. 기준 빌드 시도 이후 최종 캐릭터 에셋 5개도 해시를 확인해 같은 복제본에 반영했다. 공식 `Build.bat`과 번들 .NET의 UBT 직접 호출은 새 Editor DLL을 생성하지 못했다. [에셋 해시](../../Saved/Phase10A/clean-final-asset-overlay.json) · [반영 후 UBT 출력](../../Saved/Phase10A/clean-final-build-direct-output.txt)

| 클린 검증 | 결과 |
| --- | --- |
| 프로젝트 파일 생성 | UBT가 `C:\Program Files\Epic Games\UE_5.8\Engine\Intermediate\ProjectFiles` 생성 중 `UnauthorizedAccessException`으로 종료했다. `-CurrentPlatform -NoPrograms -NoIntelliSense` 재시도도 같은 경로에서 실패했다. [로그](../../Saved/Phase10A/clean-project-files-retry-output.txt) |
| Development Editor | 표준 UBT 호출과 `-NoUBA`에서 사용자 `Trace.uba` 백업의 `MoveFile` 접근이 거부됐다. `-Session -NoUBA` 진단 재시도는 새 빌드 작업을 생성했지만 UE 5.8.2 로컬 실행기가 `UBA executor is not expected to be invoked from a recursive UBT call`로 종료했다. [표준 로그](../../Saved/Phase10A/clean-build-output.txt) · [재시도 로그](../../Saved/Phase10A/clean-build-retry-output.txt) |
| `.uproject` 실행 | DLL이 없는 복제본을 실행했고 엔진이 `RecordShop` 게임 모듈을 찾지 못한다는 대화 상자를 출력했다. 이 복제본의 메인 맵, Blueprint Compile, PIE는 빌드 완료 전까지 검증할 수 없다. [기동 로그](../../Saved/Phase10A/clean-startup.log) |

위 결과는 Phase 10A 당시 Codex의 Clean Checkout 시도다. Phase 11에서 Owner가 일반 Windows PowerShell의 새 복제본으로 **Project Files 12.38초, Development Editor 88.61초, 새 PCH 포함 9/9 액션**, DLL 및 Build ID 일치, Editor 기동을 통과했다. LFS 960개 경로 누락은 0건이다. Phase 10A 캐릭터·성능 검증은 당시 기존 Editor 바이너리로 실행했다. 다른 팀원 PC의 모듈 오류 판정은 PENDING이다. [Owner 결과 및 로그](Phase11FinalReleasePreparationReport.md) · [팀 실행 가이드](RecordShopTeamSetup.md)

## 수정 후 Production 플레이 검증

720p 첫 보정 단계와 1080p 최종 재질 단계에서 단일 Offline PIE를 각각 실행했다. 두 실행 모두 실제 Production 맵에서 Title과 새 게임을 거쳐 Tutorial과 11회 방문을 진행했다. 이동, 대화, LP 선택, 턴테이블과 결과 UI는 기존 검증 경로를 사용했다. D·E·F 자식 Blueprint 3개는 저장 과정에서 컴파일했고 실제 방문에서 모두 생성·퇴장했다. 최종 재질의 1080p 대화·감상·추천·퇴장 화면을 저장했다. [720p 검증 JSON](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay.json) · [최종 1080p 검증 JSON](../../Saved/Phase10A/PresentationEvidence/GameplayFinal1080/final-gameplay-1080.json) · [실제 플레이 Before / After](../../Saved/Phase10A/PresentationEvidence/README.md)

| 검증 | 결과 |
| --- | --- |
| 캠페인과 기록 | 5일, Tutorial 포함 12 Cycle, 추천 History 11건, 재방문 Memory 5건 |
| 라이브 점수 | 정규 11회 × LP 12종 132조합 확인. D·E·F의 36개 행 포함. D1 RS008·E1 RS006·F1 RS010 모두 BEST 3점 |
| 실제 BEST 몽타주 | D `AM_HappyHandGesture`, E `AM_Thankful`, F `AM_Clapping` |
| 턴테이블·오디오 | 12 Cycle 모두 Lid → Base → RPM Knob → Tonearm → Play Switch 및 Audio Handoff 확인 |
| 엔딩과 재시작 | F 퇴장과 Day 5 종료 후 `FinalStoryEvent` 1건. 부모님 연락 → Ending → Credits → Title. New Game에서 초기화 확인 후 새 Tutorial로 Day 1 재진입 |
| 범위 보존 | 현재 변경 대상 밖인 재방문 60경로, D/E/F의 GOOD·POOR 처리, Mock 및 백엔드는 Phase 10 결과를 참조. Unreal 검증 스크립트 단위 테스트 21건 통과 |

전체 플레이에서 VRAM 예산 초과 표시를 확인하지 못했다. Audio Mixer의 언더런 경고는 720p **10건**, 최종 1080p **8건**이었다. 두 캠페인은 해상도와 재질 단계가 다르고, 레벨·UI 전환 및 캡처가 포함된다. 일부 경고는 PSO 생성 지연이 기록된 부근에서 나타났다. Windows Mixer는 48kHz의 1,024프레임 버퍼 1개로 구동됐다. 현재 로그만으로 빌드·게임·드라이버 중 스케줄링의 기여도를 분리할 수 없어 PSO나 오디오 설정 변경은 적용하지 않았다. [720p 원본 로그](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay.log) · [최종 1080p 원본 로그](../../Saved/Phase10A/PresentationEvidence/GameplayFinal1080/final-gameplay-1080.log) · [기존 60경로 원장](../../Saved/Phase10A/PresentationEvidence/BeforeOriginal/matrix.json)

| 고객 | 720p 실제 플레이 화면 |
| --- | --- |
| D | [대화](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-D1-line1.png) · [감상](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-D1-customer-listening.png) · [결과](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-D1-result.png) · [퇴장 인사](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-D1-farewell.png) |
| E | [대화](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-E1-line1.png) · [감상](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-E1-customer-listening.png) · [결과](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-E1-result.png) · [퇴장 인사](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-E1-farewell.png) |
| F | [대화](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-F1-line1.png) · [감상](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-F1-customer-listening.png) · [결과](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-F1-result.png) · [퇴장 인사](../../Saved/Phase10A/PresentationEvidence/GameplayAfter/after-gameplay-F1-farewell.png) |

## Production 변경 파일

- `Content/RecordShop/Characters/Customers/Customer04/Blueprints/BP_Customer04.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Materials/M_C04_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Blueprints/BP_Customer05.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Materials/M_C05_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Blueprints/BP_Customer06.uasset`
- `Docs/Architecture/Phase10ACharacterPolishReport.md`
- `Docs/Architecture/RecordShopTeamSetup.md`
- `Scripts/Unreal/Test-RecordShopEnvironment.ps1`

고객 에셋 5개의 전후 해시를 기록했다. 검증 복제본, 에디터 산출물과 발표용 원자료는 `Saved/Phase10A`에 있다. [에셋 해시 대조](../../Saved/Phase10A/PresentationEvidence/production-asset-changes.json)

## 남은 문제와 미검증 범위

- D의 일부 보행 프레임에 밑창 관통이 남아 있다. D 볼과 E 손에는 강한 하이라이트가 일부 남아 있다.
- 단일 렌더링의 완곡 시간은 정상 범위였지만 간헐적 오디오 언더런이 남았다. 기존 동시 렌더링 사고의 프로세스별 메모리 추적 자료와 재현 측정은 없다.
- Phase 11에서 Owner Clean Build는 PASS다. 별도 Team PC Validation과 최종 보정 화면 검수는 대기 중이다.

Git 스테이징·커밋·푸시, 실제 EXAONE 요청과 Shipping Packaging은 수행하지 않았다.
