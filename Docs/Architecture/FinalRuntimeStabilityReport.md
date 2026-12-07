# RecordShop 최종 런타임 안정성 검증

## 기준 상태

작업 브랜치는 `feature/prologue-ending-polish`, HEAD는 `8b200ee3b526102f3c8e639e8dde188b5c18ceed`다. 작업 시작 조회에서 PR #22는 CLOSED/merged, 원격 develop은 `92637ead752393bfb773fd6a2ad421f0086c3857`였다. 사용자가 지정한 작업 브랜치에서 진행했다. 시작 당시 staged 파일은 0개였다. 기존 작업 트리의 파일은 검증 전에 SHA-256을 기록했다. [PR #22](https://github.com/jllgame00/GameEngine-TermProject/pull/22) · [기준 해시](../../Saved/RuntimeStability/baseline.json)

이번 범위는 턴테이블 접근, 오디오 출력 버퍼 언더런, GPU 메모리 및 프레임 안정성이다. 이전 씬, 입력 잠금, 스토리, 조명과 오디오 인계의 보호 조건은 최종 회귀에서 확인한다. [Bug Sweep 보고서](FinalProductionBugSweepReport.md) · [연출 보정 보고서](PrologueEndingFinalUXRefinementReport.md)

## 패키지 부팅에서 비교한 조건

기존 Bug Sweep Win64 Development 패키지를 RTX 3070 8,192 MiB, 드라이버 610.88에서 D3D12로 실행했다. 매번 별도 사용자 디렉터리로 새 프로세스를 띄웠다. OS 및 GPU 드라이버 캐시 상태는 동일하게 초기화하지 않았다. 동시에 다른 UE 렌더 주행을 시작하지 않았고 PC의 일반 백그라운드 사용량은 남았다. Unreal CSV의 DXGI 예산·사용량과 WDDM의 프로세스별 전용·공유 사용량을 각각 취했다.

| 화면 | 반복 부팅 언더런 경고 | DXGI 표본과 최소 예산 여유 | WDDM 프로세스 전용 최대 | PSO 대기 로그 최대 |
| --- | ---: | --- | ---: | ---: |
| 1280×720 | 0 | 236프레임, 4,555.152 MiB | 2,689.074 MiB | 1,600 ms |
| 1920×1080 | 0 | 237프레임, 4,351.629 MiB | 2,903.215 MiB | 3,200 ms |

두 반복 실행 모두 메인 맵과 Morning에 도달했고, 계측 프레임에서 DXGI 예산 초과는 0이었다. 두 해상도의 첫 실행도 부팅 로그에서 언더런 0건이었다. 첫 1080p 실행은 CSV 파일이 닫히기 전에 종료해 수치 판정에서 제외했다. [720p 원본 요약](../../Saved/RuntimeStability/stock-720-repeat/profile-summary.json) · [1080p 원본 요약](../../Saved/RuntimeStability/stock-1080-repeat/profile-summary.json) · [720p 실행 기록](../../Saved/RuntimeStability/stock-720-repeat/report.json) · [1080p 실행 기록](../../Saved/RuntimeStability/stock-1080-repeat/report.json)

이전 패키지에서는 오디오 믹서가 시작된 약 9ms 뒤에 언더런 경고, 메인 맵은 그보다 약 1.5초 뒤에 기록됐다. 작동 중 LP나 Store BGM을 중복 재생했다는 근거는 없다. 이번 부팅의 오디오 소스는 0이고 PSO 대기는 언더런이 없는 실행에도 있었다. 부팅 중 엔진 경합을 특정 소스 디코딩이나 PSO 대기 하나에 귀속할 수 없다.

UE 5.8 WASAPI 출력은 믹서 출력 큐에서 요청한 바이트보다 적게 꺼낸 경우에 해당 경고를 기록한다. 프로젝트는 출력 48 kHz, 요청 1,024프레임과 1개 버퍼이며 엔진의 공용 믹서는 출력 링을 최소 2개로 할당한다. 경고는 기본적으로 장치별 최소 간격이 있어 경고 개수와 실제 빈 버퍼 개수는 다르다. 비교 실행에서는 진단 명령으로 활성화 이후 경고 간격을 0으로 두었다. 콜백과 소스 믹싱 시간은 별도로 본다.



## 턴테이블 접근

