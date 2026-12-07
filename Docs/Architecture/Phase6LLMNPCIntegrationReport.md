# RecordShop · Phase 6 LLM NPC 통합

2026-12-03 · Unreal Engine 5.8 · 외부 테스트 목표 2026-12-05 · 수업 제출 2026-12-06

**Production NPC 반응 구현. 로컬 Mock·오프라인 전체 회귀와 Windows Shipping 통과. Live EXAONE 연동과 외부 LLM 배포는 BLOCKED.** 키, 실제 계정 한도, 외부 HTTPS 운영 환경, 제3자 호출에 대한 공급자 허용 여부는 확인이 필요하다.

## 1. Git 기준선

`feature/final-game-completion`의 작업 시작 HEAD는 `93fd9665c9599e7c8e4487165ec8e6e3e8dc5291`이었다. 상태 조회에서 스테이징 0개와 열거 가능한 변경 0개를 확인했다. 기존 음악 작업 임시 폴더 한 곳은 접근이 제한됐다. Production 에셋 변경은 `BP_GameFlowManager`, Result 위젯, Title 위젯 세 개다. `develop`과 `main`은 수정하지 않았고, reset·clean·staging·commit·push는 수행하지 않았다. [전체 기준선](FullGameQualityBaselineAudit.md) · [Phase 5A](Phase5AFinalGameplayRefinementReport.md) · [Phase 4C](Phase4CFinalSoundtrackIntegrationReport.md)

Phase 5A Win64 아카이브 29개 파일에 대해 작업 전·후의 경로와 SHA-256이 모두 일치했다. [기존 아카이브](../../Saved/Phase5A/Win64Shipping/Archive/) · [작업 전 해시](../../Saved/Phase5AArchiveHashesBeforePhase6.csv)

## 2. Practice 11 수업 구현

`D:/univ/3-1/GameEngine`에서 56쪽 강의 PDF를 확인했다. p.13의 예제 경로는 `Practice11Lab/Practice11Lab.uproject`와 `Content/Practice11/Maps/L_Practice11`이다. 접근 가능한 수업 폴더, 과제 프로젝트와 아카이브에서는 이 프로젝트 및 구현 에셋을 찾지 못했다. 함수 본문을 복사한 부분은 없다. 강의에서 지정한 `HttpBlueprint`와 `JsonBlueprintUtilities`는 설치된 UE 5.8에서 확인했다. 이번 연결은 개별 요청 취소와 수명 관리를 위해 UE HTTP 및 JSON 네이티브 모듈을 사용했다. [강의 PDF 텍스트 추출](../../Saved/Phase6/practice11-text.txt)

| 강의 실습 | Production 대응 |
| --- | --- |
| p.28 `Build Observation`에서 발화·근처 랜드마크·거리 수집 | 다이얼로그, 카탈로그, 확정 추천과 동일 고객 이력에서 방문 Observation 구성 |
| p.17–25 `BP_Partner.AskLLM`에서 비동기 HTTPS POST | 월드 단위 NPC Subsystem이 재생 시작 때 Backend로 POST |
| p.29–30 `Parse Reply`가 `say`, `action`, `target` 파싱 | Backend가 모델 최종 JSON의 허용 ID를 검증하고 UE가 같은 요청의 응답인지 다시 확인 |
| p.31–35 `ApplyDecision`이 유효 행동만 실행 | 감상 종료 시 선택을 고정하고 Result 위젯이 승인 문장을 조합 |
| p.37–48 `BB_Partner.NPCAction` 및 `TargetActor`, `BT_Partner` | 기존 `BP_GameFlowManager`와 Result의 진행·표시 권한 사용 |

강의 p.15–16의 단일 PC 실습은 키를 SaveGame에 보관한다. 이번 배포 구조에서 키를 읽는 주체는 Backend 프로세스다.

## 3. 실제 모델 및 API

