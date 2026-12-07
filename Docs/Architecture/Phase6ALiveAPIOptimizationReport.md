# Phase 6A · EXAONE Live API 진단 및 지연 최적화

2026-12-03 · `feature/final-game-completion`

**Backend 검증 완료. 개선 프롬프트의 Live 응답과 Unreal 적용은 미검증.** 현재 세션에 `EXAONE_API_KEY`가 없어 이번 작업의 실제 공급자 호출은 0건이다. 아래 Live 관측치는 사용자가 제공한 기존 PowerShell 측정값이다.

## 1. 실제 응답과 실패 경로

| 사용자 제공 측정 | 공급자 HTTP / 지연 | Backend HTTP / 지연 | Prompt / completion / reasoning 토큰 | 유효 응답 |
| --- | --- | --- | --- | --- |
| A · `Reply with only OK.` | 200 / 885.27ms | 직접 호출 | 21 / 25 / 22 | `OK` 수신 |
| B · 기존 NPC, 공급자 타임아웃 5초 | 미확인 | 반복 504 `provider_timeout` / 미기록 | 미기록 | 확인된 성공 0건 · 전체 건수 미제공 |
| C · 기존 NPC, 공급자 타임아웃 25초 | 200 / 22,357.52ms | 502 `invalid_provider_reply` / 23,703.59ms | 603 / 512 / 미기록, 합계 1,115 | 0/1 |
| Phase 6A · 동일 입력 비교 | 미측정 | 미측정 | 미측정 | 레거시·경량 각각 표본 0건 |

