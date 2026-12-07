# RecordShop Phase 4C · 최종 사운드트랙과 12장 카탈로그

## 작업 기준선

`feature/final-game-completion`의 `e85369c2bcecd154f75fae638d9f289894b56252`와 Phase 4B 작업 트리를 기준으로 했다. LP 커버 6종과 레코드 ID, 기존 가상 아티스트, 추천 태그를 가져왔다. 이전 Phase 4 Shipping과 기존 SoundWave는 비교용으로 별도 보존했다. 완료 시 원본 WAV 12개, 기존 Texture2D 6개, Phase 4 실행 파일 및 컨테이너 5개의 SHA-256을 대조했다. 스테이징은 0건이다. [Phase 4](Phase4FinalArtDirectionRuntimePolishReport.md) · [Phase 4B](Phase4BMusicCataloguePreparationReport.md) · [보존 확인](../../Saved/Phase4C/preservation.json)

## WAV 및 Unreal 임포트 — PASS

납품 파일은 `RS001 — 비 갠 오후.wav` 형식으로 번호와 곡명이 들어 있다. 12개 원본과 12개 임포트용 WAV를 끝까지 디코딩했다. 모두 48 kHz, 16비트 PCM, 스테레오다. 원본과 파생 WAV의 PCM SHA-256이 각 곡에서 일치했다. 원본의 Suno 메타데이터와 샘플을 보존했다. 적용한 게인은 0 dB이며 12곡의 통합 음량 차이는 1.8 LU다. 최대 True Peak는 −2.7 dBTP이고 풀스케일 샘플은 0건이었다. [WAV 검사 JSON](../../Saved/Phase4C/music-audit.json) · [검사표 CSV](../../Saved/Phase4C/music-audit.csv) · [재현 스크립트](../../Scripts/Unreal/measure_phase4c_music.py)

곡 중간에는 −50 dBFS 미만이 0.2초 이상 지속된 구간이 없었다. 이 조건에 맞는 시작 구간은 RS003의 0.024~0.276초와 RS004의 0.017~0.558초였다. 끝부분은 RS002·005·007·008·010·011에서 검출됐다. 전체 구간의 정확한 타임스탬프는 검사 JSON에 기록했다.

Unreal에 곡별로 독립된 `SW_RS001_Suno`~`SW_RS012_Suno` SoundWave를 임포트했다. 에디터가 읽은 실제 길이와 WAV 헤더가 0.02초 이내로 일치한다. 기존 SoundWave와 같은 내장 볼륨 0.8, 압축 품질 80, 비루프를 사용했다. 샘플레이트 및 버퍼의 전역 설정은 그대로 두었다. [Production 저장 및 재생 길이](../../Saved/MVPCompletion/20261202T140215Z-phase4c-install-soundtrack.json)

## 카탈로그, 커버와 미리 듣기

곡의 소개, 상위 장르, 추천용 태그는 요청에 적힌 제작 의도를 바탕으로 작성했다. 에너지 태그는 추천 점수에 관여하지 않는다. 신규 곡의 아티스트는 매장 세계관을 위한 가상 이름이다. 실제 연주 악기와 음색은 사람의 청취가 남아 있다. [설정과 소개 원문](../../Scripts/Unreal/phase4c_music_content.json)

미리 듣기는 전곡 7초다. 비교적 안정적으로 신호가 있는 구간을 골랐고, 선정 구간의 400 ms 창 중앙값은 해당 곡의 중앙값에서 0.1 LU 이내에 있다. 음악적으로 가장 기억에 남는 부분인지는 청취로 판단해야 한다. `WBP_RecordSelect.ShelfPreviewRanges`의 곡별 값을 Unreal의 재생 시작과 종료 타이머에 연결했다.

