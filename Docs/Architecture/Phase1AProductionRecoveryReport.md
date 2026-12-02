# RecordShop Phase 1A Production 복구

2026년 12월 2일 · Unreal Engine 5.8.2 · Win64

**Production Recovery Gate A–F 통과.** `feature/final-game-completion`에서 7일 회귀와 새 Win64 패키지 부팅을 확인했다. 다음 Phase의 통합 기준선으로 사용할 수 있다.

## Git 기준

작업 브랜치는 `feature/final-game-completion`이다. 시작 HEAD와 로컬 `origin/develop`, GitHub의 `develop`은 모두 `e85369c2bcecd154f75fae638d9f289894b56252`였다. 정상 기준으로 PR #23의 `071eff5184855e22a62a5f712045074fa91532d5`, 회귀 기준으로 PR #24의 `987149aba2af785a2f0500a792f4553ea6da6c17`를 대조했다. PR #25의 캐릭터 에셋과 이전 작업에서 남긴 [Phase 0 보고서](FullGameQualityBaselineAudit.md)를 보존했다. Git LFS 상태 조회에서 Windows 신호 파이프가 실패해 인덱스 쓰기를 끄고 LFS 포인터에 기록된 SHA-256과 실제 파일을 대조했다.

## 원인과 복구

| 문제 | 원인 | 복구 |
|---|---|---|
| 프로필 Make/Break | PR #24가 `/Game/CustomerData`의 `Personality`와 `MusicPreference`를 단일 Name에서 배열로 변경했다. 필드의 GUID 부분은 유지됐지만 직렬화 이름의 번호가 각각 23→24, 22→25로 바뀌었다. GameFlow의 Make/Break, 고객 기본 프로필, 점수 계산은 단일 값을 참조한다. | 루트 구조체의 원래 필드명, 타입과 기본값을 복원했다. 배열 프로필은 별도 구조체로 보존했다. |
| 대화와 취소 | 루트 `/Game/DialogueManager`에서 `SetPendingDialogueSequence`, `ClearPendingDialogueSequence`, `CancelDialogueSequence`가 사라졌다. | 세 함수와 해당 디스패치·취소 경로가 들어 있는 검증된 루트 Blueprint를 복원했다. 호출하는 GameFlow와 대화 위젯은 그대로 사용한다. |
| 점수 전파 | PR #24의 매니저는 `OnRecommendationResult`를 추가했고 기존 `OnLPScoreEvaluated`가 없어졌다. 이에 의존하는 GameFlow의 `HandleRawScoreSignature_0` 바인딩이 컴파일되지 않았다. | 원래 계산과 `OnLPScoreEvaluated`를 복원했다. 결과 등급은 기존 Mood·Genre·Theme 일치당 1점, 3점 BEST·2점 GOOD·0~1점 POOR다. |
| A1의 다섯 행 | `DA_A1_Narrative`는 루트 표의 `C01_Quiet_01`~`05`를 지정하지만 루트 표가 `NewRow` 계열의 초안으로 교체됐다. | 루트 `/Game/DialogueData`와 `/Game/CustomerDialogue`를 정상 계약으로 복원했다. 기존 A1 정의와 승인된 한국어 FText, 순서, 마지막 행의 종료 표시를 그대로 사용한다. |
| 같은 이름의 에셋 | GameFlow와 대화 위젯이 참조하는 매니저는 루트 경로다. 중첩 매니저에는 수신 참조가 없었고, 중첩 `CustomerDialogue`는 내용 없는 한 행의 별도 표였다. 이름이 같아도 루트 테이블의 대안이 될 수 없다. | 루트의 Production 경로를 유지했다. 중첩 테이블의 행 타입과 `DT_Customers`의 행 타입을 각각 보존용 타입으로 다시 연결했다. |

원본 9개와 복구 기준 4개를 LFS 포인터의 길이·SHA-256으로 확인해 작업 전 별도 보관했다. 루트 4개만 #23 바이너리를 되살렸다. `BP_GameFlowManager`, 활성 스케줄, 방문 및 대사 DataAsset, 캐릭터 Blueprint, 턴테이블, UI와 맵은 직접 수정하지 않았다. [복구 전 Runner 결과][red] · [원본 바이트 목록][snapshots] · [#24 경로별 변경](https://github.com/jllgame00/GameEngine-TermProject/pull/24/files)

