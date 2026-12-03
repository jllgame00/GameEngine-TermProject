"""Bounded, invite-only RecordShop reaction selection service."""
import argparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from contextlib import closing
from hashlib import sha256
from hmac import compare_digest
from http.client import HTTPException, HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import sqlite3
from threading import BoundedSemaphore, Lock
import time


MODEL = 'k-exaone_v2.5'
MAX_OUTPUT_TOKENS = 512
MAX_REQUEST = 1024
MAX_PROVIDER_REQUEST = 8192
MAX_PROVIDER_REPLY = 65536
MAX_FINAL_REPLY = 256
PROVIDER_TIMEOUT = 5
MAX_WORKERS = 4
TOTAL_CALLS = 320
INVITE = re.compile(r'[A-Za-z0-9_-]{24,128}')
SESSION = re.compile(r'[0-9a-f]{32}')
RECORD_ID = re.compile(r'RS00[1-9]|RS01[0-2]')
VISIT_ID = re.compile(r'[A-Za-z0-9_-]{1,80}')
GRADES = ('BEST', 'GOOD', 'POOR')
RECORD_FIELDS = ('title', 'artist', 'genre', 'mood', 'theme', 'energy', 'description')
VISIT_FIELDS = ('customer_id', 'visit_number', 'day', 'voice', 'story', 'request')
SYSTEM_PROMPT = (
    'Choose the existing RecordShop reaction that fits the fictional customer, the approved visit story, '
    'the selected record and the already fixed recommendation grade. '
    'For revisits consider how the true prior record and result compare with this one, and whether the '
    'customer would acknowledge that difference first. For first visits consider whether the music or '
    'the next action should lead. The candidate text is authored game content. '
    'Never change the grade or invent facts, actions, text or expressions. '
    'Return exactly one JSON object with response_id from allowed_responses and expression_id from '
    'allowed_expressions. Return no other fields or prose.'
)


class BackendError(Exception):
    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON key')
    return obj


def reject_constant(_):
    raise ValueError('invalid JSON constant')


def parse_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def exact_object(value, *keys):
    return isinstance(value, dict) and value.keys() == set(keys)


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def build_observation(catalog, body):
    if (not exact_object(body, 'session_id', 'visit_id', 'record_id', 'grade', 'history')
            or not matches(SESSION, body['session_id']) or not isinstance(body['history'], list)
            or len(body['history']) > 2):
        raise BackendError(400, 'invalid_request')
    records, visits = catalog['records'], catalog['visits']

    def selection(item):
        visit_id, record_id, grade = item['visit_id'], item['record_id'], item['grade']
        if (not matches(VISIT_ID, visit_id) or not matches(RECORD_ID, record_id)
                or visit_id not in visits or record_id not in records or grade not in GRADES):
            raise BackendError(400, 'invalid_selection')
        visit, record = visits[visit_id], records[record_id]
        result = visit['results'][record_id]
        if result['grade'] != grade:
            raise BackendError(400, 'invalid_grade')
        return visit, result, {'record_id': record_id, **{key: record[key] for key in RECORD_FIELDS}}

    visit, result, record = selection(body)
    if len(body['history']) != len(visit['prior_visit_ids']):
        raise BackendError(400, 'invalid_history')
    history = []
    for index, (entry, visit_id) in enumerate(zip(body['history'], visit['prior_visit_ids']), 1):
        if (not exact_object(entry, 'visit_number', 'record_id', 'grade')
                or type(entry['visit_number']) is not int or entry['visit_number'] != index):
            raise BackendError(400, 'invalid_history')
        previous, _, previous_record = selection(dict(entry, visit_id=visit_id))
        if previous['customer_id'] != visit['customer_id']:
            raise BackendError(400, 'invalid_history')
        history.append({'visit_id': visit_id, 'visit_number': previous['visit_number'],
                        'day': previous['day'], 'grade': entry['grade'], 'record': previous_record})

    music_first = result['music_first']
    if history and history[-1]['grade'] == 'POOR':
        music_first = result.get('music_first_after_poor', music_first)
    responses = {'music_first': music_first}
    if history:
        latest = history[-1]
        comparison = {
            'prior_title': latest['record']['title'], 'prior_grade': latest['grade'],
            'current_title': record['title'], 'current_grade': body['grade'],
        }
        responses['music_first'] = {'first': music_first, 'then': comparison}
        responses['memory_first'] = {'first': comparison, 'then': music_first}
    else:
        responses['action_first'] = result['action_first']
    return {'session_id': body['session_id'], 'visit_id': body['visit_id'],
            **{key: visit[key] for key in VISIT_FIELDS}, 'record': record, 'grade': body['grade'],
            'history': history, 'allowed_responses': responses, 'allowed_expressions': ['default']}


