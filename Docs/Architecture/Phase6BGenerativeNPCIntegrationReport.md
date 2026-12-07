# RecordShop Phase 6B · Practice 11 생성형 NPC

검증 환경은 Windows 11, Unreal Engine 5.8.2, 실제 Production 메인 맵 `L_RecordShop_Greybox`다.

## 1. Git 기준점과 변경 범위

브랜치는 `feature/final-game-completion`, 시작 HEAD는 `05d8911c5805e509428bd258e483d5782a5caa6a`다. Phase 6 커밋 `e143e77` 이후 D~J 고객 7종과 방문별 외형 배정이 커밋됐다. 시작 시 Phase 6A의 `Scripts/LLM/backend.py`, `README.md`, `test_backend.py` 수정과 `diagnose-live.ps1`, Phase 6A 및 신규 고객 제작 보고서가 작업 트리에 있었다. 기존 비교 명령과 v1 응답 경로를 보존했다.

Blueprint 저장 범위는 `BP_GameFlowManager`, `WBP_Result_IntegrationFallback`, `BP_Customer` 공통 반응 그래프 세 개다. 고객별 Blueprint, 메시, Skeleton, Animation 자산, 방문 배정, 발 접지 C++, 조명, Title 및 Ending 자산은 기준점의 파일을 사용했다. 새 Shipping 아카이브는 Phase 6B 전용 경로에 둔다. Git 스테이징·커밋·푸시는 수행하지 않았다.

참고 기준은 [Phase 5A 최종 게임플레이](Phase5AFinalGameplayRefinementReport.md), [Phase 6 LLM](Phase6LLMNPCIntegrationReport.md), [Phase 6A Live 진단](Phase6ALiveAPIOptimizationReport.md)이다. 이 문서의 고객 외형과 몽타주 수치는 Phase 6B 당시의 결과이며, 현재 D~J의 임시 배정은 별도 기록을 따른다.

## 2. Practice 11 대응

교안은 `D:/univ/3-1/GameEngine/게임엔진기초 (Practice11) Behavior Tree 및 Blackboard 기반 LLM 연동형 AI NPC 시스템 구현.pdf`을 확인했다.

| 교안 | RecordShop |
| --- | --- |
| p.7 판단과 실행 분리, p.10 비동기 HTTP | Backend가 EXAONE에 판단을 맡기고 Unreal GameFlow는 턴테이블과 음악을 즉시 진행한다. |
| p.18 요청 설정, p.25 지연 | `k-exaone_v2.5`, `low`, 1,024 토큰, 비스트리밍을 사용한다. 네트워크 완료와 Result 진입은 독립적이다. |
| p.26 SystemPrompt, p.28 BuildObservation | 고정 역할·형식 지시와 게임에서 확정한 방문·음반·기억을 조합한다. |
| p.29 ParseReply, p.31~35 ApplyDecision | Backend가 최종 대사·행동·대상을 검증한다. Unreal이 응답의 버전과 식별자를 대조하고, Result 진입 시 적용 후보를 확정한다. |
| p.37~48 Blackboard와 Behavior Tree | WorldSubsystem의 세션·방문·음반·대기 중 응답이 Blackboard에 해당한다. 기존 GameFlow와 `PlayCustomerReaction`이 UI와 애니메이션을 실행한다. |

별도 AIController나 Behavior Tree 자산을 추가할 필요 없이 기존 플레이 흐름의 실행 지점을 사용했다. [Backend](../../Scripts/LLM/backend.py) · [Unreal Subsystem](../../Source/RecordShop/Private/RecordShopNpcReaction.cpp) · [Blueprint 연결](../../Scripts/Unreal/install_phase6_npc_reactions.py)

## 3. A/B 비교와 새 기본 경로

`/v1/npc-reaction`은 기존 512토큰 A/B 선택 계약이다. `diagnose-live.ps1`로 원래 프롬프트와 경량 프롬프트를 비교할 수 있다. Phase 6B의 설정 경로인 `/v2/npc-reaction`은 새 한국어 반응을 생성한다. 같은 세션·방문은 두 경로를 통틀어 한 번만 원장에 등록된다. URL과 접속 코드가 비어 있는 배포에서는 승인된 반응으로 진행한다.

