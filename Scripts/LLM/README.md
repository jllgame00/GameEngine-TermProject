# RecordShop NPC reaction backend

Python 3.10 or later, standard library only. Use `catalog.json` exported from the Unreal production data for the same build. The service binds only to `127.0.0.1`, accepts an invite code in `Authorization: Bearer …`, and serves `POST /v1/npc-reaction`.

## Local Mock

Run from the project directory in PowerShell. This fixed code is for local Mock only. Use a fresh ignored SQLite path for each integration run. Keep the same ledger across restarts within a deployment.

```powershell
$env:RECORDSHOP_LLM_MODE = 'mock'
$env:RECORDSHOP_PLAYTEST_INVITES = 'recordshop-local-mock-only'
python -B Scripts/LLM/backend.py --database Saved/phase6-local-mock.sqlite3 --mock-fast
```

Point the local Unreal test run at `http://127.0.0.1:8765/v1/npc-reaction` and give it the same code. Mock chooses alternate options deterministically on a first-visit POOR result or a change in grade across a revisit. `--mock-fast` relaxes the short rate windows for automated runs and is refused in Live mode. The total budget, authentication, schema, deduplication and concurrency limits still apply.

Set these variables before launching Unreal in the same shell.

```powershell
$env:RECORDSHOP_LLM_URL = 'http://127.0.0.1:8765/v1/npc-reaction'
$env:RECORDSHOP_PLAYTEST_CODE = 'recordshop-local-mock-only'
```

Shipping accepts HTTPS endpoints. Use the same build for all invited testers and supply each invite at launch. The endpoint can also be set in `DefaultGame.ini` as `Endpoint` in `[RecordShop.LLM]`. The game uses the authored reaction whenever the endpoint or invite is unavailable.

```powershell
python -B -m unittest discover -s Scripts/LLM -p 'test_backend.py' -v
```

## Developer Live and an approved playtest

For developer-only Live, set `RECORDSHOP_LLM_MODE=live`, `RECORDSHOP_DEV_LIVE=1`, one private invite in `RECORDSHOP_PLAYTEST_INVITES`, and `EXAONE_API_KEY` in the backend process's environment or secret store. Use a distinct ledger from Mock and keep the process on loopback without a reverse proxy. If the key is absent, the route returns `503` without upstream traffic. stdout startup logs expose the presence of the key as a Boolean only. The developer daily ceiling defaults to 100 attempts. Set `RECORDSHOP_EXAONE_DAILY_LIMIT` to a lower value if the account has less capacity available.

External Live requires provider approval covering third-party use and an operational HTTPS host. EXAONE terms section 2(1) limits third-party calls through a product integration. The `RECORDSHOP_EXTERNAL_LIVE_APPROVED=1` setting is the operator's explicit confirmation of that permission. Keep `RECORDSHOP_DEV_LIVE` unset for such a deployment. Verify the account quota and expiry, then set `RECORDSHOP_EXAONE_DAILY_LIMIT` to the positive daily quota allocated to this deployment after accounting for other use. Startup requires this value for external Live. The service applies it over a rolling 24 hours in the persistent ledger and caps it at the total deployment limit of 320. Generate up to 20 separate long random playtest invites and load them as a comma-separated environment value on the backend. Give each tester their own invite out of band. Keep the provider key on the server, and store the SQLite file in a private persistent directory. [EXAONE API Platform terms](https://docs.exaone.ai/ko/terms/terms-of-service)

Run one backend process behind an HTTPS reverse proxy on the same host. Route only the reaction endpoint, leave its loopback port private, and keep codes, headers and request bodies out of proxy logs. Configure the exact final URL `https://<playtest-host>/v1/npc-reaction` in Unreal. The route must accept POST directly, without trailing-slash normalization, host rewrites or other redirects. Verify an unauthenticated POST returns `401` directly before distributing any invite. Unreal's HTTP transport can follow redirects. An example Nginx location within the TLS server block follows.

```nginx
location = /v1/npc-reaction {
    client_max_body_size 1k;
    client_body_timeout 3s;
    proxy_request_buffering on;
    proxy_connect_timeout 1s;
    proxy_send_timeout 3s;
    proxy_read_timeout 8s;
    proxy_next_upstream off;
    proxy_set_header X-Forwarded-Proto https;
    proxy_pass http://127.0.0.1:8765;
    access_log off;
}
```

Keep the proxy header timeout and connection limits enabled. The application defaults to one admission per rolling second, 20 per rolling minute, 16 per invite and session, four workers, and 320 attempts across all restarts of that ledger. It scopes duplicates by session and visit. Provider requests are capped at 8,192 UTF-8 bytes and 512 completion tokens, including reasoning, and are debited from a separate 1,474,560 estimated-token ledger. The estimate uses serialized bytes plus fixed framing and completion headroom. Provider-reported usage and an account-side spend limit, where available, are the sources for actual billing. No automatic retries occur. For 20 complete 16-result games, the maximum planned attempts are 320. Revisits share that allowance and the day-end review does not call the provider.

## Transport and reporting

The request has exactly `session_id`, `visit_id`, `record_id`, `grade` and `history`. The session is an opaque 32-character lowercase hex ID. `history` contains one object per completed prior visit of the same customer, in chronological order, with `visit_number`, `record_id` and `grade`. The server looks up canonical records, current and prior grades, visit context, and allowed choices. The session ID and invite stay out of the provider payload. A successful response echoes `session_id`, `visit_id` and `record_id`, and returns `response_id` and `expression_id`.

`reaction` JSON log records include mode, elapsed time, HTTP status and a fixed error category. `provider` records include provider latency, numeric status, validity, available rate-limit headers and actual usage fields if returned. The game measures applied and fallback results at the consumption point. Preserve only sanitized evidence from controlled developer runs. [EXAONE model](https://docs.exaone.ai/ko/docs/k-exaone-2.5) · [Authentication](https://docs.exaone.ai/ko/docs/authentication) · [Rate limits](https://docs.exaone.ai/ko/docs/rate-limits)