def validate_decision(value, allowed):
    if (not exact_object(value, 'response_id', 'expression_id')
            or not isinstance(value['response_id'], str) or value['response_id'] not in allowed
            or value['expression_id'] != 'default'):
        raise BackendError(502, 'invalid_provider_decision')
    return value


def parse_provider_reply(envelope, allowed):
    try:
        choices = envelope['choices']
        if not isinstance(choices, list) or len(choices) != 1 or choices[0]['finish_reason'] != 'stop':
            raise ValueError('completion not finished')
        content = choices[0]['message']['content']
        if not isinstance(content, str) or not 1 <= len(content.encode()) <= MAX_FINAL_REPLY:
            raise ValueError('invalid final content length')
        value = parse_json(content.strip())
    except (KeyError, IndexError, TypeError, ValueError, RecursionError) as error:
        raise BackendError(502, 'invalid_provider_reply') from error
    return validate_decision(value, allowed)


def provider_payload(observation):
    # Scope correlation stays with RecordShop. The provider receives fictional game context only.
    context = {key: value for key, value in observation.items() if key != 'session_id'}
    body = json_bytes({'model': MODEL, 'reasoning_effort': 'low', 'max_tokens': MAX_OUTPUT_TOKENS,
                       'stream': False, 'messages': [{'role': 'system', 'content': SYSTEM_PROMPT},
                                                    {'role': 'user', 'content': json_bytes(context).decode()}]})
    if len(body) > MAX_PROVIDER_REQUEST:
        raise BackendError(503, 'observation_too_large')
    return body


def metrics(event, started, **fields):
    print(json_bytes({'event': event, 'elapsed_ms': round((time.monotonic() - started) * 1000, 2),
                      **fields}).decode(), flush=True)


class ExaoneProvider:
    def __init__(self, key):
        self.key = key
        self.slots = BoundedSemaphore(MAX_WORKERS)
        self.workers = ThreadPoolExecutor(max_workers=MAX_WORKERS)

    @property
    def available(self):
        return bool(self.key)

    def __call__(self, observation):
        if not self.available:
            raise BackendError(503, 'missing_provider_key')
        payload = provider_payload(observation)
        if not self.slots.acquire(blocking=False):
            raise BackendError(503, 'provider_busy')
        deadline = time.monotonic() + PROVIDER_TIMEOUT
        try:
            future = self.workers.submit(self.complete, payload, observation['allowed_responses'], deadline)
        except Exception:
            self.slots.release()
            raise
        future.add_done_callback(lambda _: self.slots.release())
        try:
            return future.result(timeout=PROVIDER_TIMEOUT)
        except FutureTimeout as error:
            raise BackendError(504, 'provider_timeout') from error

    def complete(self, payload, allowed_responses, deadline):
        started = time.monotonic()
        outcome = {'model': MODEL, 'valid': False}
        try:
            with closing(HTTPSConnection('api.exaone.ai', timeout=time_left(deadline))) as connection:
                connection.request('POST', '/v1/chat/completions', payload, {
                    'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self.key,
                    'Accept': 'application/json', 'Accept-Encoding': 'identity',
                })
                connection.sock.settimeout(time_left(deadline))
                # Keep a reference if http.client detaches the socket for a Connection: close response.
                sock = connection.sock
                with connection.getresponse() as response:
                    outcome['status'] = response.status
                    outcome['rate_limits'] = {name: int(value) for window in ('second', 'minute', 'day')
                                              for suffix in ('limit', 'limit-remaining')
                                              if (value := response.getheader(name := f'x-{window}-rate-{suffix}', '')).isascii()
                                              and value.isdecimal() and len(value) <= 12}
                    if response.status != 200:
                        if response.status in (401, 403, 429):
                            code = 'provider_limit' if response.status == 429 else 'provider_auth'
                            raise BackendError(response.status, code)
                        raise BackendError(502, 'provider_failure')
                    raw = read_limited(response, sock, deadline, MAX_PROVIDER_REPLY + 1)
            if len(raw) > MAX_PROVIDER_REPLY:
                raise BackendError(502, 'provider_reply_too_large')
            envelope = parse_json(raw)
            usage = envelope.get('usage') if isinstance(envelope, dict) else None
            if isinstance(usage, dict):
                outcome['usage'] = {name: usage[name] for name in
                                    ('prompt_tokens', 'completion_tokens', 'total_tokens', 'reasoning_tokens')
                                    if type(usage.get(name)) is int and usage[name] >= 0}
            result = parse_provider_reply(envelope, allowed_responses)
            outcome['valid'] = True
            return result
        except TimeoutError as error:
            outcome['error'] = 'provider_timeout'
            raise BackendError(504, 'provider_timeout') from error
        except (OSError, HTTPException, ValueError, RecursionError) as error:
            outcome['error'] = 'provider_failure'
            raise BackendError(502, 'provider_failure') from error
        except BackendError as error:
            outcome['error'] = error.code
            raise
        finally:
            metrics('provider', started, **outcome)


