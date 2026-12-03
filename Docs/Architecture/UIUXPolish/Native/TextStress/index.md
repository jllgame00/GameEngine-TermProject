# 한글 장문에서 대사와 결과 읽기

실제 대사 UMG의 `Next`와 결과 UMG의 `Continue`는 짧은 글, 작성 원문 중 최장 사례, 216자 본문의 스크롤 시작과 끝에서 같은 픽셀 위치를 유지했다. 두 해상도 모두 스크롤 끝까지 본문이 보존됐다. 매장 맵의 PIE 화면에서 후보 패키지에 고정 문장을 넣어 촬영했다. 720p와 1080p 실행 모두 Unreal Editor 종료 코드는 0이다. [실행·파일 해시](manifest.json)

## 게임에 담긴 최장 원문

방문 정의 17개가 참조하는 원본 테이블 12개에서 일반·재방문 경로 104개를 읽었다. 결과는 방문별 원문, 음반별 반응, 등급과 이전 방문에 따른 대체문까지 1,464개 경로 값을 비교했다. 동일 문장이 여러 경로에 들어갈 수 있다. 별도 카탈로그에 담긴 16회 방문의 작성 결과문 387개도 최장 119자로 일치했다. 아래 글자 수는 공백과 줄바꿈을 포함한다. [스캔 범위·원문·소스 해시](source-scan.json)

| 화면 | 실제 원본 | 글자 수 | 1280×720 | 1920×1080 |
| --- | --- | ---: | --- | --- |
| 대사 | 시설관리 기사 손님의 재방문 `DT_D_Dialogue / D2_Memory_BEST` | 69 | [PNG](720/dialogue-longest-authored.png) | [PNG](1080/dialogue-longest-authored.png) |
| 결과 | 장을 본 손님에게 《보내지 못한 편지》를 고른 `J_V1 / RS011 / POOR` | 119 | [PNG](720/result-longest-authored.png) | [PNG](1080/result-longest-authored.png) |

## 160자 응답과 작성된 퇴장문

음반 12장의 제목 중 가장 긴 《바람이 부는 쪽으로》(10자, `RS010`)를 넣은 160자 한국어 입력은 UTF-8 390바이트다. `J_V1 / RS010 / POOR`의 작성된 후속 대사 30자를 공백으로 연결하고 줄을 두 번 바꾼 뒤 실제 퇴장문 23자를 붙여 216자를 표시했다. 결과 화면의 음반 제목도 같은 `RS010`이다. 두 UI에는 같은 본문을 넣었고 결과 등급은 별도 영역에 표시했다. 이 문장은 외부 모델 호출 없이 재현한 입력이다. [전체 문장과 조합 근거](source-scan.json)

| 해상도·화면 | 짧은 글 | 216자 시작 | 216자 끝 | 버튼 사각형 좌상단 → 우하단 (px) | 글자 변화와 버튼 사이 | 스크롤 끝 (Slate 단위) |
| --- | --- | --- | --- | --- | ---: | ---: |
| 1280×720 대사 | [PNG](720/dialogue-short.png) | [PNG](720/dialogue-long-start.png) | [PNG](720/dialogue-long-end.png) | (960, 635) → (1059, 671) | 7px | 137.97 |
| 1280×720 결과 | [PNG](720/result-short.png) | [PNG](720/result-long-start.png) | [PNG](720/result-long-end.png) | (64, 629) → (222, 671) | 33px | 209.65 |
| 1920×1080 대사 | [PNG](1080/dialogue-short.png) | [PNG](1080/dialogue-long-start.png) | [PNG](1080/dialogue-long-end.png) | (1440, 952) → (1589, 1008) | 10px | 144.74 |
| 1920×1080 결과 | [PNG](1080/result-short.png) | [PNG](1080/result-long-start.png) | [PNG](1080/result-long-end.png) | (95, 943) → (334, 1007) | 50px | 193.49 |

PIE에서 위젯의 캐시된 사각형이 모두 0으로 보고되어 원본 PNG에서 종이 패널과 버튼 면의 연결된 색상 영역을 측정했다. 스크롤 전후 달라진 픽셀의 가장 아래 지점부터 버튼 첫 행까지 빈 픽셀을 셌다. 좌표는 왼쪽 위가 원점이며 양 끝 픽셀을 포함한다. Unreal에서 읽은 스크롤 오프셋이 최대값에 도달했고 원본 텍스트도 일치했다. [720p 픽셀 측정](720/painted-geometry.json) · [1080p 픽셀 측정](1080/painted-geometry.json) · [720p Unreal 기록](720/result.json) · [1080p Unreal 기록](1080/result.json) · [측정 코드](measure_painted.py)

## 720p 추가 310자 사례

별도의 720p 실행은 160자의 고정 입력에 실제 A 재방문 대사 세 줄(149자)을 공백으로 붙였다. 스크롤 끝은 대사 180.14, 결과 330.86 Slate 단위였다. 본문이 바뀐 마지막 픽셀과 버튼 사이는 각각 7px, 33px였다. [대사 시작](supplementary-720/dialogue-long-start.png) · [대사 끝](supplementary-720/dialogue-long-end.png) · [결과 시작](supplementary-720/result-long-start.png) · [결과 끝](supplementary-720/result-long-end.png) · [픽셀 측정](supplementary-720/painted-geometry.json) · [Unreal 기록](supplementary-720/result.json)
