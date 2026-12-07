# RecordShop Phase 4B — LP 12종 확장 준비

## 기준선과 변경 범위

`feature/final-game-completion`, HEAD `e85369c2bcecd154f75fae638d9f289894b56252`의 Phase 4 Production을 기준으로 삼았다. 현재 카탈로그에는 실제 음원과 커버가 연결된 RS001~RS006이 있다. 새 음원 입수는 대기 중이다. [기존 Shipping 원장](../../Saved/Phase4/Win64Shipping/package-result.json) · [실제 Unreal 카탈로그 추출](../../Saved/MVPCompletion/20261202T125511Z-phase4b-inspect.json)

Production에서 선반 위젯 `WBP_RecordSelect`를 편집했다. 세 열과 최대 네 행을 만들고 목록 부분만 스크롤한다. 오른쪽 상세와 추천·미리 듣기 버튼은 고정한다. 전체·재즈·전자음악·포크·클래식 필터는 카탈로그의 Genre로 목록을 좁힌다. 필터를 바꾸면 미리 듣기를 정리하고 표시되는 첫 음반을 열람한다. 실제 추천은 별도 확정 버튼에서만 발생한다. [Unreal 설치 스크립트](../../Scripts/Unreal/install_adaptive_record_shelf.py) · [최종 Production 저장](../../Saved/MVPCompletion/20261202T131017Z-phase4b-polish-shelf.json)

## 6장 고정 의존성 조사

| 위치 | Phase 4에서 확인한 의존성 | 이번 처리 |
| --- | --- | --- |
| `WBP_RecordSelect.ConfigureRecordCandidates` | 길이 6을 하드코딩하고 각 ID를 CardRecord1~6에서 따로 조회 | 전달 목록의 길이와 공식 목록의 길이를 대조하고 1~12 범위에서 등록·중복·실제 재생·커버 참조를 검사한다. 공식 목록 순열도 허용한다. |
| 선반 WidgetTree 및 Construct | 3×2 레이아웃과 버튼 여섯 개 | 최대 12개 재사용 슬롯에 표시 음반을 채운다. 빈 행을 접고, 필터로 남은 음반을 앞에서부터 모은다. 여섯 장 운영 시 슬롯 7~12는 숨긴다. |
| Browse/Confirm | 인덱스 여섯 개에 정적 분기, 열람과 확정 분리 | 열람의 인덱스는 현재 표시 배열을 참조한다. 기존 확정 이벤트와 중복 확정 방어를 재사용한다. |
| 미리 듣기·설명 | 여섯 ID별 함수 분기 | 설명과 Preview 시작·길이를 두 ID 맵에서 조회한다. 미리 듣기 데이터가 없는 음반은 해당 버튼과 실행 경로가 비활성이다. 기존 여섯 구간은 그대로 이관했다. |
| 카탈로그·GameFlow·선반 Actor | `DefaultCandidateRecordIDs`에 현재 여섯 ID를 저장. `GetActiveCandidateRecordIDs`, `ResolvePlayableRecord`와 확정 경로는 입력 ID 기반 | 기존 목록과 데이터테이블을 그대로 둔다. 실제 음원 입수 시 검증된 행과 같은 ID 순서를 설정한다. |
| 추천 예외·방문별 예전 3장 | Phase 3의 다섯 가지 방문/ID 예외와 이전 방문별 후보 데이터 | 추천 예외는 해당 실제 음반에 그대로 유지한다. 예전 3장 목록은 분석·회귀 자료로 남는다. |
| 실내 물리 진열 | 메인 맵에 실물 슬리브 6장 | 화면의 선택 목록과 연결된 수량 제한은 없다. 현재 실내는 6장 전시를 유지한다. |
| 테스트 | 기존 데이터 대조, 원본 해시, `RS00+번호`, 96조합·6커버·여섯 구간 등 출시 기준선에 특화 | 기존 6장 회귀를 유지하고, 현재 6장·격리 12장·향후 실제 12장을 구분하는 확장용 Gate를 추가했다. |

## 신규 음반 데이터 입력

납품 JSON은 `version: 1`과 `records` 배열을 가진다. 기존 여섯 리메이크를 먼저 검토할 수 있고, 최종 납품은 RS001~RS012의 12행이다. 실제 제작 전 아래 태그 조합은 설계에만 쓴다.

