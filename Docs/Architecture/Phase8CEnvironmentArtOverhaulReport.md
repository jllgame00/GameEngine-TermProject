# RecordShop Phase 8C 매장 아트 개편

**Owner Visual Approval · PENDING**

## 기준과 보존

작업 시작 시 로컬과 원격 `feature/final-game-completion`의 HEAD는 `ed62149c8541fef542923fbc284f86566fac1723`이었다. `6e15058`과 `e143e77`을 포함하는 정리된 이력을 확인했다. 기각 모델 커밋 `05d8911`은 조상에 없다. 검증용 프로젝트에 미커밋 상태의 Phase 8B 위젯까지 복사했으며, Production 적용 전후에 승인 범위 밖의 원본 949개를 SHA-256으로 대조했다. 고객 A~J와 기존 Customer01~03, LP 12종과 음원, 스토리 및 7일 일정, LLM 구현과 Phase 7 턴테이블 카메라를 보존했다. Git 인덱스에는 변경을 추가하지 않았다.

## 실제 환경 감사

| 위치 | 개편 전 Production에서 확인한 상태 |
| --- | --- |
| 외관과 출입문 | 별도 Always Loaded 외관 레벨에 간판, 쇼윈도, 고정된 유리 양문과 인도가 있었다. |
| 벽면 | 디테일이 충분한 Cigar Room 선반 두 개, 기존 LP 선택 Blueprint, 열두 커버를 재사용할 수 있었다. 일부 전시 액자에는 단색 슬리브가 있었다. |
| 중앙 | 주 통로가 비어 있었고 오른쪽에는 안을 들여다보기 어려운 높은 상자 형태의 진열 가구가 있었다. |
| 카운터와 청음대 | 카운터 한 몸체에 같은 세로 띠가 반복됐다. 작동 중인 턴테이블과 상판 접촉 기준 Z=90cm를 유지할 수 있었다. |
| 바닥과 천장 | 900×1200cm 바닥은 하나의 평면 외형이었고, 천장 아래에는 직선 레일과 원뿔 갓이 달려 있었다. |
| 고객 동선 | 문턱 y=−610cm보다 안쪽에서 고객이 생성·퇴장했다. 원본 A1 플레이 영상에서도 고객은 문턱을 건너지 않았다. |
| 카메라와 조명 | 실제 대화·감상은 63°, 결과는 65°, 턴테이블은 60°를 사용했다. Morning·Rain·Sunset·Closing은 별도 스트리밍 레벨에서 전환됐다. |

감사 결과를 바탕으로 청록색 벽과 기존 원목 선반은 살리고, 중앙의 음반 탐색·카운터의 작업·오른쪽 벽의 짧은 휴식이라는 세 위치에 서로 다른 밀도와 형태를 배치했다.

## 가구, 소품, 재질

| 위치 | Production 반영 내용 |
| --- | --- |
| 중앙 LP 진열장 | 84×160×99.975cm 양면 호두나무 프레임을 (−175, −110)cm에 배치했다. 양쪽 네 칸, 음반 재킷 12종, 경사진 칸막이, 끝판의 실제 손잡이 구멍, 하부 수납부가 있다. 기존 음반 선택 Blueprint 인스턴스와 분리된 가구 충돌체를 사용한다. |
| 카운터 | 465×86×90cm 상판과 프레임, 매입 문짝, 황동 서랍 손잡이, 세로살 롤도어, 작업자 쪽 수납부를 만들었다. 턴테이블 주변 기존 받침 지점 7곳에서 상판 Z=90cm를 확인했다. |
| 청음 구역 | 두 스피커의 실제 콘과 그릴, 앰프의 통풍면과 노브를 손님 쪽으로 돌렸다. 관리 트레이에는 천과 브러시, 세정 도구를 배치했다. 기존 턴테이블과 카메라 좌표는 동일하다. |
| 휴식 구역 | 오른쪽 벽을 따라 곡목 벤치와 작은 테이블, 잎이 겹치는 화분을 배치했다. 테이블을 소파와 함께 통로 밖에 두고, 청음대에는 곡목 스툴 두 개를 놓았다. |
| 벽면과 재고 | 원본 음반을 담은 호두나무 액자 다섯 점과 실제 커버 열두 장이 들어 있는 재고 상자를 분산했다. 유리 앞에서 읽을 수 있도록 기존 영업·마감 표찰을 문설주 옆으로 옮겼다. |
| 바닥 | 56열 엇갈림 판재와 베벨, 폭과 나뭇결의 변화, Base Color·Normal·Roughness를 적용했다. 오목한 이음새와 접촉 그림자가 방의 깊이를 읽히게 한다. |
| 천장과 조명 | 천장 이음새, 트림, 케이블, 브래킷과 에나멜 펜던트 갓을 모델링했다. 기존 네 프리셋의 노출 보정과 광원 강도를 사용하며, 네 조명 레벨의 패키지 변경은 유리 너머 표찰 배치다. |

