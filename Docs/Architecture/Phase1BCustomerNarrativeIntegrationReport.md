# RecordShop Phase 1B 고객과 내러티브 통합

2026년 12월 2일 · Unreal Engine 5.8.2 · Win64

**다음 Phase 진입 가능.** 고객 배정과 내러티브의 기능 검증을 통과했다. 감상 구도, 결과 반응 가림, 음향 안정성과 직접 플레이 평가는 후속 검증 대상으로 남아 있다.

## Git 기준과 복구 보존

`feature/final-game-completion`의 시작 HEAD와 로컬 `origin/develop`은 모두 `e85369c2bcecd154f75fae638d9f289894b56252`였다. Phase 1A가 남긴 Production·초안 에셋 10개는 초기 SHA-256과 대조했다. 분석과 적용은 현재 브랜치에서 수행했다. [Phase 1A 복구](Phase1AProductionRecoveryReport.md) · [Phase 0 감사](FullGameQualityBaselineAudit.md) · [애니메이션 계약](EnvironmentAnimationIntegrationReport.md)

## PR #24 실제 원본

보존용 Unreal DataTable 110행과 `/Game/DT_Customers`의 세 프로필을 읽었다. 이름은 표의 Boss, Man, Woman이다. 신규 대화 행의 `DialogueID`는 모두 `None`, `MusicPreference`는 공란, `IsEndNode`는 false다. `Mood`에 있는 `Result_Good`와 `Result_Bad`는 초안의 두 반응 분기다. Production의 BEST·GOOD·POOR 세 등급에 그대로 대응시킬 근거는 없다. [Unreal 원본 및 그래프][before]

| 인물 | 직업·성격·관계 | 1차 → 2차 → 3차 초안 | 음악과 결과 표현 |
|---|---|---|---|
| Boss · 42행 | 회사와 신입·승진을 언급하는 선임 인물. 직함은 미기재. Stubborn / Diligent / Rude. 교차 대사의 회사 앞 남자가 Man이라는 명시는 없다. | 청년의 취업 불만에 분노 → 회사의 새 신입을 보고 회사 앞에서 만난 사람을 이야기함 → 충격적인 일을 보고 진정을 원하며 승진을 언급함 | 프로필 Jazz / Classic / Funk. 진정·행운·안정을 요청한다. 좋은 쪽은 감탄·감사와 행운, 나쁜 쪽은 화·불길함·급한 퇴장이다. |
| Man · 40행 | 면접을 보는 구직자. Pure / Rude / Determined. 회사 앞에서 자신을 본 어른을 말하지만 Boss와 같은 사람인지는 미확정이다. | 면접 문전박대와 잠옷 일화 → 헬멧 일화와 취업 기대 → 오해로 폭행을 당한 일을 길운으로 해석 | 프로필 EDM / Funk / Pop. 기분 전환·축하·신나는 음악을 요청한다. 좋은 쪽은 흥분·감사, 나쁜 쪽은 불만·울음·소리를 못 듣는 표현을 담는다. |
| Woman · 28행 | 일과 임무를 말하며 구체적인 직업은 미기재. Cold / Diligent / Determined. 옷에 묻은 자국과 다른 인물의 사건에 인과관계가 명시되지 않았다. | 일이 풀리기 시작 → 다시 만나 취향을 기억해 주기를 기대 → 임무를 마치고 떠나기 전에 마지막 음악을 요청 | 프로필 Rock / Classic / Pop. 고양·긴장 완화·마지막 감상을 요청한다. 좋은 쪽은 고마움과 평온한 작별, 나쁜 쪽은 침묵과 불편한 작별이다. |

초안의 구체적 장르를 매장의 LP에 그대로 옮기면 Rock·Pop·Funk처럼 Catalogue에 없는 요청이 생긴다. A의 차분한 재즈와 익숙한 형식, B의 전자음과 낯선 질감, C의 작은 모임을 위한 차분한 포크를 그대로 사용했다. Woman의 장르 배열은 보존용 표에서 유지했다.

## 실제 고객 및 시간 순서

| 날 | Production 방문 순서 |
|---|---|
| 영업 전 | Tutorial · C01 연습 손님 |
| 1일 | A1 · C01 → E1 · C01 |
| 2일 | B1 · **C03** → C1 · **C02** |
| 3일 | A2 · C01 → F1 · C01 → D1 · C01 |
| 4일 | B2 · **C03** → C2 · **C02** |
| 5일 | A3 · C01 → G1 · C01 |
| 6일 | B3 · **C03** → D2 · C01 → H1 · C01 |
| 7일 | I1 · C01 → J1 · C01 → Ending |

