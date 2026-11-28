# RecordShop Prologue & Ending UX Improvement Gate

## 1. Git Baseline

- 작업 브랜치는 `feature/prologue-ending-polish`이고 시작 HEAD는 `41be26bed488976ef95ae75dccdc9bfcb24297c5`다.
- 시작 시 Production 에셋 5개와 검증 스크립트 4개에 미커밋 수정이 있었고, `PrologueEndingPolishReport.md`가 untracked 상태였다. 이번 변경은 해당 작업 트리에서 이어갔다. Git은 기존 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 디렉터리에 접근 권한 경고를 냈다.
- 이전 Gate의 720p/1080p 렌더를 변경 전 기준으로 채택했다. 현재 에셋을 새 commandlet으로 읽어 카메라, 위젯, 스토리 핀을 확인했다. 0단계가 새 게임 직후 노출된다는 회귀 단언은 변경 전 실패하고 변경 후 통과했다. [변경 전 에셋 감사](../../Saved/MVPCompletion/20261128T123817Z-experience-before-audit.json) · [변경 전 중복 시작 재현](../../Saved/MVPCompletion/20261128T124024Z-experience-opening-red.json) · [기존 폴리시 보고서](PrologueEndingPolishReport.md) · [튜토리얼](PrologueTutorialReport.md) · [엔딩](EndingProductionReport.md)

## 2. 이슈별 판정

| 이슈 | 판정 | 근거 |
| --- | --- | --- |
| Title과 Prologue에 연속해서 나온 ‘새 게임’ | **FIXED** | 첫 입력으로 바로 ‘첫날’이 열리고 다음 버튼은 ‘메모 읽기’다. 기존 완료 단계로 이어지며 같은 프레임 중복 입력은 페이지를 건너뛰지 않았다. |
| 초반 상황 설명 반복 | **FIXED** | 설명을 한 화면의 두 문장으로 줄였다. 원문 메모는 한 번의 페이지 진행으로 나온다. 실제 초심자의 30초 내 이해도는 수동 QA 항목이다. |
| 대화 첫 줄에서 점주가 전경을 가림 | **FIXED** | 카메라 실제 위치·회전이 목표에 맞은 시점에 점주를 숨기고 첫 줄을 표시했다. J의 첫 대사 캡처에서 손님 얼굴이 바로 보인다. |
| 마지막 선곡이 엔딩에 표시되지 않음 | **FIXED** | 실제 재생에 연결된 RecordID의 카탈로그 제목을 별도 영역에 표시한다. 여섯 LP와 무선택 경로를 확인했다. |
| 마지막 LP와 매장 전경의 전환 | **FIXED** | 퇴장 뒤 기존 마감 구간을 거쳐 턴테이블로 들어간다. 연락 장면에서 마감 조명의 매장 전경으로 옮기고 기존 음악을 이어 간다. |
| Credits의 개발 상태 토큰 | **FIXED** | 사용자에게 노출되는 코드형 토큰을 없앴고, 외부 항목의 식별 정보와 확인 중이라는 설명을 남겼다. |
| 외부 에셋 정식 출처 기입 | **BLOCKED** | 취득 시 적용된 라이선스와 원 출처 증빙이 필요하다. 아래 Credits 감사에 항목을 명시했다. |
| 물리 마우스 Hover/Click과 배포본에서의 청취 평가 | **BLOCKED** | 컴퓨터 사용 도구의 자동 승인 검토가 RecordShop 실행을 거절했다. Slate 키보드 입력과 직접 콜백 프로브를 사용했다. |
| 공통 턴테이블, LP 후보, 추천, 고객 외형·대사 | **NOT_IN_SCOPE** | 마지막 절 참조. |

## 3. 변경한 Production 에셋

| 에셋 | 변경 |
| --- | --- |
| [BP_GameFlowManager](../../Content/RecordShop/Core/Flow/BP_GameFlowManager.uasset) | 프롤로그 첫 페이지 초기화, 대화 공개 시점과 종료 시 점주 복원, 마지막 곡명 조회, 엔딩 컷 전환과 외부 크레딧 텍스트 |
| [WBP_Prologue](../../Content/RecordShop/UI/Prologue/WBP_Prologue.uasset) | 첫 페이지의 기본 타이틀·본문·버튼을 실제 프롤로그와 일치시킴 |
| [WBP_Ending](../../Content/RecordShop/UI/Ending/WBP_Ending.uasset) | 기존의 접힌 Heading을 마지막 LP 전용 표시 영역으로 재사용 |

