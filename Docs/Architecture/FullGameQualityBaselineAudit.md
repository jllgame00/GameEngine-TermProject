# RecordShop 전체 게임 품질 기준선 감사

2026년 12월 2일 수요일 · 원격 재확인 14:47 KST · Windows / Unreal Engine 5.8 · 제출 마감 12월 6일 일요일 · Phase 0

**출시 판단은 보류다.** 기본 매장 맵을 열 때 고객 대사와 추천 점수를 연결하는 `BP_GameFlowManager`에서 Blueprint 컴파일 오류 27줄이 발생했다. 이 문제부터 해결해야 첫 손님의 요청, LP 추천과 재방문을 같은 빌드에서 검증할 수 있다. 직접 플레이한 항목은 **0/30개**, 경험 점수의 **전체 평균은 N/A**다.

**가장 큰 체험 개선 후보는 감상 화면이다.** 11월 30일 보관 화면에서는 레코드가 돌아가기 시작해도 오른쪽에 조작 버튼 다섯 개와 ‘감상을 시작하세요’라는 안내가 남는다. 튜토리얼과 마지막 손님 J에서 같은 구도가 나타난다. 손님이 음악에 반응하는 순간을 보이게 하는 작업은 17번의 추천 모두에 영향을 준다. [튜토리얼 감상][listen] · [마지막 손님 감상][jlisten]

## 1. 어느 버전을 감사했는가

