# Prologue and Ending Cinematic Presentation Polish

## 1. Git 기준점

- 브랜치 `feature/prologue-ending-polish`.
- 작업 시작 시 HEAD와 `origin/develop`이 모두 `41be26bed488976ef95ae75dccdc9bfcb24297c5`였다. 원격 `develop`과 작업 브랜치 ref도 같은 SHA를 반환했다. `develop`의 환경·조명 및 고객 애니메이션 통합을 포함한 상태에서 시작했다.
- 시작 시 읽을 수 있는 작업 트리에 미커밋 파일이 없었다. Git이 `ArtSource/Audio/Music/recordshop-expansion-fiqbw4uv/` 접근 권한 경고를 출력했다. 해당 경로는 변경하지 않았다.
- 기존 `feature/prologue-tutorial`은 구현 참고용으로 읽었다. Production 변경은 현재 브랜치 에셋에 Unreal Editor 자동화로 적용했다.

## 2. 기존 연출에서 확인한 문제

- 프롤로그는 세 페이지가 같은 시점에 머물렀다. 화면을 크게 차지하는 메모와 줄바꿈 때문에 매장과 조작 대상이 잘 드러나지 않았다. 안내 종료 후 연습 손님까지 고정된 8초 Explore 대기가 있었다.
- 마지막 LP와 마감된 매장이 첫 화면의 구도에서 잘 드러나지 않았다. Credits의 긴 트랙·출처 페이지와 짧은 메시지가 같은 크기의 패널을 사용했다.
- 프롤로그에서 이동·카메라 입력이 막혔는지 별도 계측했다. 수정 중 첫 테스트에서 이동 약 13.12cm와 요 32.5° 변화를 재현했고, 최종 에셋에서 각각 0을 확인했다. [최종 입력·중복 클릭 검증](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-prologue-guards.json)

## 3. 개선 전후 캡처

| 실제 PIE Viewport | 전후 비교판 | 개선 전 원본 및 캡처 목록 | 개선 후 원본 및 캡처 목록 |
| --- | --- | --- | --- |
| 1280×720 | [720p 비교판](../../Saved/CinematicPolish/comparison-720.jpg) | [캡처 목록](../../Saved/MVPCompletion/20261118T071047Z-cinematic-baseline-native720.json) · [프롤로그 원본](../../Saved/MVPCompletion/20261118T071047Z-cinematic-baseline-native720-prologue-0.png) | [캡처 목록](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720.json) · [프롤로그 원본](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-prologue-0.png) |
| 1920×1080 | [1080p 비교판](../../Saved/CinematicPolish/comparison-1080.jpg) | [캡처 목록](../../Saved/MVPCompletion/20261118T071337Z-cinematic-baseline-native1080.json) · [엔딩 원본](../../Saved/MVPCompletion/20261118T071337Z-cinematic-baseline-native1080-ending-0.png) | [캡처 목록](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080.json) · [엔딩 원본](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-0.png) |

캡처는 Unreal 렌더링과 실제 게임 Viewport에서 생성했다. 스크린샷 픽셀 크기를 Viewport 값과 대조했다. 비교용 엔딩 캡처는 기존 Day7 검증 진입점을 사용해 엔딩으로 이동했고, 실제 LP를 올려 재생하는 경로는 별도 Day7 및 전체 7일 러닝에서 검증했다. 가독성과 구도는 렌더링 파일을 열어 비교했다. 최종 화면에서는 왼쪽에 매장 또는 LP가 드러나고 오른쪽 안내 패널에서 현재 정보와 진행 버튼을 읽을 수 있었다. [긴 트랙 페이지](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-5.png) · [외부 출처 페이지](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080-ending-7.png)

## 4. UI와 카메라

