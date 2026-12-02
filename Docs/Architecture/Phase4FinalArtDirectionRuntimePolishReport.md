# RecordShop Phase 4 — 최종 아트·공간·런타임 검증

2026년 12월 2일 · Unreal Engine 5.8.2 · Windows 11 · RTX 3070 8 GiB · i7-12700KF

## 1. 기준선과 변경 범위

`feature/final-game-completion`의 HEAD는 `e85369c2bcecd154f75fae638d9f289894b56252`다. 시작 시 `origin/develop`과 로컬 HEAD의 차이는 0/0이었다. 이전 Phase 1A~3 미커밋 변경을 포함해 작업했다. 시작 시 스테이지는 비어 있었고 기존 오디오 임시 디렉터리의 접근 경고가 있었다. [시작 Git 원장](../../Saved/Phase4/phase3-baseline.json)

이전 Windows 패키지는 `20261202T113103Z-phase3-final-win64-package`의 **Development** 빌드다. Phase 3에서 마지막으로 변경한 26개 저장 에셋이 해당 패키지의 배포 명세에 있었고, 변경 전 Production 파일의 UE 저장 해시 26개가 Cook 레지스트리에서 각각 한 번씩 확인됐다. 이 검사는 해당 26개를 대상으로 했다. 게임 컨테이너의 SHA-256은 `78a8dea4cc4bcd8e9582632a40ae30ce1a97bdeffd070eb8be70e13acf0f6827`다. [대조 원장](../../Saved/Phase4/phase3-baseline.json) · [Phase 3 최종 보고서](Phase3CoreFunNarrativeOverhaulReport.md)

종료 대조에서도 브랜치와 HEAD가 같고 스테이지는 0건이다. Phase 3 대상 26개 중 25개가 바이트 단위로 동일했다. 나머지 1개는 크레딧 본문을 저장한 `BP_GameFlowManager`다. [종료 Git 및 기존 에셋 해시](../../Saved/Phase4/final-git-baseline.json)

| 변경 | 저장한 Production 대상 | 검증 근거 |
| --- | --- | --- |
| 내부 연출 | `L_RecordShop_Greybox`, `M_Shelf_RS001_Cover`~`M_Shelf_RS006_Cover` | Unreal Editor에서 기존 진열면과 원본 커버를 연결하고 스피커와 대화·감상 카메라를 저장했다. [저장 원장](../../Saved/MVPCompletion/20261202T115717Z-phase4-shop-scene.json) |
| 영업일 분위기 | `L_RecordShop_Light_Morning`, `L_RecordShop_Light_Rain`, `L_RecordShop_Light_Sunset` | 기존 광원과 포스트프로세스만 보정했다. [저장 원장](../../Saved/MVPCompletion/20261202T115627Z-phase4-apply-lighting-credits-install_phase4_lighting.json) |
| 크레딧과 배포 고지 | `BP_GameFlowManager`의 `RefreshEndingPresentation` 내 크레딧 본문 2개, `ThirdParty_Credits.txt` | 실제 에셋과 출처 기록을 대조했다. 원본 후속 검증용 데이터와 테스트에도 반영했다. [크레딧 데이터](../../Scripts/Unreal/ending_content.json) · [배포 고지](../../Content/RecordShop/Licenses/ThirdParty_Credits.txt) |
| 계측 | `validate_day_week.py`의 선택적 PIE CSV 캡처 | 기존 검증식은 유지했다. 헤드리스 도구 산출물은 `Saved`에 보관했다. [회귀 진입점](../../Scripts/Unreal/validate_day_week.py) |

## 2. 매장과 카메라