C의 공급자 응답은 HTTP 200 분기를 통과했다. 당시 `invalid_provider_reply`는 단일 choice/메시지/완료 상태 검사, `content` 타입·크기 검사 또는 최종 JSON 파싱 단계에서 발생했다. 기존 코드는 JSON 파싱 이후 허용 ID 검증 실패를 `invalid_provider_decision`으로 반환했다. 따라서 C는 허용 ID 검증 이전 단계의 실패이며 세부적인 실제 원인은 미확정이다. 모델의 512토큰 한도에는 추론이 포함되므로 종료 사유 `length`와 추론 예산 소진이 가능한 설명이다. C의 `finish_reason`, 최종 내용 및 reasoning 사용량은 보존된 측정에 없다. `length`를 새로 관측하면 그 표본의 생성 한도 도달을 확인할 수 있고, 추론 예산이 대부분을 사용했는지는 usage 값으로 확인한다. [K-EXAONE 2.5 공식 계약](https://docs.exaone.ai/ko/docs/k-exaone-2.5)

공급자 로그는 HTTP 상태, 지연, 인정된 `finish_reason`, `message.content` 키 존재 및 문자 수, 공급자 바깥 JSON과 레거시 최종 JSON 파싱 결과, 허용 ID 검증 결과를 남긴다. `prompt_tokens`, `completion_tokens`, `total_tokens`, `reasoning_tokens` 및 `completion_tokens_details.reasoning_tokens`를 각각 반환된 경우에 기록한다. 단일 choice 구조 오류, 생성 한도 도달, 내용 누락·공백·잘못된 타입, JSON 오류, 허용되지 않은 ID, 잘못된 A/B를 `detail`로 구분한다. `null`은 실행되지 않은 검사를 뜻한다. 로그는 모델의 최종 내용, 추론 전문, API 키, 접속 코드와 민감한 헤더를 제외한다. [Backend](../../Scripts/LLM/backend.py)

## 2. 프롬프트와 파싱

기존 프롬프트는 전체 방문 대화, 두 개의 승인 문구, 재방문 비교에 반복되는 음반·등급, 허용 ID와 JSON 출력 지시를 보냈다. 두 후보 중 무엇이 먼저 나올지를 선택하는 문제에 정보가 중복됐다. 이 중복이 실제 추론 지연에 미친 영향은 실측해야 한다.

경량 프롬프트에는 고객의 성격·말투, 현재 방문의 첫 상황 단서와 요청, 선택 LP의 제목·장르·분위기·테마·에너지·설명, 확정 등급, 이전 방문별 음반 제목과 당시 등급을 담는다. 모델은 음악 우선 `A` 또는 첫 방문의 행동 우선·재방문의 비교 우선 `B`를 고른다. Backend는 `stop`과 공백을 제거한 대문자 한 글자를 검증한 뒤 `music_first`, `action_first`, `memory_first` 중 현재 방문에 허용된 ID와 `default` 표정을 만든다. Unreal에는 기존 `session_id`, `visit_id`, `record_id`, `response_id`, `expression_id`를 반환한다. [Backend](../../Scripts/LLM/backend.py) · [카탈로그](../../Scripts/LLM/catalog.json)

| 오프라인 요청 직렬화 | 기존 | 경량 |
| --- | ---: | ---: |
| 비교 기본 입력 `A_Visit2` · 현재 `RS001` BEST · 이전 `RS003` POOR | 3,120 B | 975 B |
| 전체 4,152개 조합 중앙값 | 3,535 B | 1,093 B |
| 전체 4,152개 조합 최대 | 3,775 B | 1,147 B |

4,152개 조합에서 기존 프롬프트의 직렬화가 기존 커밋과 바이트 단위로 일치했고, 모든 경량 요청이 더 작았다. 중앙값은 약 69% 줄었다. 이 수치는 로컬 UTF-8 요청 크기다. Live 토큰 절감률, 응답 시간과 유효율은 미측정이다.

## 3. Live 비교와 예산

```powershell
.\Scripts\LLM\diagnose-live.ps1
```

기존 개발 Live 키와 접속 코드가 설정된 PowerShell에서 실행한다. 기본 개발 원장은 `Saved/phase6-dev-live.sqlite3`이며 읽기 전용 확인 당시 `A_Visit2` 시도 5건이 있었다. 최초 테스트와 현재·이전 LP가 다르면 `-RecordId`와 `-PriorRecordId`로 같은 조합을 재생할 수 있다. 레거시와 경량에 동일한 입력, 모델, `reasoning_effort=low`, 512 출력 토큰, 25초 공급자 데드라인을 적용한다. 진단은 Backend 서비스 호출을 최대 두 번 실행하고 앞선 시도가 끝난 뒤 최소 1초 간격을 둔다. HTTP listener나 UE 적용은 별도 검증이다. [실행 조건과 출력 형식](../../Scripts/LLM/README.md) · [PowerShell 진단](../../Scripts/LLM/diagnose-live.ps1)

개발 Live 원장 전체 20회, 접속 코드·세션당 16회, 초당 1회, 분당 20회와 영속 토큰·일일 예산을 적용한다. 사용자가 확인한 계정 상한은 초당 1회, 분당 60회, 일일 86,400회다. 같은 키의 다른 요청과 진단을 겹치지 않게 한다. 제한·인증 오류가 나면 다음 표본을 생략하며 자동 재시도는 없다. 기존 시도와 토큰 예약은 같은 SQLite 원장에 누적한다.

실측 결과를 받을 때 `provider`와 `diagnostic_sample`을 함께 읽는다. 공급자 지연, Backend 서비스 지연, 토큰과 `valid`를 각각 비교하고, 공급자 호출이 실제 일어난 표본을 분모로 기록한다. 1건씩의 결과는 단일 비교 관측치다. 경량 표본이 5초 이내에 완료되더라도 실제 5초 HTTP 경로와 게임에서의 적용은 별도로 확인한다. Live 검증에 앞서 HTTP 서비스의 5초와 512토큰을 유지한다.

## 4. Unreal 요청 시점 후속 통합

현재 `StartListeningWindow`가 `BeginNpcReaction`을 호출할 때 `TurntableRef.CurrentRecord.RecordID`와 확정 점수로 계산한 등급을 사용한다. 기존 그래프 덤프에서 `HandleRecordSelected`는 `ResolveRecommendationRecord` 성공 후 `ResetRawScore` → `SetRecord` → `SetGameFlowState` → `EvaluateRecordScore`로 이어진다. `On LPScore Evaluated`의 `HandleRawScoreSignature_0`에서 `ScoreEvaluationPending`이 참일 때만 `Set RawRecommendationScore`와 `Set RawScoreAvailable`이 실행된다. 병렬 작업이 끝나면 실제 그래프와 해당 순서를 다시 대조한다. [기존 그래프 덤프](../../Saved/Phase6/graphs.json) · [현재 요청 연결](../../Scripts/Unreal/install_phase6_npc_reactions.py) · [재선택 기존 검증](../../Scripts/Unreal/validate_mvp_regressions.py)

1. `HandleRawScoreSignature_0`에서 `Set RawScoreAvailable` 직후를 요청 시작 후보로 삼는다. 성공한 `ResolveRecommendationRecord`의 음반과 `TurntableRef.CurrentRecord.RecordID`를 대조하고 `ClassifyRecommendationScore`로 등급을 고정한다. 같은 경로에서 `TutorialComplete`, `ActiveVisit`, 유효한 narrative definition과 정규 방문을 확인한다. 모델 요청은 이 시점부터 수동 Turntable 준비와 감상 중에 비동기로 진행한다. Preview, 임시 선택 및 유효 점수 계산 전에는 요청하지 않는다. 기존 `StartListeningWindow` 호출 연결은 제거한다.
2. 선곡을 Turntable 준비 중 되돌릴 수 있다면 마지막으로 선곡이 확정되는 분기를 찾는다. 준비 전에 요청을 시작한 뒤 재선택을 허용하는 흐름에서는 기존 요청을 취소하고 대기·표시 선택을 비운다. 이미 요청한 방문은 `StartedVisits`와 Backend의 `(session_id, visit_id)` 키를 유지하여 새 LP에는 기존 Fallback을 사용한다. 새 방문이나 New Game만 그 범위에서 새 요청을 시작한다.
3. 요청 시점의 세션·방문·음반·등급을 유지한다. 취소, 재선택, `ClearNarrativeVisitContext`, Title·New Game에서 요청을 해제한다. 완료 콜백의 요청 객체 동일성, 종료 여부와 echo ID 검사 및 `ResolveNpcReaction`의 확정 등급 비교를 유지한다. 자연 종료와 빠른 종료의 기존 Result 진입점에서 `FinishNpcReaction`이 이미 검증된 응답만 고정하고, 지연 중이면 승인된 기본 반응을 즉시 표시한다. [UE HTTP 상태와 취소](../../Source/RecordShop/Private/RecordShopNpcReaction.cpp)
4. 구현 후 초기 설정값으로 공급자 5초 및 HTTPS proxy read 8초를 쓰고, UE HTTP 8초와 proxy 8초가 같은 현재 설정은 전송 여유를 검토한다. 실제 서버에서 원장 대기와 proxy 왕복을 측정한 후 필요하면 UE transport에 10초를 검증한다. Gameplay의 대기 상한은 Result 진입 시점이다. Proxy의 요청 버퍼·연결 상한과 재시도 금지를 유지하고, 25초 진단용 설정은 운영 링크에 적용하지 않는다. [프록시 설정](../../Scripts/LLM/README.md)

## 5. 회귀 상태

| 검증 범위 | Phase 6A 상태 |
| --- | --- |
| Backend 단위 및 loopback HTTP | 22개 통과. Synthetic EXAONE 응답으로 A/B 매핑, 502, 504, 누락 키, 신뢰 경계, 원장 보존, 개발 Live 제한, 중복·재시도 차단과 Mock 320회 예산 검증 |
| 카탈로그 회귀 | 기존 및 신규 LP와 16개 방문에서 현재·과거 LP 조합 4,152개를 검사. 모든 조합의 기존 페이로드 일치, 경량 페이로드 크기 감소, A/B 허용 ID 매핑 확인 |
| 게임 적용 | 미실시. Live 유효 응답이 선택한 승인 반응을 실제 Result에 표시하는지 후속 확인 |
| 게임 Fallback | Phase 6 기존 증빙 보존. Phase 6A의 Unreal 재실행은 병렬 작업 종료 후 수행 |

후속 검증은 첫 방문·재방문, BEST·GOOD·POOR, 기존·신규 LP, 빠른 종료·자연 종료를 포함한다. 응답 지연, Timeout, 잘못된 응답, 오프라인, Preview, 취소·재선택, Title·New Game에서 요청 수, Result 지연, 늦은 응답 폐기 및 fallback 반응을 확인한다. 기존 Mock·Offline 전체 회귀의 합격 기준은 17 Cycle, History 16건, 재방문 기억 6건, 추천 192조합, 재방문 72경로다. Backend 유효 응답과 게임에서 적용된 응답은 별도로 집계한다. [기존 Phase 6 회귀 기록](Phase6LLMNPCIntegrationReport.md)

## 6. 외부 배포 조건

개발 Live 비교와 5초 운영 HTTP 경로 검증, 병렬 캐릭터 통합 후 게임 반영·Fallback 회귀가 남았다. 외부 플레이테스트에는 공급자의 제3자 사용 승인, 배포에 할당된 계정 할당량과 만료 확인, 서버 측 키 관리, 영속 SQLite 원장, 참가자별 접속 코드, 로그 위생, 리디렉션 없는 HTTPS POST 경로와 프록시 데드라인 검증이 필요하다. [공급자 약관](https://docs.exaone.ai/ko/terms/terms-of-service) · [공급자 한도](https://docs.exaone.ai/ko/docs/rate-limits) · [Backend 운영 절차](../../Scripts/LLM/README.md)
