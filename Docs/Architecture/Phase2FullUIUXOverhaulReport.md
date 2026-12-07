# RecordShop Phase 2 UI/UX와 레코드 선택

2026년 12월 2일 · Unreal Engine 5.8.2 · Win64

## Git 기준선

`feature/final-game-completion`, HEAD `e85369c2bcecd154f75fae638d9f289894b56252`에서 시작했다. Phase 1A~1C의 미커밋 복구·내러티브·물리 턴테이블 작업 위에 적용했다. Unreal Editor API로 Production을 저장했다. 시작 시 변경 대상의 원본과 SHA-256을 검증 폴더에 보관했다. [Phase 1C 기준선](Phase1CTurntableListeningOverhaulReport.md) · [시작 해시](../../Saved/Phase2/baseline-hashes.json)

## 공통 시각 체계

세션에 첨부된 레퍼런스 이미지를 확인할 수 없어 요청의 크림·브라운·앰버 방향을 적용했다. 제목·본문·캡션과 런타임 한글은 기존 `NanumGothic_Font`를 사용한다. 크림 본문, 낮은 채도의 보조 텍스트, 호박색 강조, 월넛과 어두운 잉크 배경을 공통 함수에 모았다. 일반·호버·눌림·비활성 버튼의 배경과 패딩을 구분하고 키보드 Focus를 유지한다. 음반 표지의 인쇄 질감과 여백을 중심으로 시선을 배치했다. [공통 스타일](../../Scripts/Unreal/phase2_ui_style.py)

기준 UMG 크기는 로고 49, 진열장 제목 34, 상세 제목 29, 대화 본문 22, 보조 캡션 15~18이다. 대화와 메모는 줄 간격 1.12와 자동 줄바꿈을 사용한다. 버튼의 기본 여백은 가로 12와 세로 8이며, 패널은 4의 모서리 반경과 가는 경계선을 공유한다. 진열장 카메라는 0.2초 전환을 사용하고 프롤로그와 엔딩은 기존 전환을 쓴다.

## 앨범아트와 진열장

기존 `DT_RecordCatalogue`의 공식 제목·아티스트·태그·음원을 보존하고 `RS001`~`RS003`에 원본 제작 텍스처를 연결했다. `RS004`~`RS006`는 기존 커버를 사용한다. 세 새 커버는 빗물이 갠 창, 새벽의 찻잔, 달리는 빛줄기를 사용해 작은 썸네일에서도 형태와 색을 구분한다. 실제 음원 편곡 자료에서 악기와 소리의 특징을 짧게 정리해 상세 화면에 사용한다. [6장 커버 미리보기](../../Saved/Phase2/record-cover-contact-sheet.png) · [새 커버 출처와 권리](../../ArtSource/Records/Covers/provenance_rs001_rs003.json) · [기존 커버 출처](../../ArtSource/Records/Covers/provenance.json)

| ID | 공식 제목 · 아티스트 | 장르 | 표지 |
|---|---|---|---|
| RS001 | 비 갠 오후 · 창가의 세 사람 | 재즈 | 새 표지, 빗물이 갠 창 |
| RS002 | 새벽의 찻집 · 유월의 등불 | 재즈 | 새 표지, 새벽의 찻잔 |
| RS003 | 네온 질주 · 신호등 오락실 | 전자음악 | 새 표지, 달리는 빛줄기 |
| RS004 | 빛의 잔결 · 느린 회로 | 전자음악 | 기존 `T_RS004_Cover` |
| RS005 | 마주 놓은 의자 · 나무결 셋 | 포크 | 기존 `T_RS005_Cover` |
| RS006 | 남겨 둔 쉼표 · 작은 방 실내악 | 클래식 | 기존 `T_RS006_Cover` |

