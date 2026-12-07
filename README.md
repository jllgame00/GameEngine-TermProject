<div align="center">

# RecordShop

**음악으로 손님의 하루를 읽고, 한 장의 LP로 마음을 전하는 이야기.**

2026 Game Engine Fundamentals · Team Project

Unreal Engine 5.8.2 · Blueprint · C++ · Python · Windows

<img src="Docs/Architecture/FinalArtPolish/After/Morning-center-diagonal.jpg" alt="RecordShop 매장 내부" width="900">

</div>

## 프로젝트 소개

RecordShop은 작은 레코드 숍의 점주가 되어 손님과 대화하고, 그들의 취향과 상황에 어울리는 음반을 추천하는 3D 내러티브 시뮬레이션 게임입니다. 손님에게 어울리는 음악을 직접 고르고 턴테이블을 조작하며, 음악을 매개로 관계와 이야기를 이어갑니다.

- **5일의 영업 기간, 6명의 손님, 11회의 정규 방문과 튜토리얼**
- **12종의 LP**와 장르·분위기·주제 기반 추천 시스템
- 물리적인 턴테이블 조작, 고객별 반응 애니메이션, 감상 카메라
- 재방문 기억과 추천 이력, 프롤로그부터 엔딩·크레딧까지의 캠페인
- 선택적으로 연결하는 LLM 기반 NPC 반응과 네트워크 장애 시 기본 대사 폴백

## 플레이 화면

| 매장 외관 | 고객과의 대화 |
| :---: | :---: |
| <img src="Docs/Architecture/FinalArtPolish/After/Sunset-street-frontage.jpg" width="430" alt="매장 외관"> | <img src="Docs/Architecture/FinalArtPolish/After/dialogue.jpg" width="430" alt="고객 대화"> |
| **LP 추천** | **청음 공간** |
| <img src="Docs/Architecture/FinalArtPolish/After/recommendation.jpg" width="430" alt="LP 추천 화면"> | <img src="Docs/Architecture/FinalArtPolish/After/Morning-counter-turntable.jpg" width="430" alt="청음대"> |

*개발 과정에서 기록한 실제 Unreal Engine 화면입니다. 최종 Shipping의 모든 화면을 재촬영한 것은 아닙니다.*

## 핵심 게임플레이

```mermaid
flowchart LR
    A["매장 탐색 · 고객 입장"] --> B["고객과 대화"]
    B --> C["LP 탐색 · 선택"]
    C --> D["턴테이블 조작"]
    D --> E["음악 감상"]
    E --> F["추천 결과 · 고객 반응"]
    F --> G["추천 이력 · 퇴장"]
    G --> H{"영업 종료?"}
    H -->|아니오| A
    H -->|예| I["다음 날 또는 엔딩"]
```

### 음반 추천

고객의 Mood, Genre, Theme과 음반 메타데이터를 비교해 추천 등급(BEST / GOOD / POOR)을 결정합니다. 추천 결과는 대사와 고객 애니메이션, 이후 방문에서의 기억에 반영됩니다.

### 턴테이블과 연출

덮개, 음반 배치, RPM, 톤암, 재생의 다섯 조작을 통해 실제 레코드를 다루는 경험을 구현했습니다. 탐색·대화·조작·감상 상태별로 카메라가 전환되며, 감상 후 음악은 매장 BGM으로 이어집니다.

### 캠페인

| 영업일 | 정규 방문 |
| --- | --- |
| Day 1 | A → B |
| Day 2 | C → D |
| Day 3 | A → B |
| Day 4 | C → E |
| Day 5 | A → B → F |

반복 방문하는 A~C와 새로운 손님 D~F의 이야기가 이어집니다. 엔딩 이후 타이틀로 돌아가 새 게임을 시작할 수 있습니다.

## LP 컬렉션

| 음반 | 장르 | 분위기 | 주제 |
| --- | --- | --- | --- |
| 비 갠 오후 | Jazz | Quiet | Traditional |
| 새벽의 찻집 | Jazz | Quiet | Sociable |
| 네온 질주 | Electronic | Restless | Adventurous |
| 빛의 잔결 | Electronic | Quiet | Adventurous |
| 마주 놓은 의자 | Folk | Quiet | Sociable |
| 남겨 둔 쉼표 | Classical | Quiet | Reflective |
| 토요일의 발걸음 | Jazz | Restless | Traditional |
| 자정의 푸른 방 | Jazz | Quiet | Reflective |
| 오래된 미래 | Electronic | Restless | Reflective |
| 바람이 부는 쪽으로 | Folk | Quiet | Adventurous |
| 보내지 못한 편지 | Folk | Quiet | Reflective |
| 작은 축제 | Classical | Quiet | Sociable |

