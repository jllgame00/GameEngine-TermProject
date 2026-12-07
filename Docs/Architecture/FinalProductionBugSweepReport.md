# RecordShop 최종 Production 버그 검수

## Git 기준

작업 브랜치는 `feature/prologue-ending-polish`, 시작 HEAD는 `8b200ee3b526102f3c8e639e8dde188b5c18ceed`다. 원격 develop은 `41be26bed488976ef95ae75dccdc9bfcb24297c5`이며 HEAD의 조상이다. develop 쪽 0, 작업 브랜치 쪽 2커밋이었다. PR #22는 develop 대상이며 시작 시 OPEN, 미병합 상태였다. 시작 시 Git이 표시한 파일 변경은 0건이었다. ArtSource 하위 폴더의 기존 접근 권한 경고 1건이 있었다. [PR #22](https://github.com/jllgame00/GameEngine-TermProject/pull/22)

외부 서브레벨과 조명 4개, 턴테이블 액터와 선택 위젯은 수정 전 PR과 develop의 Git 객체가 일치했다. Result와 대화의 입력 경로를 소유한 GameFlow와 선반은 기존 PR 변경 목록에 포함된다. 해당 입력 문제의 최초 도입 시점은 확인되지 않았다.

## 환경과 조명

| 심각도 | 문제와 실제 원인 | 수정 | 판정 |
| --- | --- | --- | --- |
| P1 | 맞은편 건물은 창이 거의 사라지고 표면에 작은 불규칙한 조각만 남았다. 기존 Cube 벽과 창·쇼윈도 장식 80개의 길 쪽 면이 Y = −2000 cm에 겹쳤다. 동일 변환의 중복 메시 액터는 없었다. | 기존 장식을 +Y로 2 cm 옮겼다. 장식 깊이 4 cm 중 2 cm는 벽에 남고 기존 메시·재질·LOD·충돌을 유지한다. | **FIXED** |
| P1 | 출입문 안쪽에서 `THANK YOU`와 마감 문구가 문틀에 잘렸다. 팻말 X 범위 −30…30 cm가 가운데 문틀 −4…4 cm를 가로질렀다. | 팻말과 양면 글씨를 X +40 cm로 옮겼다. 판이 한쪽 유리문 안에 놓이며 기존 문구를 유지한다. | **FIXED** |
| P1 | 런타임 조명 및 OPEN/CLOSED 중복 의심 | Morning, Rain, Sunset, Closing에서 해당 프리셋 하나와 해당 양면 텍스트 두 개만 활성화됐다. | **NOT_REPRODUCED** |
| P1 | 창 유리의 투명 정렬, 누락 재질·LOD, 외부 그림자 이상 의심 | 기존 재질과 유리 상태에서 깊이 보정만으로 창 경계가 복원됐다. 점검한 렌더에서 별도 파손은 발견하지 못했다. | **NOT_REPRODUCED** |

동일 카메라 위치의 수정 전후 실제 1280×720 PIE 렌더 32장씩을 대조했다. 네 프리셋에서 맞은편 창 경계가 복원됐고 출입문 안팎에서 팻말 전체를 볼 수 있다. 정면, 쇼윈도, 도로와 보도, 장식물, 내부 선반·카운터·턴테이블·스피커·벽과 바닥을 살폈다. 검사용 카메라는 저장하지 않았다. 외부 수정은 외부 맵과 네 조명 서브레벨에 적용했다. 별도 천장 보정에 사용한 메인 맵 변경은 아래에 기록했다. [맞은편 건물](../../Saved/ProductionSweep/opposite-comparison.jpg) · [출입문 안](../../Saved/ProductionSweep/door-inside-comparison.jpg) · [출입문 밖](../../Saved/ProductionSweep/door-outside-comparison.jpg) · [쇼윈도](../../Saved/ProductionSweep/window-left-comparison.jpg) · [가게 정면](../../Saved/ProductionSweep/storefront-comparison.jpg)