진열장은 실제 화면에 표시된 손님의 마지막 대사를 인용한다. 왼쪽 3열×2행에서 제목과 표지를 보고, 오른쪽에서 확대 표지·아티스트·장르·편곡 설명을 비교한다. 카드 열람은 우측 상세와 ‘선택한 음반’ 표시만 갱신한다. 확정 버튼이 기존 `RecordSelected` 경로를 실행하며 실제 `RecordCatalogue`에서 해당 ID의 레코드를 다시 검증한다. 6장 목록이 방문마다 열리고 원래의 방문별 후보 데이터는 이전 콘텐츠 기록으로 보존했다. [진열장 레이아웃](../../Scripts/Unreal/phase2_record_shelf_layout.py) · [Production 연결](../../Scripts/Unreal/install_phase2_record_shelf.py)

## 미리 듣기와 오디오 소유권

진열장 위젯이 이번에 살펴본 LP의 공식 음원을 한 컴포넌트로 4초 재생한다. 기존 매장 BGM이 있으면 미리 듣는 동안 같은 컴포넌트를 일시 정지한다. 정지, 음반 변경, 확정, Esc, 버튼으로 닫기, Widget Destruct에서 타이머와 미리 듣기 컴포넌트를 정리하고 기존 BGM을 재개한다. 확정 후에는 Phase 1C의 턴테이블과 매장 BGM 인계가 이어진다. 점수와 History는 확정 흐름에 남아 있다.

## 화면별 변경

| 화면 | Production 변경 |
|---|---|
| Title·Prologue | 기존 타이틀 조작과 부모님 메모 원문을 유지하고 서체, 버튼 위계와 메모 높이를 조정했다. |
| Tutorial·Explore | 기존 이동 안내를 유지한다. HUD는 실제 날짜, 현재 응대 수와 현재 매장 BGM을 읽는다. E 안내에 기존 상호작용과 같은 추적 경로를 사용한다. |
| 고객 대화 | 텍스트와 화자 위계를 조정하고 다음 버튼의 자리를 유지한다. 기존 카메라 준비와 재방문 대사 포맷을 사용한다. |
| Turntable·RPM | 실제 5개 부품과 노브 확대를 유지하고 한 줄 안내를 공통 스타일에 맞췄다. |
| Listening | 제목과 아티스트, 감상 상태 및 기존 완료 선택을 남긴다. 고객과 회전 LP 구도를 재사용한다. |
| Result | 고객 반응 문구와 보조 등급을 분리하고 기존 점수·퇴장·이력 처리 경로를 사용한다. |
| Day Transition | 실제 일정과 남은 고객 수를 이용해 시작·마감 카드를 표시한다. |
| Ending·Credits | 기존 장면과 마지막 LP 제목, 오디오 인계, Credits Skip을 유지하고 카드 여백과 버튼 상태를 맞췄다. |

## 컴파일과 추천 계약 — PASS

메인 맵과 GameMode의 의존성 468개를 탐색하고 Blueprint 37개를 컴파일했다. 누락 경로, Redirector, 컴파일 실패는 각 0건이다. 기존 A1 승인 원문, 보존 대사 110행과 프로필 3개를 확인했다. Production 추천 레코드의 해석과 계산기를 이용해 정규 방문 16×6의 96조합을 검증했다. 모든 방문에 BEST가 가능한 LP가 있으며, Tutorial 6조합은 별도 결과로 기록했다. [정적 Gate](../../Saved/MVPCompletion/20261202T093049Z-phase2-release-static.json) · [96조합 원장](../../Saved/MVPCompletion/20261202T093049Z-phase2-release-static-matrix.json) · [내러티브](../../Saved/MVPCompletion/20261202T093049Z-phase2-release-static-narrative.json)

## 직접 입력과 청취 범위

이전 Unreal 직접 Computer Use 승인 제약을 적용한다. 기술 실행은 실제 Production Rendered PIE, Unreal Slate 가상 키 입력, 엔진의 실제 메시 커서 트레이스와 부품 델리게이트로 구분해 기록한다. 직접 마우스 조작과 청취를 근거로 하는 체감 평가는 별도다.

## 연속 플레이 회귀

