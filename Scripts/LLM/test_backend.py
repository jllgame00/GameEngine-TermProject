from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stdout
import io
import json
from pathlib import Path
import sqlite3
from threading import Event, Thread
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

import backend
from backend import (
    BackendError, ExaoneProvider, HttpServer, ReactionService, build_observation,
    parse_provider_reply, provider_payload, select_mock,
)


INVITE = 'synthetic-only-invite-code'
RECORDS = {
    'RS001': {'title': 'First Record', 'artist': 'First Artist', 'genre': 'Jazz',
              'mood': 'Calm', 'theme': 'Familiar', 'energy': 'Low', 'description': 'Small ensemble'},
    'RS002': {'title': 'Second Record', 'artist': 'Second Artist', 'genre': 'Rock',
              'mood': 'Upbeat', 'theme': 'New', 'energy': 'High', 'description': 'Lively rock'},
}


def make_visit(customer, number, priors):
    return {
        'customer_id': customer, 'visit_number': number, 'day': number,
        'voice': 'Short formal sentences', 'story': ['The guest needs some quiet.'],
        'request': 'A quiet record', 'prior_visit_ids': priors,
        'results': {
            'RS001': {'grade': 'BEST', 'music_first': 'That will do. I will take a seat.',
                      'action_first': 'I will take a seat. That will do.'},
            'RS002': {'grade': 'POOR', 'music_first': 'Too lively. I will take a walk.',
                      'action_first': 'I will take a walk. Too lively.'},
        },
    }


CATALOG = {'records': RECORDS, 'visits': {
    'a1': make_visit('C01', 1, []), 'a2': make_visit('C01', 2, ['a1']),
    'b1': make_visit('C02', 1, []),
}}


def request(visit='a1', record='RS001', grade='BEST', history=(), session=1):
    return {'session_id': f'{session:032x}', 'visit_id': visit, 'record_id': record,
            'grade': grade, 'history': list(history)}


def provider_message(content, finish='stop'):
    return {'choices': [{'finish_reason': finish, 'message': {
        'content': content, 'reasoning_content': '{"response_id":"wrong"}'}}],
            'usage': {'total_tokens': 123, 'reasoning_tokens': 100}}


