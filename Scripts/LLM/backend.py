"""Bounded, invite-only RecordShop generative and legacy reaction service."""
import argparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from contextlib import closing
from datetime import datetime, timezone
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
import unicodedata
from uuid import uuid4


MODEL = 'k-exaone_v2.5'
MAX_OUTPUT_TOKENS = 512
GENERATIVE_OUTPUT_TOKENS = 1024
MAX_REQUEST = 1024
MAX_PROVIDER_REQUEST = 8192
MAX_PROVIDER_REPLY = 65536
MAX_FINAL_REPLY = 256
MAX_GENERATIVE_CONTENT = 2048
MAX_SAY_CHARS = 160
MAX_SAY_BYTES = 480
PROVIDER_TIMEOUT = 5
GENERATIVE_TIMEOUT = 38
DIAGNOSTIC_TIMEOUT = 25
MAX_WORKERS = 4
TOTAL_CALLS = 320
PLAYTEST_LIMITS = dict(total_calls=220, invite_calls=11, session_calls=11, token_budget=220 * 4608)
DEV_LIVE_CALLS = 20
INVITE = re.compile(r'[A-Za-z0-9_-]{24,128}')
SESSION = re.compile(r'[0-9a-f]{32}')
RECORD_ID = re.compile(r'RS00[1-9]|RS01[0-2]')
VISIT_ID = re.compile(r'[A-Za-z0-9_-]{1,80}')
GRADES = ('BEST', 'GOOD', 'POOR')
RECORD_FIELDS = ('title', 'artist', 'genre', 'mood', 'theme', 'energy', 'description')
VISIT_FIELDS = ('customer_id', 'visit_number', 'day', 'voice', 'story', 'request')
LEGACY_SYSTEM_PROMPT = (
    'Choose the existing RecordShop reaction that fits the fictional customer, the approved visit story, '
    'the selected record and the already fixed recommendation grade. '
    'For revisits consider how the true prior record and result compare with this one, and whether the '
    'customer would acknowledge that difference first. For first visits consider whether the music or '
    'the next action should lead. The candidate text is authored game content. '
    'Never change the grade or invent facts, actions, text or expressions. '
    'Return exactly one JSON object with response_id from allowed_responses and expression_id from '
    'allowed_expressions. Return no other fields or prose.'
)
SYSTEM_PROMPT = ('Choose which reaction should come first for this customer and record. '
                 'The grade is fixed. Reply with only A or B.')
GENERATIVE_SYSTEM_PROMPT = (
    '너는 레코드샵 손님이다. 아래 말투로 방금 고른 음반 제목을 넣어 한두 문장으로 반응해라. '
    '재방문 손님은 가장 최근 방문에 들은 제목도 짧게 짚어라. 첫 방문에는 지난 방문을 말하지 마라. '
    '새 사건이나 다음 행동을 지어내거나 게임 내부 용어를 말하지 마라. '
    '가능한 행동 중 하나를 골라 JSON만 답해라. {"say":"대사","action":"행동","target":"Player"}'
)
FIT = dict(zip(GRADES, ('취향과 상황에 매우 잘 맞음', '대체로 괜찮으나 원하는 결이 일부 다름',
                        '이번에 찾던 음악과 차이가 큼')))
LEAK = re.compile(r'(?<![A-Z])(?:BEST|GOOD|POOR|AI|LLM|SYSTEM|PROMPT|DATA)(?![A-Z])'
                  r'|점수|판정|시스템|프롬프트|데이터|내부\s*상태|인공지능|추천\s*등급', re.IGNORECASE)
PAST = re.compile(r'지난\s*(?:번|방문)|저번|전번|이전\s*방문|다시\s*(?:왔|들으)')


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


