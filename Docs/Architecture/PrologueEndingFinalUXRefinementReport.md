# RecordShop 프롤로그·엔딩 UX 마무리 검증

## 작업 기준과 변경 범위

- 브랜치 `feature/prologue-ending-polish`, 시작 HEAD `04c60c51c7c3eac752686f8156c86778af8fbf5e`. 직전 Final Presentation의 미커밋 에셋, 검증 스크립트 및 문서를 기준으로 삼았다. [기준 해시](../../Saved/FinalUX/baseline-hashes.json) · [이전 보고서](PrologueEndingFinalPresentationReport.md)
- Production 변경은 `BP_GameFlowManager.uasset`, `WBP_Prologue.uasset`, `WBP_Ending.uasset` 세 개다. Unreal Editor Blueprint Graph API에서 기존 에셋을 편집하고 컴파일한 뒤 저장했다. [저장 결과](../../Saved/MVPCompletion/20261129T163812Z-final-ux-install.json) · [최종 곡명 크기 저장](../../Saved/MVPCompletion/20261129T164108Z-final-ux-title-spacing.json)
- `prologue_validation_support.py`에서 이동과 안내, 게임 카메라를, `ending_runtime_support.py`에서 페이지별 시점과 곡명을 검사한다. 렌더 및 패키징 실행 보조 파일과 증거는 `Saved/`에 있다.

## A. 이전 문제 재현

**PASS** · 이전 Production 렌더에서는 점주가 카메라를 정면으로 바라봤고 좌상단 ‘첫날 안내’에 이동 키가 없었다. 이전 에셋에 새 이동 안내 단언을 적용한 PIE에서 단언이 실패했다. 이전 답장에서는 문이 이미 보였고, 720p의 공백 없는 긴 제목에서는 닫는 괄호가 한 줄을 차지했다. [이전 에셋 실행](../../Saved/MVPCompletion/20261129T163641Z-final-ux-red.json)

## B. 프롤로그 조작권 인계

**PASS** · 메모를 닫으면 점주와 컨트롤러가 매장 안쪽을 향하고 기존 플레이어 카메라로 돌아간다. 두 해상도에서 카메라 yaw −90°, pitch −8°를 확인했다. 기존 스프링암의 400cm 설정, 카메라 채널 충돌 검사, 12cm 프로브가 유지된다. 선반과 문 쪽 통로가 점주 뒤에서 보인다. 우측 카운터는 여전히 전경 일부를 차지한다. 기존 2.5초 스폰 타이머를 사용한다. [입력 매핑 및 카메라 감사](../../Saved/MVPCompletion/20261129T163919Z-final-ux-input-mapping.json)

`IA_Move`에는 WASD, 화살표, 게임패드 왼쪽 스틱이 매핑돼 있다. 시작 안내는 기본 키보드 조작인 ‘WASD · 이동’을 표시한다. 720p에서 약 218×48px이다. 기존 0.25초 갱신 주기에 시작점과의 수평 변위가 1cm를 넘었는지 확인해 한 번 접는다. 스폰 시에는 이동 여부와 관계없이 이동 안내를 닫고 이후 튜토리얼 안내의 레이아웃을 복구한다. 자동 입력으로 전진과 안내 숨김, 첫 대화, LP 선택과 ESC 후 튜토리얼 안내 복귀를 검증했다. 부모님 메모의 승인 문자열도 비교했다.

## C. 엔딩 시점

**PASS** · 첫 컷, 부모님 연락, 답장은 턴테이블 시점을 사용한다. 답장을 넘겨 운영 완료에 들어갈 때 기존 0.19초 화면 페이드로 닫힌 문을 처음 보여준다. 기존 Closing 조명, 승인 문구, 음반 회전과 오디오 인계, 두 타이틀 복귀 경로를 사용한다. 720p와 1080p에서 엔딩 UI가 준비된 각 페이지의 카메라와 점주 숨김 상태를 검사했다.

## D. 긴 LP 제목

**PASS** · 카탈로그의 공식 제목을 표시한다. 짧은 제목은 41 UMG 크기와 꺾쇠를 유지했다. 14자를 넘는 제목은 22 UMG 크기와 기존 자동 줄바꿈을 사용하고 바깥 꺾쇠를 생략한다. 공백 없는 23자 한글 시험 제목은 두 해상도에서 한 줄에 들어갔다. 본문과 ‘계속’ 버튼도 침범하지 않았다. 카드 높이를 조정해야 할 정도로 긴 향후 카탈로그 입력은 이번 검증 범위 밖이다.

## E. 720p·1080p 렌더 비교