| 기존 고객 | 대응과 선택 |
|---|---|
| A 중년 손님 | **Boss → A/C01.** A1의 취업 논쟁과 이후 젊은 상대에게 말을 건네려는 승인된 이야기를 사용한다. Boss의 행운과 안정 요청을 보탰다. |
| B 영상 작업자 | **Man → B/C03.** 구직 실패, 축하하고 싶은 순간, 갑자기 발견한 재미를 영상 작업의 맥락에 넣었다. 실제 작업과 재방문 때의 조용한 전자음 요청을 보존했다. |
| C 공방 강사 | **Woman → C/C02.** C의 첫 수업과 작은 모임 준비는 일이 풀림·긴장 완화·마무리라는 세 단계에 맞는다. 세 번째 초안의 마지막 감상 요청은 C2에서 첫 수업 준비를 마무리하는 요청으로 사용한다. |
| D 시설관리 기사 | Woman의 차분함과 Classic 취향을 붙일 여지도 있었다. 혼자 쉬려는 D의 별도 2회 서사를 보존했고 Woman의 작업 준비·마무리와 C의 이야기 연결을 선택했다. |
| E 카페 직원 · F 대학생 · G 수리 기사 · H 퍼즐 손님 · I 수영 손님 · J 장을 마친 손님 | 기존 대사·취향·방문·모델을 사용한다. 보유 모델 세 종에서 일관된 A/B/C 외형을 우선했다. |

A·B는 세 번씩, C는 두 번 찾아온다. C를 세 번 방문시키려면 승인된 추가 고객 방문 하나를 대체해야 한다. 유지한 방문은 16회이며 하루 2~3명이다. 초안의 추측성 사건을 능동적으로 엮지 않아 관계나 첫 만남 순서가 바뀌지 않는다.

## 적용한 원문과 미사용 원문

A1의 승인된 5행은 그대로 유지했다. 이미 들어 있는 Boss 첫 대사의 원문은 `NewRow`, `NewRow_14`, `NewRow_1`, `NewRow_2`, `NewRow_35`, `NewRow_13`, `NewRow_3`, `NewRow_15`다. 직접 새로 반영한 초안은 아래 8행이다. 원문과 적용 문자열은 모두 소스 키로 추적할 수 있다. [적용 데이터](../../Scripts/Unreal/customer_identity_integration.json)

| 실제 방문 | 적용한 원문 키 | Production에 넣은 내용 |
|---|---|---|
| A2 | `NewRow_21` | 젊은 상대에게도 좋은 일이 있기를 빌며 듣고 싶다는 말 |
| A3 | `NewRow_31` | 말을 덜 서두를 수 있게 심신을 안정시킬 음악 |
| B1 | `NewRow_43` | 잘 안 된 영상 제작사 면접과 오늘 고를 수 있는 첫 장면 |
| B2 | `NewRow_57` | 영상을 공개한 순간의 축하 세레나데, 현재의 차분한 요청 유지 |
| B3 | `NewRow_67` | 뺄 뻔한 장면 옆에 쉼을 둬 살아나는 것을 발견 |
| C1 | `NewRow_82` | 첫 수업 날짜를 잡아 일이 풀리기 시작함 |
| C2 | `NewRow_92`, `NewRow_99` | 모임을 두세 명으로 정하니 긴장이 풀림, 첫 수업 준비를 닫는 한 장 |

나머지 94행(Boss 32, Man 37, Woman 25)은 보존용 자료에 있다. 미사용에는 초안의 해고 협박, 옷의 자국과 범죄를 연상시키는 줄, 폭행·기절, 이별 전 떠난다는 설정, 등급 귀속이 불확실한 결과 분기가 포함된다. C2의 `NewRow_92`는 결과에 관계없이 성립하는 모임 규모 변경의 안도감으로 바꿨다. 활성 결과는 Production의 점수별 문구와 모델별 몸짓을 사용한다.

## 공통 구현과 Tutorial

GameFlow의 입장 대화 시작과 `CloseDialogue`에 있던 C01 Cast와 자식 함수 호출을 `BP_Customer.StartCustomerTalking` / `StopCustomerTalking`으로 교체했다. 유효한 고객에서만 호출하며 유효하지 않을 때도 기존 다음 노드로 이어진다. 대화 매니저는 기존 시퀀스·점수 전달을 유지한다. Listening은 공통 `StartCustomerListening`·`StopCustomerListening`, 결과는 `PlayCustomerReaction`과 `ResultFinished`의 정리·퇴장 경로를 사용한다.