**내부 연출 — PASS.** 첫 이동에서 중앙 시야를 가리던 대형 검은 스피커의 본체·콘·드라이버를 함께 68%로 줄이고 카운터 안쪽으로 옮겼다. 카운터 위 바닥 접촉과 가장자리 여유를 확인했다. 앞면에 보이던 여섯 임시 LP 디스크를 숨기고, 기존 슬리브에 카탈로그의 실제 커버를 입혔다. 슬리브와 스피커의 기존 충돌 모드는 유지했다. 숨긴 디스크의 충돌을 껐다. 진열대는 첫 탐색부터 보이고 가까운 곳의 커버는 실제 UI에 나오는 음반과 대응된다. [이전 첫 이동](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-tutorial-explore-moved.png) · [Phase 4 첫 이동](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-tutorial-explore-moved.png)

**대화·감상 — PASS / 카메라 전환 체감 PARTIAL.** 기존 대화·감상 카메라를 손님 쪽으로 옮기고 시야각을 63°로 좁혔다. 하단의 덮개와 플레이어 쪽 전경이 빠지고 오른쪽 손님 얼굴과 양손, 왼쪽 커버가 함께 들어온다. 회전하는 LP는 새 감상 프레임에서 보이지 않는다. 언더런이나 입력 체감을 정지 화면으로 평가하지 않았다. 별도 Result 카메라, 턴테이블·RPM 구도, 승인된 타이틀·프롤로그·엔딩 카메라의 위치와 회전은 저장 전후 원장에서 대조했다. [이전 감상](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A1-customer-listening.png) · [C01](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-A1-customer-listening.png) · [C03](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-B1-customer-listening.png) · [C02](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-C1-customer-listening.png)

**고객 구별 — PARTIAL.** C01의 어두운 수트, C02의 짧은 머리와 차분한 시선, C03의 적갈색 머리와 더 큰 손동작이 감상과 반응에서 구별된다. D와 H의 넥타이 구분은 앞선 Phase에서 적용했다. C01을 공유하는 다른 손님은 얼굴이 여전히 비슷하다. 전신이 잘리는 새 감상 구도에서는 발 접촉과 걷는 동안의 미끄러짐을 판정할 수 없다. [C02 반응](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-C1-reaction.png) · [C03 반응](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-B1-reaction.png)

**탐색 근접 구도 — PARTIAL.** 기존 기술 픽스처의 첫 선반 좌표는 진열장 뒤편으로 벽 바깥에 있었다. 픽스처를 매장 통로와 선반을 향하는 카메라로 고치자 1080p에서 진열장과 E 안내를 함께 확인할 수 있었다. 1080p 표본의 배치 높이로 인한 발 들림은 1440p에서 캡슐 기준 높이로 보정했다. 선반을 연 화면 오른쪽에는 점주 일부가 보이고 버튼 영역은 확보되어 있다. 여러 각도로 자연스럽게 걸어 들어가는 카메라 체감은 직접 입력 확인이 필요하다. [이전 테스트 위치](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-explore-near-shelf.png) · [보정한 1440p 통로 표본](../../Saved/MVPCompletion/20261202T123436Z-phase4-week-1440-explore-near-shelf.png)

## 3. 조명과 외부

Morning의 하늘광은 옅은 크림빛을, Rain은 차가운 하늘광과 청회색 안개를, Sunset은 앰버 방향광과 따뜻한 주변광을 받는다. 운영 시간의 매장 직사각형 조명 밝기와 스트리밍 소유권을 유지했다. Closing의 기존 작업등과 어두운 외부는 승인된 엔딩 구도 그대로다. 비 입자나 빗소리는 추가하지 않았다. Rain의 변화는 색과 안개에서 보인다. [기존 빛과 배우 인벤토리](../../Saved/MVPCompletion/20261202T115256Z-phase4-before-art.json) · [조명 레시피](../../Scripts/Unreal/install_phase4_lighting.py)