| 필드 | 입력 |
| --- | --- |
| `id`, `title`, `artist` | `RS001`부터 연속 순서, 정식 한글 제목과 크레딧 표시용 아티스트. 리메이크의 기존 RecordID는 이력·엔딩용으로 유지한다. |
| `mood`, `genre`, `theme`, `energy` | Mood `Quiet/Restless`, Genre `Jazz/Electronic/Folk/Classical`, Theme `Traditional/Sociable/Adventurous/Reflective`, Energy `Low/Medium/High`. 에너지는 추천 점수에 쓰지 않는다. |
| `source_wav`, `audio_asset`, `cover_asset` | JSON 기준 WAV 경로, `/Game/RecordShop/Audio/Music/이름.이름` SoundWave와 `/Game/RecordShop/Art/Records/Covers/이름.이름` Texture2D 경로. 기본 감상 시간을 지키기 위해 WAV는 10초 이상이며 실제 임포트에서 비루프를 확인한다. |
| `description`, `preview_start`, `preview_duration` | 실제로 들은 특징을 바탕으로 비교에 필요한 설명, 대표 구간의 초 단위 시작과 5~8초 길이. 끝이 원본 WAV 길이 이내여야 한다. |
| `provenance` | `source`, `generated_at`, `plan_or_license`, `distribution_evidence`, `input_rights`. 원본 링크·생성일·적용 요금제나 라이선스·배포 근거·리메이크 입력 음원의 권한을 기록한다. |

`python Scripts/Unreal/record_catalogue_intake.py <납품.json>`은 WAV 헤더 길이·해시·미리 듣기 범위와 ID·태그·필수 메타데이터를 확인한다. 결과의 `table_rows`를 `DT_RecordCatalogue`, `catalogue_ids`를 `DA_RecordCatalogue.DefaultCandidateRecordIDs`, `shelf`의 설명과 시작·길이를 `WBP_RecordSelect.ShelfDescriptions` 및 `ShelfPreviewRanges`에 반영한다. 편집기에서는 SoundWave의 실제 로드·길이·비루프와 공식 커버·소스 해시를 다시 대조한다. 검증기는 카탈로그를 저장하지 않는다. [입력 검증기](../../Scripts/Unreal/record_catalogue_intake.py)

리메이크를 새 SoundWave 경로에 들여온 뒤 기존 RecordID가 가리키는 오디오 참조를 바꿀 수 있다. 기존 원본의 경로와 현재 Shipping 폴더를 보관한다. 제안은 현재 방문이 Genre 일치 점수를 받을 수 있는 네 장르를 사용한다. 장르를 더 추가한다면 필터, 화면 이름, 고객 태그를 함께 검토한다.