- 메인 맵에 `Camera_PresentationShop`, `Camera_PresentationShelf`, `Camera_PresentationRecord`를 배치했다. 매장 뒤쪽에서 본 쇼윈도, 기존 LP 선반, 턴테이블을 각각 사용한다. 화면을 가리던 초기 턴테이블 구도를 렌더링에서 확인한 뒤 LP를 패널 왼쪽에 배치했다.
- 시점 변경 시 짧은 0.27초 카메라 페이드를 사용한다. 시네마틱 구간 동안 점주 Mesh를 숨기며 프롤로그를 마치면 플레이어 시점과 Mesh를 복구한다. 기존 게임플레이 카메라와 조사한 기존 Actor 38개의 변환·참조는 그래프 및 맵 감사에서 일치했다.
- 세 위젯의 패널·버튼에 따뜻한 매장색, 녹색 계열, 기존 NanumGothic을 사용했다. 메모와 메시지의 줄 간격을 늘리고, 짧은 페이지와 긴 Credits에 맞춰 패널 높이를 정했다. 버튼 Hover·Pressed 스타일과 키보드 Focus를 사용한다. 프롤로그와 엔딩 패널은 페이지가 바뀔 때 약 0.18초 동안 나타난다. [그래프·맵 변경 범위](../../Saved/CinematicPolish/presentation-scope.json)

## 5. 프롤로그

Title의 New Game에서 매장 전경으로 시작해 기존 부모님 메모의 진행에 맞춰 선반과 턴테이블을 보여준다. 페이지는 플레이어 입력으로 넘긴다. 원래 페이지별 텍스트와 순서를 유지했다. 모달 동안 이동·시점을 잠그고 마지막 페이지에서 플레이어 시점·입력과 기존 Explore를 복구한다. 새 페이지가 Focus를 받을 때까지의 0.23초를 이용해 연속 클릭을 차단한다. [최종 720p 실행](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720.json)

## 6. 튜토리얼 안내

- 첫 탐색의 고정 대기를 8초에서 2.5초로 줄였다. 연습 손님은 기존 입장 경로를 사용한다. 선반과 턴테이블 근처 230cm에서 현재 단계의 짧은 안내를 띄우며, 상호작용은 기존 조준·입력 조건으로 처리한다. 거리 안내는 시선 방향과 무관하게 표시될 수 있다.
- 실행에서 연습 손님의 입장, 대화 5행, LP 선택, 배치·재생, 감상, 결과, 완료와 Day1 A 입장을 확인했다. 튜토리얼 직후 History는 0건이었다. 모달 종료 후 입력과 플레이어 시점이 돌아왔다. [튜토리얼 실주행 계측](../../Saved/MVPCompletion/20261118T072459Z-cinematic-tutorial-day1-r2.json)
- 공통 상호작용 재현에서는 LP 미선택 상태에서도 턴테이블 모달이 열렸다. `HasRecord=false`였고 배치·재생 버튼은 비활성 상태였다. 테스트 `IA_Move` 주입에서 LP 선택 화면 이동은 0.003cm 미만, Result 화면 이동은 약 40.33cm였다. 턴테이블 화면에서의 33.98cm 변위에는 자동 정렬이 포함돼 입력 누출 여부를 확정할 수 없다. 공통 `BPC_Interaction`, Turntable과 Result 화면은 이번 수정 범위 밖이다. [재현 결과](../../Saved/MVPCompletion/20261118T072459Z-cinematic-tutorial-day1-r2.json)

## 7. 엔딩과 Closing

Day7 마지막 고객 퇴장 뒤 기존 FinalStoryEvent 및 Closing 전환을 사용한다. 부모님 연락과 플레이어 답장까지 턴테이블 Close-up을 사용하고 운영 완료 화면부터 매장 전경으로 바뀐다. 장착된 마지막 LP Mesh는 엔딩과 Credits 동안 기존 선택 RPM으로 돈다. 텍스트는 기존 입력 방식으로 진행한다. 부모님 연락과 플레이어 답장, Ending A 순서 및 승인된 문구는 변경 전후 핀과 위젯을 대조했다. Closing 서브레벨 표시와 실내 조명 950→200은 기존 전환에서 확인했다. [Day7 실주행](../../Saved/MVPCompletion/20261118T073615Z-cinematic-day7-ending.json) · [텍스트 비교](../../Saved/CinematicPolish/presentation-scope.json)

## 8. Credits와 Title

팀·트랙·외부 출처 페이지는 긴 패널에서 표시하고 마지막 안내는 짧은 패널로 돌아간다. 실제 720p 및 1080p에서 목록과 버튼까지 확인했다. Cold Title과 Ending Return Title에 동일한 매장 카메라, 패널, New Game Focus를 사용한다. Tab으로 Quit에 이동하고 Enter로 종료하는 경로를 따로 실행했다. [720p 복귀 Title](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-720-returned-title.png) · [Quit 검증](../../Saved/MVPCompletion/20261118T074316Z-cinematic-title-quit.json)

