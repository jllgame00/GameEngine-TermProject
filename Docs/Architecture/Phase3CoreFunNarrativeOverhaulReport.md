# RecordShop · Phase 3 선곡, 고객 이야기, 일주일의 변화

2026년 12월 2일 · Windows / UE 5.8.2 · 외부 배포 목표 12월 5일

## 1. 기준선과 변경 범위

`feature/final-game-completion`의 시작 HEAD는 `e85369c2bcecd154f75fae638d9f289894b56252`다. 시작 시 로컬 추적 브랜치와 앞섬/뒤처짐은 0/0, 인덱스는 비어 있었다. 기존 미커밋 Phase 1A~2의 Unreal 저장본에서 이어서 작업했다. GameFlow와 선반 Blueprint, Production 내러티브 정의와 대사표, C01 계열 넥타이 변형 두 개를 Unreal Editor API로 저장했다. [Phase 0](FullGameQualityBaselineAudit.md) · [1B 고객](Phase1BCustomerNarrativeIntegrationReport.md) · [1C 턴테이블](Phase1CTurntableListeningOverhaulReport.md) · [Phase 2 저장본](Phase2FullUIUXOverhaulReport.md)

종료 시 HEAD와 스테이징은 시작과 같고 설정 파일에 Git 변경이 없다. 패키징이 만든 보조 파일 순서 로그 두 개는 미추적 `Build/Windows/FileOpenOrder`에 남아 있다.

독립 평가의 **6.25/10(28개)**은 이전 렌더·설계의 기준선이다. 직접 경험 점수는 0개였다. 아래는 그 평가에서 나온 문제와 이번에 한 변경이다. [독립 평가](Phase2IndependentGameExperienceReview.md)

| 이전 문제 | Production 적용 |
|---|---|
| A1은 어떤 재즈가 더 맞는지 결과에서야 알려 준다. A2의 인용은 ‘그런 쪽’이라는 말에서 끊긴다. | A1 승인 다섯 행은 그대로 두고 선반에 점주의 짧은 비교 메모를 둔다. A2의 마지막 말에는 손님이 실제로 원한 익숙하고 조용한 합주를 남긴다. 연습은 둘이 대화할 공간이 있는 피아노·베이스 합주를 요청한다. |
| 추가 후보 48개 중 47개가 POOR였다. | 손님이 말한 타협이 실제 음악으로 성립하는 다섯 방문에서만 차선 한 장을 인정한다. |
| RS006의 첫 4초에 현악 단서가 없다. | 6장 모두 편곡별 대표 구간을 시작점과 재생 시간으로 지정한다. RS006은 현이 들어온 뒤부터 들린다. |
| 다른 사람의 Result가 같은 점수 해설이었다. | 13회 방문의 세 등급에 각자 할 법한 다음 행동을 썼다. 현재 선택·등급은 기존 Result와 History가 전달한다. |
| D2·H1의 얼굴·LP·BEST 문장이 연달아 같았다. | D1·D2는 같은 남색 넥타이, H1은 적갈색 넥타이다. 가장 잘 맞는 LP가 같아도 D는 퇴근 뒤의 휴식, H는 연필과 퍼즐을 이야기한다. H는 느리게 번지는 신스도 인정한다. |
| C2는 ‘한 장’을 두 번 부탁하고, 마감은 고객 수만 보여 준다. | C2는 부탁을 한 번 하고 마지막 문장은 비교 단서로 쓴다. 마감 카드의 일부 날짜에는 점주의 독백을, 매장 음악이 확인된 경우 실제 마지막 제목을 남긴다. |

## 2. 추천 판정과 96조합

기존 DialogueManager의 Mood·Genre·Theme 일치당 1점과 **3 BEST / 2 GOOD / 0~1 POOR**를 그대로 쓴다. 그 계산만으로는 ‘다른 악기여도 지금 상황에는 충분하다’는 상황별 보조 선호를 구분하기 어렵다. 실제 추천 이벤트는 활성 방문·확정된 LP ID로 예외를 확인한다. 저자 데이터에 기재된 다섯 쌍에 한해 기본점수 1을 2로 올린다. 기존 최고점은 그대로이고 0점에서 바로 올리는 경우는 없다. 활성 방문이 없는 Tutorial이나 알 수 없는 ID는 가산되지 않는다. 선반은 등급·정답 태그를 미리 표시하지 않는다. [조건과 이유](../../Scripts/Unreal/phase3_recommendation.py) · [Production 적용](../../Scripts/Unreal/install_phase3_recommendation.py)

음반 순서는 001 **비 갠 오후**, 002 **새벽의 찻집**, 003 **네온 질주**, 004 **빛의 잔결**, 005 **마주 놓은 의자**, 006 **남겨 둔 쉼표**다. 원장의 Mood/Genre/Theme는 각각 `Quiet/Jazz/Traditional`, `Quiet/Jazz/Sociable`, `Restless/Electronic/Adventurous`, `Quiet/Electronic/Adventurous`, `Quiet/Folk/Sociable`, `Quiet/Classical/Reflective`다. 아래 ‘우선’과 ‘유연’은 대사를 편집할 때 사용한 기준이다.

