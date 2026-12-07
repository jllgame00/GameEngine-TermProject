# Phase 9D — HW10 롤백과 턴테이블 Top View 복원

Owner Visual Approval **PENDING**

## HW10 롤백

- HW10 작업 시작 직전 기준점 `fba79d3f00b53324b3c076c55e0fd00d577456e7`.
- 작업 브랜치 `feature/final-game-completion`. 이후 Production 배포 수정 `a87f9cabd95a219d4e20f6319fb6e51f452ad0d2`의 Cloudflare 429 재시도 및 운영 지표 변경을 보존했다.
- `Scripts/LLM/backend.py`, `Scripts/LLM/test_backend.py`, `Source/RecordShop/RecordShop.Build.cs`, `RecordShopNpcReaction.cpp/.h`를 기준 구현으로 복원했다. `InspectRecord`, `SelectedRecord`, 전용 프롬프트와 Allowlist, 토큰·Timeout 설정, AIController/Brain 연동과 빌드 의존성이 제거됐다.
- `BT_CustomerLLM`, `BB_CustomerLLM`, `RecordShopInspectRecord.cpp/.h`, `Invoke-HW10Retest.ps1`, `validate_hw10_inspect_record.py`, HW10 구현 보고서를 작업 트리에서 제거했다. 테스트 원장과 시험 기록은 기존 위치에 보존했다. `Saved/HW10`의 원장과 Live 기록 17개를 백업과 SHA-256으로 대조했다.
- 5일 / 6명 / 정규 방문 11회, 재방문 기억, 반응 애니메이션, Phase 8 환경·UI, LP 12종·음원, 참가자 런처, HTTPS 배포와 11회/220회 호출 예산을 담당하는 Production 파일은 기존 Git 내용과 일치한다. Shipping 아카이브를 보존했다.

### 백업과 복원

외부 백업은 `%TEMP%\RecordShop-HW10-Backup-a87f9ca`에 있다. `manifest.json`에 구현·검증 자료 849개의 개별 SHA-256과 복원 대상 경로가 있다. `working-tree/`에는 전체 C++·Python·PowerShell 파일과 실제 BT·Blackboard Unreal 바이너리가 있고, `evidence/Saved/`에는 검증 기록과 `Saved/HW10/Submission`에 있던 자동 녹화본·한 줄 설명이 있다. Owner가 직접 제출한 영상과 스크린샷은 원래 위치에 두었다.

과제 구현을 복원하려면 별도 체크아웃을 `a87f9cabd95a219d4e20f6319fb6e51f452ad0d2` 기준으로 준비한다. `RESTORE.txt`의 명령대로 `HW10-tracked.patch`에 `git apply --check`와 `git apply`를 적용한 뒤, 매니페스트의 `untracked` 7개 경로를 `working-tree/`에서 복사한다. 기존 원장은 기록으로 보관한다. 현재 Production 트리에서 패치 적용 가능 여부를 검사했다.

## 턴테이블 카메라

`ed62149`의 바로 전 커밋 `6e15058e41f4d2fa8f10ba6ccbc275d5886084ef`의 `BP_Turntable` Git LFS 원본을 Unreal에서 역직렬화해 카메라 값을 읽었다. 같은 표준 조작 자세에서 세 구도를 비교했다. 원본은 기기가 중앙에 오지만 머리가 화면 하단에 걸쳤다. Quarter View는 기기가 왼쪽으로 치우치고 바닥이 넓게 나왔다. 복원본은 원본의 Pitch·Yaw를 살리고 카메라를 기기 쪽으로 옮긴 뒤 FOV를 넓혀 조작부를 프레임에 담았다.

| 화면 | 상대 위치 X, Y, Z (cm) | Pitch / Yaw / Roll (°) | FOV (°) |
| --- | --- | --- | --- |
| Phase 7 이전 Top View | 0, −100, 119 | −43.23 / 90 / 0 | 62 |
| Quarter View | 150, −103, 102 | −26.47 / 155.61 / 0 | 60 |
| 복원한 Top View | 0, −74, 94 | −43.23 / 90 / 0 | 75 |
| 기존 RPM Closeup | 16, −59, 76 | −53.83 / 63.43 / 0 | 44 |

`PhysicalCamera`의 Transform과 FOV만 변경했다. 저장·재로드 전후 Blueprint 그래프 해시, 컴포넌트 목록과 RPM 카메라 값을 대조했다. 카메라 전환, 배치·재생 로직, 손 애니메이션, RPM 입력 감도는 기존 그래프를 사용한다. 머리 메시, 본 가시성과 전역 Near Clip 설정을 유지했다.