**PASS · 장애물 격리 및 정상 접근 유지.** 연습 손님에게 추천할 LP를 실제로 고른 뒤 `IA_Interact`를 주입했다. 실제 Interaction trace로 턴테이블에 도달한 정면, 사선, 기존 좌측 접근을 비교했다. 임시 차단물은 Pawn을 막고 Interactable을 통과하게 두었다. 따라서 E가 턴테이블을 찾더라도 캐릭터가 작업 위치에 닿을 수 없는 상태를 검증할 수 있었다. LP 미선택 시 기존 안내만 표시되는지도 같은 주행에서 확인했다.

| 접근 | Before | After |
| --- | --- | --- |
| 정면과 사선 | 기준 작업점 Y=320 cm에서 준비 | Y=320 cm 작업점과 덮개 활성화 유지 |
| 기존 좌측 | 작업점 X=−85.97 cm, Y=321.97 cm에서 준비 | 위 작업점과 덮개 활성화 유지 |
| 장애물 뒤 | 정지 지점 Y=215 cm를 작업점으로 채택하고 준비 상태가 됨 | 기준 작업점 Y=320 cm 유지. 관찰 구간 내 준비 프레임 0회, 덮개 비활성, 기존 취소 안내 표시 |
| 장애물 제거 후 같은 LP | 비교 시험에서 준비 가능 | Esc로 양쪽 입력 잠금·카메라 복구. 같은 LP로 다시 열고 덮개 조작을 실행해 Step 1에 도달 |

기존 Capsule Trace는 캐릭터의 `Custom` 프로필 이름을 사용했다. 이 이름은 프로젝트의 명명된 추적 프로필에 없어 경고가 반복됐다. 또한 충돌 지점을 작업점으로 받아들이는 분기가 접근선이 막혀 있는지 검사하지 않았다. 교체한 프로필은 유효한 `Pawn`이다. 충돌로 보정한 후보는 그 X와 높이에서 기존 작업 깊이 방향으로 Pawn 응답의 가시선 검사를 통과할 때만 채택한다. 정상 좌측 접근은 작은 깊이 차이에도 가시선이 열려 있고, 임시 벽은 약 35cm 앞에서 후보의 가시선을 막았다. 모든 경로에 동일한 최대 보정 거리를 적용하면 기존 측면 접근 약 166cm까지 거부하므로 해당 제한은 사용하지 않았다. Production의 고정 턴테이블 배치에서 X는 측면, Y는 접근 깊이다.

Production 변경은 `Content/RecordShop/Interaction/Actors/BP_Turntable.uasset`의 `BeginOwnerAlignment`에 집중했다. 기존 선택 유효성, 입력 소유권, 취소 및 덮개 조작 경로를 사용한다. 검증용 벽과 접근 초기 위치는 PIE에서만 배치했다. [Before 계측](../../Saved/MVPCompletion/20261130T062629Z-runtime-approach-geometric-before.json) · [After Rendered PIE](../../Saved/MVPCompletion/20261130T062915Z-runtime-approach-rendered.json) · [장애물 After](../../Saved/MVPCompletion/20261130T062915Z-runtime-approach-rendered-blocked.png) · [정상 측면 After](../../Saved/MVPCompletion/20261130T062915Z-runtime-approach-rendered-historical_side.png) · [장애물 제거 후 재시도](../../Saved/MVPCompletion/20261130T062915Z-runtime-approach-rendered-retry.png)

## 패키지의 오디오·렌더 스레드 계측

- 720p와 1080p 반복 부팅의 WASAPI 콜백은 각각 3,778회와 4,483회다. 콜백 자체의 p95는 각각 0.026ms와 0.029ms, 최대 0.220ms와 0.237ms였다. CSV 프레임에 귀속된 Render Audio 합계 p95는 0.118ms와 0.138ms였다. 이 수치는 스케줄러에서 믹서가 대기한 시간이나 실제 청취 결과와 별개다. [720p 콜백](../../Saved/RuntimeStability/stock-720-repeat/insights/audio.csv) · [1080p 콜백](../../Saved/RuntimeStability/stock-1080-repeat/insights/audio.csv)
- GPU 추적에서 720p→1080p의 이벤트 중앙값은 ShadowDepths 13.507→15.506ms, Lumen Screen Probe Gather 1.563→1.751ms, Lumen Reflections 0.265→0.293ms다. 중첩 이벤트이며 합산 프레임 시간으로 해석할 수 없다. 특히 시작 구간은 PSO 대기와 섞인다. 품질 동등성을 뒷받침하는 설정 변경 근거가 없어 기존 조명과 셰이더 설정을 유지했다. [720p GPU 추적](../../Saved/RuntimeStability/stock-720-repeat/insights/render-cost.csv) · [1080p GPU 추적](../../Saved/RuntimeStability/stock-1080-repeat/insights/render-cost.csv)