| 방문 | 실제 상황과 우선하는 소리 | 유연한 선택과 근거 | 이전 001→006 | 이후 001→006 |
|---|---|---|---|---|
| A1 | 취업 논쟁 뒤 가라앉고 싶다. 선반의 점주 메모에서 익숙한 피아노 합주를 비교한다. Quiet/Jazz/Traditional | 002는 조용한 재즈이지만 전기 피아노의 주고받는 박자가 더 두드러진다. | 3 2 0 1 1 1 | 3 2 0 1 1 1 |
| E1 | 카페 교대가 끝났다. 친구를 기다리며 말소리를 덮지 않는 재즈가 좋다. Quiet/Jazz/Sociable | 001의 느긋한 재즈와 005의 두 기타 모두 차선이다. | 2 3 0 1 2 1 | 2 3 0 1 2 1 |
| B1 | 면접이 잘되지 않았고 자기 영상의 첫 컷을 고르고 싶다. Restless/Electronic/Adventurous | 004에도 낯선 전자음이 있지만 시작을 밀어 주는 리듬은 약하다. | 0 0 3 2 0 0 | 0 0 3 2 0 0 |
| C1 | 첫 목공 수업을 준비하며 두 기타가 서로에게 자리를 내 주는 소리를 찾는다. Quiet/Folk/Sociable | 002의 교대로 움직이는 저밀도 합주도 대화를 덮지 않는다. | 1 2 0 1 3 1 | 1 2 0 1 3 1 |
| A2 | 가까운 젊은 사람에게 말을 다시 건넬 생각이다. 작은 익숙한 재즈 합주를 원한다. Quiet/Jazz/Traditional | 002는 속도를 가라앉히지만 익숙한 음색 요구는 일부만 맞는다. | 3 2 0 1 1 1 | 3 2 0 1 1 1 |
| F1 | 장대비 속 버스를 기다리며 움직이는 반복과 낯선 전자음을 듣고 싶다. Restless/Electronic/Adventurous | 004의 질감은 맞지만 낮은 박동 때문에 두 번째다. | 0 0 3 2 0 0 | 0 0 3 2 0 0 |
| D1 | 야간에서 주간으로 바뀐 뒤 처음 생긴 휴식. 긴 피아노·현과 고요한 여백을 요구한다. Quiet/Classical/Reflective | 001·005도 차분하지만 요구한 긴 호흡을 대신하기 어렵다. 이 방문에는 GOOD이 없다. | 1 1 0 1 1 3 | 1 1 0 1 1 3 |
| B2 | 공개된 첫 영상의 피드백을 자기 속도로 읽는다. 신스와 소리 사이의 틈이 중요하다. Quiet/Electronic/Adventurous | 003은 전자음은 맞되 박자가 앞선다. | 1 1 2 3 1 1 | 1 1 2 3 1 1 |
| C2 | 두세 사람이 둘러앉는 작은 탁자. 두 기타를 좋아하지만 말할 틈을 특히 원한다. Quiet/Folk/Sociable | 002처럼 악기가 주고받는 합주 외에, 손님이 말한 조용한 브러시·피아노의 **001**도 인정한다. | 1 2 0 1 3 1 | **2** 2 0 1 3 1 |
| A3 | 다시 만날 약속 전 속도를 늦추고 싶다. 익숙한 재즈가 먼저다. Quiet/Jazz/Traditional | 002와 더불어 혼자 생각할 여백을 주는 느린 피아노의 **006**도 인정한다. | 3 2 0 1 1 1 | 3 2 0 1 1 **2** |
| G1 | 먼 친구에게 엽서를 쓰며 어쿠스틱 기타가 주고받는 소리를 원한다. Quiet/Folk/Sociable | 002는 말하는 듯한 합주이지만 기타의 울림은 다르다. | 1 2 0 1 3 1 | 1 2 0 1 3 1 |
| B3 | 지우려던 장면 뒤의 쉼을 편집한다. 조용한 신스가 먼저다. Quiet/Electronic/Adventurous | 003은 신스의 방향을, **006**은 실제로 원한 소리 사이의 긴 숨을 일부 충족한다. | 1 1 2 3 1 1 | 1 1 2 3 1 **2** |
| D2 | 퇴근 뒤 한 곡만 앉아 듣기로 한다. 긴 피아노·현의 흐름을 먼저 원한다. Quiet/Classical/Reflective | 덜 길어도 조용한 피아노 합주 **001**을 받아들인다고 말한다. | 1 1 0 1 1 3 | **2** 1 0 1 1 3 |
| H1 | 퍼즐의 마지막 한 칸을 잠깐 내려놓는다. 피아노와 현의 여백을 먼저 떠올린다. Quiet/Classical/Reflective | 긴 간격과 작은 신스의 **004**도 빈칸 생각을 늦춰 줄 수 있다. | 1 1 0 1 1 3 | 1 1 0 **2** 1 3 |
| I1 | 수영 귀갓길. 조용하지만 낯선 신스 질감을 원한다. Quiet/Electronic/Adventurous | 003은 질감이 맞지만 에너지가 높다. | 1 1 2 3 1 1 | 1 1 2 3 1 1 |
| J1 | 일찍 장을 보고 돌아가는 길. 선율과 진행이 익숙한 전통 재즈를 청한다. Quiet/Jazz/Traditional | 002도 조용한 재즈이고 다른 질감이 들린다. | 3 2 0 1 1 1 | 3 2 0 1 1 1 |