1080p Production 순회에서 첫 타이틀부터 두 번째 새 게임의 Day 1 A1 진입까지 확인했다. 테스트는 진열장 및 턴테이블 앞 접근 위치를 재현하고 실게임의 상호작용, Slate 버튼과 실제 부품 트레이스를 통과했다. 매 방문에서 6장 상세를 순서대로 열고 실제 확정은 한 번만 실행했다. Tutorial 1회와 A~J 정규 방문 16회, History 16건, 이전 음반 제목이 표시된 재방문 6건, RS001~RS006 실제 재생 및 매장 BGM 연결, Day 1~7 조명, FinalStoryEvent 1회를 확인했다. Tutorial과 돌아온 새 세션의 Day 1 이력은 0건이다. [1080p 전체 결과](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080.json) · [1080p 프로세스 판정](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-process.json)

실제 17회에 걸쳐 C01·C02·C03의 Talking·Listening·Reaction, 다섯 부품의 클릭 순서, 33·45·78 RPM, 선곡 전 턴테이블 차단, 사선·측면 접근과 장애물 차단, ESC 재진입을 검사했다. 화면 전환 후 커서와 이동·시점 입력 소유권, Result 중 입력 차단, 게임 재시작의 오디오·UI 정리도 확인했다. 1080p에서 재생 시작부터 Result까지 기본 감상 15회는 11.08~11.15초, 완곡 30.59초, 빠른 종료 2.38초였다. 이 값은 페이드와 톤암 정리를 포함한 엔진 계측이다.

1080p 게임플레이 로그에 예기치 않은 오류는 없었다. 게임플레이 시작에 앞서 에디터 자동화 스모크가 `Condition failed`를 15줄 남겼으며 판정 JSON에 그 줄을 기록했다.

### 추천 Matrix

실제 Production 고객을 방문마다 활성 상태로 두고 `ResolveRecommendationRecord`, `DialogueManager.CalculateLPScore`, `ClassifyRecommendationScore`를 호출했다. 이와 별도로 UI에서 실제 추천을 확정하고 턴테이블·반응·이력까지 진행한 표본이 1080p에서 17회다. 숫자는 Mood·Genre·Theme의 일치 개수다. 3점 BEST, 2점 GOOD, 0~1점 POOR다.

| 방문 | RS001 | RS002 | RS003 | RS004 | RS005 | RS006 |
|---|---:|---:|---:|---:|---:|---:|
| Tutorial | 2 | 3 | 0 | 1 | 2 | 1 |
| A1 | 3 | 2 | 0 | 1 | 1 | 1 |
| E1 | 2 | 3 | 0 | 1 | 2 | 1 |
| B1 | 0 | 0 | 3 | 2 | 0 | 0 |
| C1 | 1 | 2 | 0 | 1 | 3 | 1 |
| A2 | 3 | 2 | 0 | 1 | 1 | 1 |
| F1 | 0 | 0 | 3 | 2 | 0 | 0 |
| D1 | 1 | 1 | 0 | 1 | 1 | 3 |
| B2 | 1 | 1 | 2 | 3 | 1 | 1 |
| C2 | 1 | 2 | 0 | 1 | 3 | 1 |
| A3 | 3 | 2 | 0 | 1 | 1 | 1 |
| G1 | 1 | 2 | 0 | 1 | 3 | 1 |
| B3 | 1 | 1 | 2 | 3 | 1 | 1 |
| D2 | 1 | 1 | 0 | 1 | 1 | 3 |
| H1 | 1 | 1 | 0 | 1 | 1 | 3 |
| I1 | 1 | 1 | 2 | 3 | 1 | 1 |
| J1 | 3 | 2 | 0 | 1 | 1 | 1 |

정규 방문 16회 모두 BEST가 가능하다. Tutorial의 BEST는 RS002이고 첫 실전 A1은 RS001이다. 두 방문은 같은 진열장을 사용하며 손님의 요청과 추천 결과로 구별된다.