검토 모델은 K-EXAONE 2.5의 `k-exaone_v2.5`다. Backend에 공식 `https://api.exaone.ai/v1/chat/completions`, Bearer 인증, `reasoning_effort: low`, `stream: false`, `max_tokens: 512`를 고정했다. 추론을 포함한 출력 상한이 적용된다. `choices[0].message.content`를 공백 제거 후 검증한다. `reasoning_content`는 처리하지 않는다. `usage`와 제공된 호출 한도 헤더는 숫자만 계측한다. [K-EXAONE 2.5 API](https://docs.exaone.ai/ko/docs/k-exaone-2.5) · [인증](https://docs.exaone.ai/ko/docs/authentication) · [Rate Limits](https://docs.exaone.ai/ko/docs/rate-limits)

현재 작업 환경에서 `EXAONE_API_KEY`와 외부 엔드포인트 설정은 비어 있었다. 공개 FAQ의 기본 일 한도는 100회이며 계정의 실제 초·분·일 한도와 잔량은 미확인이다. 약관 제2조 제1항은 제품·서비스 연동을 통한 제3자 호출 및 입력을 제한한다. 제3조 제4항의 키 유효기간은 발급 후 30일이다. 외부 공개 전 해당 사용 범위를 허용하는 계약 또는 공급자 확인이 필요하다. [공식 FAQ](https://docs.exaone.ai/ko/terms/faq) · [공식 이용약관](https://docs.exaone.ai/ko/terms/terms-of-service)

## 4. Observation과 Response

Unreal은 익명 난수 세션 ID, 승인된 Production 방문 ID, 실제 턴테이블 LP ID, 확정 등급, 같은 고객의 완료된 이전 방문 번호·LP ID·등급을 전송한다. 다른 손님 이력, Tutorial, 자유 입력 및 플레이어 식별자는 요청에 들어가지 않는다. Backend는 에디터에서 검증한 12곡·16방문의 카탈로그에서 고객 ID, 방문 번호, 날짜, 성격·말투, 승인된 방문 대사, 필요 음악, 실제 제목·아티스트·장르·Mood·Theme·Energy·설명, 두 개의 허용 반응을 찾는다. 악기나 편곡 특징은 검증된 설명에서만 가져온다. 카탈로그 전체와 세션 ID는 공급자 요청에 포함되지 않는다. [Production 카탈로그](../../Scripts/LLM/catalog.json) · [에디터 추출과 저장](../../Scripts/Unreal/install_phase6_npc_reactions.py)

아래는 실제 로컬 Mock HTTP에서 확인한 A2 요청과 응답이다. A1에서 BEST였던 〈비 갠 오후〉를 들었고, A2에서는 POOR로 확정된 〈네온 질주〉를 골랐다. 같은 원장에 B2의 POOR→BEST 요청과 응답, Backend가 조합한 Observation, 전송 전 공급자 요청을 담았다. [로컬 HTTP 원장](../../Saved/Phase6/catalog-mock-evidence.json)

```json
{
  "session_id": "0000000000000000000000000000000d",
  "visit_id": "A_Visit2",
  "record_id": "RS003",
  "grade": "POOR",
  "history": [
    {"visit_number": 1, "record_id": "RS001", "grade": "BEST"}
  ]
}
```

```json
{
  "session_id": "0000000000000000000000000000000d",
  "visit_id": "A_Visit2",
  "record_id": "RS003",
  "response_id": "memory_first",
  "expression_id": "default"
}
```

공급자의 선택 스키마는 마지막 두 필드만 사용한다. Backend가 요청의 세션·방문·LP ID를 붙인다.

## 5. Production 적용 범위

- 첫 방문의 `music_first`와 `action_first`는 승인된 현재 LP 피드백과 고객의 다음 행동 중 어느 것을 먼저 말할지 선택한다. 10개 첫 방문 × 12곡에 서로 다른 두 가지 순서가 있다.
- 재방문에는 `music_first`와 `memory_first`가 있다. 두 후보 모두 직전 같은 고객이 들은 실제 LP 제목과 그때의 결과, 현재 결과를 반영한다. A3·B3의 이전 두 방문을 순서대로 관찰한다. 필요한 이력이 누락되면 기존 반응을 사용한다.
- 등급, 제목, 점수, History 기록, 몬타주와 진행은 기존 권한에서 결정한다. `expression_id`는 `default`만 허용한다. 복수 몬타주 선택과 Day1·Day3·Day6 회고 요청은 이번 빌드에 연결하지 않았다. 모델의 자유 생성 문장 표시와 A/B 경로를 추가하지 않았다.

## 6. 반응과 기억의 적용

`StartListeningWindow`가 확정된 LP와 점수로 비동기 요청을 시작한다. 음원을 재생하지 않는 Preview나 Tutorial에서는 요청하지 않는다. 명시적인 감상 종료에서는 종료 입력 직후, 자연 종료에서는 Result 초기화 전에 응답을 확정한다. Result는 검증된 선택을 읽어 승인된 텍스트를 조합한다. 진행 완료/이력 기록은 기존 한 번 처리하는 경로를 지나간다. 방문 종료와 프런트엔드 전환 시 요청을 무효화하며 새로운 세션은 새로운 난수 ID를 쓴다. [UE 요청과 적용 코드](../../Source/RecordShop/Private/RecordShopNpcReaction.cpp)

## 7. Backend와 보안

Backend는 loopback에서 고정 POST 경로를 제공한다. 운영 시 같은 호스트의 HTTPS 역방향 프록시만 이 포트에 연결한다. 테스트 참가자별 배포 코드, 요청 1KiB 상한, JSON 필드와 타입·ID·등급·이전 방문 검증, 고정 모델·프롬프트, 호출 중복 차단을 적용했다. SQLite에 사용량을 보존하며 한 초 1회, 1분 20회, 동시 4개 작업, 초대 및 세션당 16회, 전체 320회를 기본 상한으로 사용한다. 최대 8,192 UTF-8 바이트의 공급자 요청과 최대 512 출력 토큰을 제한하고 전체 호출과 토큰 추정량을 예약한다. 공급자 응답 데드라인과 UE 8초 타임아웃에 자동 재시도를 추가하지 않았다. [Backend 소스](../../Scripts/LLM/backend.py) · [운영 구성과 Mock 실행](../../Scripts/LLM/README.md)

공급자 키를 받는 코드는 Backend의 환경 변수 경로 한 곳이다. Unreal에서 사용하는 것은 플레이테스터 코드와 엔드포인트뿐이다. 일반 로그에 요청 본문, 추론, 키 및 접속 코드를 기록하지 않는다. Title에 AI 고객 반응을 위해 선곡과 게임 속 방문 기록이 외부 서비스로 전송될 수 있음을 표시한다. 현재 Shipping은 HTTPS 엔드포인트와 접속 코드가 주어진 경우 자동으로 연결을 사용한다. Win64 UE HTTP는 리디렉션을 따를 수 있으므로 운영 프록시에서 정확한 HTTPS POST 경로가 직접 응답하는지 확인해야 한다. UE는 수신 완료 후 1KiB를 넘는 응답을 거절한다. [720p Title 고지문](../../Saved/MVPCompletion/20261203T013904Z-phase6-week-offline-720-confirmed-title-cold.png)

## 8. Live API 성공 근거

**미실시.** 공급자 요청 0건, 실제 모델 응답 0건, Live 응답의 게임 적용 0건이다. Live 성공률, 지연, 계정 토큰 사용량은 측정할 수 없었다. 실제 공급자 요청·응답 증빙은 없다. Backend의 로컬 Mock 선택 및 Unreal 표시 증빙은 아래에 기록했다.

## 9. 지연과 Fallback 통계

20명이 정규 16회를 마치면 첫 방문 200회와 재방문 120회로 최대 320회다. 재방문은 동일 Result 요청에서 처리한다. Tutorial, Preview, 마감 회고, 재시도로 인한 추가 요청은 0회다. 향후 세 번의 회고 각각에 별도 호출을 추가하면 60회가 늘어 380회가 된다. Mock의 321번째 요청은 제한된다. Live는 재시작 후에도 유지되는 24시간 한도를 별도로 적용한다. 개발 단독 기본값은 100회이며 외부 모드는 확인된 계정 한도를 설정해야 시작한다. 전체 Production 조합에서 가장 큰 공급자 요청은 3,775바이트다. 이 크기로 320번을 잡아도 토큰 예약 추정치는 1,453,760으로 Backend 상한 1,474,560 이하다. [Backend 검증](../../Scripts/LLM/test_backend.py) · [전체 요청 크기 감사](../../Saved/Phase6/catalogue-contract-audit.json)

| 720p 전체 주행 | 요청 | HTTP 200 | 유효 | 게임 적용 | Fallback | 오류 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 로컬 Mock | 16 | 16 | 16 | 16 | 0 | 0 |
| Backend 연결 불가 | 16 | 0 | 0 | 0 | 16 | 15 |
| Live EXAONE | 0 | 0 | 0 | 0 | 미측정 | 미측정 |

Mock 응답 완료까지 UE 평균 485.12ms, 중앙값 179ms, p95 4,082ms다. 같은 표본의 Backend 처리 시간은 평균 459.18ms, 중앙값 129.47ms, p95 4,072.26ms다. p95는 16개 표본의 최근접 순위 기준 최댓값이다. Result 16개에서 기존과 같은 음악 우선 본문 8개, 행동 우선 2개, 기억 우선 6개를 확인했다. 실제 공급자 요청이 없었으므로 토큰 사용량은 미측정이다. [Mock 계측 원장](../../Saved/Phase6/week-mock-metrics.json) · [Backend 테스트 18개](../../Saved/Phase6/backend-final-tests.txt)

연결 불가 주행은 연결 오류 15개와 C2의 빠른 감상 종료로 취소된 요청 1개를 기록했다. 16회 모두 기존 Result 문구가 표시됐다. 재생 시작 관찰부터 기본 Result까지의 중앙값은 Mock 11.218초, 오프라인 11.223초다. 각 실행에서 완곡 약 84초, 빠른 종료 약 1.6초를 확인했다. [오프라인 계측 원장](../../Saved/Phase6/offline-metrics.json)

## 10. 실패 상황별 검증

| 입력 또는 상태 | 검증 |
| --- | --- |
| 연결 불가와 접속 코드 없음 | 로컬 포트 연결 거절, 코드가 없는 Unreal에서 기본 반응 유지 |
| API 키 없음 | Backend 단위 검증에서 공급자가 네트워크 요청을 만들지 않는 경로 확인 |
| 401, 403, 429, 500, 503, Timeout | 격리 PIE의 실제 UE HTTP로 상태 응답과 지연을 주입. 기본 반응 확인 |
| 잘못된 JSON, 빈 응답, 1KiB 초과 응답, 잘못된 타입 | 격리 PIE에서 기본 반응 확인 |
| 허용하지 않은 반응·표정 ID, 다른 방문·LP·세션 | 격리 PIE에서 기본 반응 확인 |
| 중복 시작·중복 결과 | 한 요청만 전송, 같은 결과를 두 번 읽어도 바뀌지 않음 |
| 즉시 종료 및 늦은 응답 | 격리 PIE에서 종료·취소 후 응답을 보내도 결과는 기본 반응 |
| Title·New Game 중 도착 | 격리 PIE에서 전환 훅의 세션 무효화를 호출해 늦은 응답 폐기 확인. 실제 Title·New Game 진행은 전체 회귀에서 확인 |

[격리 PIE 22개 사례 원장](../../Saved/MVPCompletion/20261203T013355Z-phase6-client-final.json) · [격리 PIE 검증 스크립트](../../Scripts/Unreal/validate_phase6_reactions.py) · [Backend HTTP 및 320회 Mock 한도 검증](../../Scripts/LLM/test_backend.py)

## 11. 전체 GameFlow 회귀

정적 게이트에서 의존 패키지 494개, Blueprint 37개를 확인했다. 누락·Redirector·컴파일 오류는 모두 0개다. 정적 추천 192조합, 선택 화면 계약, 대화 라우팅도 통과했다. 오프라인 격리 PIE에서 실제 Result와 History를 사용해 추천 192조합, 재방문 72경로를 확인했다. Backend에서도 Production 입력 조합 192개와 재방문 72개, 전체 카탈로그의 현재·과거 LP 조합 4,152개의 공급자 요청 형식을 확인했다. [정적 게이트](../../Saved/MVPCompletion/20261203T012903Z-phase6-static.json) · [오프라인 Result 원장](../../Saved/MVPCompletion/20261203T012952Z-phase6-results-offline.json)

로컬 Mock의 720p 전체 주행은 통과했다. 실제 12곡과 물리 턴테이블을 사용해 Tutorial 무기록, 17 Cycle, History 16건, 기억 6건, 세 고객 모델의 애니메이션, Preview·기본·완곡·빠른 종료, Audio Handoff, Day1~7 조명, FinalStoryEvent 1회, 엔딩·전체 크레딧·Title·New Game을 확인했다. 게임 중 예기치 않은 오류는 0개였으며 기존 에디터 초기 Automation 스모크 오류는 프로세스 원장에 별도 기록됐다. 직접 손으로 플레이하거나 실제 스피커 출력을 청취하지 않았다. [Mock 전체 원장](../../Saved/MVPCompletion/20261203T012306Z-phase6-week-mock-720.json) · [프로세스 원장](../../Saved/MVPCompletion/20261203T012306Z-phase6-week-mock-720-process.json)

Backend 포트가 닫힌 상태의 720p 전체 주행도 통과했다. 같은 17 Cycle, 12곡, History 16건, 기억 6건과 애니메이션·조명·오디오 계약을 재확인했다. 엔딩에서 크레딧 건너뛰기를 눌러 Title에 복귀했고 New Game에 지난 이력이 없었다. 첫 오프라인 시도의 고지문 비교는 Windows 셸 문자 인코딩 문제로 중단됐다. 비교를 수정한 독립 재실행은 예기치 않은 게임플레이 오류 0개로 완료했다. [오프라인 전체 원장](../../Saved/MVPCompletion/20261203T013904Z-phase6-week-offline-720-confirmed.json) · [프로세스 원장](../../Saved/MVPCompletion/20261203T013904Z-phase6-week-offline-720-confirmed-process.json)

## 12. Windows Shipping

별도 아카이브에 **Cook·Stage·Package·Archive PASS**. Cook 오류는 0개, 경고는 100개다. 아카이브는 29개 파일, 582,645,625바이트다. 일반 UBT 시작에서 작업공간 밖의 UBA 추적 파일 백업 권한 오류가 났다. 기존 Phase 4 릴리스와 같은 방식으로 UBT가 내보낸 작업을 MSVC로 실행해 Editor 모듈과 새 Shipping 타깃을 만들었다. 첫 스테이징에서 스냅샷의 D3D12 DLL 누락을 확인했고, 영수증에 지정된 프로젝트 런타임 DLL 전부를 복사해 UAT가 스테이징을 마쳤다. 루트 런처, 새 Shipping 바이너리, Cook Registry, 12곡, 12장 커버, 변경한 세 에셋을 대조했다. [새 Windows Shipping](../../Saved/Phase6/Win64Shipping/Archive/RecordShop.exe) · [패키지 원장](../../Saved/Phase6/Win64Shipping/package-result.json) · [UAT 로그](../../Saved/Phase6/Win64Shipping/uat-stdout.txt)

Stage와 Archive 29개 파일의 SHA-256이 일치했다. 현재 Production의 Content 입력 766개가 Cook 스냅샷과 일치하며, 스테이징 목록에 Backend 소스나 호출 원장 DB가 없다. 720p와 1080p D3D12 부팅은 각각 60초 관찰을 통과했다. 양쪽 모두 패키지의 D3D12Core를 로드했고 마지막 네 WDDM 표본 중 3개에서 프로세스 3D 작업을 확인했다. 부팅 중 크래시 파일은 없었다. [720p 부팅](../../Saved/Phase6/Win64Shipping/D3D12-1280x720-20261203T013541Z/result.json) · [1080p 부팅](../../Saved/Phase6/Win64Shipping/D3D12-1920x1080-20261203T013643Z/result.json)

## 13. 외부 배포 준비 상태

**BLOCKED.** 빌드는 동일한 바이너리와 테스터마다 다른 접속 코드를 지원한다. 공급자의 제3자 사용 범위 확인, 서버 키 및 계정 한도, 실제 HTTPS 운영·관측, 제한된 developer Live 검증과 Production 적용 증빙이 필요하다. Phase 5A에서 기록한 곡별 외부 사용 증빙과 타 Windows PC의 실행·직접 청취도 미확인이다. 외부 전송이나 배포는 수행하지 않았다.

## 14. 수업 발표용 증빙

1. 동일한 음악을 골라도 손님의 당일 요청과 이전 방문에 따라 어떤 부분을 먼저 말할지 달라진다. 튜토리얼과 추천 판정에는 기존 게임 규칙을 사용한다.
2. Practice 11의 랜드마크 Observation을 방문·선곡·확정 점수·손님 기억으로 바꿨다. Blackboard의 실행 권한에 해당하는 역할은 기존 GameFlow가 가진다.
3. `BuildObservation`부터 응답 검증, 결과 고정, UMG 실제 표시까지 캡처를 통해 보여 준다. E1의 〈토요일의 발걸음〉은 POOR 등급 그대로 다음 행동을 먼저 말한다. A3는 직전 POOR였던 〈오래된 미래〉와 오늘 BEST인 〈비 갠 오후〉를 비교한 뒤 승인된 대사로 이어 간다. [E1 화면](../../Saved/MVPCompletion/20261203T012306Z-phase6-week-mock-720-E1-result.png) · [A3 화면](../../Saved/MVPCompletion/20261203T012306Z-phase6-week-mock-720-A3-result.png)
4. 연결이 끊기면 같은 E1 방문·LP·등급에 Phase 5A 대사가 돌아온다. 401 또는 잘못된 반응 ID에서도 같은 Fallback을 격리 PIE로 확인했다. [E1 오프라인 화면](../../Saved/MVPCompletion/20261203T013904Z-phase6-week-offline-720-confirmed-E1-result.png) · [실패 주입 근거](../../Saved/MVPCompletion/20261203T013355Z-phase6-client-final.json)
5. 게임 → HTTPS Backend → EXAONE 흐름에서 모델 키는 Backend 환경 변수에 보관한다. 플레이테스트 코드와 가상 게임 상태를 분리하고 호출 한도를 사용한다.

## 15. 미완료와 BLOCKED

- Live 공급자 인증·응답·게임 적용·지연·실제 토큰 사용량과 실제 계정별 한도.
- 제3자 사용 허용 여부와 HTTPS 운영 확인. 20인 배포 실행.
- P1 복수 감정 몬타주와 마감 회고 요청. 현재 허용 표정은 기존 등급 몬타주를 가리키는 `default`다.
- 직접 플레이, 실제 청취, 다른 Windows PC 및 외부 배포 권리 검증.