## 4. 실제 SystemPrompt와 Observation

SystemPrompt.

> 너는 레코드샵 손님이다. 아래 말투로 방금 고른 음반 제목을 넣어 한두 문장으로 반응해라. 재방문 손님은 가장 최근 방문에 들은 제목도 짧게 짚어라. 첫 방문에는 지난 방문을 말하지 마라. 새 사건이나 다음 행동을 지어내거나 게임 내부 용어를 말하지 마라. 가능한 행동 중 하나를 골라 JSON만 답해라. {"say":"대사","action":"행동","target":"Player"}

`D_V1`에서 `RS006`을 확정한 경우의 입력이다.

```text
손님: 교대 뒤 혼자 쉴 시간을 찾는 손님. 차분한 합니다체. 시설관리 야간 근무에서 주간으로 옮겼다. 퇴근 뒤 새로 생긴 시간에 잠깐 쉬려 한다.
찾는 음악: 교대가 끝난 뒤 혼자 멈춰 있을 여백을 찾았습니다
이번 음반: 〈남겨 둔 쉼표〉. 마음을 정리할 여백이 필요한 때 꺼내는 실내악. 잠깐 멈춰 혼자 듣기 좋다.
이번 어울림: 취향과 상황에 매우 잘 맞음
지난 방문: 없음
가능한 행동: Nod, Happy
```

재방문에는 실제 이전 음반과 당시 적합성을 방문 순서대로 붙인다. 예를 들어 A가 `RS003`을 듣고 다시 방문해 `RS001`을 확정하면, 이전 음반은 〈네온 질주〉와 ‘이번에 찾던 음악과 차이가 큼’, 현재 음반은 〈비 갠 오후〉와 ‘취향과 상황에 매우 잘 맞음’으로 전달한다. 중간 등급은 ‘대체로 괜찮으나 원하는 결이 일부 다름’이다. 고객별 말투와 16개 방문 요약은 게임 카탈로그에서 읽고, 실제 방문과 LP 및 이전 등급을 원본과 대조한다. [카탈로그](../../Scripts/LLM/catalog.json)

## 5. 응답 계약과 서사 권한

공급자는 `{"say":"…","action":"Nod","target":"Player"}`를 최종 `message.content`에 반환한다. Backend v2는 검증 후 `version: 2`, `source: "live" | "mock"` 및 원래의 `session_id`, `visit_id`, `record_id`를 붙인다. v1은 기존 `response_id`, `expression_id` 계약으로 응답한다.

Backend는 HTTP 200, `finish_reason=stop`, 엄격한 UTF-8과 JSON, 정확한 필드 집합과 타입, `say`의 한국어·길이·금칙어, 현재 음반 제목, 최근 방문 기억, 다른 카탈로그 음반, 행동과 대상을 검증한다. 모델 추론과 잘린 출력은 후보에 들어가지 않는다. 소설적 사실이나 의미의 오류 전체를 정규식으로 판별할 수 없으므로, 골라 들은 음반과 점수·등급, 고객·방문 식별자, History, 다음 행동, 퇴장, 일일 진행, FinalStoryEvent와 Ending은 게임이 결정한다.

승인된 결과의 제목과 방문·등급별 다음 문장 및 퇴장 문단을 유지하고 음악에 대한 첫 반응 부분에 `say`를 사용한다. A/B/C의 재방문, D의 휴식, E/H의 연필, J의 엔딩 연결은 기존 대사·이벤트로 진행한다. [Result 연결과 카탈로그 대조](../../Scripts/Unreal/install_phase6_npc_reactions.py)

## 6. 애니메이션 연결

Production 방문의 실제 고객 CDO로 각 슬롯과 몽타주 이름을 대조했다. BEST에는 해당 고객의 GOOD 슬롯도 허용한다. GOOD에는 본래 GOOD 슬롯과, BEST 슬롯이 `Nod`인 고객의 절제된 고개 끄덕임을 허용한다. POOR에는 해당 고객의 POOR 슬롯을 사용한다. Apply 시 Unreal이 활성 고객 인스턴스의 동일 슬롯을 다시 검증한다. 기존 `PlayCustomerReaction`의 시작, 활성 몽타주 기록, 섹션 설정 및 정리 흐름이 선택된 몽타주를 사용한다.