## 9. 오디오, 입력과 상태

- 기존 오디오 컴포넌트를 사용한다. 기존 동일 LP 재시작, 페이드 인 0.5초와 Store BGM 배율 0.18, Day1~6 Cleanup 경로를 유지했다. Day7에서 마지막 LP가 Ending과 Credits에 이어지고 Title 이동에서 원래 Fade Out과 Stop이 실행된다. 엔딩 출발 화면의 카메라 페이드는 이 오디오 처리와 겹치며 오디오를 직접 제어하지 않는다. 오디오가 없거나 기존 Fade Out 시간이 0이면 출발 전 화면 페이드 대기 없이 Title 전환을 계속한다.
- 프롤로그에서 합성 이동·시점 입력을 막고 연속 클릭을 처리했다. 종료 후 플레이어 시점, 이동, 기존 안내를 복구했다. 현행 Return to Title 뒤 New Game에서 카메라, Morning Lighting, History와 오디오가 새 세션으로 돌아가는 경로를 포함해 검증했다. [프롤로그 입력 검증](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-prologue-guards.json)

## 10. 전체 회귀 및 기술 검증

| Gate | 판정 | 실행 근거 |
| --- | --- | --- |
| A · 개선 전 실행 | PASS | Native PIE 1280×720 및 1920×1080, Cold Title, 실제 New Game과 프롤로그, Day7 엔딩 캡처. 위 비교판 원본 참조. |
| B · 프롤로그 연출 | PASS | 전경→선반→레코드, 720p/1080p 메모, 포커스·중복 클릭·이동과 시점 잠금. [프롤로그 검증](../../Saved/MVPCompletion/20261118T074316Z-cinematic-final-prologue-guards.json) |
| C · 튜토리얼→Day1 | PASS | 실제 연습 손님 1 Cycle, 완료 후 A 입장, History 0. [전용 주행 결과](../../Saved/MVPCompletion/20261118T072459Z-cinematic-tutorial-day1-r2.json) |
| D · 엔딩 연출 | PASS | 최종 두 해상도에서 턴테이블·매장 구도와 메시지·Credits 렌더링 확인. Day7 주행에서 배치된 마지막 LP 회전 계측. [Day7 주행 결과](../../Saved/MVPCompletion/20261118T073615Z-cinematic-day7-ending.json) |
| E · 엔딩→새 게임 | PASS | 마지막 LP 유지와 정리, Closing, Ending A, Credits, Title 및 New Game 복귀. [1080p 실행](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080.json) |
| F · 전체 7일 | PASS | Tutorial 1회와 Day1~7 고객 16회, History 16건, A~J, RS001~006. FinalStoryEvent 1회, Ending A→Credits→Title→새 게임→Tutorial→Day1 A, History 0 및 오디오·UI 잔류 없음. [전체 주행 계측](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week.json) · [프로세스 결과](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week-process.json) |
| Blueprint Compile 및 Dependency | PASS | 루트 맵과 프런트엔드 포함 374개 패키지, Compile 확인 30개, 누락·Redirector·Compile 실패 0. [Commandlet 결과](../../Saved/MVPCompletion/20261118T074403Z-cinematic-final-dependencies.json) |
| PIE와 Map Launch | PASS | Cold map 실행과 실제 게임 Viewport를 사용했다. [1080p 실행](../../Saved/MVPCompletion/20261118T074406Z-cinematic-final-1080.json) |
| Windows Cook 및 Packaging | PASS | Cook 762개, 오류 0건, 경고 12건. UAT exit 0, Windows 실행 파일 및 NanumGothic OFL 고지 포함. [UAT 결과](../../Saved/MVPCompletion/20261118T074403Z-ending-package/result.json) · [로그](../../Saved/MVPCompletion/20261118T074403Z-ending-package/stdout.txt) |
| Windows 배포본 Boot | PASS | D3D12 배포본 실행에서 메인·외부·Morning 로딩 완료와 런타임 오류 0건을 확인한 뒤 테스트에서 종료했다. 패키지에 조명 4종이 들어 있다. [패키지 기동 결과](../../Saved/CinematicPolish/packaged-final-streaming.json) |
| 호스트 검증 | PASS | `python -m unittest discover -s Scripts/Unreal -p 'test_*.py'` 20개 통과. |