독립 회귀에서도 각 방문의 점수 처리에 실제 `HandleRecordSelected`를 연결해 96조합을 확인했다. 정규 배열 6개 슬롯과 기존 후보 순열의 18개 슬롯에서 열람과 확정을 따로 검사했다. 추천 확정 24건은 모두 정확한 ID를 한 번 전달했다. 잘못된 ID, 중복 ID, 부족하거나 과한 목록 네 유형은 차단됐다. 이 검증의 방문 준비는 격리된 Fixture이며, 턴테이블부터 이력까지는 실제 17회 순회 결과에 근거한다. [추천 확정 회귀](../../Saved/MVPCompletion/20261202T100415Z-phase2-shelf-permutations-v3.json) · [프로세스 판정](../../Saved/MVPCompletion/20261202T100415Z-phase2-shelf-permutations-v3-process.json)

## 렌더 디자인 자체 평가

- 가장 크게 달라진 화면은 진열장이다. 예전 화면의 텍스트 버튼 세 줄에서 표지 여섯 장과 상세 비교로 바뀌었다. 720p에서도 창, 찻잔, 속도선, 회로 무늬, 의자, 피아노 실루엣을 한눈에 구별했다. 처음 시안에서 표지가 카드에 비해 작아 그리드를 키웠고 선반 카메라를 연결했다. 손님 인용, 선택 표시, 장르와 편곡 설명이 서로 다른 역할로 읽힌다.
- 기존 대화 패널이 덮던 하체 일부와 손 주변이 보인다. 긴 대화와 재방문 LP 제목도 한글로 표시된다. 탐색 HUD는 목표, 현재 고객 진행, BGM만 가장자리에 표시한다. 일부 720p 원본 우측의 파란 문구는 프로파일링 실행의 `statnamedevents` 알림이다.
- 감상과 결과의 좌하단 카드는 얼굴과 상체를 확보한다. 결과 등급과 숫자는 보조 크기다. 턴테이블의 RPM·조작 안내는 부품을 가리지 않으나 작은 크기라 720p에서 매장 캡션보다 읽는 데 시간이 걸린다. 결과 문구는 기존 승인 피드백으로 유지되어 일부 고객 반응의 말투는 유사하다.
- 확인 기준은 화면 구성, 대비, 줄바꿈, 고객·매장 가림, 선택 피드백과 기술 입력이다. 실물 마우스·듣기 환경에서의 손맛, 소리 전환과 반복 플레이 만족도는 별도 체감 검증이 필요하다. 이 결과만으로 상용 출시 마감이나 10/10을 판정하기 어렵다.

## 720p 순회와 오디오

720p 단독 순회도 **PASS**다. 17회, History 16건, 재방문 6건과 전체 크레딧 5면을 진행했다. 1080p에서는 종료 화면에서 크레딧을 건너뛰어 직접 Title로 돌아갔다. 두 경로에서 새 게임과 Tutorial을 다시 시작해 History와 오디오·UI의 초기화를 확인했다. [720p 전체 결과](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo.json) · [720p 프로세스 판정](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-process.json)

720p에서는 공식 SoundWave 6개를 미리 듣기에 각각 연결해 엔진에서 재생했다. 총 11개의 재생 구간에서 자동 종료, 토글 정지, 음반 변경, Esc, 추천 확정과 경쟁 재생 방지를 검사했다. 미리 듣는 동안 점수, History, 턴테이블 음반과 GameFlow 상태가 유지됐다. E1에서는 기존 BGM과 같은 컴포넌트가 일시 정지됐다가 복구됐다. RS006의 시간 제한 도달 구간은 3.947초, 48kHz 스테레오 출력이고 피크 0.171, RMS 0.027이다. [원본 출력 WAV](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-preview-output.wav) · [미리 듣기 타임라인](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-preview-audio.json)