def build_generative_observation(catalog, body):
    observation = build_observation(catalog, body)
    customer = observation['customer_id']
    slots = catalog['generative_actions'][customer]
    grade = observation['grade']
    actions = [slots[grade]]
    if grade == 'BEST' or (grade == 'GOOD' and slots['BEST'] == 'Nod'):
        alternate = slots['GOOD' if grade == 'BEST' else 'BEST']
        if alternate not in actions:
            actions.append(alternate)
    observation.update(
        situation=catalog['generative_situations'][body['visit_id']],
        allowed_actions=actions,
        record_titles=[record['title'] for record in catalog['records'].values()],
    )
    return observation


def validate_generative(value, observation):
    if (not exact_object(value, 'say', 'action', 'target')
            or not isinstance(value['say'], str) or not isinstance(value['action'], str)
            or value['action'] not in observation['allowed_actions'] or value['target'] != 'Player'):
        raise BackendError(502, 'invalid_provider_decision')
    say = value['say'].strip()
    if (not 1 <= len(say) <= MAX_SAY_CHARS or not re.search('[가-힣]', say)
            or any(ord(char) > 0xffff or unicodedata.category(char).startswith('C') for char in say)
            or '\ufffd' in say or '<' in say or '>' in say or LEAK.search(say)
            or len(say.encode('utf-8')) > MAX_SAY_BYTES
            or len(re.findall(r'[.!?。！？]+(?=\s|$)', say)) > 2):
        raise BackendError(502, 'invalid_say')
    title = observation['record']['title']
    history = observation['history']
    past_titles = {past['record']['title'] for past in history}
    mentions_past = PAST.search(say)
    if (title not in say or (not history and mentions_past)
            or (history and (history[-1]['record']['title'] not in say or not mentions_past))
            or any(other in say for other in observation['record_titles']
                   if other != title and other not in past_titles)
            or any(quoted not in {title, *past_titles} for quoted in re.findall(r'〈([^〉]+)〉', say))):
        raise BackendError(502, 'contradictory_say')
    return dict(value, say=say)


def invalid_reply(outcome, detail):
    outcome['detail'] = detail
    return BackendError(502, 'invalid_provider_reply')


def parse_provider_reply(envelope, allowed, outcome, *, legacy=False, generative=False):
    outcome.update(finish_reason=None, content_present=None, content_chars=None,
                   content_json_ok=None, allowed_ids_ok=None)
    choices = envelope.get('choices') if isinstance(envelope, dict) else None
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        raise invalid_reply(outcome, 'invalid_choices')
    choice = choices[0]
    reason = choice.get('finish_reason')
    outcome['finish_reason'] = reason if reason in (None, 'stop', 'length', 'tool_calls', 'content_filter',
                                                    'function_call') else 'other'
    message = choice.get('message')
    outcome['content_present'] = isinstance(message, dict) and 'content' in message
    content = message.get('content') if isinstance(message, dict) else None
    outcome['content_chars'] = len(content) if isinstance(content, str) else None
    if reason != 'stop':
        raise invalid_reply(outcome, 'completion_length' if reason == 'length' else 'completion_not_stopped')
    if not isinstance(message, dict):
        raise invalid_reply(outcome, 'invalid_message')
    if not outcome['content_present']:
        raise invalid_reply(outcome, 'missing_content')
    if not isinstance(content, str):
        raise invalid_reply(outcome, 'null_content' if content is None else 'invalid_content_type')
    try:
        size = len(content.encode())
    except UnicodeError as error:
        raise invalid_reply(outcome, 'invalid_content_encoding') from error
    if size > (MAX_GENERATIVE_CONTENT if generative else MAX_FINAL_REPLY):
        raise invalid_reply(outcome, 'content_too_large')
    content = content.strip()
    if not content:
        raise invalid_reply(outcome, 'empty_content')
    if legacy or generative:
        try:
            value = parse_json(content)
        except (ValueError, RecursionError) as error:
            outcome['content_json_ok'] = False
            raise invalid_reply(outcome, 'invalid_content_json') from error
        outcome['content_json_ok'] = True
    else:
        alternate = 'memory_first' if 'memory_first' in allowed else 'action_first'
        response_id = {'A': 'music_first', 'B': alternate}.get(content)
        if response_id is None:
            outcome['allowed_ids_ok'] = False
            raise invalid_reply(outcome, 'invalid_choice')
        value = {'response_id': response_id, 'expression_id': 'default'}
    try:
        decision = validate_generative(value, allowed) if generative else validate_decision(value, allowed)
    except BackendError as error:
        outcome.update(allowed_ids_ok=False, detail=error.code if generative else 'invalid_ids')
        raise
    outcome['allowed_ids_ok'] = True
    return decision