- [Before 원본 목록과 계측](../../Saved/MVPCompletion/20261130T052237Z-sweep-env-red.json) · [After 원본 목록과 계측](../../Saved/MVPCompletion/20261130T052434Z-sweep-env-green.json) · [After 프로세스 판정](../../Saved/MVPCompletion/20261130T052434Z-sweep-env-green-process.json)
- [Editor API로 이동한 89개 액터](../../Saved/MVPCompletion/20261130T052351Z-sweep-env-fix.json) · [등록된 메시 및 텍스트 속성 차이](../../Saved/ProductionSweep/environment-delta.json)
- 에디터 액터 목록에는 네 프리셋의 텍스트가 조회됐다. 최초 등록된 Morning 텍스트만 실제 월드 변환을 보고했다. 프리셋별 표시는 PIE 스트리밍 상태와 실제 렌더에서 확인했다. Before의 종료 로그에는 테스트 종료 명령 순서 문제 한 건이 있었다. After는 PIE 종료를 확인하고 닫았다.



## Gameplay 입력과 카메라

| 심각도 | 재현과 원인 | 수정 | 판정 |
| --- | --- | --- | --- |
| P0 | 기존 Rendered PIE에서 Result UI 중 합성 이동으로 44.00 cm 이동했다. 창에 포커스가 있어도 컨트롤러 이동·시점 잠금을 소유하는 동작이 없었다. | 실제 모달 인스턴스를 한 번만 잠금 소유자로 등록한다. Continue나 종료 시 같은 인스턴스만 잠금을 해제한다. | **FIXED** |
| P0 | LP가 없는 상태에서 턴테이블 모달 1개가 열렸다. 기존 진입 경로가 현재 선택에 따른 조작 가능 여부를 검사하지 않았다. | 활성 판, 레코드 ID, 오디오, 완료 상태를 검사한다. 미선택일 때 모달 대신 `먼저 LP를 고르세요.`를 표시하고, 다음 손님 시작 시 이전 완료 선택을 정리한다. | **FIXED** |
| P0 | 대화 중 40.96 cm 이동과 8.40° 회전, 선반 UI 중 9.00° 회전, 턴테이블 UI 중 25.85 cm 이동과 8.70° 회전을 재현했다. | 같은 잠금 소유권을 Dialogue·선택·턴테이블·Result의 열기, 선택, Esc, Continue, 강제 닫기에 연결했다. 인터랙션 중복 호출도 차단하며 기존 프롤로그·엔딩 입력 경로를 사용한다. | **FIXED** |
| P1 | Results 첫 프레임에서 가구가 흐려지고 손님이 보이지 않았다. 연습 손님 기준 실제 카메라가 목표에서 287.92 cm 및 yaw 135.31° 어긋났다. 결과 표시와 동시에 0.15초 카메라 블렌드를 시작했다. | Result 카메라에만 즉시 컷을 적용했다. 기존 도착 구도와 대사, 감상, 종료 후 시점 복구를 유지한다. | **FIXED** |

새 잠금의 개별 PIE에서 대화·선택·턴테이블 합성 입력은 0.00 cm 및 0.00°였고, 미선택 시 모달 0개와 새 안내 문구를 읽었다. 이 분리 실행의 감상 이후 대기 제한 때문에 Result 개별 판정에는 별도 전체 흐름 증거를 사용한다. [기존 Result 재현](../../Saved/MVPCompletion/20261128T125715Z-experience-common-ux.json) · [수정 전 재현](../../Saved/MVPCompletion/20261130T052138Z-sweep-gameplay-runtime-red.json) · [수정 후 입력 개별 기록](../../Saved/MVPCompletion/20261130T052641Z-sweep-gameplay-focused.json) · [6개 Blueprint 저장](../../Saved/MVPCompletion/20261130T052521Z-sweep-gameplay-author-v2.json)

