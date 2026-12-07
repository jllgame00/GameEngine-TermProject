# RecordShop 프롤로그·엔딩 최종 연출 검증

## 1. Git Baseline

작업 브랜치 `feature/prologue-ending-polish`, 시작 HEAD `04c60c51c7c3eac752686f8156c86778af8fbf5e`. 시작 상태에서 Git에 기록된 미커밋 변경은 없었다. 기존 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 접근 권한 경고가 있었다. 11월 28일 Experience Improvement의 렌더를 Before로 사용했다. 이번 시작 에셋에서 직접 타이틀 버튼이 없는 상태도 에디터 검사로 재현했다. [이전 폴리시](PrologueEndingPolishReport.md) · [직전 UX 개선](PrologueEndingExperienceImprovementReport.md) · [엔딩 계약](EndingProductionReport.md) · [에셋 감사](../../Saved/MVPCompletion/20261128T160019Z-final-presentation-baseline.json) · [타이틀 버튼 누락 재현](../../Saved/MVPCompletion/20261128T160138Z-final-presentation-red-process.json)

## 2. 기존 평가의 문제점

이전 평가는 프롤로그 6.5점, 엔딩 7.0점, 종합 6.8점이었다. 프롤로그에서 패널이 매장보다 먼저 보였고 메모 마지막 어절이 홀로 떨어졌다. 연습 LP 선택창을 연 뒤에도 안내가 가려지지 않았다. 엔딩 곡명보다 일반 마감 제목이 컸고, 한 줄짜리 완료 문구 뒤에도 크레딧을 모두 넘겨야 했다.

## 3. 실제 변경 파일

| 파일 | 적용 범위 |
| --- | --- |
| `Content/RecordShop/UI/Prologue/WBP_Prologue.uasset` | 장면별 패널 크기, NanumGothic 조판, 버튼과 등장 모션 |
| `Content/RecordShop/UI/Ending/WBP_Ending.uasset` | 선곡 강조, 장면별 레이아웃, 완료의 타이틀 버튼 |
| `Content/RecordShop/Core/Flow/BP_GameFlowManager.uasset` | 패널 선택, 기존 컷 페이드 값과 타이틀 복귀 연결 |
| `Content/RecordShop/Interaction/Actors/BP_RecordShelf.uasset` | LP 모달 표시 직전 연습 Hint 숨김 |
| `Scripts/Unreal/ending_runtime_support.py`, `prologue_validation_support.py`, `validate_day_week.py` | 실제 곡명, 두 종료 경로, 입력 가드, Hint와 ESC 복구 검증 |
| `Docs/Architecture/PrologueEndingFinalPresentationReport.md` | 결과 및 렌더 증거 |

Unreal Editor Python, UMG 편집, Blueprint Graph Editor를 사용했다. 에디터 감사에서 Title, LP 선택 위젯, 카메라 Actor의 변환과 참조, BPC 상호작용이 일치했다. [Production 저장 내역](../../Saved/MVPCompletion/20261128T160947Z-final-presentation-install-r8.json) · [그래프 감사](../../Saved/MVPCompletion/20261128T161048Z-final-presentation-audit.json)

## 4. 프롤로그 UI

눈높이를 가리던 패널을 오른쪽 아래로 옮겼다. 소개와 메모는 각자 내용 길이에 맞는 높이를 쓴다. 승인 메모 원문을 유지한 채 폭과 글자 크기를 조절했다. 기존 Opacity 보간과 연동해 패널이 오른쪽에서 약 10 UMG 단위 안으로 들어온다. 버튼은 Hover·Pressed에 다른 색을 쓰며, Pressed에서는 안쪽 여백도 변한다. 기존 Slate 기본 포커스와 0.23초 Debounce를 사용한다.

## 5. 첫 30초와 조작권 인계

Morning 매장 전경에서 시작한다. 첫 새 게임 입력이 LP 선반을 열고, ‘메모 읽기’는 추천 목적과 턴테이블, ‘가게 둘러보기’는 움직일 수 있는 점주 시점으로 이어진다. 컷의 페이드 시작 알파를 1에서 0.78로 낮추고 시간을 0.27초에서 0.19초로 줄였다. 점주 복귀 페이드는 0.15초다. 움직일 수 있는 2.5초 탐색을 유지했다. 자동 입력은 단계와 이동 복구를 확인했으며, 처음 보는 플레이어가 30초 안에 이해하는지는 관찰이 필요하다. [연속 입력과 이동 잠금 계측](../../Saved/MVPCompletion/20261128T161020Z-final-presentation-opening-guards.json)

## 6. Tutorial Hint

