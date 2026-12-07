# RecordShop Phase 10 최종 고객 및 서사 통합

**브랜치** `feature/final-game-completion`  
**Owner Visual Approval** PENDING  
**Shipping Packaging** Owner 검수 후 진행

## Git 통합

- 시작 시 로컬 feature HEAD와 원격 feature HEAD는 모두 `b6759eff255e82b01f714afac3e995f038779869`였다. 원격 `develop`은 `5a2ed68c8be4f52bdc23e6067da8ba95c9bb7f27`이었다. 로컬의 기존 develop 추적 참조는 두 브랜치의 공통 기준점 `e85369c2bcecd154f75fae638d9f289894b56252`이었다.
- 시작 시 추적 파일 변경과 staging은 0건이었다. Git은 기존 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 임시 디렉터리에 접근할 수 없다는 경고를 남겼다.
- 공통 기준점에서 디자이너 커밋 `91963eb`, `4bff70f`, `5a2ed68`까지의 최종 파일 차이 194개를 사용했다. 격리 프로젝트에서 신규 경로 193개의 충돌 여부를 확인했고, 유일한 기존 경로인 `.gitattributes`의 기준 내용도 일치했다. 이후 검증한 파일을 feature 작업 트리에 복사했다.
- 통합 이후 로컬 HEAD, Git 인덱스, 두 원격 HEAD를 다시 확인했다. Staging·commit·push는 0건이다.
- LFS 원본 176개의 크기 및 SHA-256을 포인터와 대조했다. `.gitattributes`에 신규 고객 OBJ·텍스처 및 추가 모델 ZIP용 규칙을 들여왔고, 전체 194개 경로의 필터 적용을 확인했다. [디자이너 파일과 LFS OID](../../Saved/Phase10/designer-files.json)
- Elderly_man, Girl, Male_Explorer, Student, Woman, Woman_in_tracksuit, Worker_Character의 미리보기와 OBJ/MTL·PBR ZIP을 `ArtSource`에 보존했다. ZIP 7개의 CRC를 검사했다. 리뷰 맵은 `Content/RecordShop/Dev/Jeongeun/AdditionalCustomersReview`에 있다. Production 큐는 승인된 C04~C06과 기존 A~C만 참조한다.

## 최종 일정

| Day | 방문 순서 | LLM 방문 키 |
| --- | --- | --- |
| 1 | A1 → B1 | `A_Visit1`, `B_V1` |
| 2 | C1 → D1 | `C_V1`, `D_Final_V1` |
| 3 | A2 → B2 | `A_Visit2`, `B_V2` |
| 4 | C2 → E1 | `C_V2`, `E_Final_V1` |
| 5 | A3 → B3 → F1 | `A_Visit3`, `B_V3`, `F_Final_V1` |

Tutorial 1회와 정규 방문 11회로 총 12 Cycle이다. 기존 D/E/F의 방문·대화 에셋과 키를 보존하고, 새 D/E/F에는 `_Final` 방문 에셋 및 새 Sequence ID를 부여했다. 임시 E/H의 연필 연결은 정규 큐에서 빠졌고, F가 기존 J의 마지막 방문 순서를 맡는다. [일정 확인](../../Saved/Phase10/validate_day_schedule.json) · [대화 경로](../../Saved/Phase10/validate_narrative_contract.json)

## 캐릭터와 Montage

| 고객 | Blueprint / Mesh / AnimBP | 대화 / 감상 | BEST / GOOD / POOR |
| --- | --- | --- | --- |
| D 요원 | `BP_Customer04` / `SKM_C04` / `ABP_C04` | `AM_HeadGesture` / `AM_Listening` | `AM_HappyHandGesture` / `AM_ThoughtfulHeadNod` / `AM_ThoughtfulHeadShake` |
| E 모자를 쓴 손님 | `BP_Customer05` / `SKM_C05` / `ABP_C05` | `AM_C05_Talk_01` / `AM_HappyIdle` | `AM_Thankful` / `AM_ThoughtfulHeadNod` / `AM_ThoughtfulHeadShake` |
| F 배달 라이더 | `BP_Customer06` / `SKM_C06` / `ABP_C06` | `AM_C06_Talk_01` / `AM_ListeningToMusic` | `AM_Clapping` / `AM_HappyHandGesture` / `AM_Angry` |

