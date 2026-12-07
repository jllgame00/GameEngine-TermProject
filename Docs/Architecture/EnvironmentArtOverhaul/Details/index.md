# 재킷 액자와 레코드 가게 소품

블렌더에서 만든 네 소품을 Unreal Engine 5.8의 정적 메시로 임포트했다. 아래 확대 사진은 재질과 제작 디테일을 볼 수 있는 블렌더 스튜디오 렌더다. Unreal에서는 저장된 네 메시를 새 에디터 세션에서 다시 열어 실제 치수·재질·접선·충돌을 확인했다. [Unreal 자산 실측](unreal-assets.json) · [원본 및 패키지 SHA-256](manifest.json)

![왼쪽 위부터 재킷 액자, 재입고 음반 상자, 턴테이블 관리 트레이, 청음 스툴](gallery.jpg)

| 소품 | 제작 디테일 | Unreal 크기 X×Y×Z (cm) | 삼각형 / 재질 섹션 | 확대 |
| --- | --- | --- | ---: | --- |
| 재킷 액자 `SM_JacketFrame` | 사선 이음 호두나무 몰딩, 얇은 황동선, 경사진 매트 안쪽에 원본 재킷을 끼웠다. 기본 그림은 《마주 놓은 의자》다. | 41.60 × 2.36 × 41.60 | 230 / 2 | [PNG](Views/SM_JacketFrame.png) |
| 재고 상자 `SM_RecordStockCrate` | 손잡이를 뚫은 목재 슬랫, 앞판 접합부, 재입고 표찰, 두 구분판을 만들었다. 서로 기대어 선 재킷 열두 장에 게임 음반의 원화를 한 장씩 매핑했다. | 39.10 × 39.17 × 34.71 | 4,218 / 2 | [PNG](Views/SM_RecordStockCrate.png) |
| 관리 트레이 `SM_RecordCareTray` | 접힌 천과 솔기, 촘촘한 탄소 섬유 브러시, 스타일러스용 작은 솔, 마개에 세로 홈이 있는 세정제 병을 테두리가 둥근 나무 쟁반에 놓았다. | 33.50 × 16.70 × 10.34 | 5,784 / 1 | [PNG](Views/SM_RecordCareTray.png) |
| 청음 스툴 `SM_ListeningStool` | 오목한 좌판, 선반으로 깎아 굵기를 달리한 네 다리, 고리형 발받침과 황동 발굽을 만들었다. 기존 바 좌석 높이에 맞췄다. | 40.90 × 40.90 × 64.61 | 7,632 / 1 | [PNG](Views/SM_ListeningStool.png) |

## 배치와 교체

네 메시의 Unreal 폴더는 `/Game/RecordShop/Art/Environment/ShopDetails/`다. 액자는 벽에 닿는 뒷면 중앙이 원점이고 앞면 법선은 로컬 `+Y`다. `CoverArtwork` 슬롯(인덱스 1)에 기존 `M_Shelf_RS001_Cover`부터 `M_Shelf_RS012_Cover`까지 지정할 수 있다. 나머지 세 소품의 원점은 바닥 또는 카운터와 닿는 면의 중앙이다. 상자의 표찰도 로컬 `+Y`를 향한다.

후보 맵의 오른쪽 벽에는 `RS002`, `RS006`, 뒤쪽 벽에는 `RS009`, `RS012`, `RS010`을 배치했다. 카운터 위 트레이의 원점은 `(-83, 412, 90)`, 바닥의 재고 상자는 `(383, -102, 0)`이다. 두 스툴은 `(-40, 290, 0)`과 `(230, 290, 0)`에 놓였다. 해당 장식 컴포넌트는 기존 이동·좌석 충돌을 사용한다. 메시 자체에는 상자에 단순 박스 하나, 스툴에 26방향 볼록 충돌체 하나가 있다. [후보 맵의 9개 배치 기록](candidate-placements.json)

기존 맵은 바닥에 `M_Shop_Walnut`, 측면·뒤 벽에 `M_Shop_Teal`, 천장에 `M_Shop_Plaster`를 사용했다. 기존 콘텐츠에는 `Cigar_room`의 텍스처 선반 메시 2종과 작동하는 턴테이블의 독립 메시 4개가 있었다. 기존 벽 액자 세 점은 단색 슬리브였고, 바 스툴과 펜던트 갓은 엔진의 원기둥·원뿔 조합이었다. [기존 환경 실측](baseline-inventory.json)

## 재질과 검증

`M_DetailSurfaces`는 목재 결·종이·금속·직물 표면을 하나의 1024² 베이스 컬러, 노멀, ORM 세트로 표현한다. 상자의 2048² 표지는 열두 원화에서 각각 496² 픽셀을 뽑고 가장자리를 8픽셀씩 확장했다. 액자에는 원래의 1024² 개별 표지 재질을 그대로 쓴다. 표찰 글씨는 프로젝트에 포함된 나눔고딕이다. [12장 원본과 해시](sleeve-provenance.json) · [폰트 고지](../../../../Content/RecordShop/Licenses/NanumGothic_OFL_Full.txt)

네 메시 합계는 **17,864개 삼각형, 재질 섹션 6개**다. Unreal 렌더 데이터에서 모델마다 UV 채널 두 개와 라이트맵 채널 1을 확인했다. 저장된 메시의 런타임 CPU 접근은 꺼져 있다. 원본 지오메트리·UV의 면적이 0인 삼각형과 Unreal에서 길이가 0인 접선은 모두 0개였다. 새 패키지 열 개는 합계 3,893,585바이트다. 두 에디터 실행은 종료 코드 0이었고 동일한 패키지 해시와 형상 수치를 돌려줬다. [블렌더 삼각형 검사](blender-geometry.json) · [실행·파일 원장](manifest.json)

편집용 블렌드 파일에는 네 메시와 표지·표면 이미지가 들어 있다. 최종 Production에 같은 열 개 패키지를 반영했다. [편집용 블렌드](../../../../ArtSource/Environment/Phase8C/Details/Source/RecordShopDetails.blend) · [텍스처 원본](../../../../ArtSource/Environment/Phase8C/Details/Textures/) · [Unreal 패키지](../../../../Content/RecordShop/Art/Environment/ShopDetails/)