| 집계 | Phase 2 BEST / GOOD / POOR | Phase 3 BEST / GOOD / POOR |
|---|---:|---:|
| 정규 96 | 16 / 14 / 66 | 16 / 19 / 61 |
| 종전 3장에 속했던 48 | 16 / 13 / 19 | 16 / 14 / 18 |
| 6장 전환으로 처음 허용된 48 | 0 / 1 / 47 | 0 / 5 / 43 |

D2의 001은 종전 3장에 있던 후보이고 나머지 네 가지는 새 48칸에 속한다. 재즈·전자음악 외에는 여전히 카탈로그에 장르별 한 장씩이며 16회 모두 최적 후보가 한 장이다. D1은 음악적 요구가 엄격해 일부러 2점을 추가하지 않았다. Tutorial의 점수는 2·3·0·1·2·1로 그대로이고 History에 기록되지 않는다. [기존 Matrix](../../Saved/MVPCompletion/20261202T093049Z-phase2-release-static-matrix.json)

## 3. 6장 미리 듣기와 설명

원본 PCM의 길이와 편곡 코드에서 확인 가능한 악기 파트·리듬을 대조했다. 시간은 초 단위다. 듣기 설명의 문장이 실제로 전달되는지는 사람이 듣는 세션에서 확인할 부분이다. [초기 세 곡 편곡](../../ArtSource/Audio/Music/compose_music.py) · [추가 세 곡 편곡](../../ArtSource/Audio/Music/compose_expansion.py) · [Production 구간·설명](../../Scripts/Unreal/record_preview_content.py)

| LP | 시작 → 끝 | 길이 | 원곡 길이 | 편곡에서 확인한 대표 단서 |
|---|---:|---:|---:|---|
| RS001 | 3.23 → 9.55 | 6.32 | 32.879 | 걷는 베이스에 피아노와 브러시가 엇갈리는 조용한 합주 |
| RS002 | 5.07 → 12.57 | 7.50 | 31.300 | 전기 피아노가 박자 사이를 치고 베이스가 따라붙는 합주 |
| RS003 | 7.13 → 12.42 | 5.29 | 29.535 | 높은 기타풍 전자 리프와 빠른 드럼 |
| RS004 | 3.40 → 10.07 | 6.67 | 28.667 | 번지는 신스 아래 낮은 박동과 드문 악센트 |
| RS005 | 2.80 → 8.25 | 5.45 | 29.273 | 두 기타가 짧게 응답하고 나무 타악기가 사이를 짚음 |
| RS006 | 4.58 → 12.08 | 7.50 | 31.000 | 4.53초 첫 진입 이후의 현과 느린 피아노 |

선반의 버튼과 소유권은 하나다. 실제 SoundWave를 지정 시작점에서 열고 동일한 위젯의 정리 타이머를 지정 길이로 실행한다. 정지·이동·확정·Esc·Destruct에서 컴포넌트를 정리하고 일시 정지했던 매장 BGM을 복귀시킨다. 추천 점수, 턴테이블 LP, 방문 이력과 선곡 확정은 기존 별도 경로로 처리된다. [선반 경로](../../Scripts/Unreal/install_phase2_record_shelf.py)

## 4. PR #24 세 인물과 실제 방문

원본 데이터는 Boss 42행, Man 40행, Woman 28행과 세 프로필이다. 원본에는 Good/Bad 결과가 따로 있으나 겹치는 인물의 실명·직급·사건 인과가 확정돼 있지 않다. 회사 앞에서 본 사람의 정체, 옷자국과 다른 인물의 사건 사이 관계도 확인되지 않는다. 원본 프로필의 Funk·Pop·Rock 요청은 현행 카탈로그의 장르와 그대로 맞지 않는다. 내용은 시작→변화→행동이 읽히도록 현재 방문의 맥락에 옮겼다. [Unreal에서 읽은 110행·3프로필](../../Saved/MVPCompletion/20261202T064002Z-phase1b-baseline.json) · [기존 8행과 원본 연결](../../Scripts/Unreal/customer_identity_integration.json)

