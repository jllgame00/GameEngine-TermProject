# Phase 8C 환경 제작 원본

Unreal에 납품한 정적 메시 14개의 Blender 5.2.1 편집 원본과 텍스처가 있다. 맵과 패키지 경로는 [Production 변경 원장](../../../Docs/Architecture/EnvironmentArtOverhaul/production-changes.json)에 있다.

| 세트 | 편집용 Blender | 원본 텍스처와 제작 |
| --- | --- | --- |
| 건축·청음·휴식 | [RecordShop_Architecture.blend](Architecture/Export/RecordShop_Architecture.blend) | [바닥 표면](Architecture/make_surfaces.py), [메시와 FBX](Architecture/make_architecture.py), [Unreal 임포트](Architecture/import_architecture.py) |
| LP 진열장과 청음대 | [LP 진열장](Furniture/Sources/SM_8C_LPFlipIsland.blend), [청음대](Furniture/Sources/SM_8C_ListeningCounter.blend) | [월넛과 재킷](Furniture/make_finishes.py), [메시와 FBX](Furniture/cabinets.py), [Unreal 임포트](Furniture/import_native.py) |
| 재킷 액자와 소품 | [RecordShopDetails.blend](Details/Source/RecordShopDetails.blend) | [표면 아틀라스](Details/Source/texture_sources.py), [메시와 FBX](Details/Source/build_details.py), [Unreal 임포트](Details/Source/import_details.py) |

작업 복사본에서 Blender의 File → Export → FBX로 메시를 편집하고 내보낼 수 있다. 납품 버전의 합성·임포트를 재현할 때는 프로젝트 폴더 구조를 보전한다. 위 메시 제작 스크립트는 Blender `--background --python`으로 실행하며 `Architecture/Export`, `Furniture/Sources`, `Details/FBX`에 각각 FBX를 쓴다. 소품을 다시 만들 때 먼저 `Details/FBX` 폴더를 만든다. 생성된 텍스처와 Blender 원본을 함께 보존했으므로 형상만 편집할 때 텍스처를 재생성할 필요는 없다.

Unreal 설치 스크립트는 별도 프로젝트에서 실행하도록 확인한다. 건축 작업은 상위 폴더가 `Phase8C`인 작업 프로젝트를 `PHASE8C_PROJECT`로 지정하고 `MVP_RESULT`에 검증 JSON 경로를 준다. 가구와 소품 스크립트에는 각각 원본 옆의 `Project`에 동일한 검증용 프로젝트를 준비한다. 소품 임포트에는 `DETAIL_OUT`으로 결과 경로를 지정한다. 메인 맵에 적용하는 스크립트는 [Scripts/Unreal](../../../Scripts/Unreal/)의 `phase8c_*` 4개다. 출입문 Blueprint와 레벨 배치를 먼저 생성하고, 마지막에 네이티브 탐색 데이터를 빌드한다.

음반 표지는 기존 팀 원화다. 호두나무 표면의 `Furniture/Reference/T_bar_shelf_tile_bar_shelf_tile_BaseColor.tga`는 기존 Cigar Room 에셋에서 내보낸 Base Color이며, 새 나이테와 도관의 질감과 합성했다. 가게에 있던 Cigar Room 선반도 유지했다. [CC BY 4.0 원저작자 고지](../../../Content/RecordShop/Licenses/ThirdParty_Credits.txt)