class ContractTest(unittest.TestCase):
    def test_generative_reply_uses_korean_final_content_and_rejects_leaks(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        body = request('E_Final_V1', 'RS006', 'BEST')
        observation = backend.build_generative_observation(catalog, body)
        payload = json.loads(provider_payload(observation, generative=True))
        self.assertEqual(payload['max_tokens'], 1024)
        context = payload['messages'][1]['content']
        for word in ('남겨 둔 쉼표', '이사', '해요체'):
            self.assertIn(word, context)
        for word in ('BEST', 'GOOD', 'POOR', body['session_id']):
            self.assertNotIn(word, context)
        say = '남겨 둔 쉼표는 퇴근 뒤 잠깐 쉬어 가기에 좋습니다.'
        decision = {'say': say, 'action': 'Nod', 'target': 'Player'}
        outcome = {}
        self.assertEqual(parse_provider_reply(provider_message(backend.json_bytes(decision).decode()),
                                              observation, outcome, generative=True), decision)
        for invalid in (
            dict(decision, say=''), dict(decision, say='BEST 판정이네요.'),
            dict(decision, say='네온 질주를 들었습니다.'),
            dict(decision, say='지난번에도 이 곡을 들었습니다.'),
            dict(decision, action='HeadShake'), dict(decision, target='Other'),
        ):
            with self.subTest(value=invalid), self.assertRaises(BackendError):
                parse_provider_reply(provider_message(backend.json_bytes(invalid).decode()),
                                     observation, {}, generative=True)

    def test_generative_revisit_uses_latest_title_and_hides_both_grade_codes(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        for current, grade, previous, previous_grade in (
            ('RS001', 'BEST', 'RS003', 'POOR'), ('RS003', 'POOR', 'RS001', 'BEST'),
        ):
            body = request('A_Visit2', current, grade,
                           [{'visit_number': 1, 'record_id': previous, 'grade': previous_grade}])
            observation = backend.build_generative_observation(catalog, body)
            context = json.loads(provider_payload(observation, generative=True))['messages'][1]['content']
            self.assertIn(backend.FIT[grade], context)
            self.assertIn(backend.FIT[previous_grade], context)
            self.assertNotRegex(context, 'BEST|GOOD|POOR')
            decision = backend.generate_mock(observation)
            self.assertEqual(backend.validate_generative(decision, observation), decision)
            for incorrect in (decision['say'].split('. ', 1)[-1],
                              decision['say'].replace(catalog['records'][previous]['title'], '보내지 못한 편지')):
                with self.assertRaisesRegex(BackendError, 'contradictory_say'):
                    backend.validate_generative(dict(decision, say=incorrect), observation)

    def test_revisit_uses_actual_previous_record_and_current_grade(self):
        value = request('a2', history=[{'visit_number': 1, 'record_id': 'RS002', 'grade': 'POOR'}])
        observation = build_observation(CATALOG, value)
        self.assertEqual(observation['record']['title'], 'First Record')
        self.assertEqual(observation['history'][0]['record']['title'], 'Second Record')
        self.assertEqual(observation['history'][0]['grade'], 'POOR')
        self.assertEqual(observation['history'][0]['visit_id'], 'a1')
        self.assertEqual(set(observation['allowed_responses']), {'music_first', 'memory_first'})
        self.assertEqual(select_mock(observation)['response_id'], 'memory_first')

    def test_two_first_visit_options_reference_only_selected_record(self):
        observation = build_observation(CATALOG, request())
        self.assertEqual(set(observation['allowed_responses']), {'music_first', 'action_first'})
        self.assertNotIn('Second Record', json.dumps(observation))

    def test_contract_rejects_untrusted_fields_grade_and_history(self):
        for invalid in (
            dict(request(), prompt='open prompt'), request(grade='GOOD'), request(visit='tutorial'),
            request(session=-1), dict(request(), grade=[]), request('a2'),
            request('a2', history=[{'visit_number': 1, 'record_id': 'RS002', 'grade': 'BEST'}]),
            request('a2', history=[{'visit_id': 'b1', 'record_id': 'RS001', 'grade': 'BEST'}]),
            request('a2', history=[{'visit_number': True, 'record_id': 'RS001', 'grade': 'BEST'}]),
            request(history=[{'visit_number': 1, 'record_id': 'RS001', 'grade': 'BEST'}]),
        ):
            with self.subTest(value=invalid), self.assertRaises(BackendError):
                build_observation(CATALOG, invalid)

    def test_only_final_content_and_allowlisted_ids_used(self):
        for visit, alternate in (('a1', 'action_first'), ('a2', 'memory_first')):
            for content, expected in ((' \nA\n', 'music_first'), ('B', alternate)):
                with self.subTest(visit=visit, content=content):
                    result = parse_provider_reply(provider_message(content), {'music_first', alternate}, {})
                    self.assertEqual(result, {'response_id': expected, 'expression_id': 'default'})

    def test_provider_reply_diagnostics_distinguish_truncation_content_and_validation(self):
        allowed = {'music_first', 'action_first'}
        cases = (
            (provider_message(None, 'length'), False, 'completion_length', None, None),
            ({'choices': [{'finish_reason': 'stop', 'message': {}}]}, False, 'missing_content', None, None),
            (provider_message(' \n'), False, 'empty_content', None, None),
            (provider_message('A or B'), False, 'invalid_choice', None, False),
            (provider_message('{'), True, 'invalid_content_json', False, None),
            (provider_message('{"response_id":"memory_first","expression_id":"default"}'),
             True, 'invalid_ids', True, False),
        )
        for envelope, legacy, detail, parsed, valid in cases:
            with self.subTest(detail=detail):
                outcome = {}
                with self.assertRaises(BackendError):
                    parse_provider_reply(envelope, allowed, outcome, legacy=legacy)
                self.assertEqual(outcome['detail'], detail)
                self.assertIs(outcome['content_json_ok'], parsed)
                self.assertIs(outcome['allowed_ids_ok'], valid)
        self.assertEqual(parse_provider_reply(
            provider_message('\n{"response_id":"action_first","expression_id":"default"}'),
            allowed, {}, legacy=True)['response_id'], 'action_first')

    def test_provider_rejects_empty_long_invalid_duplicate_or_unapproved_reply(self):
        for message in (
            provider_message(''), provider_message(' '*2000), provider_message('```json {} ```'),
            provider_message('{"response_id":"memory_first","expression_id":"default"}'),
            provider_message('{"response_id":"music_first","expression_id":"angry"}'),
            provider_message('{"response_id":"music_first","response_id":"music_first","expression_id":"default"}'),
            provider_message('{"response_id":"music_first","expression_id":"default","grade":"BEST"}'),
            provider_message('{"response_id":"music_first","expression_id":"default"}', 'length'),
        ):
            with self.subTest(message=message), self.assertRaises(BackendError):
                parse_provider_reply(message, {'music_first', 'action_first'}, {}, legacy=True)

    def test_live_missing_key_never_sends_a_request(self):
        with self.assertRaisesRegex(BackendError, 'missing_provider_key'):
            ExaoneProvider('')(build_observation(CATALOG, request()))

    def test_provider_payload_sends_only_fixed_model_options_and_game_context(self):
        body = json.loads(provider_payload(build_observation(CATALOG, request())))
        self.assertEqual(body['model'], 'k-exaone_v2.5')
        self.assertEqual(body['reasoning_effort'], 'low')
        self.assertIs(body['stream'], False)
        self.assertNotIn('session_id', json.loads(body['messages'][1]['content']))
        self.assertNotIn(INVITE, json.dumps(body))

    def test_compact_prompt_keeps_context_and_removes_authored_reaction_text(self):
        history = [{'visit_number': 1, 'record_id': 'RS002', 'grade': 'POOR'}]
        observation = build_observation(CATALOG, request('a2', history=history))
        compact = provider_payload(observation)
        baseline = provider_payload(observation, legacy=True)
        context = json.loads(json.loads(compact)['messages'][1]['content'])
        self.assertEqual(context['voice'], observation['voice'])
        self.assertEqual(context['situation'], observation['story'][0])
        self.assertEqual(context['request'], observation['request'])
        self.assertEqual(context['grade'], 'BEST')
        self.assertEqual(context['record']['title'], 'First Record')
        self.assertEqual(context['history'], [{'title': 'Second Record', 'grade': 'POOR'}])
        self.assertEqual(set(context['choices']), {'A', 'B'})
        self.assertNotIn(observation['allowed_responses']['music_first']['first'].encode(), compact)
        self.assertLess(len(compact), len(baseline))

    def test_provider_http_status_and_bounded_response_validation(self):
        message = provider_message('\nA')
        message['usage'].update(prompt_tokens=23, completion_tokens=100,
                                completion_tokens_details={'reasoning_tokens': 98, 'ignored': 'private-detail'})
        good = json.dumps(message).encode()
        observation = build_observation(CATALOG, request())
        provider = ExaoneProvider('mock-key-not-a-secret')
        self.addCleanup(provider.workers.shutdown)
        cases = ((200, good, None), (200, b'', 'invalid_provider_reply'),
                 (200, b' ' * 65537, 'provider_reply_too_large'),
                 (401, b'', 'provider_auth'), (403, b'', 'provider_auth'),
                 (429, b'', 'provider_limit'), (503, b'', 'provider_failure'))
        logs = io.StringIO()
        for status, raw, error in cases:
            with self.subTest(status=status, error=error), redirect_stdout(logs):
                response = io.BytesIO(raw)
                response.status = status
                response.getheader = lambda name, default: '1' if name == 'x-second-rate-limit' else default
                with patch('backend.HTTPSConnection') as connect:
                    connection = connect.return_value
                    connection.getresponse.return_value = response
                    if error:
                        with self.assertRaisesRegex(BackendError, error):
                            provider(observation)
                    else:
                        self.assertEqual(provider(observation)['response_id'], 'music_first')
                    connect.assert_called_once()
                    self.assertEqual(connect.call_args.args, ('api.exaone.ai',))
                    connection.request.assert_called_once()
                    self.assertEqual(connection.request.call_args.args[:2], ('POST', '/v1/chat/completions'))
        valid, invalid, *_ = map(json.loads, logs.getvalue().splitlines())
        self.assertEqual(valid['usage'], {'total_tokens': 123, 'prompt_tokens': 23, 'completion_tokens': 100,
                                        'reasoning_tokens': 100, 'completion_tokens_details': {'reasoning_tokens': 98}})
        self.assertTrue(valid['envelope_json_ok'])
        self.assertEqual(valid['finish_reason'], 'stop')
        self.assertTrue(valid['content_present'])
        self.assertEqual(valid['content_chars'], 2)
        self.assertTrue(valid['allowed_ids_ok'])
        self.assertFalse(invalid['envelope_json_ok'])
        self.assertEqual(invalid['detail'], 'invalid_envelope_json')
        for private in ('mock-key-not-a-secret', 'private-detail', 'reasoning_content', 'wrong'):
            self.assertNotIn(private, logs.getvalue())

    def test_provider_disconnect_and_timeout(self):
        provider = ExaoneProvider('mock-key-not-a-secret')
        self.addCleanup(provider.workers.shutdown)
        observation = build_observation(CATALOG, request())
        for cause, failure in ((ConnectionError, 'provider_failure'), (TimeoutError, 'provider_timeout')):
            with self.subTest(cause=cause), redirect_stdout(io.StringIO()):
                with patch('backend.HTTPSConnection') as connect:
                    connect.return_value.request.side_effect = cause
                    with self.assertRaisesRegex(BackendError, failure):
                        provider(observation)
                    connect.assert_called_once()

    def test_future_timeout_supports_python_310_distinct_exception(self):
        class LegacyFutureTimeout(Exception):
            pass

        provider = ExaoneProvider('mock-key-not-a-secret')
        self.addCleanup(provider.workers.shutdown)
        future = Mock()
        future.result.side_effect = LegacyFutureTimeout
        with patch('backend.FutureTimeout', LegacyFutureTimeout, create=True):
            with patch.object(provider.workers, 'submit', return_value=future):
                with self.assertRaisesRegex(BackendError, 'provider_timeout'):
                    provider(build_observation(CATALOG, request()))

    def test_external_live_requires_an_explicit_positive_daily_quota(self):
        self.assertEqual(backend.live_daily_limit('', external=False), 100)
        self.assertEqual(backend.live_daily_limit('71', external=True), 71)
        self.assertEqual(backend.live_daily_limit('1000', external=True), 320)
        for value in ('', '0', '-5', '10.0', 'not a number'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                backend.live_daily_limit(value, external=True)


class HttpTest(unittest.TestCase):
    def setUp(self):
        work = Path(__file__).resolve().parents[2] / 'Saved'
        work.mkdir(exist_ok=True)
        self.database = work / f'phase6-backend-test-{uuid4().hex}.sqlite3'
        self.addCleanup(self.database.unlink, missing_ok=True)
        logs = redirect_stdout(io.StringIO())
        self.log = logs.__enter__()
        self.addCleanup(logs.__exit__, None, None, None)

    def start(self, provider=select_mock, catalog=CATALOG, **limits):
        self.service = ReactionService(catalog, self.database, [INVITE], provider, **limits)
        server = HttpServer(('127.0.0.1', 0), self.service)
        # Let outstanding handlers close their SQLite connections before fixture cleanup.
        server.daemon_threads = False
        self.base_url = f'http://127.0.0.1:{server.server_port}'
        runner = Thread(target=server.serve_forever)
        runner.start()
        self.addCleanup(server.server_close)
        self.addCleanup(runner.join)
        self.addCleanup(server.shutdown)

    def post(self, body=None, invite=INVITE, headers=None, version=1):
        body = request() if body is None else body
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers = {'Authorization': f'Bearer {invite}', 'Content-Type': 'application/json', **(headers or {})}
        query = Request(f'{self.base_url}/v{version}/npc-reaction', data=data, headers=headers)
        try:
            with urlopen(query, timeout=10) as result:
                return result.status, json.load(result)
        except HTTPError as error:
            return error.code, json.load(error)

    def test_generative_route_sends_utf8_and_shares_legacy_visit_admission(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        backend.verify_catalog(catalog)
        self.start(catalog=catalog, generative_provider=backend.generate_mock, calls_per_second=10)
        body = request('E_Final_V1', 'RS006', 'BEST')
        status, reply = self.post(body, version=2)
        self.assertEqual(status, 200)
        self.assertEqual(reply, {
            'version': 2, 'source': 'mock', 'session_id': body['session_id'],
            'visit_id': 'E_Final_V1', 'record_id': 'RS006', 'say': '〈남겨 둔 쉼표〉, 귀에 편하게 들어와요.',
            'action': 'Nod', 'target': 'Player',
        })
        self.assertEqual(self.post(body, version=1), (409, {'error': 'duplicate_request'}))
        self.assertEqual(self.post(body, version=2), (409, {'error': 'duplicate_request'}))
        with closing(self.service.connect()) as ledger:
            reserved, = ledger.execute('SELECT reserved_tokens FROM attempts').fetchone()
        self.assertLess(reserved, 4608)
        self.assertGreater(reserved, 1024)

    def test_inactive_visits_are_rejected_before_quota_or_provider(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        self.start(catalog=catalog, generative_provider=backend.generate_mock)
        for visit in ('D_V1', 'D_V2', 'E_V1', 'F_V1', 'G_V1', 'H_V1', 'I_V1', 'J_V1'):
            with self.subTest(visit=visit):
                self.assertEqual(self.post(request(visit, 'RS006', 'BEST'), version=2),
                                 (400, {'error': 'invalid_selection'}))
        with closing(self.service.connect()) as ledger:
            self.assertEqual(ledger.execute('SELECT COUNT(*) FROM attempts').fetchone(), (0,))

    def test_generative_live_transport_rejects_invalid_utf8_and_truncation(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        provider = ExaoneProvider('synthetic-key', timeout=38, generative=True)
        self.addCleanup(provider.workers.shutdown)
        self.start(catalog=catalog, generative_provider=provider, calls_per_second=10)
        payload = backend.json_bytes({'say': '남겨 둔 쉼표가 오늘 듣기에 편합니다.', 'action': 'Nod', 'target': 'Player'})
        for index, raw in enumerate((
            backend.json_bytes(provider_message(payload.decode())),
            b'{"choices":[{"finish_reason":"stop","message":{"content":"\xff"}}]}',
            backend.json_bytes(provider_message(payload.decode(), 'length')),
        ), 1):
            response = io.BytesIO(raw)
            response.status = 200
            response.getheader = lambda name, default: default
            with patch('backend.HTTPSConnection') as connect:
                connect.return_value.getresponse.return_value = response
                status, reply = self.post(request('E_Final_V1', 'RS006', 'BEST', session=index), version=2)
                self.assertEqual(status, 200 if index == 1 else 502)
                self.assertEqual(reply.get('say' if index == 1 else 'error'),
                                 '남겨 둔 쉼표가 오늘 듣기에 편합니다.' if index == 1 else 'invalid_provider_reply')
                connect.return_value.request.assert_called_once()

    def test_generative_route_without_key_leaves_ledger_empty(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        provider = ExaoneProvider('')
        self.addCleanup(provider.workers.shutdown)
        self.start(provider, catalog=catalog,
                   generative_provider=ExaoneProvider('', timeout=38, generative=True, shared=provider))
        with patch('backend.HTTPSConnection') as outbound:
            self.assertEqual(self.post(request('E_Final_V1', 'RS006', 'BEST'), version=2),
                             (503, {'error': 'missing_provider_key'}))
            outbound.assert_not_called()
        with closing(self.service.connect()) as ledger:
            self.assertEqual(ledger.execute('SELECT COUNT(*) FROM attempts').fetchone(), (0,))

    def test_http_scopes_valid_mock_reply_and_never_logs_credentials(self):
        self.start()
        status, value = self.post()
        self.assertEqual(status, 200)
        self.assertEqual(set(value), {'session_id', 'visit_id', 'record_id', 'response_id', 'expression_id'})
        self.assertEqual(value['session_id'], request()['session_id'])
        self.assertEqual(value['visit_id'], 'a1')
        self.assertEqual(value['record_id'], 'RS001')
        self.assertNotIn(INVITE, self.log.getvalue())
        self.assertNotIn(value['session_id'], self.log.getvalue())
        self.assertNotIn('First Record', self.log.getvalue())

    def test_http_rejects_unknown_invite_and_untrusted_body(self):
        self.start()
        self.assertEqual(self.post(invite='invalid')[0], 403)
        self.assertEqual(self.post(headers={'Authorization': ''})[0], 401)
        self.assertEqual(self.post(b' ' * 4096)[0], 413)
        self.assertEqual(self.post(b'not json')[0], 400)
        self.assertEqual(self.post(b'{"grade":"BEST","grade":"POOR"}')[0], 400)

    def test_dedup_and_budget_survive_service_recreation(self):
        self.start(total_calls=2, invite_calls=2, session_calls=2, calls_per_second=10)
        self.assertEqual(self.post()[0], 200)
        self.assertEqual(self.post(request(record='RS002', grade='POOR'))[0], 409)
        resumed = ReactionService(CATALOG, self.database, [INVITE], select_mock,
                                  total_calls=2, invite_calls=2, session_calls=2, calls_per_second=10)
        identity = resumed.authenticate('Bearer ' + INVITE)
        with self.assertRaisesRegex(BackendError, 'duplicate_request'):
            resumed.react(identity, request())
        self.assertEqual(self.post(request('b1'))[0], 200)
        self.assertEqual(self.post(request('b1', session=2))[0], 429)
        with closing(sqlite3.connect(self.database)) as ledger:
            self.assertEqual(ledger.execute('SELECT COUNT(*) FROM attempts').fetchone()[0], 2)

    def test_provider_errors_never_make_a_valid_response_or_retry(self):
        for status, code in ((401, 'provider_auth'), (403, 'provider_auth'), (429, 'provider_limit'),
                             (500, 'provider_failure'), (502, 'invalid_provider_reply'), (504, 'provider_timeout')):
            with self.subTest(status=status):
                calls = []

                def fail(observation):
                    calls.append(observation['visit_id'])
                    raise BackendError(status, code)

                self.start(fail, calls_per_second=10)
                value = request(session=status)
                self.assertEqual(self.post(value), (status, {'error': code}))
                self.assertEqual(self.post(value)[0], 409)
                self.assertEqual(calls, ['a1'])

    def test_live_http_maps_choices_and_rejects_invalid_reply_without_retry(self):
        provider = ExaoneProvider('synthetic-key')
        self.addCleanup(provider.workers.shutdown)
        self.start(provider, calls_per_second=10)
        replies = []
        for content in ('\nB', 'B because the record suits the customer'):
            response = io.BytesIO(backend.json_bytes(provider_message(content)))
            response.status = 200
            response.getheader = lambda name, default: default
            replies.append(response)
        with patch('backend.HTTPSConnection') as connect:
            connection = connect.return_value
            connection.getresponse.side_effect = replies
            status, reply = self.post()
            self.assertEqual(status, 200)
            self.assertEqual(reply, {'session_id': request()['session_id'], 'visit_id': 'a1',
                                     'record_id': 'RS001', 'response_id': 'action_first', 'expression_id': 'default'})
            self.assertEqual(self.post(request(session=2)), (502, {'error': 'invalid_provider_reply'}))
            self.assertEqual(self.post(request(session=2))[0], 409)
            self.assertEqual(connection.request.call_count, 2)

    def test_concurrent_duplicate_only_calls_the_provider_once(self):
        entered, release = Event(), Event()

        def held(observation):
            entered.set()
            release.wait(3)
            return select_mock(observation)

        self.start(held, calls_per_second=10)
        with ThreadPoolExecutor(max_workers=2) as workers:
            first = workers.submit(self.post)
            try:
                self.assertTrue(entered.wait(2))
                self.assertEqual(self.post()[0], 409)
            finally:
                release.set()
            self.assertEqual(first.result()[0], 200)

    def test_rolling_day_limit_survives_restarts_without_charging_rejected_calls(self):
        service = ReactionService(CATALOG, self.database, [INVITE], select_mock, calls_per_day=1)
        identity = service.authenticate('Bearer ' + INVITE)
        with patch('backend.time.time', return_value=100000):
            service.react(identity, request())
        resumed = ReactionService(CATALOG, self.database, [INVITE], select_mock, calls_per_day=1)
        with patch('backend.time.time', return_value=186399):
            with self.assertRaisesRegex(BackendError, 'service_daily_limit'):
                resumed.react(identity, request('b1'))
        with patch('backend.time.time', return_value=186400):
            self.assertEqual(resumed.react(identity, request('b1'))['visit_id'], 'b1')

    def test_twenty_mock_sessions_use_exactly_320_admissions(self):
        visits = {f'mock_{number}': make_visit('C01', 1, []) for number in range(16)}
        catalog = {'records': RECORDS, 'visits': visits}
        invites = [f'{INVITE}-{index}' for index in range(20)]
        service = ReactionService(catalog, self.database, invites, select_mock,
                                  calls_per_second=320, calls_per_minute=320)

        def play(index):
            identity = service.authenticate('Bearer ' + invites[index])
            return [service.react(identity, request(visit, session=index + 1)) for visit in visits]

        with ThreadPoolExecutor(max_workers=4) as workers:
            responses = list(workers.map(play, range(20)))
        self.assertEqual(sum(map(len, responses)), 320)
        identity = service.authenticate('Bearer ' + invites[-1])
        with self.assertRaisesRegex(BackendError, 'budget_exhausted'):
            service.react(identity, request('mock_0', session=21))
        with closing(sqlite3.connect(self.database)) as ledger:
            self.assertEqual(ledger.execute('SELECT COUNT(*) FROM attempts').fetchone()[0], 320)


    def test_comparison_shares_dev_ledger_and_reserves_each_actual_payload(self):
        catalog = backend.parse_json(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        service = ReactionService(catalog, self.database, [INVITE], select_mock, dev_live=True, calls_per_second=20)
        identity = service.authenticate('Bearer ' + INVITE)
        with patch('backend.time.time', return_value=10):
            for session in range(18):
                # Split prior admissions across invites to leave two requests for the active invite.
                prior_identity = bytes([session]) * 32
                service.reserve(prior_identity, f'{session:032x}', 'A_Visit2', 1)
        results = (provider_message(None, 'length'), provider_message('\nB'))
        reservations = []

        def complete(provider, payload, allowed, deadline):
            reservations.append(len(payload) + 256 + backend.MAX_OUTPUT_TOKENS)
            self.assertEqual(provider.timeout, 25)
            return parse_provider_reply(results[len(reservations) - 1], allowed, {}, legacy=provider.legacy)

        with patch.object(ExaoneProvider, 'complete', autospec=True, side_effect=complete) as outbound:
            self.assertEqual(backend.diagnose(catalog, self.database, [INVITE], 'synthetic-key', {}, 'RS001', 'RS003'), 0)
            self.assertEqual(backend.diagnose(catalog, self.database, [INVITE], 'synthetic-key', {}, 'RS001', 'RS003'), 1)
            self.assertEqual(outbound.call_count, 2)
        with closing(service.connect()) as ledger:
            actual = ledger.execute('SELECT reserved_tokens FROM attempts WHERE invite=? ORDER BY started',
                                    (identity,)).fetchall()
            self.assertEqual(actual, [(reserved,) for reserved in reservations])
        self.assertGreater(reservations[0], reservations[1])
        samples = [json.loads(line) for line in self.log.getvalue().splitlines()]
        self.assertEqual([(row['variant'], row['status']) for row in samples],
                         [('legacy', 502), ('compact', 200), ('legacy', 429)])
        self.assertNotIn(INVITE, self.log.getvalue())


if __name__ == '__main__':
    unittest.main()
