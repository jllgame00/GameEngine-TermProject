# RecordShop Phase 1C 물리 턴테이블과 감상

2026년 12월 2일 · Unreal Engine 5.8.2 · Win64

## 브랜치와 보호 범위

작업 브랜치는 `feature/final-game-completion`이다. 시작 HEAD와 `origin/develop`은 `e85369c2bcecd154f75fae638d9f289894b56252`였고 원격 `feature/turntable-recommendation`은 `b2cc9ddd821e8ec770ed15f734d61796534b1c60`이었다. Phase 1A의 복구 에셋과 Phase 1B의 고객 방문·대사·점수·기억을 기준으로 삼았다. 종료 시 HEAD는 동일했고 스테이징된 파일은 0개였다. [Phase 1A](Phase1AProductionRecoveryReport.md) · [Phase 1B](Phase1BCustomerNarrativeIntegrationReport.md) · [기능 브랜치](https://github.com/jllgame00/GameEngine-TermProject/tree/b2cc9ddd821e8ec770ed15f734d61796534b1c60)

## 팀원 구현과 Production 통합

| 항목 | 기능 브랜치에서 실제 확인 | 이번 Production 연결 |
|---|---|---|
| 시점 | `TurntableCamera`, `RPMCamera`, `ListeningCamera` | 현재 턴테이블에 접근 숏과 노브 확대 숏을 추가했다. 기존 감상 화면은 고객 대화 카메라를 사용한다. |
| 부품 입력 | 컨트롤러의 좌클릭·커서 HitResult, 직접 클릭 이벤트·상태 | 실제 덮개·플래터 표면·톤암과 새 노브·버튼 컴포넌트를 Unreal 커서 이벤트에 연결했다. 현재 단계의 부품만 Visibility 쿼리가 켜지고, 가리키면 마커가 커지며 손 모양 커서가 표시된다. |
| LP 선택 및 접근 | 별도 LP 배치 위젯과 기능 브랜치 아래의 액터 | 기존 `RecordCatalogue`·선곡/배치·점수·`BeginOwnerAlignment`·`OwnerContactReady`를 유지한다. 배치는 플래터를 클릭해 현재 선택 LP의 기존 애니메이션을 실행한다. |
| 속도 | 드래그, 스냅 타임라인, 33·45·78 표시 | 클릭 위치와 현재 커서의 차이로 실제 노브 회전을 미리 보이고, 놓으면 해당 단계에 스냅한다. 확대 중 세 값이 표시되며 스냅 뒤 조작 안내에서 현재 RPM을 확인할 수 있다. 기존 LP 회전과 음원 재생을 사용한다. |
| 재생 | 별도 `PlayButton`과 버튼 타임라인, Fade In/Out, 자연 종료 | 물리 버튼을 눌러 기존 `PlayRecord`·`OnPlaybackStarted`·`OnTurntableCompleted`로 전달한다. 고객 감상 애니메이션과 LP 제목 위젯이 같은 상태에 연결된다. |
| 감상 종료 | `WBP_Listening.Btn_Skip`에서 톤암 복귀 | 약 10초 타이머와 완곡 선택, 감상 마치기, 자연 종료를 한 GameFlow 종료 요청에 모았다. 해당 방문에서 첫 종료 요청만 톤암 복귀를 요청한다. |

기능 브랜치의 액터·컨트롤러·감상과 RPM 위젯의 LFS SHA-256을 다시 확인했다. 그 브랜치의 `TL_PlayButtonPress`와 RPM 스냅 타임라인은 구현 자료로 활용했다. Production의 다섯 조작은 기존 함수와 애니메이션을 호출하고 신설 부품의 스냅과 버튼 눌림은 해당 컴포넌트에 적용한다. 기존 컨트롤러의 이동·시점 Modal 잠금과 Escape 처리 경로를 사용한다.

## 감상과 결과

재생이 시작되면 조작 패널을 제거하고 손님의 얼굴·상체를 볼 수 있는 카메라로 전환한다. 현재 재생하는 LP 제목과 ‘끝까지 듣기’, ‘감상 마치기’만 표시한다. 완곡을 고르면 짧은 타이머를 취소한다. 종료 요청은 Fade Out·톤암 복귀를 거쳐 기존 Result를 시작하고, 기존 고객 반응·이력 확정·매장 BGM 경로를 유지한다.

결과 카드는 왼쪽 아래로 옮겼다. 기존 LP 제목·승인 문구·등급과 Continue를 사용한다. C01·C02·C03의 Phase 1B 반응 몽타주를 재사용한다.

### 변경 에셋

Unreal Editor API로 `BP_Turntable`, `BP_GameFlowManager`, `WBP_Turntable`, `WBP_Result_IntegrationFallback`을 저장했고 `WBP_Listening`을 추가했다. [UI 저장][ui-install] · [물리 그래프 저장][physical-install] · [감상 연결][listen-install]

Phase 1A 복구 에셋 10개는 출시 후보의 파일 SHA-256이 복구 시점과 일치한다. 초기 720p 시험에서 감상 위젯이 이동·시점 잠금을 넘겨받지 못하는 문제를 찾았다. 공유 Modal 함수의 `Locked`를 활성화하고 키보드 포커스를 `끝까지 듣기` 버튼에 전달했다. [보호 확인](../../Saved/Phase1C/protected-1a.json) · [입력 그래프 재저장][focus-install]

## Phase 1B 내러티브 추가 감사 — PARTIAL

| PR #24 원본 분류 | 범위와 현재 연결 |
|---|---|
| 실제 방문에 추가된 8행 | A2 `21`, A3 `31`, B1 `43`, B2 `57`, B3 `67`, C1 `82`, C2 `92`·`99`. `92`는 원본의 좋은 결과 대사를 C2 도입부의 안도로 각색했다. 나머지 7행은 도입 대사다. |
| 승인된 A1 5행의 원본 8행 | `NewRow`, `14`, `1`, `2`·`35`·`13`, `3`·`15`가 순서대로 `C01_Quiet_01`~`05`에 대응한다. |
| 조건부 결과 | 원본에 `Result_Good` 34행, `Result_Bad` 30행이 있다. Production의 BEST/GOOD/POOR는 점수로 분기한다. 위 도입 대사 `92`를 제외한 조건부 원본 63행은 보존 상태다. |
| 재방문·관계 | Production에는 기억 18개, 앞선 방문 6개, 중립 2개, 관계 정리 4개가 정의돼 있다. 최근 실제 LP 제목을 A2·A3·B2·B3·C2·D2에서 재사용한다. |
| 중복과 충돌 | `87`·`95`는 동일한 침묵, `102`·`108`은 비슷한 작별이다. 해고·승진, 폭행·기절, 낯선 이별 암시 등 현재 인물의 시간 순서나 동기로 설명하기 어려운 원본 예시 17개를 별도로 표시했다. |
| 보존 전용 94행 | 도입 31행, 조건부 소재 63행이다. 인물별 Boss 32행, Man 37행, Woman 25행이며 위 중복과 충돌 예시를 포함한다. |

A는 취업 논쟁에서 다시 말을 걸 준비로, B는 면접 실패에서 공개 영상의 수정 기준을 찾는 과정으로 이어진다. 두 인물의 마지막 방문에서 각각 실제 화해와 수정 결과가 드러나지는 않는다. C1에서 수업 날짜를 잡은 뒤 C2에서 지난 LP를 기억하고 첫 수업을 작게 시작하기로 한다. C의 두 번째·세 번째 이야기 단계를 이 순서로 읽을 수 있지만, `99` 다음의 `C2_Current_04`가 음반을 다시 요청하고 첫 수업 이후의 반응은 없다.

Phase 3에서 A3의 마지막 반응에 상대의 말을 먼저 듣겠다는 결정을 한 문장으로 넣고, B3에서는 수정 범위나 다음에 영상을 보여 줄 대상을 정리한다. C2는 두 요청을 한 줄로 합친 다음 공방 규모를 정한 안도나 작별을 결과 대사에 남긴다. 완료되지 않은 화해·영상·수업을 대사에서 기정사실화하지 않는다. 방문 추가 없이 A1 승인 5행과 History 16을 유지할 수 있다. [원본 및 분류 근거](../../Saved/Phase1C/narrative-audio.md) · [Phase 1B 각색 매핑](../../Scripts/Unreal/customer_identity_integration.json)

## 검증 방법

- Rendered PIE는 메인 맵과 실제 Blueprint를 실행한다. 시험용으로 접근 위치와 커서를 맞춘 후 엔진 Visibility 커서 트레이스가 해당 메시를 반환하는지 확인하고 메시의 `OnClicked`·`OnReleased` 신호를 보낸다. 후보 선택, 상태 전환, 음악 종료, 이력·엔딩은 Production 경로에서 관찰한다.
- 물리 조작 중 이동 및 시점 잠금과 커서 상태, 잘못된 순서의 재생 클릭을 확인한다. 감상 중에는 짧은 자동 감상, B2의 완곡, C2의 빠른 종료를 사용한다. 완곡 선택 후 이전 타이머 콜백을 넣고, 자연 종료 또는 빠른 종료가 시작된 직후 중복 종료 신호를 보낸다.
- 직접 플레이와 청취는 **BLOCKED**다. 기존 Unreal 직접 Computer Use 승인 거부를 적용했다. 엔진 내 검증은 OS 마우스의 실제 Hover 컨트롤 감각, 직접 플레이 재미, 스피커에서 들리는 끊김을 평가하는 자료로 사용하지 않았다.

## 오디오 계약 및 이전 언더런

`OnPlaybackStarted` 이전에 이전 매장 BGM을 정리한다. 턴테이블은 기존 `0.8초` Fade In과 `0.45초` Fade Out을 사용한다. 톤암 복귀가 끝나면 고객 감상을 멈추고 기존 Result 경로를 실행한다. 같은 LP를 처음부터 다시 시작하는 매장 BGM은 볼륨 배율 `0.18`, Fade In `0.5초`이며 다음 재생 전에 멈춘다. Day 7 마지막 곡은 Ending·Credits 동안 이어지고 Title에서 Fade Out 후 중지한다. 오디오 관련 전역 설정은 그대로 두었다.

이전 로그의 `Audio Buffer Underrun (starvation)`는 Runtime Stability 1건, Phase 1A 8건, Phase 1B 37건·44건이다. 90건의 UTC 시각을 방문, 진행 상태, 상태 진입 시점에 연결했다. 1B에서는 Listening과 Result 외에 Dialogue·Turntable·Explore·Credits에서도 나타났다. Runtime Stability 1건은 A1 Result 시작 0.370초 후에 발생했고 당시 Packaging만 겹쳤다. Phase 1A·1B의 Cook은 각 주행 후 시작했다. 경고의 최소 재출력 간격은 기본 10초이므로 숫자는 실제 드롭아웃 총수가 아니다. 일부 PSO 대기와 캐릭터 로드 근처에서도 발생했지만 동일 프레임 인과는 확보되지 않았다. [시각·방문·단계별 원장과 이전 로그](../../Saved/Phase1C/narrative-audio.md)

Cook·Packaging을 실행하지 않은 720p 전체 순회에서 오디오 장치 2의 경고가 3건 나왔다. 상세 복구 로그에 찍힌 최종 누적값은 22다. 첫 두 경고는 최근 PSO 로그에서 각각 58.242초와 177.432초 떨어져 있다. 세 번째는 J1 종료 뒤 Closing 전환에서 0.057초 앞선 PSO 로그와 가깝다. 세 경고 중 Listening 중에 출력된 항목은 없었다. 경고 억제와 실행 조건 차이가 있어 이전 주행 대비 원인을 확정할 수 없다. [720p 순회 로그](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus.log) · [경고·복구 원장](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-audio-ledger.json)

| UTC | 방문과 경고 위치 | 최근 오디오 전환과의 간격 |
|---|---|---|
| 07:50:35.849 | A1 Explore 진입 후 3.685초 | Result 및 BGM 인계 후 7.089초 |
| 07:56:20.808 | H1 Result 진입 후 1.526초 | Result 및 BGM 인계 후 1.526초 |
| 07:57:15.589 | J1 Explore 진입 후 1.155초. Closing 전환 부근 | Result 및 BGM 인계 후 4.638초 |

단독 720p Unreal Insights trace를 장치 1·2의 첫 WASAPI 콜백과 로그 시작에 맞췄다. 두 기준의 차이는 4.177ms다. 세 경고의 추정 시각이 모두 아래 `Render Audio` 지연 및 `FAsyncDecodeWorker` 구간과 겹친다. WASAPI 장치 2 콜백 자체의 p95는 0.019ms, 최대 0.266ms였다. H1에는 경고 약 0.5초 후 믹서와 오디오 디코드 작업의 약 238ms 지연이 한 번 더 보였다. J1 Closing에서는 PSO 작업 10건과 긴 게임 프레임이 함께 겹쳤지만 A1·H1의 경고 시각에는 같은 종류의 PSO 작업이 잡히지 않았다. 디코드 작업의 실행·대기 또는 스트리밍 I/O 중 어느 쪽이 지연을 만들었는지는 현재 수집에서 확정하지 않았다. 고객 모델 로드와의 동시 발생도 이 세 건에서 입증되지 않았다. [타이밍 대조](../../Saved/Phase1C/solo720-insights/warning-alignment.json) · [콜백·디코드·프레임 집계](../../Saved/Phase1C/solo720-insights/diagnostics.json)

| 방문 | 오디오 믹서 `Render Audio` | 겹친 `FAsyncDecodeWorker` | 같은 시간대 게임 프레임 |
|---|---:|---:|---:|
| A1 | 136.67ms | 136.47ms, 믹서 스레드 | 40.37ms |
| H1 | 85.18ms | 84.99ms, 믹서 스레드 | 51.13ms |
| J1 | 146.45ms | 146.25ms, 백그라운드 작업 스레드 | 224.85ms |

최종 1080p의 별도 순회도 D1 Result에서 1건, I1·J1 Explore에서 각 1건을 기록했다. 이 순회에는 Insights 타이밍 수집을 적용하지 않았다. [최종 1080p 경고 원장](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-audio-ledger.json)

## Before / After 디자인 검토

기존 C1 감상 렌더에는 오른쪽 조작 패널 다섯 버튼과 매장 주인 시점이 남아 있다. 새 렌더의 감상 카드에는 선택 LP와 두 가지 감상 선택만 남는다. 기존 B1 결과에서는 중앙 카드가 고객의 허리와 손을 가린다. 새 카드는 왼쪽 아래에 들어가고 B1의 두 손이 드러난다. 클릭 안내 패널은 한 줄이며 단계당 타깃은 한 곳이다. 다섯 단계의 방문당 입력 수는 기존 다섯 조작에 별도 RPM 선택까지 했던 여섯 버튼에서 네 번의 클릭과 한 번의 노브 드래그로 바뀐다. 자동 계측은 장면·조작 수를 뒷받침하며 반복 피로와 손맛에 대한 사람의 평가는 남아 있다. [이전 감상][before-listening] · [이전 결과][before-result] · [720p 새 B1 결과][after-b1] · [720p 완곡 선택][after-full]

720p 계측에서 기본 감상 15건은 Result까지 평균 11.251초, 최솟값 11.217초, 최댓값 11.303초였다. 약 10초의 감상 뒤 Fade Out 및 톤암 복귀가 더해진다. 완곡 B2는 31.094초, 빠른 종료 C2는 2.360초였다. 해당 주행은 Day 1~7의 17사이클, 이력 16건, 엔딩·크레딧 후 Title 복귀, 새 게임의 연습 재완료와 Day 1 진입을 확인했다. [720p 전체 결과](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus.json) · [Runner 종료 판정](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-process.json)

첫 1080p 검증에서 정면·사선·측면·장애물과 Escape 재진입을 확인했다. Credits에서 Skip하여 Title로 돌아간 뒤 새 게임으로 Day 1까지 이어졌다. 화면을 검토했을 때 LP가 손에서 내려오고 있는데 다음 안내가 켜지고 매장 주인의 머리가 노브를 덮는 프레임이 있었다. 후속 에셋은 정렬이 끝난 물리 조작 중 머리만 숨겨 팔 동작을 보존하고, 기존 제스처가 끝날 때까지 다음 부품을 켜지 않는다. [1080p 1차 전체 결과](../../Saved/MVPCompletion/20261202T075849Z-phase1c-week-1080-release.json) · [후속 에셋 저장](../../Saved/MVPCompletion/20261202T081651Z-phase1c-physical-final-v2.json)

재시험에서 정면·사선·오른쪽 측면은 같은 조작 위치에 도착했다. 왼쪽 80cm 시작점의 경우 `StaticMeshActor_10.StaticMeshComponent0`와의 캡슐 겹침이 잡혔다. 조작 충돌은 켜지지 않고 접근 실패 안내가 표시됐다. 새 첫 RPM 렌더에서 LP는 플래터에 내려와 있고 플레이어 머리가 노브를 가리지 않는다. 노브 바로 위의 발광 표식은 일반 숏에서 `78` 눈금과 일부 겹친다. [측면 충돌 진단](../../Saved/MVPCompletion/20261202T082044Z-phase1c-final-week-1080-v5.json) · [보정된 RPM 대기 숏](../../Saved/MVPCompletion/20261202T082044Z-phase1c-final-week-1080-v5-TUTORIAL0-physical-2-RPMKnob.png)

## 출시 전 정적 회귀 — PASS

메인 맵과 지정 GameMode에서 참조한 463개 패키지를 검사했다. Blueprint 35개가 컴파일됐으며 누락 의존성, Redirector, 컴파일 실패는 각 0건이다. Day 1~7 정규 방문 16개와 LP 6장으로 `DialogueManager.CalculateLPScore`를 호출해 96조합을 확인했다. 내러티브 행과 방문 계약, 매장 BGM의 `0.18`·`0.5초`·`0.6초` 기본값도 통과했다. [출시 전 점검 결과](../../Saved/MVPCompletion/20261202T081711Z-phase1c-release-checks.json) · [96조합 매트릭스](../../Saved/MVPCompletion/20261202T081711Z-phase1c-release-checks-matrix.json) · [내러티브 계약](../../Saved/MVPCompletion/20261202T081711Z-phase1c-release-checks-narrative.json)

## 최종 에셋 720p·1080p 렌더

| 구간 | 720p | 1080p |
|---|---|---|
| 첫 진입부터 재생 | [덮개][720-lid] · [플래터][720-base] · [LP와 RPM][720-rpm] · [톤암][720-arm] · [재생 버튼][720-play] | [덮개][v6-lid] · [플래터][v6-base] · [LP와 RPM][v6-rpm] · [톤암][v6-arm] · [재생 버튼][v6-play] |
| 재생 시작 직후와 고객 감상 | [C01 A1][720-a1] · [C03 B1][720-b1] · [C02 C1][720-c1] · [B2 완곡][720-full] | [C01 A1][v6-a1] · [C03 B1][v6-b1] · [C02 C1][v6-c1] · [B2 완곡][v6-full] |
| 종료 후 반응 | [BEST B1][720-best] · [GOOD B2][720-good] · [POOR C2][720-poor] | [BEST B1][v6-best] · [GOOD B2][v6-good] · [POOR C2][v6-poor] |

최종 720p 보강 주행은 Tutorial부터 Day 4 C2까지 10사이클을 완료했다. 감상 구도에서는 전경에 LP와 턴테이블 일부, 중앙에 고객의 얼굴·상체와 몸짓이 들어온다. 결과 카드는 손을 가리던 중앙 영역에서 벗어났다. RPM 확대와 복귀는 실제 카메라 활성 상태로 확인했다. 커서를 계속 누른 상태의 확대 숏은 확보하지 못했다. [최종 720p 보강 결과](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720.json)

## 최종 Production 전체 회귀 — PASS

| 검증 | 최종 1080p 결과 |
|---|---|
| 물리 조작 | 17사이클 모두 메시 `Visibility` 커서 트레이스가 실제 부품을 맞혔다. 현재 단계 밖의 클릭과 앞선 제스처 중 다음 단계 클릭이 진행을 앞당기지 않았다. 연습에서 LP 미선택 진입 차단, 정면·사선·오른쪽 측면 접근, 장애물 차단, Esc 및 재진입을 확인했다. |
| RPM | 노브 클릭 후 확대 카메라 활성, Release 뒤 스냅과 복귀를 검증했다. 33 RPM 6회, 45 RPM 6회, 78 RPM 5회의 LP 회전 속도는 각각 198, 270, 468°/초였다. |
| 감상·포커스 | 감상 시작과 동시에 조작 UI가 닫히고 `끝까지 듣기`에 키보드 포커스가 간다. 기본 15회는 계측 시작부터 Result까지 11.086~11.152초, 평균 11.107초였다. B2 완곡 30.669초, C2 빠른 종료 2.361초였다. 타이머 재호출, 자연 종료 직후의 중복 종료, 중복 결과가 이력을 늘리거나 반응을 재시작하지 않았다. |
| 반응·BGM | C01/C02/C03의 감상·반응 몽타주, Result Continue의 입력 잠금 및 종료, 선택 LP와 동일한 매장 BGM을 확인했다. 다음 곡 직전 이전 BGM이 정리되고, 마지막 곡은 크레딧까지 유지된 뒤 Title에서 멈췄다. |
| 내러티브와 진행 | Tutorial 1회와 정규 방문 16회, History 16건, A~J 전원, RS001~RS006 모두 도달. A1 승인 원문과 재방문에서 이전 LP 제목 6건을 확인했다. Day 1~7 시작·종료와 해당 조명, `FinalStoryEvent` 1회. |
| 마감 및 초기화 | Ending과 Credits Skip 이후 Title, New Game의 연습 재완료 및 Day 1 A1 진입. 새 세션의 History 0건, 오디오·UI 누출 없음. 전체 크레딧을 넘기는 경로는 앞선 720p 전체 순회에서 확인했다. |

최종 1080p 실행에서 게임플레이 로그 판정과 Runner 종료가 통과했다. 엔진 시작 단계의 로컬 Smoke Test 메시지는 원시 로그에 남아 있다. [최종 17사이클 JSON](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6.json) · [Runner 종료 판정](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-process.json) · [전체 로그](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6.log) · [현재 입력 검증 Runner](../../Scripts/Unreal/physical_turntable_validation.py)

단일 사이클 검증은 실제 부품 이벤트에 연결한 뒤에도 손과 메시 사이 접촉, 톤암 복귀, Result 키보드 포커스와 Continue를 통과했다. Unreal Audio Mixer에서 스테레오 마스터 출력 11.41초를 캡처했다. 정규화 Peak 0.297, RMS 0.053이며 출력 신호가 확인됐다. 이 파일은 자동 신호 검증에 사용했다. Python 단위 테스트 20개도 통과했다. [단일 사이클과 출력 신호 수치](../../Saved/MVPCompletion/20261202T084644Z-phase1c-single-cycle-process.json) · [마스터 출력 WAV](../../Saved/MVPCompletion/20261202T084644Z-phase1c-single-cycle-master-output.wav)

## Windows 배포 검증 — PASS

Win64 Cook Exit 0, Stage·Package·Archive Exit 0이다. 최종 바이너리는 RTX 3070의 D3D12 SM6에서 메인 맵·외부 레벨·Morning을 로드했다. 검증기가 로드를 관찰한 후 프로세스를 정리했으며 부트 로그에 크래시·Blueprint 런타임 오류·누락 패키지는 없었다. Stage Manifest의 `BP_Turntable`, `WBP_Turntable`, `WBP_Listening`, `WBP_Result_IntegrationFallback`, C02/C03를 확인했고 `PR24DialogueDraft`는 포함되지 않았다. 한글 폰트 라이선스와 Day 1~7 조명 레벨에 필요한 Morning·Rain·Sunset·Closing도 포함됐다. [Cook 결과](../../Saved/MVPCompletion/20261202T083600Z-phase1c-win64-cook/result.json) · [패키징 결과](../../Saved/MVPCompletion/20261202T083719Z-phase1c-win64-package/result.json) · [D3D12 부트](../../Saved/MVPCompletion/20261202T083719Z-phase1c-win64-package/packaged-final-streaming.json) · [최종 에셋 재컴파일](../../Saved/MVPCompletion/20261202T083541Z-phase1c-release-final.json)

Cook과 PIE를 종료한 뒤 패키지를 별도로 부팅해 720p 콜드 시작 240프레임을 수집했다. 메인 맵과 오디오 장치 초기화를 확인했다. 활성 음원은 0개이며 언더런과 오류는 각 0건이다. 시작 프레임을 포함한 프레임 시간 p95는 44.77ms, 최대는 4.08초이며 시작 중 PSO 대기 로그가 있었다. 이 표본은 콜드 부팅 범위를 검증한다. 플레이 중 언더런과 음감 평가는 PIE 계측 및 다음 직접 검증의 범위다. [Windows 배포 폴더](../../Saved/MVPCompletion/20261202T083719Z-phase1c-win64-package/Archive/Windows) · [패키지 단독 수집](../../Saved/RuntimeStability/phase1c-packaged-solo/report.json) · [240프레임 통계](../../Saved/RuntimeStability/phase1c-packaged-solo/profile-summary.json)

## Gate 판정 및 Phase 2

| 항목 | 판정 | 잔여 사항 |
|---|---|---|
| 물리 조작·감상·결과 및 Audio Handoff | **PASS** | 조작 위치, 종료 경합, 결과, BGM 인계를 최종 Production 경로에서 검증했다. |
| 전체 7일 회귀·Compile·96조합·Win64 | **PASS** | 17 Cycle과 History 16, 35개 Blueprint, Cook·Package·D3D12 Boot를 통과했다. |
| Phase 1B 내러티브 마무리 | **PARTIAL** | Phase 3에서 A3·B3의 마지막 결정을 한 문장으로 남기고 C2의 중복 요청을 압축한다. |
| 시각·설계 검토 | **PARTIAL** | 조작 표식이 활성 부품의 위치를 화면에 드러낸다. 78 눈금 부근 표식과 눌러 유지하는 확대 상태의 가독성은 추가 확인이 필요하다. |
| 오디오 안정성 | **PARTIAL** | 다음 장시간 프로파일에서 `FAsyncDecodeWorker`가 걸린 재생 인계 구간의 I/O·스레드 대기를 함께 측정할 대상이다. |
| 직접 마우스 조작·청취 및 체감 재미 | **BLOCKED** | 승인된 네이티브 입력·청취 세션이 필요하다. 실제 손맛, 반복 피로, 청취 품질 점수는 평가하지 않았다. |

**Phase 2 기술 진입 가능.** 다음 UI 변경에서도 키보드 포커스, 한 번의 감상 종료 요청, 17사이클과 History 16을 회귀 기준으로 사용한다. 최종 재미와 청취 품질에는 직접 플레이 판정이 남아 있다.

[ui-install]: <../../Saved/MVPCompletion/20261202T073502Z-phase1c-ui-install-retry.json>
[physical-install]: <../../Saved/MVPCompletion/20261202T073629Z-phase1c-physical-install-v2.json>
[listen-install]: <../../Saved/MVPCompletion/20261202T073705Z-phase1c-listening-install.json>
[focus-install]: <../../Saved/MVPCompletion/20261202T074823Z-phase1c-listening-focus-v2.json>
[before-listening]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-C1-listening.png>
[before-result]: <../../Saved/MVPCompletion/20261202T065017Z-phase1b-week-1080-B1-reaction.png>
[after-b1]: <../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-B1-reaction.png>
[after-full]: <../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-listen-through.png>
[v6-lid]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-TUTORIAL0-physical-0-Lid.png>
[v6-base]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-TUTORIAL0-physical-1-Base.png>
[v6-rpm]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-TUTORIAL0-physical-2-RPMKnob.png>
[v6-arm]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-TUTORIAL0-physical-3-Tonearm.png>
[v6-play]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-TUTORIAL0-physical-4-PlaySwitch.png>
[v6-a1]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-A1-customer-listening.png>
[v6-b1]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B1-customer-listening.png>
[v6-c1]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-C1-customer-listening.png>
[v6-full]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-listen-through.png>
[v6-best]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B1-reaction.png>
[v6-good]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B2-reaction.png>
[v6-poor]: <../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-C2-reaction.png>
[720-lid]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-TUTORIAL0-physical-0-Lid.png>
[720-base]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-TUTORIAL0-physical-1-Base.png>
[720-rpm]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-TUTORIAL0-physical-2-RPMKnob.png>
[720-arm]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-TUTORIAL0-physical-3-Tonearm.png>
[720-play]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-TUTORIAL0-physical-4-PlaySwitch.png>
[720-a1]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-A1-customer-listening.png>
[720-b1]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B1-customer-listening.png>
[720-c1]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-C1-customer-listening.png>
[720-full]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-listen-through.png>
[720-best]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B1-reaction.png>
[720-good]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B2-reaction.png>
[720-poor]: <../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-C2-reaction.png>