Blender 5.2.1로 가구·소품과 건축 마감 정적 메시 14종을 제작하고 Unreal Engine 5.8에서 FBX를 임포트했다. 두 주 가구의 LOD0은 30,004와 36,972 삼각형이며 각 메시에는 UCX 볼록체 두 개가 있다. 별도 소품 네 종은 합계 17,864 삼각형이다. 스피커와 벤치 방향, 재질 슬롯을 초기 렌더에서 확인하고 수정했다. 최종 1080p 재로딩에서 새 메시 구성 요소 14개를 확인했고 기본 격자 재질은 0개였다. 신규 패키지 50개 합계는 20,822,236바이트다. [가구 확대와 실측](EnvironmentArtOverhaul/Furniture/index.md) · [소품 개별 렌더와 실측](EnvironmentArtOverhaul/Details/index.md) · [편집용 Blender 원본과 제작 스크립트](../../ArtSource/Environment/Phase8C/)

LP 커버는 팀 원화다. 기존 Cigar Room 선반을 유지했고, 같은 에셋의 Base Color에서 얻은 표면 샘플을 신규 호두나무의 나이테와 도관 패턴에 합성했다. 기존 가게 및 글꼴 에셋의 고지를 따른다. [Cigar Room 및 NanumGothic 배포 고지](../../Content/RecordShop/Licenses/ThirdParty_Credits.txt)

## 출입과 충돌

외부 왼쪽 (−625, −742)cm에서 생성해 기존 대화 위치로 이동하고, 오른쪽 (625, −742)cm 방향으로 퇴장한다. 새 `BP_Phase8C_ShopDoor`는 기존 유리와 손잡이의 양쪽 회전 중심을 제어한다. 회전 중 실제 문짝과 카메라·플레이어 충돌을 사용한다. 고정된 문틀, 쇼윈도와 가구는 길 찾기에 반영하고 움직이는 문짝은 탐색 표면에서 제외했다. 고객 큐, 대화, 접근 위치와 카메라 블루프린트는 기존 구현을 사용한다.

기존 Recast 데이터는 가게 안쪽만 이어졌다. 에디터에서 스트리밍이 완료된 뒤 정적 NavMesh를 재빌드해 레벨에 저장했다. 네이티브 경로 검사에서 양방향 이동 경로가 문턱을 통과했다. 실제 1080p A1 실행에서 문턱을 지난 좌우 위치는 입장 +10.35cm, 퇴장 +21.40cm였다. 양쪽 유리문은 통과 중 −95°/+95°, 이동 전후 0°를 기록했다. 마지막으로 보인 NPC 위치는 바깥 (534.50, −748.42)cm였다. [정적 경로 검사](EnvironmentArtOverhaul/Validation/navigation.json) · [입장 영상](EnvironmentArtOverhaul/Evidence/After/Motion/entrance.mp4) · [퇴장 영상](EnvironmentArtOverhaul/Evidence/After/Motion/exit.mp4) · [좌표와 문 각도](EnvironmentArtOverhaul/Evidence/After/Motion/manifest.json) · [Unreal 빌드 API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Editor/UnrealEd/FBuildOptions)

## UI와 아트 검토

실제 대화·감상·추천 결과의 고객 얼굴, 화면 아래의 제목과 본문 계층, LP 커버, 턴테이블 조작 안내를 새 매장 배경과 함께 비교했다. 720p에서 타이틀과 프롤로그의 본문, 대화 옆의 고객과 매장, 음반 탐색 및 턴테이블 안내를 확인했다. 기존 NanumGothic Composite Font 기본 서체, Phase 8B 대사 스크롤과 진행 버튼을 사용하는 레이아웃을 유지했다. Phase 8B 위젯 열 개는 작업 전후 해시가 같다. [전체 시각 증거](EnvironmentArtOverhaul/Evidence/index.md)

실내 정면과 중앙 화면에서 판재 방향, 양면 진열 구조, 상판 아래 수납부와 펜던트의 실루엣을 구분할 수 있다. 가구는 통과 폭을 유지하도록 배치했다. 외관 상층과 창 너머 거리 배경은 단순한 형태로 남아 있다. Closing에서는 거리에서 작은 표찰과 벽 장식의 세부가 실내보다 어둡게 보인다. Morning에서는 창 쪽 바닥의 나뭇결 대비가 두드러지고, 휴식 벤치의 쿠션은 가까이서 보면 원단의 미세한 결이 약하다. [1080p 전후 고정 카메라](EnvironmentArtOverhaul/Evidence/index.md) · [휴식 공간 확대](EnvironmentArtOverhaul/Evidence/After/Details/Morning-reading-nook.jpg)

## 검증과 성능