## 기술 구성

| 영역 | 구현 |
| --- | --- |
| 게임 상태·콘텐츠 | Unreal Blueprint, Data Table, Data Asset |
| 네이티브 모듈 | C++ · HTTP · JSON |
| 인터페이스 | UMG, 상태별 카메라, 한국어 UI |
| 캐릭터 | Skeletal Mesh, Animation Blueprint, Blend Space, Montage, IK Retargeting |
| 환경 | Static Mesh, Material, 시간대별 조명 |
| NPC 반응 서버 | Python 3.10+, 표준 라이브러리, SQLite, EXAONE API 연동 |
| 외부 플레이테스트 | HTTPS, Nginx, 참가 코드, 호출량 제한 |
| 협업·검증 | Git, Git LFS, PowerShell, Unreal Python, Windows Shipping |

### LLM NPC 반응

```mermaid
flowchart LR
    A["Unreal · LP 선택"] --> B["추천 등급 계산"]
    B --> C["C++ HTTP 비동기 요청"]
    C --> D["Python 반응 서버"]
    D --> E["EXAONE 또는 Local Mock"]
    E --> F["응답 검증 · 허용 행동"]
    F --> G["Result"]
    B --> H["기본 대사 · 등급 애니메이션"]
    H --> G
```

게임의 추천 등급, 방문 순서와 주요 서사는 게임 데이터가 결정합니다. LLM은 이를 바탕으로 고객의 반응 문장과 허용된 행동을 생성합니다. 응답이 늦거나 실패해도 기본 반응으로 게임을 계속 진행할 수 있습니다. API 키는 서버에서만 관리하고, 참가 코드·세션별 호출 예산·중복 요청 방지 정책을 적용합니다.

최종 배포 후보는 Offline 실행을 확인했습니다. 최종 Shipping의 외부 Live 연결은 별도 운영 검증이 필요합니다.

## 설치 및 실행

### 플레이어

팀에서 제공하는 Windows Shipping ZIP을 모두 압축 해제하고 루트의 `RecordShop.exe`를 실행합니다. Unreal Editor나 Visual Studio는 필요하지 않습니다. 실행에 필요한 파일을 함께 유지해 주세요.

2026-12-07 기준 플레이테스트 후보 ZIP은 515.4MB입니다. ZIP은 Git 저장소에 커밋하지 않으며 별도 배포 경로로 제공합니다. 현재 README에는 공개 다운로드 주소가 확정되어 있지 않습니다.

### 개발자

- Unreal Engine **5.8.2** (Epic Games Launcher)
- Visual Studio 2022, Game development with C++, MSVC v143 x64/x86, Windows SDK 10.0.22621.0
- Git 및 Git LFS
- Python 3.10 이상 (LLM 서버·검증 도구 사용 시)

```powershell
git clone https://github.com/jllgame00/GameEngine-TermProject.git
cd GameEngine-TermProject
git lfs install --local
git lfs pull
git lfs fsck HEAD

$engineRoot = 'C:/Program Files/Epic Games/UE_5.8'
$project = (Resolve-Path RecordShop.uproject).Path
& ./Scripts/Unreal/Test-RecordShopEnvironment.ps1 -EngineRoot $engineRoot
& "$engineRoot/Engine/Build/BatchFiles/Build.bat" -ProjectFiles "-Project=$project" -Game -CurrentPlatform
if ($LASTEXITCODE -ne 0) { throw 'Project generation failed' }
& "$engineRoot/Engine/Build/BatchFiles/Build.bat" RecordShopEditor Win64 Development "-Project=$project" -WaitMutex
if ($LASTEXITCODE -ne 0) { throw 'Editor build failed' }
& "$engineRoot/Engine/Binaries/Win64/UnrealEditor.exe" "$project" /Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox
```

엔진 설치 경로가 다르면 `$engineRoot`를 수정합니다. 상세 환경 및 모듈 오류 대응은 [팀 개발 환경 가이드](Docs/Architecture/RecordShopTeamSetup.md), 패키징은 [릴리스 보고서](Docs/Architecture/Phase11FinalReleasePreparationReport.md), LLM 설정은 [백엔드 가이드](Scripts/LLM/README.md)를 참고합니다.

