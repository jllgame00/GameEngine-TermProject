Additional Customers — source assets and previews

게임용 에셋: Content/RecordShop/Characters/Customers/Customer04~06 및 Animation/Customers/Customer04~06.
검수 맵: /Game/RecordShop/Dev/Jeongeun/AdditionalCustomersReview/L_AdditionalCustomerReview
입장·응대·퇴장은 기존 BP_Customer의 공통 흐름을 상속한다. 본편 방문 일정과 GameFlow는 이 변경에서 수정하지 않았다.

파일 구성
- Customer04~06/Rigged/: Mixamo 원본 리깅 FBX. 리깅 출처를 보존한다.
- Customer04~06/SKM_C0x_Root.fbx: 기존 UE Skeleton·에셋의 재임포트 기준. Import Scale 1.
- Customer04~06/Unrigged/: 승인된 OBJ/MTL. Textures/의 전체 PBR을 함께 유지한다.
- Unrigged/<캐릭터>.zip: 추가7종의 보관·전달용 패키지. OBJ/MTL, Textures/4PBR, README.txt를 포함한다.
- Previews/: 캐릭터10종의 대표 렌더링. C04~06은 현재 UE 모델, 나머지7종은 수정 완료 모델의 기존 Blender 렌더링이다.
- ZIP은 Mixamo 직접 업로드용이 아니다. 먼저 폴더 구조 그대로 압축 해제한 뒤 OBJ를 단독 업로드한다.
- 압축 전 자료와 기존 수정본은 저장소 외부에 보존했다. 저장소에는7종의 압축본과 풀린 사본을 중복 추가하지 않는다.

캐릭터 / 목표 인체 신장 / 모델 총높이 / 리깅 상태 / 미리보기
Agent / 185.0cm / 185.00cm / C04 리깅 완료 / 최신 사용자 교체 모델 / Previews/Agent.png
Man_in_Suit / 178.0cm / 183.13cm / C05 V4 메시 + 기존 리그 / Rigged V3는 출처 / Previews/Man_in_Suit.png
Motorcycle_Rider / 180.0cm / 182.74cm / C06 HandsV3 리깅 완료 / Previews/Motorcycle_Rider.png
Elderly_man / 169.0cm / 169.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Elderly_man.jpg
Girl / 163.0cm / 163.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Girl.jpg
Male_Explorer / 183.0cm / 183.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Male_Explorer.jpg
Student / 176.0cm / 176.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Student.jpg
Woman / 168.0cm / 168.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Woman.jpg
Woman_in_tracksuit / 170.0cm / 170.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Woman_in_tracksuit.jpg
Worker_Character / 175.0cm / 175.00cm / 미리깅: 추후 OBJ Auto-Rig / Previews/Worker_Character.jpg

재임포트 및 Mixamo 사용 안내
1. 보관 ZIP은 먼저 압축 해제한다. OBJ의 mtllib와 MTL의 Textures 상대 경로를 유지한다.
2. OBJ 좌표 단위는 cm, Y-up/-Z-front다. Blender 미터 씬에서 확인할 경우 Import Scale 0.01이며, 모델 자체를 중복 확대하지 않는다.
3. Mixamo에는 OBJ를 단독 업로드하고 Auto-Rig한다. FBX Binary / With Skin / 30fps / Keyframe Reduction 없음 기준으로 다운로드한다.
4. 애니메이션은 같은 정상 크기의 Mixamo 캐릭터로 다운로드한다. 다른 캐릭터 Skeleton의 크기를 Import Scale로 강제 보정하지 않는다.
5. 신규 체형에 SKEL_C01을 이름만 보고 공유하지 않는다. 별도 Skeleton과 기존 C01 기반 IK Retargeter 제작 방식을 따른다.
6. UE 기준 Root=Animation, Hips=AnimationScaled, 그 외=Skeleton. 기존 공용 Skeleton·Reference Pose를 임의 갱신하지 않는다.
7. BaseColor=sRGB, Normal=Normalmap/데이터(기존 에셋의 Green 반전 확인), Roughness/Metallic=데이터/R 채널. MTL만으로 UE PBR 설정을 대신하지 않는다.
8. Root/Hips 방향·크기, 어깨·손·의상 및 Idle/Walk/Reaction 변형을 확인한다. C05/C06 원본은33본이므로 손가락 개별 표현에 제한이 있다.

C05의 현재 재임포트 기준은 V4 메시와 이마 커스텀 노멀 보정이 적용된 SKM_C05_Root.fbx다. Rigged/Man_in_Suit_BrimV3.fbx로 덮어쓰지 않는다.
PBR·OBJ·보관 ZIP은 LFS로 관리하며, 새 클론에서 Git LFS 설치 후 git lfs pull을 실행한다. 대표 미리보기와 안내문은 일반 Git으로 관리한다.
외부 HTML 보고서·분석 도구·로그·캐시·임시 렌더링은 이 폴더에 포함하지 않는다.
