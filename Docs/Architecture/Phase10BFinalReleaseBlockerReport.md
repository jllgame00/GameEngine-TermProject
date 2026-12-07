# RecordShop Phase 10B 출시 전 검증

Phase 10A 결과를 기준으로 작업했다. 기준 Git HEAD는 `f53d4e4`이며, Phase 10A의 미커밋 캐릭터 에셋과 문서는 보존했다. 기존 실측, VRAM 경고 화면 및 로그는 Phase 10A 증거 폴더에 남아 있다. [Phase 10A 보고서](Phase10ACharacterPolishReport.md) · [기존 측정 원본](../../Saved/Phase10A/PresentationEvidence/README.md)

## D 보행 접지

Production 매장의 같은 위치에서 D의 기존 `ABP_C04`를 구동하고 현재 포즈가 적용된 `SKM_C04`의 신발 정점을 바닥 Z 0.700036cm에 대조했다. 걸을 때 캡슐 Z는 97.15cm, Root는 약 1.15cm였다. Phase 10A에서 최대 7.67cm였던 관통을 새 측정에서 재현했다.

전진 시퀀스를 단독 재생하면 밑창이 바닥 아래 최대 1.60cm까지 내려갔다. 108cm/s에서 `A_C04_BS_Idle_Walk_Run`이 0cm/s의 Idle과 180cm/s의 Walk를 섞는 동안 관통이 7cm 이상으로 커졌다. 이때 Hips 위치와 신발의 위치가 달라졌고 Root와 캡슐은 그 높이를 유지했다. Retarget Asset에는 Hips의 `FloorConstraintWeight=0`과 Root 높이의 `CopyHeightFromSource`가 기록돼 있었다. 런타임의 기존 Foot IK 참조는 `CR_Mannequin_FootIK`이며 D 스켈레톤에는 매니퀸과 이름이 일치하는 `ik_foot_l`/`ik_foot_r`가 없다. 해당 상태에서 정상적인 접지 보정이 적용된다는 결과는 얻지 못했다. [기존 BlendSpace 덤프](../../Saved/Phase10B/blend-c04.t3d) · [Retarget 덤프](../../Saved/Phase10B/retarget-c04.t3d) · [단독 시퀀스·본 위치 실측](../../Saved/Phase10B/foot-before.json)

저장된 BlendSpace의 삼각형 데이터에서 180cm/s 보행 샘플이 정규화된 Y `0.5`에 있었지만 속도 범위는 0~600cm/s였다. UE의 런타임 입력 계산에서 180cm/s는 `0.3`이므로 전속 보행에서도 Idle이 섞일 수 있었다. D의 기존 BlendSpace에 90cm/s에서 같은 보행 시퀀스를 사용하는 행을 추가하고 Persona가 사용하는 UE의 `ResampleData()`로 샘플 삼각형을 재생성했다. 방향별 보행 애니메이션의 재생률은 90cm/s에서 0.30, 기존 180cm/s에서 0.60이다. 0cm/s Idle과 기존 전속 보행 및 Jog 샘플은 유지했다. 모델, Skeleton, Retarget Asset, Control Rig, Montage와 캡슐은 변경 대상에서 제외했다.

| 같은 30fps PIE 조건 | 표본 | Before 최대 관통 | After 최대 관통 |
| --- | ---: | ---: | ---: |
| Idle | 18 | 0.25cm | 0.25cm |
| 108cm/s 출발·보행 | 47 | 7.52cm | 2.02cm |
| 108cm/s 반복 보행 | 174 | 7.54cm | 2.01cm |
| 180cm/s 반복 보행 | 174 | 7.47cm | 2.10cm |

두 긴 측정에서 관통 최댓값은 각각 73.4%, 71.9% 감소했다. After의 최댓값은 출발 직후에 관측됐다. 짧은 보행 영상 구간에서 가장 낮은 밑창 정점이 바닥 위로 올라간 최대 높이는 0.66cm였다. 긴 측정의 해당 최댓값은 1.02cm였고, Idle 표본은 전후가 일치했다. 영상은 같은 Production 월드의 실제 D 메시와 AnimBP를 30fps로 구동한 47프레임이다. 테스트 이동 경로와 카메라는 고정했다. [Before 영상](../../Saved/Phase10B/Evidence/D-walk-before-720p.mp4) · [After 영상](../../Saved/Phase10B/Evidence/D-walk-after-720p.mp4) · [밑창 수치 CSV](../../Saved/Phase10B/Evidence/foot-contact.csv) · [원본 Before](../../Saved/Phase10B/sustained-before.json) · [원본 After](../../Saved/Phase10B/sustained-after.json)