| 초안 | Production에서 확인할 변화 |
|---|---|
| Boss는 청년 취업 불만에서 출발해 새 신입과 회사 앞에서 본 사람을 말한다. 세 번째는 안정을 원하고 좋은 쪽에서 화해보다는 회사 운과 승진을 기대한다. | **A/C01**의 승인 A1 그대로 시작한다. A2는 그 친구의 말을 다시 떠올리고, A3는 약속에 나가기 전 선택의 결과를 자기 입으로 말한다. BEST면 상대가 말을 마칠 때까지 기다리겠다고 하고, GOOD이면 먼저 안부를 묻기로 한다. POOR에선 아직 첫마디를 정할 수 없다. 실제 화해 이후는 이야기의 바깥에 남긴다. |
| Man은 구직 면접 문전박대, 어른과 헬멧, 붉은 자국과 폭행·기절을 겪는다. 설렘/혼란과 거친 기분 전환이 크다. | **B/C03**는 면접 실패 뒤 첫 영상의 컷을 고르고, 공개 후 반응을 정리하고, 수정할 한 컷에 여백을 둔다. B3의 BEST/GOOD/POOR는 각각 유지하고 시간을 조절하기, 무음부터 늘리기, 지우기 전에 표식을 남기기로 마무리된다. 초안의 들뜸과 좌절을 살렸고 사건은 영상 작업에 맞췄다. |
| Woman은 일이 풀림→자신을 기억하는지 확인→임무를 마치고 떠나기 전 마지막 곡을 부탁한다. 옷에 묻은 자국이나 임무는 현행의 직업과 직접 연결되지 않는다. | **C/C02**는 목공 수업 의자를 늘리다가 C2에서 두세 자리의 탁자와 자기 자리를 정한다. 두 방문 안에 ‘준비를 마치는 마지막 한 장’이 한 번 나온다. C2의 마지막 문장은 다시 부탁하는 말 대신 두 기타와 브러시를 비교하는 말이다. 결과에서는 실제 등급에 따라 자리를 남기고, 소리를 맞춰 보거나, 조용히 첫 수업을 열겠다고 말한다. 수업 성패를 미리 확정하지 않는다. |

**원본 활용 내역.** A1 승인 5행의 근원 보스 키 8개와 1B 후속 방문 원본 키 8개는 앞선 통합에서 왔다. 이번에는 결과 소재 10개를 추가로 각색했다. A2 BEST의 `NewRow_22·23·24`, A3 BEST의 `7`, B1 BEST의 `50`, B2 BEST의 `58`, B3 POOR의 `80`, C1 BEST의 `84·85`, C2 BEST의 `106`이다. 이 키는 원문이 글자 그대로 화면에 나왔다는 뜻이 아니다. 현재 상황 안의 반응으로 옮긴 소재다. 나머지는 원본 DataTable에 보존했다. 사용·미사용 키 전체는 아래 원장에 기록했다. [각색·적용 문자열](../../Scripts/Unreal/phase3_narrative.json)

| 분류 | 원본 `NewRow` 키 |
|---|---|
| A1 승인 5행에 이미 들어 있던 8개 소재 | `NewRow`(접미사 없음), 1, 2, 3, 13, 14, 15, 35 |
| Phase 1B 각색으로 현재 대화에 연결된 8개 | 21, 31, 43, 57, 67, 82, 92, 99 |
| Phase 3 결과 소재로 사용한 10개 | 7, 22, 23, 24, 50, 58, 80, 84, 85, 106 |
| Boss 미사용 28개 | 4, 5, 6, 8, 9, 10, 11, 12, 16, 17, 18, 19, 20, 25, 26, 27, 28, 29, 30, 32, 33, 34, 36, 37, 38, 39, 40, 41 |
| Man 미사용 34개 | 0, 42, 44, 45, 46, 47, 48, 49, 51, 52, 53, 54, 55, 56, 59, 60, 61, 62, 63, 64, 65, 66, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79 |
| Woman 미사용 22개 | 81, 83, 86, 87, 88, 89, 90, 91, 93, 94, 95, 96, 97, 98, 100, 101, 102, 103, 104, 105, 107, 108 |

미사용 84개는 도입 31개와 조건부 소재 53개다. 예를 들어 A의 해고·승진, B의 헬멧·폭행·기절, C의 옷자국·임무 완수와 이별은 현행 사건·시간과 맞지 않거나 중복된다. 분류와 관계없이 원본 110행 및 3프로필은 별도로 보존한다.

서로 다른 고객이 같은 매장을 지나갔다는 사실은 E1이 두고 간 연필을 H1이 빌리는 연결로 표현했다. E1의 행동은 선곡 전에 나와 POOR 경로에서도 성립한다. A·B·C가 실제 초안에서 서로 아는 인물이라는 가정이나, 승인되지 않은 승진·폭행·수업 결과를 설정하지 않았다. 원본을 어디까지 반영했는지에 대해서는 **PARTIAL**이다. 중심 정서와 반복 방문의 흐름은 실제로 이어지지만 소설처럼 모든 사건을 그대로 완결하지 않는다.

## 5. 방문별 반응과 외형

정규 16회 중 13회에 세 등급의 반응을 개별적으로 썼다. A1은 승인된 반응을, I1·J1은 이미 구현된 개별 결과를 유지한다. Result의 실제 LP 제목과 등급, 고객 반응 몽타주, 이력 반영 버튼을 재사용한다. 현재 듣는 LP 제목은 카드에 나오고, 이전 LP 제목은 해당 고객의 실제 이력이 있는 첫 대사에만 들어간다. [반응 원문](../../Scripts/Unreal/phase3_narrative.json) · [기존 I/J](../../Scripts/Unreal/customer_ij_dialogue.json)

