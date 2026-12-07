Customer05 — Man_in_Suit_BrimHairOnlyV4 (최종 기준 V4)

Unrigged/ : 승인된 V4 OBJ와 상대 경로 MTL. OBJ 좌표는 cm, Y-up / -Z-front.
Textures/ : V4의 BaseColor, Normal, Roughness, Metallic 2K 4장.
Rigged/Man_in_Suit_BrimV3.fbx : 사용자가 Mixamo Auto-Rig한 V3 원본. 현재 외형의 최종 모델이 아니라 리깅 출처로 보존한다.
SKM_C05_Root.fbx : V4 메시·UV·텍스처 + 기존 C05 리깅의 UE 재임포트용 파일. Import Scale 1.

V4에 대한 새 Mixamo Auto-Rig는 수행하지 않았다. V3와 위치가 같은 정점 47,583개는 원래 Weight를 보존했고, 달라진 머리 정점 1,769개에는 주변 Head/Neck Weight를 보간했다. 얼굴·신체·의상 및 기존 33개 Mixamo 변형 본과 기준 자세는 유지했다. 프로젝트 규약의 지면 Root를 포함하면 34본이다.
기존 SKEL_C05와 IK_C05 / RTG_C01_C05, ABP_C05, 몽타주를 재사용한다. Root=Animation, Hips=AnimationScaled, 나머지=Skeleton.

향후 Mixamo에서 다시 리깅할 경우 V4 OBJ를 단독 업로드한다. ZIP은 사용하지 않는다.
같은 캐릭터로 With Skin / FBX Binary, 30fps, 키프레임 감축 없음 기준으로 다운로드한다. 캐릭터를 바꿔 다른 크기의 Skeleton으로 애니메이션을 받지 않는다.
Blender 미터 씬에서 OBJ 확인 Import Scale은 0.01이며 총높이는 모자 포함 약183.13cm(인체 목표178cm)이다. Import Scale로 중복 확대하지 않는다.
UE 재임포트는 SKM_C05_Root.fbx, Scale 1, 기존 SKEL_C05를 사용하고 Reference Pose를 임의 갱신하지 않는다.
BaseColor는 sRGB, Normal은 Normalmap 압축 및 기존 C05와 같은 Green 반전, Roughness/Metallic은 데이터/R 채널로 연결한다. MTL의 자동 PBR 해석에 의존하지 않는다.

원본 V4 BLEND와 이전 모델·리깅 FBX는 보존했다. 교체 전 프로젝트 C05도 저장소 외부에 백업했다. Mixamo 업로드용 ZIP·외부 보고서·제작 스크립트는 Git에 추가하지 않는다. 대표 미리보기는 ../Previews/에 보존한다.

2026-12-07 이마 셰이딩 보정: SKM_C05_Root.fbx에는 앞면 이마 패치 400코너의 커스텀 노멀 보정이 포함된다. 형상·UV·Weight·PBR은 유지했다. C05 BP의 Cast Inset Shadow를 사용하며, 조명의 Shadow Bias가 크면 챙 그림자가 이마에서 떨어져 보일 수 있다. Unrigged/의 V4 OBJ는 승인된 리깅 전 원본으로 보존하며 현재 재임포트 기준은 위 FBX다.