선반이 모달을 올리기 전에 기존 `SetTutorialHint`로 안내를 접는다. 떠 있는 동안 기존 주기 검사가 이미 열린 LP 선택창을 감지한다. ESC로 닫고 플레이어가 선반 곁에 있으면 기존 규칙이 안내를 복구한다. 선택창 표시 호출 직후 안내 숨김, 연속 상호작용 세 번에도 모달 한 개, 키보드 포커스, ESC 후 커서 및 안내 복귀를 확인했다.

## 7. 엔딩 LP 제목

실제 재생 RecordID를 카탈로그에서 찾아 〈공식 제목〉을 첫 페이지에서 가장 크게 표시한다. 제목은 41 UMG 단위, ‘마지막으로 재생한 음반’은 17이다. 곡이 없으면 기존 마감 제목이 보인다. 자동 줄바꿈을 적용했으며, 실제 카탈로그 여섯 제목과 무선택을 검사했다. 최종 추천 등급과는 별개로 마지막 재생곡이 표시된다. 720p에서 공백이 없는 23자 한글 제목으로 추가 검증했다. 첫 시안은 본문과 진행 버튼이 겹쳤다. 긴 제목에만 26 UMG 단위를 적용한 뒤 겹침은 사라졌다. 예외 입력에서는 자동 줄바꿈이 괄호를 별도 줄로 남길 수 있다. [겹침 재현](../../Saved/MVPCompletion/20261128T162921Z-final-presentation-long-title-unbroken-title.png) · [보정 후](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-unbroken-title.png) [여섯 곡·무선택 오디오 행렬](../../Saved/MVPCompletion/20261128T161215Z-final-presentation-ending-matrix.json)

## 8. 엔딩 완료

승인된 부모님 연락·플레이어 답장·운영 완료 문구를 보존했다. 완료 페이지의 빈 본문 위젯을 접고, 닫힌 매장의 문과 가판대를 드러낸 상태에서 두 선택지를 제공한다. 전경과 Closing 조명은 답장부터 이어진다.

## 9. Credits와 타이틀 UX

‘크레딧 보기’는 팀원과 음악·아트, 엔진, 외부 출처, 마지막 인사 다섯 페이지를 진행한다. ‘타이틀로’는 완료에서 입력 준비와 버튼 표시를 확인한 뒤 기존 `ReturnToTitle`로 연결된다. 타이틀 트래블이 시작되면 기존 잠금, 타이머 취소, 오디오 정리와 새 월드 초기화를 사용한다. 팀원과 역할, 외부 식별 정보 및 ‘제작자·배포처·라이선스 확인 중’ 문구를 보존했다. 출시용 외부 에셋의 권리 증빙은 **BLOCKED**다.

## 10. 카메라와 오디오

기존 선반·턴테이블·매장 카메라를 사용한다. 오디오 인계, 0.5초 Fade In, Store BGM 배율 0.18과 타이틀 Fade Out/Stop은 기존 경로를 사용한다. 렌더와 첫 대사 시점의 실제 카메라 위치·회전, 오디오 컴포넌트와 제목 일치, 정리 후 타이틀 상태를 아래 근거에서 확인한다.

## 11. 720p·1080p Before / After

원본 PIE 렌더끼리 비교했다. 첫 720p 시안에서 본문과 버튼 사이가 넓어 패널을 한 번 더 줄였다. 최종 720p에서 소개 패널 높이는 약 346 → 163px, 메모는 약 346 → 184px, 완료는 약 346 → 134px다. 두 해상도에서 메모의 ‘된단다.’가 앞 문장에 붙고, 제목과 두 완료 버튼 및 크레딧 명단을 읽을 수 있다. 선반은 패널 위까지 드러나고 완료 시 중앙의 닫힌 문과 오른쪽 진열대가 남는다. [최종 레이아웃 저장](../../Saved/MVPCompletion/20261128T162303Z-final-presentation-layout-final.json)

| 장면 | 1280×720 | 1920×1080 |
| --- | --- | --- |
| Cold Title | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-cold-title.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-cold-title.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-cold-title.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-cold-title.png) |
| 새 게임 직후 · 매장 소개 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-prologue-1.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-prologue-1.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-prologue-1.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-prologue-1.png) |
| 부모님 메모 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-prologue-2.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-prologue-2.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-prologue-2.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-prologue-2.png) |
| 탐색 시작 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-tutorial-explore.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-tutorial-explore.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-tutorial-explore.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-tutorial-explore.png) |
| 연습 LP 선택 | [Before](../../Saved/MVPCompletion/20261128T124417Z-experience-full-week-TUTORIAL0-candidates.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-tutorial-selection.png) | 이전 1080p 캡처 미확보 → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-tutorial-selection.png) |
| 마지막 LP Close-up | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-0.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-0.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-0.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-0.png) |
| 부모님 연락 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-1.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-1.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-1.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-1.png) |
| 플레이어 답장 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-2.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-2.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-2.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-2.png) |
| 운영 완료 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-3.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-3.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-3.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-3.png) |
| Credits 첫 화면 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-4.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-4.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-4.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-4.png) |
| Credits 마지막 화면 | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-ending-8.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-8.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-ending-8.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-8.png) |
| Credits 경유 Title | [Before](../../Saved/MVPCompletion/20261128T124440Z-experience-720-returned-title.png) → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-credits-title.png) | [Before](../../Saved/MVPCompletion/20261128T124628Z-experience-1080-returned-title.png) → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-credits-title.png) |
| 직접 Title | 경로 없음 → [After](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-skip-title.png) | 경로 없음 → [After](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-skip-title.png) |