Result 블렌드와 모달 누출 경로는 PR 이전의 보관 그래프에도 있었다. 현재 브랜치가 바꾼 프로덕션 입력 구도를 재현한 기록과 분리해 기존 문제로 분류했다. [이전 GameFlow 그래프](../../Saved/TurntableBlocker/flow-graphs.json) · [카메라 분기 저장](../../Saved/MVPCompletion/20261130T053144Z-sweep-result-camera-save.json) · [Result 첫 프레임 이전](../../Saved/MVPCompletion/20261130T052656Z-sweep-full-week-TUTORIAL-result-first.png) · [Result 첫 프레임 이후](../../Saved/MVPCompletion/20261130T053228Z-sweep-final-week-TUTORIAL-result-first.png)

## UI와 연출 검수

**P2 · FIXED**. 연습 LP 창의 공통 추천 문구가 헤더와 카드 세 곳에서 반복됐다. `FormatRecordCard`가 붙이던 공통 세 번째 줄을 제거하고 헤더에 안내와 Esc를 유지했다. 음반 제목·아티스트·세 태그·커버·후보 수와 순서를 비교했다. 첫 시안에서 길게 쓰인 기존 제목과 태그가 다시 줄바꿈되는 문제를 확인하고 기존 텍스트 폭에 최솟값을 주었다. 최종 720p와 1080p 모두 `유월의 등불`, `함께 듣는 분위기`가 끊기지 않았으며, 세 후보 모두 두 줄이다. 자동 포커스, Esc, 기존 Hint 복귀도 확인했다. [720p Before](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-tutorial-selection.png) · [720p After](../../Saved/MVPCompletion/20261130T053151Z-sweep-record-ui-final-tutorial-selection.png) · [1080p Before](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-tutorial-selection.png) · [1080p After](../../Saved/MVPCompletion/20261130T053151Z-sweep-record-ui-final-1080-tutorial-selection.png) · [RS001–RS006 개별 검사](../../Saved/ProductionSweepRecordUI/after.json)

정지 프레임에서 타이틀·프롤로그·첫 이동·첫 대화·LP 선택·턴테이블 덮개와 조작·감상·결과·엔딩·크레딧의 구도를 검토했다. 첫 대화의 얼굴을 덮개가 가리는 현상은 검토한 장면에서 재현되지 않았다. 연속 이동의 발 미끄러짐과 화면 전환 중 한 프레임 수준의 관통은 정지 렌더로 판정하지 않았다. 타이틀부터 엔딩까지 실제 마우스 Hover/Pressed는 별도 QA로 남는다. [720p/1080p 선택과 두 종료 경로](../../Saved/MVPCompletion/20261130T053151Z-sweep-record-ui-final.json) · [분리 프로세스 판정](../../Saved/MVPCompletion/20261130T053151Z-sweep-record-ui-final-process.json)



## 변경 에셋

| 경로 | 에셋 |
| --- | --- |
| `Content/RecordShop/Maps/Greybox/` | `L_RecordShop_Greybox`, `L_RecordShop_Greybox_Exterior`, `L_RecordShop_Light_Morning`, `L_RecordShop_Light_Rain`, `L_RecordShop_Light_Sunset`, `L_RecordShop_Light_Closing` |
| `Content/RecordShop/Core/Flow/` | `BP_GameFlowManager` |
| `Content/RecordShop/Interaction/` | `Actors/BP_RecordShelf`, `Actors/BP_Turntable`, `Components/BPC_Interaction` |
| `Content/RecordShop/UI/` | `RecordSelection/WBP_RecordSelect`, `Turntable/WBP_Turntable` |

