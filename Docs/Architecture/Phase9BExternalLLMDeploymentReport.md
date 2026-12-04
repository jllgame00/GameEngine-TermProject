# RecordShop Phase 9B — 외부 LLM 플레이테스트 준비

Phase 9A 기준은 `feature/final-game-completion`의 `7b9a216`이다. 5일·11회 정규 방문 카탈로그를 사용했고 E/H/J는 임시 슬롯이다. 환경·UI·게임 실행 로직 수정 및 Shipping 패키징은 수행하지 않았다.

| 판정 | 상태 |
| --- | --- |
| Backend Deployment Readiness | **PASS · Mock**. 기존 Phase 6B 백엔드, 루프백 Nginx, 영속 원장 및 운영자 시작·상태·종료 동작 확인. |
| HTTPS Transport Validation | **PASS · 공개 Mock**. 실제 Quick Tunnel에서 TLS 인증서·호스트 검증과 v2 요청을 확인하고 시험 후 종료. |
| Tester Launcher Readiness | **PASS · 런처**. 실행 파일에 URL과 입력 코드가 전달되고 서버 시크릿이 상속되지 않음을 대역 EXE로 확인. 5일 Shipping 빌드를 이용한 최종 실행은 **PENDING**. |
| Concurrent Request Handling | **PASS · 제한 동작**. 20명 동시 출발 시 Fallback이 발생하므로 분산 시작이 필요하다. 결과는 아래 표에 기록했다. |
| Provider Permission | **PENDING**. 제3자 플레이테스트 사용을 허용하는 공급자 확인이 필요하다. |
| External Live Readiness | **NOT READY**. 공급자 승인, 할당량·만료일 확인과 최종 빌드의 실제 외부 Live 실행이 남았다. |

## 배포 구성과 설치

Windows 운영 PC → `127.0.0.1:8765`의 Python 백엔드 → `127.0.0.1:8766`의 Nginx → Cloudflare Quick Tunnel → Unreal 클라이언트. 공개 주소는 현재 세션의 `https://<호스트>.trycloudflare.com/v2/npc-reaction`이다. 외부 수신 포트 개방, 유료 서버, 도메인 구매 없이 시험했다.