**PASS** · 두 해상도에서 검증 목록의 PNG 19장씩을 원본 해상도 및 파일 무결성까지 확인했다. 비교용 엔딩은 RS003을 시작한 Day7 완료 테스트 상태다. 실제 장착 음반은 전체 주행으로 확인했다. 같은 긴 제목을 주입한 이전 1080p 원본은 없다.

| 장면 | 1280×720 | 1920×1080 |
| --- | --- | --- |
| 조작권 인계 | [이전](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-tutorial-explore.png) · [현재](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-tutorial-explore.png) · [이동 후](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-tutorial-explore-moved.png) | [이전](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-tutorial-explore.png) · [현재](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-tutorial-explore.png) · [이동 후](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-tutorial-explore-moved.png) |
| 부모님 연락 | [이전](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-1.png) · [현재](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-ending-1.png) | [이전](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-1.png) · [현재](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-ending-1.png) |
| 답장 | [이전](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-2.png) · [현재](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-ending-2.png) | [이전](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-2.png) · [현재](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-ending-2.png) |
| 운영 완료 | [이전](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-ending-3.png) · [현재](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-ending-3.png) | [이전](../../Saved/MVPCompletion/20261128T163751Z-final-presentation-release-1080-ending-3.png) · [현재](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-ending-3.png) |
| 긴 LP 제목 | [이전](../../Saved/MVPCompletion/20261128T163910Z-final-presentation-verified-720-unbroken-title.png) · [현재](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720-unbroken-title.png) | [현재](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-unbroken-title.png) |

[720p 전체 캡처와 입력·복귀 계측](../../Saved/MVPCompletion/20261129T164137Z-final-ux-final-720.json) · [1080p 전체 캡처와 입력·복귀 계측](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080.json)

## F. 실제 7일 전체 회귀

**PASS** · Cold Title에서 시작한 렌더 PIE가 튜토리얼 1회와 Day1–7 방문 16회를 완료했다. History 16건에 A–J와 RS001–RS006이 포함된다. 조명은 Morning → Morning → Rain → Sunset → Rain → Morning → Sunset → Closing이었다. 17회 감상·반응 애니메이션의 결과는 BEST 14회, GOOD 2회, POOR 1회였다. 첫 대사 시점 카메라의 위치 오차는 최대 0cm였다. [7일 주행 계측](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week.json) · [프로세스 판정](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week-process.json)

마지막 손님 J의 BEST 선곡은 RS001 〈비 갠 오후〉였다. 장착 음반의 33 RPM 회전을 확인했고, RS001 컴포넌트가 Ending A와 크레딧에서 유지됐다. `FinalStoryEvent`는 한 번 발생했다. 페이지 0–2는 턴테이블, 3–8은 매장 전경이었고 모든 준비된 엔딩 페이지의 카메라 위치 오차가 0cm였다. 타이틀 복귀 후 새 튜토리얼을 완료해 Day1 A 방문, History 0, UI와 오디오 잔류 없음까지 확인했다. Skip Credits는 두 해상도의 별도 렌더 실행에서 확인했다. [실제 LP와 부모님 연락](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week-ending-1.png) · [실제 LP와 답장](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week-ending-2.png) · [답장 후 운영 완료](../../Saved/MVPCompletion/20261129T164349Z-final-ux-week-ending-3.png)

**PASS · 마지막 손님 등급별 확인**. 전체 주행 J의 BEST(3점)는 RS001 〈비 갠 오후〉였다. Day7 진입 상태만 준비하고 I와 J를 실제 게임 경로로 진행한 분리 실행에서 J의 GOOD(2점)은 RS002 〈새벽의 찻집〉, POOR(0점)은 RS003 〈네온 질주〉를 표시했다. 최초 분리 실행의 `MVP_COLD_TITLE` 설정 누락은 스폰 전 타임아웃으로 드러났다. 최종 실행은 Cold Title에서 새 게임을 시작한 뒤 Day7 상태를 적용했다. [초기 실행 진단](../../Saved/MVPCompletion/20261129T165626Z-final-ux-good.json) · [GOOD 검증](../../Saved/MVPCompletion/20261129T165837Z-final-ux-day7-good.json) · [POOR 검증](../../Saved/MVPCompletion/20261129T170057Z-final-ux-day7-poor.json)

## G. Windows 빌드