기존 액터 변환은 Unreal Editor 레벨 API로 저장했고, 입력과 Result 카메라는 Blueprint Graph Editor API에서 편집·컴파일했다. 카탈로그 후속 변경 시 공통 안내가 돌아오지 않도록 LP 선택창 작성 스크립트와 런타임 검사를 맞췄다. 외부·조명 생성 스크립트에도 해당 배치만 반영했다. `validate_day_week.py`에 입력 소유권, LP 미선택 차단, 고객 간 상태 정리 및 Result 중의 합성 이동·시점 테스트를 추가했다.

## 남은 시각·입력 QA

| 범위 | 심각도와 판정 | 확인 내용 |
| --- | --- | --- |
| 다리와 발, 걷는 중·전환 중 메시 접촉 | P1 **PARTIAL** | 실제 고객 경로, Montage 재생, 캡슐·메시의 위치 유지와 정지 렌더를 확인했다. 발 미끄러짐과 소품에 한두 프레임 닿는 문제는 연속 장면을 직접 관찰해야 한다. |
| 720p/1080p 네이티브 Hover·Click·Pressed와 포커스 복구 | P2 **BLOCKED** | 렌더와 합성 Slate 키 활성화 및 Esc를 검사했다. 실제 마우스는 물리 조작으로 확인한다. |
| 설명과 기존 연출 취향 | P3 **DEFERRED** | 첫 이동 안내의 체류 시간, 변주가 적은 크레딧과 거리에 더 많은 장식이 필요한지는 초회 플레이 피드백으로 판단한다. |



## 벽 상단과 천장 틈

**P1 · FIXED**. 매장 안에서 카운터 위로 파란 하늘이 긴 선처럼 비쳤다. 옆벽 두 개와 뒷벽의 상단 Z는 320 cm, 천장 아랫면 Z는 329 cm였다. 기존 벽 3개의 상단만 330 cm 높이로 올려 천장과 1 cm 겹치도록 했다. 바닥 높이와 가로 폭, 재질을 유지했다. 저장한 메인 맵을 새 에디터에서 다시 읽고 기존 Static Mesh Actor의 충돌 모드·Object Type·채널별 응답이 일치함을 확인했다. 동일 위치 1280×720 렌더에서 하늘 선이 사라졌다. [매장 Before](../../Saved/MVPCompletion/20261130T052434Z-sweep-env-green-Morning-interior.png) · [매장 After](../../Saved/MVPCompletion/20261130T053728Z-sweep-ceiling-render-Morning-interior.png) · [카운터 Before](../../Saved/MVPCompletion/20261130T052434Z-sweep-env-green-Morning-counter.png) · [카운터 After](../../Saved/MVPCompletion/20261130T053728Z-sweep-ceiling-render-Morning-counter.png) · [저장과 충돌 기준](../../Saved/MVPCompletion/20261130T053529Z-sweep-ceiling-save.json) · [새 에디터 검증](../../Saved/MVPCompletion/20261130T053636Z-sweep-ceiling-collision.json)



## 빌드와 성능

| 검증 | 판정 | 범위 |
| --- | --- | --- |
| Blueprint Compile · Dependency · Redirector | **PASS** | 최종 맵 기반 374개 패키지의 클로저 확인. Missing·Redirector·Compile Failure 0. |
| Win64 Development Cook | **PASS** | 769개 패키지, 오류 0, Cook 로그의 경고 집계 24. |
| Stage · Pak/IoStore · Package · Archive | **PASS** | 최종 Cook 결과로 아카이브를 만들었고 실행 파일과 NanumGothic 배포 고지를 확인했다. |
| D3D12 패키지 부팅 | **PASS** | 오디오 장치를 켠 상태에서 메인 맵·Exterior·Morning 스트리밍까지 확인했다. 관찰 뒤 테스트가 종료했으며 Blueprint 런타임 오류는 0. |
| 부팅 멈칫거림과 오디오 언더런 | **PARTIAL** | 최종 패키지 부팅에서도 메인 맵 로드 완료 전 Audio Buffer Underrun 1건을 확인했다. 이후 D3D12 PSO 대기 메시지는 최대 1600ms였다. 이 타이밍만으로 음향 끊김의 원인을 확정하기는 어렵다. 패키지 테스트 범위는 부팅이며 곡 재생 비교는 PIE에서 수행했다. |
| P1 VRAM 예산 초과 | **PARTIAL** | PIE 결과 화면의 엔진 오버레이에 651.117 MB 초과가 표시됐다. 이 경고는 텍스트 로그 검색으로는 검출되지 않았다. 패키지 부팅 로그에는 GPU 오류가 없었다. 독립 실행에서 실제 LP 주행 중 예산 초과 여부는 미검증이다. |

