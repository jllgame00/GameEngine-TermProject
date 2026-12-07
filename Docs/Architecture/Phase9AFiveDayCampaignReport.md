# RecordShop Phase 9A — 닷새 운영 캠페인

작업 브랜치는 `feature/final-game-completion`, 승인 기준점은 `4865986dae237582bd86c8aec9a1170e4ee133e2`다. 기존 7일 일정과 LLM 카탈로그의 개발 기록은 해당 커밋에 있다. 7일 카탈로그의 경로는 `4865986:Scripts/LLM/catalog.json`이다.

**최종 신규 고객 스토리 승인 PENDING**  
**최종 신규 캐릭터 통합 PENDING**

## 활성 방문 일정

| 영업일 | 순서 | 임시 슬롯 |
| --- | --- | --- |
| Day 1 | `A_Visit1` → `B_V1` | |
| Day 2 | `C_V1` → `E_V1` | `NewCustomer01` |
| Day 3 | `A_Visit2` → `B_V2` | |
| Day 4 | `C_V2` → `H_V1` | `NewCustomer02` |
| Day 5 | `A_Visit3` → `B_V3` → `J_V1` | `NewCustomer03` |

튜토리얼은 영업일 시작 전 한 번 진행된다. 정규 방문은 고유 고객 6명, 11회이며 튜토리얼까지 12 Cycle이다. 추천 이력에는 정규 방문을 기록한다.

A/B는 각 3회, C는 2회로 재방문 번호와 순서를 유지했다. A의 친구와 대화, B의 영상 편집, C의 공방·수업 서사와 이전 추천을 읽는 경로를 유지했다. 대화 원문·결과 원문·고객 외형·애니메이션에 날짜 변경으로 인한 수정은 없었다. A2의 ‘며칠 전’은 친구와 이야기한 시점이며 이전 가게 방문일을 특정하지 않는다.

E가 계산대에 연필을 남기고 H가 그 연필을 빌리는 연결을 Day 2 → Day 4에 배치했다. J는 Day 5 마지막 손님이다. J 퇴장과 당일 정산을 거쳐 엔딩이 이어지며, 기존 최종 LP 유지 및 Title 이동 시 오디오 정리 경로를 사용한다. D/F/G/I의 내러티브·대화 자산도 보존했다. 최종 자료 수령 후 E/H/J의 세 슬롯을 교체한다.

## 변경된 날짜 참조

- `DA_TemporaryWeek.Days`가 Day 1~5만 참조한다. 각 Day 큐의 순서와 방문의 `Day`, `OrderInDay`를 맞췄다. `DA_Day06`·`DA_Day07`은 기존 에셋으로 남겼다.
- `BP_GameFlowManager`의 프롤로그와 엔딩 문구에서 ‘일주일’을 ‘닷새’로 바꿨다. 부모님 대신 가게를 맡는 설정과 나머지 문장은 유지했다.
- Day 4의 시작 표제는 ‘마지막 날을 앞두고’, Day 5는 ‘마지막 영업’이다. 마지막 영업 전날의 마감 문장을 Day 4로 옮겼고 기존 Day 6·7 전용 표제 분기를 제거했다.
- HUD와 Day 전환 위젯의 초기 표시를 `DAY 1 / 05`로 바꿨다. 실제 HUD 분모, Day Review, 마지막 날 및 `FinalStoryEvent`의 종료 판정은 기존 일정 배열 길이를 사용한다. Title·Credits 문구, UI 레이아웃과 카메라를 유지했다.
- 과거 7일 마이그레이션·원장과 Day 7 전용 I/J 검증의 기준은 `4865986`이다. 6슬롯·E/F/G/H 전체 출현을 검사하는 구형 Record Expansion Gate도 당시 기준에서 실행한다. 현재 일정은 `validate_day_schedule.py`, `validate_narrative_contract.py`, `validate_phase5a_recommendation.py`, `validate_day_week.py`로 검증한다.

## 최종 자료 입력 형식

슬롯별로 UTF-8 JSON이나 기존 대화 테이블 형식으로 전달한다. 아래 정보를 기존 에셋에 연결한다.