### 활성 데이터와 보존 데이터

- A1은 `C01_Quiet_01`~`05`, 화자 ‘중년 손님’, 차분하고 익숙한 음악 요청을 사용한다. 기본 C01 프로필의 태그는 `Quiet / Jazz / Traditional`이다. A1의 후보별 기대점수는 RS001 3점, RS002 2점, RS003 0점이다. 실제 방문 시 고객 ID와 태그는 GameFlow의 기존 규칙이 적용한다. [Production 데이터와 컴파일][compile-data]
- 보존용 `/Game/RecordShop/Dev/PR24DialogueDraft/CustomerDialogue`에는 110행이 있다. 화자는 Boss 42행, Woman 28행, Man 40행이다. `Day` 1·2·3, 원래 Row Key와 문장, 취향 필드, 종료 표시를 유지했다. 세 프로필을 담은 `/Game/DT_Customers`는 새 배열과 결과 대사 필드를 가진 보존용 구조체로 연결했다. 중첩 테이블의 빈 템플릿 1행도 별도로 보존했다. 새 Commandlet 세션에서 110+3+1행을 다시 Export해 FText 식별자를 포함해 모두 일치함을 확인했다. 보존용 매니저와 기존 중첩 매니저 모두 컴파일됐다. [복구 전 대사·프로필 Export][before-inventory] · [복구 후 정확 일치 검사][draft-check]
- Boss 초안에는 A1 승인 대사와 비슷한 설정이 있다. 초안 110행 모두 `DialogueID=None`이고 Day·화자 표식만으로 현재 A~J의 방문 번호, 승인 분기 또는 규칙용 프로필을 확정할 수 없다. 초안의 다중 성격·장르 배열을 활성 태그 하나로 축약하지 않았다. 보존된 매니저도 초안에 맞는 데이터와 함께 별도 위치에 두었다.

### 변경한 파일

| 위치 | 변경 |
|---|---|
| `Content/{CustomerData,DialogueData,CustomerDialogue,DialogueManager}.uasset` | Production 루트 4개 복구 |
| `Content/DT_Customers.uasset` 및 `Content/RecordShop/Data/DataTables/Dialogue/CustomerDialogue.uasset` | 새 데이터의 행 구조체 참조 유지 |
| `Content/RecordShop/Dev/PR24DialogueDraft/{CustomerData,DialogueData,CustomerDialogue,DialogueManager}.uasset` | 기존 초안 4개를 Unreal AssetTools로 재배치하여 보존 |
| `Scripts/Unreal/validate_narrative_contract.py` | 점수 이벤트와 Tutorial·정규 방문 16회 전체의 기본·기억별 대사 행을 검증 |

## Gate별 검증

