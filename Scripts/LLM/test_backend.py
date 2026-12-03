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
        value = provider_message(' \n{"response_id":"music_first","expression_id":"default"}\n')
        result = parse_provider_reply(value, {'music_first', 'action_first'})
        self.assertEqual(result, {'response_id': 'music_first', 'expression_id': 'default'})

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
                parse_provider_reply(message, {'music_first', 'action_first'})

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

    def test_provider_http_status_and_bounded_response_validation(self):
        final_message = '{"response_id":"music_first","expression_id":"default"}'
        good = json.dumps(provider_message(final_message)).encode()
        observation = build_observation(CATALOG, request())
        provider = ExaoneProvider('mock-key-not-a-secret')
        self.addCleanup(provider.workers.shutdown)
        cases = ((200, good, None), (200, b'', 'provider_failure'),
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
        self.assertIn('"total_tokens":123', logs.getvalue())
        self.assertNotIn('mock-key-not-a-secret', logs.getvalue())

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

    def start(self, provider=select_mock, **limits):
        self.service = ReactionService(CATALOG, self.database, [INVITE], provider, **limits)
        server = HttpServer(('127.0.0.1', 0), self.service)
        self.base_url = f'http://127.0.0.1:{server.server_port}'
        runner = Thread(target=server.serve_forever)
        runner.start()
        self.addCleanup(server.server_close)
        self.addCleanup(runner.join)
        self.addCleanup(server.shutdown)

    def post(self, body=None, invite=INVITE, headers=None):
        body = request() if body is None else body
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers = {'Authorization': f'Bearer {invite}', 'Content-Type': 'application/json', **(headers or {})}
        query = Request(self.base_url + '/v1/npc-reaction', data=data, headers=headers)
        try:
            with urlopen(query, timeout=4) as result:
                return result.status, json.load(result)
        except HTTPError as error:
            return error.code, json.load(error)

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
                             (500, 'provider_failure'), (504, 'provider_timeout')):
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


if __name__ == '__main__':
    unittest.main()