GameFlow의 `FormatVisitDialogueLine`은 이번 방문 첫 줄에만 `GetActiveVisitMemory`의 이전 선택을 조회한다. 해당 인물의 `RecordID`를 Catalogue에서 찾아 실제 제목을 표시한다. 기록이 없거나 Catalogue가 ID를 해석할 수 없으면 기존 문장을 전달한다. 반응 등급에 따라 선택하는 기존 대사도 유지한다.

Tutorial은 두 사람이 함께 들을 차분한 재즈와 작은 합주를 명시한다. 후보는 RS002·RS005·RS003이며 목표는 `Quiet/Jazz/Sociable`이다. A1은 보호된 다섯 대사와 `Quiet/Jazz/Traditional`, 기존 RS001·RS002·RS003 후보로 손님의 요청을 추론하는 실전이다. 새 Tutorial은 이력에 기록되지 않는다.

변경한 Production 에셋은 GameFlow 1개, B의 방문 3개와 C의 방문 2개, A2·A3·B1~B3·C1·C2와 Tutorial의 내러티브 정의 8개, A·B·C·Tutorial 대화표 4개다. 원본 팀원 스켈레톤·메시·몽타주를 재사용했고 맵, 조명 프리셋, 카탈로그, 턴테이블과 Ending 에셋은 기존 버전을 사용한다. [저장 에셋 18개][installed]

## 16회 방문 × 6종 추천 결과

Mood·Genre·Theme 일치당 1점을 실제 `DialogueManager.CalculateLPScore`로 96회 확인했다. 표의 **굵은 값**은 현재 선반에 나오는 세 후보의 점수다. 순서와 제목은 실제 Catalogue를 기준으로 한다. [96개 결과와 후보 순서][matrix]

| 방문 | Mood / Genre / Theme | RS001 | RS002 | RS003 | RS004 | RS005 | RS006 |
|---|---|---|---|---|---|---|---|
| A1 | Quiet / Jazz / Traditional | **3 BEST** | **2 GOOD** | **0 POOR** | 1 POOR | 1 POOR | 1 POOR |
| E1 | Quiet / Jazz / Sociable | **2 GOOD** | **3 BEST** | **0 POOR** | 1 POOR | 2 GOOD | 1 POOR |
| B1 | Restless / Electronic / Adventurous | **0 POOR** | 0 POOR | **3 BEST** | **2 GOOD** | 0 POOR | 0 POOR |
| C1 | Quiet / Folk / Sociable | 1 POOR | **2 GOOD** | **0 POOR** | 1 POOR | **3 BEST** | 1 POOR |
| A2 | Quiet / Jazz / Traditional | **3 BEST** | **2 GOOD** | **0 POOR** | 1 POOR | 1 POOR | 1 POOR |
| F1 | Restless / Electronic / Adventurous | **0 POOR** | 0 POOR | **3 BEST** | **2 GOOD** | 0 POOR | 0 POOR |
| D1 | Quiet / Classical / Reflective | **1 POOR** | 1 POOR | **0 POOR** | 1 POOR | 1 POOR | **3 BEST** |
| B2 | Quiet / Electronic / Adventurous | 1 POOR | **1 POOR** | **2 GOOD** | **3 BEST** | 1 POOR | 1 POOR |
| C2 | Quiet / Folk / Sociable | 1 POOR | **2 GOOD** | **0 POOR** | 1 POOR | **3 BEST** | 1 POOR |
| A3 | Quiet / Jazz / Traditional | **3 BEST** | **2 GOOD** | **0 POOR** | 1 POOR | 1 POOR | 1 POOR |
| G1 | Quiet / Folk / Sociable | 1 POOR | **2 GOOD** | **0 POOR** | 1 POOR | **3 BEST** | 1 POOR |
| B3 | Quiet / Electronic / Adventurous | 1 POOR | **1 POOR** | **2 GOOD** | **3 BEST** | 1 POOR | 1 POOR |
| D2 | Quiet / Classical / Reflective | **1 POOR** | 1 POOR | **0 POOR** | 1 POOR | 1 POOR | **3 BEST** |
| H1 | Quiet / Classical / Reflective | 1 POOR | **1 POOR** | **0 POOR** | 1 POOR | 1 POOR | **3 BEST** |
| I1 | Quiet / Electronic / Adventurous | **1 POOR** | 1 POOR | **2 GOOD** | **3 BEST** | 1 POOR | 1 POOR |
| J1 | Quiet / Jazz / Traditional | **3 BEST** | **2 GOOD** | **0 POOR** | 1 POOR | 1 POOR | 1 POOR |