## 실제 LP 재생을 포함한 720p·1080p PIE 비교

각 해상도에서 Title → New Game → 튜토리얼 LP 선택 → 덮개·장착·속도·바늘·재생 → 실제 감상 → Result까지 진행했다. 두 해상도는 게임 뷰포트 크기를 조회하고 PNG 원본으로 확인했다. 계측 뒤 기존 조명 전환 함수로 Morning → Rain → Sunset → Closing → Morning을 호출했다. 각 전환에서 해당 프리셋만 로드·표시됐으며 Exterior는 계속 표시됐다. [720p 플레이·조명 기록](../../Saved/MVPCompletion/20261130T063152Z-runtime-pie-720.json) · [1080p 플레이·조명 기록](../../Saved/MVPCompletion/20261130T063329Z-runtime-pie-1080.json) · [720p Result](../../Saved/MVPCompletion/20261130T063152Z-runtime-pie-720-result.png) · [1080p Result](../../Saved/MVPCompletion/20261130T063329Z-runtime-pie-1080-result.png)

| 지표 | 1280×720 PIE | 1920×1080 PIE |
| --- | ---: | ---: |
| 언더런 경고 및 디버그 회복 로그 | 0 / 0 | 0 / 0 |
| PIE 장치의 CSV Render Audio 합계 p95 / 최대 | 0.345 / 1.093 ms | 0.425 / 1.591 ms |
| 프레임 시간 중앙값 / p95 / 최대 | 21.168 / 28.345 / 496.182 ms | 23.434 / 28.867 / 612.258 ms |
| WDDM 프로세스 전용 최대 | 4,077.105 MiB | 4,203.414 MiB |
| DXGI 최소 여유 및 예산 초과 | 612.848 MiB, 0 / 1,942 | 502.922 MiB, 0 / 1,807 |
| 유휴 Render Target Pool 사용량 | 2,185.992 MiB | 2,273.055 MiB |
| 유휴 목록의 프로젝트 텍스처 거주량 | 90.586 MiB | 90.586 MiB |

프레임 수치는 시작·월드 전환·스크린샷 및 PIE 계측이 포함된 분포다. Render Audio 행은 각 CSV 게임 프레임에 귀속된 시간 합계다. 장치 콜백 마감이나 오디오 스레드의 실행 대기를 직접 뜻하지 않는다. 두 해상도에서 Listen과 Result의 월드별 AudioComponent를 확인했고, 각 시점에 RS001이 정확히 1개 재생 중이었다. 전역 CSV 소스 카운터는 에디터 장치와 PIE 장치가 공유할 수 있어 중복 판정은 월드별 측정으로 했다. [720p CSV 요약](../../Saved/RuntimeStability/20261130T063152Z-runtime-pie-720/profile-summary.json) · [1080p CSV 요약](../../Saved/RuntimeStability/20261130T063329Z-runtime-pie-1080/profile-summary.json)

**GPU 예산 재시험 PASS · 이전 경고의 발생 조건 BLOCKED.** 기존 경고는 D3D12 렌더러가 DXGI에서 보고한 강등된 로컬 메모리 수치다. 단순 Texture Streaming Pool 초과 메시지와 다르다. 당시에는 여러 UE 실행이 겹쳤고, 같은 조건의 프레임별 예산 원본이 없어 어떤 할당이 경고를 촉발했는지는 확정할 수 없다. 이번 두 해상도의 유휴 목록에는 고유 텍스처 경로 210개가 있었다. 가장 큰 프로젝트 항목은 4096×4096 점주 Normal 텍스처 21.375 MiB였다. 측정된 Render Target Pool은 거주 텍스처보다 훨씬 컸고, 기존 해상도와 시각 품질을 유지할 수 있는 미사용 풀은 이 표본에서 확인하지 못했다. 캐시 섀도는 각각 60 MiB, 프레임 섀도 아틀라스는 92 MiB였다. 조명 레벨 중복 표시도 없었다. 텍스처, 풀, Lumen, 반사 및 그림자 설정 변경은 0건이다. [720p 메모리 항목](../../Saved/RuntimeStability/20261130T063152Z-runtime-pie-720/memreport-summary.json) · [1080p 메모리 항목](../../Saved/RuntimeStability/20261130T063329Z-runtime-pie-1080/memreport-summary.json)