[최종 의존성](../../Saved/MVPCompletion/20261130T054221Z-sweep-complete-dependencies.json) · [Cook 판정](../../Saved/MVPCompletion/20261130T053636Z-sweep-prod-cook/result.json) · [Cook 로그](../../Saved/MVPCompletion/20261130T053636Z-sweep-prod-cook/stdout.txt) · [패키징 판정](../../Saved/MVPCompletion/20261130T053920Z-sweep-prod-package/result.json) · [D3D12 부팅 판정](../../Saved/MVPCompletion/20261130T053920Z-sweep-prod-package/packaged-final-streaming.json) · [D3D12 부팅 로그](../../Saved/MVPCompletion/20261130T053920Z-sweep-prod-package/packaged-final-streaming.log)

기존 6건의 PIE 언더런은 Listening 4건, Result 1건, Explore 1건 직후에 기록됐다. 이번 검수는 실제 청취나 오디오 쓰레드 원인 추적까지 수행하지 못했다. 오디오 및 그래픽 품질 설정은 유지했다. 이전 PIE와 배포본의 실행 조건이 다르며, 비교 중 호스트에서 다른 검증도 실행했다. 아래 주행 계측을 독립 런타임의 프레임 시간으로 사용하기는 어렵다. [기존 PIE 로그](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week.log)



## 턴테이블 접근 장애물

**P1 · PARTIAL**. 실제 선택과 E 입력을 사용하고, 평소에는 없는 BlockAll 벽을 접근선에 놓은 분리 시험을 했다. 캐릭터 캡슐은 벽 앞에서 정지했다. 다만 `BeginOwnerAlignment`는 충돌로 정지한 Y=215 cm 위치를 작업점으로 저장했다. 원래 작업점 Y=320 cm에서 105 cm 떨어진 상태에서도 한 실행에서 `OwnerContactReady`가 참이었다. 재실행에서는 덮개 버튼이 계속 비활성이었다. Esc 후 UI·커서·카메라·이동과 시점 잠금은 복구됐고 같은 LP를 유지한 채 다시 진입했다. 그 격리 실행은 덮개 활성화 확인에서 시간 초과했다.

별도 `COLLISION PROFILE [Custom] is not found` 경고도 반복됐다. 보관된 측면 접근에서 X 이동량 166 cm인 기존 정상 경로가 있어 정지점 오차에 단순 거리 제한을 걸면 정상 조작까지 막을 수 있다. 일반 Production 주행에서 장애물이 없는 접근과 조작은 검증했으며, 장애물의 접근 판정과 재시도는 미해결로 남긴다. [격리 재현](../../Saved/MVPCompletion/20261130T054109Z-sweep-blocked-approach-isolated.json) · [Esc 및 같은 LP 재진입](../../Saved/MVPCompletion/20261130T054530Z-sweep-blocked-approach-recovery-final.json) · [기존 측면 접근](../../Saved/TurntableBlocker/manual-spawn-after.json)



## 최종 17 Cycle 회귀