모든 방문에 BEST와 POOR가 가능하다. D1·D2·H1은 여섯 장을 모두 열더라도 GOOD이 나오지 않는다. A의 세 방문과 J, B2·B3와 I, C1·C2와 G는 각각 같은 점수 벡터를 가진다. 이번에는 각 인물의 요청 맥락을 구분하고 기존 취향과 후보 밸런스를 유지했다.

## 고객별 애니메이션

| 모델 | Mesh / AnimBP / Skeleton | Talking / Listening | BEST / GOOD / POOR |
|---|---|---|---|
| C01 | SKM_C01 / ABP_C01 / SKEL_C01 | AM_C01_Talk_01 / AM_ListeningToMusic | AM_HappyHandGesture / AM_ThoughtfulHeadNod / AM_Angry |
| C02 | SKM_C02 / ABP_C02 / SKEL_C02 | AM_C02_Talk_01 / AM_HappyIdle | AM_Thankful / AM_ThoughtfulHeadNod / AM_ThoughtfulHeadShake |
| C03 | SKM_C03 / ABP_C03 / SKEL_C03 | AM_C03_Talk_01 / AM_ListeningToMusic | AM_FistPump / AM_HappyHandGesture / AM_ThoughtfulHeadShake |

각 몽타주와 첫 소스 시퀀스가 실제 메시의 Skeleton을 사용함을 확인했다. C02는 감사와 고개 움직임 중심이고, C03는 BEST에서 주먹을 들어 올리는 몽타주를 사용한다. 최신 C02 POOR는 구형 팔 교차 포즈와 다른 헤드셰이크다. [CDO와 실제 Montage 참조][matrix]

메인 매장 런타임에서 C01은 12회(연습 포함), C02는 2회, C03는 3회 Spawn됐다. 자연 입장 후 Talking 재생, Listening 중 Talking 정지, Result에서 Listening 정지, 선택 등급의 반응 재생, 중복 완료 시 반응 재시작 방지와 Continue 후 몽타주 정리·퇴장을 검사했다. 두 전체 주행의 표본을 합쳐 C01·C02·C03의 BEST·GOOD·POOR를 모두 확인했다. C02의 GOOD은 첫 완주, POOR는 두 번째 완주에서 실제 선곡으로 도달했다. [첫 전체 주행][week-first] · [1080p 전체 주행][week-1080]

대화와 결과에서는 두 인물의 얼굴과 키 차이를 확인했다. 결과 카드가 손·몸통을 가리는 구도와 얼굴의 밝은 하이라이트가 남았다. 기본 감상 카메라는 점주와 턴테이블을 프레임에 담아서 손님이 화면 밖에 있다. 발바닥 접촉과 발 미끄러짐의 연속 계측은 미실시다. [C02 대화][c02-talk-1080] · [C03 결과][c03-result-1080] · [현재 감상 구도][c02-listen-1080]

### 메인 매장 캡처

| 인물 | 실제 1280×720 PIE | 실제 1920×1080 PIE | 추가 포즈 표본 |
|---|---|---|---|
| B · C03 | [대화][b-talk-720] · [감상][b-listen-720] · [결과][b-result-720] | [대화][b-talk-1080] · [감상][b-listen-1080] · [결과][c03-result-1080] | [감상 720p][b-probe-720] · [감상 1080p][b-probe-1080] · [BEST 몸짓][b-pose] |
| C · C02 | [대화][c-talk-720] · [감상][c-listen-720] · [결과][c-result-720] | [대화][c02-talk-1080] · [감상][c02-listen-1080] · [결과][c-result-1080] | [감상 720p][c-probe-720] · [감상 1080p][c-probe-1080] · [BEST 몸짓][c-pose] · [POOR 결과][c-poor] |

720p 표본은 Cold Title에서 Day2 C1의 퇴장까지 실제 방문을 진행했다. 추가 감상 표본은 진행 중인 몽타주를 보기 위해 테스트가 잠깐 대화 카메라로 전환한 뒤 원래 시점으로 돌린 것이다. 1080p 추가 포즈는 UI를 제외한 Unreal 고해상도 캡처다. [720p 표본 실행][visual-720] · [1080p 전체 실행][week-1080]