**오디오 재시험 PASS · 청취와 과거 경고 원인 BLOCKED.** 제한된 새 실행에서 언더런이 재현되지 않았다. 기존 PIE와 패키지 부팅의 경고 기록은 유효하다. 표본에서 확인한 부하 수준만으로 버퍼 설정 변경의 효과를 입증할 수 없어 오디오 설정 변경은 0건이다. 패키지의 새 측정 범위는 부팅 및 Title이며 LP 조작 경로는 PIE에서 검증했다.



### 스레드와 렌더 리소스 추가 판독

- PIE 장치 2의 개별 `Render Audio` 이벤트는 720p 2,355회, 1080p 2,375회였고 최대 0.961ms와 0.489ms였다. 같은 장치의 `FAsyncDecodeWorker` 이벤트는 각각 148회와 144회, 최대 0.031ms와 0.032ms였다. 이벤트 이름과 스코프 시간은 소스 디코더의 전체 스케줄링 지연을 포함하지 않는다. 여섯 LP 자산은 스테레오, 상속된 Loading Behavior, 프로젝트 지정 압축, 비루프 자산이다. 디코드 이벤트는 확인했지만 개별 스트리밍 요청의 대기 시간은 이 표본에서 특정하지 못했다. [720p 스레드 요약](../../Saved/RuntimeStability/20261130T063152Z-runtime-pie-720/audio-thread-summary.json) · [1080p 스레드 요약](../../Saved/RuntimeStability/20261130T063329Z-runtime-pie-1080/audio-thread-summary.json) · [LP 메타데이터](../../Saved/MVPCompletion/20261130T063815Z-runtime-audio-metadata.json)
- 두 PIE 메모리 덤프에서 Lumen 이름의 Render Target 할당 합계가 약 1,279.9 MiB였다. 같은 이름의 Lumen 아틀라스가 여러 개 있었고 덤프의 미사용 프레임은 0이었다. 이 자료에는 할당별 View 또는 World 소유자가 없다. 단일 프레임에서 1080p TSR History Color는 127.5 MiB, 720p 동명 할당은 60 MiB였다. 미사용 프레임이 있었던 풀 항목의 합계는 0.125 MiB였다. 패키지 Title과 PIE 사이 전용 VRAM 피크가 약 1.3 GiB 차이 났고, 주행 경로와 에디터의 렌더 타깃이 함께 영향을 준다. 프로젝트 텍스처나 동시 조명 레벨을 중복 로드했다는 근거는 발견하지 못했다.



## 최종 에셋 및 빌드

턴테이블의 실행 노드 변경 후 개별 렌더를 완료했다. 그 뒤 편집기 주석 한 개의 NodeGuid 경고를 해결했다. 실행 노드 27개의 핀 값과 연결이 동일함을 저장 작업에서 확인했고, 해당 최종 저장본으로 NullRHI의 장애물·정상 접근·취소 검증 및 로그 게이트를 다시 통과했다. 렌더 파일은 기능이 같은 직전 저장본에서 캡처했다. [최종 Blueprint 저장](../../Saved/MVPCompletion/20261130T063631Z-runtime-approach-comment-save.json) · [최종 개별 판정](../../Saved/MVPCompletion/20261130T064013Z-runtime-approach-final-null-process.json)

| 검증 | 판정 | 실제 결과 |
| --- | --- | --- |
| Blueprint Compile / Dependency / Redirector | **PASS** | 374개 패키지, 누락·리다이렉터·컴파일 실패 0 |
| Windows Cook | **PASS** | 769개 패키지, 오류 0, 경고 12 |
| Windows Stage / Pak·IoStore / Package / Archive | **PASS** | Win64 실행 파일과 NanumGothic 배포 고지 확인 |
| D3D12 패키지 부팅 | **PASS** | 메인 맵·Exterior·Morning 로드, 런타임 오류 0, 언더런 경고 0. 부팅 관측 후 테스트가 종료했다. |
| 호스트 테스트 | **PASS** | 기존 Python 20개 테스트 통과 |