| 날 | 실제 정규 방문 | 고객별 차이 |
|---:|---|---|
| 1 | A1 → E1 | 같은 기본 C01. A는 화가 난 채 말을 짧게 한다. E는 교대 뒤 친구를 기다리며 연필을 둔다. |
| 2 | B1 → C1 | C03는 첫 컷을 정하고, C02는 두 기타 사이에 처음 온 사람의 자리를 떠올린다. |
| 3 | A2 → F1 → D1 | A의 관계 고민, F의 비와 버스, D의 근무 전환을 각각 반응으로 받고 D는 남색 넥타이를 쓴다. |
| 4 | B2 → C2 | B는 편집 피드백의 속도를 늦춘다. C는 소모임 규모와 자신의 의자를 정한다. |
| 5 | A3 → G1 | A는 먼저 들을 준비를 한다. G는 엽서 첫 줄을 떠올린다. |
| 6 | B3 → D2 → H1 | B는 컷 뒤의 무음, D는 퇴근 뒤 앉아 듣는 한 곡, H는 신문 낱말퍼즐의 빈칸과 E의 연필이다. D는 같은 남색, H는 적갈색 넥타이로 구분한다. |
| 7 | I1 → J1 → Ending | I의 낯선 음색, J의 익숙한 재즈가 순서대로 온다. J의 실제 LP가 엔딩에 이어진다. |

권위는 기존 방문 ID다. D1과 D2는 같은 몸·스켈레톤·AnimBP와 넥타이 변형을 사용한다. H 변형은 같은 기본 C01의 별도 마스크드 머티리얼이다. 신체나 기존 애니메이션 자산을 교체하지 않았다. D/H와 C02/C03 표본은 시각적으로 구분되지만, 다른 C01 손님 상당수는 아직 동일 기본 얼굴과 의복이다. 고유 Idle·Listening 몽타주를 여러 명에게 새로 만들지 않았으므로 **외형·동작 다양성은 PARTIAL**이다. [두 의상 연결](../../Scripts/Unreal/install_phase3_customer_attire.py)

## 6. 재방문, 주인공, 주간 페이스

재방문 계약은 A2·A3·B2·B3·C2·D2 여섯 건이다. 각 기억 분기는 방문한 사람이 이전에 받은 실제 레코드와 등급을 사용한다. A3·B3는 첫 기록과 직전 기록을 분리해서 취향의 변화를 말한다. 특정 LP가 등장하기 전 재방문 명령이나 다른 손님의 기록을 쓰는 경로를 추가하지 않았다. 정규 16회, Day 1~7, 마지막 J1, `FinalStoryEvent` 1회가 회귀 기준이다.

기존 자동 Day 카드에 시작 문구 일곱 개를 넣었다. 초반 Day 1 마감의 ‘첫 손님이 오기 전부터 뭘 틀지 걱정했다’, Day 3의 ‘요즘은 음반보다 손님 이야기를 먼저 듣는다’, Day 6의 ‘내일 마감하고 나면 이 가게가 조금 그리울 것 같다’가 같은 인물의 시간 순서로 나온다. 영업 중 실제로 재생하는 트랙이 있으면 마감에서 제목을 남긴다. 글 없는 마감은 1.85초, 회고가 있는 마감은 2.75초다. 새 입력은 없다. Day 7의 기존 엔딩 타이밍과 원문을 이어 쓴다. [실제 카드 문구](../../Scripts/Unreal/phase3_day_content.json) · [카드와 음악 확인](../../Scripts/Unreal/install_phase3_day_presentation.py)

다섯 물리 조작, 10초 기본 감상·완곡·빠른 종료와 카메라는 기존 경로다. 화면에서 볼 때는 같은 LP·외형·결과가 이어지던 구간에서 대사, 옷, 차선 선택, 다음 행동이 갈라진다. 준비 동작은 17×5라서 손이 익은 뒤에는 여전히 길게 느껴질 수 있다. 기존 구조에서 카메라나 확인 단계를 줄일 근거가 될 실제 반복 피로는 계측하지 못했다.

## 7. Production 검증