| 자료 | 형식 및 연결 위치 |
| --- | --- |
| 식별과 순서 | 고유 `CustomerID`, 고유 `SequenceID`(HTTP `visit_id`), `VisitNumber=1`, Day/Order 슬롯. `BP_CustomerVisitDefinition`의 `CustomerClass`, `Narrative`, `IsPlaceholderContent`를 갱신한다. |
| 표시와 캐릭터 | 표시 이름, 성격, 방문 상황, 외형 자산과 `BP_Customer` 파생 Blueprint 경로, 실제 모델과 AnimBP. |
| 요청과 대화 | `SourceTable` 경로, 행 ID·화자·본문·종료 표시, `OrderedRows`, 요청 문장, 승인 후 `ReviewStatus=READY`. 단독 방문의 메모리 방문 배열은 비운다. |
| 취향 | `TargetMoodOverride`, `TargetGenreOverride`, `TargetThemeOverride`, 필요 시 `CandidateRecordIDs`. 기존 LP ID와 추천 태그를 사용한다. |
| 결과와 퇴장 | `ResultBestText`, `ResultGoodText`, `ResultPoorText`, `ExitText`, 등급별 다음 행동 문장, 12곡의 결과 원문. 현행 Result의 `RecordAwareReactions`와 카탈로그의 LP별 결과에 같은 방문 키를 쓴다. |
| 생성 반응 | 카탈로그에 `voice`, `story`, `request`, `generative_situations`를 입력한다. `generative_actions`의 BEST/GOOD/POOR 값은 캐릭터의 `BestReactionMontage`, `GoodReactionMontage`, `PoorReactionMontage`와 대조한다. |

신규 자료 수령 후에는 임시 E/H/J 큐 참조를 승인 에셋으로 교체한다. 카탈로그 내보내기 입력은 `phase5a_reaction_content.py`의 `VISITS`(요청·등급별 다음 행동)와 `install_phase6_npc_reactions.py`의 `VOICE`(고객 말투)에도 같은 ID로 등록한다. `generative_situations`에는 새 Sequence ID를 등록하고, 일정 및 Mock 검증 샘플도 새 ID와 함께 갱신한다. 이후 신규 고객 3명의 36개 LP 결과, Mock 행동·Montage, 화면 표기와 입·퇴장을 대조한다. 마지막 슬롯의 퇴장부터 FinalStoryEvent와 엔딩까지 다시 검증한다.

## LLM 카탈로그

활성 Sequence ID 11개와 날짜를 Unreal 큐와 대조했다. 비활성 `D_V1`, `D_V2`, `F_V1`, `G_V1`, `I_V1`은 HTTP에서 `invalid_selection`으로 거부되며 할당량을 사용하지 않는다. 이전 기록은 같은 고객의 앞선 방문 순서 및 LP 추천 등급과 대조한다. E/H/J의 `Happy / Nod / Dissatisfied`는 실제 `AM_HappyHandGesture / AM_ThoughtfulHeadNod / AM_Angry`에 대응한다.

`POST /v2/npc-reaction`, `k-exaone_v2.5`, `reasoning_effort=low`, `max_tokens=1024`, 최대 160자, `say/action/target`, 서버 키 보관과 기존 요청 제한을 사용한다. 비동기 응답, Result 진입 확정, 늦은 응답 폐기 및 Fallback을 맡는 네이티브 소스는 그대로 사용한다.

## 회귀 검증

| 검증 | 실제 결과 |
| --- | --- |
| Blueprint Compile / Asset Dependency | 메인 맵과 GameMode에서 577 패키지, Blueprint 38개 컴파일. 로드 누락·리다이렉터·컴파일 실패 0. [의존성 원장](../../Saved/Phase9A/dependencies-final.json) |
| 일정·내러티브 | 활성 11개 방문과 LLM ID·날짜·순서 일치. 튜토리얼 포함 12개 대화 행 경로가 실제 테이블을 참조. 최종 위젯 기본 문구에서 기존 7일 표기 없음. [일정](../../Saved/Phase9A/schedule2.json) · [대화 경로](../../Saved/Phase9A/narrative-final.json) · [위젯 기본 문구](../../Saved/Phase9A/widget-text-final.json) |
| Offline 전체 | 5일, 12 Cycle, 이력 11, 재방문 기억 5, FinalStoryEvent 1회. 고객 입·퇴장, Day 5 엔딩, Credits, Title 및 새 세션의 튜토리얼→Day 1을 확인. [Offline](../../Saved/Phase9A/offline2.json) |
| Mock 전체 | 동일한 5일 경로와 결과. 루프백 HTTP 정규 요청 11건, 생성 대사 표시 11건, 네이티브 적용 Montage 11건의 순서·행동 일치. [Mock](../../Saved/Phase9A/mock2.json) · [HTTP·Montage 대조](../../Saved/Phase9A/mock-http-montage.json) |
| 추천·재방문 | 정규 방문별 전체 12곡 점수·결과 132개. 재방문 5개에 대해 직전 방문의 12곡을 모두 시도해 60경로 확인. 오인 이력, 이력 없음, 등급별 기억과 결과 분기를 기존 검증 방식으로 확인. [점수·기억 원장](../../Saved/Phase9A/matrix2.json) |
| LP·턴테이블·Audio Handoff | 두 전체 주행에서 각기 실제 LP 12종과 물리 조작 5단계, 카메라, 기본 감상, B2 완곡, C2 빠른 종료, 겹침 없는 매장 BGM 복귀를 확인. 최종 에셋의 별도 엔딩 오디오 테스트 10경로까지 통과. [오디오·엔딩](../../Saved/Phase9A/ending-final.json) |
| LLM Backend | 단위·로컬 HTTP 테스트 30개 통과. Unreal에서 다시 내보낸 활성 카탈로그가 현재 JSON과 일치. [Backend](../../Saved/Phase9A/backend-final2.stderr) · [카탈로그 대조](../../Saved/Phase9A/catalog-export.json) |