| 고객 | BEST 슬롯 | GOOD 슬롯 | POOR 슬롯 |
| --- | --- | --- | --- |
| A | Happy | Nod | Dissatisfied |
| B, F | FistPump | Happy | HeadShake |
| C, E, J | Thankful | Nod | HeadShake |
| D, H, I | Nod | Happy | HeadShake |
| G | Happy | Nod | HeadShake |

액션은 기존 `AM_HappyHandGesture`, `AM_ThoughtfulHeadNod`, `AM_Angry`, `AM_FistPump`, `AM_Thankful`, `AM_ThoughtfulHeadShake`에 매핑된다. 몽타주 선택은 추천 결과 이름이나 점수를 바꾸지 않는다. [실제 고객 슬롯 검증](../../Saved/Phase6B/install-final.json)

## 7. UTF-8, 시간 제한, 실패 처리

Backend–공급자와 Backend–Unreal은 UTF-8 JSON을 사용한다. Backend는 공급자 응답 64 KiB, 최종 콘텐츠 2 KiB, 대사 160자 및 480바이트를 상한으로 한다. Unreal은 응답 1 KiB 이하를 받아 UTF-8 왕복 디코딩과 버전·세션·방문·LP·대상·행동을 확인한다. 한국어 원문을 출력하는 PowerShell Live 스크립트는 UTF-8 모드를 명시한다.

`HandleRecordSelected`가 공식 카탈로그에서 LP를 확인하고 `SetRecord`에 넘기면 기존 점수 판정을 실행한다. 점수가 확정되는 `SetRawScoreAvailable` 직후 요청을 시작한다. Preview는 이 지점을 실행하지 않는다. 일반 UI에서 LP 확정 후 State는 턴테이블 준비로 전환된다. 방어적으로 그 방문에 다른 LP 확정이 들어오면 진행 중 응답을 폐기하고 같은 방문을 다시 청구하지 않는다.