| 검증 | 결과 |
| --- | --- |
| Blueprint Compile와 종속성 | Production 메인 맵 도달 패키지 544개. 컴파일 실패·누락·리다이렉터 0개. [기록](EnvironmentArtOverhaul/Validation/dependencies.json) |
| 추천과 재방문 | LP 12종, 추천 192조합, 재방문 72경로. [기록](EnvironmentArtOverhaul/Validation/recommendation-and-memory.json) |
| Offline 전체 7일 | Tutorial 포함 17회, History 16건, 이전 기록 참조 6회, Fallback 반응 16회. 크레딧 정상 진행과 새 게임 후 Tutorial→Day 1 확인. [기록](EnvironmentArtOverhaul/Validation/offline-week.json) |
| Mock 전체 7일 | Tutorial 포함 17회, History 16건, 이전 기록 참조 6회, 로컬 Mock 반응 16회와 재생 몽타주. 크레딧 건너뛰기와 Title→New Game 확인. [기록](EnvironmentArtOverhaul/Validation/mock-week.json) |
| 출입과 충돌 | 모드마다 17회 입장과 17회 퇴장. 활성 고객 좌표와 문 각도로 실제 개구부 통과를 대조했다. 플레이어·카메라의 유리 충돌과 중앙 진열장 접근을 확인했다. [내비게이션](EnvironmentArtOverhaul/Validation/navigation.json) |
| 음반과 턴테이블 | 중앙 진열장 상호작용, 장르 필터, 12개 상세와 미리 듣기, 물리 조작 5단계와 카메라, 기본·완곡·빠른 종료, 감상에서 매장 BGM으로 전환 및 오디오 중복 방지 확인. [720p 플레이 화면](EnvironmentArtOverhaul/Evidence/index.md#720p-실제-플레이) |
| LLM 백엔드 | 단위 테스트 27개 통과. [출력](EnvironmentArtOverhaul/Validation/backend-tests.txt) |

720p 전체 검증은 Production과 같은 패키지의 격리 프로젝트에서 실행했다. 자동화는 UI 입력과 물리 조작을 실행하고, 접근에 필요한 플레이어의 위치를 고정했다. 고객은 네이티브 AIController와 NavMesh로 이동했다. EXAONE 실호출과 새 Shipping 패키징은 요구 범위에서 제외했다.

### 동일 카메라 1080p 성능

UE 5.8 D3D12 PIE, 같은 Morning 중앙 카메라와 그래픽 설정에서 각 버전 600프레임을 한 번씩 측정했다. 값은 이 환경의 구간 표본이다. RSS와 VRAM은 에디터 프로세스를 기준으로 집계했다. [비교 조건과 장비](EnvironmentArtOverhaul/Evidence/Performance/index.md) · [원본 측정](EnvironmentArtOverhaul/Evidence/Performance/metrics.json)

| 항목 | 전 | 후 | 후−전 |
| --- | ---: | ---: | ---: |
| 프레임 시간 p50 (ms) | 24.40 | 21.71 | -2.69 |
| 프레임 시간 p95 (ms) | 30.90 | 25.93 | -4.97 |
| 프레임 시간 p99 (ms) | 35.81 | 29.66 | -6.15 |
| GPU 시간 p50 (ms) | 22.43 | 20.68 | -1.75 |
| 드로우 콜 p50 | 629.00 | 720.00 | +91.00 |
| 에디터 RSS p50 (MiB) | 4,569.02 | 4,661.45 | +92.43 |
| WDDM 전용 GPU 메모리 p50 (MiB) | 4,092.96 | 4,136.32 | +43.37 |

## 정확한 Production 변경 경로

- `Content/RecordShop/Maps/Greybox/`의 메인 맵, 외관, `L_RecordShop_Light_{Morning,Rain,Sunset,Closing}.umap` 총 6개.
- `Content/RecordShop/Art/Environment/Phase8CArchitecture/`의 건축·청음·휴식 메시, 머티리얼, 마감 텍스처와 출입문 BP.
- `Content/RecordShop/Art/Environment/Furniture/Phase8C/`의 가구와 마감 패키지 11개.
- `Content/RecordShop/Art/Environment/ShopDetails/`의 소품과 마감 패키지 10개.

모든 Production 경로 56개와 변경 전후 SHA-256을 원장에 기록했다. 재빌드 스크립트는 `Scripts/Unreal/`의 `phase8c_author_shop_door.py`, `phase8c_install_shop_entry.py`, `phase8c_dress_shop.py`, `phase8c_bake_shop_navigation.py`다. 기존 맵 패키지 백업은 `Saved/Phase8C/original-packages/`에 있다. [56개 전체 경로와 SHA-256](EnvironmentArtOverhaul/production-changes.json) · [제작 원본](../../ArtSource/Environment/Phase8C/README.md)