[의존성 결과](../../Saved/MVPCompletion/20261130T063723Z-runtime-final-dependencies.json) · [Cook 판정](../../Saved/MVPCompletion/20261130T063723Z-runtime-prod-cook/result.json) · [Cook 로그](../../Saved/MVPCompletion/20261130T063723Z-runtime-prod-cook/stdout.txt) · [Packaging](../../Saved/MVPCompletion/20261130T063853Z-runtime-prod-package/result.json) · [D3D12 Boot](../../Saved/MVPCompletion/20261130T063853Z-runtime-prod-package/packaged-final-streaming.json)

보호 대상 22개 파일의 시작·종료 해시를 비교했다. 의도한 턴테이블 에셋 1개만 달라졌다. 기존 미커밋 수정과 기존 UI·맵·오디오 및 렌더 설정의 SHA-256은 일치한다. 이번에 추가한 추적 파일과 실행 도구는 `Saved/`에 있고, 새 추적 대상 문서는 이 보고서다. [보호 해시 결과](../../Saved/RuntimeStability/protection.json)



## 최종 17회차 회귀

최종 저장본을 1280×720 Rendered PIE에서 실행했다. Cold Title에서 시작해 튜토리얼 1회와 방문 16회, A–J, RS001–RS006, History 16건을 확인했다. 대화·선택·턴테이블·Result의 모달 소유권을 17회 검사했다. 추천과 고객 애니메이션, 기존 카메라 첫 프레임, LP 미선택 안내를 통과했다. Morning → Morning → Rain → Sunset → Rain → Morning → Sunset → Closing의 실제 상태와 `FinalStoryEvent` 1회를 확인했다. 마지막 RS001은 Ending과 Credits의 재생 상태에 남았고, Title에서 정리됐다. 다시 시작해 별도 튜토리얼 후 Day1 고객 A, History 0, UI와 오디오 잔류 0을 확인했다. 프로세스 종료 코드 0과 예상 밖 런타임 오류 0건이다. [전체 주행](../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week.json) · [프로세스 판정](../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-process.json) · [최종 Result 화면](../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week-TUTORIAL-result-first.png)

이 주행의 오디오 버퍼 언더런은 1건이다. 첫 튜토리얼 Result 진입 기록(06:39:04.638 UTC) 약 0.370초 뒤, PIE 장치 2에서 발생했다. 같은 시각 Win64 패키징도 실행 중이었다. 다른 감독 지표는 통과했고 `COLLISION PROFILE [Custom] is not found` 경고는 0건이었다. 이 경고를 근거로 전체 오디오 무언더런 조건은 **FAIL**이다. 동시 작업과의 인과관계를 검증한 대조 실행은 없었다. [언더런 포함 로그](../../Saved/MVPCompletion/20261130T063723Z-runtime-final-week.log)



1280×720 분리 검증에서는 크레딧 경유와 Skip Credits 직접 복귀를 각각 실행했다. 두 경로의 Title에서 오디오 보이스 0과 새 게임 History 0을 확인했다. 크레딧 경유의 마스터 출력 캡처는 스테레오 48 kHz, 5.333초, 피크 0.07205였다. 20ms 단위 RMS 검사에서 −55dB 아래의 가장 긴 연속 구간은 0.08초였다. 이 검사는 장치 출력 청취와 별개다. [두 복귀 경로](../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes.json) · [프로세스 판정](../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-process.json) · [마스터 WAV](../../Saved/MVPCompletion/20261130T064803Z-runtime-final-ending-routes-ending-mix.wav)

## 최종 판정과 수동 QA

| 항목 | 판정 |
| --- | --- |
| 턴테이블 정상 접근, 장애물, Esc와 재시도 | **PASS** |
| LP/BGM 상태 인계와 Ending·Credits·Title 정리 | **PASS** |
| 720p·1080p 분리 프로파일의 GPU 예산 | **PASS** |
| 전체 주행 중 오디오 언더런 0건 | **FAIL** · 1건 발생 |
| 음향의 실제 청취 및 이전 GPU 예산 초과의 동일 조건 재현 | **BLOCKED** |

실제 Windows 패키지로 LP 재생부터 크레딧 복귀까지 듣고, 첫 Result 직후에 끊김이 들리는지 확인해야 한다. GPU 예산은 주 사용 환경에서 패키지의 전체 플레이를 계측하는 검증이 남는다. 턴테이블은 다른 높이나 형태의 장애물과 물리 마우스에서 별도 확인이 필요하다.

작업 브랜치와 HEAD는 시작과 같다. staged 파일은 0개다. 이 세션에서 브랜치를 만들거나 전환하지 않았고, 커밋·푸시·PR 병합을 실행하지 않았다.