Unreal Editor의 Blueprint Graph Editor와 위젯 속성 API로 저장했다. 전후 그래프 감사에서 GameFlow 변경은 `BeginPrologue`, `AdvancePrologue`, `EventGraph`, `CloseDialogue`, `RefreshEndingPresentation` 및 새 표시 함수 `ShowEndingRecordTitle`에 한정됐다. WBP_Title과 맵은 기존 미커밋 상태에서 이번 작업으로 다시 저장한 대상에 포함되지 않았다. [저장·컴파일 내역](../../Saved/MVPCompletion/20261128T124328Z-experience-install-r4.json) · [변경 후 에셋 감사](../../Saved/MVPCompletion/20261128T124759Z-experience-after-audit.json)

## 4. Title → Prologue → Tutorial

Title의 매장 전경에서 ‘새 게임’을 한 번 누르면 기존 페이드와 함께 LP 선반의 ‘첫날’이 열린다. ‘메모 읽기’에서 턴테이블로 전환하고 ‘가게 둘러보기’에서 점주 시점으로 복귀한다. 기존 내부 단계 번호 1→2→3, 0.23초 입력 가드, 2.5초 탐색 구간과 튜토리얼 완료 이벤트를 재사용했다. 매장 소개만 다듬었고, 부모님 메모의 Title·Body·Action 핀은 전후 동일했다. 이동·시점 입력을 주입한 프로브에서 모달 중 변위와 요 변화는 각각 0이었다. [입력 가드](../../Saved/MVPCompletion/20261128T124816Z-experience-opening-guards.json)

## 5. 대화 카메라

기존 `SetViewTargetWithBlend` 0.15초는 유지했다. `PlayerCameraManager`의 실제 위치와 회전을 대화 카메라의 변환에 대조한다. 허용 오차는 0.25cm, 0.1°다. 준비되면 기존 Widget 표시·입력·Talking·StartDialogue 경로를 한 번 실행한다. 요청 직후에도 같은 조건을 검사하므로 이미 목표 구도인 경우 곧바로 진행한다. 카메라가 없으면 기존 대화 경로를 사용한다. 딜레이를 추가하거나 Customer Lifecycle을 바꿀 필요가 없었다.

기존 J 첫 줄에서는 흐릿한 점주가 화면 가운데를 차지하고 0.34초 뒤 두 번째 캡처에서 손님이 보였다. 변경 후 첫 줄부터 손님 얼굴이 드러난다. 7일 주행에서는 모든 대화 표시 시점의 실제 POV 오차와 점주 Hidden 상태, 첫 줄 인덱스를 계측했다. [J 변경 전](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week-J1-line1.png) · [J 변경 후](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-J1-line1.png) · [Tutorial](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-TUTORIAL-first-dialogue.png) · [Day 1 A](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-A-first-dialogue.png)

## 6. 마지막 LP와 엔딩

마지막 Result에서 오디오 인계에 쓰는 `CurrentStoreBGMRecordID`를 기존 `ResolvePlayableRecord`로 조회한다. 첫 엔딩 페이지에만 공식 Display Title을 표시하고 데이터가 없거나 찾을 수 없으면 해당 영역을 접는다. 부모님의 연락과 플레이어의 답장, 완료 문구, 크레딧 진행 순서의 승인 핀은 일치했다. 분기 대신 실제 음반과 곡명을 같은 화면에 배치했다. 부모님 연락부터는 닫힌 매장이 남는다. 기존 0.75초 Day 마감 여백과 오디오를 페이드하지 않는 컷 전환을 재사용했다.

7일 주행의 J는 RS001 〈비 갠 오후〉를 골랐다. 첫 화면에는 실제 장착한 LP가 보이고 33 RPM 회전도 관찰됐다. 시각 QA용 별도 시나리오는 RS003 〈네온 질주〉였다. 분리 테스트에서 여섯 레코드와 무선택, 페이드 0초, 정지된 컴포넌트, 엔딩 대기 중 중단을 확인했다. [실제 주행의 마지막 LP](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-ending-0.png) · [부모님 연락과 마감 전경](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-ending-1.png) · [10개 엔딩 경로](../../Saved/MVPCompletion/20261128T125202Z-experience-ending-matrix.json)

## 7. Credits와 미확인 출처