| Gate | 판정 | 근거 |
|---|---|---|
| A · Production Compile | **PASS** | 기본 맵 및 게임 모드의 의존 패키지 374개 확인, Blueprint 30/30 컴파일, 누락·리디렉터·Production 컴파일 오류 0건. 맵 의존 그래프에 초안 패키지 0개. Runner가 별도로 식별한 기존 UE 초기화 자동 테스트 메시지 15개는 로그에 남아 있다. [결과][compile-proc] |
| B · Tutorial | **PASS** | LP 선택, 덮개·장착·RPM·톤암·재생, Listening, Result를 통과했다. RS001 3점과 방문 이력 0건을 확인했다. [선택][tutorial-lp] · [Result][tutorial-result] |
| C · Day1 A1 | **PASS** | 승인된 행 5개가 순서대로 표시됐고 UI 문장 해시가 기준과 일치했다. RS002 2점 GOOD이 전달됐고 방문 이력은 정확히 1건이다. [첫 줄][a1-dialogue] · [Result][a1-result] |
| D · E1, Day2, 재방문 | **PASS** | E1 종료 후 Day2 B1·C1을 진행했다. Day3 A2에서 A1의 RS002 GOOD을 읽고 승인된 GOOD 도입 대사를 표시했다. [A2 기억 대사][a2-dialogue] |
| E · 7일 전체 | **PASS** | Tutorial 1회와 A~J 방문 16회, 이력 16건, RS001~RS006 재생, `FinalStoryEvent` 1회. Day 시작·종료는 각각 1~7일 순서로 한 번씩, 진행 관련 예외 0건 및 프로세스 종료 코드 0. [주행 결과][week] · [Runner 판정][week-proc] |
| F · 연출과 초기화 | **PASS** | Ending 3장과 Credits 6장 동안 마지막 LP RS001을 유지했고 타이틀에서 오디오를 정리했다. 새 월드에서 다시 Tutorial을 끝내 Day1 A로 돌아왔으며 History는 0건, 잔류 UI·오디오는 0이었다. Morning·Rain·Sunset·Closing의 레벨 표시 상태와 17회의 말하기·감상·반응·퇴장을 확인했다. [Ending][ending] · [Credits][credits] · [주행 결과][week] |
| F · Win64 Cook·Package·Boot | **PASS** | 비증분 Cook과 Win64 Development 패키징이 각각 종료 코드 0이었다. D3D12 offscreen 부팅에서 영구 매장, Exterior, Morning 로드를 확인했다. [Cook][cook] · [패키징][package] · [부팅][boot] |

Narrative 계약 검증에서 Tutorial과 정규 방문 16회의 서로 다른 시퀀스 17개와 행 참조 104개를 확인했다. 기본 행과 BEST/GOOD/POOR/기록 없음, 앞선 방문, 두 방문의 결과에 따른 마무리 행까지 각 정의가 지정한 Production 표에서 조회된다. [17개 정의의 모든 행 목록][row-routes]

주행에서 BEST 14회, GOOD 2회, POOR 1회가 기존 반응 몽타주에 연결됐다. A2·A3·B2·B3·C2·D2는 각자의 실제 과거 이력과 해당 대사를 읽었다. 중복 완료·이력 추가 호출은 무시됐으며 테스트가 저장된 이력의 복사본을 바꿔도 원본에는 영향이 없었다. [주행 결과][week]

## 새 Rendered PIE 증거

현재 복구 에셋으로 만든 캡처다. 독립 Cold Title 표본은 1280×720 몰입형 뷰포트다. 연속 주행의 캡처는 1280×720 이미지에 에디터 창이 포함된다.

| 장면 | 파일 |
|---|---|
| Cold Title | [새 게임과 게임 종료][cold-title] |
| 프롤로그 | [첫 장][prologue] |
| 튜토리얼 | [첫 대화][tutorial-dialogue] · [LP 선택][tutorial-lp] · [턴테이블][tutorial-turntable] · [Listening][tutorial-listening] · [Result][tutorial-result] |
| Day1 A1 | [첫 대화][a1-dialogue] · [Result][a1-result] |
| 재방문 | [Day3 A2 첫 대화][a2-dialogue] |
| 엔딩 | [마지막 LP][ending] · [크레딧][credits] |

Unreal Editor Python의 offscreen PIE와 Slate 버튼 이벤트, Enhanced Input 테스트를 사용했다. 진열장·기기 접근에는 Runner가 플레이어 위치를 맞추는 픽스처를 사용했다. 실제 고객은 기존 큐에서 입장하고 생산 경로를 거쳐 퇴장했다. 테스트가 재생 중인 AudioComponent와 해당 LP, 음원 중첩 여부를 확인했다. 직접 키보드·마우스 플레이 및 출력 장치 청취는 수행하지 않았다.

17회 주행 중 PIE 오디오 장치의 버퍼 언더런이 **8건** 있었다. 17회 감상과 결과 처리는 완료됐다. 언더런이 패키지에서 재현되는지와 플레이어가 들을 수 있는 끊김인지는 남은 검증 항목이다. [Unreal 원시 로그][week-log]

## Windows 패키지와 남은 검사