## 검증

- Development Editor C++ 컴파일·링크·타깃 메타데이터 작성 성공. Unreal Build Accelerator 실행 오류가 발생해 동일 UBT 빌드 작업을 직접 실행했다. 로그 `Saved/Phase9D/editor-build.log`.
- 디스크 재로드 후 `BP_Turntable`, `BP_GameFlowManager`, `BP_Customer` 컴파일 성공. 제거한 BT·Blackboard의 패키지와 Asset Registry 참조가 없음을 확인했다. 결과 `Saved/Phase9D/camera-reload.json`.
- Backend 테스트 32개 통과. 반응·HTTP 테스트 28개, 5일 카탈로그 2개, 호출 예산 2개를 실행했다. 기존 Production HTTPS 배포 코드는 Git 기준점과 일치한다.
- `1280×720` Offline PIE에서 튜토리얼과 A의 첫 방문을 진행했다. 덮개, LP 배치, RPM, 톤암, 재생, 감상 카메라, Result, 고객 퇴장과 기존 Fallback을 확인했다. 조작 중 455개 프레임을 검사했고, 이 중 373개에서 조작 몽타주가 재생 중이었다. 머리 영역의 카메라 진입 또는 화면 내 Near Clip 교차는 0건이다. [720p 실행 결과](../../Saved/Phase9D/verified720.json)
- `1920×1080` 로컬 Mock PIE에서 같은 두 경로를 완료했다. A의 첫 방문에서 `/v2/npc-reaction`이 반환한 `Nod → Player`와 생성 대사를 Result에 적용했다. 두 해상도에서 LP 재생, 턴테이블 인트로 후 고객 감상 카메라 전환, Result에서 매장 BGM 복귀를 확인했다. 1080p의 592개 프레임 중 509개에서 조작 몽타주가 재생됐고 머리 클리핑은 0건이었다. 두 실행에 `Accessed None` 및 Blueprint Runtime Error가 없었다. [1080p 실행 결과](../../Saved/Phase9D/verified1080.json)
- 두 해상도에서 실제 컴포넌트 커서 트레이스와 버튼 이벤트로 다섯 조작을 진행했다. RPM 테스트는 뷰포트 커서를 좌·중·우로 움직여 기존 Blueprint의 미리보기 각도와 놓았을 때의 33/45 RPM 선택을 확인했다. Windows 마우스 누름 전달은 자동화 세션에서 확인할 수 없어 물리 마우스 조작감은 Owner 시각 승인 때 확인할 항목이다.

## 1080p 스크린샷

- 같은 자세에서 비교한 세 구도. [비교 이미지](../../Saved/Phase9D/camera-comparison-1080p.png) · [원본 Top View](../../Saved/Phase9D/verified1080-comparison-original.png) · [Quarter View](../../Saved/Phase9D/verified1080-comparison-quarter.png) · [복원한 Top View](../../Saved/Phase9D/verified1080-comparison-restored.png)
- A의 첫 방문 조작 및 감상 전환. [단계별 모음](../../Saved/Phase9D/turntable-sequence-1080p.png) · [덮개](../../Saved/Phase9D/verified1080-A1-physical-0-Lid-motion.png) · [LP 배치](../../Saved/Phase9D/verified1080-A1-physical-1-Base-motion.png) · [RPM](../../Saved/Phase9D/verified1080-A1-physical-2-RPMKnob.png) · [톤암](../../Saved/Phase9D/verified1080-A1-physical-3-Tonearm-motion.png) · [재생 버튼](../../Saved/Phase9D/verified1080-A1-physical-4-PlaySwitch.png) · [재생 시작](../../Saved/Phase9D/verified1080-A1-platter-intro.png) · [감상 카메라](../../Saved/Phase9D/verified1080-A1-customer-listening.png)

실제 EXAONE 호출은 0회다. 플레이 검증 범위는 튜토리얼과 A의 첫 방문이다. 기존 HTTPS 배포 보존은 코드·설정을 대조해 확인했다.

## 커밋 대상 파일

- `Content/RecordShop/Interaction/Actors/BP_Turntable.uasset`
- `Scripts/Unreal/install_physical_turntable.py`
- `Scripts/Unreal/physical_turntable_validation.py`
- `Docs/Architecture/Phase9DTurntableRestorationReport.md`