def select_mock(observation):
    if observation['history']:
        latest = observation['history'][-1]
        candidate = 'memory_first' if latest['grade'] != observation['grade'] else 'music_first'
    else:
        candidate = 'action_first' if observation['grade'] == 'POOR' else 'music_first'
    return {'response_id': candidate, 'expression_id': 'default'}


class ReactionService:
    def __init__(self, catalog, database, invites, provider, *, total_calls=TOTAL_CALLS, invite_calls=16,
                 session_calls=16, calls_per_second=1, calls_per_minute=20, calls_per_day=None,
                 token_budget=TOTAL_CALLS * 4608, dev_live=False):
        if not invites or len(set(invites)) != len(invites) or any(not matches(INVITE, code) for code in invites):
            raise ValueError('configure unique invite codes of 24–128 URL-safe characters')
        self.invites = [sha256(code.encode()).digest() for code in invites]
        self.catalog = catalog
        self.database = database
        self.ledger_lock = Lock()
        self.provider = provider
        self.total_calls = total_calls
        self.invite_calls = invite_calls
        self.session_calls = session_calls
        self.calls_per_second = calls_per_second
        self.calls_per_minute = calls_per_minute
        self.calls_per_day = calls_per_day
        self.token_budget = token_budget
        self.dev_live = dev_live
        self.mode = 'live' if isinstance(provider, ExaoneProvider) else 'mock'
        with closing(self.connect()) as ledger, ledger:
            ledger.execute('''CREATE TABLE IF NOT EXISTS attempts (
                session TEXT NOT NULL, visit TEXT NOT NULL, invite BLOB NOT NULL,
                started REAL NOT NULL, reserved_tokens INTEGER NOT NULL,
                PRIMARY KEY (session, visit))''')

    def connect(self):
        return sqlite3.connect(self.database, timeout=2)

    def authenticate(self, authorization):
        if not authorization:
            raise BackendError(401, 'invite_required')
        code = authorization.removeprefix('Bearer ')
        if code == authorization or not matches(INVITE, code):
            raise BackendError(403, 'invalid_invite')
        digest = sha256(code.encode()).digest()
        permitted = False
        for invite in self.invites:
            permitted |= compare_digest(invite, digest)
        if not permitted:
            raise BackendError(403, 'invalid_invite')
        return digest

    def reserve(self, identity, session, visit, token_estimate):
        # SQLite keeps the shared ledger atomic across process restarts. Serialize local writers to avoid busy races.
        with self.ledger_lock, closing(self.connect()) as ledger, ledger:
            now = time.time()
            ledger.execute('BEGIN IMMEDIATE')
            if ledger.execute('SELECT 1 FROM attempts WHERE session=? AND visit=?', (session, visit)).fetchone():
                raise BackendError(409, 'duplicate_request')
            all_calls, tokens, per_second, per_minute, per_day = ledger.execute('''
                SELECT COUNT(*), COALESCE(SUM(reserved_tokens), 0),
                       COALESCE(SUM(started > ?), 0), COALESCE(SUM(started > ?), 0),
                       COALESCE(SUM(started > ?), 0)
                FROM attempts''', (now - 1, now - 60, now - 86400)).fetchone()
            invited = ledger.execute('SELECT COUNT(*) FROM attempts WHERE invite=?', (identity,)).fetchone()[0]
            session_count, own_session = ledger.execute('''SELECT COUNT(*), COALESCE(SUM(invite = ?), 0)
                FROM attempts WHERE session=?''', (identity, session)).fetchone()
            if session_count != own_session:
                raise BackendError(403, 'invalid_session')
            if (all_calls >= self.total_calls or invited >= self.invite_calls or session_count >= self.session_calls
                    or tokens + token_estimate > self.token_budget):
                raise BackendError(429, 'budget_exhausted')
            if per_second >= self.calls_per_second or per_minute >= self.calls_per_minute:
                raise BackendError(429, 'service_rate_limit')
            if self.calls_per_day is not None and per_day >= self.calls_per_day:
                raise BackendError(429, 'service_daily_limit')
            ledger.execute('INSERT INTO attempts VALUES (?, ?, ?, ?, ?)',
                           (session, visit, identity, now, token_estimate))

    def react(self, identity, body):
        observation = build_observation(self.catalog, body)
        if isinstance(self.provider, ExaoneProvider) and not self.provider.available:
            raise BackendError(503, 'missing_provider_key')
        # shortcut: request bytes plus fixed framing/output is a token estimate, replace with the provider tokenizer if exposed.
        reserve_tokens = len(provider_payload(observation)) + 256 + MAX_OUTPUT_TOKENS
        self.reserve(identity, body['session_id'], body['visit_id'], reserve_tokens)
        decision = validate_decision(self.provider(observation), observation['allowed_responses'])
        return {key: body[key] for key in ('session_id', 'visit_id', 'record_id')} | decision