| Gate | 판정 | 직접 확인한 증거 |
|---|---|---|
| A · 기준선과 원문 | **PASS** | Phase 2 원장, 정규 16×6, Tutorial 대화, 17개 방문 경로를 확보했다. PR #24 원본 110행과 프로필 세 개, A1 다섯 줄을 적용 전후 비교했다. [이전 Matrix](../../Saved/MVPCompletion/20261202T093049Z-phase2-release-static-matrix.json) · [Production 내용 저장과 보호 확인](../../Saved/MVPCompletion/20261202T110429Z-phase3-apply-content.json) |
| B · 추천 대안 | **PASS** | 원래 점수 1인 다섯 조합만 2로 바뀌었다. 전체 추천 진입 96건을 실제 `HandleRecordSelected`로 확인했고, 별도 정적 회귀에서 16×6의 원점수/저장 점수/등급을 대조했다. [실제 추천 경로](../../Saved/MVPCompletion/20261202T110227Z-phase3-score-paths-early.json) · [새 Matrix](../../Saved/MVPCompletion/20261202T110623Z-phase3-release-static-matrix.json) |
| C · 미리 듣기 | **PASS / 청취 BLOCKED** | 여섯 음원의 위치·길이·텍스트를 Unreal에서 확인했다. 720p에서 여섯 소스를 틀고 정지, 다른 LP 전환, Esc, 추천 확정, 동일 BGM 복구를 검사했다. 최종 RS006 믹서 출력은 48kHz 스테레오 356,352프레임, 7.424초다. 원음 대조는 시작 4.580초, 정규화 상관 0.99905~0.99960이다. 나머지 다섯 곡은 실제 호출과 컴파일된 범위까지 확인했다. [여섯 구간](../../Saved/MVPCompletion/20261202T112958Z-phase3-final-static-selection.json) · [Before/After 파형 대조](../../Saved/Phase3/rs006-preview-waveform.json) · [최종 PCM 대응](../../Saved/Phase3/final-rs006-preview-waveform.json) |
| D · 실제 대사 적용 | **PASS** | 기존 대사표 8개와 내러티브 정의 13개를 저장했다. 36개 문장 중 18개는 실제 이전 등급이 선택하는 재방문 도입이다. 연결된 행과 보호된 원문을 다시 검사했다. [적용 내역](../../Saved/MVPCompletion/20261202T110429Z-phase3-apply-content-install_phase3_narrative.json) · [행 연결](../../Saved/MVPCompletion/20261202T110623Z-phase3-release-static-narrative.json) |
| E · 방문별 반응과 외형 | **PARTIAL** | 13×3 개별 응답과 기존 고객별 몽타주를 연결했다. D/H의 실제 구별은 넥타이까지이며 D1의 GOOD 문장은 현재 여섯 곡으로 도달하지 않는다. [응답 데이터](../../Scripts/Unreal/phase3_narrative.json) · [외형 적용](../../Saved/MVPCompletion/20261202T110535Z-phase3-apply-day-install_phase3_customer_attire.json) |
| F · 재방문과 관계 | **PARTIAL** | 여섯 이름과 해당 이력을 유지했다. C의 마지막 감상과 A/B의 다음 행동은 확인 가능한 현재 방문에서 보여 준다. 초안에서 불명확한 인물 관계는 새 사실로 만들지 않고 E1/H1의 별도 간접 연결을 썼다. [이야기와 실제 문장](../../Scripts/Unreal/phase3_narrative.json) |
| G · Day 전환과 점주 | **PASS** | Day 1~7 시작·Day 1~6 마감, 세 회고, 실제 매장 LP 제목 및 Day 7 종료를 확인했다. [카드 적용](../../Saved/MVPCompletion/20261202T110535Z-phase3-apply-day-install_phase3_day_presentation.json) · [최종 주간 원장](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720.json) |
| H · 전체 회귀와 빌드 | **PASS** | 720p 최종 저장본과 1080p 비교 주행 모두 17회, History 16, 재방문 6건, FinalStoryEvent 1회 및 재시작을 통과했다. 최종 Build는 Win64 Cook·패키징·D3D12 부팅을 통과했다. [720p](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-process.json) · [1080p](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-process.json) · [최종 부팅](../../Saved/MVPCompletion/20261202T113103Z-phase3-final-win64-package/packaged-final-streaming.json) |

### 별도 추천·반응 검증

다시 실행한 격리 기술 시험에서 정규 방문 **96개 실제 추천 진입**, 열람과 한 번의 확정 24경로, 잘못된 목록 4종을 확인했다. 각 방문의 실제 Result 위젯에 등급을 전달해 48개 문장과 화면에 보이는 반응 본문 및 보조 점수 표기까지 확인했다. 이 중 **47개**가 보유 LP로 도달 가능한 등급이고 D1의 GOOD은 데이터·위젯 시험으로만 확인했다. 1080p 순회에서 상황점까지 ‘취향 일치 개수’로 표시되는 문구가 남아 있는 것을 발견해, 최종 보조 표시를 ‘추천 …점’으로 정리했다. Blueprint 37개와 의존성 470개를 확인했고 실패·누락·Redirector는 0건이었다. [최종 96경로 및 48개 Result](../../Saved/MVPCompletion/20261202T113101Z-phase3-final-score-and-reactions.json) · [최종 컴파일](../../Saved/MVPCompletion/20261202T112958Z-phase3-final-static.json)

### 주간 회귀 기록

1080p에서 Tutorial 1회와 정규 16회, Tutorial History 0, 정규 History 16, 재방문 기억 6, RS001~006, C01/C02/C03, Day 1~7, `FinalStoryEvent` 1회 및 크레딧 건너뛰기와 타이틀·새 게임 복귀를 확인했다. 재시작 뒤 Tutorial에서 A1까지 이력 0, 오디오·UI 누출 0이다. B2 완곡은 엔진 시간 30.697초였고 다섯 새 GOOD은 각각 실제 확정·턴테이블·반응·이력을 거쳤다. [1080p 원장](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080.json) · [1080p 프로세스](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-process.json)