720p 단독 로그에 Underrun 경고 3건이 있었다. E1과 F1은 턴테이블 감상 중, J1은 Explore로 분류된 구간에서 발생했다. 계측된 미리 듣기 11구간의 경고는 0건이다. 1080p에서는 A1 턴테이블 감상 중 1건이었다. 플레이 횟수와 실행 부하가 달라 경고 수로 원인을 판단할 수 없으며, 경고 로그는 드롭아웃 발생 총계를 측정하는 지표가 아니다. 미리 듣기, 턴테이블, BGM의 컴포넌트와 정리 경로를 분리해 추적했다. 전역 음질·버퍼 구성은 기존 값을 사용한다. [720p 상태별 원장](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-audio-ledger.json) · [1080p 상태별 원장](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-audio-ledger.json)

Unreal Insights의 WASAPI 두 기준점을 맞췄을 때의 시계 차이는 1.16ms였다. 720p 경고 시점에 E1·F1·J1의 비동기 디코드가 각각 약 178·102·83ms 길어졌고 같은 구간에서 오디오 렌더 지연도 관측됐다. J1은 205ms 게임 프레임과 PSO 사전 캐시가 겹쳤다. 미리 듣기 관측 구간의 오디오 렌더 p95는 0.194ms이고 최대 0.310ms였다. 같은 미리 듣기 구간의 디코드 최대는 10.62ms였다. 측정은 디코드가 포함된 공통 병목을 좁히지만 지연의 원인까지 분리하지 못했다. [오디오 렌더·디코드·PSO 타임라인](../../Saved/Phase2/solo720-insights/phase2-audio-timing.json)

격리된 Audio Handoff 회귀에서 6장 각각의 턴테이블 음원, 같은 LP의 매장 BGM, 활성 컴포넌트 하나, 중복 콜백 방지를 확인했다. RS004는 자연 종료 후 새 컴포넌트에서 한 번 시작했고 정지·페이드 후 참조가 정리됐다. 별도 Day Audio 회귀에서는 RS001의 자연 전체 반복과 감상 진입 후 페이드 정리, 반복 정지 호출을 검사했다. [Audio Handoff 회귀](../../Saved/MVPCompletion/20261202T100831Z-phase2-handoff-fixture.json) · [Day Audio 회귀](../../Saved/MVPCompletion/20261202T101006Z-phase2-day-audio-fixture.json)

## Windows 배포 검증 — PASS

Win64 Cook과 패키징은 모두 종료 코드 0이다. D3D12 SM6로 메인 맵, Exterior, Morning 스트리밍이 완료됐고 치명 오류와 Blueprint 런타임 오류는 0건이었다. 런너가 부팅 확인 후 소유한 프로세스를 종료했다. 패키지 매니페스트에는 6개 공식 커버, 진열장·탐색·날짜 전환·감상 위젯과 한글 폰트가 포함됐다. NanumGothic 배포 라이선스도 확인했다. [Cook](../../Saved/MVPCompletion/20261202T095713Z-phase2-win64-cook/result.json) · [패키징](../../Saved/MVPCompletion/20261202T095846Z-phase2-win64-package/result.json) · [D3D12 부팅](../../Saved/MVPCompletion/20261202T095846Z-phase2-win64-package/packaged-final-streaming.json) · [Win64 배포 폴더](../../Saved/MVPCompletion/20261202T095846Z-phase2-win64-package/Archive/Windows) · [배포 매니페스트](../../Saved/MVPCompletion/20261202T095846Z-phase2-win64-package/Archive/Windows/Manifest_UFSFiles_Win64.txt)

패키지 단독 타이틀 프로파일은 240프레임, 활성 오디오 소스 0, Underrun 경고 0건이다. 프레임 시간 중앙값 34.40ms, p95 42.56ms, 콜드 부팅 최장 프레임 약 4.57초가 기록됐다. 이 프로파일은 패키지 타이틀 유휴 구간과 초기 스트리밍을 포함하므로 패키지 선곡·감상 중 성능을 별도로 확인할 여지가 있다. [타이틀 단독 실행](../../Saved/RuntimeStability/phase2-packaged-solo/report.json) · [프레임 요약](../../Saved/RuntimeStability/phase2-packaged-solo/profile-summary.json)

## 720p·1080p 수정 전후 원본