표시 문구는 `BP_GameFlowManager.RefreshEndingPresentation`에 있고 [크레딧 원본과 출처 목록](../../Scripts/Unreal/ending_content.json)에 동기화했다. 팀 크레딧, 로컬 제작 RS001~006과 RS004~006 커버, Unreal Engine 고지 및 NanumGothic OFL 고지를 대조했다. 새 Windows Archive의 OFL 전문은 로컬 증빙과 바이트 단위로 일치했다. [Unreal Engine §7](https://www.unrealengine.com/eula/unreal#attribution) · [OFL 전문](https://openfontlicense.org/documents/OFL.txt) · [음악 provenance](../../ArtSource/Audio/Music/expansion-audio-provenance.json) · [커버 provenance](../../ArtSource/Records/Covers/provenance.json) · [프로젝트 OFL](../../Content/RecordShop/Licenses/NanumGothic_OFL_Full.txt)

Cigar_room, Fab Vintage Stereo, ShopOwner·Customer01 및 외부 애니메이션은 로컬 식별 정보가 있다. ShopOwner manifest는 Unreal 에셋에서 재구성한 소스와 팀 기여 이력을 기록한다. 외부 제작자, 배포처와 취득 시 적용 라이선스를 확정할 수 있는 자료가 확인되지 않아 권리 상태는 `CREDIT_VERIFICATION_REQUIRED`로 유지했다. 게임의 해당 페이지에는 에셋 이름과 ‘제작자·배포처·라이선스 확인 중’을 표시한다. [ShopOwner 소스 계보](../../ArtSource/Characters/ShopOwner/source-manifest.json)

## 8. 720p와 1080p 렌더 비교

두 해상도 모두 실제 PIE Viewport에서 렌더했다. LP 제목과 본문이 구분되고, 하단 진행 버튼이 패널 안에 들어간다. 720p 매장 소개 첫 프레임의 좌상단에는 PIE 텍스처 준비 표시가 잠시 찍혔다. 1080p 같은 장면에서는 해당 표시가 보이지 않는다. 화면별 링크는 후처리하지 않은 원본이다.

| 장면 | 1280×720 변경 전 → 후 | 1920×1080 변경 전 → 후 |
| --- | --- | --- |
| Title의 시작 입력 직후 | [중복 ‘새 게임’](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-prologue-0.png) → [매장 소개](../../Saved/MVPCompletion/20261128T124440Z-experience-720-prologue-1.png) | [중복 ‘새 게임’](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-prologue-0.png) → [매장 소개](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-prologue-1.png) |
| 동일한 엔딩 첫 페이지 | [곡명 없음](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-ending-0.png) → [〈네온 질주〉](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-0.png) | [곡명 없음](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-0.png) → [〈네온 질주〉](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-0.png) |
| 부모님 연락 | [턴테이블](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-ending-1.png) → [마감 매장](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-1.png) | [턴테이블](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-1.png) → [마감 매장](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-1.png) |
| 외부 에셋 크레딧 | [내부 검증 토큰](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-ending-7.png) → [정리된 화면](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-7.png) | [내부 검증 토큰](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-7.png) → [정리된 화면](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-7.png) |

## 9. 회귀 검증

| Gate | 결과 | 검증 근거 |
| --- | --- | --- |
| A · Baseline | **PASS** | 720p/1080p 원본과 현재 그래프를 대조했다. 변경 전 중복 시작 단언은 의도대로 실패했다. |
| B · Prologue | **PASS** | Cold Title에서 두 페이지와 Explore 복귀를 통과했다. 입력 잠금·중복 클릭·기존 2.5초 탐색을 검증했다. [720p 입력·페이지](../../Saved/MVPCompletion/20261128T124440Z-experience-720.json) · [중복·이동 가드](../../Saved/MVPCompletion/20261128T124816Z-experience-opening-guards-process.json) |
| C · Dialogue Camera | **PASS** | 연습 손님 1회와 Day 1~7의 16개 방문에서 첫 대사 시점 포즈 검사를 통과했다. 최대 위치 오차는 0cm였다. J의 캡처는 실행에서 남긴 `J1-line1.png`를 사용했다. 전경에는 기존 턴테이블 덮개의 투명 경계가 보이지만 점주의 몸은 얼굴을 가리지 않는다. [주간 계측](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week.json) |
| D · Ending | **PASS** | 자연 Day 7 J의 BEST는 RS001 〈비 갠 오후〉, GOOD은 RS002 〈새벽의 찻집〉, POOR는 RS003 〈네온 질주〉였다. 같은 오디오가 크레딧까지 이어지고 Title 복귀에서 정리됐다. GOOD·POOR는 저장하지 않은 Day 7 진입 지점부터 실제 I/J 고객 경로를 탔다. [GOOD](../../Saved/MVPCompletion/20261128T124758Z-experience-day7-good.json) · [POOR](../../Saved/MVPCompletion/20261128T125210Z-experience-day7-poor.json) |
| E · Visual QA | **PASS** | 1280×720 및 1920×1080 원본 픽셀 크기, 컷·버튼·곡명 가독성, Slate Focus를 확인했다. 물리 마우스는 **BLOCKED**다. [1080p 입력·페이지](../../Saved/MVPCompletion/20261128T124628Z-experience-1080.json) |
| F · Full Regression | **PASS** | 17 Cycle, History 16, 고객 A~J, RS001~RS006, Day 1~7 조명과 Closing, Listening/Reaction 17회, FinalStoryEvent 1회. Ending→Credits→Title→새 게임 후 이 세션의 Tutorial을 한 번 더 플레이해 Day 1 A·History 0·오디오와 UI 잔류 없음까지 확인했다. [주간 프로세스](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-process.json) |
| F · Compile / Dependencies | **PASS** | Production 맵과 프런트엔드 의존성 374개를 검사했다. 누락·Redirector·컴파일 실패는 0건이다. 호스트 unittest 20개를 통과했다. [의존성 감사](../../Saved/MVPCompletion/20261128T124417Z-experience-dependencies.json) |
| F · Windows Cook / Stage / Package / Boot | **PASS** | Cook 오류 0·경고 12. 설치 엔진에서 Stage 파일 쓰기가 거절되어 기존 작업 공간 패키징 엔진과 임시 UAT 경로 매핑을 사용했다. Archive, OFL 전문과 `Engine/Config`의 올바른 경로를 대조했다. D3D12 재실행의 메인 맵·외부·Morning 로딩 확인 후 검증에서 프로세스를 종료했다. [Cook 및 최초 Stage 오류](../../Saved/MVPCompletion/20261128T124417Z-ending-package/stdout.txt) · [최종 Package](../../Saved/MVPCompletion/20261128T125405Z-experience-package/result.json) · [D3D12 Boot](../../Saved/MVPCompletion/20261128T125405Z-experience-package/boot-d3d12.json) |

Slate 입력과 접근 위치는 테스트에서 공급했다. 자동화의 성공은 선택·카메라·오디오 상태의 기능 검증을 뜻한다. 실제 청취와 체감 평가는 별개다. 파이프라인의 PIE 시작 Smoke 메시지와 GPU 부하에 따른 일부 오디오 버퍼 경고는 로그에 남아 있다.

작업 종료 시 branch/HEAD는 시작과 일치하고 staged 변경은 0건이다. 이번 변경은 위 3개 Production 에셋, 크레딧 manifest, 검증 스크립트 4개와 이 보고서다. 설치 엔진의 스테이징 문제 대응에 쓴 임시 프로젝트 설정은 원래 바이트로 돌려놨다. Cook이 만든 두 오픈 순서 로그는 [Cook 기록 폴더](../../Saved/ExperienceImprovement/CookOpenOrder)로 옮겼다.

## 10. 남은 수동 QA

- 실제 마우스 Hover·Click, 빠른 물리 입력, 게임패드, 배포본의 오디오 믹스와 페이드 청취는 **BLOCKED**다. 재실행한 Windows 조작 도구가 RecordShop 앱 접근을 거절했다.
- 정지 화면과 카메라 계측으로 첫 줄 구도를 확인했다. 플레이어 첫 30초의 읽는 속도와 엔딩 감상의 여운은 초회 플레이 테스트에서 확인할 항목이다.

## 11. Gameplay 담당자 인계

- **NOT_IN_SCOPE** · LP 미선택 상태에서 턴테이블 UI가 열리며 ‘음반 올리기’와 재생이 비활성이다. [이번 튜토리얼 프로브](../../Saved/MVPCompletion/20261128T125715Z-experience-common-ux.json)
- **NOT_IN_SCOPE** · Result UI 표시 중 합성 이동으로 이번 검증에서 44.00cm, 이전 검증에서 40.33cm 변위가 기록됐다. [이번 재현](../../Saved/MVPCompletion/20261128T125715Z-experience-common-ux.json) · [기존 재현](../../Saved/MVPCompletion/20261118T072459Z-cinematic-tutorial-day1-r2.json)
- **NOT_IN_SCOPE** · 턴테이블 5버튼과 재생 중 조작 패널, 고객 Listening Reaction 카메라, LP 후보, 추천 공식, Tutorial 취향, A~J 원문, 외형 및 스토리 분기는 담당 범위에 그대로 남겼다. 연습과 Day 1 첫 후보의 중복은 별도 개선 대상이다. [연습 후보](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week-TUTORIAL0-candidates.png) · [Day 1 후보](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week-A1-candidates.png)