Suno에서 확보한 곡은 다운로드와 생성 당시 증빙을 같이 남긴다. 일반 무료 생성물에 나중 구독만으로 상업 이용권이 소급된다고 가정하지 않는다. 리메이크와 무료 체험 다운로드는 곡별 조건도 확인한다. 최종 음악 사용 시 `음악과 아트` 크레딧도 실제 제작 기록에 맞춘다. [Suno 유료 이용권](https://help.suno.com/en/articles/9601665) · [소급 조건](https://help.suno.com/en/articles/2425729) · [리메이크 조건](https://help.suno.com/en/articles/9604993)

## 고객 취향에 따른 신규 여섯 곡의 제작 방향

| ID | Genre / Mood / Theme / Energy | 요청할 질감과 플레이어가 비교할 이유 |
| --- | --- | --- |
| RS007 | Folk / Quiet / Traditional / Low | A·J의 익숙한 선율과 C·G의 어쿠스틱 합주에 걸친 차선. 나일론 기타와 익숙한 진행을 목표로 한다. RS005의 대화하듯 교대하는 두 기타와 구별한다. |
| RS008 | Jazz / Quiet / Reflective / Low | A·E·J의 조용한 재즈와 D·H의 여백. 짧은 피아노 솔로와 쉼을 목표로 한다. RS001의 익숙한 합주, RS002의 박자 사이 전기 피아노와 비교할 수 있어야 한다. |
| RS009 | Electronic / Restless / Reflective / Medium | B1·F1이 원하는 진행감을 주는 차선. 반복박 위에서 한 번씩 비워 주는 구성을 목표로 한다. RS003의 밀도 높은 질주와 구별한다. |
| RS010 | Electronic / Quiet / Reflective / Low | 조용한 신스를 찾는 B2·B3·I와 여백을 찾는 D·H의 차선. 낮고 드문 펄스와 긴 간격을 목표로 한다. RS004의 낯선 질감과 대비한다. |
| RS011 | Classical / Quiet / Sociable / Low | C·G·E의 대화할 공간과 D·H의 조용한 편성에 걸친 차선. 두 실내악 파트가 낮은 밀도로 주고받는 구성을 목표로 한다. RS006의 독백 같은 여운과 구별한다. |
| RS012 | Electronic / Restless / Adventurous / Medium | B1·F1의 두 번째 최적 후보. 짧고 새로운 리듬 구문으로 추진력을 주되 RS003과 다른 음색과 에너지 곡선을 목표로 한다. |

제시 태그를 넣어 산술 계산하면 신규 96칸은 BEST 2 / GOOD 33 / POOR 61이다. 기존 96칸은 BEST 16 / GOOD 19 / POOR 61이며, 가정한 192칸 합계는 BEST 18 / GOOD 52 / POOR 122다. 리메이크의 기존 태그를 유지할 때의 값이다. D1의 경우 여백을 강조한 새 음원이 실제로 대안으로 들리는지 확인한다. 같은 점수라도 음색·리듬·밀도 차이를 들을 수 있어야 의미가 있다. [방문별 태그 투영](../../Saved/Phase4B/tag-projection.json) · [실제 기존 대사와 추천](Phase3CoreFunNarrativeOverhaulReport.md)

## 재생과 감상 연출

기존 Preview는 선택된 SoundWave의 지정 지점부터 재생하고, 종료·필터·음반 변경·선반 닫기·추천 확정에서 Preview를 정리하고 일시정지한 매장 BGM을 복구한다. 본 재생의 기본 10초는 GameFlow 시간, 끝까지 듣기는 SoundWave의 자연 종료, 빠른 종료는 동일한 종료 요청으로 합쳐진다. Store BGM은 확정 LP의 동일 음원을 처음부터 재시작한다. 마지막 음반은 엔딩·크레딧을 지나 타이틀에서 정리된다. 긴 신곡마다 실제 자연 종료와 10초·빠른 종료의 경합을 새로 검증해야 한다. 현재 전주 러너의 75초 자연 종료 벽시계 제한과 850초 주행 제한은 곡 길이에 맞춰 조정하고, 실제 음원 길이에 대한 종료 판정은 유지한다. [재생 회귀](../../Scripts/Unreal/validate_day_week.py) · [BGM 인계 구현](../../Scripts/Unreal/install_audio_handoff.py)

권장 감상 카메라는 재생 직전의 [실제 Play 버튼 구도](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-TUTORIAL0-physical-4-PlaySwitch.png)에서 조작 UI를 제거하고 약 1초간 회전하는 판과 톤암을 보여준 뒤 [고객 구도](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-A1-customer-listening.png)로 전환하는 방식이다. LP의 실제 소리 시작을 기준으로 삼고 10초를 연장하지 않는다. 빠른 종료나 타이틀 이동 때 예약된 컷을 취소하고, Listening 상태와 현재 재생을 확인한 뒤에만 카메라를 바꾼다. 먼저 720p에서 이미 확보한 카메라로 전경 가림과 마우스 포커스를 확인할 설계 후보다.

Phase 4에서 720p 상세 추적은 23줄, 1080p는 10줄, 1440p는 2줄의 언더런을 기록했다. 720p·1080p의 집중 Preview 시험에서는 경고가 없었다. 720p 경고 시점은 긴 `FAsyncDecodeWorker`·`Render Audio`와 겹쳤고 마지막 J1에서는 Closing 로드와 PSO 대기가 함께 있었다. 장치 스케줄링과 실제 디코드·IO를 분리할 증거는 아직 부족하다. 새 음원은 편집기·Cook을 겹치지 않고, 같은 장치에서 기존과 새 음원을 각각 반복하여 Preview 시작, 첫 본 재생, 완곡 종료와 BGM 재시작, Closing의 시간을 대조한다. [기존 언더런 시계 대조](../../Saved/Phase4/insights-720/phase4-audio-timing.json) · [Phase 4 성능 조사](Phase4FinalArtDirectionRuntimePolishReport.md)

Phase 4B의 720p 단독 재검증에서는 경고 여섯 줄을 기록했다. Preview 11구간에는 없었고 감상 1, Result 1, Explore 2, 선반 2였다. J1의 Explore 경고는 PSO 대기 로그에서 132 ms 뒤에 나타났다. 장치 2 복구 누적은 45였다. 이번에는 상세 Trace 없이 CSV를 기록했으므로 이전 숫자와 차이가 나도 해결로 판단할 수 없다. [이번 경고 원장](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-runtime-summary.json) · [Preview 시간대](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-preview-audio.json)

## 검증

**720p 격리 12슬롯 및 추천 경로 — PASS.** 원본 6곡을 참조하는 테스트용 6개 행을 저장 없이 별도 테이블에 만들었다. 12개 슬롯의 상하 스크롤, 표시 목록에만 적용되는 장르 필터, 12번째 슬롯의 정확한 ID 확정, 중복 확정·누락·중복 ID·등록 외 ID 차단을 확인했다. Production GameFlow의 실제 추천 확정 경로에서 16방문×12ID를 실행했다. 격리 테스트의 음원·태그는 새 곡의 품질이나 향후 실점수를 검증하는 자료가 아니다. [192경로 원장](../../Saved/MVPCompletion/20261202T131051Z-phase4b-adaptive-final-720.json) · [상단](../../Saved/MVPCompletion/20261202T131051Z-phase4b-adaptive-final-720-top.png) · [하단](../../Saved/MVPCompletion/20261202T131051Z-phase4b-adaptive-final-720-bottom.png) · [재즈 필터](../../Saved/MVPCompletion/20261202T131051Z-phase4b-adaptive-final-720-genre.png)

**1080p 격리 12슬롯 및 추천 경로 — PASS.** 같은 확장 시험과 기존 미리 듣기 재생 중 전자음악 필터로 전환하는 정리 경로를 반복 확인했다. 720p 첫 렌더보다 행 높이를 늘려 6장 선택 화면에서 커버가 더 크게 보이게 했다. [192경로 원장](../../Saved/MVPCompletion/20261202T131206Z-phase4b-adaptive-final-1080.json) · [12슬롯 하단](../../Saved/MVPCompletion/20261202T131206Z-phase4b-adaptive-final-1080-bottom.png) · [재즈 필터](../../Saved/MVPCompletion/20261202T131206Z-phase4b-adaptive-final-1080-genre.png)

**기존 6장 추천·선반 계약 — PASS.** 정규 방문의 실제 추천 확정 96경로, 열람 후 확정 24경로, 예전 순열 18개와 잘못된 후보 4종을 기존 러너로 유지했다. [6장 실제 추천 원장](../../Saved/MVPCompletion/20261202T131320Z-phase4b-existing-96.json)

**Blueprint와 보존 — PASS.** Blueprint 37개, 의존성 476개, 누락·Redirector·컴파일 실패 각 0건. 기존 미리 듣기 시작·길이·설명 여섯 건의 일치 및 BGM 설정도 확인했다. 카탈로그와 테이블은 작업 전후 SHA-256이 동일하며 Phase 4 Shipping 실행 파일과 모든 게임 컨테이너 해시도 일치한다. 스테이지는 0건이다. [전체 정적 회귀](../../Saved/MVPCompletion/20261202T131417Z-phase4b-static.json) · [보존 해시](../../Saved/Phase4B/protection.json)

**Production 6곡 720p 전주 — PASS.** 실제 6곡과 방문 17회, 정규 이력 16건, 재방문 기억 6건, 첫 미리 듣기부터 새 게임 복귀까지 확인했다. B2 완곡은 30.80초, C2 빠른 종료는 2.33초였다. 추천 음원과 이어지는 BGM·엔딩이 같은 LP를 참조하고 타이틀에서 정리됐다. RS006 미리 듣기 UE 출력은 스테레오 7.45초다. [전체 주행](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720.json) · [6장 실제 선반과 미리 듣기](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-TUTORIAL0-shelf-preview.png) · [엔진 출력 WAV](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-preview-output.wav)

**납품 사전 검사 — PASS.** 기존 실제 WAV 여섯 개로 길이와 해시를 읽고 미리 듣기 범위를 확인했다. 시작 시점이 WAV 길이를 넘는 입력은 거부했다. 프로젝트의 기존 음원과 카탈로그는 이 시험에서 저장하지 않았다.

**실제 신규 음원 및 리메이크 청취 — 대기.** 확장 Gate는 실제 카탈로그에 12장이 등록되면 테스트 행 생성을 건너뛴다. 이 경우 각각의 SoundWave, 커버, 재생 구간과 설명을 확인한 뒤 같은 192경로를 실행한다. 신규 음원으로 미리 듣기, 완곡, 빠른 종료, 매장 BGM과 엔딩을 확인하려면 실제 납품이 필요하다.