두 해상도 비교용 엔딩은 RS003을 시작한 명시적 Day 7 테스트 상태다. 물리 음반 조작과 실제 장착·회전은 아래 전체 주차에서 확인했다. 연습 LP 선택 캡처의 점주 위치는 해상도별 테스트와 전체 주차에서 다를 수 있다.

## 12. 전체 GameFlow 회귀

| Gate | 판정 | 확인 결과 |
| --- | --- | --- |
| A · Baseline | **PASS** | 바로 전 폴리시의 두 해상도 원본과 작업 시작 에셋을 확보했다. 완료 화면의 직접 복귀 버튼 부재를 재현했다. |
| B · Prologue | **PASS** | 720p·1080p 원본에서 패널과 줄바꿈을 검토했다. 새 게임, 두 페이지, 정상 포커스, 연속 입력 차단, 자유 이동 인계를 검증했다. 첫 방문자 30초 이해도는 수동 항목이다. |
| C · Tutorial Hint | **PASS** | 선택 모달이 뜨는 호출에서 곧바로 숨겼고, 중복 상호작용에도 모달이 하나였다. 포커스와 ESC 뒤 안내 복귀를 두 해상도에서 확인했다. |
| D · Ending First Shot | **PARTIAL** | 실제 선곡 우선 표시, 여섯 카탈로그 제목, 무선택, Closing, 오디오 인계가 통과했다. 공백 없는 스트레스 입력에서 괄호의 고립 줄바꿈이 남는다. |
| E · Completion | **PASS** | 720p·1080p 완료 화면의 작은 패널에 승인문구와 두 동작이 잘림 없이 보인다. |
| F · Credits UX | **PASS** | 크레딧 5면 경유와 직접 복귀 모두 검증했다. 직접 복귀에서 합성 Windows Tab·Enter로 버튼을 실행했다. 완료 번호는 3에서 멈췄고, 연속 콜백으로 페이지가 바뀌지 않았다. 양쪽 Title에서 보이스 0, 새 게임은 새 월드다. |
| G · Cinematic Continuity | **PARTIAL** | 첫 대화 17회 모두 목표 카메라 포즈에서 첫 줄이 시작됐다. 최대 위치 오차는 0cm이고 첫 줄 전 점주는 숨겨져 있었다. 연속 영상에서 컷의 체감은 별도 검수가 필요하다. |
| H · Full Regression 및 Build | **PASS** | 최종 에셋 단독 주행과 Win64 빌드, Blueprint/Dependency를 통과했다. |

- 렌더 PIE 한 세션에서 Cold Title → 새 게임 → 연습 손님 1회와 A~J 방문 16회 → History 16 → Ending A → Credits 5면 → Title을 보았다. Ending 중 History 16이 유지됐다. 다시 새 게임부터 연습을 한 번 더 완료해 Day 1 A, History 0, 이전 오디오·UI 잔류 0을 확인했다. [전체 주차 데이터](../../Saved/MVPCompletion/20261128T164139Z-final-presentation-release-week.json) · [프로세스 판정](../../Saved/MVPCompletion/20261128T164139Z-final-presentation-release-week-process.json)
- RS001~RS006 모두 재생됐다. Listening 및 Reaction Montage 17회와 BEST 14, GOOD 2, POOR 1을 검증했다. Day 1~7 조명은 Morning → Morning → Rain → Sunset → Rain → Morning → Sunset이었다. J 퇴장 후 FinalStoryEvent가 한 번 발생했고, Closing 조명과 33 RPM의 〈비 갠 오후〉가 화면에 남았다. 첫 장면의 LP 요 값은 약 52.37° → 85.58°였다. [J 첫 줄](../../Saved/MVPCompletion/20261128T164139Z-final-presentation-release-week-J1-line1.png) · [실제 LP 클로즈업](../../Saved/MVPCompletion/20261128T164139Z-final-presentation-release-week-ending-0.png)
- 720p·1080p의 Day 7 비교 러닝과 별도 직접 복귀 프로브에서 두 동작, 초기화, 포커스와 오디오 정리를 통과했다. [720p 런타임](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720.json) · [1080p 런타임](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080.json) · [직접 복귀 분리 테스트](../../Saved/MVPCompletion/20261128T162559Z-final-presentation-skip.json)
- Blueprint와 의존 패키지 374개를 검사했고 누락·Redirector·Compile 실패는 각각 0건이었다. 호스트 unittest 20개를 통과했다. [최종 의존성 검사](../../Saved/MVPCompletion/20261128T164115Z-final-presentation-release-dependency.json)
- 앞선 병행 실행에서는 Day 5 A 세 번째 방문에서 Listening Montage 지속 시간 단언이 실패했다. 마지막 단독 실행에서 같은 방문과 이후 전체를 통과했다. 일부 PIE 로그에는 엔진 시작 검사 메시지와 Audio Buffer Underrun이 남아 있다. 배포본의 실제 청취 평가는 별도 항목이다. [앞선 재현 로그](../../Saved/MVPCompletion/20261128T162341Z-final-presentation-final-week.json)