## 재방문 기억

두 전체 주행에서 이전 방문이 있는 A2·A3·B2·B3·C2·D2의 화면 제목을 Catalogue와 각각 대조했다. A2는 RS002의 제목과 GOOD 대사, B2는 RS003의 제목과 BEST 대사를 표시했다. C2는 C1에서 고른 RS005, D2는 D1에서 고른 RS006을 표시했다. A3·B3는 가장 최근의 LP 제목만 붙이고 기존 승인 대사에서 그보다 앞선 방문의 등급도 사용한다. 최초 방문과 Tutorial에는 기억 표시가 없었다. [B2 제목 실화면][memory-b] · [두 번의 제목 대조][week-first] · [1080p 기록][week-1080]

## 단계별 판정

| Gate | 판정 | 확인한 범위 |
|---|---|---|
| A · 원본 보존 | **PASS** | 초안 110행과 프로필 3행의 Export 해시, A1의 승인 5행 해시가 Phase 1A 기준과 일치한다. [비교][matrix] |
| B · 고객 설정과 일정 | **PASS** | 일곱 날 16회 순서, 다섯 B/C 방문의 실제 Class, 세 후보와 대사·기억 분기의 행 존재를 확인했다. [일정·배정][matrix] · [모든 행 참조][routes] |
| C · 고객 동작 연결 | **PASS** | 세 모델의 실제 Spawn, 입장·Talking·Listening·세 등급 반응·정리·퇴장을 확인했다. [첫 회귀][week-first] · [1080p 회귀][week-1080] |
| C · 외형 마감 | **PARTIAL** | 대화·결과 얼굴 구도와 모델 차이를 확인했다. 현재 감상 카메라, 결과 카드의 손 위치, 발 접촉·미끄러짐은 마감 범위로 남는다. |
| D · 대사·추천 | **PASS** | 새 적용 8행과 기존 승인 문장, Tutorial 변경 2행, 실제 Blueprint 계산 96조합을 확인했다. [추천 Matrix][matrix] |
| E · 방문 이력 | **PASS** | 첫 방문과 연습에서 과거 기억 표시 없음, 재방문 6회의 실제 LP 제목·등급 분기·이력 격리, Tutorial History 0건을 확인했다. [전체 주행][week-1080] |
| F · Rendered PIE | **PASS** | 두 전체 주행 모두 17 Cycle, History 16, A~J, RS001~RS006, `FinalStoryEvent` 1회, Runner 종료 코드 0, 진행 오류 0건. [첫 Runner][proc-first] · [1080p Runner][proc-1080] |
| G · 엔딩과 재시작 | **PASS** | 마지막 LP의 BGM과 조명 단계, Ending·Credits·Title 그리고 새 게임의 Tutorial→Day1 A까지 통과했다. 새 월드 History/UI/오디오 잔류 0건. [엔딩][ending-1080] · [1080p 전체 주행][week-1080] |
| G · Blueprint·의존성 | **PASS** | 메인 맵과 게임 모드의 462개 패키지에서 Blueprint 34/34 컴파일, 누락·리디렉터·Production 컴파일 오류 0건. [의존성과 컴파일][compile] |
| G · Win64 Cook·Package·Boot | **PASS** | Win64 비증분 Cook과 Development 패키징 종료 코드 0. D3D12 offscreen 런타임에서 영구 매장, Exterior 및 Morning을 로드했다. [Cook][cook] · [패키지][package] · [부팅][boot] |
| 직접 플레이와 청취 | **BLOCKED** | 검증은 Unreal Editor Python 오프스크린 PIE, 게임 내 Slate 이벤트와 Enhanced Input으로 수행했다. 진열장·기기 접근에만 플레이어 위치 픽스처를 사용했다. 사람의 입력과 출력 장치 청취로 재미·음질을 채점하지 않았다. |

두 전체 주행의 오디오 버퍼 언더런은 각각 **37건**과 **44건**이다. Phase 1A의 8건에 이어 남은 추적 항목이다. 이번에는 렌더·진단 프로세스가 일부 겹쳐 발생 조건을 서로 직접 비교할 수 없으며, 오디오 설정은 그대로 유지했다. 선택한 LP의 재생, 결과 BGM, 다음 방문의 오디오 정리는 통과했다. [첫 주행 로그][log-first] · [1080p 로그][log-1080]