def provider_payload(observation, *, legacy=False, generative=False):
    if generative:
        system = GENERATIVE_SYSTEM_PROMPT
        record = observation['record']
        history = [
            f"{past['visit_number']}번째 방문에 〈{past['record']['title']}〉: {FIT[past['grade']]}"
            for past in observation['history']
        ]
        context = '\n'.join((
            f"손님: {observation['voice']} {observation['situation']}",
            f"찾는 음악: {observation['request']}",
            f"이번 음반: 〈{record['title']}〉. {record['description']}",
            f"이번 어울림: {FIT[observation['grade']]}",
            f"지난 방문: {', '.join(history) if history else '없음'}",
            f"가능한 행동: {', '.join(observation['allowed_actions'])}",
        ))
    elif legacy:
        system = LEGACY_SYSTEM_PROMPT
        context = {key: value for key, value in observation.items() if key != 'session_id'}
    else:
        system = SYSTEM_PROMPT
        history = observation['history']
        context = {
            'voice': observation['voice'], 'situation': next(iter(observation['story']), ''),
            'request': observation['request'], 'grade': observation['grade'],
            'record': {key: observation['record'][key] for key in RECORD_FIELDS if key != 'artist'},
            'history': [{'title': past['record']['title'], 'grade': past['grade']} for past in history],
            'choices': {'A': 'React to the music first',
                        'B': 'Compare with the last visit first' if history else 'State the next action first'},
        }
    max_tokens = GENERATIVE_OUTPUT_TOKENS if generative else MAX_OUTPUT_TOKENS
    body = json_bytes({'model': MODEL, 'reasoning_effort': 'low', 'max_tokens': max_tokens,
                       'stream': False, 'messages': [{'role': 'system', 'content': system},
                                                    {'role': 'user', 'content': context if generative else json_bytes(context).decode()}]})
    if len(body) > MAX_PROVIDER_REQUEST:
        raise BackendError(503, 'observation_too_large')
    return body


def metrics(event, started, **fields):
    print(json_bytes({'event': event, 'elapsed_ms': round((time.monotonic() - started) * 1000, 2),
                      **fields}).decode(), flush=True)


