# RecordShop NPC reaction backend

Python 3.10 or later, standard library only. Use `catalog.json` for the same production build. The service binds to `127.0.0.1` and accepts an invite code in `Authorization: Bearer …`. Configure `POST /v2/npc-reaction` for generative reactions. The existing `POST /v1/npc-reaction` supports compact A/B rollback and comparison with the same admission ledger.

## Five-day external playtest

Use the [Phase 9B operator and tester runbook](../../Docs/Architecture/Phase9BExternalLLMDeploymentReport.md). The operator starts the loopback backend with `--playtest`, Nginx and an optional HTTPS Quick Tunnel. The external profile caps each invite and session at 11 admissions and the deployment at 220. External Live also requires a positive approved daily budget, a future UTC expiry, a server-side key and explicit provider permission.

## Local Mock

Run from the project directory in PowerShell. This fixed code is for local Mock only. Use a fresh ignored SQLite path for each integration run. Keep the same ledger across restarts within a deployment.

```powershell
$env:RECORDSHOP_LLM_MODE = 'mock'
$env:RECORDSHOP_PLAYTEST_INVITES = 'recordshop-local-mock-only'
python -B Scripts/LLM/backend.py --database Saved/phase6-local-mock.sqlite3 --mock-fast
```

Point the local Unreal test run at `http://127.0.0.1:8765/v2/npc-reaction` and give it the same code. Mock returns deterministic Korean text and an allowlisted action. `--mock-fast` relaxes the short rate windows for automated runs and is refused in Live mode. The total budget, authentication, schema, deduplication and concurrency limits still apply.

Set these variables before launching Unreal in the same shell.

```powershell
$env:RECORDSHOP_LLM_URL = 'http://127.0.0.1:8765/v2/npc-reaction'
$env:RECORDSHOP_PLAYTEST_CODE = 'recordshop-local-mock-only'
```

Shipping accepts HTTPS endpoints. Use the same build for all invited testers and supply each invite at launch. The endpoint can also be set in `DefaultGame.ini` as `Endpoint` in `[RecordShop.LLM]`. The game uses the authored reaction whenever the endpoint or invite is unavailable.

```powershell
python -B -m unittest discover -s Scripts/LLM -p 'test_backend.py' -v
```

## Developer Live and an approved playtest

For developer-only Live, set `RECORDSHOP_LLM_MODE=live`, `RECORDSHOP_DEV_LIVE=1`, one private invite in `RECORDSHOP_PLAYTEST_INVITES`, and `EXAONE_API_KEY` in the backend process's environment or secret store. Use a distinct ledger from Mock and keep the process on loopback without a reverse proxy. If the key is absent, the route returns `503` without upstream traffic. stdout startup logs expose the presence of the key as a Boolean only. The developer daily ceiling defaults to 100 attempts. Set `RECORDSHOP_EXAONE_DAILY_LIMIT` to a lower value if the account has less capacity available.

Developer Live allows up to 20 admissions over the lifetime of its ledger. The per-invite and per-session ceilings of 16 still apply. Reuse the existing developer ledger for the server and diagnostics.

From the PowerShell window with the existing developer invite and key, run up to three representative first visits. The optional revisit suite costs up to three additional admissions and includes both grade transitions. Run one suite at a time.

```powershell
.\Scripts\LLM\validate-generative-live.ps1
.\Scripts\LLM\validate-generative-live.ps1 -Suite revisits
```

For Unreal verification, run the same script with `-Serve` in the keyed window. The sample script and server use the same existing SQLite ledger.

```powershell
.\Scripts\LLM\validate-generative-live.ps1 -Serve
```

In a separate PowerShell window with the same private developer invite in `RECORDSHOP_PLAYTEST_INVITES`, launch the Development Editor without the provider key. Start PIE from the main map and pick **비 갠 오후** for customer A's first regular visit. Use full-track listening for the first proof of application. A normal-speed repeat measures how often the response is ready at Result. A full-track case proves the integration when a valid response arrives, and its timing is reported separately from ordinary play.

```powershell
$env:RECORDSHOP_LLM_URL = 'http://127.0.0.1:8765/v2/npc-reaction'
$env:RECORDSHOP_PLAYTEST_CODE = $env:RECORDSHOP_PLAYTEST_INVITES
& 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe' (Join-Path $PWD 'RecordShop.uproject') '/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox' -log
```

Record the Result's Korean text and verify `NPC result source=live ready=1` with a named montage. Count valid `source=live` results divided by attempted results for delivery before Result. Count `source=fallback` over that same denominator. Keep the provider metrics for HTTP status, stop reason and token counts. The diagnostic sample command measures provider and backend success. PIE is the application check.

```powershell
Select-String -Path Saved/Logs/RecordShop.log -Pattern 'NPC reply|NPC result'
```

External Live requires provider approval covering third-party use and an operational HTTPS host. EXAONE terms section 2(1) limits third-party calls through a product integration. The `RECORDSHOP_EXTERNAL_LIVE_APPROVED=1` setting is the operator's explicit confirmation of that permission. Keep `RECORDSHOP_DEV_LIVE` unset for such a deployment. Verify the account quota and expiry, then set `RECORDSHOP_EXAONE_DAILY_LIMIT` to the positive daily quota allocated to this deployment after accounting for other use. Startup requires this value for external Live. The service applies it over a rolling 24 hours in the persistent ledger and caps it at the five-day deployment limit of 220. Generate up to 20 separate long random playtest invites and load them as a comma-separated environment value on the backend. Give each tester their own invite out of band. Keep the provider key on the server, and store the SQLite file in a private persistent directory. [EXAONE API Platform terms](https://docs.exaone.ai/ko/terms/terms-of-service)