**PASS** · Win64 Development Cook 769개 패키지, 오류 0건, 경고 12건. 동일 Cook 결과로 Stage, Pak/IoStore, Package 및 Archive가 성공했다. 패키지에서 조명 네 프리셋과 NanumGothic 배포 고지를 검사했다. D3D12 배포본에서 메인 맵, 외부 맵, Morning 스트리밍이 완료됐고 런타임 오류는 없었다. 부팅 확인 후 테스트가 프로세스를 종료했다. [Cook 결과](../../Saved/MVPCompletion/20261129T164242Z-final-ux-cook/result.json) · [Cook 로그](../../Saved/MVPCompletion/20261129T164242Z-final-ux-cook/stdout.txt) · [Packaging 결과](../../Saved/MVPCompletion/20261129T164403Z-final-ux-package/result.json) · [Boot 결과](../../Saved/MVPCompletion/20261129T164403Z-final-ux-package/packaged-final-streaming.json)

**PASS** · 최종 Blueprint 및 의존성 검사에서 패키지 374개를 확인했고 누락·Redirector·Compile 실패는 각각 0건이었다. 호스트 unittest 20개도 통과했다. [의존성 검사](../../Saved/MVPCompletion/20261129T170013Z-final-ux-final-dependency.json)

## 오디오와 남은 UX 검증

- **PASS · 오디오 경로 및 신호**. 두 해상도에서 Ending과 Credits의 동일 LP 컴포넌트, 두 타이틀 복귀의 오디오 정리, 새 세션을 검증했다. 1080p RS003 비교 실행의 마스터 출력 WAV는 스테레오 48kHz, 길이 6.144초, 피크 0.0722, RMS 0.0119였다. −55dB에서 0.2초 이상 무음 구간은 검출되지 않았다. 분석 범위는 첫 엔딩 페이지부터 크레딧 복귀 입력 전까지다. [WAV](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-ending-mix.wav) · [신호 계측](../../Saved/MVPCompletion/20261129T164242Z-final-ux-final-1080-process.json)
- **BLOCKED · 실제 청취**. 이번 환경에서는 음원의 체감 음량, 잔향, 타이틀 페이드의 감각을 들으며 검수할 수 없었다. 7일 PIE 로그에는 Audio Buffer Underrun이 적어도 한 건 기록됐다. 패키지 부팅은 무음 기술 검사다.
- **BLOCKED · 네이티브 마우스 Hover·Click**. 타이틀의 Windows Tab 입력은 ‘게임 종료’에 포커스를 옮겼다. 검사 창을 Windows 전경으로 가져오지 못해 실제 커서 이동과 클릭 전에 프로브가 멈췄다. [입력 프로브](../../Saved/MVPCompletion/20261129T165924Z-final-ux-native.json)
- **잔여 UX**. 우측 스피커가 화면을 크게 차지한다. 2.5초 안에 첫 이동을 시도하지 않은 플레이어의 이해도와 게임패드 조작은 수동 QA가 필요하다. 크레딧 다섯 화면은 닫힌 매장 전경을 공유한다. 이 보고서는 확인한 연출과 기능을 기록한다. UX 점수 8.0 달성은 독립 초회 플레이 평가가 필요하다.


- **PASS · 전환 프레임 표본**. 720p PIE에서 답장 직전부터 13프레임을 캡처했다. 턴테이블에서 Closing 전경으로 한 번 전환됐고, 계측된 두 포즈 사이에 제3의 카메라 위치는 없었으며, 모든 표본에서 점주가 숨겨져 있었다. 첫 전경 캡처에서 완료 UI가 나타나는 중이고 다음 캡처에서 글자와 두 버튼을 읽을 수 있다. MP4는 이 표본을 순서대로 재생하는 미리보기다. 창 녹화 시도는 검은 화면을 기록해 연속 화면 평가는 **BLOCKED**로 남겼다. [전환 계측](../../Saved/MVPCompletion/20261129T165523Z-final-ux-cut-frames.json) · [첫 전경 프레임](../../Saved/MVPCompletion/20261129T165523Z-final-ux-cut-frames-cut-01.png) · [표본 프레임 미리보기](../../Saved/MVPCompletion/20261129T165523Z-final-ux-cut-frames-frame-preview.mp4)

## 최종 작업 트리

HEAD와 브랜치는 시작 시점과 일치하고 staged 파일은 0개다. 이번 작업의 추가 변경은 Production 에셋 3개, 검증 스크립트 2개, 이 보고서다. 기존 `BP_RecordShelf.uasset`, `validate_day_week.py`, Final Presentation 보고서와 패키징에 사용한 `DefaultGame.ini`가 기준 SHA-256과 일치한다. Git 상태 조회에서 기존 ArtSource 하위 디렉터리 접근 권한 경고가 한 건 있었다.