720p 첫 시도는 동시 Cook·렌더 환경에서 B2 완곡의 38초 벽시계 제한을 넘겼다. 자동화의 대기 상한을 75초로 바꿨고 음원의 실제 길이와 자연 종료, 종료 중복의 검사는 유지했다. 두 번째 시도 B2는 31.091초에 자연 종료했다. 이후 A3의 실물 덮개 클릭이 한 차례 다음 단계로 이어지지 않아 해당 시도는 중단됐다. 원인 확정을 위해 실제 히트·부품·패널·현재 단계 상태를 클릭 직후와 실패 시 기록하도록 시험만 보강했다. [첫 실패](../../Saved/MVPCompletion/20261202T110623Z-phase3-week-720.json) · [두 번째 실패](../../Saved/MVPCompletion/20261202T111844Z-phase3-week-720-retry.json)

최종 720p는 Cook과 다른 Unreal 실행이 끝난 뒤 단독으로 수행했다. B2 완곡은 30.773초, C2 빠른 종료는 2.374초였다. 앞서 실패한 같은 A3 선곡과 덮개 입력도 재현 없이 통과했다. 양쪽 해상도에서 85개 부품 단계를 모두 거쳤고, 최종 720p는 H1의 신스 차선과 네 엔딩 화면·크레딧 다섯 페이지를 거쳐 타이틀과 새 게임의 첫 실전까지 확인했다. 15줄은 기존 에디터 시작 스모크였으며 최종 720p의 예기치 않은 게임플레이 오류는 없었다. [720p 엔진 원장](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720.json) · [720p 프로세스](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-process.json)

동시 작업이 일부 있었던 1080p 로그의 언더런 경고는 31건, 첫 두 720p의 경고는 각각 17건과 15건이었다. **최종 단독 720p는 3건**으로 감상 1건과 탐색 2건이며, 로그로 표시된 미리 듣기 구간은 0건이었다. 로그 경고를 실제 청취 끊김 횟수로 환산할 수 없고 실행 부하도 서로 다르다. [최종 720p 로그](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720.log) · [1080p 로그](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080.log)

### Windows 배포 후보 — PASS

Win64 **Development** Cook과 패키징 종료 코드가 모두 0이다. D3D12에서 메인 맵·외부 서브레벨·아침 조명이 로드되었고, 부팅 확인 뒤 검증 프로세스가 종료됐다. 폰트 라이선스 파일이 패키지에 포함됐다. 최종 구현 에셋 26개(GameFlow, 선반, Result, 대사표 8개, 방문 내러티브 13개, 넥타이 머티리얼 2개)의 UE 저장 해시를 Cook 레지스트리와 대조했고, 배포 명세에 모두 존재했다. 콘텐츠 식별에는 게임 컨테이너 SHA-256 `78a8dea4cc4bcd8e9582632a40ae30ce1a97bdeffd070eb8be70e13acf0f6827`를 쓴다. [Cook](../../Saved/MVPCompletion/20261202T112958Z-phase3-final-win64-cook/result.json) · [패키징](../../Saved/MVPCompletion/20261202T113103Z-phase3-final-win64-package/result.json) · [D3D12 부팅](../../Saved/MVPCompletion/20261202T113103Z-phase3-final-win64-package/packaged-final-streaming.json) · [Windows 패키지 폴더](../../Saved/MVPCompletion/20261202T113103Z-phase3-final-win64-package/Archive/Windows)

## 8. Before/After Rendered PIE

1080p 정규 원본을 대조했다. 아래 Phase 3 주행은 차선 다섯 개를 실제로 확정했다. 1080p 결과의 ‘취향 … 일치’는 마지막 보조 점수 문구 수정 전의 표기다. 최종 저장본의 720p 화면에서는 실제 점수로 표시한다. [최종 결과 카드](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A1-result.png)