아래 링크는 원본 PNG다. 시작 시 SHA-256으로 확인한 Phase 1C 에셋을 격리 복사본에서 실행했고, 고객·턴테이블·엔딩은 이전 Phase 1C와 승인된 Presentation 실행의 원본을 함께 사용했다. `—`는 Phase 2에 새로 생긴 UI다. 엔진 화면 크기와 PNG 크기가 맞지 않거나 게임 장면이 그려지기 전에 저장된 프레임은 증거에서 제외했다.

2560×1440에서는 Tutorial과 Day 1 A1까지 선곡, 미리 듣기, 물리 턴테이블, 감상, 결과를 확인했다. [1440p 실행 결과](../../Saved/MVPCompletion/20261202T100604Z-phase2-shelf-1440.json) · [1440p 진열장 원본](../../Saved/MVPCompletion/20261202T100604Z-phase2-shelf-1440-A1-candidates.png) · [1440p 감상 원본](../../Saved/MVPCompletion/20261202T100604Z-phase2-shelf-1440-A1-customer-listening.png)

| 원본 화면 | 1280×720 | 1920×1080 |
|---|---|---|
| Cold Title | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-title-cold.png) → [이후](../../Saved/MVPCompletion/20261202T100226Z-phase2-final-opening-720-cold-title.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-title-cold.png) → [이후](../../Saved/MVPCompletion/20261202T100504Z-phase2-final-opening-1080-cold-title.png) |
| Prologue · 부모님 메모 | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-prologue-2.png) → [이후](../../Saved/MVPCompletion/20261202T100226Z-phase2-final-opening-720-prologue-2.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-prologue-2.png) → [이후](../../Saved/MVPCompletion/20261202T100504Z-phase2-final-opening-1080-prologue-2.png) |
| Tutorial Explore · 첫 이동 | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-tutorial-explore-moved.png) → [이후](../../Saved/MVPCompletion/20261202T100226Z-phase2-final-opening-720-tutorial-explore-moved.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-tutorial-explore-moved.png) → [이후](../../Saved/MVPCompletion/20261202T100504Z-phase2-final-opening-1080-tutorial-explore-moved.png) |
| Explore HUD · 목표와 매장 음악 | — → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-explore-E1.png) | — → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-explore-E1.png) |
| E 상호작용 안내 | — → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-explore-near-shelf.png) | — → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-explore-near-shelf.png) |
| C01 대화 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-A-first-dialogue.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A-first-dialogue.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-A-first-dialogue.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A-first-dialogue.png) |
| C02 대화 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-C1-line1.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-C1-line1.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-C1-line1.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-C1-line1.png) |
| C03 대화 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B1-line1.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-B1-line1.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B1-line1.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B1-line1.png) |
| 진열장 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-A1-candidates.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-candidates.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-A1-candidates.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-candidates.png) |
| 미리 듣기 | — → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-TUTORIAL0-shelf-preview.png) | — → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-TUTORIAL0-shelf-preview.png) |
| 턴테이블 · 덮개 | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-TUTORIAL0-physical-0-Lid.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-TUTORIAL0-physical-0-Lid.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-TUTORIAL0-physical-0-Lid.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-TUTORIAL0-physical-0-Lid.png) |
| RPM | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-TUTORIAL0-physical-2-RPMKnob.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-TUTORIAL0-physical-2-RPMKnob.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-TUTORIAL0-physical-2-RPMKnob.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-TUTORIAL0-physical-2-RPMKnob.png) |
| 감상 · C01 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-A1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-customer-listening.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-A1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-customer-listening.png) |
| 감상 · C02 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-C1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-C1-customer-listening.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-C1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-C1-customer-listening.png) |
| 감상 · C03 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-B1-customer-listening.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B1-customer-listening.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B1-customer-listening.png) |
| 완곡 선택 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-listen-through.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-listen-through.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-listen-through.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-listen-through.png) |
| Tutorial 반응 | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-TUTORIAL0-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-TUTORIAL0-reaction.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-TUTORIAL0-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-TUTORIAL0-reaction.png) |
| BEST · C03 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B1-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-B1-reaction.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B1-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B1-reaction.png) |
| GOOD · C03 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-B2-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-B2-reaction.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-B2-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B2-reaction.png) |
| POOR · C02 | [이전](../../Saved/MVPCompletion/20261202T083950Z-phase1c-final-capture-720-C2-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-C2-reaction.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-C2-reaction.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-C2-reaction.png) |
| 날짜 전환 | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T100223Z-phase2-before-720-day-transition-0.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-day-transition-0.png) | [이전](../../Saved/Phase2/phase1c_snapshot/Saved/MVPCompletion/20261202T101129Z-phase2-before-1080-day-transition-0.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-day-transition-0.png) |
| Ending · 마지막 LP | [이전](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-ending-0.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-ending-0.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-ending-0.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-ending-0.png) |
| Ending · 닫힌 매장 | [이전](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-ending-3.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-ending-3.png) | [이전](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6-ending-3.png) → [이후](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-ending-3.png) |
| Credits · 제작진 | [이전](../../Saved/MVPCompletion/20261202T074849Z-phase1c-week-720-focus-ending-4.png) → [이후](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-ending-4.png) | [이전](../../Saved/MVPCompletion/20261130T054843Z-sweep-complete-ui-1080-ending-4.png) → [이후](../../Saved/MVPCompletion/20261202T100332Z-phase2-final-credits-1080-ending-4.png) |