| 검증 | 결과 | 실제 확인 범위 |
| --- | --- | --- |
| Cold Title → New Game → 프롤로그 → 튜토리얼 → Day1–7 | **PASS** | 실제 Production 렌더 PIE에서 튜토리얼 1회와 방문 16회. 고객 A–J, RS001–RS006, History 16건. |
| 대화·선택·턴테이블·Result 입력 | **PASS** | 17회에 모달 소유권과 해제 확인. 새 방문에 이전 선택 없음. LP 없이 E를 눌렀을 때 모달 0, 안내 표시. Result 합성 입력 0.00 cm, 0.00°. |
| 결과·카메라·고객 Animation | **PASS** | 17회에 추천 결과와 반응 Montage 활성화, 결과 중복 호출 무시. BEST 14 / GOOD 2 / POOR 1. 첫 대화 17회와 결과 17회 카메라 위치 오차 0 cm. |
| 조명과 LP Audio Handoff | **PASS** | Day1–7는 Morning → Morning → Rain → Sunset → Rain → Morning → Sunset. 마감은 Closing. LP 감상 중 이전 Store BGM과 겹치지 않고, Day 초기화 후 정리됐다. 최종 〈비 갠 오후〉는 Ending 및 Credits 동안 유지됐다. |
| FinalStoryEvent → Ending → Credits → Title → New Game | **PASS** | FinalStoryEvent 정확히 1회. 크레딧 후 타이틀에서 오디오 정리. 다시 Prologue와 별도 튜토리얼을 지나 Day1 고객 A, History 0, UI·오디오 잔류 없음. |
| Skip Credits → Title | **PASS** | 별도 종료 경로 렌더 시험에서 완료 화면의 `타이틀로`를 선택했다. 직접 복귀 후 새 게임 초기화 확인. |
| 호스트 Python 테스트 | **PASS** | 기존 20개 테스트. 변경된 Python 파일의 공백 검사도 통과했다. |

최종 주행 프로세스는 0으로 종료했고, 검사기의 예상 밖 런타임 오류는 0건이다. 이 결과에는 실제 청취나 물리 마우스 판정이 포함되지 않는다. [최종 주행 JSON](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week.json) · [프로세스 판정](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week-process.json) · [LP 미선택 안내](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week-unselected-turntable.png) · [최종 Result 첫 프레임](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week-TUTORIAL-result-first.png) · [Final Day 답장](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week-ending-2.png)

최종 PIE 로그에서는 Audio Buffer Underrun 4건이 모두 Listening 상태에 기록됐다. Slate 샘플은 15,785회이며 50ms 초과 2,443회, 100ms 초과 306회다. 자동 캡처와 다른 프로세스가 함께 실행됐고, 이 콜백은 패키지의 플레이 프레임 시간 계측과 다르다. 651.117 MB 예산 초과가 보인 초기 Result 렌더와 패키지 부팅 언더런을 별도로 보관했다. [최종 PIE 로그](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week.log) · [VRAM 경고가 보이는 원본](../../Saved/MVPCompletion/20261130T053636Z-sweep-complete-week-TUTORIAL-result-first.png)


최종 맵의 별도 1920×1080 렌더에서도 타이틀, 메모, 튜토리얼 선택, 엔딩과 크레딧을 재검사했다. Day7 종료 상태만 임시로 준비한 이 실행은 크레딧 경유와 직접 복귀를 각각 실행했다. 두 경로에서 Title의 재생 오디오 0개와 New Game 초기화가 확인됐다. [1080p 검증 결과](../../Saved/MVPCompletion/20261130T054843Z-sweep-complete-ui-1080.json) · [프로세스 판정](../../Saved/MVPCompletion/20261130T054843Z-sweep-complete-ui-1080-process.json) · [완료 화면](../../Saved/MVPCompletion/20261130T054843Z-sweep-complete-ui-1080-ending-3.png) · [Skip 후 타이틀](../../Saved/MVPCompletion/20261130T054843Z-sweep-complete-ui-1080-skip-title.png)

HEAD와 브랜치는 시작과 일치한다. staged 변경은 0건이며 PR #22 병합이나 커밋·푸시를 수행하지 않았다.