Offline·Mock 전체 주행은 격리 PIE에서 수행했다. 이 두 주행의 후속 변경은 위젯에 남아 있던 7일 기본 문구를 정리한 것으로, 최종 에셋에서 문구 재로드·의존성 컴파일과 별도 엔딩 오디오 10경로를 다시 확인했다. 실제 EXAONE 호출, Shipping 패키징, 기존 Shipping 아카이브 갱신은 수행하지 않았다.

## Production 변경 파일

아래는 보고서 자신을 포함한 정확한 변경 목록이다. 비교 목록 밖의 기준 파일 1020개는 후보와 기준점의 SHA-256이 일치했다. [변경 전후 SHA-256](../../Saved/Phase9A/production-changes.json)

- `Content/RecordShop/Core/Flow/BP_GameFlowManager.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day01.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day02.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day03.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day04.uasset`
- `Content/RecordShop/Data/Schedule/DA_Day05.uasset`
- `Content/RecordShop/Data/Schedule/DA_TemporaryWeek.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_B_1.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_B_2.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_B_3.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_C_1.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_C_2.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_E_1.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_H_1.uasset`
- `Content/RecordShop/Data/Schedule/DA_Visit_J_1.uasset`
- `Content/RecordShop/UI/HUD/WBP_DayTransition.uasset`
- `Content/RecordShop/UI/HUD/WBP_ExploreHUD.uasset`
- `Content/RecordShop/UI/Listening/WBP_Listening.uasset`
- `Content/RecordShop/UI/Prologue/WBP_Prologue.uasset`
- `Scripts/LLM/README.md`
- `Scripts/LLM/backend.py`
- `Scripts/LLM/catalog.json`
- `Scripts/LLM/test_backend.py`
- `Scripts/LLM/test_five_day_catalog.py`
- `Scripts/Unreal/ending_content.json`
- `Scripts/Unreal/history_validation_support.py`
- `Scripts/Unreal/install_phase2_hud.py`
- `Scripts/Unreal/install_phase6_npc_reactions.py`
- `Scripts/Unreal/install_phase9a_campaign.py`
- `Scripts/Unreal/install_prologue_tutorial.py`
- `Scripts/Unreal/phase3_day_content.json`
- `Scripts/Unreal/phase3_day_validation_support.py`
- `Scripts/Unreal/phase4c_validation_support.py`
- `Scripts/Unreal/phase9a_mock_validation.py`
- `Scripts/Unreal/prologue_validation_support.py`
- `Scripts/Unreal/test_ending_source.py`
- `Scripts/Unreal/test_phase3_day_source.py`
- `Scripts/Unreal/validate_adaptive_record_shelf.py`
- `Scripts/Unreal/validate_day_schedule.py`
- `Scripts/Unreal/validate_day_week.py`
- `Scripts/Unreal/validate_ending_runtime.py`
- `Scripts/Unreal/validate_ending_week.py`
- `Scripts/Unreal/validate_mvp_dependencies.py`
- `Scripts/Unreal/validate_narrative_contract.py`
- `Scripts/Unreal/validate_phase5a_recommendation.py`
- `Docs/Architecture/Phase9AFiveDayCampaignReport.md`