## 오디오 출력

Phase 10A의 최종 1080p 전체 검증에는 `Audio Buffer Underrun` 경고가 8건 있었다. 이번에는 단일 D3D12 PIE의 동일 1080p Offline 캠페인을 진행하면서 WASAPI Process Loopback으로 해당 Unreal 프로세스와 자식 프로세스의 출력만 PCM으로 기록했다. 로그 UTC 시간과 캡처 패킷 QPC를 맞춰 음원이 재생 중인 구간과 장면 전환을 확인한다. CPU는 250ms, GPU는 500ms 간격으로 표본을 수집한다. [Microsoft의 프로세스 루프백 설명](https://learn.microsoft.com/en-us/samples/microsoft/windows-classic-samples/applicationloopbackaudio-sample/)

Windows Audio Mixer는 48kHz, 콜백당 1,024프레임으로 동작한다. UE 5.8.2의 `FAudioMixerPlatformInterface`는 프로젝트의 `AudioNumBuffersToEnqueue=1`에서도 로컬 출력 버퍼를 2개 이상 확보한다. Mixer는 출력 링 버퍼에서 샘플이 모자라면 부족분을 0으로 채우며, 기본 경고 간격은 10초다. 경고 건수, 실제 출력 파형에서 확인한 무음, 사람이 들었을 때 느끼는 정도는 각각 다른 지표다. [Epic Audio 버퍼 설명](https://dev.epicgames.com/documentation/unreal-engine/platform-audio-settings-in-unreal-engine)

수정 전 캠페인은 12 Cycle을 통과했으며 언더런 경고 2건과 해당 복구 로그의 콜백 부족 누계 5회를 기록했다. 두 경고 모두 경고 시점 약 52~55ms 후, 앞뒤로 소리가 있던 출력 파형이 거의 0으로 떨어졌다. C2 감상 중 39.91ms, F1 퇴장 이후 61.86ms였다. 이는 게임 프로세스의 실제 디지털 출력 단절이다. 스피커, 볼륨과 청취자에 따른 가청성은 따로 평가하지 않았다. 해당 순간에 인접한 시스템 CPU 표본은 37.6%와 28.4%, GPU는 45%와 35%였다. 이 표본에서 지속적인 장치 포화는 보이지 않았지만, 짧은 오디오 스레드 스케줄링 지연까지 배제할 수는 없다. [수정 전 로그와 전체 캠페인](../../Saved/Phase10B/audio-before.log) · [타임스탬프·파형 대조](../../Saved/Phase10B/audio-before-evidence.json) · [C2 실제 출력 WAV](../../Saved/Phase10B/Evidence/Audio-before-dropout-1.wav) · [F1 실제 출력 WAV](../../Saved/Phase10B/Evidence/Audio-before-dropout-2.wav)

LP SoundWave 12종을 조사했다. 모두 스테레오이며 로딩 정책은 `Inherited`, 코덱은 `Project Defined`, 품질은 80, 샘플레이트 품질은 `Max`였다. 해당 두 구간에서는 이미 게임 오디오가 출력 중이었고 로그에서 파일 로딩 실패, 스트리밍 청크 오류 또는 디코딩 실패를 찾지 못했다. 공개 로그로 개별 스트리밍 청크 대기 시간을 분리하지 못해 특정 로딩 경로의 기여도는 미확정이다. 큐 비교에는 같은 Phase 10A 복제본과 동일한 녹음 도구를 사용했다. Windows 출력 큐 설정만 실행 시점에 바꿨다. [SoundWave 속성 조사](../../Saved/Phase10B/inspect-audio.json)

| 단일 1080p 전체 캠페인 | Mixer 경고 | 마지막 부족 콜백 누계 | 경고에 일치한 출력 단절 | 최장 실측 단절 |
| --- | ---: | ---: | ---: | ---: |
| 기존 설정 1 | 2 | 5 | 2 | 61.86ms |
| 큐 3 | 5 | 73 | 5 | 189.57ms |
| 큐 4 | 1 | 1 | 1 | 19.95ms |
| D 보행 수정 + 프로젝트 설정으로 큐 4 재확인 | 2 | 4 | 2 | 61.86ms |
| 기존 설정 1 · 화면 캡처 제외 | 3 | 4 | 3 | 39.91ms |

각 조건은 12 Cycle 1회다. 큐 3에서 발생한 단절은 감상·퇴장 전후와 탐색 구간에 분포했다. 그중 한 번은 프레임 시간 181.66ms와 7ms 차이로 기록됐고, E1 감상에서도 화면 캡처 전후에 500ms 이상의 프레임 지연과 언더런을 관측했다. 화면 캡처 부하가 섞인 PIE이고, 횟수는 운영체제와 실행 시점의 영향을 받는다. [큐 3 로그와 파형 대조](../../Saved/Phase10B/audio-buffer3-evidence.json) · [큐 4 로그와 파형 대조](../../Saved/Phase10B/audio-buffer4-evidence.json)

큐 4의 첫 실험에서 관측된 개선은 재시험에서 유지되지 않았다. 프로젝트 설정으로 큐 4를 읽는 D 보행 수정 후보도 12 Cycle, Audio Handoff와 BGM 연속 재생 검사를 통과했지만 F1 감상과 퇴장 이후에 19.95ms와 61.86ms의 단절이 다시 발생했다. 큐 4는 로컬 링 용량을 2블록에서 4블록으로 늘려 최대 42.67ms에 해당하는 추가 버퍼를 사용한다. 안정적 이득이 확인되지 않아 `Config/DefaultEngine.ini`의 큐 설정을 기존 1로 복원했다. 48kHz·1,024프레임, 음원, 압축과 스트리밍 설정도 기존 값을 유지한다. [큐 4 비교 실행의 잔여 단절 WAV](../../Saved/Phase10B/Evidence/Audio-buffer4-dropout.wav) · [큐 4 반복 실측](../../Saved/Phase10B/audio-final-evidence.json) · [반복 캠페인 실행 원장](../../Saved/Phase10B/audio-final.json)

기존 큐 1의 동일 캠페인에서 스크린샷 요청만 제외해도 탐색으로 돌아갈 때 C2 39.91ms, B3 19.95ms, F1 19.95ms의 단절이 재현됐다. C2에서는 186.14ms 프레임 간격도 약 34ms 차이로 기록됐다. 그때 시스템 CPU는 27.6%, GPU는 6%였다. 영상 캡처는 재현에 필요하지 않았고, 로그가 입증한 직접 원인은 오디오 출력 링 버퍼 고갈이다. 개별 게임·오디오 스레드 대기나 OS·드라이버 지연 중 무엇이 고갈을 일으켰는지는 이 환경의 계측으로 분리하지 못했다. 다섯 캠페인 모두 12 Cycle과 Audio Handoff를 통과했다. D 보행 수정이 포함된 실행에서도 History 11건, Memory 5건, 추천 132조합, FinalStoryEvent 1회와 새 게임 초기화를 통과했다. [5회 비교 CSV](../../Saved/Phase10B/Evidence/audio-comparison.csv) · [화면 캡처 없는 엔진 로그](../../Saved/Phase10B/audio-no-screenshots.log) · [파형·시점 원장](../../Saved/Phase10B/audio-no-screenshots-evidence.json) · [C2 단절 WAV](../../Saved/Phase10B/Evidence/audio-no-screenshots-gap-1.wav)

## Clean Checkout과 팀 모듈 오류

UE 5.8.2 기준 Engine Changelist `56702186`, 호환 Build ID `55116800`을 사용한다. Phase 10A Clean Checkout에서 프로젝트 파일 생성은 엔진의 `Engine/Intermediate/ProjectFiles` 쓰기 중 실패했다. Development Editor의 UBT는 `%LOCALAPPDATA%/UnrealBuildTool/Trace.uba` 백업의 `FileSystem.MoveFile`에서 `UnauthorizedAccessException`으로 종료했다. 두 오류 모두 기존 Editor DLL 없이 시작한 검증 환경에서 발생했다. `-NoUBA`로도 UBT 진입 시점의 추적 파일 백업은 시도된다. [프로젝트 파일 생성 실패](../../Saved/Phase10A/clean-project-files-retry-output.txt) · [UBT 실패 스택](../../Saved/Phase10A/clean-final-build-direct-output.txt)

현재 명령 프로세스가 Windows 제한 토큰으로 실행되는 것도 확인했다. `%LOCALAPPDATA%/UnrealBuildTool`의 ACL은 Owner 계정에 Full Control을, Codex용 별도 그룹에 읽기·실행만 부여한다. 이 환경의 쓰기 제약과 이전 UBT 실패 경로가 일치한다. 일반 사용자 PowerShell의 빌드 결과는 별도 검증이 필요하다. [제한 토큰 확인](../../Saved/Phase10B/restricted-token.txt) · [실패 경로 ACL](../../Saved/Phase10B/execution-acl.txt)

Phase 10B BlendSpace를 포함한 Codex 복제본에서 Project Files와 Development Editor가 모두 `Log.BackupLogFile`의 `FileSystem.MoveFile`에서 종료 코드 `-532462766`으로 종료됐다. 기존 `Binaries`, `Intermediate`, `Saved`와 PCH는 복사하지 않았고 Editor DLL은 생성되지 않았다. 이후 **Owner Clean Build는 Phase 11에서 PASS**였다. 일반 PowerShell에서 Project Files 12.38초, Development Editor 88.61초, 새 PCH 포함 9/9, DLL과 Build ID 일치, Editor 기동, LFS 960개 누락 0건을 확인했다. [Codex 실패 상태](../../Saved/Phase10B/clean-result.json) · [Owner 성공 결과와 로그](Phase11FinalReleasePreparationReport.md)

팀원의 모듈 오류는 별도 조사 대상이다. Feature의 `RecordShop` C++ 모듈은 팀원 엔진을 대상으로 새로 빌드되어야 한다. 팀원 PC의 `.modules`, 실제 DLL, 오류 로그를 받아야 원인을 확정할 수 있다. **Team PC Validation은 PENDING**이다. 일반 Windows PowerShell에서 현재 작업 트리를 새 위치에 복제해 Project Files 생성, Development Editor 빌드, Build ID 확인, 메인 맵 기동까지 진행하는 명령은 실행 가이드에 추가했다. [팀원·Owner 실행 절차](RecordShopTeamSetup.md)

## 정확한 Phase 10B 커밋 대상

- `Content/RecordShop/Animation/Customers/Customer04/A_C04_BS_Idle_Walk_Run.uasset`
- `Docs/Architecture/Phase10BFinalReleaseBlockerReport.md`
- `Docs/Architecture/RecordShopTeamSetup.md`의 Owner 클린 빌드 절차. 이 가이드의 원본은 Phase 10A 작업 트리에서 이미 미추적 상태였다.

Phase 10A부터 남아 있던 나머지 7개 경로는 원래 수정 상태를 유지한다. 영상, WAV, 엔진 로그, 설치본 검증 스크립트와 복제본은 `Saved/Phase10B` 안에 있다. [D 에셋 해시](../../Saved/Phase10B/Evidence/asset-change.json)

## 남은 출시 차단 항목

- 단일 Unreal에서 화면 캡처를 제외해도 실제 출력 단절이 재현됐다. 시험한 버퍼 설정에는 안정적인 해결 효과가 없었고, 최종 실행 파일과 실제 팀원 PC의 오디오 재검증은 남아 있다.
- Phase 11에서 Owner가 일반 Windows PowerShell의 Clean Build와 Editor 메인 맵·PIE를 확인했다. 다른 팀원의 PC 검증과 최종 Windows Shipping 실행 파일 검증은 남아 있다.
- D의 출발 직후 일부 프레임에는 최대 2.10cm의 관통이 남아 있다. 정지 자세와 기존 모델은 보존했다.

실제 EXAONE 호출, Shipping Packaging, Git 스테이징·커밋·푸시는 수행하지 않았다.