| 음반 상세 | 1280×720 | 1920×1080 |
|---|---|---|
| RS001 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS001.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS001.png) |
| RS002 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS002.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS002.png) |
| RS003 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS003.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS003.png) |
| RS004 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS004.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS004.png) |
| RS005 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS005.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS005.png) |
| RS006 | [상세 보기](../../Saved/MVPCompletion/20261202T094452Z-phase2-week-720-solo-A1-detail-RS006.png) | [상세 보기](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-detail-RS006.png) |

## 최종 판정과 남은 문제

| 항목 | 상태 | 근거 |
|---|---|---|
| Production UI와 각 화면 연결 | PASS | 공통 스타일 적용, 표지 6개, 실제 6장 추천, 제목·아티스트, 상태 기반 HUD, C01·C02·C03 렌더 |
| 추천·이력·GameFlow | PASS | 720p·1080p 각각 17회, History 16건, 재방문 6건, 정규 96조합, FinalStoryEvent 1회, 초기화, 전체 크레딧과 건너뛰기 |
| Preview·감상·매장 BGM | PASS | 6개 음원, 취소·정리·복구, 타이머 및 완곡, 조기 종료와 실제 사운드 출력 확인 |
| Blueprint·의존성·배포 | PASS | Blueprint 37개, Redirector·경로 누락 0건, 단위 테스트 20개, Win64 Cook·패키징 및 D3D12 부팅 |
| 배포 빌드 실제 선곡 성능·오디오 안정성 | PARTIAL | 전체 플레이 계측은 PIE다. 720p PIE의 Preview 외부에서 디코드 지연과 Underrun이 겹쳤고 패키지 콜드 타이틀에서 긴 초기 프레임이 남았다. |
| 직접 조작·청취·체감 품질 | BLOCKED | 승인 제약으로 실제 마우스 조작의 반응과 연속 플레이의 청취 경험을 측정할 수 없었다. |

진열장과 정보 위계는 시각적으로 개선됐다. 얇은 RPM 안내와 비슷하게 들리는 고객 결과 문구가 720p의 주요 디자인 잔여점이다. 기술 회귀가 통과했으며, 최종 체감 점수를 매기려면 실제 패키지에서 직접 조작과 청취를 해야 한다.

작업 종료 시 브랜치와 HEAD는 시작 기준과 같고 Git 인덱스의 변경은 0건이다. 패키징에 사용한 임시 설정을 복구한 뒤 DefaultGame·DefaultEngine·DefaultInput 세 파일의 SHA-256 일치를 확인했다.