| 장면 | Phase 2 원본 | Phase 3 1080p 비교 | 화면에서 확인한 차이 |
|---|---|---|---|
| 첫 실전 선반 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A1-candidates.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-A1-candidates.png) | 점주 메모와 두 재즈의 차이가 한 화면에 들어온다. |
| 미리 듣기 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-TUTORIAL0-shelf-preview.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-TUTORIAL0-shelf-preview.png) | 정지 상태를 구분한다. RS006의 실제 구간 차이는 파형에서 확인했다. |
| A1 첫 대사 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A-first-dialogue.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-A-first-dialogue.png) | 승인된 첫 화면과 말투를 유지한다. |
| B1 첫 방문 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B1-line1.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-B1-line1.png) | C03의 영상 작업 상황을 유지한다. |
| C1 첫 방문 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-C1-line1.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-C1-line1.png) | C02의 공방 수업이 이후 작은 탁자의 맥락이 된다. |
| B2 기억 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B2-line1.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-B2-line1.png) | 이전 〈네온 질주〉와 첫 컷을 같은 문맥에서 말한다. |
| A3 마무리 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-A3-line7.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-A3-result.png) | 대화의 약속을 첫마디와 듣기의 선택으로 닫는다. 이전은 마지막 대사 표본이다. |
| B3 마무리 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-B3-result.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-B3-result.png) | 후보를 덜어내던 이야기에서 컷 뒤에 남길 무음을 말한다. |
| C2 마무리 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-C2-result.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-C2-result.png) | 차선의 실제 피아노·브러시를 받아들이고 작은 탁자에 자기 의자를 남긴다. |
| D2 복색과 반응 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-D2-result.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-D2-result.png) | 남색 넥타이와 퇴근 뒤 한 곡이라는 목표가 보인다. |
| H1 복색과 반응 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-H1-result.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-H1-result.png) | 적갈색 넥타이에 퍼즐과 연필, 조용한 신스의 차선이 이어진다. |
| Day 1·3·6 마감 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-day-transition-2.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-day-1-closing.png) | 첫날의 낯섦, 중반의 집중, 마지막 날 전의 그리움을 각각 확인했다. |
| 마지막 손님 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-J1-result.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-J1-result.png) | 실제 마지막 LP를 확인한다. |
| 닫힌 매장 | [이전](../../Saved/MVPCompletion/20261202T093151Z-phase2-week-1080-ending-3.png) | [이후](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-ending-3.png) | 부모님 답장 이후의 Closing 조명과 타이틀 선택을 유지한다. |

Day 1 카드와 함께 [Day 3 마감](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-day-3-closing.png), [Day 6 마감](../../Saved/MVPCompletion/20261202T110945Z-phase3-week-1080-day-6-closing.png)을 보관했다. D2/H1의 새 색은 1080p에서 뚜렷하다. 넥타이 위쪽이 결과 시야에 있어 읽기와 몸짓 관찰을 방해하지 않는다. 양쪽이 공유하는 얼굴과 자세도 화면에서 확인된다.

### 최종 720p 원본

- **선곡·첫 방문** [A1 첫 실전 비교](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A1-candidates.png) · [미리 듣기 재생](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-TUTORIAL0-shelf-preview.png) · [A1 첫 방문](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A-first-dialogue.png) · [B1 첫 방문](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-B1-line1.png) · [C1 첫 방문](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-C1-line1.png)
- **실제 기억·주요 고객의 끝맺음** [A3 회상](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A3-line1.png) · [A3 마무리](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-A3-result.png) · [B3 마무리](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-B3-result.png) · [C2 마무리](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-C2-result.png) · [D2 마무리](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-D2-result.png)
- **반응·주인공** [H1 마무리](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-H1-result.png) · [Day 1 회고](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-day-1-closing.png) · [Day 3 회고](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-day-3-closing.png) · [Day 6 회고](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-day-6-closing.png) · [마지막 영업 시작](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-day-7-opening.png)
- **마감·엔딩** [마지막 고객](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-J1-result.png) · [마지막 음반](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-ending-0.png) · [닫힌 매장](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-ending-3.png) · [크레딧](../../Saved/MVPCompletion/20261202T113240Z-phase3-final-week-720-ending-4.png)

## 9. 남은 품질 판단과 외부 배포

- **직접 플레이·패키지 실청 — BLOCKED.** 이전 독립 검토에서 자동 승인 검토가 Computer Use 초기화를 거절했다. 이번 증거는 Unreal 렌더, 엔진 입력과 컴포넌트 트레이스, 믹서 PCM이다. 실제 마우스 손맛, 이어폰으로 들리는 플레이 음질, 사람의 17회 반복 피로는 미검증이다. [직접 검토의 승인 기록](Phase2IndependentGameExperienceReview.md)
- **콘텐츠 다양성 — PARTIAL.** 현재 방문 다섯 개에 의도 있는 차선을 더했지만 전체 후보군의 POOR는 61개다. 남은 C01 공유 얼굴, 고정된 다섯 조작, 주인공의 실제 마지막 감정을 추가 대사로 말하지 않는 끝맺음도 있다. 영상·공방의 작은 변화는 현재 방문에서 닫히고, 다음 사건을 길게 보여 주는 내용은 범위 밖에 남는다.
- **외부 배포 준비 — BLOCKED.** 현재 로컬 증거에서 외부 모델·애니메이션, Cigar_room, Fab Vintage Stereo의 취득 당시 출처와 권리 확인이 끝나지 않았다. 크레딧에는 외부 에셋 확인 중 표시와 커버 RS001~003 표기 누락이 남는다. Windows 패키지는 기술 검증 후보이며, 실제 배포 전에 자산 증빙과 패키지 전체 정상 입력·오디오를 확인할 필요가 있다. [기존 출처 기록](EndingProductionReport.md) · [외부 에셋 크레딧](../../Saved/MVPCompletion/20261202T100332Z-phase2-final-credits-1080-ending-7.png)

Phase 2에서 지적된 선곡의 근거, 미리 듣기의 대표성, 결과에서 들리는 사람의 말은 실제 화면과 데이터에서 달라졌다. 이번 Phase에서는 10/10을 새로 매기지 않았다.