운영 PC에 Python 3.10 이상, Nginx Windows 바이너리와 cloudflared가 필요하다. 작업 환경에는 공식 배포에서 받은 Nginx 1.31.10과 cloudflared 2026.12.0을 `Saved/Phase9B/tools`에 두었다. cloudflared 바이너리는 공식 릴리스의 SHA-256과 대조했다. 다른 PC에서는 공식 Windows 다운로드를 풀어 같은 경로에 두거나 PATH에 등록한다. [Nginx Windows](https://nginx.org/en/docs/windows.html) · [Cloudflare 설치](https://developers.cloudflare.com/tunnel/downloads/) · [Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

프록시는 정확한 v2 POST 한 경로만 전달한다. 본문은 1 KiB, 헤더·본문 읽기는 3초, 백엔드 연결은 1초, 전달은 3초, 응답 읽기는 41초다. 처리 중인 프록시 연결은 20개, Nginx 워커 연결은 64개로 한정한다. Origin은 루프백이며 Bearer 인증은 기존 백엔드가 수행한다. 프록시의 업스트림 재시도를 끄고 리디렉션 응답을 차단한다. 프록시 로그에는 HTTP 상태와 소요 시간만 기록한다.

## 운영자 실행

저장소 루트에서 실행한다. 첫 명령은 포그라운드 운영 세션이다. 상태와 종료 명령은 별도 PowerShell에서 실행한다.

```powershell
# Mock 환경에서 로컬만 사용할 때는 -Public을 생략한다.
.\Scripts\LLM\Start-RecordShopPlaytest.ps1 -Mode Mock -Public
.\Scripts\LLM\Start-RecordShopPlaytest.ps1 -Action Status -Mode Mock
.\Scripts\LLM\Start-RecordShopPlaytest.ps1 -Action CopyInvite -Mode Mock -Participant 1
.\Scripts\LLM\Start-RecordShopPlaytest.ps1 -Action Stop -Mode Mock
```

첫 실행에서 운영 모드별로 20개의 독립 256비트 난수 코드를 생성해 운영자 계정의 Windows DPAPI로 암호화한다. `CopyInvite`는 지정한 참가자 코드 하나만 클립보드에 복사한다. 개인에게 비공개로 전달하고 전달 후 클립보드를 비운다. 프로세스 재시작 시 같은 모드의 원장과 코드 저장소를 사용한다. 원장은 호출을 승인한 시점에 기록하므로 늦게 도착하거나 전송이 끊긴 호출도 예산을 사용한다.

플레이테스트 프로필은 코드별 11회, 세션별 11회, 원장 전체 220회로 제한한다. 동일 세션·방문 중복을 거절하며 기존 전역 초당 1회·분당 20회, 워커 4개, 요청 크기 제한을 유지한다. Live는 추가로 Owner가 확인한 24시간 할당량을 적용하고 승인된 UTC 만료 시점 이후의 새 호출을 거절한다. Provider 38초·프록시 41초·Unreal 43초 제한과 Result 진입 확정은 기존 동작을 유지한다.

`Status`는 원장 총 승인 수와 남은 예산, 참여 코드 수, 백엔드 HTTP·오류 코드, 프록시 상태 수를 집계한다. `-ClientLog <로그경로>`를 추가하면 Unreal의 `NPC result source` 로그 중 생성·Fallback을 집계한다. 실제 Result 도착률과 Fallback 비율은 클라이언트에서 확인해야 한다. 로그에 남지 않은 결과는 집계에 포함되지 않으며, Shipping 설정에서 해당 로그를 제공하지 않으면 운영자가 기록한 관찰 표본으로 따로 보고한다.

## 참가자 실행

Owner가 동일한 5일 Windows 빌드의 `RecordShop.exe` 옆에 `Play-RecordShop.ps1`과 해당 운영 세션의 `playtest-endpoint.txt`를 둔다. 참가자는 해당 PowerShell 런처를 실행하고 개인 코드만 입력한다. 런처는 게임 프로세스에 `RECORDSHOP_LLM_URL`과 `RECORDSHOP_PLAYTEST_CODE`를 전달한다. 참가자에게 Python·Unreal Editor·cloudflared·EXAONE 키는 필요 없다. 터널이 새로 시작하면 모든 참가자에게 새 endpoint 파일을 배포한다.

## 검증 결과

- 공개 Mock에서 TLS 1.3, Google Trust Services 인증서 체인, 호스트 이름 검증을 확인했다. 유효 요청 200, 미인증 401, 잘못된 코드 403, 비활성 방문 400, 중복 409, 초과 본문 413이었다. GET은 405, v1·관리·파일 경로 및 인코딩·슬래시·쿼리 변형은 404였다. 최초 발급은 Cloudflare 429였고 별도 재확인에서 발급에 성공했다. 종료 후 공개 URL은 530을 반환했고 로컬 endpoint 파일이 제거됐다. [공개 HTTPS 검증](../../Saved/Phase9B/public-https.json) · [터널 종료](../../Saved/Phase9B/tunnel-closed.json)
- 본인 발급 테스트 인증서는 명시적으로 신뢰한 경우에만 로컬 HTTPS에서 성공했다. 백엔드 중단 중 프록시는 504였고, 동일 SQLite 원장으로 재시작한 뒤 승인 수 2를 유지하고 기존 세션·방문 재전송을 409로 거부했다. [로컬 HTTPS](../../Saved/Phase9B/local-https.json) · [중단·재시작·부하](../../Saved/Phase9B/load-and-tls.json)
- Unreal 집중 검증 48개에서 정상 생성 응답 적용, 늦은 응답 폐기, 클라이언트 Timeout 및 Offline Fallback을 통과했다. 전체 캠페인 회귀는 범위에 포함하지 않았다. 백엔드 테스트 32개가 통과했으며 예산·재시작·만료 추가 테스트를 포함한다. [Unreal 집중 검증](../../Saved/Phase9A/phase9b-native.json) · [Backend 테스트](../../Saved/Phase9B/backend-tests.stderr)
- 런처 대역 프로세스에서 EXE 시작 디렉터리, HTTPS URL, 개인 코드 전달 및 서버 키·운영 인증정보 미상속을 확인했다. [실행 결과](../../Saved/Phase9B/launcher-fixture/launcher-child-proof.json)

### 20명 지연 Mock

검증은 로컬 HTTPS 프록시와 실제 4개 백엔드 워커·기존 Rate Limit에서 했다. Mock 생성 지연은 12초였다. Result가 요청 후 10초 또는 20초에 들어오는 두 기준에 대해 그 전에 수신된 유효 응답만 도착으로 계산했다.

| 시작 | HTTP 응답 | 10초 도착 / Fallback | 20초 도착 / Fallback | 최대 동시 워커 |
| --- | --- | --- | --- | --- |
| 20명 동시 | 200 1, 429 11, 503 6, 502 2 | 0/20 · 20/20 | 1/20 · 19/20 | 1 |
| 4.25초 간격 | 200 20 | 0/20 · 20/20 | 20/20 · 0/20 | 4 |

분산 시험의 유효 응답은 14.16~16.80초였다. 실패 상태이거나 기준 시간 뒤 도착한 응답은 Fallback으로 계산했다. 별도 44초 지연 시험은 프록시에서 504로 끝났으며, 클라이언트 기준 43.05초였고 재시도 없이 원장에 1건만 승인됐다. [부하·타임아웃 원장](../../Saved/Phase9B/load-and-tls.json)

Phase 6B의 과거 공급자 측정에는 13.411초와 30.533초 응답이 있었다. 이 시험의 12초 Mock은 실제 공급자의 응답 시간 또는 대사 품질을 예측하는 수치가 아니다. 12월 5일에는 첫 진입을 참가자당 8~10초 간격으로 분산하고, 세션 중 실제 429·503과 Result Fallback 비율을 관찰한다. 요청이 동시에 몰리면 백엔드 제한을 올리지 않고 게임의 기존 기본 반응을 사용한다. [Phase 6B 계측](Phase6BGenerativeNPCIntegrationReport.md)

## 보안 및 Owner 확인

EXAONE 키는 승인된 Live 운영 시 운영자에게 마스킹 입력으로만 받고 백엔드 자식 프로세스에만 넘긴다. Live 원장 디렉터리는 운영 계정 ACL을 검사하며, ACL을 확보하지 못하면 시작하지 않는다. Mock·Live 원장과 DPAPI 보관 파일은 `Saved/Phase9B` 아래 Git 제외 경로에 둔다. 20개 Mock 코드의 고유성과 보고서·로그에 평문이 없음을 검사했다. 승인 없는 Live 및 플레이테스트에서 단기 제한을 완화하는 `--mock-fast` 시작이 거부됐다. [보안 검사](../../Saved/Phase9B/security-checks.json)

공식 EXAONE 이용약관 제2조 제1항은 제품 연동 방식으로 제3자가 모델을 호출하도록 하는 행위를 제한한다. Owner가 이 플레이테스트 범위의 공급자 허용을 확인한 뒤에만 `RECORDSHOP_EXTERNAL_LIVE_APPROVED`를 활성화한다. 담당자는 실제 사용 가능한 일일 할당량과 키 만료일을 확인하고 `RECORDSHOP_EXAONE_DAILY_LIMIT` 및 UTC 형식 `RECORDSHOP_PLAYTEST_EXPIRES_UTC`를 정한다. 그 다음 승인된 운영 PC에서 `-Mode Live -Public`으로 시작할 수 있다. 이번 작업에서는 운영 백엔드에 승인 변수를 설정하거나 실제 EXAONE 요청을 보내지 않았다. [EXAONE 약관](https://docs.exaone.ai/ko/terms/terms-of-service) · [공식 Rate Limits](https://docs.exaone.ai/ko/docs/rate-limits)

Owner에게 남은 작업은 공급자 권한과 사용 창 확인, 운영 PC의 Live 원장 ACL 확인, 동일한 최종 5일 빌드로 참가자 런처 확인, 코드·URL 개인 배포 및 승인 뒤 외부 Live 검증이다. Quick Tunnel 초기 발급이 제한될 수 있으므로 테스트 시작 전 정상 401이 확인된 현재 주소를 사용한다.

## 최종 카탈로그 동기화

최종 신규 3명의 방문 ID, 등급, 상황과 허용 행동·Montage를 [Phase 9A 입력 명세](Phase9AFiveDayCampaignReport.md)에 맞춰 반영한다. 기존 내보내기 경로로 빌드의 방문과 동일한 `catalog.json`을 만들고 코드·키를 제외한 JSON만 교체한다. 방문 ID가 바뀌면 독립적인 일정 테스트의 임시 E/H/J 기대값도 갱신한다. 같은 플레이테스트의 원장은 유지한다.

먼저 `python -B -m unittest discover -s Scripts/LLM`을 실행한다. 운영자 Mock에 `-Catalog <승인된 경로>`를 주면 시작 시 방문 수·일정·등급·과거 방문·Allowlist를 검증한다. 정상 새 방문과 제거된 ID의 거절을 유효한 테스트 코드로 확인한다. 같은 빌드와 JSON을 사용한 신선한 Mock 요청이 확인된 뒤 승인된 운영에 전환한다.

## 정확한 Production 변경 파일

- `Scripts/LLM/backend.py`
- `Scripts/LLM/README.md`
- `Scripts/LLM/Start-RecordShopPlaytest.ps1`
- `Scripts/LLM/Play-RecordShop.ps1`
- `Scripts/LLM/playtest-nginx.conf`
- `Scripts/LLM/playtest-metrics.py`
- `Scripts/LLM/test_playtest_budget.py`
- `Docs/Architecture/Phase9BExternalLLMDeploymentReport.md`