| LP | ?? ? ???? | ?? ? Mood ? Theme ? Energy | ??(?) | Peak dBFS | True Peak dBTP | LUFS-I | ?? ??(?) |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| RS001 | 비 갠 오후 ? 창가의 세 사람 | Jazz ? Quiet ? Traditional ? Low | 146.40 | -3.21 | -3.2 | -15.9 | 9?16 |
| RS002 | 새벽의 찻집 ? 유월의 등불 | Jazz ? Quiet ? Sociable ? Low | 193.56 | -3.24 | -3.2 | -15.6 | 19?26 |
| RS003 | 네온 질주 ? 신호등 오락실 | Electronic ? Restless ? Adventurous ? High | 162.04 | -3.19 | -3.2 | -15.6 | 27?34 |
| RS004 | 빛의 잔결 ? 느린 회로 | Electronic ? Quiet ? Adventurous ? Low | 168.40 | -4.56 | -4.6 | -16.0 | 16?23 |
| RS005 | 마주 놓은 의자 ? 나무결 셋 | Folk ? Quiet ? Sociable ? Low | 192.00 | -3.69 | -3.7 | -15.6 | 8?15 |
| RS006 | 남겨 둔 쉼표 ? 작은 방 실내악 | Classical ? Quiet ? Reflective ? Low | 172.00 | -3.36 | -3.4 | -16.1 | 8?15 |
| RS007 | 토요일의 발걸음 ? 모퉁이 스윙단 | Jazz ? Restless ? Traditional ? High | 155.12 | -2.75 | -2.7 | -15.7 | 8?15 |
| RS008 | 자정의 푸른 방 ? 청색 심야 합주 | Jazz ? Quiet ? Reflective ? Low | 194.28 | -3.06 | -3.1 | -16.2 | 24?31 |
| RS009 | 오래된 미래 ? 내일 전파국 | Electronic ? Restless ? Reflective ? Medium | 138.00 | -5.70 | -5.7 | -15.5 | 16?23 |
| RS010 | 바람이 부는 쪽으로 ? 바람결 산책단 | Folk ? Quiet ? Adventurous ? Medium | 82.44 | -3.32 | -3.3 | -14.6 | 30?37 |
| RS011 | 보내지 못한 편지 ? 접어 둔 문장들 | Folk ? Quiet ? Reflective ? Low | 168.00 | -3.27 | -3.3 | -16.4 | 32?39 |
| RS012 | 작은 축제 ? 골목의 실내악단 | Classical ? Quiet ? Sociable ? Medium | 73.52 | -2.80 | -2.8 | -15.7 | 27?34 |

RS007~012의 스윙화, 심야 창문, 레트로 일몰, 연, 봉투, 실내악 현악기 표지를 모두 오리지널로 제작했다. 1024×1024 PNG 여섯 개와 생성 스크립트, SHA-256을 보관했다. 기존 RS001~006 원본과 Unreal 텍스처를 재사용했다. [커버 원본과 제작 기록](../../ArtSource/Records/Covers/provenance_rs007_rs012.json)

메인 맵의 중간 선반에도 신규 표지 여섯 개를 배치했다. 선반의 실제 메시 삼각형을 검사해 받침 높이와 기존 음반에서 떨어진 거리를 확인했다. 추가 디스플레이는 통과 충돌과 내비게이션에 관여하지 않는다. [월드 배치 저장](../../Saved/MVPCompletion/20261202T140836Z-phase4c-install-shelf-art-final.json)

## 12장 선택 화면

Phase 4B의 세 열 선반에 RS001~012를 연결했다. 전체·재즈·전자음악·포크·클래식을 플레이어가 선택한다. 스크롤은 커버 영역에 적용되고, 상세 제목·아티스트·소개, 미리 듣기, 추천 확정은 오른쪽에 남는다. 장르 필터를 바꾸면 미리 듣기가 정리된다. 추천 확정 전에 커버를 살펴봐도 History와 Gameplay 판정은 변경되지 않는다.

720p에서는 초기에 일부 저해상도 밉이 보이다가 커버 상세 이미지가 렌더 중 선명해졌다. 하단 행에서 신규 커버 여섯 장의 실루엣이 충분히 구별됐고, 긴 제목 `바람이 부는 쪽으로`도 잘리지 않았다. 720p·1080p·1440p에서 실제 네 장르 필터와 스크롤, 첫 번째와 마지막 음반의 추천 확정을 검증했다. 720p 연속 주행에서는 Slate 입력과 키보드 포커스로 12장 상세 정보에 접근했다. [720p 상단](../../Saved/MVPCompletion/20261202T140508Z-phase4c-adaptive-720-top.png) · [720p 하단](../../Saved/MVPCompletion/20261202T140508Z-phase4c-adaptive-720-bottom.png) · [1080p 필터](../../Saved/MVPCompletion/20261202T140636Z-phase4c-adaptive-1080-genre.png) · [1440p 하단](../../Saved/MVPCompletion/20261202T143424Z-phase4c-adaptive-1440-bottom.png) · [1440p 검증](../../Saved/MVPCompletion/20261202T143424Z-phase4c-adaptive-1440.json)

## 추천 밸런스 — PASS