공급자 제한은 38초, HTTPS 프록시 읽기 제한은 41초, Unreal 요청 전체와 응답 활동 제한은 43초다. Result는 도착한 유효 응답만 적용하고, 그 시점에 응답이 없으면 승인 대사와 추천 등급 몽타주를 즉시 사용한다. 빠른 종료, Title 복귀, New Game의 취소는 늦은 응답을 반영하지 않는다. Live 적용 확인 후에도 감상 시간과 시간 제한, Fallback 계약을 유지했다. [공식 요청 스펙](https://docs.exaone.ai/ko/docs/k-exaone-2.5) · [운영 설정](../../Scripts/LLM/README.md)

Unreal에서 응답을 폐기한 뒤에도 이미 발송한 공급자 호출이 제한 시간까지 실행될 수 있다. 기존 호출량·추정 토큰 예약은 원장에 남는다.

## 8. Live 기준 데이터

아래는 사용자가 앞서 직접 확인한 비교용 값이다. 섹션 12의 Phase 6B Live 6건에는 포함하지 않았다.

| 시험 | 지연 | Prompt / Completion / Reasoning | 결과 |
| --- | ---: | --- | --- |
| A 기본 API | 0.885초 | 21 / 25 / 22 | HTTP 200, OK |
| B 기존 NPC | 17.149초 | 589 / 512 / 512 | HTTP 200, length, 최종 대사 0자 |
| C 경량 A/B | 25초 제한 | 미계측 | HTTP 504 |
| D Practice 11 | 13.411초 | 97 / 448 / 409 | stop, JSON 생성. PowerShell 표시에서 한국어 깨짐 |
| E UTF-8 생성 | 30.533초 | 90 / 822 / 779 | stop, 한국어 JSON 생성. 대사에 내부 등급 BEST 노출 |

공식 API는 1,024토큰에 추론을 포함한다. 사용자 표본 두 건의 시간 차이는 약 17.12초다. 표본 수로 평균·p95나 실제 Result 전 도착률을 일반화할 수 없다. 사용자 제공 E 응답은 새 검증에서 내부 등급 노출로 거절된다. [공식 모델 스펙](https://docs.exaone.ai/ko/docs/k-exaone-2.5)

## 9. API 보안과 제3자 배포

공급자 키는 Backend 전용이다. 루프백, 접속 코드, 요청 크기 1 KiB, 스키마·UTF-8 검증, SQLite 영속 중복 방지, 4개 공용 upstream 슬롯과 비용 상한을 유지한다. 기본 배포 상한은 초당 1, 분당 20, 초대 코드 및 세션당 16, 총 320회와 추정 1,474,560토큰이다. v2는 실제 요청 바이트 수에 프레이밍 256과 출력 1,024를 더해 예약한다. 개발 Live 원장은 수명 총 20회, 코드당 16회다. 별도 계정 제한은 사용자 확인 기준 초당 1, 분당 60, 일당 86,400회다. 자동 재시도는 없다.

공급자 약관 2조 1항은 제품 연동을 통한 제3자 모델 호출을 제한한다. 외부 사용 여부는 서면 승인과 운영 HTTPS를 확인한 뒤 별도로 판단해야 한다. 이번 작업은 외부 승인 플래그를 활성화하지 않았다. [공급자 이용약관](https://docs.exaone.ai/ko/terms/terms-of-service)

## 10. Live 검증 절차 참고

아래 명령은 기존 개발자 검증 절차의 참고 기록이다. 이번 종결 검증은 사용자가 이미 실행한 표본과 보존된 로그를 사용했다. 첫 진단은 D BEST, A GOOD, E POOR를, 재방문 진단은 POOR→BEST, BEST→POOR와 J를 대상으로 한다.

```powershell
.\Scripts\LLM\validate-generative-live.ps1
.\Scripts\LLM\validate-generative-live.ps1 -Suite revisits
.\Scripts\LLM\validate-generative-live.ps1 -Serve
```

서버를 실행한 뒤 키가 없는 별도 PowerShell에서 같은 개발용 접속 코드를 설정하고 메인 맵을 연다.

```powershell
$env:RECORDSHOP_LLM_URL = 'http://127.0.0.1:8765/v2/npc-reaction'
$env:RECORDSHOP_PLAYTEST_CODE = $env:RECORDSHOP_PLAYTEST_INVITES
& 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe' (Join-Path $PWD 'RecordShop.uproject') '/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox' -log
```

PIE의 적용 확인 기준은 Result UI 결과와 `NPC result source=live ready=1`, 몽타주 이름이다. 이번 종결 작업의 로그 조회는 저장된 파일에서 이 항목만 추출했다. [Live 검증 스크립트](../../Scripts/LLM/validate-generative-live.ps1)

```powershell
rg -n -o 'NPC (reply status=[0-9]+ valid=[01] elapsed_ms=[0-9]+|result source=(live|fallback) ready=[01] elapsed_ms=[0-9]+ montage=\w+)' Saved/Logs/RecordShop.log
```

## 11. Backend와 메인 맵 검증

Backend 단위·HTTP 테스트 27건이 통과했다. 두 경로의 중복 요청 차단, 320회 원장 상한, 실사용 원장 초기화 없이 재기동, 401/403·429·5xx·시간 초과, 키 없음, 잘린 응답, 멀티바이트 디코딩 및 한국어 전송을 포함한다. 카탈로그의 현재 선택·이전 선택 조합 4,152건을 로컬에서 구성해 Mock 계약을 검증했다. 공급자 요청은 1,090~1,410바이트, 최대 요청의 토큰 예약량은 2,690이었다. 공급자 과금 토큰을 측정한 값은 아니다. [Backend 테스트](../../Saved/Phase6B/backend-final-tests.txt)

실제 Production 맵의 10개 고객 모델과 16개 정규 방문 배정을 검증했다. 12곡의 192개 추천 결과와 72개 재방문 경로를 Result UI 및 기억 라우팅에서 대조했다. Production 및 GameMode 종속 패키지 549개에서 로드 누락, Redirector, Blueprint 컴파일 실패는 각각 0건이었다. [모델과 스케줄](../../Saved/MVPCompletion/20261203T051052Z-phase6b-models.json) · [192개 결과와 72개 기억](../../Saved/MVPCompletion/20261203T051052Z-phase6b-matrix.json) · [종속성과 컴파일](../../Saved/MVPCompletion/20261203T051052Z-phase6b-dependencies.json)

최종 Editor DLL을 작업 프로젝트에 적용한 뒤 설치 스크립트를 한 번 더 실행했다. Blueprint와 카탈로그를 다시 대조했고 추가로 저장한 자산은 0개였다. [설치 재실행 결과](../../Saved/Phase6B/install-idempotence.json)

정규 고객 자산·애니메이션·방문 배정 파일과 기준 Shipping 파일의 SHA-256 382개가 동일했다. 이 중 Shipping 아카이브 파일은 87개다. 보존된 실제 매장 보행 캡처에서 D~J의 72자세를 신발 웨이트와 바닥 위치로 다시 계산한 접지 오차는 −0.065~0.000 cm였다. 이 수치는 보존된 보행 자세의 재계산이다. Phase 6B 메인 맵의 입장·퇴장과 Result 몽타주는 별도로 검증했다. [보호 파일 해시](../../Saved/Phase6B/protected-after.json) · [접지 재계산](../../Saved/Phase6B/FootContact/recomputed-preserved-baseline.json)

## 12. 한국어 Result와 몽타주 적용 근거

### EXAONE Live · Development Editor PIE

사용자가 수행한 Phase 6B Live 검증에서 진단 3건과 실제 PIE 게임 요청 3건, 총 6/6건이 유효한 응답을 받았다. 아래 Backend HTTP 상태, JSON과 허용 행동 검증, 지연 값은 사용자 제공 계측이다. Unreal의 수신·Result 상태와 적용 몽타주는 저장된 `RecordShop.log`에서 대조했다.

| 게임 요청 | Backend HTTP / JSON·행동 / 응답 시간 | Unreal 수신 | Unreal Result | 적용 몽타주 |
| --- | --- | --- | --- | --- |
| 1 | 200 / 통과 / 33,369.44 ms | Result 시점에 준비되지 않음 | fallback, ready=0, 24,584 ms | 없음 (`None`) |
| 2 | 200 / 통과 / 26,433.50 ms | 200, valid=1, 26,464 ms | live, ready=1, 168,864 ms | `AM_ThoughtfulHeadNod` |
| 3 | 200 / 통과 / 19,448.20 ms | 200, valid=1, 19,462 ms | live, ready=1, 31,726 ms | `AM_Thankful` |

첫 요청은 결과 화면이 응답을 기다리지 않고 기존 반응으로 진행한 사례다. 두 번째와 세 번째 요청은 EXAONE 응답의 실제 Unreal 행동 적용을 확인했다. 이번 PIE 표본에서는 2건 적용과 1건 Fallback이 관측됐다. Result까지 168.864초인 사례를 포함하므로 이 표본으로 일반 플레이 적용률을 산정하지 않았다. 실제 재방문 Live 검증도 미완료다. [지연 Fallback 로그](../../Saved/Logs/RecordShop.log#L2523) · [Live 적용 1 로그](../../Saved/Logs/RecordShop.log#L2731) · [Live 적용 2 로그](../../Saved/Logs/RecordShop.log#L2759) · [정제된 검증 기록](../../Saved/Phase6B/live-integration-closeout.json)

### Mock 및 격리 PIE

실제 메인 맵의 B 첫 방문은 〈네온 질주〉에 대한 Mock 한국어 반응과 승인된 다음 행동을 Result에 함께 표시했다. 게임의 BEST 점수와 등급이 유지됐고, 활성 몽타주는 기본 `AM_FistPump` 대신 `AM_HappyHandGesture`였다. D 첫 방문도 〈남겨 둔 쉼표〉에 대한 합니다체 문장이 표시됐고, 기본 `AM_ThoughtfulHeadNod` 대신 `AM_HappyHandGesture`가 재생됐다. 두 사례 모두 Mock이다. [B Result 720p](../../Saved/MVPCompletion/20261203T051247Z-phase6b-week-mock-B1-result.png) · [D Result 720p](../../Saved/MVPCompletion/20261203T051247Z-phase6b-week-mock-D1-result.png)

B 사례의 Unreal 로그에서 선곡 확인 후 응답까지 1.313초, Result까지 21.256초였다. 응답은 턴테이블 뚜껑과 받침 조작 사이에 도착했다. 이 값은 로컬 Mock과 해당 테스트 동작에 대한 측정이다. [실제 PIE 로그](../../Saved/MVPCompletion/20261203T051247Z-phase6b-week-mock.log)

최종 Editor 바이너리로 격리 PIE 48개 케이스를 통과했다. 31.011초 뒤 도착한 v2 Mock은 Result 시 한국어와 허용 몽타주를 적용했다. 무응답에는 43.003초에 Unreal 제한이 동작했다. 잘못된 응답 버전 숫자·타입, 내부 등급, 행동·대상, 세션·방문·음반, LP 재선택, 중복, Title/New Game 취소 및 늦은 응답을 검사했다. 스텁은 공급자 과금이나 지연 분포를 측정하지 않는다. [격리 테스트 결과](../../Saved/MVPCompletion/20261203T052319Z-phase6b-client-final.json) · [31초 응답과 43초 제한 원시 로그](../../Saved/MVPCompletion/20261203T052319Z-phase6b-client-final.log)

## 13. Windows Shipping

새 아카이브는 `Saved/Phase6B/Win64Shipping-Phase6B/Archive`에 생성했다. Unreal Cook·Stage·Package·Archive가 종료 코드 0으로 끝났다. Cook 오류 0건, 경고 107건이었다. 아카이브는 29개 파일과 649,904,354바이트다. Production 원본과 대조한 Cook 자산 96개에는 메인 맵, Day Lighting, 12곡·12커버, 고객 Blueprint 및 신규 방문 데이터가 포함됐다. [Windows 실행 파일](../../Saved/Phase6B/Win64Shipping-Phase6B/Archive/RecordShop.exe) · [패키지 검증](../../Saved/Phase6B/Win64Shipping-Phase6B/package-result.json) · [UAT 로그](../../Saved/Phase6B/Win64Shipping-Phase6B/uat-stdout.txt)

아카이브의 Shipping 실행 파일을 D3D12, 1280×720 및 1920×1080에서 각각 60초 부팅했다. 두 실행에서 아카이브의 D3D12Core DLL과 프로세스별 WDDM 3D 활동을 확인했고 크래시는 0건이었다. 부팅 검사 범위는 오프스크린 실행이며 Shipping 프레임 시간은 계측하지 않았다. [720p](../../Saved/Phase6B/Win64Shipping-Phase6B/D3D12-1280x720-20261203T052544Z/result.json) · [1080p](../../Saved/Phase6B/Win64Shipping-Phase6B/D3D12-1920x1080-20261203T052648Z/result.json)

Stage와 Archive에서 파일 29개의 SHA-256이 일치했다. 배포 실행 파일에서 공급자 키 환경 변수명, 공급자 URL, 외부 승인 플래그 문자열을 발견하지 않았다. 아카이브에 Backend 스크립트, SQLite 원장, 개발자 맵은 포함되지 않았다. [Stage/Archive 해시](../../Saved/Phase6B/Win64Shipping-Phase6B/stage-archive-verification.json)

## 14. 전체 게임 회귀와 적용률

실제 메인 맵 Mock 회귀에서 Tutorial 포함 17 Cycle, 정규 History 16건, 재방문 기억 6건과 Day 1~7을 완료했다. Tutorial History 0건, LP Preview, 물리 턴테이블, Audio Handoff, 반복 완료 이벤트 무시, FinalStoryEvent 1회, Ending과 Credits를 거쳐 Title로 돌아오는 구간과 새 세션의 Tutorial까지 검증했다. 완곡 B2는 84.09초, 빠른 종료 C2는 1.61초였다. 10개 정규 고객의 모델·진입·퇴장 및 결과 몽타주를 실제 경로에서 확인했다. [Mock 전체 플레이 결과](../../Saved/MVPCompletion/20261203T052214Z-phase6b-week-mock.json)

Mock 원장에는 정규 방문 16건이 등록됐다. Result 직전 응답 준비 및 적용은 16/16(100%), Fallback은 0/16(0%)이었다. 8건에서 같은 고객의 다른 허용 몽타주가 등급 기본 몽타주를 대신 재생됐다. Unreal이 관찰한 로컬 응답은 0.089~3.374초, 중앙값 0.145초였다. 요청부터 Result까지는 중앙값 20.426초였다. 로컬 한 세션 측정이므로 공급자 응답 시간과 실사용 도착률을 추정하는 데 사용하지 않았다. [Unreal 계측 로그](../../Saved/MVPCompletion/20261203T052214Z-phase6b-week-mock.log) · [Backend HTTP 계측](../../Saved/Phase6B/1796275333-week-backend.jsonl)

| 방문 | Result에 적용된 Mock 대사 | 동작 |
| --- | --- | --- |
| B 첫 방문 BEST | 〈네온 질주〉, 귀에 편하게 들어와요. | Happy |
| E 첫 방문 POOR | 〈토요일의 발걸음〉, 제가 찾던 소리와는 달라요. | HeadShake |
| A 두 번째 방문 POOR | 지난번엔 〈새벽의 찻집〉도 들었지. 〈오래된 미래〉, 내가 찾던 결은 아니군. | Dissatisfied |
| D 첫 방문 BEST | 〈남겨 둔 쉼표〉, 잠깐 쉬어 가기 좋습니다. | Happy |
| J 마지막 방문 GOOD | 〈토요일의 발걸음〉, 마음에 드는 구석이 있어요. | Nod |

초기 Mock 실행의 완곡 검사는 동시 렌더·Cook 중 게임 시계가 오디오 경과와 달라 중단됐다. 재실행에서는 자연 종료를 직접 관찰하고 게임 시계와 벽시계를 함께 기록했다. Mock 재실행의 게임플레이 검증과 PIE 종료 절차는 끝났으나, 호스트가 15분에 Editor 프로세스를 종료해 호스트 종료 상태는 실패로 기록됐다. [초기 결과](../../Saved/MVPCompletion/20261203T051247Z-phase6b-week-mock.json) · [재실행 호스트 상태](../../Saved/MVPCompletion/20261203T052214Z-phase6b-week-mock-process.json)

Backend가 없는 오프라인 전체 재실행은 프로세스 종료 코드 0으로 통과했다. 17 Cycle, 정규 History 16건과 재방문 기억 6건, FinalStoryEvent 1회, 오디오·턴테이블 흐름, Skip Credits, Title과 New Game 및 재시작 Tutorial을 확인했다. 정규 방문 16건 모두 승인된 대사와 등급 기반 반응으로 진행했다. 완곡은 83.97초, 빠른 종료는 1.57초였다. 오프라인 첫 실행은 J 방문 중 15분 호스트 제한에 걸렸고, 렌더링 없이 수행한 중간 재실행은 화면 좌표가 필요한 물리 턴테이블 시험에 도달하지 못했다. 최종 재실행은 D3D12 720p와 30분 호스트 제한을 사용했다. [오프라인 전체 결과](../../Saved/MVPCompletion/20261203T053424Z-phase6b-offline-retry.json) · [종료 상태](../../Saved/MVPCompletion/20261203T053424Z-phase6b-offline-retry-process.json)

## 15. 판정

| 항목 | 상태 | 근거 |
| --- | --- | --- |
| A. Production Implementation | PASS | 실제 메인 맵에 점수 확정 시 비동기 요청, Result 대사, 몽타주 및 즉시 Fallback 연결 |
| B. Backend Tests | PASS | 27건, 320회 원장 상한, legacy 비교 경로 및 v2 계약 포함 |
| C. Mock / Offline Regression | PASS | Mock·Offline 각각 17 Cycle, 격리 PIE 48건 및 독립 Production 192+72 경로. Mock 호스트 종료 제한은 섹션 14 참조. |
| D. Live API Response | PASS (6/6) | 사용자 실행 진단 3건과 실제 게임 요청 3건을 포함한다. |
| E. Live Unreal Integration | PASS (2건) | 실제 Development PIE Result에서 `source=live`, `ready=1`과 적용 몽타주 2건을 로그로 확인했다. |
| F. External Deployment Readiness | BLOCKED | 제3자 호출 승인과 운영 HTTPS 미확인. |

**Delayed Response Fallback은 PASS (1건)**이다. **일반 플레이 적용률은 미확정**, **실제 재방문 Live 검증은 미완료**다.

종결 작업은 기존 로그와 사용자 계측으로 문서와 검증 기록을 갱신했다. 추가 API 호출, Production 변경 또는 재패키징은 수행하지 않았다. 감상 시간과 Timeout 및 Fallback 계약을 유지했다.