def time_left(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError
    return remaining


def read_limited(reader, sock, deadline, size):
    chunks = []
    while size:
        sock.settimeout(time_left(deadline))
        chunk = reader.read1(size)
        if not chunk:
            break
        chunks.append(chunk)
        size -= len(chunk)
    return b''.join(chunks)


class ReactionHandler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        started = time.monotonic()
        service = self.server.service
        try:
            if self.path != '/v1/npc-reaction':
                raise BackendError(404, 'unknown_route')
            if service.dev_live and any(name.lower() == 'forwarded' or name.lower().startswith('x-forwarded-')
                                        for name in self.headers):
                raise BackendError(403, 'developer_loopback_only')
            auth = self.headers.get_all('Authorization', [])
            if len(auth) > 1:
                raise BackendError(400, 'invalid_auth_header')
            identity = service.authenticate(auth[0] if auth else '')
            if (self.headers.get('Transfer-Encoding') or self.headers.get('Content-Encoding')
                    or self.headers.get_content_type() != 'application/json'):
                raise BackendError(415, 'unsupported_body')
            counts = self.headers.get_all('Content-Length', [])
            if len(counts) != 1 or not re.fullmatch(r'[0-9]{1,9}', counts[0]):
                raise BackendError(411, 'length_required')
            length = int(counts[0])
            if not 1 <= length <= MAX_REQUEST:
                raise BackendError(413, 'request_size')
            raw = read_limited(self.rfile, self.connection, started + 2, length)
            if len(raw) != length:
                raise BackendError(400, 'incomplete_body')
            result = service.react(identity, parse_json(raw.decode('utf-8')))
            status = 200
        except (ValueError, RecursionError):
            status, result = 400, {'error': 'invalid_json'}
        except TimeoutError:
            status, result = 408, {'error': 'request_timeout'}
        except sqlite3.Error:
            status, result = 503, {'error': 'ledger_unavailable'}
        except BackendError as error:
            status, result = error.status, {'error': error.code}
        try:
            body = json_bytes(result)
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(body)
        except (ConnectionError, TimeoutError):
            pass
        finally:
            metrics('reaction', started, mode=service.mode, status=status, error=result.get('error'))


class HttpServer(ThreadingHTTPServer):
    def __init__(self, address, service, workers=MAX_WORKERS):
        if address[0] != '127.0.0.1':
            raise ValueError('bind the backend to loopback and configure HTTPS at the approved reverse proxy')
        self.service = service
        self.workers = BoundedSemaphore(workers)
        super().__init__(address, ReactionHandler)

    def get_request(self):
        request, address = super().get_request()
        request.settimeout(2)
        return request, address

    def process_request(self, request, client_address):
        if self.workers.acquire(blocking=False):
            try:
                super().process_request(request, client_address)
            except Exception:
                self.workers.release()
                raise
            return
        try:
            request.settimeout(0.1)
            request.sendall(b'HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
        except OSError:
            pass
        finally:
            self.shutdown_request(request)
            metrics('reaction', time.monotonic(), mode=self.service.mode, status=503, error='busy')

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.workers.release()

    def handle_error(self, _request, _client_address):
        metrics('reaction', time.monotonic(), mode=self.service.mode, status=500, error='internal')


def verify_catalog(catalog):
    records, visits = catalog['records'], catalog['visits']
    if set(records) != {f'RS{index:03}' for index in range(1, 13)} or len(visits) != 16:
        raise ValueError('the production catalog must contain 12 records and 16 visits')
    for record in records.values():
        if not all(isinstance(record[key], str) and record[key] for key in RECORD_FIELDS):
            raise ValueError('invalid record metadata')
    for visit_id, visit in visits.items():
        prior_ids = visit['prior_visit_ids']
        if (set(visit['results']) != set(records) or len(prior_ids) > 2 or len(set(prior_ids)) != len(prior_ids)
                or visit['visit_number'] != len(prior_ids) + 1
                or any(visits[prior]['customer_id'] != visit['customer_id']
                       or visits[prior]['visit_number'] != index for index, prior in enumerate(prior_ids, 1))):
            raise ValueError('invalid visit catalog')
        for record_id, result in visit['results'].items():
            if (not result['music_first'] or not result['action_first']
                    or result['music_first'] == result['action_first']):
                raise ValueError('each result needs two distinct authored candidate renderings')
            history = [{'visit_number': index, 'record_id': record_id, 'grade': visits[prior]['results'][record_id]['grade']}
                       for index, prior in enumerate(prior_ids, 1)]
            provider_payload(build_observation(catalog, {'session_id': '0' * 32, 'visit_id': visit_id,
                                                         'record_id': record_id, 'grade': result['grade'],
                                                         'history': history}))


def live_daily_limit(raw, external):
    if not raw and not external:
        return 100
    if not re.fullmatch(r'[0-9]{1,9}', raw) or int(raw) == 0:
        raise ValueError('RECORDSHOP_EXAONE_DAILY_LIMIT must be a positive integer')
    return min(int(raw), TOTAL_CALLS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=Path(__file__).with_name('catalog.json'))
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--mock-fast', action='store_true', help='Relax per-second and per-minute limits for local Mock regression.')
    args = parser.parse_args()
    mode = os.environ.get('RECORDSHOP_LLM_MODE', 'mock')
    external = os.environ.get('RECORDSHOP_EXTERNAL_LIVE_APPROVED') == '1'
    dev_live = os.environ.get('RECORDSHOP_DEV_LIVE') == '1'
    raw_invites = os.environ.get('RECORDSHOP_PLAYTEST_INVITES', '')
    invites = raw_invites.split(',') if raw_invites else []
    if (mode not in ('mock', 'live') or (mode == 'live' and (external == dev_live or args.mock_fast))
            or dev_live and len(invites) != 1 or len(invites) > 20):
        parser.error('choose mock, developer-only live with one invite, or provider-approved external live')
    rate_limits = {'calls_per_second': TOTAL_CALLS, 'calls_per_minute': TOTAL_CALLS} if args.mock_fast else {}
    if mode == 'live':
        try:
            rate_limits['calls_per_day'] = live_daily_limit(os.environ.get('RECORDSHOP_EXAONE_DAILY_LIMIT', ''), external)
        except ValueError as error:
            parser.error(str(error))
    try:
        catalog = parse_json(args.catalog.read_text(encoding='utf-8-sig'))
        verify_catalog(catalog)
        provider = ExaoneProvider(os.environ.get('EXAONE_API_KEY', '')) if mode == 'live' else select_mock
        service = ReactionService(catalog, args.database, invites, provider, dev_live=dev_live, **rate_limits)
        with HttpServer(('127.0.0.1', args.port), service) as server:
            metrics('startup', time.monotonic(), mode=mode, port=server.server_port,
                    provider_key_configured=bool(mode == 'live' and provider.available))
            server.serve_forever()
    except (ValueError, KeyError, TypeError, OSError, BackendError, sqlite3.Error):
        parser.exit(2, 'RecordShop backend startup failed: check the catalog, ledger path, invites and listener.\n')
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