- 마지막 손님 J 기준 BEST 3점은 RS001 〈비 갠 오후〉, GOOD 2점은 RS002 〈새벽의 찻집〉, POOR 0점은 RS003 〈네온 질주〉를 표시했다. BEST는 연속 전체 주차에서, GOOD·POOR는 Day 7 진입 상태를 준비한 뒤 실제 I·J 대화와 LP 재생·퇴장으로 검증했다. [GOOD 주행](../../Saved/MVPCompletion/20261128T165308Z-final-presentation-release-good.json) · [POOR 주행](../../Saved/MVPCompletion/20261128T163338Z-final-presentation-rendered-poor.json)

## 13. Windows Cook / Packaging / Boot

**PASS** · 최종 레이아웃과 긴 곡명 보정 이후 Win64 Development Cook, Stage, Pak/IoStore, Package, Archive와 D3D12 Boot가 성공했다. Cook은 오류 0건, 경고 12건이었다. 설치 엔진의 사용자 로그 쓰기 권한 문제는 워크스페이스 내 UAT 로그 디렉터리를 지정해 해결했고, Stage는 기존 워크스페이스 패키징 엔진과 임시 경로 매핑을 사용했다. 매핑 후 프로젝트 설정은 원본 바이트로 복원했다. 이번 Cook은 769개 패키지를 처리했다. Archive에 Win64 실행 파일과 NanumGothic OFL 전문을 확인했다. 실행에서 메인 맵·외부·Morning 스트리밍 완료를 관찰했고 테스트가 종료했다. [Cook 결과](../../Saved/MVPCompletion/20261128T163706Z-final-presentation-cook/result.json) · [Cook 로그](../../Saved/MVPCompletion/20261128T163706Z-final-presentation-cook/stdout.txt) · [패키징 결과](../../Saved/MVPCompletion/20261128T163811Z-final-presentation-package/result.json) · [D3D12 Boot](../../Saved/MVPCompletion/20261128T163811Z-final-presentation-package/boot-d3d12.json)

## 14. 수동 QA 및 미검증

- **BLOCKED** · 물리 마우스 Hover·Click. 새 Windows 입력 프로브는 타이틀의 Tab 이동까지 확인했으나, 실제 마우스 입력 전에 테스트 창의 전경 전환에 실패했다. 게임패드와 헤드폰 또는 스피커로 듣는 실제 믹스·페이드도 남았다. [Native 입력 프로브](../../Saved/MVPCompletion/20261128T163418Z-final-presentation-native-input.json)
- **PARTIAL** · 정지 렌더와 계측에서 첫 줄과 점주 복귀 구도를 확인했다. J의 눈과 표정은 읽히며 투명한 덮개의 사선은 화면 중간에 남는다. 프레임 연속성, 순간 점프와 흐림, 손님 퇴장 뒤 음악만 남는 타이밍은 연속 플레이에서 확인해야 한다.

## 15. 남은 UX와 독립 재평가

첫 조작은 여전히 설명 두 페이지를 넘긴 뒤 시작한다. 매장은 더 잘 보이지만 안내가 플레이 동작을 직접 보여주지는 않는다. 마지막 LP 제목은 분명해졌으나 부모님 답장과 크레딧이 같은 정지 구도를 계속 쓰며, 일주일을 겪었다는 감정은 짧은 문장에 크게 의존한다. 전체 게임에서는 감상 중 다섯 버튼과 손님 반응 시야가 반복해서 주의를 뺏는 기존 문제가 남아 있다. 이 범위의 8점 달성은 초회 이해도와 실제 엔딩 청취를 포함한 독립 플레이 검증에서 판단한다.

최종 브랜치와 HEAD는 시작과 일치하며 staged 파일은 0개였다. 이 작업에서 staging, commit, push를 실행하지 않았다.