음반의 Mood·Genre·Theme 각 일치에 1점을 주고, 기존 다섯 방문별 예외와 BEST·GOOD·POOR 경계를 유지했다. 기존 6곡 96칸은 BEST 16, GOOD 19, POOR 61로 이전 실행의 각 칸과 일치했다. 신규 96칸은 GOOD 33, POOR 63이다. 전체 192칸은 **BEST 16, GOOD 52, POOR 124**이며 16회 방문 모두에 BEST와 GOOD이 있다. 신규 여섯 음반 모두 적어도 두 방문에서 GOOD이다. 신규 음반에 BEST를 만들기 위한 방문 프로필 변경은 필요하지 않았다. [기존 96칸](../../Saved/MVPCompletion/20261202T131320Z-phase4b-existing-96.json) · [12개 실제 음반의 192칸](../../Saved/MVPCompletion/20261202T140508Z-phase4c-adaptive-720.json)

RS007은 재즈를 찾는 A·J에게 템포를 양보하는 대안이다. RS008은 차분한 재즈나 성찰을 원하는 손님에게, RS009는 움직이는 전자음악을 찾는 B1·F1에게 어울린다. RS010은 포크나 다른 질감을 원하는 손님에게, RS011은 혼자 들을 자리를 원하는 손님에게, RS012는 편안한 모임이나 실내악을 원하는 손님에게 각각 합리적인 대안이다. 실제 비교에 사용되는 소개에는 점수와 정답 태그를 표시하지 않는다.

?? ?? RecordID ? ? ???? 0~1? POOR, 2? GOOD, 3? BEST?.

| ?? | 001 | 002 | 003 | 004 | 005 | 006 | 007 | 008 | 009 | 010 | 011 | 012 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 3 | 2 | 0 | 1 | 1 | 1 | 2 | 2 | 0 | 1 | 1 | 1 |
| E1 | 2 | 3 | 0 | 1 | 2 | 1 | 1 | 2 | 0 | 1 | 1 | 2 |
| B1 | 0 | 0 | 3 | 2 | 0 | 0 | 1 | 0 | 2 | 1 | 0 | 0 |
| C1 | 1 | 2 | 0 | 1 | 3 | 1 | 0 | 1 | 0 | 2 | 2 | 2 |
| A2 | 3 | 2 | 0 | 1 | 1 | 1 | 2 | 2 | 0 | 1 | 1 | 1 |
| F1 | 0 | 0 | 3 | 2 | 0 | 0 | 1 | 0 | 2 | 1 | 0 | 0 |
| D1 | 1 | 1 | 0 | 1 | 1 | 3 | 0 | 2 | 1 | 1 | 2 | 2 |
| B2 | 1 | 1 | 2 | 3 | 1 | 1 | 0 | 1 | 1 | 2 | 1 | 1 |
| C2 | 2 | 2 | 0 | 1 | 3 | 1 | 0 | 1 | 0 | 2 | 2 | 2 |
| A3 | 3 | 2 | 0 | 1 | 1 | 2 | 2 | 2 | 0 | 1 | 1 | 1 |
| G1 | 1 | 2 | 0 | 1 | 3 | 1 | 0 | 1 | 0 | 2 | 2 | 2 |
| B3 | 1 | 1 | 2 | 3 | 1 | 2 | 0 | 1 | 1 | 2 | 1 | 1 |
| D2 | 2 | 1 | 0 | 1 | 1 | 3 | 0 | 2 | 1 | 1 | 2 | 2 |
| H1 | 1 | 1 | 0 | 2 | 1 | 3 | 0 | 2 | 1 | 1 | 2 | 2 |
| I1 | 1 | 1 | 2 | 3 | 1 | 1 | 0 | 1 | 1 | 2 | 1 | 1 |
| J1 | 3 | 2 | 0 | 1 | 1 | 1 | 2 | 2 | 0 | 1 | 1 | 1 |

## 음악 이용 조건과 Credits — PARTIAL

사용자가 유료 플랜으로 당일 제작했다고 확인했다. WAV 12개의 `comment`에 Suno 생성 정보가 있으며 생성 시각은 2026-12-02 13:37:21~13:53:38 UTC다. 곡별 UUID와 WAV SHA-256을 기록했다. UUID로 만든 후보 URL은 검증되지 않았고, 계정의 구독 기간과 공식 다운로드 내역, 업로드 소스의 사용 권한은 별도 증빙이 남아 있다.