**프리셋 전환 및 외관 — PASS / 날씨 표현 PARTIAL.** 같은 위치에서 네 프리셋의 실내·외 원본 16장을 대조했다. Morning의 창밖이 부드러워지고 Sunset의 벽돌과 보도에 따뜻한 기가 도드라진다. Rain은 흐린 날로 읽히지만 낙수나 젖은 바닥 연출은 확인되지 않는다. Closing에서는 `CLOSED` 팻말과 어둡게 남겨 둔 카운터가 보인다. 외부 서브레벨의 배우 및 유리·문 충돌 설정을 보존했다. 전면 창, 유리, 보도와 천장 연결의 정지 표본에서 깨진 메시나 갈라진 틈을 발견하지 않았다. 움직이는 카메라에서의 미세 깜빡임 검증 범위는 제한적이다. [실내·외 전후 비교](../../Saved/Phase4/20261202T123014Z-phase4-after-lighting-720-compare.jpg) · [최종 원본 여덟 장 목록](../../Saved/MVPCompletion/20261202T123014Z-phase4-after-lighting-720.json)

## 4. UI, 반복 플레이와 서사

Final UI는 Phase 2의 크림·브라운 패널과 한글 타이포그래피를 이어 쓴다. 실제 음반과 아티스트, 전체 감상과 빠른 종료의 두 선택, 고객 반응과 보조 추천점수의 위계가 유지된다. 고객을 오른쪽에 둔 새 감상 구도에서는 좌하단 패널이 손동작을 가리지 않는다. RPM 단계에는 물리 노브와 바로 아래 짧은 안내가 함께 나온다. 720p에서는 안내 글자가 작고 노브 눈금의 구분이 약하다. [720p RPM](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-TUTORIAL0-physical-2-RPMKnob.png) · [추천점수 표기](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-A1-result.png)

PR #24 원본의 사용·미사용 범위는 Phase 3 원장을 따른다. 이번 작업의 대사 변경은 크레딧 본문에 한정했다. 결과 대사, 추천식, 16회 방문, 재방문과 마지막 J1 및 승인된 엔딩 원문은 이번 아트 수정의 대상에서 제외했다. 17회 물리 조작에 따른 장시간 피로와 음악을 추천하는 재미는 독립 직접 평가가 필요하다. [Phase 3 실제 대사 원장](Phase3CoreFunNarrativeOverhaulReport.md)

## 5. 권리와 크레딧