class ExaoneProvider:
    def __init__(self, key, *, timeout=PROVIDER_TIMEOUT, legacy=False, generative=False, shared=None):
        self.key = key
        self.timeout = timeout
        self.legacy = legacy
        self.generative = generative
        self.slots = shared.slots if shared else BoundedSemaphore(MAX_WORKERS)
        self.workers = shared.workers if shared else ThreadPoolExecutor(max_workers=MAX_WORKERS)

    @property
    def available(self):
        return bool(self.key)

    def __call__(self, observation, *, payload=None):
        if not self.available:
            raise BackendError(503, 'missing_provider_key')
        if payload is None:
            payload = provider_payload(observation, legacy=self.legacy, generative=self.generative)
        if not self.slots.acquire(blocking=False):
            raise BackendError(503, 'provider_busy')
        deadline = time.monotonic() + self.timeout
        try:
            allowed = observation if self.generative else observation['allowed_responses']
            future = self.workers.submit(self.complete, payload, allowed, deadline)
        except Exception:
            self.slots.release()
            raise
        future.add_done_callback(lambda _: self.slots.release())
        try:
            return future.result(timeout=max(0, deadline - time.monotonic()))
        except FutureTimeout as error:
            raise BackendError(504, 'provider_timeout') from error

    def complete(self, payload, allowed_responses, deadline):
        started = time.monotonic()
        variant = 'generative' if self.generative else ('legacy' if self.legacy else 'compact')
        outcome = {'model': MODEL, 'variant': variant,
                   'request_bytes': len(payload), 'valid': False, 'status': None, 'envelope_json_ok': None}
        try:
            with closing(HTTPSConnection('api.exaone.ai', timeout=time_left(deadline))) as connection:
                connection.request('POST', '/v1/chat/completions', payload, {
                    'Content-Type': 'application/json; charset=utf-8', 'Authorization': 'Bearer ' + self.key,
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
            try:
                envelope = parse_json(raw.decode('utf-8', errors='strict'))
            except (ValueError, RecursionError) as error:
                outcome['envelope_json_ok'] = False
                raise invalid_reply(outcome, 'invalid_envelope_json') from error
            outcome['envelope_json_ok'] = True
            usage = envelope.get('usage') if isinstance(envelope, dict) else None
            if isinstance(usage, dict):
                outcome['usage'] = {name: usage[name] for name in
                                    ('prompt_tokens', 'completion_tokens', 'total_tokens', 'reasoning_tokens')
                                    if type(usage.get(name)) is int and usage[name] >= 0}
                details = usage.get('completion_tokens_details')
                if isinstance(details, dict) and type(details.get('reasoning_tokens')) is int and details['reasoning_tokens'] >= 0:
                    outcome['usage']['completion_tokens_details'] = {'reasoning_tokens': details['reasoning_tokens']}
            result = parse_provider_reply(envelope, allowed_responses, outcome, legacy=self.legacy,
                                          generative=self.generative)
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


def generate_mock(observation):
    customer = observation['customer_id']
    title = observation['record']['title']
    ending = {
        'A': ('생각을 정리하기 좋군.', '맞는 구석이 있군.', '내가 찾던 결은 아니군.'),
        'D': ('잠깐 쉬어 가기 좋습니다.', '편하게 들리는 구석은 있습니다.', '제가 찾던 소리와 다릅니다.'),
    }.get(customer, ('귀에 편하게 들어와요.', '마음에 드는 구석이 있어요.',
                     '제가 찾던 소리와는 달라요.'))[GRADES.index(observation['grade'])]
    history = observation['history']
    remember = {'A': '들었지.', 'D': '들었습니다.'}.get(customer, '들었지요.')
    prior = f"지난번엔 〈{history[-1]['record']['title']}〉도 {remember} " if history else ''
    return {'say': f'{prior}〈{title}〉, {ending}', 'action': observation['allowed_actions'][-1], 'target': 'Player'}


class ReactionService:
    def __init__(self, catalog, database, invites, provider, *, total_calls=TOTAL_CALLS, invite_calls=16,
                 session_calls=16, calls_per_second=1, calls_per_minute=20, calls_per_day=None,
                 token_budget=TOTAL_CALLS * 4608, dev_live=False, generative_provider=None, expires_at=None):
        if not invites or len(set(invites)) != len(invites) or any(not matches(INVITE, code) for code in invites):
            raise ValueError('configure unique invite codes of 24–128 URL-safe characters')
        self.invites = [sha256(code.encode()).digest() for code in invites]
        self.catalog = catalog
        self.database = database
        self.ledger_lock = Lock()
        self.provider = provider
        self.generative_provider = generative_provider
        self.mode = 'live' if isinstance(provider, ExaoneProvider) else 'mock'
        self.total_calls = min(total_calls, DEV_LIVE_CALLS) if dev_live and self.mode == 'live' else total_calls
        self.invite_calls = invite_calls
        self.session_calls = session_calls
        self.calls_per_second = calls_per_second
        self.calls_per_minute = calls_per_minute
        self.calls_per_day = calls_per_day
        self.token_budget = token_budget
        self.dev_live = dev_live
        self.expires_at = expires_at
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
            if self.expires_at is not None and now >= self.expires_at:
                raise BackendError(403, 'playtest_expired')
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

    def react(self, identity, body, *, generative=False):
        provider = self.generative_provider if generative else self.provider
        if provider is None:
            raise BackendError(404, 'unknown_route')
        observation = (build_generative_observation if generative else build_observation)(self.catalog, body)
        live = isinstance(provider, ExaoneProvider)
        if live and not provider.available:
            raise BackendError(503, 'missing_provider_key')
        payload = provider_payload(observation, legacy=live and provider.legacy, generative=generative)
        # shortcut: request bytes plus fixed framing/output is a token estimate, replace with the provider tokenizer if exposed.
        reserve_tokens = len(payload) + 256 + (GENERATIVE_OUTPUT_TOKENS if generative else MAX_OUTPUT_TOKENS)
        self.reserve(identity, body['session_id'], body['visit_id'], reserve_tokens)
        value = provider(observation, payload=payload) if live else provider(observation)
        if generative:
            decision = validate_generative(value, observation) | {'version': 2, 'source': 'live' if live else 'mock'}
        else:
            decision = validate_decision(value, observation['allowed_responses'])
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
            if self.path not in ('/v1/npc-reaction', '/v2/npc-reaction'):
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
            result = service.react(identity, parse_json(raw.decode('utf-8')), generative=self.path.startswith('/v2/'))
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
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(body)
        except (ConnectionError, TimeoutError):
            pass
        finally:
            metrics('reaction', started, mode=service.mode, status=status, error=result.get('error'),
                    version=2 if self.path == '/v2/npc-reaction' else 1)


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
    if set(records) != {f'RS{index:03}' for index in range(1, 13)} or len(visits) != 11:
        raise ValueError('the production catalog must contain 12 records and 11 active visits')
    if (len({visit['customer_id'] for visit in visits.values()}) != 6
            or [sum(visit['day'] == day for visit in visits.values()) for day in range(1, 6)] != [2, 2, 2, 2, 3]):
        raise ValueError('invalid five-day campaign roster')
    for record in records.values():
        if not all(isinstance(record[key], str) and record[key] for key in RECORD_FIELDS):
            raise ValueError('invalid record metadata')
    if (set(catalog['generative_situations']) != set(visits)
            or set(catalog['generative_actions']) != {visit['customer_id'] for visit in visits.values()}
            or any(set(slots) != set(GRADES)
                   or not set(slots.values()) <= {'Happy', 'Nod', 'Dissatisfied', 'FistPump', 'HeadShake', 'Thankful', 'Clapping'}
                   for slots in catalog['generative_actions'].values())):
        raise ValueError('generative catalog does not cover the production schedule')
    for visit_id, visit in visits.items():
        prior_ids = visit['prior_visit_ids']
        if (set(visit['results']) != set(records) or len(prior_ids) > 2 or len(set(prior_ids)) != len(prior_ids)
                or visit['visit_number'] != len(prior_ids) + 1
                or any(visits[prior]['customer_id'] != visit['customer_id']
                       or visits[prior]['visit_number'] != index
                       or visits[prior]['day'] >= visit['day'] for index, prior in enumerate(prior_ids, 1))):
            raise ValueError('invalid visit catalog')
        for record_id, result in visit['results'].items():
            if (not result['music_first'] or not result['action_first']
                    or result['music_first'] == result['action_first']):
                raise ValueError('each result needs two distinct authored candidate renderings')
            history = [{'visit_number': index, 'record_id': record_id, 'grade': visits[prior]['results'][record_id]['grade']}
                       for index, prior in enumerate(prior_ids, 1)]
            body = {'session_id': '0' * 32, 'visit_id': visit_id, 'record_id': record_id,
                    'grade': result['grade'], 'history': history}
            provider_payload(build_observation(catalog, body))
            provider_payload(build_generative_observation(catalog, body), generative=True)


def playtest_expiry(raw):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', raw):
        raise ValueError('set RECORDSHOP_PLAYTEST_EXPIRES_UTC to an explicit UTC deadline')
    timestamp = datetime.strptime(raw, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp()
    if timestamp <= time.time():
        raise ValueError('playtest window has expired')
    return timestamp


def live_daily_limit(raw, external):
    if not raw and not external:
        return 100
    if not re.fullmatch(r'[0-9]{1,9}', raw) or int(raw) == 0:
        raise ValueError('RECORDSHOP_EXAONE_DAILY_LIMIT must be a positive integer')
    return min(int(raw), TOTAL_CALLS)


def diagnose(catalog, database, invites, key, rate_limits, record_id, prior_record_id):
    visit_id, prior_visit_id = 'A_Visit2', 'A_Visit1'
    grade = catalog['visits'][visit_id]['results'][record_id]['grade']
    prior_grade = catalog['visits'][prior_visit_id]['results'][prior_record_id]['grade']
    history = [{'visit_number': 1, 'record_id': prior_record_id, 'grade': prior_grade}]
    for legacy in (True, False):
        provider = ExaoneProvider(key, timeout=DIAGNOSTIC_TIMEOUT, legacy=legacy)
        service = ReactionService(catalog, database, invites, provider, dev_live=True, **rate_limits)
        body = {'session_id': uuid4().hex, 'visit_id': visit_id, 'record_id': record_id,
                'grade': grade, 'history': history}
        identity = service.authenticate('Bearer ' + invites[0])
        started = time.monotonic()
        status, error, response_id = 200, None, None
        try:
            response_id = service.react(identity, body)['response_id']
        except BackendError as failure:
            status, error = failure.status, failure.code
        finally:
            metrics('diagnostic_sample', started, variant='legacy' if legacy else 'compact',
                    provider_timeout_seconds=DIAGNOSTIC_TIMEOUT, max_tokens=MAX_OUTPUT_TOKENS,
                    visit_id=visit_id, record_id=record_id, grade=grade, prior_record_id=prior_record_id,
                    prior_grade=prior_grade, status=status, valid=status == 200, error=error, response_id=response_id)
            provider.workers.shutdown()
        if status in (401, 403, 429, 503) or not legacy:
            return 0 if status == 200 else 1
        time.sleep(1.05)


def sample_generative(catalog, database, invites, key, rate_limits, suite):
    provider = ExaoneProvider(key, timeout=GENERATIVE_TIMEOUT, generative=True)
    service = ReactionService(catalog, database, invites, provider, dev_live=True,
                              generative_provider=provider, **rate_limits)
    identity = service.authenticate('Bearer ' + invites[0])
    # First visits across the three grades, then two verified transitions and the final customer.
    samples = (('E_Final_V1', 'RS006', ()), ('A_Visit1', 'RS002', ()), ('D_Final_V1', 'RS003', ()))
    if suite == 'revisits':
        samples = (('A_Visit2', 'RS001', ('RS003',)), ('A_Visit2', 'RS003', ('RS001',)), ('F_Final_V1', 'RS010', ()))
    success = 0
    try:
        for index, (visit_id, record_id, previous) in enumerate(samples):
            if index:
                time.sleep(1.05)
            visit = catalog['visits'][visit_id]
            grade = visit['results'][record_id]['grade']
            history = [
                {'visit_number': number, 'record_id': past_record,
                 'grade': catalog['visits'][past_visit]['results'][past_record]['grade']}
                for number, (past_visit, past_record) in enumerate(zip(visit['prior_visit_ids'], previous, strict=True), 1)
            ]
            body = {'session_id': uuid4().hex, 'visit_id': visit_id, 'record_id': record_id,
                    'grade': grade, 'history': history}
            started = time.monotonic()
            status, error, generated = 200, None, None
            try:
                reply = service.react(identity, body, generative=True)
                generated = {key: reply[key] for key in ('say', 'action', 'target')}
                success += 1
            except BackendError as failure:
                status, error = failure.status, failure.code
            metrics('generative_sample', started, visit_id=visit_id, record_id=record_id, grade=grade,
                    history=history, status=status, error=error, generated=generated)
            if status in (401, 403, 429, 503):
                break
    finally:
        provider.workers.shutdown()
    return 0 if success == len(samples) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=Path(__file__).with_name('catalog.json'))
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--playtest', action='store_true', help='Apply the five-day external playtest budget.')
    parser.add_argument('--mock-fast', action='store_true', help='Relax per-second and per-minute limits for local Mock regression.')
    diagnostic = parser.add_mutually_exclusive_group()
    diagnostic.add_argument('--diagnose', nargs=2, metavar=('RECORD_ID', 'PRIOR_RECORD_ID'),
                            help='Compare one legacy and one compact developer Live sample for A_Visit2.')
    diagnostic.add_argument('--sample-generative', choices=('first-visits', 'revisits'),
                            help='Run up to three developer Live samples charged to the existing ledger.')
    args = parser.parse_args()
    mode = os.environ.get('RECORDSHOP_LLM_MODE', 'mock')
    external = os.environ.get('RECORDSHOP_EXTERNAL_LIVE_APPROVED') == '1'
    dev_live = os.environ.get('RECORDSHOP_DEV_LIVE') == '1'
    raw_invites = os.environ.get('RECORDSHOP_PLAYTEST_INVITES', '')
    invites = raw_invites.split(',') if raw_invites else []
    if (mode not in ('mock', 'live') or (mode == 'live' and (external == dev_live or args.mock_fast))
            or dev_live and len(invites) != 1 or len(invites) > 20):
        parser.error('choose mock, developer-only live with one invite, or provider-approved external live')
    if (args.playtest and (dev_live or args.mock_fast or args.port != 8765)
            or mode == 'live' and external and not args.playtest):
        parser.error('external Live requires --playtest; the profile uses port 8765 and normal limits')
    key = os.environ.get('EXAONE_API_KEY', '')
    if mode == 'live' and external and not key:
        parser.error('external Live requires a server-side EXAONE key')
    if args.diagnose or args.sample_generative:
        if mode != 'live' or not dev_live or not key or not args.database.is_file():
            parser.error('diagnosis requires developer Live, EXAONE_API_KEY and the existing developer ledger')
    rate_limits = {'calls_per_second': TOTAL_CALLS, 'calls_per_minute': TOTAL_CALLS} if args.mock_fast else {}
    if args.playtest:
        rate_limits.update(PLAYTEST_LIMITS)
    if mode == 'live':
        try:
            rate_limits['calls_per_day'] = live_daily_limit(os.environ.get('RECORDSHOP_EXAONE_DAILY_LIMIT', ''), external)
            if external:
                rate_limits['calls_per_day'] = min(rate_limits['calls_per_day'], PLAYTEST_LIMITS['total_calls'])
                rate_limits['expires_at'] = playtest_expiry(os.environ.get('RECORDSHOP_PLAYTEST_EXPIRES_UTC', ''))
        except ValueError as error:
            parser.error(str(error))
    try:
        catalog = parse_json(args.catalog.read_text(encoding='utf-8-sig'))
        verify_catalog(catalog)
        if args.diagnose:
            return diagnose(catalog, args.database, invites, key, rate_limits, *args.diagnose)
        if args.sample_generative:
            return sample_generative(catalog, args.database, invites, key, rate_limits, args.sample_generative)
        provider = ExaoneProvider(key) if mode == 'live' else select_mock
        generator = (ExaoneProvider(key, timeout=GENERATIVE_TIMEOUT, generative=True, shared=provider)
                     if mode == 'live' else generate_mock)
        service = ReactionService(catalog, args.database, invites, provider, dev_live=dev_live,
                                  generative_provider=generator, **rate_limits)
        with HttpServer(('127.0.0.1', args.port), service) as server:
            metrics('startup', time.monotonic(), mode=mode, port=server.server_port,
                    provider_key_configured=bool(mode == 'live' and provider.available))
            server.serve_forever()
    except (ValueError, KeyError, TypeError, OSError, BackendError, sqlite3.Error):
        parser.exit(2, 'RecordShop backend startup failed: check the catalog, ledger path, invites and listener.\n')
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    raise SystemExit(main())