- 전체 Cook이 이전 출력을 정리하고 Win64 에셋을 다시 생성했다. 오류 0건과 경고 12건이 기록됐다. 경고는 Windows 인증서 저장소와 기존 고객·애니메이션 에셋의 비어 있는 엔진 버전이다. 패키지 목록에는 루트 Production 대화 에셋, 매장과 네 조명 프리셋이 있으며 PR #24 초안 경로는 없다. 폰트 라이선스도 포함됐다. [Cook 로그][cook-log] · [패키지 매니페스트][manifest] · [Windows 실행 파일][windows-exe]
- 부팅 테스트는 맵과 스트리밍 레벨 로드를 확인한 뒤 테스트가 시작한 프로세스를 종료했다. 부팅 검사에서 감시한 치명 오류와 로드 오류는 0건이다. D3D12 로그에는 초기 PSO 생성 지연이 기록됐다. Win64 실행 파일의 수동 완주와 청취가 최종 제출 QA로 남아 있다. [부팅 판정][boot] · [부팅 로그][boot-log]
- 신규 물리 턴테이블, 전체 UI 개편, LP 선택 구조 변경, C02·C03의 방문 배정과 LLM은 후속 Phase 범위다. PR #24 초안 대사를 활성 경로에 넣으려면 현재 승인 대사·프로필과의 대응을 먼저 확정해야 한다.

작업 종료 시 브랜치와 HEAD는 시작과 같고 스테이징된 변경은 0건이다. 보고서의 로그·이미지·실행 파일은 이 워크스테이션의 `Saved/`에 있다.

[red]: <../../Saved/MVPCompletion/20261202T060138Z-phase1a-contract-red-process.json>
[snapshots]: <../../Saved/Phase1A/snapshots.json>
[before-inventory]: <../../Saved/MVPCompletion/20261202T060253Z-phase1a-inventory.json>
[compile-data]: <../../Saved/MVPCompletion/20261202T060505Z-phase1a-production-compile.json>
[compile-proc]: <../../Saved/MVPCompletion/20261202T060505Z-phase1a-production-compile-process.json>
[draft-check]: <../../Saved/MVPCompletion/20261202T061010Z-phase1a-draft-preservation.json>
[row-routes]: <../../Saved/MVPCompletion/20261202T060945Z-phase1a-row-routes.json>
[cold-title]: <../../Saved/MVPCompletion/20261202T061419Z-phase1a-cold-title-immersive-cold-title.png>
[prologue]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-prologue-1.png>
[tutorial-dialogue]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-TUTORIAL-first-dialogue.png>
[tutorial-lp]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-TUTORIAL0-candidates.png>
[tutorial-turntable]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-TUTORIAL-Turntable.png>
[tutorial-listening]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-TUTORIAL-Listening.png>
[tutorial-result]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-TUTORIAL-Result.png>
[a1-dialogue]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-A-first-dialogue.png>
[a1-result]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-A-Result.png>
[a2-dialogue]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-A2-line1.png>
[week]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week.json>
[week-proc]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-process.json>
[week-log]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week.log>
[ending]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-ending-0.png>
[credits]: <../../Saved/MVPCompletion/20261202T060931Z-phase1a-full-week-ending-8.png>
[cook]: <../../Saved/MVPCompletion/20261202T062106Z-phase1a-win64-cook/result.json>
[cook-log]: <../../Saved/MVPCompletion/20261202T062106Z-phase1a-win64-cook/stdout.txt>
[package]: <../../Saved/MVPCompletion/20261202T062213Z-phase1a-win64-package/result.json>
[manifest]: <../../Saved/MVPCompletion/20261202T062213Z-phase1a-win64-package/UATLogs/FinalCopyWin64_UFSFiles.txt>
[windows-exe]: <../../Saved/MVPCompletion/20261202T062213Z-phase1a-win64-package/Archive/Windows/RecordShop/Binaries/Win64/RecordShop.exe>
[boot]: <../../Saved/MVPCompletion/20261202T062213Z-phase1a-win64-package/packaged-final-streaming.json>
[boot-log]: <../../Saved/MVPCompletion/20261202T062213Z-phase1a-win64-package/packaged-final-streaming.log>
