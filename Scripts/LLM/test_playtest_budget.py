import sqlite3
from contextlib import closing
from uuid import uuid4
import unittest
from pathlib import Path
from unittest.mock import patch

import backend


class PlaytestBudgetTest(unittest.TestCase):
    def test_campaign_budget_survives_restart_and_freezes_on_expiry(self):
        invites = [f'fixture-not-a-real-invite-{index:02}' for index in range(20)]
        database = Path(__file__).resolve().parents[2] / 'Saved' / f'playtest-test-{uuid4().hex}.sqlite3'
        database.parent.mkdir(exist_ok=True)
        self.addCleanup(database.unlink, missing_ok=True)
        def service():
            return backend.ReactionService({}, database, invites, backend.select_mock,
                                           expires_at=20000, **backend.PLAYTEST_LIMITS)
        def reserve(active, participant, visit, clock):
            with patch('backend.time.time', return_value=clock):
                active.reserve(active.authenticate('Bearer ' + invites[participant]),
                               f'{participant:032x}', visit, 100)
        active = service()
        for user in range(20):
            for visit in range(11):
                reserve(active, user, str(visit), 1000 + (user * 11 + visit) * 4)
            if user == 0:
                with self.assertRaisesRegex(backend.BackendError, 'budget_exhausted'):
                    reserve(service(), user, 'extra', 1100)
        active = service()
        with self.assertRaisesRegex(backend.BackendError, 'duplicate_request'):
            reserve(active, 19, '10', 4000)
        with closing(sqlite3.connect(database)) as ledger:
            self.assertEqual(ledger.execute('SELECT COUNT(*) FROM attempts').fetchone(), (220,))
            self.assertEqual(ledger.execute('SELECT COUNT(DISTINCT invite) FROM attempts').fetchone(), (20,))
        with self.assertRaisesRegex(backend.BackendError, 'playtest_expired'):
            reserve(active, 19, 'extra', 20000)

    def test_live_window_requires_explicit_future_utc_time(self):
        for invalid in ('', '2030-12-05', '2030-12-05T12:00:00+09:00', '2000-01-01T00:00:00Z'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                backend.playtest_expiry(invalid)
        with patch('backend.time.time', return_value=0):
            self.assertEqual(backend.playtest_expiry('1970-01-01T00:01:00Z'), 60)
