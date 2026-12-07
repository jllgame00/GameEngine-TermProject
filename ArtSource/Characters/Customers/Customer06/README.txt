Motorcycle_Rider — Motorcycle_Rider_HandsV3
전체 높이 182.74cm / 제작 인체 목표 180cm
상태: Mixamo 리깅 완료 — 원본은 Rigged/, 프로젝트 재임포트는 SKM_C06_Root.fbx
리깅 전 OBJ: Unrigged/Motorcycle_Rider_HandsV3.obj
PBR: Textures/의 BaseColor, Normal, Roughness, Metallic. 추가 RM은 보존만 하며 채널 의미를 추정해 연결하지 않는다.

팀원 작업 절차
1. ZIP은 사용하지 않는다. 위 OBJ를 Mixamo에 직접 업로드해 Auto-Rig한다.
   OBJ 단독 업로드 화면에서 텍스처가 보이지 않아도 원본 UV와 별도 PBR 자료를 보존한다.
2. OBJ 숫자는 cm, Y-up/-Z-forward다. Blender 미터 씬의 확인용 Import Scale은 0.01이다.
   Mixamo 리깅 전에 키가 수치상 약 182.74cm인지 확인하고 중복 확대하지 않는다.
3. 기준 모델은 T-Pose/기준 자세, FBX Binary / With Skin으로 내려받고 Rigged/에 보존한다.
   애니메이션은 같은 Mixamo 캐릭터를 선택해 30fps, 키프레임 감축 없음 기준으로 다운로드한다.
   다른 크기의 캐릭터로 받은 애니메이션을 강제로 Import Scale로 확대해 맞추지 않는다.
4. 기존 C02/C03 제작 방식은 Mixamo 원본 보존 후 별도 복사본에서 이름 접두사를 정리하고 지면 Root를 추가한 cm FBX를 만든다.
   UE Skeletal Mesh Import Scale 1, 장면 단위 변환 사용. 체형이 다른 모델에 SKEL_C01을 이름만 보고 공유하지 않는다.
   Skeleton Tree Translation Retargeting은 Root=Animation, Hips=AnimationScaled, 나머지=Skeleton이다.
   별도 Skeleton과 IK Rig/IK Retargeter로 C01 공용 애니메이션을 변환한다.
5. BaseColor는 sRGB, Normal은 Normalmap 압축/데이터, Roughness와 Metallic은 데이터/R 채널로 연결한다.
   Tripo/Blender 계열 Normal은 기존 C02/C03처럼 UE 텍스처에서 Green Channel 반전을 확인한다.
   MTL과 Textures 상대 경로를 유지한다. UE 자동 MTL 해석만으로 PBR 설정이 완성됐다고 판단하지 않는다.
6. 리깅 후 본 Scale, Root/Hips 방향, 어깨·손·다리 및 의상 변형, Idle↔Walk와 Montage 전환을 확인한다.

원본 작업 폴더와 수정본은 외부에 보존했다. 이 폴더에 Mixamo 업로드 ZIP, 분석 스크립트, 개별 검증 이미지나 로그는 포함하지 않는다. 대표 미리보기는 ../Previews/에 보존한다.