Run one backend process behind an HTTPS reverse proxy on the same host. Route only the reaction endpoint, leave its loopback port private, and keep codes, headers and request bodies out of proxy logs. Configure the exact final URL `https://<playtest-host>/v2/npc-reaction` in Unreal. The route must accept POST directly, without trailing-slash normalization, host rewrites or other redirects. Verify an unauthenticated POST returns `401` directly before distributing any invite. Unreal's HTTP transport can follow redirects. An example Nginx location within the TLS server block follows.

```nginx
location = /v2/npc-reaction {
    client_max_body_size 1k;
    client_body_timeout 3s;
    proxy_request_buffering on;
    proxy_connect_timeout 1s;
    proxy_send_timeout 3s;
    proxy_read_timeout 41s;
    proxy_next_upstream off;
    proxy_set_header X-Forwarded-Proto https;
    proxy_pass http://127.0.0.1:8765;
    access_log off;
}
```

Keep the proxy header timeout and connection limits enabled. Both profiles retain one admission per rolling second, 20 per rolling minute, and four shared upstream workers. Developer and ordinary local runs retain the existing default invite/session ceilings and total ledger budget. The supplied account limits were 1 per second, 60 per minute and 86,400 per day. Backend duplicates are scoped by session and visit across both routes. Provider requests are capped at 8,192 UTF-8 bytes. The estimated-token cap is 1,013,760 in the playtest profile and 1,474,560 by default. Each call reserves serialized bytes plus 256 for framing and either 1,024 completion tokens for v2 or 512 for v1. Provider-reported usage and an account-side spend limit, where available, are the sources for actual billing. No automatic retries occur. A five-day game has 11 regular results. Twenty complete campaigns therefore produce up to 220 scheduled attempts under the existing quotas. Revisits share that allowance and the day-end review does not call the provider.

## Transport and reporting

Both routes accept exactly `session_id`, `visit_id`, `record_id`, `grade` and `history`. The session is an opaque 32-character lowercase hex ID. `history` contains one object per completed prior visit of the same customer, in chronological order, with `visit_number`, `record_id` and `grade`. The server looks up canonical records, grades, visit context, and allowed actions. The session ID and invite stay out of the provider payload. Both success contracts echo the session, visit and record.

V2 replies add `version: 2`, `source: "mock" | "live"`, `say`, `action` and `target: "Player"`. EXAONE receives a Korean observation and returns only `say`, `action` and `target` in its final JSON content. The request uses `k-exaone_v2.5`, `reasoning_effort: low`, `max_tokens: 1024` and `stream: false`. The output budget includes reasoning. The provider envelope limit is 64 KiB, the final content limit is 2 KiB, and `say` is limited to 160 characters and 480 UTF-8 bytes. Unreal accepts at most 1 KiB of response. It seals its decision at Result and uses the authored text and grade montage whenever the reply is unavailable or invalid.

The v2 deadline is 38 seconds for the provider, 41 seconds at the HTTPS proxy and 43 seconds in Unreal. Gameplay progresses without waiting for any deadline. A dispatched provider call can continue after Unreal discards its response. The existing admission and token reservation still count. V1 retains its 5-second provider deadline and 8-second Unreal deadline. It accepts stopped completions of `A` or `B` and returns `response_id` and `expression_id` as before.

`reaction` JSON logs include mode, elapsed time, HTTP status and a fixed error category. `provider` logs include request bytes, latency, numeric status, validity, recognized finish reason, content field presence and character count, envelope and final-content JSON results, allowlist validation and specific failure detail. The final-content JSON result is `null` for the compact prompt. A `null` check result means the check did not run. Usage includes top-level and nested reasoning token counts when returned. Only the numeric rate-limit headers are copied. The game measures application and fallback at the consumption point. [EXAONE model](https://docs.exaone.ai/ko/docs/k-exaone-2.5) · [Authentication](https://docs.exaone.ai/ko/docs/authentication) · [Rate limits](https://docs.exaone.ai/ko/docs/rate-limits)

## Compare the legacy and compact Live prompts

Run in the PowerShell session with the developer Live environment and the same private invite as before. Pause other callers using this API key during the comparison. The default database is `Saved/phase6-dev-live.sqlite3`. Supply `-Database` if the original developer ledger is elsewhere. The default replay uses `A_Visit2` with current `RS001` and prior `RS003`. To reproduce a different selection from the same visit, pass `-RecordId` and `-PriorRecordId`.

```powershell
.\Scripts\LLM\diagnose-live.ps1
```

The script makes at most two admissions through the regular backend service and ledger. Both samples use `reasoning_effort=low`, `max_tokens=512` and a 25-second diagnostic provider deadline. The script separates the attempts by at least one second after the first finishes and stops on authentication, quota or service-unavailable errors. It runs without an HTTP listener. `diagnostic_sample` measures the backend service from validation through response construction. A zero exit code means the compact sample produced a valid backend response under the diagnostic deadline. Use the `provider` rows for latency, reasoning usage and failure detail. Compare compact provider elapsed time with the 5-second production deadline and verify the production HTTP route separately before deployment. The logs contain only allowlisted metrics and fictional catalog identifiers.