Idle/Walk 계열에는 디자이너의 `A_C04_BS_Idle_Walk_Run`부터 `A_C06_BS_Idle_Walk_Run`까지의 Blend Space, `SKEL_C04~06`, `IK_C04~06`, `RTG_C01_C04~06`을 사용한다. 기존 모델, 텍스처, Montage 패키지는 디자이너 원본과 바이트가 일치한다.

LLM의 BEST / GOOD / POOR 기본 행동은 D가 `Happy / Nod / HeadShake`, E가 `Thankful / Nod / HeadShake`, F가 `Clapping / Happy / Dissatisfied`다. 기존 등급별 대체 행동 정책이 허용하는 범위는 그대로 적용된다.

`BP_GameFlowManager`의 그래프 93개에서 Dynamic Cast 5개를 확인했다. 대상은 `WBP_RecordSelect`, `WBP_Turntable`, `DialogueManager`, `WBP_Dialogue`, `WBP_Result_IntegrationFallback`이었다. 고객 경로는 공통 `BP_Customer`를 사용하고, `BP_Customer01`의 기존 Tutorial 참조는 유지했다. [Blueprint 및 슬롯 조사](../../Saved/Phase10/preflight4.json)

## 서사 및 추천

| 고객 | 에피소드 | Mood / Genre / Theme | BEST |
| --- | --- | --- | --- |
| D | 아무 일도 없는 저녁 | Quiet / Jazz / Reflective | `RS008` 자정의 푸른 방, 3점 |
| E | 마지막으로 닫는 문 | Quiet / Classical / Reflective | `RS006` 남겨 둔 쉼표, 3점 |
| F | 목적지 없는 길 | Quiet / Folk / Adventurous | `RS010` 바람이 부는 쪽으로, 3점 |

제공된 대화 18줄, 등급별 기본 반응 9개, 퇴장 대사 3개를 저장했다. 점주 메모는 기존 선반 단서 영역에 표시한다. LP별 반응 36개는 실제 음반 특성을 짚는 문장과 손님의 다음 행동으로 구성하고 퇴장 문장을 붙였다. 추천 점수는 기존 Production 계산과 등급 분류를 사용한다. [원고](../../Scripts/Unreal/phase10_customer_content.json) · [Production 점수와 적용 에셋](../../Saved/Phase10/install2.json)

`Scripts/LLM/catalog.json`의 6명 및 11개 방문 설정을 실제 큐와 동기화했다. Unreal에서 활성 방문, 메타데이터, 반응 및 Montage 설정을 다시 내보내 카탈로그와 일치함을 확인했다. `music_first`와 `action_first`를 유지했다. 생성 응답은 음반에 대한 한두 문장 반응과 허용 행동을 제공하며, 방문 대화, 다음 행동 문장 및 퇴장 문장은 게임 에셋이 결정한다. C06 BEST에는 네이티브와 백엔드 양쪽에 `Clapping`을 연결했다. [재내보내기 검증](../../Saved/Phase10/delivery.json)

## 회귀 검증

| 항목 | 결과 |
| --- | --- |
| Development Editor | UBT의 Win64 Development Editor 작업을 내보내 MSVC 컴파일, DLL 링크, 타깃 메타데이터 생성을 완료했다. 엔진 UBA 실행이 제한된 환경에서 기존 프로젝트의 동일 엔진 PCH 오브젝트를 재사용했다. [컴파일 로그](../../Saved/Phase10/build-actions.txt) · [링크 로그](../../Saved/Phase10/build-editor-final.txt) |
| Production 의존성과 Blueprint | 메인 맵과 GameMode에서 702 패키지, Blueprint 44개를 확인했다. 누락·리다이렉터·컴파일 실패 0건. 디자이너가 추가한 Unreal 패키지 147개와 리뷰 맵의 의존성도 별도로 확인했다. [Production](../../Saved/Phase10/validate_mvp_dependencies.json) · [디자이너 전달물](../../Saved/Phase10/delivery.json) |
| Offline 전체 주행 | Production 메인 맵에서 12 Cycle, 정규 이력 11건, 재방문 기억 5건, 고객 12회 입장·퇴장, 물리 턴테이블 5단계, Audio Handoff를 확인했다. F BEST 정상 퇴장 후 Day 5를 종료하고 `FinalStoryEvent`가 1회 발생했다. 부모님 연락과 Ending·Credits·Title을 거쳐 새 게임의 Tutorial 및 Day 1까지 확인했다. [PIE 기록](../../Saved/Phase10/offline-final.json) |
| Mock 전체 주행 | Production 메인 맵에서 12 Cycle, 이력 11건, 재방문 기억 5건을 확인했다. 로컬 HTTP 생성 응답 11건을 실제 결과에 적용했다. D POOR·E GOOD·F POOR에서 해당 Montage 및 고정 퇴장 문구를 확인했다. F 정상 퇴장과 Day 5 종료 후 `FinalStoryEvent`가 1회 발생했고, Credits·Title을 거쳐 새 게임의 Day 1에 도달했다. [PIE 기록](../../Saved/Phase10/mock-retry.json) |
| 추천 및 재방문 | Production 점수 및 Result 렌더러 132조합, 신규 고객 LP 반응 36개, A/B/C 재방문 60경로 통과. [행렬](../../Saved/Phase10/matrix.json) |
| 캐릭터 애니메이션 | Production PIE에서 6개 클래스의 대화·감상·BEST·GOOD·POOR Montage 재생 30건을 확인했다. 입장 및 퇴장은 전체 주행에서 확인했다. [Montage 재생 검사](../../Saved/Phase10/animation-slots.json) |
| Backend 단위 테스트 | 33개 통과. [로그](../../Saved/Phase10/backend-tests.txt) |
| Unreal Python 단위 테스트 | 21개 통과. |