Suno 공식 안내는 유료 구독 중 허용된 경로로 다운로드한 곡의 게임 이용을 포함한다. 공식 약관에는 업로드 자료의 권한과 공동 리믹스 제한이 있다. 개별 트랙의 권리 확인 없이 외부 배포 승인 상태로 기록할 수 없다. [유료 구독 이용 조건](https://help.suno.com/en/articles/9601665) · [Suno 공식 약관](https://suno.com/terms)

게임의 음악과 아트 페이지, Shipping에 포함하는 고지문에 RecordShop 팀과 제작 도구 Suno를 적었다. 게임 속 가상 아티스트 이름은 별도 문장으로 명시했다. [Credits 저장 증거](../../Saved/MVPCompletion/20261202T140349Z-phase4c-install-credits.json) · [배포 고지 원문](../../Content/RecordShop/Licenses/ThirdParty_Credits.txt)

## 감상 카메라와 종료

`BP_GameFlowManager`는 재생과 함께 조작 패널을 내리고 감상 UI를 표시한다. 회전하는 LP와 바늘은 기존 턴테이블 카메라에서 약 1.35초 동안 보이며, 이후 기존 손님 감상 카메라로 0.25초 전환한다. 카메라용 타이머는 오디오 재생과 기존 감상 타이머를 늦추지 않는다. 감상 종료, 모달 닫기, 타이틀 이동에서 카메라 예약을 정리한다. [Blueprint 수정·컴파일](../../Saved/MVPCompletion/20261202T140320Z-phase4c-install-listening-camera.json) · [이전 감상 렌더](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-TUTORIAL0-customer-listening.png)

기본 감상 10초, 완곡 선택, 빠른 종료는 기존 경로를 사용한다. 완곡은 비루프 SoundWave의 오디오 완료 이벤트에 맞춰 끝난다. 감상 종료 뒤 페이드와 톤암 정리, 결과, History, 같은 음반의 Store BGM 인계를 차례로 처리한다.

**720p Production 7일 회귀 — PASS.** 17 Cycle, History 16건, 재방문 기억 6건, Tutorial 이력 0건, 고객 C01/C02/C03, BEST·GOOD·POOR 애니메이션, Day 1~7과 Closing 조명, FinalStoryEvent 1회를 확인했다. 12곡 각각에서 추천 확정, 실제 SoundWave 재생, 결과 후 같은 곡의 Store BGM 인계를 검증했다. 엔딩과 크레딧은 RS007 〈토요일의 발걸음〉을 사용했다. 타이틀에서 음원이 정리됐고 새 게임의 Tutorial을 마친 뒤 다시 Day 1로 진입했다. [주행 원장](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720.json) · [새 음반 엔딩](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-ending-0.png) · [음악 크레딧](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-ending-5.png)

기본 감상 15회는 재생 시작부터 결과 UI까지 11.21~11.28초였다. 이 값은 10초 감상과 종료 연출을 합한 시간이다. B2에서 82.44초 길이의 RS010을 끝까지 듣고 83.99초에 결과가 열렸다. C2는 회전 LP 화면에서 빠른 종료를 선택해 1.80초에 결과에 도달했다. 중복 종료 콜백은 이력을 추가하지 않았다. 고객 카메라 전환 시작은 재생 관측 시점으로부터 1.35~1.40초였다. [회전 LP](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-TUTORIAL0-platter-intro.png) · [전환 후 감상](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-TUTORIAL0-customer-listening.png) · [RS010 완곡](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-listen-through.png)

## 미리 듣기, 로딩과 언더런 — PARTIAL

전주 회귀의 실제 선반에서 미리 듣기 17구간과 12개 SoundWave를 확인했다. 음반 변경, 중지, 시간 종료, 선반 닫기, 확정, 필터 변경을 검증했다. 미리 듣기 중 기존 매장 BGM을 일시 정지하고 마치면 재개했다. 미리 듣기만으로 추천·History·턴테이블 상태가 변하지 않았다. RS012 미리 듣기의 UE 스테레오 출력은 6.976초였으며 신호 검사를 통과했다. [실제 선반의 RS012 미리 듣기](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-TUTORIAL0-shelf-preview.png) · [엔진 출력 WAV](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-preview-output.wav)

BINKA 빌드 로그에 곡별 9~27개 청크가 기록됐다. 스트리밍 청크 분할 한도는 기존 256 KiB다. Store BGM은 볼륨 0.18, 페이드 인 0.5초, 페이드 아웃 0.6초를 유지한다. 최종 720p 단독 주행의 프레임 시간 p95는 60.66 ms, PIE 장치 2의 오디오 렌더 시간 p95는 0.482 ms였다. 에디터와 테스트 계측이 포함된 값이다. [임포트 및 청크 로그](../../Saved/MVPCompletion/20261202T140215Z-phase4c-install-soundtrack.log) · [Blueprint 및 오디오 설정 검증](../../Saved/MVPCompletion/20261202T143340Z-phase4c-static.json)

최종 주행에는 언더런 경고 4건이 남았다. F1 결과, G1 선반, D2 탐색, J1 종료 직전 탐색이며, J1의 경고 94 ms 전에 100 ms PSO 대기가 기록됐다. 최종 미리 듣기 17구간에는 경고가 없었다. 앞선 주행의 RS012 미리 듣기에는 경고가 두 번 있었고, Phase 4B의 11구간에는 없었다. 곡 길이와 디코더를 원인으로 특정할 수 있는 증거는 아직 없다. [최종 런타임 원장](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-runtime-summary.json) · [최종 미리 듣기 원장](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-preview-audio.json) · [이전 6곡 비교](../../Saved/MVPCompletion/20261202T131508Z-phase4b-six-week-720-preview-audio.json)

같은 720p PIE 장치에서 기존 6곡과 리메이크 6곡을 번갈아 0초와 7초부터 재생했다. 기존 음원 12회와 새 음원 12회 모두 재생·정지를 통과했고 언더런 경고는 0건이었다. 앞선 경고가 있었던 RS012의 실제 27~34초 구간을 같은 장치에서 두 번 더 재생했으며 경고는 재현되지 않았다. 긴 주행에서 간헐적으로 발생하는 언더런과 로딩 비용은 별도로 추적해야 한다. [A/B 검증](../../Saved/MVPCompletion/20261202T144049Z-phase4c-audio-ab-final-720.json) · [A/B 경고 집계](../../Saved/Phase4C/audio-ab-warnings.json)

## 검증 범위

**정적 회귀 — PASS.** Blueprint 37개가 컴파일됐고 의존 패키지 494개에서 누락과 Redirector가 없었다. 승인 대사, 고객 프로필·몬타주, 192개 점수와 실제 음원 길이를 저장본에서 재검사했다. 호스트 테스트 21개도 통과했다. 일부 렌더 환경의 기존 엔진 시작 스모크 오류는 로그에 남아 있으며 주행 중 예기치 않은 오류는 0건이었다. [정적 검증](../../Saved/MVPCompletion/20261202T143340Z-phase4c-static.json) · [720p 프로세스 게이트](../../Saved/MVPCompletion/20261202T141936Z-phase4c-final-week-720-process.json)

**크레딧 건너뛰기 — PASS.** 1080p의 별도 종료 전용 기술 검증에서 RS012 〈작은 축제〉가 재생되는 실제 종료 UI를 열고, 키보드 포커스로 크레딧을 건너뛰었다. 타이틀의 오디오 정리와 새 게임 초기화를 확인했다. 17 Cycle 연속 주행의 RS007 엔딩은 크레딧 전 페이지를 확인했다. [RS012 종료 전용 검증](../../Saved/MVPCompletion/20261202T143539Z-phase4c-skip-credits-1080.json)

**Windows Shipping Cook·Packaging — PASS.** Phase 4와 별도 경로에서 12곡 콘텐츠를 새로 Cook했다. Blueprint 프로젝트의 설정과 기존 Win64 실행 타깃을 검증한 뒤 해당 타깃을 재사용했다. SoundWave 12개, 커버 12개, 선반 머티리얼, 카탈로그, UI와 레벨 등 저장된 에셋 패키지 46개의 해시를 Cook 레지스트리 및 아카이브와 대조했다. 크레딧 고지문을 포함했다. 용량은 약 556 MiB다. [Win64 실행 파일](../../Saved/Phase4C/Win64Shipping/Archive/RecordShop.exe) · [패키지 검증 원장](../../Saved/Phase4C/Win64Shipping/package-result.json)

**Windows Shipping D3D12 부팅 — PASS.** 패키지 실행 파일로 720p와 1080p의 D3D12 모듈 로드와 프로세스별 GPU 3D 사용을 확인했다. 첫 1080p 관찰은 양수 GPU 표본이 1개였고, 60초 재검사에서는 마지막 네 표본 중 3개가 양수라 동일 임계값을 통과했다. [720p 부팅](../../Saved/Phase4C/Win64Shipping/D3D12-1280x720-20261202T143919Z/result.json) · [1080p 재검사](../../Saved/Phase4C/Win64Shipping/D3D12-1920x1080-20261202T144255Z/result.json)

직접 마우스 조작과 사람의 청취는 승인 제약으로 **BLOCKED**다. 렌더, Unreal의 입력·사운드 상태 검증, 신호 분석으로 확인한 범위를 위에 기록했다. 장르 제작 의도와 실제 음악의 일치, 미리 듣기 대표성, 긴 곡의 체감 페이스는 청취 검수가 남아 있다.