| 시점 또는 변경 | 확인한 사실 | 감사에 미치는 영향 |
|---|---|---|
| 시작 | 로컬 `develop`, HEAD와 `origin/develop` 모두 `987149aba2af785a2f0500a792f4553ea6da6c17`, 앞섬 0 / 뒤처짐 0. GitHub 브랜치 API와 일치 | 이 시점의 `.uproject`·`Config`·`Content`를 임시 폴더에 복사해 편집기를 열었다. |
| 11월 30일 14:38 KST | [PR #22][pr22]이 `92637ea`로 develop에 병합 | 프롤로그·엔딩 연출과 화면 전환이 포함됐다. |
| 11월 30일 16:30 KST | [PR #23][pr23]이 `071eff5`로 병합 | GameFlow, 진열장, 턴테이블, 입력 UI, 매장·조명 맵의 수정이 포함됐다. |
| 12월 2일 14:15 KST | [PR #24][pr24]가 `987149a`로 병합. #23 대비 대화 관련 9개 자산 변경 | 루트의 CustomerData / CustomerDialogue / DialogueData / DialogueManager 교체, DT_Customers 및 별도 경로의 자산 4개 추가. 아래 컴파일 오류의 변경 범위다. |
| 감사 중 14:29 KST | [PR #25][pr25]가 `e85369c`로 병합. 14:32 로컬 fast-forward도 reflog에서 확인 | C02·C03 자산과 자체 검증 자료가 들어왔다. 130개 경로가 추가됐다. GameFlow·대화 자산·방문 일정에는 변경이 없다. |
| 최종 비교 | 로컬 `develop` HEAD, `origin/develop`, GitHub 원격 `develop` 모두 **`e85369c2bcecd154f75fae638d9f289894b56252`**, 앞섬 0 / 뒤처짐 0 | 컴파일에 관여한 GameFlow·고객 구조체·A1 정의·대화표·대화 매니저의 바이트를 실행 복사본과 다시 대조했다. 신규 모델의 검토 기준은 #25다. |
| 턴테이블 브랜치 | 원격 `feature/turntable-recommendation` 끝은 `b2cc9ddd821e8ec770ed15f734d61796534b1c60`. 공통 조상 `9df85c7`, 최종 develop 전용 커밋 89개 / 기능 브랜치 전용 11개 | 이 끝 커밋은 develop의 조상이 아니다. 같은 경로의 액터와 컨트롤러가 서로 다르다. [기능 브랜치 원본][ttbranch] |
| Windows 패키지 | 발견한 최신 `Archive/Windows/RecordShop.exe`는 `20261130T063853Z-runtime-prod-package`. Cook 원본과 IoStore 생성 시각이 #24·#25 이전이다. | 당시 패키지는 D3D12 타이틀 부팅까지 확인됐다. 해당 실행 파일만으로 12월 2일 상태를 평가할 수 없다. [패키징 결과][package] · [당시 부팅 범위][boot23] |

**작업 트리.** 일반 `git status`의 Git LFS 하위 셸이 Windows 신호 파이프 오류를 냈다. 인덱스 쓰기를 막고 필터를 끈 상태 조회 후, 변경으로 표시된 자산의 길이와 SHA-256을 Git LFS 포인터와 직접 대조했다. 시작 때 루트 대화 자산 5개, #25 갱신 후 `SKM_C03` 모두 원본과 일치했다. 스테이징된 변경은 없었다. 접근이 제한된 기존 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 내부의 미추적 파일은 확인 범위 밖이다. 프로젝트에 작성한 파일은 이 보고서 한 개다. 이번 감사에서 Git staging·commit·push·merge·브랜치 전환을 수행하지 않았다.

### 기본 맵을 열어 확인한 P0

이번 세션의 `Saved/Logs/RecordShop.log`에서 14:27:11 KST, `L_RecordShop_Greybox` 로드 중 `LogBlueprint: Error`가 27줄 발생했다. 모두 `BP_GameFlowManager`의 컴파일 메시지다. 중복 핀 오류와 뒤따르는 시그니처 오류를 합한 줄 수다. 편집기는 초기화를 마쳤다. 로그만으로 플레이 중 크래시나 정확히 멈추는 화면까지 특정할 수는 없다.

| 깨진 연결 | 이번 로그와 자산에서 확인한 내용 | 처음 영향을 받는 경로 |
|---|---|---|
| 고객 프로필 | `Break Customer Data`와 `Make Customer Data`에서 `Personality`·`Music Preference`에 연결된 핀을 찾지 못했다. 구조체에 표시명은 남아 있지만 직렬화된 필드 식별자가 달라졌다. | 방문별 프로필 구성 및 장르·테마 추천 판정 |
| 방문 대사 | `ClearPendingDialogueSequence`, `SetPendingDialogueSequence`, `CancelDialogueSequence`를 `DialogueManager_C`에서 찾지 못했다. GameFlow가 참조하는 경로는 `/Game/DialogueManager`다. | 튜토리얼의 정해진 순서, 방문별 대사와 재방문 기억, 취소 정리 |
| 추천 점수 전달 | `OnLPScoreEvaluated` 디스패처가 없어 `HandleRawScoreSignature_0` 시그니처와 델리게이트 생성이 실패했다. | 선택 결과 → 고객 반응 → History 기록 |
| Day1 A의 첫 다섯 줄 | `DA_A1_Narrative`는 `/Game/CustomerDialogue`의 `C01_Quiet_01`~`05`를 지정한다. #23 표에는 5개 이름이 모두 있었고 #24 표에는 원래 이름이 없으며 `NewRow` 계열 이름이 들어 있다. | 컴파일을 고친 뒤에도 A1이 지정된 5행을 찾는지 별도 확인해야 한다. 실제 빈 대사/대체 대사 발생은 미관측이다. |

로그 원본은 이 PC의 `%TEMP%/RecordShop-Phase0-766e7b39ba/Saved/Logs/RecordShop.log` 1930~1960행에 있다. 임시 로그가 정리돼도 대조할 수 있도록 대표 메시지를 보존한다. #24 실행 복사본과 #25 작업 트리에서 GameFlow SHA-256 앞 12자 `8ae175b679ca`, 루트 DialogueManager `a87bb3d70253`, CustomerDialogue `48f61a4210f1`가 각각 일치했다. [이번 편집기 로그][log24] · [#24의 실제 변경][diff24] · [방문 대사와 점수 전달의 기존 계약][routing]

```text
LogBlueprint: Error: … 사용 중인  Personality  핀은 더 이상  Break Customer Data  노드에 존재하지 않습니다.
LogBlueprint: Error: … DialogueManager_C'에서 "SetPendingDialogueSequence" 라는 이름의 함수를 찾을 수 없습니다.
LogBlueprint: Error: … DialogueManager_C'에서 "OnLPScoreEvaluated" 라는 이름의 이벤트 디스패처를 찾을 수 없습니다.
```

## 2. 플레이 경로와 증거의 범위

최신 패키지가 이전 버전이어서 기본 매장 맵을 쓰는 PIE를 선택했다. 원본에 로그·자동저장이 생기지 않게 임시 복사본을 사용했다. 첫 실행은 캐시 초기화 단계에서 조작할 창을 얻지 못해 종료했다. 복사본을 정상적인 프로젝트 열기로 다시 열자 UE 5.8 편집기가 초기화됐고 매장 맵의 컴파일 로그를 확보했다. 그 뒤 편집기 창 제어 요청이 **`Computer Use was not approved to use Unreal Engine`**으로 거절됐다. Play 버튼에 도달하기 전이었다. 거절 후 다른 입력 경로로 실행을 시도하지 않았다.

| 구간 | 이번 버전 직접 경험 | 열람한 과거 증거와 범위 |
|---|---|---|
| A. Cold Title | 미진입 | 매장 입구·새 게임·종료가 보이는 [타이틀][title] |
| B. New Game / Prologue | 미진입 | 선반에서 ‘첫날’, 기기에서 ‘부모님의 메모’를 읽는 [첫 장][pro1] · [두 번째 장][pro2] |
| C. Tutorial | 미진입 | 자동 이동 뒤 사라지는 WASD 힌트, 연습 손님, 진열장·턴테이블·결과. [이동 화면][hud] · [결과][result] |
| D. Day1 첫 실제 고객 | 미진입 | #23 당시 A1의 대화 첫 장과 행 순서. [A1 화면][a1] |
| E. Day1 전체 | 미진입 | 자동 큐에서 A1·E1 종료 이벤트. [주행 기록][week] |
| F. 재방문 실제 대화 | 미진입 | 과거 자동 주행은 A2·B2의 첫 대사를 렌더했다. [A2 화면][a2] · [B2 화면][b2] |
| G. Day2~7 | 미진입 | 7일, 일반 방문 16회, A~J, History 16건. [주행 기록][week] |
| H. Ending / Credits / Title | 미진입 | 마지막 LP, 부모님의 연락, 크레딧, 타이틀 복귀와 새 게임 초기화. [엔딩 첫 장][endingweek] · [크레딧][credits] · [재시작 검증][week] |

11월 30일 주행은 캐릭터 위치를 상호작용 지점에 맞추고 포커스·입력을 주입해 지정 후보를 선택한다. 이 파일은 이번 감사에서 실행하지 않았다. 대화·점수·큐 이벤트를 기술적으로 확인하는 근거로 사용했다. 경로 찾기, 숙고, 클릭 실수, 재미의 관찰 표본은 0명이다. [자동 주행 코드][driver]

이번 세션의 연속 플레이 영상과 게임 소리는 없다. 보관된 MP4 두 개는 각각 영상 스트림만 있는 2.6초와 3.0초 연출 표본이다. 엔딩 마스터 출력은 따로 있는 48 kHz 스테레오 WAV 5.33초다. 녹음과 영상은 동기화된 한 주 플레이 자료가 아니다. [2.6초 컷][clip1] · [3초 프리뷰][clip2] · [엔딩 믹스][mix]

## 3. 경험 점수표

10점 만점으로 평가한다. 1~2점은 핵심 경험을 방해하는 수준, 3~4점은 기능에 비해 재미·사용성이 부족한 수준, 5~6점은 플레이가 가능하나 미완성 인상이 강한 수준이다. 7~8점은 장점이 뚜렷하고 매력적인 경험, 9점은 일관되고 기억에 남는 경험, 10점은 평가 범위에서 중대한 결함이 없는 매우 높은 완성도다. 직접 플레이하거나 들을 수 없었던 항목에는 N/A를 기입했다. 오른쪽 열은 다음 플레이에서 확인할 기준이다.

| 번호 | 항목 | 점수 / 10 | 판정에 필요한 관측 |
|---:|---|:---:|---|
| 01 | 타이틀 디자인 | N/A | 콜드 부팅 후 첫 화면과 선택 상태 |
| 02 | 첫 30초 흡인력 | N/A | 설명 없이 새 게임을 시작한 첫 30초 |
| 03 | 프롤로그 밀도 | N/A | 메모 두 장을 읽는 속도와 전환 체감 |
| 04 | 튜토리얼 이해도 | N/A | 첫 이동·대화·선곡을 혼자 수행 |
| 05 | 카메라 구도와 몰입 | N/A | 이동에서 기기, 손님 얼굴로 이어지는 전환 |
| 06 | 매장 환경 및 분위기 | N/A | 매장 안을 걷고 조명·생활음을 함께 경험 |
| 07 | 전체 UI 디자인 | N/A | 타이틀·선반·기기·결과를 연속 비교 |
| 08 | 정보 전달의 명확성 | N/A | 손님이 무엇을 원했는지 자기 말로 설명 |
| 09 | HUD 및 목표 안내 | N/A | 안내만으로 다음 위치 발견 |
| 10 | LP 선택 UI | N/A | 두 장 이상 비교하고 의도한 음반 확정 |
| 11 | 조작 및 상호작용 가독성 | N/A | 접근·클릭·입력 잠금·취소 구분 |
| 12 | 화면 간 디자인 일관성 | N/A | 초점·서체·버튼 의미를 여러 화면에서 추적 |
| 13 | 고객 대화의 재미 | N/A | 서로 다른 방문의 대사를 직접 읽음 |
| 14 | 고객 취향 추론의 재미 | N/A | 대사만 보고 추천 이유를 설명 |
| 15 | LP 비교·선택의 재미 | N/A | 고민한 두 후보와 선택 근거 관찰 |
| 16 | 턴테이블 조작의 재미 | N/A | 각 부품의 입력·피드백을 반복 조작 |
| 17 | 음악 감상 경험 | N/A | 재생 중 손님을 보면서 실제 청취 |
| 18 | 고객 반응 및 보상감 | N/A | 자신의 선택 뒤 몸짓·말·BGM 확인 |
| 19 | 반복 플레이를 견디는 힘 | N/A | 중후반까지 반복 후 피로 시점 기록 |
| 20 | 다음 고객·다음 날에 대한 기대감 | N/A | 하루 마감 직후 기대와 계속할 의사 |
| 21 | 고객별 개성 | N/A | 이름표 없이도 여러 손님을 구별하는지 |
| 22 | 캐릭터 외형 및 애니메이션 | N/A | 실제 방문에서 걸음·대화·감상·반응의 연결 |
| 23 | 재방문 고객과 선택의 기억 | N/A | 내가 선택한 LP와 다음 방문 첫 대사를 대조 |
| 24 | 일주일간 스토리 진행 | N/A | 7일 동안 인물의 변화와 간격 경험 |
| 25 | 엔딩의 여운 | N/A | 마지막 추천부터 크레딧·타이틀까지 경험 |
| 26 | 음악과 스토리의 조화 | N/A | 이야기 전후 같은 곡이 어떻게 들리는지 |
| 27 | 오디오 품질 | N/A | 실제 출력 장치에서 음량·이음새·왜곡 청취 |
| 28 | 성능 및 화면 안정성 | N/A | 동일 빌드에서 입력 반응·끊김·화면 전환 |
| 29 | 버그와 진행 안정성 | N/A | 시작부터 재시작까지 정상 입력으로 통과 |
| 30 | 상용 인디게임 기준 마감 | N/A | 최종 Windows 빌드를 독립적으로 한 주 플레이 |

**평가 가능 0/30, 전체 평균 N/A.** 0개 점수의 평균은 정의되지 않는다. 29번의 컴파일 결함은 기술적으로 확인했으며, 진행 경험의 숫자로 환산하지 않았다.

**실제로 가장 재미있었던 장면과 가장 재미없었던 장면은 모두 N/A다.** 재시험 때 먼저 볼 두 장면은 분명하다. B가 두 번째로 와서 전번 음악의 움직이는 리듬과 낯선 소리를 떠올리는 첫 문장은 추천이 손님의 삶에 남았는지 판단할 기회다. 반대로 마지막 손님까지 재생 중에 같은 다섯 버튼을 보여 주는 구간은 반복 피로가 생기는지 가장 먼저 물을 장면이다. [B의 두 번째 방문][b2] · [J의 감상][jlisten]

## 4. 행동과 시간

두 시간축을 사용했다. `New Game`은 11월 30일 로그의 맵 이동 시작, `FLOW`는 엔진 상태 진입, `cycles.listening_to_result_seconds`는 자동 시험이 오디오 재생을 확인한 뒤 결과 위젯을 발견할 때까지의 월드 시간이다. 기기에서 실제 소리가 난 첫 순간은 녹음과 동기화되지 않았다. [일주일 원본 로그][weeklog] · [주행 JSON][week] · [오프닝 개별 로그][routelog]

| 요청 지표 | 이번 독립 플레이 | 과거 기술 계측 또는 측정 한계 |
|---|:---:|---|
| New Game 클릭 → 첫 이동 | N/A | 별도 오프닝 표본에서 맵 이동 시작 → 16.29cm 이동 후 캡처까지 2.679초. 자동 진행·캡처를 포함한 상한 표본이다. [오프닝 값][route] |
| 첫 손님과 대화 | N/A | 주행 로그의 맵 이동 시작 → Tutorial Dialogue 7.037초, Day1 A1 Dialogue 41.602초. 위치 보정 포함 |
| 첫 LP 확정 / 선반 체류 | N/A | 맵 이동 시작 → 첫 `FLOW: Turntable` 9.615초. Tutorial의 마지막 선반 상호작용 로그 → 확정 0.238초. 후보 화면 캡처 → 확정은 0.088초로 사람이 읽는 시간과 무관하다. |
| 턴테이블 각 단계 | N/A | 11월 30일 Tutorial의 LP 확정 → Listening 10.132초. 별도 11월 18일 표본에서 덮개·장착·RPM 몽타주가 처음 비활성이 된 표본은 각 동작 샘플 시작 후 2.14 / 2.23 / 2.13초, 톤암 이동률이 1에 닿은 첫 표본은 0.94초. RPM 메뉴 탐색·플레이 버튼 반응의 독립 시간은 없다. [기기별 샘플][motion] |
| 첫 음악 재생 / 감상 → 결과 | N/A | 맵 이동 시작 → 첫 Listening 로그 19.747초. JSON 17회 감상→결과 평균 **11.155초**, 중앙값 11.156초, 범위 11.133~11.201초, 합계 189.642초 |
| 일반 고객 한 명당 시간 | N/A | 16회 `FLOW: Dialogue` → 같은 방문 다음 `FLOW: Explore` 평균 **26.593초**. 입장 전 탐색과 실제 읽기·숙고를 포함한 고객당 시간은 미측정 |
| 반복 클릭 / 잘못된 입력 | N/A | 다섯 조작 단계 중 속도 메뉴 열기와 값 확정이 분리돼 정상 버튼 활성화가 6회다. 스크립트상 17×6=102회. 이 경로에서 넘긴 대사 행은 84개다. 마우스 클릭·오입력 횟수는 미측정 |
| 길 찾기·다음 행동 고민 / 재독 / 지루함 시작 | N/A | 관찰·자기보고 표본이 없어 횟수나 시작일을 추정하지 않았다. |
| Day별 전체 플레이 시간 | N/A | 아래 값은 하루의 첫 대화부터 마지막 고객의 Explore 복귀까지의 자동 로그 간격이다. 오프닝·영업 시작 전 대기·마감 전체의 실측은 아니다. |

| 날 | 방문 순서 | 첫 대화 → 마지막 Explore, 자동 경과 | 그날 감상 → 결과 합, 월드 시간 |
|---|---|---:|---:|
| Tutorial | 연습 1회 | 27.85초 | 11.14초 |
| Day1 | A1 → E1 | 55.91초 | 22.34초 |
| Day2 | B1 → C1 | 57.35초 | 22.29초 |
| Day3 | A2 → F1 → D1 | 88.53초 | 33.44초 |
| Day4 | B2 → C2 | 58.00초 | 22.28초 |
| Day5 | A3 → G1 | 57.91초 | 22.32초 |
| Day6 | B3 → D2 → H1 | 87.00초 | 33.51초 |
| Day7 | I1 → J1 | 57.40초 | 22.31초 |

재시험은 게임 창·실제 출력 음향을 함께 녹화하고 New Game 누른 프레임을 0초로 잡는다. 첫 자발적 이동, 첫 대화, 선반 열기/확정, 각 부품 조작, 소리의 첫 프레임, 결과·퇴장·영업 마감을 표시한다. 관찰자는 되돌아간 입력, 같은 안내 재독, 도움을 구한 장면, 처음 그만두고 싶어진 방문을 별도로 기록한다. 두 해상도는 같은 장면에서 비교하고, 첫 플레이의 숙달 효과를 해상도 차이로 해석하지 않는다.

## 5. 화면과 매장

| 장면 | 보관 렌더에서 읽히는 것 | 개선과 확인 방법 |
|---|---|---|
| 타이틀·첫 30초 | 따뜻한 펜던트 조명, 나무 서랍, 녹색 벽과 입구가 한 공간을 이룬다. 큰 제목과 ‘새 게임’은 찾기 쉽다. 첫 두 장면에 나오는 부모님의 부재와 메모가 점주의 역할을 짧게 정한다. | 첫 화면에서 진열장의 실제 표지 한 장을 읽을 크기로 두고, 메모 후 같은 진열장을 플레이 중 다시 찾게 한다. 초심자가 30초 후 자신의 역할을 말하는지 확인. [타이틀][title] · [첫날][pro1] · [메모][pro2] |
| 탐색·HUD | 왼쪽 위 `WASD · 이동`과 LP 미선택 알림은 작고 구체적이다. 이동 힌트 시점에는 점주 옆 큰 검은 직사각형이 매장 중심 시야를 상당히 차지한다. ‘먼저 LP를 고르세요’에는 어느 진열장인지 드러나지 않는다. | 첫 선반에 실물 슬리브와 가까이서만 보이는 행동 한 줄을 둔다. 카메라를 돌리며 목표가 가려지는지, LP 없이 기기에 간 플레이어가 돌아갈 수 있는지 시험. [첫 이동][hud] · [미선택 상태의 기기][emptytt] |
| 대화·결과 | 같은 위치의 ‘다음’은 반복 조작을 예측하게 한다. 대화창은 화면 하단 폭의 대부분을 차지한다. 결과에는 선택한 제목·등급·3/3 점수·설명·종료 버튼이 한 번에 나온다. | 손님 얼굴과 손을 남긴 낮은 종이색 자막, 화자명과 짧은 문장, 고정된 진행 위치를 쓴다. 결과 첫 줄에는 손님의 실제 반응을 두고 등급 수치의 시각적 비중을 낮춘다. [대화][a1] · [결과][result] |
| 선반·기기·엔딩의 일관성 | 타이틀과 엔딩은 매장 소품·따뜻한 글자색과 연결된다. 선반과 기기의 넓은 청회색 직사각형은 실물과 떨어져 있고 빈 공간이 크다. | 크림색 본문·갈색 잉크·앰버 초점을 공통으로 쓰고, 선반은 슬리브, 기기는 부품 옆 안내, 결과는 손님 쪽으로 위치를 옮긴다. 한글 줄바꿈, 대비, 색 이외의 선택 테두리, 키보드 포커스와 Esc 복귀를 720p·1080p에서 확인. [선반][lp720] · [기기][lid] · [크레딧][credits] |
| 마감·엔딩 | 마지막 실제 추천 LP를 제목으로 보여주고 시선을 기기로 돌리는 구성은 가게와 일주일을 연결한다. 조명이 낮아진 가게가 크레딧 뒤에도 보인다. | 마지막 LP를 두 종류 이상 선택한 주행에서 제목·재생곡을 대조하고, 타이틀 복귀 후 소리·HUD 잔류를 확인한다. 엔딩 분량 확대는 후순위다. [마지막 LP][endingweek] · [마지막 크레딧 장][lastcredit] |

## 6. LP 카탈로그와 추론

`DT_RecordCatalogue`의 행은 여섯 개다. 현재 필드는 ID·제목·아티스트·장르·분위기·에너지·테마·커버·오디오다. 독립된 소개문이나 LP별 필수 RPM 필드는 없다. 아래 표는 개발자용 데이터 대조표다. 플레이어 화면에 그대로 노출할 정답표로 사용하지 않는다. [현재 카탈로그][catalog] · [원본 세 행의 속성][sixcontract] · [추가 세 행][expansion] · [여섯 오디오의 길이][audio6]

| ID | 제목 / 아티스트 | 장르 · 분위기 · 테마 | 에너지 | 길이 | 커버의 실제 사용 |
|---|---|---|---|---:|---|
| RS001 | 비 갠 오후 / 창가의 세 사람 | 재즈 · 조용함 · 익숙한 형식 | 낮음 | 32.88초 | 참조 없음, 글자만 표시 |
| RS002 | 새벽의 찻집 / 유월의 등불 | 재즈 · 조용함 · 함께 듣는 분위기 | 낮음 | 31.30초 | 참조 없음, 글자만 표시 |
| RS003 | 네온 질주 / 신호등 오락실 | 전자음악 · 들뜸 · 새로운 질감 | 높음 | 29.54초 | 참조 없음, 글자만 표시 |
| RS004 | 빛의 잔결 / 느린 회로 | 전자음악 · 조용함 · 새로운 질감 | 낮음 | 28.67초 | `T_RS004_Cover`, [B2 카드][lpB] |
| RS005 | 마주 놓은 의자 / 나무결 셋 | 포크 · 조용함 · 함께 듣는 분위기 | 낮음 | 29.27초 | `T_RS005_Cover`, [C1 카드][lpC] |
| RS006 | 남겨 둔 쉼표 / 작은 방 실내악 | 클래식 · 조용함 · 생각할 여백 | 낮음 | 31.00초 | `T_RS006_Cover`, [D1 카드][lpD] |

**선택 가능 범위.** #23의 자동 주행에서는 여섯 ID가 모두 선택되어 같은 ID의 음원이 결과 BGM으로 넘어갔다. 한 방문에는 후보가 정확히 3장이다. 튜토리얼·A의 세 방문·E는 001/002/003, B2·B3는 003/004/002, D1·D2는 001/006/003 등으로 제한된다. ID 중복·오류나 음원 누락 때 선택을 막는 기존 계약이 있다. 17번 열린 선반의 51개 카드 자리 중 커버 참조가 있는 자리는 **11개**였다. 현재 HEAD에서 여섯 음반의 수동 선택 성공 여부는 미검증이다. [실제 방문별 카드·선택·오디오][week] · [방문 설정][expansion] · [커버 표시 연결][covercode]

**읽고 추론하는 경험.** ‘첫 개인 영상을 공개했는데 남의 의견에 흔들린다’거나 ‘친구에게 엽서를 쓰고 싶다’는 말에는 해석할 여지가 있다. 하지만 카드마다 장르·분위기·테마를 같은 순서로 표시하고 결과에서 일치 개수를 알려준다. 특히 첫 두 재즈 음반은 화면에서 마지막 문구만 달라 보인다. 제목과 음색을 비교할 동기가 약해질 가능성이 있다. 같은 선택 안내는 선반을 열 때마다 상단에 한 번 나타나고, 카드마다 반복되는 것은 속성 배열이다. 현재 선반에는 직전 손님의 실제 문장과 미리 듣기 버튼이 보이지 않는다. #23 기준 추천 점수는 Mood·Genre·Theme 일치당 1점으로 선택 시 계산했고, 3점은 BEST, 2점은 GOOD, 0~1점은 POOR였다. 현재 #24의 점수 통지 오류가 복구되기 전에는 같은 판정이 화면에 도착한다고 가정할 수 없다. [B의 대사][bdata] · [튜토리얼 선반][lp720] · [결과][result]

**해상도.** 원본 1280×720·1920×1080에서 튜토리얼 세 제목과 두 줄 캡션은 모두 판독 가능했고 잘림은 보이지 않았다. 프로파일용 화면 가장자리의 디버그 글자는 계측 오버레이다. 두 해상도 모두 첫 세 카드는 패널 윗부분에 몰려 있다. 720p에서는 세 번째 카드 아래 약 289px가 비고, 그림 있는 B2 카드만 다른 두 줄보다 높다. 플레이 거리에서의 가독성·포커스 식별·모든 방문의 1080p 줄바꿈은 직접 시험할 항목이다. [720p 원본][lp720] · [1080p 원본][lp1080] · [혼합 커버 사례][lpB]

**제안하는 선반.** 상단에는 승인 대사에서 손님이 실제로 한 요청 한 줄을 남긴다. 왼쪽 3열×2행에는 6개 슬리브를 놓고 제목을 유지한다. 오른쪽에는 현재 골라 본 LP의 확대 표지, 아티스트, 장르와 짧은 청취 묘사 한 줄을 둔다. 하단 ‘미리 듣기’와 ‘이 음반 추천’은 탐색과 확정을 분리한다. RS001~003의 표지 3장을 먼저 채워야 첫 선반부터 이 방식이 성립한다. 미리 듣기는 비슷한 두 재즈를 귀로 구별할 수 있어 가치가 있다. 현재 데이터에 없는 묘사는 편집 승인을 받은 짧은 문장으로 마련한다.

첫 구현에서는 **여섯 장을 둘러보고, 이번 방문의 세 후보만 추천**할 수 있게 한다. 상세에 ‘둘러보기’와 ‘이번에 꺼낸 음반’을 명시하고 나머지 셋에서는 확정만 비활성화한다. 취향 적중 여부를 색·점수로 미리 표시하지 않는다. 여섯 장 모두를 확정할 수 있게 하는 변경은 방문별 밸런스 변경이므로 16×6 조합의 결과와 재방문 대사를 검토한 다음 결정한다. 미리 듣기는 짧은 한 구간, 한 음원만 사용하고 선반 닫기·확정 시 종료한다. 듣기만 해도 추천·History·턴테이블 상태가 바뀌면 실패다.

## 7. 턴테이블과 함께 듣기

현재 develop과 팀원 브랜치의 **실제 LFS 바이너리**를 비교했다. 내려받은 기능 브랜치 파일은 커밋의 LFS SHA-256과 대조한 뒤 이름·컴포넌트 참조를 읽었다. 같은 `BP_Turntable`의 SHA 앞 12자는 develop `faf10e24927a`, 기능 브랜치 `3482fb13cb67`이다. 이 비교는 구현 단서의 출처다. 두 버전 모두 이번 세션의 손맛·클릭 정확도·카메라 멀미 비교는 **N/A**다. [develop 액터][prodtt] · [팀원 액터][newtt] · [팀원 컨트롤러][newpc] · [팀원 Skip 위젯][newlisten]

| 기능 | develop의 기존 경로와 11월 30일 화면 | 신규 브랜치에서 확인한 구현 단서 |
|---|---|---|
| 물리 부품 클릭 | 분리 메시와 손동작이 있다. 당시 입력은 우측 UMG 버튼. 현재 컨트롤러에서 신규 부품 히트 경로는 찾지 못했다. | 마우스 왼쪽 버튼 → `GetHitResultUnderCursorByChannel`, 히트 컴포넌트와 부품명. LP 놓기 위젯도 있어 전 단계가 직접 클릭이라고 단정하지 않는다. |
| 1인칭 전용 카메라 | 기존 작업 카메라는 점주의 전신과 기기를 함께 본다. [덮개 화면][lid] | `TurntableCamera`·`RPMCamera`, RPM 시점 진입/복귀. 닫힌 덮개·각도별 가림과 실제 1인칭 전용 구도는 실기 확인 필요 |
| RPM 노브 | `BTN_SelectRPM` 뒤 33/45/78 중 하나를 고른다. 기존 추천 규칙은 고객과 음반의 세 속성을 비교한다. RPM이 등급 조건이라는 근거는 없다. | `IsDraggingRPMKnob`, `SetRPMKnobAngle`, `TL_RPMSnap`. 드래그·스냅 단서는 있으나 감도나 각 속도의 지각 차이는 미확인 |
| 톤암 이동 | `BTN_MoveTonearm`, 점주와 바늘 동작, 접촉 준비 및 복귀. [톤암 단계][arm] | 컨트롤러의 `MoveTonearm`, 액터의 `StartMoveTonearmAnimation`·`TL_MoveTonearm`. 연속 자유 드래그까지는 입증되지 않았다. |
| 실물 재생 버튼 | `BTN_Play`로 시작한다. | `PlayButton`·`PressPlayButton`·`TL_PlayButtonPress` |
| 감상 카메라 | 기존 액터에도 `ListeningCamera` 이름이 있다. 보관된 감상 첫 화면에는 점주와 조작 패널이 보이고 손님 얼굴은 없다. [감상 화면][listen] | `ListeningCamera`·`TL_ListeningCameraMove`와 전용 감상 위젯 |
| Skip | 기존 기기 위젯에는 신규 `Btn_Skip` 경로가 없다. 엔딩의 건너뛰기는 다른 기능이다. | `WBP_Listening.Btn_Skip`, `OnClicked`, `BeginTonearmReturn` |
| Fade In / Out | 턴테이블과 매장 BGM 양쪽에 페이드가 이미 있다. | `PlaybackAudio`·`FadeIn`·`FadeOut`·`StartPlaybackEnding`. 청취 음량과 실제 페이드 품질은 미확인 |

**통합 판단. 신규 물리 조작 세트는 develop에 미병합이고 실제 사용 성공은 미확인이다.** 신규 부품 입력과 카메라를 이식할 근거가 있다. 통째 교체할 경우 현재 선반의 `CandidateRecordIDs`·`RecordCatalogue`·`RecordSelected`, 기기의 `BeginOwnerAlignment`·`OwnerContactReady`·`FinishStoreBGMStop` 계약을 잃을 위험이 크다. 신규 선반·기기의 해당 이름을 대조했고 `WBP_Listening`·`WBP_RPMControl`은 develop 트리에 없다. 현재 맵·선택 소유권을 유지한 채 부품 히트를 기존 단계 함수로 전달하는 것이 작업량이 작다. 노브에는 짧은 초점 표시와 33/45/78 눈금을 주고, 바늘 접촉·버튼 눌림·소리 시작 순서를 보이게 한다. 작업 중 이중 입력을 막고, 취소 가능한 단계의 Esc는 선택 LP·커서·이동·시점을 복구해야 한다. [기능 브랜치 변경 범위][ttcompare] · [정면·측면·막힌 접근의 기존 검사][approach]

| 감상 구조 | 얻는 경험 | 구현 비용과 실패 조건 |
|---|---|---|
| A. 8~10초 뒤 결과, 매장에 같은 곡 유지 | 다음 손님까지 템포를 유지한다. 기존 10초 감상창과 결과 경로를 쓸 수 있다. | 매번 첫 구절에서 끊길 수 있다. 현재는 결과 때 같은 곡을 **0초부터** 다시 틀어 이어듣기와 다르다. |
| B. 곡 끝까지 감상, Skip으로 종료 | 28.67~32.88초 길이의 곡을 온전히 듣거나 원할 때 나오게 한다. | 17회 모두 끝까지 들으면 곡 길이만 회당 약 19~23초 더 필요하다. Skip·곡 종료·기존 10초 타이머가 같은 결과를 여러 번 호출할 수 있다. |

**기본값은 A의 10초, 명시적으로 ‘끝까지 듣기’를 고르면 그 방문만 B**를 권한다. 감상 시작 시 조작 목록을 접고 손님과 LP를 한 화면에 둔다. 전체 감상 중에는 ‘감상 마치기’를 제공한다. 짧게 듣기·Skip·자연 종료가 모두 하나의 종료 요청을 통과해 톤암 복귀 → 승인된 Result → 방문 이력 기록(일반 손님 1건, 튜토리얼 0건) → 같은 RecordID 매장 BGM 순서로 가야 한다. 기존 `OnPlaybackStarted`/`OnTurntableCompleted` 통지를 유지한다. 전체 감상을 선택했을 때 기존 10초 타이머만 해제하고 종료 처리는 중복을 무시한다.

기존 Handoff는 감상 페이드인 0.8초, 출력 페이드아웃 0.45초와 톤암 복귀 약 1.2초를 거쳐 Result에서 같은 곡을 음량 배율 0.18로 0.5초간 올린다. Continue는 재시작하지 않고, 다음 LP 선택 때 이전 BGM을 0.6초에 걸쳐 내린다. 바늘을 빨리 내려도 새 재생 직전 이전 오디오 정리가 보장돼야 한다. 위치 연속 재생은 별도 구현이므로 이번 마감에는 기존 재시작을 유지하고, 시작 구절 반복이 거슬리는지 헤드폰으로 확인한다. [Audio Handoff 계약][handoff] · [과거 실제 오디오 컴포넌트 검증][prof720]

## 8. 고객, 재방문과 일주일

**기억은 이미 게임 규칙에 있다.** #23 주행의 일반 방문 16개는 `CustomerID / VisitNumber / Day / RecordID / Score / Result`를 남겼다. 튜토리얼은 제외되고 New Game에서 비워졌다. A2·B2·C2·D2는 1차 방문을, A3·B3는 1·2차 방문을 참조하는 정의를 갖는다. 과거 화면에서는 A2가 이전 추천을 무난하게 받아들였음을, B2가 리듬과 질감을 기억함을 실제 문장으로 보여준다. 등급에 따른 문장 분기는 확인되지만 모든 재방문이 정확한 LP 제목을 말하는 구조는 확인되지 않았다. #24 이후 이 분기의 실행은 P0 복구 검증 대상이다. [기억 규칙][history] · [방문 정의 스냅샷][visitdefs] · [A2][a2] · [B2][b2]

| 손님 · 방문일 | 기존 대사에서 구분되는 상황 | 기존 방문 안에서 달라질 한 가지 |
|---|---|---|
| Tutorial · 영업 전 | 연습 손님, 5행, 추천 업무 학습 | 기기·선반 위치를 한 번만 안내하고 결과는 ‘연습 한 장’으로 마친다. |
| A · 1 / 3 / 5일 | 중년 손님. 젊은 사람과 말이 어긋나고, 다시 이야기할 준비를 한다. | 두 번째 방문은 전번 LP 한 장, 세 번째는 두 방문 사이 달라진 말로 시작한다. |
| B · 2 / 4 / 6일 | 영상 작업자. 첫 장면 결정, 공개 뒤 의견, 자기 속도로 수정하는 흐름 | 첫 방문은 움직이는 리듬, 재방문은 같은 취향 속 달라진 필요를 말과 몸짓으로 보여준다. |
| C · 2 / 4일 | 공방 강사. 큰 탁자를 준비했다가 작은 모임으로 바꾼다. | 두 번째에는 ‘두세 명’이라는 규모 변화를 앞에 두고 이전 추천 제목을 한 번만 언급한다. |
| D · 3 / 6일 | 주간 근무로 바뀐 시설관리 기사. 퇴근 뒤 혼자 앉을 시간을 마련한다. | 말 사이의 쉼과 감상 표정에 시간을 주고 설명 한 줄을 줄인다. |
| E · 1일 | 교대가 끝난 카페 직원이 친구를 기다린다. | A 다음에는 동행을 기다리는 손님의 시선으로 바꿔 첫날의 두 추천 목적을 구별한다. |
| F · 3일 | 비를 피하고 다음 버스를 기다리는 대학생 | 비 오는 창가와 반복 리듬에 반응하는 동작을 같은 화면에 둔다. |
| G · 5일 | 외근을 마친 수리 기사가 먼 친구에게 엽서를 쓰려 한다. | 엽서 쓸 자리를 바라보는 도입으로, E와 다른 ‘누군가와 함께’의 이유를 살린다. |
| H · 6일 | 낱말퍼즐 한 칸을 남긴 동네 손님 | 답을 서두르지 않는 인물답게 결과 첫 반응을 짧은 고개 끄덕임으로 둔다. |
| I · 7일 | 수영을 마친 손님이 여유가 있으면서 낯선 소리를 찾는다. | 마지막 날 첫 감상은 숨을 고르는 리듬을 보여준다. |
| J · 7일 | 장을 일찍 마친 손님이 익숙한 선율을 원한다. | 실제 마지막 LP의 제목과 소리를 마감 장면으로 가져가는 기존 연결을 보존한다. |

표의 오른쪽은 제안이다. 첫날부터 새 이야기를 추가할 필요는 없다. A2·B2의 대안 분기부터 서로 다른 LP로 두 번 플레이해 과거 선택이 느껴지는지 확인한다. 영업 마감에는 기존 방문에서 나온 물건이나 손님 말 한 줄을 두고 다음 날의 날씨·가게 조명으로 넘긴다. 다음 날 기대감은 직접 설문하기 전까지 미확인이다. [A 원문][adata] · [B 원문][bdata] · [C·D 원문][cddata] · [E~H 원문][ehdata] · [I·J 원문][ijdata]

**튜토리얼과 Day1의 중복.** 과거 Tutorial과 A1은 같은 3장, 같은 후보 순서, 같은 목표 속성 세 개를 사용했다. 해당 주행에서 실제 자동 선택은 서로 다른 음반이었다. 즉 동일 곡이 강제된다는 관측은 없다. 체험 설계에서는 튜토리얼의 목적을 ‘음반을 찾아 틀 수 있다’에 두고, A1에서 처음으로 ‘이 사람에게 왜 이 곡인가’를 묻는 것이 좋다. 평가 공식과 LP 데이터는 보존할 수 있다. [두 방문의 프로필·후보·선택][week]

**캐릭터 통합 상태.** #25에는 C02·C03의 메시·스켈레톤·애니메이션 BP와 인물별 몽타주 5개씩이 있다. 검증 포즈 시트와 별도 Entry 맵 시험도 있다. 현재 활성 A~J의 `DA_Visit_*` 16개는 **모두 `BP_Customer01`을 참조**한다. 11월 30일 17회 감상에서도 `SKEL_C01 / AM_ListeningToMusic`이 반복됐고 결과 연기는 기쁨 14회, 끄덕임 2회, 화남 1회였다. 이 분포는 지정 선택에 따른 표본이다. C02/C03을 배정할 때는 C01로 직접 캐스팅하는 Talking 시작·종료 두 곳을 공통 고객 호출로 연결하고, 한 인물의 여러 방문에 같은 외형을 유지한다. C02의 POOR 손·소매 접촉은 결과 카메라 거리에서 확인한다. [방문 자산][schedule] · [당시 자동 주행][week] · [#25 검증 범위][charreport] · [C02 포즈][c02] · [C03 포즈][c03]

## 9. 수업 LLM을 적용할 수 있는 범위

사용자가 알려준 `D:/univ/3-1/GameEngine`에서 **Practice 11 강의 PDF 56쪽**을 확인했다. 자료가 가리키는 프로젝트는 `Practice11Lab.uproject`, 예제 NPC는 `BP_Partner`다. 해당 폴더에서 제공 프로젝트나 그 소스 압축본은 찾지 못했다. RecordShop의 `.uproject`는 UE 5.8의 ModelingToolsEditorMode(에디터용)·GameplayStateTree를 명시한다. 확인한 Config·Scripts·문서에는 이 실습의 API 호출 구현이 없고, 키 발급·라이브 연결·왕복 성공은 검증하지 않았다. [수업 자료][lesson] · [RecordShop 프로젝트 설정][uproject]

| 수업의 실제 구조 | RecordShop에 재사용할 부분 |
|---|---|
| 13~14, 17~25쪽. `HttpBlueprint`와 `Json Blueprint Utilities`, 비동기 POST, `choices[].message.content`에서 답을 꺼낸다. 25쪽의 5~30초는 실습에서 제시한 대기 예시다. | 소형 데모에도 비동기 요청/완료 분리를 쓸 수 있다. 게임 클라이언트는 팀 소유 중계 서버에 최소 사실만 보내고, 공급자 키는 서버 환경 변수나 비밀 저장소에서 가져온다. |
| 28~35쪽. `BuildObservation`이 거리·주변 장소·말을 묶고 `ParseReply`가 `say / action / target`을 추출한다. `ApplyDecision`에서 허용 행동과 목적지를 검사한다. | 관찰 입력을 이번 방문 ID, 선택 LP, 확정 등급, 승인된 성격·상황 ID, 같은 손님의 이전 실제 LP 기록으로 교체한다. 허용된 표현만 UI와 기존 반응에 전달한다. |
| 37~48, 53쪽. Blackboard에 행동·대상을 쓰고 Behavior Tree가 Follow / GoTo / Wait를 수행한다. 16쪽 예제는 개인 키를 SaveGame에 저장한다. | 매장에서는 기존 고객 이동과 GameFlow가 행동을 소유한다. 외부 응답에는 이동·점수·타이머 명령을 허용하지 않는다. 배포본·BP 기본값·SaveGame·로그에 운영 키가 들어가지 않도록 중계한다. |

**우선순위와 연결 지점**

1. **결과 반응.** 선곡 직후 규칙 점수가 준비되면 표현 후보를 비동기로 요청할 수 있다. `HandleTurntableCompleted`가 실제 Result를 승인한 시점에만 표시한다. 이미 확정한 등급과 기존 애니메이션은 그대로 사용한다.
2. **재방문 기억.** GameFlow가 가진 같은 손님의 과거 History에서 LP를 조회한다. LP 제목은 게임이 채우고, LLM은 승인된 ‘기억을 꺼내는 말투’ 후보 중에서 고른다. 기록이 없으면 기존 NO_MEMORY 대사를 쓴다.
3. **성격별 변주.** A의 높임말과 B의 자기수정 같은 승인된 말투 예시를 방문별로 제한한다. 마감까지는 결과 한 문장만 실험한다. 자유 서술로 새로운 가족관계·사건·감정을 만들어내는 방식은 승인 원문과 충돌하기 쉽다.
4. **하루 마감 회고.** 이번 날 확정된 방문만 요약하는 선택 기능이다. 미구현 상태이며 이번 제출의 필수 경로에서 제외한다.

**응답 계약 후보.** 기존 대사를 즉시 표시 가능한 상태로 유지한다. 요청 전에 세션·방문·RecordID·등급·입력 길이와 이전 기록의 소유 손님을 검사한다. 서버는 이번 방문·등급에 허용된 `line_id`와 `reaction` 목록만 전달한다. 응답 JSON Schema는 객체 하나, 두 필드 필수, 각각 요청별 `enum`, `additionalProperties: false`로 제한한다. 예를 들어 이미 GOOD으로 판정된 장면에는 그 장면의 승인 대사 ID와 GOOD에 허용된 끄덕임만 올 수 있다. 임의 텍스트·새 LP·새 행동은 로컬 검사를 통과하지 못한다. 표정 재생은 기존 Result의 1회 처리 경로를 쓴다.

각 요청에 세션/방문/LP 일련번호를 붙인다. **화면은 답을 기다리지 않는다.** 제안값으로 요청 2초 뒤 취소, Result가 열릴 때까지 준비된 유효 응답만 사용한다. 401·429·5xx·타임아웃·잘못된 JSON·중복 응답·이미 떠난 고객·타이틀 복귀는 기존 승인 대사로 끝난다. 늦은 답으로 읽던 문장을 바꾸지 않는다. 같은 키의 검증된 후보는 재사용하고 플레이 경로에서는 자동 재시도하지 않는다. 네트워크를 끄고도 16건의 History, 엔딩 1회, 재시작을 통과해야 한다.

**비용·일정.** 실습 모델 `k-exaone_v2.5`는 LG AI연구원이 2026년 11월 9일 무료 API로 공개했다. 12월 2일 확인 기준 이 조건에서 API 사용료 예상은 **0원**이다. 중계 서버 운영비와 팀 개발시간은 별도이며 계정별 할당량은 조회하지 않았다. 일반 고객당 결과 1회면 완주 16요청, 7일 회고까지 켜면 최대 23요청이다. 예산 가정이 요청당 입력 400 / 생성 상한 256토큰이면 결과만 켠 한 판은 약 6,400 / 최대 4,096토큰이다. 출력 상한에는 모델의 추론도 포함된다. 429와 키 만료를 정상 실패 경로로 다룬다. 기존 중계·비밀 보관이 있으면 결과 한 문장 시범과 실패 시험 0.5~1인일, 처음부터 중계·배포·검증까지 하면 1~2인일 추정이다. 금요일 핵심 게임이 안정된 경우에만 별도 시범을 진행한다. [LG 무료 공개 공지][price] · [모델 규격][model] · [호출 한도][limits] · [공식 키 보관 지침][auth]

## 10. 결함과 개선 우선순위

공수는 기존 자산과 담당자를 활용할 때의 **인시** 추정이다. 동일 원인을 공유하는 작업은 중복 합산하지 않는다. ‘과거 화면’은 #23 계열 증거, ‘현재 정적’은 최종 HEAD의 자산·참조 대조, ‘실행 로그’는 이번 #24 복사본 맵 로드를 뜻한다. 영향은 플레이어에게 예상되는 결과이며 직접 관찰한 불편은 이번에 측정되지 않았다.

| 순위 / 등급 | 문제 장면과 근거 | 플레이어 영향 | 작은 수정안 · 추정 | 충돌 위험 | 수정 후 통과 기준 |
|---|---|---|---|---|---|
| 1 · P0 | 기본 맵 로드에서 프로필 핀, 대사 함수 3개, 점수 디스패처 오류. 1절 실행 로그와 [#24 변경][diff24] | 고객 요청부터 점수·결과까지 정상 진행을 보장할 수 없다. | #23의 함수·디스패처 계약을 #24 데이터와 병합하고 Make/Break를 새 필드에 다시 연결. 4~8h | 새 대사 소실, 잘못된 등급, 중복 Result | 기본 맵·의존 BP 컴파일 오류 0, 깨끗한 Cook, Tutorial→A1 수동 선곡·결과 확인. 방문 이력은 Tutorial 종료 후 0건, A1 종료 후 1건 |
| 2 · P0 복구 검증 | Day1 A1 정의의 이전 다섯 행 키가 현재 루트 표에 없다. [방문 정의][a1asset] · [루트 대화표][dtroot] | 첫 실제 손님의 승인 대사·추론 단서가 달라지거나 누락될 위험 | 새 표 내용을 보전하고 승인 다섯 행과 순서 매핑, 나머지 방문 키·구조체도 대조. 1~3h | Mood 대체 경로가 다른 사람 대사를 섞음 | A1 지정 5행 순서와 화자, A2/B2 실제 이전 등급 분기. 16개 방문의 행·프로필 모두 유효 |
| 3 · P1 | 튜토리얼과 J의 감상 첫 프레임에 5버튼·시작 안내가 남고 손님이 보이지 않음. [튜토리얼][listen] · [J][jlisten] | 17회 반복할 때 레코드를 함께 듣는 장면이 조작 안내로 가려진다. | 현재 경로에서 감상 패널 접기, 손님+LP 구도, 기본 10초. 검증 뒤 물리 버튼·RPM 입력만 이식. 4~6h, 이식 추가 4~8h | 입력 소유권, 접근 충돌, 이중 완료, BGM 겹침 | 정상·빠른 연타·취소·Skip·자연 종료, 결과 1회, 음원 1개, 이동·포커스 복구 |
| 4 · P1 | 첫 선반에 커버 0/3, 17회 표시 중 11/51자리만 커버, 고객 요청이 화면에 없음. [첫 선반][lp720] · [B2][lpB] | 비슷한 두 재즈의 차이를 속성 문구에서만 찾기 쉽다. | 원본 3장 표지, 실제 요청 인용, 슬리브와 상세 분리. 4~8h + 표지 2~4h | 후보 3장 검증, 실수 확정, 오디오 프리뷰 잔류 | 두 해상도·키보드에서 6장 열람/현 후보만 확정, 닫기 복귀, 선택 1회, 점수 동일 |
| 5 · P1 | 서로 다른 A2·B2가 같은 얼굴·위치, #25 뒤에도 활성 방문 16개 모두 C01. [A2][a2] · [B2][b2] · [신규 모델 시험][charreport] | 단골을 외형으로 알아보고 자기 추천을 떠올릴 단서가 약하다. | 공통 Talking 호출 및 C02/C03를 우선 두 인물에 일관 배정, 재방문 첫 줄에 이전 LP를 조건부 삽입. 4~8h | 스켈레톤·몽타주·퇴장·잘못된 기억 | 두 인물의 첫/재방문에서 같은 모델, 대화·감상·3단계 결과와 퇴장, 실제 LP만 언급 |
| 6 · P1 | Tutorial/A1 후보·취향이 같고, Result에서 점수 문구가 인물 반응과 경쟁. [주행][week] · [결과][result] | 첫 실제 영업이 연습의 재시험처럼 보일 수 있다. | 연습 힌트 1회, 첫 손님은 이야기·반응 먼저, 결과 숫자는 보조. 2~4h | 승인 문구 훼손, 연습 결과가 일반 History에 섞일 위험 | Tutorial 기록 0, A1 기록 1, 두 방문의 목적을 초심자가 구별 |
| 7 · P1 · 배포 증거 | 가장 최근 패키지가 #24·#25 이전. 이번 세션 제어 승인 거절. [패키지][package] | 제출본과 시연본이 달라 진행 회귀를 놓칠 수 있다. | P0 복구 후 같은 SHA로 패키지 생성, 독립 완주·소리 포함 녹화. 3~5h + 테스터 시간 | 이전 빌드·자동 주행 결과 혼입 | 패키지·HEAD 대응 기록, 정상 입력 7일→엔딩→타이틀, 새 게임 초기화, 영상과 측정표 |
| 8 · P2 | 첫 이동 시 검은 전경 소품, LP 미선택 안내에 진열장 위치 단서가 적음. [이동][hud] · [빈 기기][emptytt] | 선반보다 장애물에 먼저 시선이 갈 가능성 | 카메라 시작선·소품 위치 점검, 선반에 표지/근접 안내. 1~3h | 카메라 충돌, 도달 경로·기존 작업점 훼손 | 새 플레이어가 설명 없이 첫 선반 발견, 정면·측면 접근·Esc 성공 |
| 9 · P2 | 대화·기기·결과의 짙은 패널과 여백, C02 POOR 포즈에 손·소매 접촉. [톤암][arm] · [결과][result] · [C02 접촉][sleeve] | 표정과 제스처의 전달력이 약해질 수 있다. | 공통 종이색·활자·여백 적용, 결과 카메라에서 보이는 접촉만 보정. 2~4h | 긴 한글 잘림, 읽기 대비, 리타기팅 자세 | 720/1080 긴 문구·모든 결과에서 얼굴/손/진행 버튼 확인 |
| 10 · P2 | 11월 30일 긴 주행에서 오디오 언더런 1건. PIE 프로파일은 프레임 시간 p95 28.35/28.87ms, 최대 496/612ms(720p/1080p). [원시 로그][weeklog] · [프로파일][perf] | 결과 전환에서 소리나 화면이 끊길 위험. 당시 실제 청취 불편은 미측정 | 패키징을 동시에 돌리지 않고 같은 전환을 반복 청취·계측, 재현될 때 원인 수정. 1~3h 조사 | 버퍼 증가 시 지연, 해상도 하향 시 화질 | 단독 패키지의 통계·장치 경고·녹음 시각을 대조하고 입력 끊김 확인 |
| 11 · P3 | 같은 음색의 후보를 정지 화면에서만 비교. 전체 감상·대화 변주는 아직 적용 범위 밖. [선반][lp1080] · [감상][listen] | 음악으로 고르는 기회와 자발적으로 오래 듣는 선택이 적다. | 짧은 미리 듣기 2~4h, 선택적 전체 감상 2~4h. LLM 시범은 9절 조건 적용 | 프리뷰/BGM 중첩, 늦은 API 응답, 마감 지연 | 프리뷰·Skip·실패·오프라인 모두 기존 결과와 History 동일 |

언더런의 정확한 시점은 11월 30일 06:39:05.008 UTC다. 이 로그에서 튜토리얼 Result는 06:38:31.757, **Day1 A1 Result는 06:39:04.638**이다. 경고는 A1 Result 약 0.370초 뒤였다. 짧은 해상도별 프로파일에서는 언더런 0건이었고 장시간 실행 때는 패키징이 동시에 진행됐다. 원인과 플레이어가 들은 소리는 특정할 수 없다. [당시 원시 로그][weeklog] · [성능 계측][perf]

## 11. 12월 6일까지의 개발 계획

통합 개발 1명, UI/아트 1명, 별도 플레이테스터 1명을 확보한다는 계획상 가정이다. 실제 인력이 더 적으면 새 기능 범위를 먼저 줄인다. 날짜·시각은 KST다.

| 일정 · Phase | 실행 범위와 선후 관계 | 종료 조건 / 일정이 밀릴 때 |
|---|---|---|
| 12/2 수 오후 · Phase 1 Core Gameplay / Turntable | #24의 대화·구조체·점수 계약과 A1 행 매핑 복구부터. 보호할 #24 신규 데이터 목록 확보. 기존 5단계 입력으로 Tutorial·A1·E1 실행. UI 담당은 표지부터 준비 | 깨끗한 맵 컴파일과 실제 선곡→Result→다음 손님. 여기서 막히면 신규 턴테이블·LLM 착수 보류 |
| 12/3 목 · Phase 1, Phase 2 Full UI/UX | 기기 감상 중 메뉴 제거와 손님 구도 선행. 기능 브랜치에서 한 부품 클릭→기존 함수→기존 결과까지 작은 단위로 검증. 병행해 LP 선반 6장 열람/3장 추천, 상단 실제 요청과 공통 서체 적용 | 720/1080 선반·결과, 취소·재접근·무중첩. 금요일 정오까지 물리 입력이 안정되지 않으면 기존 버튼을 쓰는 개선된 감상 장면으로 동결 |
| 12/4 금 오전 · Phase 3 Customer Experience / Narrative | C02/C03 공통 Talking, 한 인물의 전 방문에 동일 모델. A2·B2에 실제 이전 LP로 대사 확인. Day3·Day6의 3연속 방문을 집중 시험 | 적어도 두 구별되는 손님, 재방문 기억과 정상 퇴장. 새 소품·새 방문 수는 확대하지 않음 |
| 12/4 금 오후 · Phase 5 Environment / Camera / Audio | 가려지는 첫 선반, 손님 얼굴과 기기 위치, 감상→Result→다음 LP의 음량·전환 보정. 정상 볼륨 헤드폰과 스피커로 비교 | 기기·손님 프레임, 단독 패키지에서 끊김 재현 판정. 전면 환경 리모델링 제외 |
| 12/4 금 조건부 · Phase 4 LLM NPC | 위 루프가 오프라인에서도 통과하고 키 중계가 준비된 경우에만 결과 한 문장 시범. 실패·지연·중복 응답 확인 | 준비가 부족하면 승인 대사 버전으로 제출. 일일 회고·자유 채팅은 후속 범위 |
| 12/5 토 오전 · Phase 6 Independent Playtest / Regression | 금요일 후보 빌드로 초심자가 정답을 모른 채 7일 완주. 정상 입력 녹화·타임스탬프와 A/B 기억을 확인. 별도 회귀에서 잘못된 후보·막힌 접근·Skip/곡 끝 경합·새 게임 검사 | **토요일 12:00 기능 동결**. 이후 출시를 막는 회귀만 수정하고 같은 경로 재시험. 체험 표본과 기술 결과를 따로 서명 |
| 12/5 토 오후~12/6 일 · Phase 7 Final Package / Presentation Evidence | 깨끗한 Windows Cook·Stage·Archive, 정확한 커밋과 패키지 해시 기록. 편집기 없는 환경에서 시작→Day7→엔딩→타이틀→새 게임. 실제 음악이 담긴 연속 원본과 시연용 짧은 발췌 확보 | 일요일은 패키지·입력·음향·폰트·복귀와 제출 자료 확인에 예약. 한 주를 완주하지 못한 후보에 10점 또는 완료 표기를 부여하지 않는다. |

### 최우선 구현 작업 TOP 5

1. **매장 맵의 GameFlow 컴파일을 복구한다.** 점수 디스패처·방문 대사 함수·프로필 핀을 함께 고쳐 첫 추천을 끝낼 수 있게 한다.
2. **A1의 다섯 행과 16개 방문의 데이터 연결을 검증한다.** #24의 새 대사를 보존하면서 정상 키와 순서를 복구하고, 다른 실제 선택이 재방문에 반영되는지 확인한다.
3. **재생 순간에 손님을 보이게 한다.** 조작 패널을 접고 기존 10초·단일 Result·BGM을 먼저 살린다. 물리 입력은 한 부품씩 추가한다.
4. **첫 선반부터 표지와 손님의 말로 두 음반을 비교하게 한다.** 누락된 표지 3장, 실제 요청, 상세 보기와 명시적인 추천 확정을 한 흐름으로 완성한다.
5. **이미 병합된 C02·C03을 실제 손님에게 배정한다.** 공통 대화 호출, 같은 단골의 외형 유지, 감상·반응·퇴장까지 한 번에 확인한다.

**최종 결론.** 이 게임에는 추천 뒤 같은 음악이 매장에 남고, 돌아온 손님이 전번 선택을 기억하며, 마지막 한 장이 엔딩에 등장하는 구조가 있다. 보관 자료에서 가장 값진 부분이다. 그러나 현재 develop은 그 연결을 담당하는 Blueprint의 컴파일부터 깨져 있고, 첫 선반은 표지가 없는 세 줄로 시작하며, 감상 장면은 손님을 볼 기회를 놓친다. 지금의 재미는 **미평가**, 제출 완성도는 **출시 보류**다. 일요일에 높은 점수를 주장할 근거는 기능 개수보다, 복구한 빌드에서 한 사람이 스스로 고른 음악과 손님의 반응을 일주일 뒤에도 기억하는지에 달려 있다.

[listen]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-TUTORIAL-listening.png>
[jlisten]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-J-listening.png>
[pr22]: <https://github.com/jllgame00/GameEngine-TermProject/pull/22>
[pr23]: <https://github.com/jllgame00/GameEngine-TermProject/pull/23>
[pr24]: <https://github.com/jllgame00/GameEngine-TermProject/pull/24>
[pr25]: <https://github.com/jllgame00/GameEngine-TermProject/pull/25>
[ttbranch]: <https://github.com/jllgame00/GameEngine-TermProject/tree/b2cc9ddd821e8ec770ed15f734d61796534b1c60>
[package]: <../../Saved/MVPCompletion/20261130T063853Z-runtime-prod-package/result.json>
[boot23]: <../../Saved/MVPCompletion/20261130T063853Z-runtime-prod-package/packaged-final-streaming.json>
[diff24]: <https://github.com/jllgame00/GameEngine-TermProject/pull/24/files>
[routing]: <NarrativeRoutingCatalogueReport.md>
[title]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-cold-title.png>
[pro1]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-prologue-1.png>
[pro2]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-prologue-2.png>
[hud]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-tutorial-explore.png>
[result]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-TUTORIAL-result-settled.png>
[a1]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-A-first-dialogue.png>
[week]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week.json>
[a2]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-A2-line1.png>
[b2]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-B2-line1.png>
[endingweek]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-ending-0.png>
[credits]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-ending-4.png>
[driver]: <../../Scripts/Unreal/validate_day_week.py>
[clip1]: <../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-reply-cut.mp4>
[clip2]: <../../Saved/MVPCompletion/20261129T165523Z-final-ux-cut-frames-frame-preview.mp4>
[mix]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-ending-mix.wav>
[weeklog]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week.log>
[routelog]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes.log>
[route]: <../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes.json>
[motion]: <../../Saved/MVPCompletion/20261118T075633Z-cinematic-final-turntable-audio.json>
[emptytt]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-unselected-turntable.png>
[lp720]: <../../Saved/MVPCompletion/20261130T063152Z-runtime-pie-720-TUTORIAL0-candidates.png>
[lid]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-TUTORIAL-turntable-BTN_OpenLid.png>
[lastcredit]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-ending-8.png>
[catalog]: <../../Content/RecordShop/Data/Records/DT_RecordCatalogue.uasset>
[sixcontract]: <../../Saved/MVPCompletion/20261110T155206Z-records456-contract.json>
[expansion]: <../../Scripts/Unreal/record_expansion.json>
[audio6]: <../../Saved/MVPCompletion/20261130T063815Z-runtime-audio-metadata.json>
[lpB]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-B2-candidates.png>
[lpC]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-C1-candidates.png>
[lpD]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-D1-candidates.png>
[covercode]: <../../Scripts/Unreal/install_record_cover_ui.py>
[bdata]: <../../Scripts/Unreal/customer_b_dialogue.json>
[lp1080]: <../../Saved/MVPCompletion/20261130T063329Z-runtime-pie-1080-TUTORIAL0-candidates.png>
[prodtt]: <../../Content/RecordShop/Interaction/Actors/BP_Turntable.uasset>
[newtt]: <https://github.com/jllgame00/GameEngine-TermProject/blob/b2cc9ddd821e8ec770ed15f734d61796534b1c60/Content/RecordShop/Interaction/Actors/BP_Turntable.uasset>
[newpc]: <https://github.com/jllgame00/GameEngine-TermProject/blob/b2cc9ddd821e8ec770ed15f734d61796534b1c60/Content/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController.uasset>
[newlisten]: <https://github.com/jllgame00/GameEngine-TermProject/blob/b2cc9ddd821e8ec770ed15f734d61796534b1c60/Content/RecordShop/UI/Turntable/WBP_Listening.uasset>
[arm]: <../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-TUTORIAL-turntable-BTN_MoveTonearm.png>
[ttcompare]: <https://github.com/jllgame00/GameEngine-TermProject/compare/e85369c2bcecd154f75fae638d9f289894b56252...b2cc9ddd821e8ec770ed15f734d61796534b1c60>
[approach]: <../../Saved/MVPCompletion/20261130T062915Z-runtime-approach-rendered.json>
[handoff]: <AudioHandoffReport.md>
[prof720]: <../../Saved/MVPCompletion/20261130T063152Z-runtime-pie-720.json>
[history]: <RecommendationHistoryReport.md>
[visitdefs]: <../../Scripts/Unreal/record_expansion_reference.json>
[adata]: <../../Scripts/Unreal/customer_a_dialogue.json>
[cddata]: <../../Scripts/Unreal/customer_cd_dialogue.json>
[ehdata]: <../../Scripts/Unreal/customer_efgh_dialogue.json>
[ijdata]: <../../Scripts/Unreal/customer_ij_dialogue.json>
[schedule]: <../../Content/RecordShop/Data/Schedule/>
[charreport]: <../Validation/Customer02_03/Customer02_03_Report.html>
[c02]: <../Validation/Customer02_03/C02_poses.jpg>
[c03]: <../Validation/Customer02_03/C03_poses.jpg>
[lesson]: <../../../../게임엔진기초 (Practice11) Behavior Tree 및 Blackboard 기반 LLM 연동형 AI NPC 시스템 구현.pdf>
[uproject]: <../../RecordShop.uproject>
[price]: <https://www.lgresearch.ai/news/view?seq=754>
[model]: <https://docs.exaone.ai/ko/docs/k-exaone-2.5>
[limits]: <https://docs.exaone.ai/ko/docs/rate-limits>
[auth]: <https://docs.exaone.ai/en/docs/authentication>
[a1asset]: <../../Content/RecordShop/Data/Narrative/DA_A1_Narrative.uasset>
[dtroot]: <../../Content/CustomerDialogue.uasset>
[sleeve]: <../Validation/Customer02_03/C02_poor_contact.jpg>
[perf]: <FinalRuntimeStabilityReport.md>
[log24]: <C:/Users/surlw/AppData/Local/Temp/RecordShop-Phase0-766e7b39ba/Saved/Logs/RecordShop.log>