두 주행의 종료 이벤트, 실제 Mock 응답 수, 캡처 해상도 및 작업 트리 파일 목록을 최종 대조했다. [최종 검증 결과](../../Saved/Phase10/final-verification.json)

## Production 화면

아래 PNG는 실제 메인 맵의 1920×1080 프레임이다. Result의 기존 스크롤 영역에서 각 고객의 퇴장 문구를 확인했다. [D 퇴장 문구](../../Saved/Phase10/mock-retry-D1-farewell.png) · [E 퇴장 문구](../../Saved/Phase10/mock-retry-E1-farewell.png) · [F 퇴장 문구](../../Saved/Phase10/mock-retry-F1-farewell.png)

| 고객 | 매장 대화 | 음악 감상 | 추천 결과 |
| --- | --- | --- | --- |
| D | [대화](../../Saved/Phase10/offline-final-D1-line1.png) | [감상](../../Saved/Phase10/offline-final-D1-customer-listening.png) | [RS008 BEST](../../Saved/Phase10/offline-final-D1-result.png) |
| E | [대화](../../Saved/Phase10/mock-retry-E1-line1.png) | [감상](../../Saved/Phase10/offline-final-E1-customer-listening.png) | [RS006 BEST](../../Saved/Phase10/offline-final-E1-result.png), [RS012 GOOD](../../Saved/Phase10/mock-retry-E1-result.png) |
| F | [대화](../../Saved/Phase10/offline-final-F1-line1.png) | [감상](../../Saved/Phase10/offline-final-F1-customer-listening.png) | [RS010 BEST](../../Saved/Phase10/offline-final-F1-result.png) |

## 남은 검수 항목

- 실제 매장 바닥을 기준으로 정지 자세의 발끝 조인트를 측정했다. D는 바닥 위 0.18~0.67 cm, E는 바닥 아래 3.40~3.66 cm, F는 바닥 아래 2.69~2.99 cm였다. E와 F의 신발 접지 및 움직이는 동안의 의상 클리핑은 Owner 시각 검수 항목이다. [접지 측정](../../Saved/Phase10/contact-ground.json)
- 동시 렌더링 중 VRAM 경고와 오디오 버퍼 언더런이 발생했다. 첫 Mock 주행의 B2 전체 곡 재생은 82.44초 음원에서 107.58초로 측정돼 시간 검사를 통과하지 못했다. 12 Cycle 재검증은 기본 감상 경로로 실행했다. [동시 렌더링 기록](../../Saved/Phase10/mock-final.log)
- 실제 EXAONE 호출과 Shipping 패키징은 0건이다.

## 커밋 대상

아래 목록은 feature 작업 트리 기준이다. 검증용 클론·빌드·로컬 런타임 로그는 `Saved/Phase10`에 있다.

<!-- phase10-paths -->

<details>
<summary>정확한 파일 목록 (225개)</summary>