전체 주행에서 Day1~7의 Morning, Morning, Rain, Sunset, Rain, Morning, Sunset과 엔딩 Closing, 재시작 Morning을 순서대로 확인했다. 활성 조명 하나만 표시됐다. 감상·반응 Montage를 17회 확인했으며 BEST 14회, GOOD 2회, POOR 1회와 중복 결과 억제가 기록됐다. 마지막 RS001은 Credits까지 유지됐고, 실제 장착된 33 RPM 레코드의 요 값이 약 32.6°에서 63.7°로 진행됐다. 주행 로그 분류에서 기존 엔진 시작 Smoke 메시지 외 게임플레이 오류는 0건이었다. [실제 7일 주행의 마지막 LP](../../Saved/MVPCompletion/20261118T074354Z-cinematic-full-production-week-ending-0.png)

## 11. 수동 또는 미검증 사항

- 네이티브 Tab으로 Quit 포커스 이동을 확인했고, 별도 실행에서 합성 Enter로 종료했다. 마우스는 창으로 전달한 Press까지 확인했다. 자동화 창의 Windows 포그라운드 전환에 실패했다. Computer Use에서 패키지 창을 직접 띄우는 경로도 RecordShop 앱 사용을 거부했다. 실제 커서 Hover와 release→New Game은 BLOCKED다. 프롤로그 중복 클릭 검증은 UMG 콜백으로 수행했다. [네이티브 Press](../../Saved/MVPCompletion/20261118T075404Z-cinematic-native-input-r3.json) · [포그라운드 확인](../../Saved/MVPCompletion/20261118T075655Z-cinematic-native-input-r5.json)
- 두 해상도에서 렌더링 이미지를 직접 검토했다. 장시간 청취로 페이드 감각을 평가하거나 사람이 물리 입력으로 7일을 완주하는 검수는 남아 있다. 전체 회귀는 PIE에서 수행했다. Windows 배포본 검증은 Boot 및 초기 스트리밍 범위다.
- 초기 정밀 Turntable 실행은 프레임 변위 24.02cm로 정렬의 15cm 단언에 실패했다. 최종 에셋의 오디오 활성화 렌더링 재실행에서는 최대 1.83cm로 정렬이 통과했고, LP 실제 재생·손 동작·Result·Day1 복귀까지 통과했다. 초기 편차 원인은 확정하지 못했다. [초기 진단](../../Saved/MVPCompletion/20261118T072033Z-cinematic-tutorial-cycle-process.json) · [최종 재실행](../../Saved/MVPCompletion/20261118T075633Z-cinematic-final-turntable-audio-process.json)
- 부모님 메시지와 답장의 최종 문구는 팀 검토 대상이다. 대사 변경은 적용하지 않았다. 외부 에셋과 음악의 권리는 기존 `CREDIT_VERIFICATION_REQUIRED` 상태다. 폰트 배포 고지만 패키지에서 확인했다.

## 12. 변경 파일과 PR 준비 상태

- Production `Content/RecordShop/Core/Flow/BP_GameFlowManager.uasset`, `Content/RecordShop/Maps/Greybox/L_RecordShop_Greybox.umap`.
- UMG `Content/RecordShop/UI/Prologue/WBP_Prologue.uasset`, `Content/RecordShop/UI/Ending/WBP_Ending.uasset`, `Content/RecordShop/UI/Title/WBP_Title.uasset`.
- 검증 `Scripts/Unreal/ending_runtime_support.py`, `Scripts/Unreal/prologue_validation_support.py`, `Scripts/Unreal/validate_day_week.py`, `Scripts/Unreal/validate_prologue_guards.py`. 카메라·입력 검증을 새 연출과 동기화했다.
- 이 보고서와 비교·런타임 근거를 남겼다. 스크린샷과 패키지는 로컬 `Saved/` 아래에 보존돼 있다. 현재 브랜치의 작업 트리에 PR 검토용 파일 10개가 남아 있다. Git staging, commit, push는 수행하지 않았다.