보조 Tutorial 단일 Runner는 새 후보 ID와 실제 트랙을 판정한다. Rendered 모드에서 RS002 선택, 턴테이블 조작, Result와 퇴장까지 통과했다. NullRHI에서는 OpenLid 활성화를 확인하지 못해 보조 모드에 **FAIL**을 기록했다. [Rendered 단일 주행][tutorial-rendered] · [NullRHI 관측][tutorial-null]

## 패키지와 후속 범위

새 패키지 매니페스트에 C02·C03의 실제 Blueprint와 B·C 대화표가 포함됐다. 초안 보존 경로는 매니페스트에 없다. Cook은 오류 0건과 경고 100건을 기록했다. 경고 요약에는 엔진 버전 메타데이터가 비어 있는 자산과 Windows 인증서 저장소 메시지가 있었다. D3D12 첫 부팅의 PSO 생성 지연, 패키지에서의 완주와 실제 청취는 최종 QA 항목이다. [Cook 원시 로그][cook-log] · [패키징 매니페스트][manifest] · [실행 파일][exe]

기존 A~J와 16회 방문을 유지하면서 C의 세 번째 초안은 두 번째 방문에 합쳤다. 기존 감상 카메라는 손님을 프레임에 넣지 않고 결과 카드가 손짓을 가린다. 이 두 항목과 발 미끄러짐은 캐릭터 연출 마감에서 확인할 사항이다. 작업 종료 시 브랜치와 HEAD는 시작과 같고 스테이징된 파일은 0개다.

[before]: <../../Saved/MVPCompletion/20261202T064002Z-phase1b-baseline.json>
[matrix]: <../../Saved/MVPCompletion/20261202T065048Z-phase1b-identity-matrix-final.json>
[installed]: <../../Saved/MVPCompletion/20261202T064629Z-phase1b-install-v3.json>
[routes]: <../../Saved/MVPCompletion/20261202T065134Z-phase1b-all-row-routes.json>
[week-first]: <../../Saved/MVPCompletion/20261202T064719Z-phase1b-week-720.json>
[week-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080.json>
[proc-first]: <../../Saved/MVPCompletion/20261202T064719Z-phase1b-week-720-process.json>
[proc-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-process.json>
[log-first]: <../../Saved/MVPCompletion/20261202T064719Z-phase1b-week-720.log>
[log-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080.log>
[memory-b]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-B2-talking.png>
[ending-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-ending-0.png>
[c02-talk-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-C1-talking.png>
[c02-listen-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-C1-listening.png>
[c03-result-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-B1-reaction.png>
[compile]: <../../Saved/MVPCompletion/20261202T070432Z-phase1b-production-compile.json>
[tutorial-rendered]: <../../Saved/MVPCompletion/20261202T070346Z-phase1b-tutorial-rendered-process.json>
[tutorial-null]: <../../Saved/MVPCompletion/20261202T070118Z-phase1b-tutorial-cycle-retry.json>
[visual-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final.json>
[b-talk-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-talking.png>
[b-listen-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-listening.png>
[b-result-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-reaction.png>
[b-probe-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-listening-customer-probe.png>
[b-probe-1080]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-listening-customer-1080-probe.png>
[b-pose]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-B1-reaction-1080-pose.png>
[b-talk-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-B1-talking.png>
[b-listen-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-B1-listening.png>
[c-talk-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-talking.png>
[c-listen-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-listening.png>
[c-result-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-reaction.png>
[c-probe-720]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-listening-customer-probe.png>
[c-probe-1080]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-listening-customer-1080-probe.png>
[c-pose]: <../../Saved/MVPCompletion/20261202T070423Z-phase1b-visual-720-final-C1-reaction-1080-pose.png>
[c-result-1080]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-C1-reaction.png>
[c-poor]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-C2-reaction.png>
[cook]: <../../Saved/MVPCompletion/20261202T070841Z-phase1b-win64-cook/result.json>
[cook-log]: <../../Saved/MVPCompletion/20261202T070841Z-phase1b-win64-cook/stdout.txt>
[package]: <../../Saved/MVPCompletion/20261202T070953Z-phase1b-win64-package/result.json>
[boot]: <../../Saved/MVPCompletion/20261202T070953Z-phase1b-win64-package/packaged-final-streaming.json>
[manifest]: <../../Saved/MVPCompletion/20261202T070953Z-phase1b-win64-package/UATLogs/FinalCopyWin64_UFSFiles.txt>
[exe]: <../../Saved/MVPCompletion/20261202T070953Z-phase1b-win64-package/Archive/Windows/RecordShop/Binaries/Win64/RecordShop.exe>