| 리소스 | 확인한 근거와 적용 조건 |
| --- | --- |
| ShopOwner·Customer01~03 모델, 팀 제작 동작과 조작음 | 사용자가 팀 제작 및 이 게임의 배포 사용 가능 여부를 확인했다. 개인 제작자 이름과 원본 FBX·WAV의 별도 외부 재사용 조건은 제공되지 않았다. |
| Cigar Room Environment | Hane Studios의 CC BY 4.0. 현행 Fab 라이선스와 팀의 당시 통합 기록을 대조했다. 저자·출처·라이선스 링크와 선반 배치 사용을 패키지 고지에 넣었다. [Fab 원본](https://www.fab.com/listings/4da78da6-44b3-4adf-8883-219fe17b44d4) |
| Vintage Stereo Hi-Fi Stack w/ Speakers | Glowbox3D의 CC BY 4.0. 네 임포트의 상품 ID와 GLB 해시가 일치한다. 본체·음반·톤암 분리와 원본 재질 사용을 패키지에 밝혔다. 최초 취득 내역은 저장본에 없으므로 현행 공개 판본의 확인 근거를 보관한다. [Fab 원본](https://www.fab.com/listings/1afd7fc3-779b-472c-972e-aee662096a80) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| 고객 이동 동작과 반응 | Epic Third Person 템플릿 동작 36개를 FBX 이름·해시로 확인했다. 공용 감상·반응 15종의 Adobe Mixamo 계보는 팀 이력에 있다. 배포 평가 범위는 게임에 포함된 동작이다. [UE EULA](https://www.unrealengine.com/eula/unreal) · [Adobe Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) |
| 음악·앨범아트 6종 | 로컬 합성·편곡 WAV와 코드 기반 일러스트 PNG 12개가 실제 임포트 해시와 일치했다. 트랙의 가상 아티스트는 세계관 내 정보다. [오디오 제작 기록](../../ArtSource/Audio/Music/expansion-audio-provenance.json) · [커버 제작 기록](../../ArtSource/Records/Covers/provenance.json) |
| NanumGothic | 게임 데이터에 포함된 NanumGothic v3.020, Sandoll Communications Inc. 디자인. 내장 메타데이터의 2011 및 엔진 고지의 2010 NHN 저작권 표기와 OFL 1.1 전문을 동봉한다. [공식 OFL](https://openfontlicense.org/open-font-license-official-text/) · [패키지 고지](../../Content/RecordShop/Licenses/ThirdParty_Credits.txt) |

자산 단위로 수업·외부 테스트·원본 파일의 배포 범위와 판본 근거를 기록했다. 팀 확인은 질문에 명시된 제작 에셋의 게임 사용에 적용한다. 검증된 템플릿 이동 애니메이션 및 Mixamo의 게임 내 응용과 외부 원본 파일의 배포 조건을 권리 원장에 함께 명시했다. [권리 감사](../../Saved/Phase4/rights-audit.md) · [임포트 해시와 근거 데이터](../../Saved/Phase4/rights-evidence.json)

초기 Credits 입력은 FText의 줄바꿈 직렬화 대조에서 실패했다. 같은 두 본문을 `NSLOCTEXT`로 직렬화하고 Unreal 핀에서 읽은 문자열을 원문과 대조한 뒤 Blueprint 컴파일과 저장을 통과했다. 사용자의 팀 제작 확인을 반영한 마지막 저장은 외부 에셋 페이지 한 장만 갱신했다. [최종 저장 결과](../../Saved/MVPCompletion/20261202T121156Z-phase4-final-credits.json)

## 6. 오디오와 성능

**오디오 생명주기 — PASS.** 여섯 음원과 미리 듣기 11구간을 검증했다. 미리 듣기와 턴테이블 감상, Result에서 기존 매장 음악을 정리하고 같은 LP로 매장 BGM을 재시작하는 경로, 다음 방문과 Day 전환, 마지막 LP의 엔딩·크레딧 재생, 타이틀 복귀의 정리가 각각 실제 컴포넌트 단위 검증을 통과했다. BGM 설정은 음량 0.18, 시작 페이드 0.5초, 정리 페이드 0.6초다. 720p의 RS006 미리 듣기 UE 출력은 스테레오 7.47초, 피크 0.170과 RMS 0.023이었다. 이는 신호 존재와 길이의 근거다. [720p 주행](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720.json) · [미리 듣기 원장](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-preview-audio.json) · [UE 출력 WAV](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-preview-output.wav)

**언더런 — PARTIAL.** 720p 추적 주행에 경고 23줄이 남았다. 감상 13, Result 1, Dialogue 1, 선반 5, Explore 3이며 미리 듣기 활성 구간은 0이다. 복구 로그는 장치 2의 누적 355를 기록했다. 감상과 무관한 전환에도 경고가 있어 재생 컴포넌트의 중복만으로 설명할 수 없다. 세션의 Cook 및 다른 Editor 동시 실행은 없었고, 초반 일부에는 Shipping C++ 링크가 끝나는 과정이 겹쳤다. 720p에서는 상세 Trace와 경고 간격 제한 해제가 적용돼 앞선 단독 Phase 3 3줄과 별도 조건이다. [시점·방문·GameFlow 상태와 인접 로그](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-runtime-summary.json)

720p Insights와 로그의 두 오디오 장치 시계 기준 차이는 2.04 ms였다. 경고 23개 시점 모두 ±12 ms 분석 창에서 긴 `Render Audio`와 `FAsyncDecodeWorker` 구간에 겹쳤다. 가장 큰 F1 감상 구간은 UTC 12:04:33.629의 경고와 겹친 약 3.13초 디코드 스코프였다. 이 시간에는 스레드 대기나 작업 스케줄링이 포함될 수 있다. WASAPI 콜백 71,413개의 p95는 0.019 ms, 최대 0.226 ms였다. J1의 UTC 12:11:00.039 경고는 Closing 레벨 컴포넌트 추가와 PSO 대기 직후였고, 약 207 ms 게임 프레임 및 약 100 ms 오디오 스코프와 겹쳤다. 디코드 대기, 셰이더 작업, 스레드 점유와 개별 리소스 읽기의 인과는 분리되지 않았다. 고객 모델별 로딩 비용은 별도 산정하지 못했다. [시간 대조와 스레드 원장](../../Saved/Phase4/insights-720/phase4-audio-timing.json) · [720p 엔진 로그](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720.log)

**성능 — PARTIAL.** D3D12 PIE의 실제 캡처·게임 진행과 동시에 UE CSV로 프레임을 샘플링했다. 수치는 이 PC와 측정 경로에 한정된다. 720p에서 프레임 15,575개, 평균 21.78 FPS, 프레임 시간 중앙값 42.12 ms, p95 61.37 ms였다. 첫 CSV 표본은 10.51초이며 이후에도 716 ms 등의 정체가 있었다. GPU 시간 p95는 20.33 ms, 최대 로컬 GPU 사용량은 4,239 MiB였다. CSV 캡처, 맵 전환, 초기 셰이더와 PSO 작업이 섞인 집계다. [720p 계측](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-runtime-summary.json)

1080p는 상세 Trace 없이 단독 D3D12 PIE와 같은 CSV 카테고리로 측정했다. 15,905표본, 평균 21.66 FPS, 프레임 시간 p95 60.26 ms, GPU 시간 p95 21.35 ms, 로컬 GPU 사용량 피크 4,486 MiB다. 100 ms를 넘긴 게임 프레임은 두 해상도에서 각각 220개였다. 1080p 언더런은 감상 7, Result 2, Explore 1이며 11개 미리 듣기 구간에는 없었다. 장치 2의 복구 로그는 누적 103이다. 720p와의 차이에는 Trace와 초기 프로세스 조건이 함께 들어간다. [1080p 계측](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-runtime-summary.json) · [미리 듣기 원장](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-preview-audio.json)

1440p의 추가 주행은 16,084표본, 평균 20.70 FPS, 프레임 시간 p95 59.31 ms, GPU 시간 p95 22.64 ms, 로컬 GPU 사용량 피크 4,845 MiB였다. 100 ms를 넘은 표본은 211개다. 언더런 두 줄은 Explore에서 기록됐고, 장치 2의 복구 로그는 누적 8이다. 1440p는 11개 미리 듣기 집중 시험을 반복하는 대신 접근·취소·크레딧 건너뛰기 검사를 포함했다. [1440p 계측](../../Saved/MVPCompletion/20261202T123436Z-phase4-week-1440-runtime-summary.json)

유효한 프레임별 DXGI 예산·사용량 쌍에서 세 해상도 모두 예산을 초과한 표본은 0건이었다. 최소 여유는 720p 3,011 MiB, 1080p 2,764 MiB, 1440p 2,405 MiB였다. 텍스처 스트리밍 및 GPU 사용량 CSV를 남겼다. 조명은 한 프리셋씩만 로드됐으며 게임 전체의 개별 텍스처·음원 중복 로딩 비용과 저사양 PC의 FPS는 판정할 수 없다.

**환경음 — PARTIAL.** 실제 매장 오디오 자산은 음악 여섯 장과 기존 턴테이블 조작음이다. Ambient·Door 폴더에는 사용할 사운드 에셋이 없었다. 새 환경음, 믹스, 버퍼 크기, 샘플레이트, 압축 품질 설정은 추가하거나 변경하지 않았다. 사람 청취를 할 수 없어 환경음과 음악의 실제 균형은 **BLOCKED**다. [실제 SoundWave 설정](../../Saved/MVPCompletion/20261202T121230Z-phase4-static-audio_assets.json)

## 7. Windows Shipping

**Cook·Stage·Archive — PASS.** UE 5.8.2의 프로젝트 Win64 Shipping 타깃을 빌드하고, 최종 Production 콘텐츠와 크레딧을 별도 스테이징 디렉터리에서 패키징했다. UAT 종료 코드 0, Cook 49.61초, Stage 7.93초, Archive 1.60초였다. Cook은 오류 0건과 경고 100건으로 종료했다. 에셋에 빈 엔진 버전 필드가 기록된 Linker 경고가 포함된다. 처음에는 제한된 AppData에 UBT 추적을 저장할 수 없었다. 워크스페이스에서 공식 UBT가 내보낸 동일한 Shipping 빌드 액션을 실행하고 생성된 Receipt와 exe SHA-256을 대조했다. [빌드 원장](../../Saved/Phase4/Win64Shipping/compile-result.json) · [UAT 원본](../../Saved/Phase4/Win64Shipping/uat-stdout.txt) · [패키징 원장](../../Saved/Phase4/Win64Shipping/package-result.json)

메인 맵·외부·네 조명 레벨·GameFlow·슬리브 머티리얼 여섯 개를 포함한 13개 대상의 저장 해시가 Cook 레지스트리와 일치했다. 필요한 22개 런타임 의존성과 두 폰트 고지·외부 에셋 고지를 포함했고 테스트 맵은 배포 명세에 없었다. 게임 컨테이너 SHA-256은 `ca2d0663601804a08c86ce879b22294ade4c6c7dc34930ece225942dcbf15c60`다. 배포 후보는 `Saved/Phase4/Win64Shipping/Archive` 폴더 전체이고 `RecordShop.exe`가 런처다. [패키지 파일 목록과 해시](../../Saved/Phase4/Win64Shipping/package-result.json) · [런처](../../Saved/Phase4/Win64Shipping/Archive/RecordShop.exe)

**Shipping D3D12 부팅 — PASS / 부팅 화면·Shipping 프레임 시간 BLOCKED.** 각 해상도를 지정하고 실제 Shipping 자식 실행 파일을 오프스크린으로 실행했다. 720p와 1080p에서 모두 38초간 생존하고 아카이브의 D3D12Core 및 NVIDIA 드라이버를 로드했다. 두 실행의 종료 전 네 WDDM 표본 중 세 개에서 해당 PID의 3D 엔진 사용량이 양수였다. 전용 메모리 피크는 각각 2,666 및 2,852 MiB였다. 크래시 보고서가 없었고 계측기가 종료했다. Shipping의 일반 로그와 CSV가 비활성이고 ETW 승인도 차단되어 정확한 Shipping 화면과 프레임 시간을 확인하지 못했다. [720p 부팅](../../Saved/Phase4/Win64Shipping/D3D12-1280x720-20261202T121520Z/result.json) · [1080p 부팅](../../Saved/Phase4/Win64Shipping/D3D12-1920x1080-20261202T121605Z/result.json)

**새 PC 설치 — PARTIAL.** 바로 실행한 PC에는 Microsoft Visual C++ v14 런타임이 있었다. Shipping exe는 MSVCP140·VCRUNTIME140에 의존하며 이 아카이브는 별도 재배포 패키지 설치 파일을 포함하지 않는다. 깨끗한 Windows에서의 설치와 첫 실행은 확인 범위에 없었다. [Microsoft 공식 x64 런타임](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)

## 8. 자동 회귀와 검증 범위

| 확인 범위 | 판정과 증거 |
| --- | --- |
| Production 저장·의존성 | **PASS.** Blueprint 37개, 의존성 476개, 컴파일 실패·미해결 참조·Redirector 각 0건. 메인 맵 재열기와 진열 재질 여섯 개, 외부 및 Closing 배우 목록, 영업일 광원 위치·강도·개수 보존을 확인했다. [최종 정적 검증](../../Saved/MVPCompletion/20261202T121230Z-phase4-static.json) |
| 추천·대화 | **PASS.** 정규 16×6 추천을 대조하고 실제 GameFlow 확정 경로 96개, 열람과 확정 24개, 순서 교환 18개, 잘못된 후보 세트 네 개를 확인했다. 전체 주행에서도 방문별 활성 추천 데이터의 6장 점수와 실제 확정된 LP·결과를 검증했다. 승인 A1과 PR #24 원본 행은 변경하지 않았다. [정적 추천 원장](../../Saved/MVPCompletion/20261202T121230Z-phase4-static-release-matrix.json) · [실제 확정 96경로](../../Saved/MVPCompletion/20261202T123341Z-phase4-96-confirmation-paths.json) |
| 720p 전체 자동 주행 | **PASS.** 17회, 정규 이력 16건, 재방문 기억 6건, Day1~7, Closing, FinalStoryEvent 1회. C01·C02·C03의 입장, 대화·감상·등급별 반응 몽타주와 퇴장을 검증했다. 다섯 실물 부품 단계는 85개였다. B2 완곡 30.76초, C2 빠른 종료 2.35초. 엔딩과 크레딧을 통과한 뒤 타이틀에서 다시 새 게임과 튜토리얼을 시작했다. 첫 주행의 외부 에셋 크레딧은 사용자 확인을 반영한 마지막 본문 변경 전이다. [주행 원장](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720.json) · [프로세스 판정](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-process.json) |
| 1080p 최종 전체 자동 주행 | **PASS.** 같은 17회, History 16, 이전 실제 LP 기억 6건, 85개 실물 부품, RS001~006 실선택, Day1·3·6 회고와 Ending 4장·Credits 5장, Title·New Game을 최종 저장본에서 확인했다. 실제 미리 듣기 UE WAV와 최종 크레딧의 한글을 남겼다. [최종 주행 원장](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080.json) · [프로세스 판정](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-process.json) |
| 1440p 최종 전체 자동 주행 | **PASS.** 17회, History 16, 기억 6건, LP 여섯 종과 세 감상 경로를 확인했다. 크레딧을 건너뛰어 타이틀로 이동했고 새 게임과 재튜토리얼까지 통과했다. 정면·사선·오른쪽 접근과 ESC 재진입은 성공했고 설치한 장애물 뒤는 차단됐다. 왼쪽 먼 지점은 기존 고객 좌석에 걸렸고 Phase 1C 같은 픽스처에서도 동일했다. [1440p 전체 주행과 접근 원장](../../Saved/MVPCompletion/20261202T123436Z-phase4-week-1440.json) · [이전 왼쪽 접근 기록](../../Saved/MVPCompletion/20261202T082327Z-phase1c-final-week-1080-v6.json) |
| 수동 플레이·청취 | **BLOCKED.** 이전 자동 승인 검토가 게임 창 제어의 Computer Use 초기화를 거절했다. Unreal 창 접근을 이미 거절한 작업과 같은 제어를 준비한다는 사유였다. 이번 Phase에서 허용된 UE 기술 픽스처와 렌더를 사용했다. 직접 마우스·키 입력 0회이고 실청도 수행하지 않았다. [이전 승인 판정과 범위](Phase2IndependentGameExperienceReview.md) |

720p와 1080p 회귀에서 게임플레이 오류는 0건이었다. 두 로그에는 프로젝트 주행에 들어가기 전 엔진 시작 스모크 오류 서명 15줄이 각각 남는다. PIE에서 타이틀과 엔딩, 규칙과 정리 경로를 확인한 범위와 Shipping 패키지의 부팅 확인 범위는 구분한다.

## 9. 주요 화면 비교

| 화면 | 이전과 이후 |
| --- | --- |
| 첫 이동 | [720p 이전](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-tutorial-explore-moved.png) · [720p 이후](../../Saved/MVPCompletion/20261202T115856Z-phase4-week-720-tutorial-explore-moved.png) · [1080p 이후](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-tutorial-explore-moved.png) |
| 1080p 선반과 점수 | [Phase 3 화면](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-A1-result.png) · [최종 추천 점수](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-A1-result.png) · [음반 여섯 장](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-A1-candidates.png) · [미리 듣기](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-TUTORIAL0-shelf-preview.png) |
| 감상과 반응 | [720p 비교표](../../Saved/Phase4/20261202T115856Z-phase4-week-720-compare.jpg) · [1080p 비교표](../../Saved/Phase4/20261202T121700Z-phase4-week-1080-compare.jpg) · [1080p 완곡 선택](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-listen-through.png) |
| 타이틀·프롤로그·일일 전환 | [최종 타이틀](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-title-cold.png) · [부모님 메모](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-prologue-2.png) · [Day 1](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-day-1-closing.png) · [Day 3](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-day-3-closing.png) · [Day 6](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-day-6-closing.png) |
| 엔딩·크레딧 | [마지막 LP](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-ending-0.png) · [닫힌 매장](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-ending-3.png) · [최종 외부 에셋 크레딧](../../Saved/MVPCompletion/20261202T121700Z-phase4-week-1080-ending-7.png) |

720p 비교표의 파란 문구는 상세 Trace의 Named Events 오버레이다. 1080p 최종 주행은 해당 옵션 없이 렌더했다. 진열장 근접의 전후 표본은 픽스처 위치도 다르므로 같은 카메라에서의 Production 변화로 해석하지 않는다.

720p는 Named Events 없이 [Cold Title](../../Saved/MVPCompletion/20261202T123123Z-phase4-opening-video-720-cold-title.png), [부모님 메모](../../Saved/MVPCompletion/20261202T123123Z-phase4-opening-video-720-prologue-2.png), [첫 조작권 인계](../../Saved/MVPCompletion/20261202T123123Z-phase4-opening-video-720-tutorial-explore.png), [최종 크레딧](../../Saved/MVPCompletion/20261202T123230Z-phase4-final-credits-720-ending-7.png)을 추가로 렌더했다. 최종 720p 크레딧의 실물 UI 검증은 Day 7 종료 조건을 만든 별도 기술 픽스처로 수행했다. [720p 크레딧 검증](../../Saved/MVPCompletion/20261202T123230Z-phase4-final-credits-720.json)

**연속 화면 표본 — PARTIAL.** 첫 조작권 인계에서 이동 안내가 사라지고 첫 손님이 들어오는 약 3.7초를 UE 렌더 프레임 18장으로 기록했다. 720p MP4는 관측 간격으로 재생하며 한 캡처 누락과 무음 범위가 있다. 전주 녹화와 장면별 60 FPS 원본은 없다. [첫 이동 영상](../../Saved/MVPCompletion/20261202T123123Z-phase4-opening-video-720-frames.mp4) · [캡처 시간 원장](../../Saved/MVPCompletion/20261202T123123Z-phase4-opening-video-720-frames/timestamps.json)

## 10. 배포와 독립 평가

- **독립 평가 진입 가능.** Production은 연속 주행과 최신 Shipping 부팅을 통과했다. 새 감상 구도는 얼굴과 손짓이 읽히지만 LP 회전이 프레임 밖에 있다. C01의 반복 외형, 720p RPM 안내의 작은 글자, Rain 표현의 약한 첫인상, 실제 반복 조작 피로와 음악 추천 재미가 남는다.
- **외부 20인 테스트 후보 — PARTIAL.** 팀 제작 확인과 외부 출처 감사는 완성된 게임을 제한적으로 테스트하는 범위를 다룬다. 미확인 스테레오 취득 영수증과 동일 상품의 현행 CC BY 4.0 증빙을 함께 기록했다. Adobe 동작을 비롯한 원본 에셋 묶음의 외부 전달은 **BLOCKED**다. [제한 배포 범위](../../Saved/Phase4/rights-audit.md)
- **배포 전 플레이 품질 — PARTIAL / 수동 검증 BLOCKED.** 자동 승인 제약으로 Shipping의 정상 입력, 실제 청취와 장시간 체감 성능이 남았다. 깨끗한 Windows에서 Visual C++ 런타임과 첫 실행도 확인해야 한다. UE 계측에는 언더런과 프레임 정체가 관측됐다. 품질 목표 10/10은 점수로 확정하지 않았다.