## 검증 현황

2026-12-07 기준, 검증한 범위와 남은 항목을 구분합니다.

| 항목 | 결과 |
| --- | --- |
| Offline / Mock Editor 전체 캠페인 | 각각 12 Cycle 통과 |
| 추천 조합 | 132개 검증 |
| 재방문 경로 | 60개 검증 |
| 고객 반응 Montage | 30개 검증 |
| Unreal 소스 / LLM 백엔드 테스트 | 21개 / 33개 통과 |
| Owner Clean Development Editor | 88.61초, 9/9 빌드 작업 완료 |
| Win64 Shipping 빌드 | 73.63초, 13/13 작업 완료 |
| 최종 Shipping Cook / Stage / Archive | UAT ExitCode 0 (Cook 경고 217건) |
| Shipping Archive 및 ZIP 무결성 | 35개 원본 파일 / 33개 ZIP 항목 해시 일치 |
| Shipping 실제 오디오 | RS001 약 12초의 연속 재생 구간에서 단절 0건 관측 |
| Shipping 전체 12 Cycle·전체 오디오·타 PC·외부 Live | 미검증 |

고객 D의 보행 중 최대 바닥 관통 깊이를 108cm/s에서 7.54→2.01cm, 180cm/s에서 7.47→2.10cm로 줄였습니다. 기존 PIE의 최대 39.91ms 오디오 단절과 동일한 상황은 Shipping에서 아직 재검증하지 않았습니다. Landmass 의존성 때문에 EditorContent 제외 옵션을 제거하여 패키징했으며, 일부 엔진 에디터 관련 경로의 개별 필요성은 확인하지 못했습니다.

## 저장소 구조

```text
RecordShop.uproject
Content/RecordShop/    게임 Blueprint, 맵, UI, 캐릭터, 음원, 데이터
Source/RecordShop/     C++ Runtime 모듈 및 NPC 반응 연동
Scripts/LLM/           백엔드, 카탈로그, 테스트, 플레이테스트 도구
Scripts/Unreal/        에셋 제작·통합·자동 검증 도구
ArtSource/             모델, 텍스처, 디자인 원본
Docs/                  개발 설계 및 단계별 검증 문서
Config/                프로젝트 설정
Build/                 추적되는 빌드 관련 설정·자료
```

`Saved/`, `Binaries/`, `Intermediate/` 및 로컬 배포 아카이브는 소스 관리 대상에서 제외합니다.

## 개발팀

2026 Game Engine Fundamentals 6인 팀 프로젝트.

| 팀원 | 주요 담당 영역 |
| --- | --- |
| 정우빈 | 팀 리드, 게임 흐름·시스템 통합, 카메라, 최종 콘텐츠·UI/환경, LLM, QA·배포 |
| 전찬 | 상호작용·턴테이블·추천 시스템 초기 구현 |
| 주정은 | 캐릭터 모델·리깅·애니메이션 제작 및 추가 고객 원본 |
| 김민서 | 초기 매장 환경·외관·조명 |
| 조현우 | 초기 UI 설계·위젯 작업 |
| 박준혁 | 초기 스토리 및 콘텐츠 기획 |

담당 영역은 초기 역할과 최종 통합 작업을 요약한 것으로, 개별 기여의 전체 범위나 비율은 아닙니다.

## 문서 및 크레딧

- [프로젝트 문서](Docs/README.md)
- [최종 고객 및 서사 통합](Docs/Architecture/Phase10FinalCustomerIntegrationReport.md)
- [환경·UI 아트 폴리싱](Docs/Architecture/Phase8DFinalArtPolishReport.md)
- [최종 릴리스 및 Shipping 검증](Docs/Architecture/Phase11FinalReleasePreparationReport.md)
- [팀 개발 환경](Docs/Architecture/RecordShopTeamSetup.md)
- [외부 에셋 크레딧](Content/RecordShop/Licenses/ThirdParty_Credits.txt)
- [NanumGothic OFL 1.1](Content/RecordShop/Licenses/NanumGothic_OFL_Full.txt)

음원은 Suno를 활용해 제작했으며 게임 내 아티스트명은 가상입니다. Unreal Engine, Mixamo, Fab 에셋 및 서체는 각각의 원 저작권과 이용 조건을 따릅니다. 저장소 공개가 모든 외부 에셋의 재배포 권한을 의미하지는 않습니다.

---

<div align="center">

**RecordShop** · 당신의 하루에 어울리는 한 장의 음반.

</div>
