# Phase 8D 환경 제작 원본

보조 가구와 창호를 Blender 5.2.1에서 제작했다. [편집용 Blender](Export/RecordShop_FinalDetails.blend)에는 러그, 매트, 스탠드, 종, 창틀, 어닝, 화분, 잡지의 원형이 들어 있다. FBX와 표면 PNG는 Unreal 임포트에 사용한 버전이다. 목재 판재, 진열대, 카운터, 벤치, 턴테이블과 오디오 기기는 Phase 8C 자산을 참조한다.

Blender의 백그라운드 모드에서 [부속 형상 스크립트](build_details.py)를 실행해 FBX를 재생성할 수 있다. [표면 생성 스크립트](paint_surfaces.py)는 Python, Pillow, NumPy와 Windows에서 사용할 수 있는 Georgia를 사용해 기존 PNG를 재생성한다. 프로젝트에 들어가는 것은 잡지의 평면 이미지다.

[환경 임포트와 배치](../../../Scripts/Unreal/phase8d_polish_shop.py) 및 [위젯 폴리시](../../../Scripts/Unreal/phase8d_polish_dialogue.py)는 별도 Phase8D 검증 프로젝트에만 적용되도록 경로를 확인한다. [최종 변경 위치와 해시](../../../Docs/Architecture/FinalArtPolish/production-changes.json)