- `.gitattributes`
- `ArtSource/Characters/Customers/Customer04/README.txt`
- `ArtSource/Characters/Customers/Customer04/Rigged/Agent_Mixamo.fbx`
- `ArtSource/Characters/Customers/Customer04/SKM_C04_Root.fbx`
- `ArtSource/Characters/Customers/Customer04/Textures/Agent_BaseColor.jpg`
- `ArtSource/Characters/Customers/Customer04/Textures/Agent_Metallic.jpg`
- `ArtSource/Characters/Customers/Customer04/Textures/Agent_Normal.jpg`
- `ArtSource/Characters/Customers/Customer04/Textures/Agent_RM.jpg`
- `ArtSource/Characters/Customers/Customer04/Textures/Agent_Roughness.jpg`
- `ArtSource/Characters/Customers/Customer04/Unrigged/Agent_Mixamo.mtl`
- `ArtSource/Characters/Customers/Customer04/Unrigged/Agent_Mixamo.obj`
- `ArtSource/Characters/Customers/Customer05/README.txt`
- `ArtSource/Characters/Customers/Customer05/Rigged/Man_in_Suit_BrimV3.fbx`
- `ArtSource/Characters/Customers/Customer05/SKM_C05_Root.fbx`
- `ArtSource/Characters/Customers/Customer05/Textures/Man_in_Suit_BaseColor.png`
- `ArtSource/Characters/Customers/Customer05/Textures/Man_in_Suit_Metallic.png`
- `ArtSource/Characters/Customers/Customer05/Textures/Man_in_Suit_Normal.png`
- `ArtSource/Characters/Customers/Customer05/Textures/Man_in_Suit_Roughness.png`
- `ArtSource/Characters/Customers/Customer05/Unrigged/Man_in_Suit_BrimHairOnlyV4.mtl`
- `ArtSource/Characters/Customers/Customer05/Unrigged/Man_in_Suit_BrimHairOnlyV4.obj`
- `ArtSource/Characters/Customers/Customer06/README.txt`
- `ArtSource/Characters/Customers/Customer06/Rigged/Motorcycle_Rider_HandsV3.fbx`
- `ArtSource/Characters/Customers/Customer06/SKM_C06_Root.fbx`
- `ArtSource/Characters/Customers/Customer06/Textures/Motorcycle_Rider_BaseColor.png`
- `ArtSource/Characters/Customers/Customer06/Textures/Motorcycle_Rider_Metallic.png`
- `ArtSource/Characters/Customers/Customer06/Textures/Motorcycle_Rider_Normal.png`
- `ArtSource/Characters/Customers/Customer06/Textures/Motorcycle_Rider_Roughness.png`
- `ArtSource/Characters/Customers/Customer06/Unrigged/Motorcycle_Rider_HandsV3.mtl`
- `ArtSource/Characters/Customers/Customer06/Unrigged/Motorcycle_Rider_HandsV3.obj`
- `ArtSource/Characters/Customers/Previews/Agent.png`
- `ArtSource/Characters/Customers/Previews/Elderly_man.jpg`
- `ArtSource/Characters/Customers/Previews/Girl.jpg`
- `ArtSource/Characters/Customers/Previews/Male_Explorer.jpg`
- `ArtSource/Characters/Customers/Previews/Man_in_Suit.png`
- `ArtSource/Characters/Customers/Previews/Motorcycle_Rider.png`
- `ArtSource/Characters/Customers/Previews/Student.jpg`
- `ArtSource/Characters/Customers/Previews/Woman.jpg`
- `ArtSource/Characters/Customers/Previews/Woman_in_tracksuit.jpg`
- `ArtSource/Characters/Customers/Previews/Worker_Character.jpg`
- `ArtSource/Characters/Customers/README.txt`
- `ArtSource/Characters/Customers/Unrigged/Elderly_man.zip`
- `ArtSource/Characters/Customers/Unrigged/Girl.zip`
- `ArtSource/Characters/Customers/Unrigged/Male_Explorer.zip`
- `ArtSource/Characters/Customers/Unrigged/Student.zip`
- `ArtSource/Characters/Customers/Unrigged/Woman.zip`
- `ArtSource/Characters/Customers/Unrigged/Woman_in_tracksuit.zip`
- `ArtSource/Characters/Customers/Unrigged/Worker_Character.zip`
- `Content/RecordShop/Animation/Customers/Customer04/ABP_C04.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/A_C04_BS_Idle_Walk_Run.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_C04_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_HeadGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_Listening.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Montages/AM_ThoughtfulHeadShake.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Retarget/IK_C04.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Retarget/RTG_C01_C04.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Jog_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MF_Unarmed_Walk_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MM_Fall_Loop.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MM_Idle.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MM_Jump.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_MM_Land.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_C04_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_HeadGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_Listening.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer04/Sequences/A_ThoughtfulHeadShake.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/ABP_C05.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/A_C05_BS_Idle_Walk_Run.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_C05_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_HappyIdle.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_Thankful.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Montages/AM_ThoughtfulHeadShake.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Retarget/IK_C05.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Retarget/RTG_C01_C05.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Jog_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MF_Unarmed_Walk_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MM_Fall_Loop.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MM_Idle.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MM_Jump.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_MM_Land.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_C05_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_Clapping.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_HappyIdle.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_HeadGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_Thankful.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer05/Sequences/A_ThoughtfulHeadShake.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/ABP_C06.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/A_C06_BS_Idle_Walk_Run.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_C06_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_Clapping.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Montages/AM_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Retarget/IK_C06.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Retarget/RTG_C01_C06.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_Angry.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Jog_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Bwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Bwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Bwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Fwd.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Fwd_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Fwd_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Left.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MF_Unarmed_Walk_Right.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MM_Fall_Loop.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MM_Idle.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MM_Jump.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_MM_Land.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_C06_Talk_01.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_Clapping.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_HappyHandGesture.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_HappyIdle.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_ListeningToMusic.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_ThoughtfulHeadNod.uasset`
- `Content/RecordShop/Animation/Customers/Customer06/Sequences/A_ThoughtfulHeadShake.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Blueprints/BP_Customer04.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Materials/M_C04_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Mesh/SKEL_C04.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Mesh/SKM_C04.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Textures/T_C04_BaseColor.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Textures/T_C04_Metallic.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Textures/T_C04_Normal.uasset`
- `Content/RecordShop/Characters/Customers/Customer04/Textures/T_C04_Roughness.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Blueprints/BP_Customer05.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Materials/M_C05_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Mesh/SKEL_C05.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Mesh/SKM_C05.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Textures/T_C05_BaseColor.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Textures/T_C05_Metallic.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Textures/T_C05_Normal.uasset`
- `Content/RecordShop/Characters/Customers/Customer05/Textures/T_C05_Roughness.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Blueprints/BP_Customer06.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Materials/M_C06_Body.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Mesh/SKEL_C06.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Mesh/SKM_C06.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Textures/T_C06_BaseColor.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Textures/T_C06_Metallic.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Textures/T_C06_Normal.uasset`
- `Content/RecordShop/Characters/Customers/Customer06/Textures/T_C06_Roughness.uasset`
- `Content/RecordShop/Core/Flow/BP_GameFlowManager.uasset`
- `Content/RecordShop/Data/Narrative/DA_D1_FinalNarrative.uasset`
- `Content/RecordShop/Data/Narrative/DA_E1_FinalNarrative.uasset`
- `Content/RecordShop/Data/Narrative/DA_F1_FinalNarrative.uasset`
- `Content/RecordShop/Data/Narrative/DT_D1_FinalDialogue.uasset`
- `Content/RecordShop/Data/Narrative/DT_E1_FinalDialogue.uasset`
- `Content/RecordShop/Data/Narrative/DT_F1_FinalDialogue.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day02.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day04.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day05.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_D_1_Final.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_E_1_Final.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_F_1_Final.uasset`
- `Content/RecordShop/Dev/Jeongeun/AdditionalCustomersReview/BP_AdditionalCustomerReview.uasset`
- `Content/RecordShop/Dev/Jeongeun/AdditionalCustomersReview/BP_GM_AdditionalCustomerReview.uasset`
- `Content/RecordShop/Dev/Jeongeun/AdditionalCustomersReview/L_AdditionalCustomerReview.umap`
- `Content/RecordShop/UI/Result/WBP_Result_IntegrationFallback.uasset`
- `Docs/Architecture/Phase10FinalCustomerIntegrationReport.md`
- `Scripts/LLM/backend.py`
- `Scripts/LLM/catalog.json`
- `Scripts/LLM/test_backend.py`
- `Scripts/LLM/test_five_day_catalog.py`
- `Scripts/Unreal/history_validation_support.py`
- `Scripts/Unreal/install_phase10_customers.py`
- `Scripts/Unreal/install_phase6_npc_reactions.py`
- `Scripts/Unreal/phase10_customer_content.json`
- `Scripts/Unreal/phase10_validation_support.py`
- `Scripts/Unreal/phase4c_validation_support.py`
- `Scripts/Unreal/physical_turntable_validation.py`
- `Scripts/Unreal/validate_adaptive_record_shelf.py`
- `Scripts/Unreal/validate_day_schedule.py`
- `Scripts/Unreal/validate_day_week.py`
- `Scripts/Unreal/validate_narrative_contract.py`
- `Source/RecordShop/Private/RecordShopNpcReaction.cpp`

</details>
